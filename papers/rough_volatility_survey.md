# Rough Volatility: State of the Art, Controversies, and Open Problems

Literature survey, 2026-08-01. Part of the market-dynamics-research repo (see README for scope).

Labeling convention (per repo discipline):
- **[PROVEN]** — rigorous theorem, published, assumptions stated.
- **[EMPIRICAL]** — robustly replicated data finding; interpretation may still be disputed.
- **[DISPUTED]** — active published disagreement; both sides represented.
- **[OPEN]** — genuinely open mathematical problem.
- **[RECENT-UNVERIFIED]** — 2025–2026 preprint claims not yet independently checked; treat with care.

---

**ERRATUM (2026-08-02, added after `notes/problem2_hawkes_exponent_gap/attempt1.md` + its
adversarial verification):** every claim below that the core Jaisson-Rosenbaum 2016 (arXiv
1504.03100) scaling-limit theorem *requires* α ∈ (1/2, 1) is **wrong**, confirmed by direct
verbatim re-reading of the source. JR2016's Theorem 3.1 (the integrated/counting-process
scaling limit to a rough fractional diffusion) holds for **all** α ∈ (0,1) — it is Theorem
3.2, which addresses only the *spot*-intensity derivative's differentiability/regularity,
that needs α &gt; 1/2. The genuinely open residual problem for α ≤ 1/2 is narrower than this
survey posed it (spot-process behavior and estimator interpretation, not the existence of a
meaningful integrated limit) — see the attempt file for the corrected scoping and the results
obtained under it. Left the body below unedited (rather than silently rewritten) so the error
and its correction are both on the record.

## 0. Executive summary

1. The *statistical signature* of roughness (apparent Hurst H ≈ 0.05–0.15 in realized-volatility
   scaling) is among the most replicated stylized facts of the last decade. Whether it reflects
   roughness of the *latent spot volatility* — as opposed to an estimation artifact plus
   multi-scale mean reversion — is a genuine, unresolved, published dispute. The strongest
   recent formal evidence (a JASA 2025 nonparametric test robust to noise and jumps) favors
   roughness at high frequency; the strongest identification critiques (Cont–Das, Shi–Yu,
   Fukasawa et al.'s own simulations) remain unrefuted at daily scales.
2. There *is* a rigorous microstructural derivation of rough volatility (nearly-unstable
   heavy-tailed Hawkes limits, Jaisson–Rosenbaum 2016; El Euch–Fukasawa–Rosenbaum 2018), but
   its key hypothesis — kernel tail exponent α ∈ (1/2, 1) — sits *outside* the empirically
   estimated range for real order flow (α ≈ 0.15–0.45). The derivation is a conditional
   theorem, not an empirically closed explanation. This gap is under-discussed and concrete.
3. The joint SPX/VIX calibration problem is **solved as an exact-fit engineering problem**
   (Guyon's nonparametric martingale Schrödinger bridges, discrete and continuous time) and
   **solved to within bid-ask by several parametric continuous-time models** — of which some
   are rough (quadratic rough Heston) and some are explicitly *not* rough (quintic OU,
   Gaussian polynomial, path-dependent-vol models). What remains open is structural theory:
   no theorem characterizes which model classes can or cannot jointly calibrate, and
   roughness is demonstrably not necessary for it.
4. Well-posedness of rough-volatility SDEs is only half-settled: weak existence/uniqueness
   for the affine (rough Heston) class is proven; **strong (pathwise) uniqueness for the
   Volterra square-root equation is open**, with the best known Hölder-vs-kernel-singularity
   tradeoff strictly excluding the rough Heston case. Sharp open problems in Section 5.

---

## 1. Background: the claim and the model zoo

**The empirical claim.** Gatheral, Jaisson & Rosenbaum, "Volatility is rough" (arXiv 2014;
*Quantitative Finance* 18(6), 2018): for many indices/assets, the q-th absolute moment of
log-realized-volatility increments scales as m(q, Δ) ∝ Δ^{qH} with H ≈ 0.1, and increment
distributions are near-lognormal at all lags. They propose the RFSV model — log σ_t a
fractional Ornstein–Uhlenbeck process driven by fBm with H ≈ 0.1 and slow mean reversion —
and document better volatility forecasts than AR/HAR/GARCH baselines.

**Main model classes.**
- *Rough Bergomi* (Bayer–Friz–Gatheral, *QF* 2016): v_t = ξ_0(t) E(η W_t^H), lognormal,
  non-Markovian, non-affine; 3 parameters fit SPX smiles well; ATM skew ~ τ^{H−1/2}.
- *Rough Heston* (El Euch–Rosenbaum): Volterra square-root variance
  V_t = V_0 + ∫_0^t K(t−s) (λ(θ−V_s) ds + ν √V_s dW_s), K(t) = t^{H−1/2}/Γ(H+1/2).
  Affine: characteristic function via a fractional (Volterra–)Riccati equation
  (*Mathematical Finance* 2019); perfect hedging with the forward variance curve
  (*Annals of Applied Probability* 2018).
- *Brownian semistationary / decoupled models* (Bennedsen–Lunde–Pakkanen, *J. Financial
  Econometrics* 2022): decouple short-lag roughness from long-lag persistence; empirical
  evidence for both, across ~2000 US equities.
- *Quadratic rough Heston* (Gatheral–Jusselin–Rosenbaum 2020): V_t = a(Z_t − b)² + c with Z
  a rough weighted average of past returns — rough vol + Zumbach (price-feedback) effect.

---

## 2. What is rigorously proven

### 2.1 Microstructural scaling limits (Hawkes route)

- **[PROVEN]** *Light-tail case → classical Heston.* Jaisson–Rosenbaum, "Limit theorems for
  nearly unstable Hawkes processes" (*Ann. Appl. Probab.* 25(2), 2015): Hawkes processes with
  kernel L¹-norm a_T ↑ 1 (near-criticality) and light-tailed kernel converge, after rescaling,
  to integrated CIR dynamics. Endogeneity alone gives you stochastic volatility, not roughness.
- **[PROVEN]** *Heavy-tail case → rough.* Jaisson–Rosenbaum, "Rough fractional diffusions as
  scaling limits of nearly unstable heavy-tailed Hawkes processes" (*Ann. Appl. Probab.* 26(5),
  2016; arXiv 1504.03100): if the kernel tail is φ(x) ~ K x^{−(1+α)} with **α ∈ (1/2, 1)**, and
  criticality is approached at a rate tied to α, the rescaled intensity converges in law to a
  *fractional CIR-type process* with Hurst parameter **H = α − 1/2 ∈ (0, 1/2)**. This is the
  core rigorous "microstructure ⇒ roughness" theorem.
- **[PROVEN]** *Full market model → rough Heston with leverage.* El Euch–Fukasawa–Rosenbaum,
  "The microstructural foundations of leverage effect and rough volatility" (*Finance &
  Stochastics* 22, 2018; arXiv 1609.05177): a multivariate Hawkes tick-by-tick model encoding
  (i) high endogeneity, (ii) no statistical arbitrage, (iii) buy/sell asymmetry from metaorder
  splitting, (iv) heavy-tailed self-excitement, converges after rescaling to the rough Heston
  model, with the leverage correlation generated endogenously by (iii).
- **[PROVEN]** *No-arbitrage route.* Jusselin–Rosenbaum, "No-arbitrage implies power-law market
  impact and rough volatility" (*Mathematical Finance* 2020; arXiv 1805.07134): in a linear
  market-impact setting, absence of arbitrage from metaorder execution essentially forces
  power-law impact and volatility with H close to 0. A second, independent rigorous strand.
- **[PROVEN]** *Zumbach/quadratic extensions.* Dandapani–Jusselin–Rosenbaum, "From quadratic
  Hawkes processes to super-Heston rough volatility models with Zumbach effect" (*QF* 2021):
  quadratic Hawkes microstructure yields, in the limit, super-Heston rough models of the type
  underlying quadratic rough Heston.
- **[RECENT-UNVERIFIED]** Extensions replacing Hawkes by INAR(∞) arrays (arXiv 2403.11773,
  2024) and bivariate nearly-unstable Hawkes limits (arXiv 2605.03703, 2026) — the limit-theorem
  technology is active and being generalized.

**The honest caveat [DISPUTED as an *explanation*].** These are conditional theorems: *if*
order flow is nearly critical with kernel tail exponent α ∈ (1/2, 1), *then* rough volatility
with H = α − 1/2 emerges. Empirically (Hardiman–Bercot–Bouchaud 2013, *Eur. Phys. J. B*;
Hardiman–Bouchaud, *Phys. Rev. E* 90, 2014, arXiv 1403.5227): branching ratio ≈ 1 is supported
(≥95% endogeneity, itself somewhat model-sensitive), but the fitted kernel decays like
t^{−1.15} at short times crossing to t^{−1.45} — i.e. **α ≈ 0.15–0.45, below the (1/2, 1)
window the theorem requires**. Taking the theorem's map at face value on empirical α would
give H = α − 1/2 < 0 ("hyper-rough"), outside the proven regime. So: a rigorous derivation
exists, but its hypotheses have not been cleanly verified on data, and the empirically
estimated exponents sit outside the proven parameter window. Roughness-from-microstructure is
best described as *rigorously derived under stylized assumptions, not yet an empirically
closed-loop explanation*. (See open problem P2.)

### 2.2 Well-posedness of rough volatility SDEs

- **[PROVEN]** *Weak theory for the affine class.* Abi Jaber–Larsson–Pulido, "Affine Volterra
  processes" (*Ann. Appl. Probab.* 29(5), 2019): for Volterra square-root processes (incl.
  rough Heston kernel), existence of a continuous nonnegative weak solution, uniqueness in
  law, and the exponential-affine Fourier–Laplace formula via Riccati–Volterra equations.
  Extended to L¹ kernels (Abi Jaber 2021). Weak well-posedness of rough Heston also follows
  from the Hawkes-limit construction (El Euch–Rosenbaum).
- **[OPEN]** *Strong/pathwise uniqueness for the Volterra square-root equation.* The classical
  Yamada–Watanabe argument breaks for convolution kernels. Best known result:
  Prömel–Scheffels, "Pathwise uniqueness for singular stochastic Volterra equations with
  Hölder coefficients" (arXiv 2212.08029; *Stoch. PDE: Anal. Comp.* 2025): for kernels
  (t−s)^{−α}, α ∈ [0, 1/2), pathwise uniqueness holds if the diffusion coefficient is ξ-Hölder
  with **ξ > 1/(2(1−α))**. For square-root (ξ = 1/2) this forces α < 0 — i.e. *any* singular
  kernel with square-root diffusion is excluded. Rough Heston strong uniqueness is open.
- **[PROVEN]** *Rough Bergomi martingality and moments.* rBergomi is explicitly constructed
  (well-posedness trivial), but: Gassiat, "On the martingale property in the rough Bergomi
  model" (*Electron. Commun. Probab.* 24, 2019): the price is a true martingale **iff ρ ≤ 0**;
  for ρ > 0 it is a strict local martingale. For ρ < 0, moments of order m > 1/(1−ρ²) are
  infinite. Moment explosion at the critical exponent settled in a 2026 preprint
  **[RECENT-UNVERIFIED]** (arXiv 2606.07482), which also claims the rough Heston variance law
  has a *positive atom at zero* for all t > 0 — i.e. **no Feller-type condition can make the
  zero boundary inaccessible** in the fractional regime. If it holds up, this kills the
  natural analogue of the Feller condition and reshapes P1 below.
- **[PROVEN]** *Statistical decision theory.* Chong–Hoffmann–Liu–Rosenbaum–Szymanski,
  "Statistical inference for rough volatility": *Central limit theorems* (*Ann. Appl. Probab.*
  34, 2024) and *Minimax theory* (*Ann. Statist.* 52, 2024): estimating H of latent spot vol
  from n high-frequency prices is possible at (essentially optimal) rate n^{−1/(4H+2)}, with
  CLTs for feasible estimators. This is the rigorous backbone the estimation debate lacked:
  it proves the problem is *hard but not hopeless*, and their estimators on data support
  small H.
- **[PROVEN, premise disputed]** *Option-based necessity.* Fukasawa, "Volatility has to be
  rough" (*QF* 21, 2021): if the ATM skew follows a power law τ^{H−1/2} as τ → 0 in an
  arbitrage-free continuous model, then H < 1/2. Rigorous — but conditional on the power-law
  premise, which Guyon–El Amrani (Risk / SSRN 4174538, 2022) undercut empirically: SPX/SX5E/DAX
  ATM skew is better fit for short maturities by *capped or time-shifted* power laws with a
  **finite** zero-maturity skew (≈1.5), so the option-implied argument for roughness is weaker
  than usually stated.

---

## 3. What is empirically robust — and what its interpretation is not

### 3.1 Robust [EMPIRICAL]

- The **scaling signature**: apparent H ≈ 0.05–0.15 from log-RV increment regressions, across
  equity indices (Oxford–Man realized library), single stocks (~2000 US equities in
  Bennedsen–Lunde–Pakkanen 2022), FX, commodities, and decades of data, at daily and intraday
  resolutions. Nobody disputes the *measured* scaling itself.
- **Forecasting**: RFSV-type forecasts beat AR/HAR/GARCH baselines modestly but consistently
  (GJR 2018 and many replications).
- **Option surfaces**: 3-parameter rBergomi fits single-maturity SPX smiles remarkably well;
  implied-volatility-based estimates give roughness too, though with **H ≈ 0.3** (Livieri–
  Mouti–Pallavicini–Rosenbaum, "Rough volatility: evidence from option prices", 2018) — note
  the unexplained factor-of-3 gap versus the time-series H ≈ 0.1.
- **High-frequency test**: Chong–Todorov, "A nonparametric test for rough volatility" (*JASA*
  120(552), 2025; arXiv 2407.10659): volatility is rough iff spot-vol increments are negatively
  autocorrelated at high frequency; they build a feasible CLT-based test robust to price and
  volatility jumps of arbitrary activity and to observation noise, and **find support for
  roughness in SPY across 11 years**. This is currently the sharpest pro-roughness empirical
  result because it addresses the artifact critique head-on.

### 3.2 Disputed interpretation [DISPUTED]

The critique, in increasing order of force:

1. **Estimation artifact.** Fukasawa–Takabatake–Westphal ("Is volatility rough?", arXiv
   1905.04852; published as *Mathematical Finance* 2022): the GJR regression returns Ĥ ≈ 0.1
   *regardless of the true H* when volatility is latent and proxied — an illusive scaling
   property. (Their own noise-robust quasi-likelihood estimator still finds volatility rough,
   so this paper is a refinement, not a refutation.)
2. **Cont–Das, "Rough volatility: fact or artefact?"** (arXiv 2203.13820, 2022→2024): using
   normalized p-th variation along partitions, they show *realized* volatility exhibits
   Ĥ < 1/2 even when instantaneous volatility is an ordinary diffusion (H = 1/2); the rough
   behavior of RV is attributed to discretization/estimation error, and they find the data
   compatible with non-rough spot volatility. Important nuance: their claim is an
   *identification* claim (apparent roughness does not evidence rough spot vol), not a proof
   that H = 1/2.
3. **Econometric confounding.** Shi–Yu, "Volatility puzzle: long memory or antipersistency"
   (*Management Science* 69, 2023) and successors (e.g. "To be or not to be: roughness or long
   memory?", arXiv 2403.12653): in ARFIMA-type specifications, near-unit-root + antipersistent
   noise and genuine long memory are nearly indistinguishable in finite samples; H estimates
   flip sign depending on estimator. Rogers ("Things we think we know", 2019/2023) makes the
   same point with simulations: non-rough models reproduce apparent roughness.
4. **Markovian mimicry / non-necessity.** Superpositions of a few OU factors with fast mean
   reversion reproduce rough-like scaling over all empirically accessible lags (Abi Jaber–
   El Euch multifactor approximations; Bennedsen–Lunde–Pakkanen decoupling). On the options
   side, Rømer (*QF* 2022) shows classical two-factor models with jumps fit SPX/VIX as well as
   rough ones; Abi Jaber–Illand–Li (Gaussian polynomial models, *Mathematical Finance* 35,
   2025) and the quintic OU model (arXiv 2212.10917) achieve state-of-the-art *joint* SPX/VIX
   fits with **non-rough** kernels; Guyon–Lekeufack ("Volatility is (mostly) path-dependent",
   *QF* 2023) fit vol dynamics with purely path-dependent Markovian features.
5. **Counter-evidence to the critique**: the minimax/CLT theory (§2.2) shows latent-H
   estimation from prices is feasible; GMM under a rough-model prior finds small H
   (Bolko–Christensen–Pakkanen–Veliyev, *J. Econometrics* 2023); and the Chong–Todorov test
   (§3.1) is designed to be immune to the artifact mechanism and still finds roughness.

**Fair summary.** The dispute is real and unresolved. At *high frequency*, the weight of
formal evidence now favors genuine roughness (negative autocorrelation of spot-vol increments
survives artifact-robust testing). At *daily* scales — where the original "Volatility is
rough" evidence lives — identifiability between (rough H ≈ 0.1) and (H = 1/2 + estimation
error + multiple mean-reversion timescales) is genuinely poor, and no published result
establishes a sharp separation. Both camps publish in top venues as of 2025–2026. Any honest
use of rough models should treat H ≈ 0.1 as an *effective* parameter over observed scales,
not an identified physical constant.

---

## 4. The joint SPX/VIX calibration problem: actually open or not?

Sources disagree because "solved" means three different things. Status by meaning:

1. **Exact joint fit, nonparametric: SOLVED.** Guyon, "The joint S&P 500/VIX smile calibration
   puzzle solved" (*Risk*, April 2020): discrete-time model matching SPX smiles, VIX futures
   and VIX smiles *exactly*, built via martingale transport; formulated as a
   **dispersion-constrained martingale Schrödinger problem** solved by duality/Sinkhorn
   (Guyon, SSRN 4165057; *Finance & Stochastics* version 2024). Guyon–Bourgey, "Fast exact
   joint S&P 500/VIX smile calibration in discrete and continuous time" (SSRN 4315084; *Risk*
   2023): extends to **continuous time** by martingale interpolation, with much faster
   Newton–Sinkhorn algorithms. Caveats: nonparametric, data-anchored, limited dynamic
   interpretability; duality/existence proven under joint no-arbitrage conditions.
2. **Within bid-ask, parametric continuous-time: SOLVED by several classes, roughness not
   required.** Gatheral–Jusselin–Rosenbaum's quadratic rough Heston (arXiv 2001.01789, *Risk*
   2020) was the first continuous-path parametric counterexample to Guyon's conjecture that
   continuous models cannot jointly fit — the load-bearing ingredient is the **Zumbach
   feedback**, with roughness helping the SPX skew term structure. Plain rough models fail the
   VIX leg (rBergomi generates the wrong VIX-skew shape — Jacquier–Martini–Muguruza, *QF*
   2018). Since then: quintic OU and Gaussian polynomial models (Abi Jaber–Illand–Li, *Math.
   Finance* 2025) achieve equally good joint fits with non-rough, even Markovian, two-timescale
   kernels; signature-based models (Cuchiero–Gazzani–Möller–Svaluto-Ferro, *Math. Finance*
   2025) and the 4-factor PDV model (Guyon–Lekeufack; arXiv 2406.02319) also calibrate jointly.
3. **Structural/provable theory: OPEN.** There is no theorem characterizing which model
   classes can attain a given arbitrage-free joint SPX/VIX surface, no uniqueness/stability
   theory for the parametric joint-calibration inverse problem, and no proof that any specific
   parsimonious Markovian class is (in)sufficient. The original impossibility conjecture is
   dead (counterexamples exist); a positive structural theory does not.

**Verdict:** report "joint SPX/VIX is solved in practice (nonparametrically exactly;
parametrically within bid-ask by both rough and non-rough models); the mathematical
characterization problem remains open, and joint calibration provides *no evidence for
roughness per se*."

---

## 5. Sharpest open problems

### P1 — Strong well-posedness of the Volterra square-root SDE (rough Heston). [OPEN]
*Statement.* Prove or disprove pathwise uniqueness (hence strong existence via
Yamada–Watanabe-type transfer) for
X_t = X_0 + ∫_0^t K(t−s) b(X_s) ds + ∫_0^t K(t−s) σ(X_s) dW_s, K(t) = t^{H−1/2}, H ∈ (0, 1/2),
σ(x) = √x⁺.
*Status.* Weak existence + uniqueness in law proven (affine structure, Abi Jaber–Larsson–
Pulido 2019). Pathwise uniqueness known only for ξ-Hölder σ with ξ > 1/(2(1−α)),
α = 1/2 − H (Prömel–Scheffels 2025) — square-root is excluded for *every* H < 1/2.
*Assessment.* Genuinely deep: the two classical mechanisms (Yamada–Watanabe functions;
local-time arguments) both use the semimartingale/Markov structure the Volterra kernel
destroys. The 2026 atom-at-zero claim (arXiv 2606.07482), if correct, says the solution
sits *at* the degenerate boundary with positive probability — suggesting a counterexample
to pathwise uniqueness may be more likely than a proof, via non-uniqueness of restarts
from the boundary atom.
*Angles.* (i) regularization-by-noise / stochastic sewing with singular kernels
(Catellier–Gubinelli, Lê machinery) — recent activity makes partial progress plausible;
(ii) construct two solutions differing after a zero-hitting time; (iii) duality/comparison
arguments specific to complete-monotonicity of K.

### P2 — Close the exponent gap in the microstructural derivation. [OPEN, under-explored]
*Statement.* The proven Hawkes→rough limit needs kernel tail α ∈ (1/2, 1); empirical Hawkes
kernels for futures order flow decay with α ≈ 0.15–0.45 (Hardiman–Bouchaud). Either
(a) prove a scaling-limit theorem for nearly-unstable Hawkes with α ∈ (0, 1/2] and identify
the limit object (hyper-rough Volterra process? H = 0 / log-modulated regime à la
Bayer–Harang–Pigato?), and determine whether an *effective* H ≈ 0.1 emerges at intermediate
scales; or (b) show empirical kernel estimates are biased in a way that reconciles them with
α ∈ (1/2, 1).
*Assessment.* Under-explored rather than deep: the limit-theorem toolbox exists and is
actively being extended (INAR(∞) 2024; bivariate Hawkes 2026), and the empirical-versus-
assumed exponent mismatch is rarely even stated in the rough-vol literature. This is the
cleanest place where a real theorem would upgrade "roughness has a microstructural story"
to (or refute) "roughness is microstructurally explained". Most tractable of the four.

### P3 — Identifiability of H at daily scales: formalize the Cont–Das dispute. [OPEN]
*Statement.* The dispute (§3.2) is, mathematically, a question about minimax *testing*
separation: given n days of noisy volatility proxies (not n → ∞ intraday prices), what is the
smallest separation at which H = 1/2 (plus multi-scale Markovian mean reversion and proxy
error) can be distinguished from H ≈ 0.1? Chong–Hoffmann–Liu–Rosenbaum–Szymanski solved the
high-frequency-price estimation version; the daily-proxy testing version — where the actual
empirical dispute lives — has no sharp lower bounds. A composite-null minimax lower bound
(null = semimartingale vol class, alternative = rough class) would say *precisely* how much
of the controversy is mathematically unresolvable at daily resolution.
*Assessment.* Concrete and attackable with existing tools (Le Cam two-point/Ingster-style
mixtures over the nuisance class); the hard part is the richness of the null (Markovian
mimicry means the null class nearly spans the alternative's observable signatures — which
is exactly the point, and a theorem quantifying it would be publishable either way).

### P4 — Structural theory of joint SPX/VIX calibration. [OPEN, hard]
*Statement.* Characterize the attainable set: for which arbitrage-free joint data
(SPX smiles, VIX futures, VIX smiles) does there exist a calibrating model within a given
class (continuous-path Markovian in dimension d; affine Volterra; PDV with given feature
maps)? Minimal dimension d? Is exact (not bid-ask) joint calibration achievable by *any*
finite-dimensional Markovian diffusion?
*Assessment.* Deep. The nonparametric Schrödinger-bridge duality (Guyon 2022–2024) is the
natural starting point: project the bridge onto a parametric family and study when the
projection preserves exact calibration; or attack impossibility for small d via the
constraint that VIX² is a conditional expectation functional of the model state. Note the
folklore "you need roughness for the joint problem" is already refuted (quintic OU); the
open question is what you *do* need.

---

## 6. Key references

Foundational: Gatheral–Jaisson–Rosenbaum *QF* 2018 (arXiv 1410.3394); Bayer–Friz–Gatheral
*QF* 2016; El Euch–Rosenbaum *Math. Finance* 2019 + *AAP* 2018; Bennedsen–Lunde–Pakkanen
*J. Fin. Econometrics* 2022; the collected volume *Rough Volatility* (Bayer, Friz, Fukasawa,
Gatheral, Jacquier, Rosenbaum eds., SIAM 2023).

Microstructure: Jaisson–Rosenbaum *AAP* 2015, *AAP* 2016 (arXiv 1504.03100);
El Euch–Fukasawa–Rosenbaum *Fin. Stoch.* 2018 (arXiv 1609.05177); Jusselin–Rosenbaum *Math.
Fin.* 2020 (arXiv 1805.07134); Dandapani–Jusselin–Rosenbaum *QF* 2021; Hardiman–Bouchaud
*PRE* 2014 (arXiv 1403.5227); INAR(∞) limits arXiv 2403.11773; bivariate arXiv 2605.03703.

Debate: Fukasawa–Takabatake–Westphal arXiv 1905.04852 / *Math. Fin.* 2022; Cont–Das arXiv
2203.13820; Shi–Yu *Mgmt. Sci.* 2023; arXiv 2403.12653; Rogers 2019/2023; Guyon–El Amrani
SSRN 4174538; Rømer *QF* 2022; Chong–Hoffmann–Liu–Rosenbaum–Szymanski *Ann. Statist.* 2024
(arXiv 2210.01214) + *AAP* 2024 (arXiv 2210.01216); Bolko et al. *J. Econometrics* 2023;
Chong–Todorov *JASA* 2025 (arXiv 2407.10659); Livieri et al. 2018.

Joint SPX/VIX: Guyon *Risk* 2020; Guyon SSRN 4165057; Guyon–Bourgey SSRN 4315084;
Gatheral–Jusselin–Rosenbaum arXiv 2001.01789; Abi Jaber–Illand–Li *Math. Fin.* 2025 (arXiv
2212.08297) + quintic OU arXiv 2212.10917; Cuchiero et al. *Math. Fin.* 2025 (arXiv
2301.13235); Jacquier–Martini–Muguruza *QF* 2018; Guyon–Lekeufack *QF* 2023; arXiv 2406.02319.

Well-posedness: Abi Jaber–Larsson–Pulido *AAP* 2019; Abi Jaber 2021 (L¹ kernels);
Prömel–Scheffels arXiv 2212.08029 / *SPDE: Anal. Comp.* 2025; Gassiat *ECP* 2019 (arXiv
1811.10935); Bayer–Harang–Pigato (log-modulated, H = 0); arXiv 2606.07482
[RECENT-UNVERIFIED].
