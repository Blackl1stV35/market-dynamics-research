# Survey + Design: Synthetic Market Simulation, Distribution Transport, and Quantum Boltzmann Machines

**Date:** 2026-08-06
**Status:** first-pass literature survey of a new area for this repo (survey area #7 / problem 8),
**plus** a design pass — a pre-registerable hypothesis, a resource-sized architecture and a compute
budget. **Nothing has been trained.** This document is deliberately upstream of any model code, per
the commissioning instruction ("crack the math/design before jump in play").

**Commissioning question** (user's words, treated as a hypothesis to validate, not a mandate):

> "test hypothesis to reject null if synthetic trading market simulation can positively be a lead
> indicator by transporting probability distribution using frontier neural network (opinion: hybrid
> quantum-classical boltzmann restricted machine? validate and treat as my guide opinion)"

**Scope note:** distinct from this repo's earlier surveys (microstructure/price formation, rough
volatility, efficiency/predictability, multi-agent statistical mechanics, optimal execution/impact,
statistical arbitrage). Overlap is cited where real: §2.3 touches the rough-volatility survey's
treatment of Guyon's martingale Schrödinger bridges; §5.6's cost-vs-signal arithmetic touches the
statistical-arbitrage survey and the parent `xauusd_system` Phase-1/2 finding.

**Verification discipline** (as in this repo's other surveys). Claims are labelled
**PROVEN** (theorem, mathematician's standard), **EMPIRICAL** (robustly replicated),
**HEURISTIC** (analogy, conjecture, or simulation-only), **VERIFIED-HERE** (recomputed
independently while writing this survey; script noted), and **UNVERIFIED-SOURCE** (I could not
reach the primary text; the basis is stated). Following the discipline sharpened in `SYNTHESIS.md`
on 2026-08-06 — *reading a paper's abstract is not reading the paper* — the load-bearing quantum
papers below were fetched as full PDFs and read **including their appendices**, which is where the
single most important caveat in §3.3 lives.

---

## 0. Executive summary

1. **Market generators exist and are mature; they are not used as forecasters, and that is not an
   oversight.** Across the canonical papers (Kondratyev–Schwarz RBM, Wiese et al. Quant GANs,
   Bühler–Horvath–Lyons–Pérez Arribas–Wood signature-VAE, Cont et al. Tail-GAN, Hamdouche–
   Henry-Labordère–Pham Schrödinger bridge) and the two systematic reviews I read, the stated
   purposes are: privacy-preserving data sharing, data scarcity/augmentation, tail-risk and stress
   scenario generation, deep hedging, and backtest robustness. The largest systematic review (72
   studies, 2018–2025) **explicitly excludes forecasting from its inclusion criteria** — the two
   literatures are disjoint by construction, not by neglect. §1.2.
2. **The specific idea "run a synthetic simulation and read it as a leading indicator" is
   ill-posed as stated, and provably so.** A simulator trained on and conditioned on the
   information set `F_t` cannot carry more information about the future than `F_t` does
   (Proposition 1, one-line data-processing argument, **PROVEN**). "Leading indicator" is therefore
   the wrong frame. §1.4.
3. **But there is a well-posed and genuinely under-studied residue**, and it is not trivial. Once
   the information claim is discarded, exactly three mechanisms remain by which a simulator could
   beat a direct forecaster — better *estimator* (inductive bias), better *functional extraction*
   (the useful object is a distributional statistic, not a conditional mean), and *structural
   extrapolation* (prior knowledge injected by the simulator's architecture). §5.1. The second is
   where the "transport" half of the user's idea earns its place, and where I could find **no prior
   work**: nobody appears to have tested a *simulated-vs-realised adapted-Wasserstein displacement*
   as a predictive state variable. §2.5.
4. **The user's architecture opinion — a hybrid quantum-classical restricted Boltzmann machine —
   does not survive validation, on four independent grounds**, and I recommend against it. (a) The
   only finance-specific quantum-Boltzmann study that trains at realistic scale (Perot 2023, D-Wave
   Advantage 4.1, 94 logical qubits) reports the classical RBM beating the quantum one by ~8× in
   KL divergence. (b) A July-2026 paper (Hellstern et al.) has *already run essentially the
   proposed experiment* — conditional quantum Boltzmann machines for time-series forecasting, with
   symmetric hyperparameter tuning — and found no advantage. (c) An RBM is a *static joint density
   model*, so it structurally forecloses mechanism (3) above, which is the only mechanism that
   would make a "simulation" qualitatively different from a "forecast". (d) On this hardware an
   exact quantum Boltzmann machine caps at **13–14 qubits total**, against 94 in the published
   finance model — while the classical RBM's supposedly-intractable negative phase is *exactly*
   computable up to ~25 hidden units, so at every scale reachable here **there is no sampling
   problem left for a quantum sampler to accelerate**. §3, §4.
5. **Hardware verdict: the 4 GB GPU is sufficient in memory terms and the study is data-limited,
   not compute-limited — but a cloud GPU is still justified, for throughput and not for capacity.**
   The design calls for a ~1.25 M-parameter model with <1.5 GB peak VRAM. The binding constraint is
   that a properly-powered protocol needs ~60 independent training runs plus out-of-sample path
   sampling: **~342 GPU-hours on the GTX 1650 ≈ 14 days continuous**, versus **~23 GPU-hours ≈
   $8–16** on a RunPod RTX 4090 24 GB. Recommendation: rent the 4090; an 80 GB A100/H100 tier
   would be wasted money. §4.3, §5.5. **VERIFIED-HERE**
   (`research/problem8_synthetic_transport/p8_resource_arithmetic.py`).
6. **Real quantum hardware would not rescue the design.** D-Wave Leap's free tier is 1 minute of
   QPU time; Perot needed ~15 min *per epoch* of wall-clock and reported that a full
   hyperparameter scan "would have taken weeks" on a paid allocation. And the transverse-field
   Ising Hamiltonian a QBM is built on is *stoquastic* — sign-problem-free — so its thermal state
   is exactly what path-integral QMC simulates classically. §3.4, §4.4.

**Bottom line for the commissioning question:** the *core hypothesis* as phrased is ill-posed
(the "leading indicator" part), the *proposed architecture* is validated-and-rejected (the
"quantum RBM" part), and the *transport* part is the one component that is both well-posed and
novel. A defensible experiment exists — §5 specifies it — but it is a scientific test of an
information claim, not a route to a tradeable strategy: §5.6 shows the effect sizes that are
statistically detectable at this sample size are an order of magnitude below the effect sizes
that would survive transaction costs.

---

## 1. Area 1 — Market generators / synthetic financial time-series simulation

### 1.1 The model zoo (what exists)

All entries **EMPIRICAL** unless noted; all were checked against the primary source except where
flagged.

**Energy-based / Boltzmann.**
- **Kondratyev & Schwarz (2019), "The Market Generator"** (SSRN 3384948; *Risk*, 2019). A Bernoulli
  restricted Boltzmann machine trained on daily FX log-returns, discretised to 16 bits per pair.
  Positioned as beating parametric (copula/Gaussian) models at reproducing the *dependence
  structure* between risk factors, particularly around tail events. **UNVERIFIED-SOURCE**: the
  SSRN/Risk.net versions are gated and I did not read the original. Everything I state about its
  architecture comes from two sources that replicate it and describe it in full detail — Perot
  (2023) §3.2.1, which uses "64 (68 for ones with volatility indicators) visible units and 30
  hidden units (**the same as in [Kondratyev–Schwarz]**)" on the same 1999–2019 FX dataset, and
  Coyle et al. (2021) §2, which uses the same dataset and encoding.

**GAN family.**
- **Wiese, Knobloch, Korn & Kretschmer, "Quant GANs" (*Quantitative Finance* 20(9), 2020;
  arXiv:1907.06673).** Temporal convolutional generator + discriminator; the headline claims are
  volatility clustering, leverage effect and serial autocorrelation reproduced "in high fidelity",
  and a generator constructed so the induced process admits a transition to its risk-neutral
  distribution. Note what that last clause is *for*: derivative pricing and hedging, not prediction.
- **Cont, Cucuringu, Xu & Zhang, "Tail-GAN" (arXiv:2203.01664, v4 May 2025).** Exploits the joint
  elicitability of VaR and Expected Shortfall to build a GAN whose loss directly targets tail risk.
  Abstract, verbatim: *"The estimation of loss distributions for dynamic portfolios requires the
  simulation of scenarios representing realistic joint dynamics of their components."* Purpose is
  stated in the first sentence and it is risk measurement.
- **Kwon & Lee, "Can GANs Learn the Stylized Facts of Financial Time Series?"
  (arXiv:2410.09850, Oct 2024).** The honest audit of the above. Verbatim: GANs *"can capture
  various stylized facts of financial time series, but their performance varies significantly
  depending on the choice of generator architecture"*, and *"naively applying GANs might not
  effectively capture the intricate characteristics inherent in financial time series"*.

**VAE / signature.**
- **Bühler, Horvath, Lyons, Pérez Arribas & Wood, "A Data-driven Market Simulator for Small Data
  Environments" (arXiv:2006.14498, 2020).** Rough-paths signature features + a parsimonious VAE,
  aimed explicitly at the *small-data* regime. Abstract closes: *"we also propose a suitable
  performance evaluation metric for financial time series and discuss some connections of our
  Market Generator to deep hedging."* Again: hedging, not forecasting.
- **Acciaio, Eckstein & Hou, "Time-Causal VAE" (arXiv:2411.02947, Nov 2024).** Discussed in §2.2 —
  it is the bridge between areas 1 and 2.

**Diffusion / flow / Schrödinger bridge.** See §2.3–2.4; the important finance-specific entries are
Hamdouche–Henry-Labordère–Pham (arXiv:2304.05093) and its 2026 successors.

### 1.2 What market generators are actually used for — the evidence

The commissioning brief guessed "mostly risk scenario generation and backtesting augmentation" and
asked me to check this. **It is correct, and the evidence is stronger than the guess.**

**(a) The field's own founding position paper never mentions forecasting.** Assefa, Dervovic,
Mahfouz, Balch, Reddy & Veloso (J.P. Morgan AI Research), *"Generating synthetic data in finance:
opportunities, challenges and pitfalls"* (NeurIPS 2019 workshop; ICAIF 2020) — full PDF read. Its
§1.1 "Motivation" lists exactly five use cases, verbatim headings: **"Internal data use
restrictions"**, **"Lack of historical data"**, **"Tackling class imbalance"**, **"Training advanced
Machine Learning models"**, **"Data sharing"**. The paper's three stated focus areas are
*"1) Generating realistic synthetic datasets. 2) Measuring the similarities between real and
generated datasets 3) Ensuring the generative process satisfies any privacy constraints."*
Prediction of the real market appears nowhere. **VERIFIED** (primary text).

**(b) The largest systematic review excludes forecasting by construction.** Meldrum, Suleiman,
Rabhi & Alibasa, *"New Money: A Systematic Review of Synthetic Data Generation for Finance"*
(arXiv:2510.26076) — full PDF read. 72 studies since 2018, GANs in 53 of them. Its full-text
screening criteria state, verbatim: *"Studies focused exclusively on minority oversampling,
**forecasting**, or unrelated machine learning tasks were excluded."* And in the discussion of
market data: *"Many of these studies used the synthetic market data to train machine learning
models such as trading agents or market price forecasting systems"* — i.e. synthetic data as
*training input to* a forecaster, never as the forecast. Their own future-work section then treats
time-series forecasting as an adjacent field they deliberately did not cover. **VERIFIED**
(primary text).

This is the crux the brief asked about, and the answer is unambiguous: **the two literatures are
disjoint, and the disjointness is a deliberate scoping decision repeated independently by both the
field's position paper and its systematic review.** That is *not* evidence that nobody thought of
it; it is evidence that the community treats "generate plausible paths" and "predict the next
move" as different problems. §1.4 explains why that instinct is mathematically correct.

### 1.3 Has anyone seriously studied a synthetic simulation as a genuine leading indicator?

I looked for this from five angles: generative-model-as-forecaster; agent-based-model-as-forecaster;
simulated-vs-realised divergence as a signal; "digital twin" framings; and world-model / model-based
RL framings. Findings, with confidence:

- **Nothing that matches the hypothesis as stated.** **[Confidence: moderate-high.]** I found no
  paper that trains a market generator, samples forward, and treats the *simulation itself* as a
  leading indicator to be validated against the real market with a proper predictive-ability test.
  Caveat on this negative: absence-of-evidence from a literature search is weaker than a proof;
  I searched English-language arXiv/journals and did not read the practitioner grey literature
  (Risk.net columns, bank research notes) where such an idea might sit unpublished.
- **The nearest neighbours are all "synthetic data as training augmentation".** The pattern is:
  generate synthetic paths → train/fine-tune a *separate* forecaster on real+synthetic → measure
  the forecaster. E.g. Che et al. (arXiv:2404.03523, Apr 2024) use a cGAN in this role; the
  systematic review records the pattern generally. **This is a different claim** — it says the
  generator is a good regulariser, not a good oracle.
- **Conditional generative *forecasting* is a real and active field, and it is the well-posed
  version of the user's idea.** The strongest current instance I read: **Cho, Kim, Ban, Koo & Kim,
  "Diffolio" (arXiv:2511.07014v2, latest revision Mar 2026)** — a diffusion model for the
  *conditional joint* distribution of next-period returns of 12 Fama-French industry portfolios
  (1958–2023, 16,613 trading days; train 1958–1999, val 2000–2004, test 2005–2023), benchmarked
  against DCC-GARCH, TimeGAN, TimeGrad, CSDI, Diffusion-TS, MG-TSD and SigCWGAN. Headline numbers:
  best energy score (0.02896 vs TimeGrad 0.02962), essentially tied on CRPS (0.007169 vs
  Diffusion-TS 0.007159), and a large gap on the economic metrics (minimum-variance-portfolio
  Sharpe 0.7206 vs 0.4886 for the best competitor). **[Confidence: moderate — I read the paper's
  rendered full text and its tables, but did not re-derive any number, and I note two structural
  caveats the authors themselves raise: there is no simple historical-simulation/unconditional
  baseline in the main table (DCC-GARCH is the only classical control), and under a 10 bp
  transaction cost the Sharpe advantage largely evaporates (Diffolio 0.5834 vs TimeGAN 0.6114,
  the latter with zero turnover).]** That last caveat is the same pattern this repo has hit twice
  before and should be read as a warning, not a footnote.
- **Agent-based models *are* used for macro forecasting**, and there the "simulation as forecast"
  framing is legitimate and established (Poledna, Miess & Hommes, "Economic Forecasting with an
  Agent-based Model"; ABMs reported to beat VAR/DSGE out-of-sample on macro aggregates).
  **[Confidence: moderate; I read the abstract-level record, not the full paper.]** This matters
  for §5.1: it is the one place in the literature where a simulator genuinely functions as a
  forecaster, and the reason is *structural* — those ABMs encode accounting identities and
  behavioural rules that constitute prior information not present in the estimation sample. An RBM
  encodes none of that.
- **Wasserstein-based *regime* detection exists but is descriptive, not predictive.** Horvath, Issa
  & Muguruza, "Clustering Market Regimes using the Wasserstein Distance" (arXiv:2110.11848) cluster
  historical return distributions; the causal-market-simulator line (arXiv:2511.04469, "Towards
  Causal Market Simulators", Nov 2025) uses causal Wasserstein distances for *counterfactual*
  generation aimed at stress testing. Neither tests a forward-looking signal.

**Verdict on the crux.** The question "is a synthetic simulation a leading indicator?" is not an
open problem that the field has failed to attack. It is a question the field has, largely
correctly, judged to be *the wrong question* — because of §1.4. What *is* open is the sharpened
version in §5.

### 1.4 Why the hypothesis as stated is ill-posed — a one-line no-go

> **Proposition 1 (no free information).** Let `F_t` be the information available at time `t`, let
> `Y` be any future observable, and let `U` be exogenous randomness with `U ⫫ (Y, F_t)`. Let
> `S = g(F_t, U)` be a simulated path produced by any measurable simulator `g` (this includes every
> generative model in §1.1, trained by any method, sampled any number of times). Then
>
>     I(Y ; S)  ≤  I(Y ; F_t),
>
> with equality iff `S` is a sufficient statistic for `Y` given `F_t`.
>
> *Proof.* `Y — (F_t, U) — S` is a Markov chain, so the data-processing inequality gives
> `I(Y;S) ≤ I(Y;(F_t,U))`. The chain rule gives `I(Y;(F_t,U)) = I(Y;F_t) + I(Y;U|F_t)`, and
> `U ⫫ (Y,F_t)` forces `I(Y;U|F_t) = 0`. ∎ **PROVEN** (elementary; Cover–Thomas Thm 2.8.1 plus
> the chain rule — no citation risk here, the proof is two lines and is given in full).

Three consequences that should govern any experiment design:

1. **"Leading indicator" is a category error for a data-trained simulator.** The simulation is a
   *function of* the conditioning data. It cannot lead it. Any framing in which the simulation
   "knows something the market doesn't yet" is inconsistent with Proposition 1.
2. **The hypothesis is not thereby vacuous.** Proposition 1 bounds *information*, not *estimator
   risk*. At finite sample, one estimator of `P(Y | F_t)` can be much better than another. So the
   defensible null is a **comparative** one — simulator vs. matched-capacity direct forecaster on
   the *same* `F_t` — never an absolute one.
3. **The comparison must equalise `F_t` across arms, or the test is void.** If the simulator is fed
   cross-asset or order-flow context that the baseline is not, any "advantage" is just the extra
   conditioning set, and Proposition 1 says so. This is the single easiest way to fake a positive
   result and must be pre-registered against.

**The one genuine escape hatch.** Proposition 1 assumes `g` is trained on the sample. It does not
constrain prior information injected through `g`'s *structure* — market clearing, budget
constraints, no-arbitrage, impact kinematics. A structural simulator can extrapolate to states the
sample never contained, exactly as a weather model does. This is why ABM macro-forecasting is not a
contradiction. It is also precisely the capability a restricted Boltzmann machine does not have.

### 1.5 Evaluation: the field's own methodological warning

**[EMPIRICAL, and directly relevant to how the §5 experiment must be scored.]** Multiple recent
sources converge on the same point: reproducing stylized facts is necessary and nowhere near
sufficient, and visual/marginal realism is actively misleading. Kwon & Lee (arXiv:2410.09850) show
architecture-dependence of which stylized facts survive; "Beyond Visual Realism: Toward Reliable
Financial Time Series Generation" (arXiv:2601.12990, Jan 2026) reports that baseline GANs "often
appear visually consistent while failing to preserve structural statistics in a quantitative
sense"; and the systematic-review line notes measurable memorisation (elevated membership-inference
accuracy) in several generators. **Design implication:** the §5 protocol must never score the
generator on marginal fidelity. It is scored *only* on out-of-sample predictive ability, with
generator fidelity relegated to a sanity gate.

---

## 2. Area 2 — Probability-distribution transport theory

### 2.1 The toolbox, briefly

- **Optimal transport / Wasserstein.** `W_p(μ,ν)^p = inf_{π ∈ Π(μ,ν)} ∫ |x−y|^p dπ`. Metrises weak
  convergence plus `p`-th moments; the natural geometry on distributions. **PROVEN** (Villani,
  standard).
- **Entropic OT / Sinkhorn.** Add `ε·KL(π ‖ μ⊗ν)`; solvable by matrix scaling (Cuturi 2013).
  Gives the **Sinkhorn divergence**, which is what Coyle et al. (§3.3) actually train against.
- **Schrödinger bridge (SB).** The dynamic entropic problem: find the path measure closest in KL to
  a reference (usually Brownian) subject to prescribed endpoint marginals. Equivalently, `ε → 0`
  recovers OT. Modern ML treatment: De Bortoli, Thornton, Heng & Doucet, "Diffusion Schrödinger
  Bridge" (NeurIPS 2021, arXiv:2106.01357) — an approximation of Iterative Proportional Fitting
  combined with score matching, motivated by the fact that score-based diffusions require a long
  forward time to approach Gaussianity whereas the SB reaches the data distribution in *finite*
  time. Refined by Diffusion Schrödinger Bridge *Matching* (arXiv:2303.16852) and by the
  flow-matching / stochastic-interpolant family.
- **Normalizing flows.** Exact-likelihood invertible maps; still the only member of the family that
  gives a tractable density, which matters if the signal you want is a likelihood ratio.

### 2.2 The load-bearing technical point: plain Wasserstein is the *wrong* metric here

This is the most useful thing area 2 contributes, and it is a theorem, not a preference.

> **[PROVEN]** Standard Wasserstein distance on path space is **not** an adequate metric for
> dynamic decision problems. Problems that depend on *conditional* laws forward in time —
> optimal stopping, dynamic hedging, multistage utility maximisation — are in general
> **discontinuous** with respect to `W_p`, but are Lipschitz-continuous with respect to the
> **adapted (causal / nested) Wasserstein distance** `AW_p`, which restricts couplings so that
> conditional laws are couplings of conditional laws. Lineage: Backhoff-Veraguas, Beiglböck,
> Pammer and collaborators ("Adapted Wasserstein distances and stability in mathematical finance";
> "All adapted topologies are equal"; "Estimating processes in adapted Wasserstein distance",
> arXiv:2002.07261); extended to general causal graphs by Cheridito–Eckstein, *"Optimal transport
> and Wasserstein distances for causal models"* (*Bernoulli* 31(2), 2025; arXiv:2303.14085), which
> shows interventionally-robust optimisation is continuous under the `G`-causal Wasserstein
> distance and may be discontinuous under the standard one.
> **[Confidence: high on the statement; moderate on my paraphrase granularity — I read the
> abstracts and the Bernoulli record but did not read the full Backhoff-Veraguas et al. proofs.]**

**Why this matters for the user's design, concretely.** Two path distributions can be arbitrarily
close in `W_2` while their *conditional* one-step-ahead laws differ arbitrarily. A signal built
from a `W_2` gap between simulated and realised paths can therefore be identically zero exactly
when the thing you care about — the conditional law that determines the next move — has changed.
**Any transport-based signal in this design must be built on `AW_p` or a computable upper bound of
it, not on `W_p` or on a Sinkhorn divergence over unordered path samples.** This alone invalidates
the most obvious naive implementation of the user's idea.

The computable bridge exists: **Acciaio, Eckstein & Hou, "Time-Causal VAE: Robust Financial Time
Series Generator" (arXiv:2411.02947, 5 Nov 2024)** impose a causality constraint on encoder and
decoder and, verbatim, *"prove that the TC-VAE loss provides an upper bound on the causal
Wasserstein distance between market distributions and generated distributions. Consequently, the
TC-VAE loss controls the discrepancy between optimal values of various dynamic stochastic
optimization problems under real and generated distributions."* That is exactly the trainable
surrogate the design needs. **[Confidence: high on the quoted claim — abstract read verbatim from
the arXiv record; I did not verify the proof.]**

### 2.3 Schrödinger bridges applied to market data

- **Hamdouche, Henry-Labordère & Pham (arXiv:2304.05093, Apr 2023), "Generative modeling for time
  series via Schrödinger bridge."** The reference implementation of "entropic interpolation via
  optimal transport between a reference probability measure on path space and a target measure
  consistent with the joint data distribution", solved as an SDE with a *path-dependent* drift
  estimated by kernel regression or an LSTM. Validated on AR/GARCH/fBm toys and applied to **deep
  hedging on real data**. Note carefully: the abstract's stated output is *"new synthetic data
  samples of the time series"* — generation. **No forecasting claim is made anywhere.**
  **[VERIFIED — abstract read verbatim; application list from the paper record.]**
- **Successors (2026, active).** "Schrödinger bridges with jumps for time series generation"
  (arXiv:2602.20011); "Direct Estimation of Schrödinger Bridge Time-Series Drifts: Finite-Sample,
  Asymptotic, and Adaptive Guarantees" (arXiv:2605.05432); "Triangular-Reference Schrödinger
  Bridges for Time Series Generation" (arXiv:2605.27478). **[RECENT-UNVERIFIED — titles and
  framings only; I did not read these three. Flagged because arXiv:2605.05432 in particular sounds
  like it may already supply the finite-sample drift-estimation theory the §5 design would
  otherwise have to build, and it should be read before any code is written.]**
- **Guyon's martingale Schrödinger bridges** for exact joint SPX/VIX calibration are covered in
  this repo's `rough_volatility_survey.md` §3 and are the strongest existing demonstration that SB
  machinery solves a real, hard, financial distribution-matching problem. Cross-referenced rather
  than restated.

### 2.4 Where "transport toward/against the real market" becomes a precise object

The user's phrase "transporting probability distribution" is, as written, a metaphor. It has
exactly one natural formalisation, and stating it is a real contribution of this design pass:

> Let `μ̂_t` be the simulator's conditional path law over `[t, t+h]` given `F_t`, and let `ν_t` be
> the empirical path law realised over a trailing window. The **entropic bridge from `μ̂_t` to
> `ν_t`** — its optimal drift `b*_t(·)` and its entropic cost `C_ε(μ̂_t, ν_t)` — is the precise
> answer to "how far, and *in what direction*, is the real market displaced relative to the
> simulation." The scalar `C_ε` is a *magnitude* (a mis-specification / regime-drift gauge); the
> drift `b*_t` is a *signed, directional* object — and it is the drift, not the cost, that could
> conceivably carry directional information.

I could find **no paper that computes this and tests it as a predictor.** The closest neighbours
are (i) Wasserstein regime *clustering* (descriptive, unsigned), (ii) causal market simulators for
counterfactual stress testing (arXiv:2511.04469), and (iii) the SB generation line above, which
computes bridges *to* data in order to sample, never to read off a signal. **[Confidence:
moderate. This is a negative literature finding, subject to the same caveat as §1.3.]**

This — not the quantum component — is the novel corner of the user's idea.

---

## 3. Area 3 — Quantum and hybrid quantum-classical Boltzmann machines

### 3.1 What a QBM is

A quantum Boltzmann machine replaces the classical Ising energy with a transverse-field Ising
Hamiltonian on `n = n_v + n_h` qubits,

    H = − Σ_i Γ_i σ^x_i − Σ_i b_i σ^z_i − Σ_{i<j} w_ij σ^z_i σ^z_j ,

with model density matrix `ρ = e^{−H}/Z`, `Z = tr e^{−H}`, and visible marginal
`p(v) = tr(Λ_v ρ)` for `Λ_v = |v⟩⟨v| ⊗ I^{⊗ n_h}` (Amin, Andriyash, Rolfe, Kulchytskyy & Melko,
*Phys. Rev. X* **8**, 021050, 2018).

**The training difficulty, and the standard workaround.** Because `[H, Λ_v] ≠ 0`, the exact
log-likelihood gradient is not a difference of thermal expectations and cannot be estimated by
sampling alone. Amin et al. sidestep this by maximising a **lower bound**
`ℓ̃(θ) = Σ_v p_data(v) log[tr(e^{−H_v}) / tr(e^{−H})]` obtained from the Golden–Thompson
inequality, which *is* sampling-estimable. **The price is well known and is decisive here: the
bound-based gradient does not give access to the transverse-field parameters `Γ_i`, which must be
fixed by hand rather than learned.** **[Confidence: high on the mechanism, moderate on the
attribution granularity. **UNVERIFIED-SOURCE** on the PRX paper itself — journals.aps.org returned
HTTP 403. My basis is Perot (2023) Chapter 4 and Appendix C, which re-derives the QBM formalism,
the Golden–Thompson bound and the bound gradient in full (his eqs. 4.1–4.13, C.1–C.13) and cites
Amin et al. as [15] throughout. That is a verified *secondary* reading of a full re-derivation, not
a reading of the primary text; flagged accordingly.]**

### 3.2 Quantum-assisted RBM training by annealing — the actual empirical record

The pitch has always been: an RBM's negative phase needs samples from `p_θ`, contrastive divergence
approximates them badly, and a quantum annealer natively produces Boltzmann-like samples. The
record on that pitch, in order:

- **Adachi & Henderson (arXiv:1510.06356, 2015)** — the original D-Wave RBM-pretraining
  demonstration on coarse-grained MNIST. **[RECENT-UNVERIFIED / historical: I did not read it.]**
- **Benedetti et al.**, effective-temperature estimation for annealer sampling (*Phys. Rev. A* 94,
  022308, 2016) and quantum-assisted learning of hardware-embedded graphical models (*Phys. Rev. X*
  7, 041052, 2017) — the papers that established the *effective temperature* problem: the annealer
  does not sample at a known β, so β must be estimated or learned. **[UNVERIFIED-SOURCE; the
  mechanism is confirmed independently by Perot §4.1.2/§4.2.3, read in full, who solves it by
  making β a learnable parameter.]**
- **El Yazizi, Khan & Koshka (arXiv:2508.10228, Aug 2025), "Comparison of D-Wave Quantum Annealing
  and Markov Chain Monte Carlo for Sampling from a Probability Distribution of a Restricted
  Boltzmann Machine."** This is the current, and blunt, answer. They compare local-valley coverage
  of D-Wave samples vs Gibbs samples at conditions relevant to CD training. Findings, verbatim:
  D-Wave states *"belonged to a somewhat higher number of LVs than in Gibbs sampling"* but *"many
  of those local valleys differed between techniques"*; and *"no significant (desirable) increase
  in the number of the LVs has been achieved by decreasing the D-Wave annealing time."* Their
  conclusion, verbatim: *"The results of this work may explain the failure of previous
  investigations to achieve substantial (or any) improvement when using D-Wave-based sampling."*
  **[VERIFIED — abstract and findings read from the arXiv record.]**

**Summary [EMPIRICAL, high confidence]:** after a decade, quantum-annealer sampling for RBM
training has produced *no established advantage*, and the 2025 diagnostic paper explains why: the
annealer's samples are differently-distributed, not better-distributed.

### 3.3 The finance-specific evidence — read in full, including appendices

This is where the brief asked me to be careful, and where the appendix-reading discipline paid off.
There are exactly three studies that bear directly on quantum generative models for financial data.

#### (a) Coyle, Henderson, Le, Kumar, Paini & Kashefi, "Quantum versus classical generative modelling in finance" (*Quantum Sci. Technol.* 6, 024013, 2021; arXiv:2008.00691) — full PDF read

*Setup.* Same Kondratyev–Schwarz FX dataset: daily log-returns of 4 currency pairs, 1999–2019,
5,070 samples, 16-bit binary encoding (64 bits total). Problem size is a tunable tuple `(i,j)` =
(pairs, bits/pair). Models: quantum circuit **Born machine** (QCBM, hardware-efficient ansatz,
single-qubit parameterised rotations + CZ) vs a classical **RBM**, at matched trainable-parameter
count, at 4/6/8/12/28 qubits (equivalently visible nodes). Trained against a **Sinkhorn divergence**
(with MMD, adversarial and genetic-algorithm variants in the appendices). Scored by a **random-forest
discriminator error** (50 % = perfect).

*Headline claim,* verbatim from the conclusion: *"the simulated Born machine always performed at
least as well as the RBM, and in several cases outperformed it"*, with the abstract adding
*"demonstrates superior performance as the model scales"*.

*The caveat that the abstract does not contain, and that determines how much this claim is worth.*
From §3, verbatim: **"In the first instance, we choose to only train the bias terms in the RBM (the
self-loops in Figure 2) for simplicity."** And from §5: **"the weights of the RBM are chosen to be
random (but fixed) values on each instance."** The headline comparison is therefore *Born machine
vs. an RBM with frozen random weights* — a severely handicapped baseline, an RBM reduced to a
product-of-independent-Bernoullis with a random fixed coupling.

*And the appendix that partly rescues them, and partly does not.* Appendix B.3, verbatim: *"we find
training the weights has the effect of increasing convergence speed, and also increased accuracy
where training the biases only was insufficient... Interestingly, we note that the Born machine
still outperforms the 8 and 12 visible node RBMs, even when the weights are also trained... **However,
training the weights does make a large difference for 28 nodes**, as seen in Figure B3(c), so again
further investigation is needed in future work of this phenomenon."*

**Read that carefully.** The abstract's scaling claim is *"superior performance as the model
scales"*; the appendix says the classical model's handicap *matters most at the largest scale
tested*. The scaling claim and the appendix point in opposite directions. On hardware (28-qubit
Aspen-7) the Born machine reached only ~20 % discriminator error against a fully-trained 28-node
RBM, which the authors attribute to quantum errors. **My honest read: this paper does not establish
a quantum advantage for financial generative modelling; it establishes that a QCBM can match a
weight-frozen RBM at ≤12 qubits, and leaves the only fair large-scale comparison it ran
inconclusive.** **[VERIFIED — every quotation above is verbatim from the fetched PDF, main text and
appendix.]**

#### (b) Perot (2023), "Quantum Boltzmann Machines: Applications in Quantitative Finance" (arXiv:2301.13295) — full 62-page PDF read

The most thorough finance-specific study, and the one that actually trains at realistic scale.

*Setup.* Same FX family (EURUSD/GBPUSD/USDCAD/USDJPY daily log-returns, 1999–2023, 5,165 training
samples), 16 bits/pair → 64 visible units (68 with volatility-regime indicators), **30 hidden
units** — deliberately the same architecture as Kondratyev–Schwarz. Quantum model: a **bound-based
quantum RBM (BQRBM)** per Amin et al., trained on the **D-Wave Advantage 4.1**, with β treated as a
learnable parameter to sidestep the effective-temperature problem. Embedding: **94 logical qubits →
398 physical qubits, chain lengths up to 7.**

*Result,* his Table 4.2, `D_KL(p_data ‖ p_model)`, mean over 100 ensembles of 10⁴ samples:

| Currency pair | BQRBM (D-Wave) | classical RBM |
|---|---|---|
| EURUSD | 0.086 ± 0.044 | **0.010 ± 0.001** |
| GBPUSD | 0.062 ± 0.037 | **0.007 ± 0.001** |
| USDCAD | 0.064 ± 0.028 | **0.017 ± 0.002** |
| USDJPY | 0.103 ± 0.037 | **0.008 ± 0.001** |
| **Mean** | **0.079 ± 0.037** | **0.010 ± 0.001** |

**The classical RBM is ~8× better in KL, with ~35× tighter dispersion.** It also reproduces the
cross-pair correlation structure better (his Table 4.3) and the tails better (Table 4.5).

*Three further findings that matter more than the table.* All verbatim from Chapter 5:
1. *"the Advantage 4.1 is not able to sample from just any quantum Boltzmann distribution, rather
   only those that are classical Boltzmann-like in nature"* — because it cannot quench fast enough
   to freeze out dynamics.
2. Consequently he trained *"with a freeze-out point of s\* = 1, **essentially reducing the problem
   to a classical RBM trained using quantum assistance**"* — i.e. the "quantum" content was
   removed to make training work at all.
3. On cost: *"increased training times that averaged around 15 minutes per epoch... training a
   model for 100 epochs would have taken around a day, and if we wanted to fully train the models
   for all hyperparameters in our scan it would have taken weeks."*

*His own conclusion,* verbatim: *"the BQRBM was able to learn to produce synthetic data similar to
the log returns data set distribution to some extent, but **drastically underperforms the classical
RBM**... it is unclear if the results would have been significantly better given that even the
12-qubit BQRBM trained on the annealer underperforms the classical RBM."* And from the abstract:
*"there is the potential for QBMs to outperform classical RBMs **if future generation annealers
can generate samples closer to the desired theoretical distributions**."*

**[VERIFIED — every number and quotation read directly from the fetched PDF.]** Note also that
Perot read Coyle et al. and characterises them as showing *"the QCBM produces better results than
the RBM, but they mostly focus on smaller models"* — he does not appear to have noticed the
weight-freezing caveat in their §3, which I flag here as an independent finding of this survey.

#### (c) Hellstern, Maheshwari, Zaefferer, Braun & Döhler, "Variational Quantum Conditional Boltzmann Machines for Time-Series Forecasting" (arXiv:2607.24065, 27 Jul 2026)

**This paper is, essentially, the experiment the user is proposing — already run, ten days ago,
with better methodology than the earlier literature.** It must be read before any code is written.

*Setup.* Four **conditional** energy-based forecasting architectures: a classical Gaussian–Bernoulli
CRBM baseline; a hybrid quantum-classical **QCRBM** (a parameterised quantum circuit modulates the
hidden-unit logits); a fully quantum **QQRBM** (separate visible/hidden/context registers); and a
lag-feature variant. Statevector simulation (PennyLane), autoregressive one-step-ahead forecasting
with a 10-lag context window, on a Gaussian-process dataset *generated with real financial data*
and on the NARMA-10 nonlinear benchmark.

*Methodological contribution, which is why this is credible.* **Symmetric hyperparameter
optimisation** — all 13 hyperparameters, classical and quantum, get an equally thorough grid
search, explicitly to answer the Bowles–Ahmed–Schuld (arXiv:2403.07059, 2024) critique that quantum
models are usually compared against under-tuned classical baselines. Holm–Bonferroni correction
across all tests. This is exactly the kind of discipline this repo demands, applied by someone else.

*Result,* abstract verbatim:

> *"Across both regimes we find no systematic evidence of a quantum advantage at the available
> sample size: no quantum architecture improves on the best classical baseline. The fully quantum
> QQRBM and QFeatureQRBM are significantly worse, whereas the hybrid QCRBM is statistically
> indistinguishable from the strongest classical CRBM on both datasets. **A power analysis bounds
> this null result: at n = 12 only medium-to-large effects are detectable, so small advantages
> cannot be excluded.** An iso-parameter (matched-budget) comparison reaches the same conclusion:
> the classical CRBM is lowest at three of the four budgets and no CRBM-vs-QCRBM difference is
> significant at any budget."*

NARMA-10 RMSE over 12 runs: CRBM 0.056 ± 0.013, QCRBM 0.056 ± 0.014 (`p_adj` = 1.0),
QQRBM 0.119 ± 0.028 (`p_adj` = 6.3×10⁻⁵), QFeature 0.105 ± 0.009 (`p_adj` = 4.9×10⁻⁷).

They also report an empirical **barren-plateau** diagnostic: fitted gradient-variance decay base
`b̂₃ = 0.520 ± 0.013` at circuit depth 3, below the local-cost mitigation threshold `2^{−1/2} ≈
0.707` — earlier-than-predicted trainability collapse. And they note that their amplitude encoding
costs `O(2ⁿ)` two-qubit gates via Möttönen decomposition, placing it *"outside the NISQ-compatible
regime for n ≳ 10"*.

**[VERIFIED — abstract quoted verbatim from the arXiv abstract page; results table and diagnostics
read from the rendered full text. Confidence high on the abstract, moderate-high on the table
numbers, which I did not recompute.]**

*Note on the null's power.* Their honest caveat (`n = 12`, medium-to-large effects only) is exactly
the kind of limitation the commissioning brief demands this project avoid. It is *also* the reason
this null is not a proof of no-advantage. But combined with (a) and (b), the direction of the
evidence is consistent and one-sided.

#### (d) The wider quantum-finance generative record

- **Dechant, Schwander, van Drooge, Moussa, Garlaschelli, Dunjko & Tura, "Quantum generative
  modeling for financial time series with temporal correlations"** (arXiv:2507.22035; *Mach. Learn.:
  Sci. Technol.* **7**, 015027, 2026) — QGANs with quantum generators, simulator-only (full
  statevector + tensor-network approximation). They show the generated series *do* exhibit the
  desired temporal correlations, *"with the quality of each property depending on the
  hyperparameters and simulation method"* — and **claim no quantum advantage.**
  **[VERIFIED at abstract level.]**
- **Alcazar, Leyton-Ortega & Perdomo-Ortiz**, *"Classical versus quantum models in machine
  learning: insights from a finance application"* (*MLST*, 2020) — the earlier QCBM-beats-RBM
  result that Coyle et al. cite as [26] and set out to extend. **[UNVERIFIED-SOURCE — not read.
  Given what §3.3(a) uncovered about baseline handicapping in the paper that *cites* it, this one
  should be read with the same appendix-level scrutiny before it is relied on.]**
- **Claims of large advantage do exist and should be treated with suspicion until read.** e.g. a
  2026 quantum diffusion model reporting *~89 % lower Wasserstein distance* than a classical
  control (arXiv:2606.27561). **[RECENT-UNVERIFIED — not read. An 89 % improvement on a Wasserstein
  metric against an unspecified classical baseline is exactly the shape of result that §3.3(a) and
  Bowles et al. warn about; I record it as a lead to check, not as evidence.]**

### 3.4 Why no advantage is established — the structural reasons

Five, in decreasing order of how decisive they are for *this* project:

1. **Stoquasticity.** The transverse-field Ising Hamiltonian has real non-positive off-diagonal
   elements in the computational basis — it is **stoquastic**, hence *sign-problem-free*, hence its
   thermal state is precisely what Suzuki–Trotter path-integral quantum Monte Carlo samples
   classically. Coyle et al. themselves used **QxSQA, a GPGPU-accelerated simulated quantum
   annealer based on PIMC**, as their classical sampler. So the distribution a QBM defines is one a
   classical algorithm is purpose-built to sample. **[PROVEN that TFIM is stoquastic and that PIMC
   applies; HEURISTIC that this implies practical classical tractability — the 2-local stoquastic
   local-Hamiltonian problem is StoqMA-complete, and QMC thermalisation can still be exponentially
   slow, so "sign-problem-free" is not "efficient" as a theorem. I state the weaker, safe version:
   there is no *proven* separation to exploit here, and the natural classical algorithm is
   well-matched to the target.]**
2. **The annealer does not sample the distribution you asked for.** Effective temperature is
   unknown (Benedetti et al.); freeze-out truncates the anneal (Perot: only *"classical
   Boltzmann-like"* distributions reachable); embedding chains break; and `h`/`J` carry
   integrated-control-error noise. **[EMPIRICAL, high confidence.]**
3. **The bound-based gradient cannot train the quantum part.** `Γ_i` must be fixed by hand (§3.1),
   so the model's quantum degrees of freedom are hyperparameters, not learned parameters.
4. **Barren plateaus** in the gate-model route, empirically *worse* than the theoretical
   `O(2^{−n/2})` prediction in the one paper that measured it on this task (Hellstern et al.).
5. **Benchmarking asymmetry.** Bowles, Ahmed & Schuld (arXiv:2403.07059, "Better than classical?
   The subtle art of benchmarking quantum machine learning models", 2024) document the pattern:
   classical baselines under-tuned relative to quantum models, and entanglement removal frequently
   *not* degrading performance — i.e. the quantum correlations are often not the operative
   mechanism. §3.3(a) is a textbook instance found independently here.
   **[Confidence: high on the existence and thrust of the paper; moderate on the exact wording,
   which I have from search summaries rather than the full text.]**

**Honest counterweight, stated because the brief demands it.** There *is* one credible recent
result on quantum-assisted classical sampling: **Layden et al., "Quantum-enhanced Markov chain Monte
Carlo" (*Nature* 619, 2023)**, which demonstrated a speedup in mixing time for Ising sampling on
gate-model hardware. **[UNVERIFIED-SOURCE — not read; recorded because it is the strongest
counter-case and should be read before this survey's §3 conclusion is treated as settled.]** If the
QBM route is ever revisited, that is where to start — not with annealers.

---

## 4. Resource analysis on the actual hardware

Machine (given, not re-derived): AMD Ryzen 5 5500U (6 cores), **7.3 GB system RAM**, NVIDIA
**GTX 1650 mobile, 4 GB VRAM**. GTX 1650 (TU117) reference: 896 CUDA cores, 3.0 TFLOP/s FP32,
6.0 TFLOP/s FP16 (128 dedicated FP16 cores per SM — **no tensor cores**, so AMP buys throughput but
not the 8–16× a modern card gets), 4 GB GDDR5 on a 128-bit bus = **128 GB/s**. All arithmetic below
is **VERIFIED-HERE**: `research/problem8_synthetic_transport/p8_resource_arithmetic.py`.

### 4.1 The quantum ceiling — and the distinction the hypothesis conflates

The commissioning brief said "roughly 20–26 simulated qubits". **That is right for a pure state and
badly wrong for a Boltzmann machine**, and the difference is the whole story.

| object | memory law | n=13 | n=14 | n=20 | n=24 | n=26 | n=28 |
|---|---|---|---|---|---|---|---|
| statevector, complex64 | `8·2ⁿ` | 64 KB | 128 KB | 8 MB | 128 MB | 512 MB | 2.00 GB |
| **density matrix, complex64** | `8·4ⁿ` | **512 MB** | **2.00 GB** | 8 TB | 2048 TB | — | — |

Ceilings with one working copy plus one equal scratch buffer:

| budget | dtype | statevector | **density matrix** |
|---|---|---|---|
| 4 GB VRAM (3.6 usable) | complex64 | n ≤ 27 | **n ≤ 13** |
| 7.3 GB RAM (5.5 usable) | complex64 | n ≤ 28 | **n ≤ 14** |
| 7.3 GB RAM (5.5 usable) | complex128 | n ≤ 27 | **n ≤ 13** |

- A **quantum circuit Born machine** is a *pure state* → 26–27 qubits, as the brief said.
- A **quantum Boltzmann machine** is a *thermal state* `ρ = e^{−H}/Z` → you need the
  `2ⁿ × 2ⁿ` matrix (and, for exact training, its exponential/eigendecomposition at `O(8ⁿ)` cost).
  **Hard ceiling: 13–14 qubits total, visible plus hidden.**

**The comparison that settles it.** The published finance market-generator Boltzmann model
(Kondratyev–Schwarz, replicated by Perot) is **64 visible + 30 hidden = 94 units**, and Perot needed
398 physical D-Wave qubits to embed it. **This machine can exactly simulate 14 of those 94 units —
15 %.** At 13–14 total units you can encode roughly *one* variable at 8-bit precision with 5 hidden
units. That is not a market generator; it is a demonstration.

*The one honest escape hatch:* stochastic trace estimation (Hutchinson + Chebyshev/Lanczos on the
sparse `H`, which has only `O(n²)` Pauli terms) estimates `tr e^{−H}` and the required
`⟨σ^z_i⟩`, `⟨σ^z_i σ^z_j⟩` with matvecs only, pushing the reachable `n` to perhaps 20–22 at the
cost of a *biased* gradient. **[HEURISTIC — I have not benchmarked it; noted so the ceiling above
is not overstated as absolute.]**

### 4.2 Timing, and the fact that kills the quantum branch

Statevector gate application is bandwidth-bound (every gate streams the whole state in and out).
At 90 GB/s effective, hardware-efficient ansatz, 5 layers:

| n | gate | one circuit | **adjoint** grad | 2000 steps (adjoint) | 2000 steps (parameter-shift) |
|---|---|---|---|---|---|
| 20 | 0.19 ms | 0.074 s | 0.22 s | **0.1 h** | 24.7 h |
| 24 | 3.00 ms | 1.42 s | 4.27 s | **2.4 h** | 569 h |
| 26 | 11.98 ms | 6.17 s | 18.5 s | **10.3 h** | 2674 h |

Two things follow, and the first is a *positive* finding I want on the record:

- **A 24-qubit Born machine IS locally trainable — but only with adjoint differentiation.** The
  naive parameter-shift rule (2·|θ| circuit evaluations, which is what Coyle et al. and Hellstern
  et al. use) costs **133× more** and makes 24 qubits infeasible. If any quantum branch is ever
  run here, adjoint (PennyLane-Lightning) is mandatory, and that is a concrete engineering fact
  worth more than the rest of §3 combined for anyone who tries this anyway.
- **It does not help the QBM.** Adjoint differentiation is a *pure-state* technique. The thermal
  state has no such shortcut, and §4.1's `n ≤ 14` ceiling stands.

> **§4.3 — the argument that closes the quantum question.** The whole premise of quantum-assisted
> Boltzmann training is that the RBM's negative phase `⟨v_i h_j⟩_{p_θ}` is intractable and needs a
> better sampler. **At the scales reachable here, it is not intractable — it is exact.** Using
> `Z = Σ_h e^{b·h} Π_i (1 + e^{a_i + (Wh)_i})`, the exact gradient costs `2^{n_h} · n_v` flops:
>
> | `n_h` (with `n_v` = 64) | flops | time at 0.84 TFLOP/s effective |
> |---|---|---|
> | 14 | 1.05×10⁶ | 0.001 ms |
> | 20 | 6.71×10⁷ | 0.08 ms |
> | 25 | 2.15×10⁹ | 2.6 ms |
> | 30 (the published finance model) | 6.87×10¹⁰ | 82 ms |
>
> So **contrastive divergence — the approximation quantum annealing exists to replace — is
> unnecessary up to `n_h ≈ 25–30` on this laptop.** The locally-simulable QBM ceiling (`n ≤ 14`
> *total* units) sits an order of magnitude below the point where classical exactness runs out.
> **At every scale this machine can reach, there is no sampling problem left for a quantum sampler
> to accelerate.** **VERIFIED-HERE.**

That is a resource argument, not a physics argument — it says nothing about what a fault-tolerant
machine could do in 2035. But it is dispositive for the experiment being designed now.

### 4.4 Would real quantum hardware change this?

> **[Addendum pointer, 2026-08-12] This section's "No" has since been tested on real gate-model
> hardware** — an IBM Heron r2 (`ibm_marrakesh`, 156 qubits), on the user's own Kasetsart University
> account, for 34 of 600 monthly QPU-seconds. It is no longer only an argument. **See §8.** The
> conclusion is unchanged and the measured margin is *wider* than this section predicted; two things
> the pre-hardware modelling got **wrong** are recorded there rather than buried.

**No, and the brief was right to ask.** Concretely:

- **D-Wave Leap free tier: 1 minute of QPU time** (plus 20 min of *hybrid classical-quantum*
  solvers, which are not QBM samplers), trial expiring one month after signup. Perot's model took
  **~15 minutes of wall-clock per epoch**, needed ~100 epochs (~1 day) for one configuration, and
  he states a full hyperparameter scan *"would have taken weeks"*. One free minute of QPU time is
  roughly one epoch's worth of *sampling calls* at his batch sizes — **three orders of magnitude
  short** of a single trained model, before you even reach the ≥5-seed × ≥6-fold replication a
  properly-powered study needs.
- **IBM Quantum Open Plan: 10 minutes per 28-day rolling window** (with a one-time 180-minute
  promotion for active users). Gate-model, so relevant to a Born machine, not a QBM.
  **[Confidence on both tiers: moderate — read from vendor support/docs pages and secondary
  coverage in Aug 2026; free-tier terms change and should be re-checked at the moment of use.]**
- **And even with unlimited QPU time, §3.3(b) is the answer**: the one study that *had* a paid
  allocation and did embed the full 94-unit finance model got beaten 8:1 by the classical RBM.

**Where hardware access *would* change the design (stated so this is falsifiable):** if the goal
were re-run as *"can a next-generation annealer sample a genuinely quantum (`s* < 1`) Boltzmann
distribution at 94 logical qubits?"* — i.e. Perot's own stated future direction — then real hardware
is not optional, it is the entire experiment. That is a *quantum-hardware* research question, not a
market-prediction question, and it does not belong in this project.

---

## 5. Design — the falsifiable hypothesis, sized to this machine

Nothing here has been trained. This section is the deliverable: a pre-registerable protocol.

### 5.1 The three surviving mechanisms, and which the design must discriminate

Given Proposition 1, a simulator can only beat a matched direct forecaster via:

| | mechanism | available to a diffusion/flow simulator? | available to an RBM? |
|---|---|---|---|
| **M1** | **Better estimator** — the generative inductive bias (denoising, causal masking, transport regularisation) estimates `P(Y\|F_t)` with lower risk than a direct regression at this sample size | yes | yes |
| **M2** | **Functional extraction** — the predictive content sits in a *distributional functional* (conditional skew, tail asymmetry, transport displacement) that a point/quantile forecaster does not target | yes | weakly — it has no temporal conditioning |
| **M3** | **Structural extrapolation** — the simulator injects prior structure (market clearing, impact, no-arbitrage) and so generalises to states absent from the sample | **no** (learned, not structural) | **no** |

**This table is the technical verdict on the user's architecture opinion.** M3 is the only mechanism
that makes "simulation" categorically different from "forecast", and it requires a *structural*
simulator (ABM, impact model, market-clearing engine) — which is what makes ABM macro-forecasting
legitimate. Neither a diffusion model nor an RBM has it. And an RBM specifically is a *static joint
density* over a bit-vector; it has no notion of `t`, so it is the weakest candidate in the table on
M2 as well. **If the user wants the "simulation" framing to mean anything beyond "probabilistic
forecast", the architecture has to be structural, and the RBM is the wrong object.**

### 5.2 The hypothesis, stated for pre-registration

Fix an instrument, a horizon `h`, and a *single common information set* `F_t` used identically by
every arm.

- **Arm S (simulator):** conditional flow-matching / diffusion generator `μ̂_t = p_θ(· | F_t)` over
  `[t, t+h]`; signal `s_t = Φ(μ̂_t, ν_t)` where `Φ` is a pre-registered functional of the simulated
  law and the trailing realised law `ν_t` — specifically the **entropic-bridge drift** of §2.4,
  projected onto the price coordinate, with the **adapted-Wasserstein** (TC-VAE-style causal) cost
  as the magnitude companion.
- **Arm D (direct):** parameter-matched direct conditional forecaster on the same `F_t`, trained to
  the same proper scoring rule (CRPS / energy score), no generative sampling.
- **Arm E (econometric):** HAR-RV / GARCH-t conditional distribution.
- **Arm U (unconditional):** stationary block-bootstrap of historical returns — the "no
  conditioning at all" floor.

> **H0 (to be rejected):** conditional on the common `F_t`, `s_t` has **zero incremental
> out-of-sample predictive content** for the realised `h`-step outcome relative to arms D, E and U.
> Formally: in the Giacomini–White (2006) conditional-predictive-ability regression of the
> loss differential on `s_t` and a constant, all coefficients are zero; equivalently
> `ΔR²_OOS(S vs. best-of-{D,E,U}) ≤ 0`, tested by Clark–West (2007) for the nested pairs and by
> Diebold–Mariano-with-HAC for the non-nested ones.
>
> **H1:** `ΔR²_OOS > 0` at the pre-registered effect floor of §5.4, replicated across folds and
> seeds, surviving Holm–Bonferroni across the arm comparisons.

**Why Giacomini–White and not plain Diebold–Mariano:** GW is derived for *possibly-misspecified*
models, does not require convergence of parameter estimates (so it handles the nested S-vs-D
comparison without the West (1996) correction), and — critically here — permits a **conditional**
objective, so the test can ask *"is the simulator better in the states where its transport
divergence is large?"* rather than only on average. That conditional form is the natural way to
test M2. **[Confidence: high — this is standard econometrics, Giacomini & White, *Econometrica*
74(6), 2006; Clark & West, *J. Econometrics* 138(1), 2007.]**

**Mandatory anti-fooling clauses, drawn from this repo's own scar tissue:**
1. **Equalise `F_t` across every arm** (Proposition 1, consequence 3). Any feature available to S
   must be available to D.
2. **Test the series that generates the decision, not the series you fitted.** (`SYNTHESIS.md`,
   2026-08-06: the problem-7 test deleted the increment that carried the entire signal.) Here that
   means the OOS score must be computed on the *tradeable* mid-to-mid return over exactly the
   window the signal claims to lead, with no re-basing, no gap deletion, no session stitching.
3. **A control exonerates only the features it actually varies.** The synthetic-null control must
   differ from the data in the *specific* dimension being claimed, not merely be "a plausible
   surrogate".
4. **Freeze the protocol, the seeds, and the decision rule before any OOS number is computed**, and
   commit the frozen file — as was done for problem 7.
5. **Report the martingale placebo.** Problem 7's by-product: on a martingale placebo the realised
   rate *improves* with training span 66.5 % of the time. Run the identical pipeline on a
   sign-shuffled / phase-randomised surrogate and report its `ΔR²_OOS` distribution as the actual
   null, rather than trusting the asymptotic one.

### 5.3 Architecture, sized to the hardware

Deliberately small, because the signal-to-noise ratio is tiny and the failure mode is
over-parameterisation, not under-capacity.

- **Backbone:** dilated causal TCN, `C = 128` channels, kernel 3, 24 layers, context `L = 240`
  minutes, horizon `H = 60` minutes, `d ≈ 6` channels (log-return, realised vol, signed-volume
  proxy, plus the parent project's overlay indicators). **≈ 1.25 M parameters.**
- **Generative head:** **conditional flow matching** (deterministic ODE, 8 Euler steps at sampling
  time) rather than a 50–1000-step DDPM. Reason: sampling cost dominates the budget (§5.5), and
  8 steps vs 50 is a 6× saving on the dominant term.
- **Causality constraint:** encoder/decoder masked so the induced coupling is causal, giving the
  Acciaio–Eckstein–Hou upper bound on the adapted Wasserstein distance (§2.2). **This is not
  optional decoration** — it is what makes the transport signal in §2.4 mean what it claims.
- **Explicitly NOT in the design:** any Boltzmann machine, quantum or classical. §4.3 and §5.1.
- **Memory:** weights + Adam states 19 MB; activations at batch 128 ≈ 450 MB; peak well under
  1.5 GB. **4 GB VRAM is not the binding constraint.** **VERIFIED-HERE.**

### 5.4 Statistical power — the part that determines whether this is worth doing

Non-overlapping 60-minute events on a 24×5 instrument: **6,240 per year.** Required effective
sample to detect a signal-return correlation `ρ` at 80 % power, Holm-corrected `α = 0.0125`
(4 arm comparisons):

| `ρ` | OOS `R²` | n at α=.05 | n at α=.0125 |
|---|---|---|---|
| 0.050 | 0.250 % | 3,140 | 4,460 |
| 0.030 | 0.090 % | 8,721 | 12,390 |
| 0.020 | 0.040 % | 19,622 | 27,878 |
| 0.015 | 0.022 % | 34,884 | 49,560 |

Detectable `ρ` by OOS span, with a 0.6 serial-dependence haircut on effective `n`:

| OOS span | events | detectable `ρ` (no haircut) | detectable `ρ` (0.6 haircut) |
|---|---|---|---|
| 1 yr | 6,240 | 0.042 | 0.055 |
| 2 yr | 12,480 | 0.030 | 0.039 |
| 4 yr | 24,960 | 0.021 | 0.027 |
| **6 yr (walk-forward, all folds pooled)** | **37,440** | **0.017** | **0.022** |

**Conclusion: this experiment is compute-limited in wall-clock but *not* data-limited in power.**
A 6-year walk-forward on M1 data reaches `ρ ≈ 0.022` — comfortably inside the range where genuine
short-horizon predictability is reported. **VERIFIED-HERE.**

### 5.5 Compute budget, and the honest cloud decision

Assumptions (all in the script, all adjustable): 0.84 TFLOP/s *effective* (2.8 TFLOP/s peak × 30 %
utilisation — small 1-D convs, no tensor cores); 2.12 GFLOP per fwd+bwd sample; 100 epochs ×
60,000 windows per run; 6 walk-forward folds × 5 seeds × 2 GPU-heavy arms = **60 training runs**;
OOS sampling 6,200 events × 256 paths × 8 solver steps per fold-seed.

| item | GTX 1650 |
|---|---|
| one training run | 4.2 h |
| training, 60 runs | **253 GPU-h** |
| OOS sampling, 30 fold-seeds | **89 GPU-h** |
| **total** | **342 GPU-h ≈ 14.2 days continuous** |

| platform | speedup | GPU-h | cost |
|---|---|---|---|
| GTX 1650 mobile, 4 GB | 1× | 342 | $0 (14 days, plus thermal throttling on a laptop) |
| **RunPod RTX 4090, 24 GB** | ~15× | **23** | **$8–16** |
| RunPod RTX A5000, 24 GB | ~8× | 43 | $9–15 |

> **Verdict, stated as the brief demanded — quantified, not "more compute would help":**
> **4 GB VRAM is sufficient. The model needs <1.5 GB and would fit in a 2 GB card.** Cloud is
> nonetheless the right call, for two reasons that have nothing to do with capacity: (i) **60
> independent training runs** are needed for the seed × fold replication that makes the null
> properly powered, and 14 days of uninterrupted laptop GPU is not a realistic serial dependency
> for an iterative research loop; (ii) a 24 GB card lets 4 configurations run **concurrently**,
> turning the debug cycle from days into hours. **Specify: one RunPod RTX 4090 24 GB (or A5000
> 24 GB), ~40–80 GPU-hours budgeted including re-runs and failed configurations, ≈ $20–60 total.**
> An 80 GB A100/H100 tier is **not** required and would be wasted money — there is no model here
> that needs it. **VERIFIED-HERE.**

Note also the *tighter* local constraint: **7.3 GB system RAM**, which is fine for the M1 data
itself (2.2 M bars × 12 float32 ≈ 107 MB) but not for retaining raw OOS paths (6,200 events × 256
paths × 60 steps × 4 B ≈ 381 MB *per fold-seed*). Store pre-registered functionals only, or memmap.

### 5.6 The criterion the brief demands, and the uncomfortable arithmetic

The instruction was: *"no partial complete unless are validated that is failed to reject"* — the
experiment must reach a real reject-or-fail-to-reject verdict, properly powered. §5.4 shows that is
achievable. But there is a second criterion that must be reported **separately and never conflated
with the first**:

| `ρ` | expected edge per 60-min trade (σ ≈ 0.12 %) | vs 1–3 bp round-trip cost |
|---|---|---|
| 0.02 | 0.24 bp | not tradeable |
| 0.05 | 0.60 bp | not tradeable |
| 0.10 | 1.20 bp | not tradeable |
| 0.25 | 3.00 bp | marginal at best |

**The statistically detectable range (`ρ` ≈ 0.02–0.04) is an order of magnitude below the
economically viable range (`ρ` ≳ 0.25).** This is the same wall the parent `xauusd_system` project
hit in its Phase 1/2 cost analysis and the same one problem 7's applied test hit. It is not a
reason not to run the experiment — a scientific rejection of H0 would be a real and publishable
finding about market structure — but it *is* a reason to pre-register the two verdicts separately:
**(A)** does the transport signal carry incremental predictive information (scientific), and
**(B)** does it survive costs (economic). Answering (A) "yes" and (B) "no" is the single most likely
outcome and must be pre-committed as a *valid, complete* result, not a partial one. **VERIFIED-HERE.**

---

## 6. Honest verdict on the commissioning hypothesis

Broken into its three claims, because they have three different answers.

**(1) "Synthetic trading market simulation can be a lead indicator."**
**Ill-posed as stated, and provably so** (Proposition 1, §1.4). A simulator trained on and
conditioned on `F_t` is a function of `F_t`; it cannot lead it. This is not a gap in the literature
— it is why the market-generator and forecasting literatures are formally disjoint (§1.2), a
scoping decision made independently by the field's position paper and its largest systematic review.
**Well-posed restatement:** "does a transport-regularised conditional generative simulator produce
a *distributional functional* with incremental out-of-sample predictive content over a
matched-capacity direct forecaster on the same information set?" That version is testable, and §5
tests it.

**(2) "By transporting probability distribution."**
**This is the good part of the idea, and it is genuinely novel.** Two findings support it: the
adapted/causal Wasserstein theory says plain `W_p` is the *wrong* metric for exactly this problem
(§2.2, a theorem, not a taste), which means the naive implementation would fail for a reason nobody
would have diagnosed; and the entropic bridge from the simulated conditional law to the realised
trailing law (§2.4) is a precise, computable, *signed* object that — as far as I can find —
**nobody has tested as a predictor.** The machinery all exists (Hamdouche–Henry-Labordère–Pham for
the bridge, Acciaio–Eckstein–Hou for the causal bound, De Bortoli et al. for the solver). The
question has not been asked. This is where the novelty is.

**(3) "Using a hybrid quantum-classical restricted Boltzmann machine."**
**Validated and rejected — recommend against, on four independent grounds**, and I want to be
direct because the user asked for independent validation of their own opinion rather than
agreement:
- *Empirical:* the only finance-specific study at realistic scale (Perot 2023, 94 logical qubits on
  D-Wave Advantage 4.1) reports the **classical RBM ~8× better in KL**; the one study claiming an
  advantage (Coyle et al. 2021) got it against an **RBM with frozen random weights**, and its own
  Appendix B.3 concedes that training the weights *"does make a large difference for 28 nodes"* —
  i.e. at the largest scale, where the headline scaling claim lives.
- *Pre-empted:* Hellstern et al. (arXiv:2607.24065, 27 Jul 2026) have already run conditional
  quantum Boltzmann machines for time-series forecasting with **symmetric hyperparameter tuning**
  and found *"no systematic evidence of a quantum advantage"*; the hybrid variant was statistically
  indistinguishable from the classical CRBM and the fully-quantum ones were significantly worse.
  This is exactly the sort of "a very recent paper already did part of this" that this repo has
  caught before, and it is why the brief's citation-first discipline exists.
- *Structural:* an RBM is a static joint density over a bit-vector with no notion of time. It
  forecloses mechanism **M3** entirely and is weak on **M2** (§5.1). It cannot be the object that
  makes "simulation" mean more than "forecast".
- *Resource:* on this machine an exact QBM caps at **13–14 qubits** against the published finance
  model's 94, while the classical RBM's negative phase is **exactly computable to `n_h ≈ 30`** —
  so at every reachable scale there is **no sampling problem left for a quantum sampler to
  accelerate** (§4.3). Real hardware does not fix this: D-Wave Leap's free minute is ~3 orders of
  magnitude short of one trained model, and the one study that had a paid allocation lost to
  classical anyway.

**Recommended substitution.** Keep (2), drop (3), restate (1). The design in §5 is what the user's
instinct looks like once it is made well-posed: a small, causally-constrained, transport-regularised
conditional generator, whose *bridge displacement against the realised market* is the signal, tested
by Giacomini–White against a matched direct forecaster on an identical information set, over a
6-year walk-forward with ~37,000 non-overlapping events, at a cost of ~$20–60 of rented GPU. That
experiment is honest, properly powered, novel in its signal construction, and reaches a real verdict
either way.

---

## 7. What this survey could not establish (open, and stated precisely)

1. **The negative literature findings in §1.3 and §2.5 are search-based, not exhaustive.** I found
   no work testing a simulation-vs-realised transport displacement as a predictor. That is
   absence-of-evidence over English arXiv/journal sources; practitioner grey literature was not
   searched, and a bank research note doing exactly this would not surface.
2. **Three primary sources I could not read and that bear on load-bearing claims:** Amin et al.
   *PRX* 8, 021050 (403 from APS — basis is Perot's full re-derivation); Kondratyev & Schwarz 2019
   (gated — basis is two independent replications); Alcazar–Leyton-Ortega–Perdomo-Ortiz *MLST* 2020
   (the earlier QCBM-beats-RBM result, which, given what §3.3(a) found, deserves the same
   appendix-level scrutiny before anyone relies on it).
3. **arXiv:2605.05432** ("Direct Estimation of Schrödinger Bridge Time-Series Drifts: Finite-Sample,
   Asymptotic, and Adaptive Guarantees", May 2026) is unread and may already contain the drift
   estimation theory §5's signal construction would otherwise need. **Read it first.**
4. **arXiv:2606.27561** claims ~89 % Wasserstein improvement for a quantum diffusion model over a
   classical control. Unread. If that claim survives an appendix-level read against a *properly
   tuned* classical baseline, §3's conclusion needs revising. If it does not, it is another instance
   of the Bowles et al. pattern. Either way it is the single highest-value verification target left.
5. ~~**Layden et al., *Nature* 619 (2023), quantum-enhanced MCMC** — unread, and the strongest
   existing counter-case to §3.4's conclusion.~~ **CLOSED 2026-08-12 for this task class only.**
   Their proposal kernel was implemented, verified against exact enumeration to machine precision,
   and run on a real 156-qubit IBM Heron; it loses to a block-Gibbs sweep on the market-generator
   RBM at the scale where ground truth exists. **See §8.** It remains open — and is *not* refuted —
   for the hard, frustrated Ising instances their paper actually claims advantage on.
6. **The stoquasticity argument (§3.4.1) is stated in its weak form on purpose.** "Sign-problem-free"
   is not a theorem of efficiency — StoqMA-completeness and exponential QMC thermalisation times
   are both real. Sharpening this into a genuine no-go for QBM-based generative modelling of
   financial data would be a real (and hard) piece of mathematics, and is the one place in this
   survey where an actual theorem might be available.
7. **`Φ`, the functional in §5.2, is specified as "entropic-bridge drift projected onto the price
   coordinate", but its estimator's finite-sample bias is unanalysed.** Given problem 7's result
   that estimation error in an optimal-policy setting can be entirely first-order-free by the
   envelope theorem, and entirely *not* free elsewhere, this deserves the same treatment before the
   protocol is frozen.

---

## 8. Addendum (2026-08-12) — §4.4 tested on real quantum hardware

*Added after the survey was otherwise frozen. Full pre-registration and results:
`notes/problem8_synthetic_market_transport/nisq_validation_design.md`; code and raw shot data:
`research/problem8_synthetic_transport/nisq/`. This section reports only what was measured.*

§4.4 answered *"would real quantum hardware change this?"* with **"No"**, on a resource argument.
§7.5 recorded the one serious counter-case — **Layden et al., *Nature* 619, 282 (2023)**,
quantum-enhanced MCMC — as *unread*. Both have now been closed empirically, on the user's own IBM
Quantum account, at a cost of **34 of 600 monthly QPU-seconds**.

**What was run.** The Layden proposal kernel `U(γ,t) = A·B·A` (`A = ⊗ᵢ RX(γt)`, `B` the diagonal
energy phase) was implemented as an actual circuit for a 13-unit market-generator RBM
(`n_v = 9`, `n_h = 4`, complete bipartite, trained by the *exact* log-likelihood gradient on 400 000
encoded BTCUSDT-perp 1-minute log returns) — 13 units being the exact-representation ceiling §4.1
identified, i.e. the largest instance where the full `2ⁿ` Gibbs measure is available as ground truth.
Routed onto a 13-qubit line by a bipartite swap network at **106 CZ / CZ-depth 34** (the topology-blind
alternative needs 78 blocks; the bipartite structure needs exactly 36). One job, six circuits,
20 000 shots each, `ibm_marrakesh` (Heron r2), job `d9tm50ntfhrs73du5qq0`, submitted once, no re-runs.

**The question was settled before the hardware, by exact enumeration.** Absolute spectral gaps over
all `2¹³` states:

| sampler | gap | relaxation steps |
|---|---|---|
| **block Gibbs sweep — what RBM training actually uses** | **0.035590** | **28.1** |
| quantum, best fixed `(γ=0.6, t=2.0)`, tuned against the exact target | 0.023300 | 42.9 |
| **quantum, MEASURED on `ibm_marrakesh`** | **≤ 0.019422 ± 0.000689** | **≥ 51.5** |
| uniform-proposal independence Metropolis | 0.013101 | 76.3 |
| quantum, Layden's *actual* randomised-`(γ,t)` mixture | 0.012624 | 79.2 |

The steel-manned quantum kernel — `(γ,t)` chosen with exact knowledge of the target, which is not an
available move in practice — already loses by 1.53× in iteration count, each iteration being a
106-CZ circuit plus a ~257 µs shot cycle against 36 multiply-adds. And the *entire* range hardware
noise can move it across is `[0.013101, 0.023300]`, because the global-depolarizing limit of the
quantum kernel **is** the uniform-proposal sampler; both ends are below the classical baseline. So
no hardware outcome could have flipped the sign, and that was stated in writing before submission.

**What the hardware added.** The read-out was an escape rate `ε(s₀)`, whose sample mean is unbiased
under any noise channel, converted through the standard variational bound
`gap ≤ ε(s₀)/(1−π(s₀))`. Measured **0.019422 ± 0.000689** at the bound-optimal state, against
**0.035590** for block Gibbs — **23.5 σ below**, versus 17.7 σ pre-registered, and inside the
noise-reachable window fixed by exact enumeration beforehand. All four primary states and the Layden
randomised draw land below the classical baseline.

**Two things the pre-hardware modelling got wrong, which are the transferable findings:**

1. **An Aer noise model built from IBM's own published calibration is optimistic by 2–3×.** The
   mirror control (`U·U†`, whose ideal output is one bitstring, model-free) returned
   `P(s₀) = 0.19115` where the calibration-derived simulation predicted `0.3052`; the effective
   per-CZ infidelity is **0.00737 against a calibrated 0.00233**. Substituting the *measured*
   penalty into §4.2's extrapolation drags the published `K(64,30)` finance RBM's surviving
   amplitude from `1.4e−6` to **`3.1e−19`** — thirteen orders of magnitude harsher than a
   calibration-based estimate. *(Attribution caveat: that effective rate absorbs single-qubit and
   idle-decoherence loss as well as CZ error; removing the calibrated SX contribution alone brings
   it to 2.89×. The order-of-magnitude conclusion is unaffected — `1.2e−17`.)*
2. **The global-depolarizing description of the device fails.** Circuit depth is identical across
   `(γ,t)` — only angles change — so a depolarizing device must report the same `λ`. It does not
   (0.399 vs 0.476 by XEB, an 8.3-SE split), and XEB and MLE disagree by up to 0.194. This matters
   beyond bookkeeping: **global depolarizing noise is exactly the regime in which Layden's chain
   stays correct.** Outside it, the noise biases the chain's stationary law rather than merely
   slowing it — and the predicted signature is present, a mean Hamming-weight shift of **−0.371
   bits**, negative on every circuit, which depolarizing noise cannot produce. Readout asymmetry
   accounts for only ~15 % of it; the rest is `T1` during the circuit. Readout-error *mitigation*
   cannot repair this, because a Metropolis proposal must be an actual drawn bitstring and
   mitigation corrects histograms.

**What this does and does not establish.** It does **not** refute Layden et al., whose claim is
about *hard* Ising instances; an `n_h = 4` bipartite RBM is an easy one, and easy for a structural
reason rather than an accidental one. What it establishes is narrower and is what §4.4 needed: *for
the market-generator RBM task class, at the scale where ground truth exists, the quantum proposal
kernel is slower than the classical sampler it would replace, on real 156-qubit hardware.* One
further caveat, stated because the design document states it a notch too strongly: the *estimator*
of `ε` is assumption-free, but its *conversion into a gap bound* assumes the proposal is symmetric —
which finding (2) shows it is not on hardware. That does not rescue the quantum route (an asymmetric
proposal makes the algorithm incorrect, which is worse than slow), but the hardware number is best
read as "a bound under the algorithm's own correctness assumption" rather than as fully
assumption-free.

**Status: VERIFIED-HERE.** Independently re-checked 2026-08-12 by a separate adversarial pass: the
exact Gibbs measure and `(f,J)` re-derived from `(W,a,b)` by Walsh recovery (max deviation `1e−15`);
the block-Gibbs gap recomputed from conditionals read out of the exact `2¹³` joint table with its
spectrum taken via the `16×16` matrix rather than the `512×512` one, plus power iteration
(0.035590 by all three routes); the quantum and uniform gaps rebuilt from a batched
statevector construction (0.023300 / 0.013101); proposal symmetry confirmed at `|Q−Qᵀ| = 1.1e−16`;
the hardware bound recomputed outcome-by-outcome from the raw shot file (0.019422 ± 0.000689);
the six circuits **pulled back from IBM as executed** and statevector-verified against the exact
kernel at worst-case TV `8.7e−15`; and the committed shot histograms re-fetched from IBM and found
**bit-identical**. The account shows **exactly one job ever submitted**, 34 s charged, 566 s
remaining.

---

## References (as read)

Read in full, primary text — **VERIFIED**:
- Assefa, Dervovic, Mahfouz, Balch, Reddy & Veloso, *Generating synthetic data in finance:
  opportunities, challenges and pitfalls*, NeurIPS 2019 wksp / ICAIF 2020.
- Coyle, Henderson, Le, Kumar, Paini & Kashefi, *Quantum versus classical generative modelling in
  finance*, Quantum Sci. Technol. **6**, 024013 (2021); arXiv:2008.00691 (main text + Appendices
  A, B).
- Meldrum, Suleiman, Rabhi & Alibasa, *New Money: A Systematic Review of Synthetic Data Generation
  for Finance*, arXiv:2510.26076.
- Perot, *Quantum Boltzmann Machines: Applications in Quantitative Finance*, arXiv:2301.13295
  (MSc thesis, 62 pp., full).

Read at abstract/rendered-full-text level — **verified quotations, unre-derived numbers**:
- Acciaio, Eckstein & Hou, *Time-Causal VAE*, arXiv:2411.02947.
- Bühler, Horvath, Lyons, Pérez Arribas & Wood, *A Data-driven Market Simulator for Small Data
  Environments*, arXiv:2006.14498.
- Cheridito & Eckstein, *Optimal transport and Wasserstein distances for causal models*,
  Bernoulli **31**(2), 2025; arXiv:2303.14085.
- Cho, Kim, Ban, Koo & Kim, *Diffolio*, arXiv:2511.07014v2.
- Cont, Cucuringu, Xu & Zhang, *Tail-GAN*, arXiv:2203.01664v4.
- Dechant, Schwander, van Drooge, Moussa, Garlaschelli, Dunjko & Tura, *Quantum generative modeling
  for financial time series with temporal correlations*, MLST **7**, 015027 (2026);
  arXiv:2507.22035.
- El Yazizi, Khan & Koshka, *Comparison of D-Wave Quantum Annealing and MCMC for Sampling from an
  RBM*, arXiv:2508.10228.
- Hamdouche, Henry-Labordère & Pham, *Generative modeling for time series via Schrödinger bridge*,
  arXiv:2304.05093.
- Hellstern, Maheshwari, Zaefferer, Braun & Döhler, *Variational Quantum Conditional Boltzmann
  Machines for Time-Series Forecasting*, arXiv:2607.24065 (27 Jul 2026).
- Kwon & Lee, *Can GANs Learn the Stylized Facts of Financial Time Series?*, arXiv:2410.09850.
- Wiese, Knobloch, Korn & Kretschmer, *Quant GANs*, Quantitative Finance **20**(9), 2020;
  arXiv:1907.06673.

Cited but **not read** — **UNVERIFIED-SOURCE**, flagged in §7:
- Adachi & Henderson, arXiv:1510.06356. — Alcazar, Leyton-Ortega & Perdomo-Ortiz, MLST 2020. —
  Amin, Andriyash, Rolfe, Kulchytskyy & Melko, *Phys. Rev. X* **8**, 021050 (2018) (403; basis =
  Perot Ch. 4 + App. C). — Backhoff-Veraguas, Bartl, Beiglböck & Eder, *Adapted Wasserstein
  distances and stability in mathematical finance* / arXiv:2002.07261. — Benedetti et al.,
  *Phys. Rev. A* **94**, 022308 (2016); *Phys. Rev. X* **7**, 041052 (2017). — Bowles, Ahmed &
  Schuld, arXiv:2403.07059. — Clark & West, *J. Econometrics* **138**(1), 2007. — Cuturi, NeurIPS
  2013. — De Bortoli, Thornton, Heng & Doucet, NeurIPS 2021; arXiv:2106.01357. — Giacomini & White,
  *Econometrica* **74**(6), 2006. — Horvath, Issa & Muguruza, arXiv:2110.11848. — Kondratyev &
  Schwarz, SSRN 3384948 / *Risk* 2019 (gated). — Layden et al., *Nature* **619** (2023). —
  Poledna, Miess & Hommes, *Economic Forecasting with an Agent-based Model*. — arXiv:2511.04469,
  2601.12990, 2602.20011, 2605.05432, 2605.27478, 2606.27561, 2404.03523, 2303.16852.

Verification script for every quantitative claim in §4 and §5:
`research/problem8_synthetic_transport/p8_resource_arithmetic.py`.
