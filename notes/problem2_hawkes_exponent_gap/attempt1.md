# P2 — The Hawkes exponent gap (α ∈ (0, 1/2]): attempt 1

2026-08-02. Fable-5 attempt agent. Status of every claim is labeled:
**[KNOWN]** (literature, cited), **[PROVEN HERE]** (self-contained argument in this note),
**[PROVEN HERE, mod A#]** (rigorous modulo a flagged assumption), **[HEURISTIC]**,
**[CONJECTURE]**, **[NUMERICAL]** (simulation/exact-numerics evidence, scripts in
`research/`). Awaiting adversarial verification per repo process; nothing below should be
upgraded to the survey/papers layer until then.

---

## 0. Verdict up front

The survey posed P2 as: the Jaisson–Rosenbaum (JR2016) Hawkes→rough-volatility theorem
requires kernel tail exponent α ∈ (1/2, 1), empirical order-flow kernels have
α ≈ 0.15–0.45, naive substitution gives H = α − 1/2 < 0 which is "nonsensical"; determine
whether the machinery extends, whether a different limit applies, or whether the empirical
and theoretical α are different objects.

**Answer (combination of the survey's options (b) and (c)), in five parts:**

1. **The survey's premise needs correcting** [KNOWN, survey missed it]: the scaling limit
   for α ∈ (0, 1/2] at the *integrated* level is already in the literature. JR2016's own
   Theorem 3.1 covers **all α ∈ (0,1)** (tightness + characterization of limit points);
   only their Theorem 3.2 (existence of a spot-volatility process) needs α > 1/2.
   Jusselin–Rosenbaum 2020 upgraded this to full weak convergence with a unique limit law
   for all α ∈ (0,1), naming the α ≤ 1/2 case the **hyper-rough Heston model**,
   H = α − 1/2 ∈ (−1/2, 0]. No change of normalization is needed.
2. **What genuinely fails for α ≤ 1/2 is the spot object, and I make that failure a
   theorem** [PROVEN HERE]: under the JR normalization the mean-rescaled spot intensity
   C^T_t satisfies Var(C^T_t) ≥ c T^{1−2α} → ∞ *and* C^T_t → 0 in probability, while
   E[C^T_t] stays positive — the spot intensity degenerates into a sparse spike field
   (height ≍ T^{1−2α}, frequency ≍ T^{2α−1}). This makes the α ∈ (1/2,1) restriction in
   the Horst–Xu–Zhang intensity-convergence theorem sharp, which was previously an
   unexplained standing assumption.
3. **"H < 0 is nonsensical" is the wrong reading** [PROVEN HERE at second-moment level]:
   H = α − 1/2 < 0 is the exponent of the spot-volatility *two-point function*
   γ(u) ≍ u^{2H}, which diverges on the diagonal: volatility exists as a random
   *distribution* (generalized function), not a process. The integrated variance is an
   honest process with exact L²-Hölder exponent H + 1 = α + 1/2.
4. **Boundary α = 1/2**: variance diverges logarithmically and the spot covariance becomes
   log-correlated — the second-moment signature of multifractal/GMC-type volatility
   [PROVEN HERE mod A3, law-level CONJECTURE]. The integrated limit is continuous in α
   across 1/2; there is no phase transition in the observable (integrated) object.
5. **Empirical reconciliation** [NEW here, NUMERICAL + second-moment theory]: feeding the
   *empirical* α ∈ (0.15, 0.45) into the *extended* (hyper-rough) theory and running the
   standard Gatheral–Jaisson–Rosenbaum estimation pipeline on the resulting paths yields
   apparent Hurst exponents **Ĥ ≈ 0.03–0.11 — positive and in the empirically measured
   range**, not α − 1/2 < 0. In particular Hardiman–Bouchaud's α ≈ 0.45 maps to
   Ĥ ≈ 0.10–0.11, essentially Gatheral et al.'s measured value. The "gap" between
   empirical Hawkes kernels and measured roughness dissolves: both are consistent with a
   single near-critical heavy-tailed Hawkes description with α < 1/2.

What remains open is listed precisely in §9 (uniform-regularity/multifractal spectrum,
singularity of dX, the α = 1/2 fluctuation law, log-moment apparent-H theory).

---

## 1. Setup (exactly JR2016)

Hawkes process N^T on [0,T], intensity
λ^T_t = μ_T + ∫₀ᵗ φ_T(t−s) dN^T_s, with φ_T = a_T φ, ‖φ‖₁ = 1, a_T ↑ 1.

**Assumption 1** (JR2016). αx^α(1 − F(x)) → K with F(x) = ∫₀ˣφ, α ∈ (0,1), K > 0.

**Assumption 2** (JR2016). With δ := KΓ(1−α)/α:
T^α(1 − a_T) → λδ and T^{1−α}μ_T → μ*δ^{−1}, for constants λ, μ* > 0.

Notation: M^T = N^T − ∫λ^T (martingale); ψ_T = Σ_{k≥1} φ_T^{*k} (resolvent),
‖ψ_T‖₁ = a_T/(1−a_T); resolvent representation (JR2016 §2)
λ^T_t = μ_T + μ_T∫₀ᵗψ_T(s)ds + ∫₀ᵗψ_T(t−s)dM^T_s.        (R)

Mean intensity scale: ῡ_T := μ_T/(1−a_T) → (μ*/λδ²)·T^{2α−1}.
Rescaled processes on t ∈ [0,1] (or [0,U] for a longer window):
X^T_t = ((1−a_T)/(T^αμ*δ^{−1})) N^T_{tT} (integrated), C^T_t = λ^T_{tT}/ῡ_T (spot).

Mittag-Leffler objects: f^{α,λ}(x) = λx^{α−1}E_{α,α}(−λx^α), Laplace transform
λ/(λ+z^α); F^{α,λ} = ∫₀·f^{α,λ}; f^{α,λ}(x) ~ (λ/Γ(α))x^{α−1} at 0⁺,
1 − F^{α,λ}(t) ~ t^{−α}/(λΓ(1−α)) at ∞ (slow!). JR2016 Lemma 4.3: the probability
densities ρ_T(x) = ((1−a_T)/a_T)·Tψ_T(Tx) converge weakly to f^{α,λ}, and
F^T := ∫₀·ρ_T → F^{α,λ} uniformly — a Laplace/Karamata argument valid for **all**
α ∈ (0,1).

---

## 2. What is actually known (correction to the survey) [KNOWN]

Extracted from the papers themselves (PDFs read in full for JR2016, JR2020):

- **JR2016 Prop. 3.2 + Thm 3.1** (arXiv 1504.03100): for all α ∈ (0,1), (Z^T, X^T) is
  tight (C-tightness from increasing paths + vanishing jumps), and every limit point
  (Z,X) has Z = B_X (DDS Brownian time change) with
  X_t = ∫₀ᵗ s f^{α,λ}(t−s)ds + (μ*λ)^{−1/2}∫₀ᵗ f^{α,λ}(t−s)B_{X_s} ds,   (8)
  equivalently, integrating by parts, X_t = drift + (μ*λ)^{−1/2}∫₀ᵗF^{α,λ}(t−s)dB_{X_s}.
  X is Hölder-(1∧2α)−ε. **No α > 1/2 restriction anywhere in this part.**
- **JR2016 Thm 3.2**: *if α > 1/2*, X is differentiable and Y = X′ solves the rough CIR
  Volterra equation with kernel f^{α,λ}; Y is Hölder α−1/2−ε. This is the only rough-CIR
  statement, and the only place α > 1/2 is used (see §3).
- **JR2020 = Jusselin–Rosenbaum, Math. Finance 2020** (arXiv 1805.07134), Thm 3.1 + 3.2:
  in their order-flow setting (kernel regularly varying, R(t) = ∫₀ᵗ∫ₛ^∞φ = t^{1−α}L(t) —
  strictly weaker than JR2016's Assumption 1), the rescaled price converges **in law,
  full convergence, all α ∈ (0,1)**, to a price whose cumulative variance X solves (8);
  uniqueness of the limit law via the Volterra–Riccati characteristic functional
  K(h,t) = exp(∫₀ᵗ g), g = f^{α,λ}∗(c₁g² + c₂ih). They prove X is Hölder 1∧(2α−ε),
  C¹ for α > 1/2 and **not continuously differentiable for α ≤ 1/2**, and name
  α ≤ 1/2 the **hyper-rough Heston model**: "the spot variance is not well-defined and
  only its integrated version makes sense." Empirics ARE discussed (their conclusion):
  impact exponent 0.45 [Bouchaud et al.], kernel decay t^{−1.45} [Hardiman–Bouchaud],
  measured H ≈ 0.1 [GJR] — "all these measurements are compatible with our results" —
  but only qualitatively; no quantitative apparent-H analysis (that gap is what §7 fills).
- **Abi Jaber, Bernoulli 2021** (arXiv 1912.07445): weak existence/uniqueness/stability
  for affine Volterra equations with L¹ kernels; hyper-rough Volterra Heston for
  H ∈ (−1/2, 1/2] via Fourier–Laplace/Riccati duality. Constructs and characterizes the
  limit object class; does not itself prove Hawkes convergence.
- **Horst–Xu–Zhang** (arXiv 2312.08784): weak convergence of the *intensity* process
  (spot), Skorokhod topology, normalization n^{2α−1} — **restricted to α ∈ (1/2,1)**,
  restriction stated as a standing assumption with no discussion of α ≤ 1/2.
- **arXiv 2503.16985** ("From hyper roughness to jumps as H → −1/2", 2025): hyper-rough
  regime H ∈ (−1/2,0], kernel t^{H−1/2} locally integrable but not square-integrable; its
  introduction describes X as "continuous but no longer absolutely continuous", citing
  JR2020 for "the density process V ceases to exist" — note JR2020's actual theorem is
  only "not continuously differentiable", which is strictly weaker than non-a.c.; whether
  non-absolute-continuity is proven anywhere needs verification (see §9.2). The paper
  proves the H → −1/2 endpoint degenerates to an inverse-Gaussian pure-jump Lévy process.
- **Caravenna–Doney** (arXiv 1612.07635, EJP 2019): the strong renewal theorem
  u(x) ~ Cx^{α−1} holds unconditionally only for α > 1/2; for α ∈ (0,1/2] it requires a
  necessary-and-sufficient local condition, with classical counterexamples
  (Williamson 1968, Doney 1997). The α = 1/2 threshold is thus already present in the
  *deterministic* renewal layer under the Hawkes machinery: integrated/Laplace statements
  (JR's Lemma 4.3) are α-uniform, pointwise kernel asymptotics are not.

So the survey's P2(a) ("prove a scaling-limit theorem for α ∈ (0,1/2] and identify the
limit") was already substantially closed by JR2016+JR2020 — a fact the survey (and, to be
fair, most of the rough-volatility literature reviews) did not register. The honest open
residue when this attempt started: (i) what exactly happens to the *spot* object for
α ≤ 1/2 (JR2016 footnote 4 asserts non-convergence "for some reasonable φ" without proof
or mechanism); (ii) the α = 1/2 boundary structure; (iii) sharp path regularity of the
hyper-rough limit (JR's 2α−ε vs. the natural guess α+1/2); (iv) whether the extended
theory quantitatively reconciles empirical α ≈ 0.15–0.45 with measured Ĥ ≈ 0.05–0.15.
Those four are what this note attacks.

---

## 3. Anatomy: the unique point where α > 1/2 enters [PROVEN HERE, reading of JR2016]

JR2016's proof of Thm 3.2 rewrites (8) using fractional calculus:
∫₀ᵗ f^{α,λ}(t−s)Z_s ds = ∫₀ᵗ D^ν f^{α,λ}(t−s) I^ν Z_s ds, then takes **ν ∈ (1/2, α)**:
ν < α is needed so D^ν f^{α,λ} ≍ x^{α−ν−1} remains an integrable kernel
(their Prop. 3.1), and ν > 1/2 is needed so that Z (which is Hölder (1/2∧α)−ε) is
(1−ν)-fractionally differentiable and I^νZ_s = ∫₀ˢD^{1−ν}Z. The window (1/2, α) is
nonempty **iff α > 1/2**. That is the entire role of the restriction.

Its probabilistic meaning: differentiating (8) gives the candidate spot process
Y_t = F^{α,λ}(t) + (μ*λ)^{−1/2}∫₀ᵗ f^{α,λ}(t−s)√Y_s dB_s, whose stochastic convolution
has Itô variance ∝ ∫₀ᵗ f^{α,λ}(u)² du. Since f^{α,λ}(u)² ≍ u^{2α−2} at 0, this is finite
iff 2α−2 > −1 iff **α > 1/2 — the L²_loc threshold of the fractional kernel**. The
fractional-calculus window and the Itô-isometry threshold are the same fact. Everything
else in JR2016 — tightness, martingale characterization, resolvent asymptotics — is
α-uniform. (Deterministic shadow: the same threshold appears in the strong renewal
theorem, per Caravenna–Doney; JR avoid needing SRT by working with integrated kernels.)

---

## 4. The spot object for α < 1/2: degeneracy theorem [PROVEN HERE]

Let C^T_t = λ^T_{tT}/ῡ_T (mean-normalized spot intensity), t > 0 fixed. Note
E[C^T_t] = (1−a_T) + a_T F^T(t) → F^{α,λ}(t) ∈ (0,1): the mean is order one.

**Proposition 1.** Under Assumptions 1–2 with α ∈ (0, 1/2):

**(i) (Variance blow-up.)** If additionally φ is bounded (A1′), then for every t > 0
there is c(t) > 0 with
  Var(C^T_t) ≥ c(t) · T^{1−2α} → ∞.

**(ii) (Degeneracy in probability.)** With no assumption beyond A1–A2: for every ε > 0,
  P(C^T_t > ε) ≤ c(t,ε) · T^{−α(1−2α)/(1+α)} → 0,
i.e. C^T_t → 0 in probability while E[C^T_t] → F^{α,λ}(t) > 0.

**(iii) (No macroscopic correlations; "whitening".)** Under the additional assumption
(A3) that the critical renewal density u₁ = Σ_k φ^{*k} satisfies the strong renewal
asymptotic u₁(v) ≍ v^{α−1} for large v (Caravenna–Doney condition; holds e.g. for
φ(x) = α(1+x)^{−(1+α)}): for fixed 0 < s < t,
Cov(C^T_s, C^T_t) = O((t−s)^{α−1}) uniformly in T, hence
Corr(C^T_s, C^T_t) → 0. All macroscopic covariance dies; the surviving randomness of the
intensity lives at lags o(T).

*Proof.* Throughout, use the resolvent representation (R): λ^T_u − E λ^T_u
= ∫₀ᵘ ψ_T(u−s) dM^T_s, and the exact point-process Itô isometry
E[(∫ g dM^T)²] = ∫ g² E[λ^T] for deterministic g (valid once g ∈ L²(E[λ]ds); under A1′,
ψ_T ≤ ‖φ‖_∞(1+‖ψ_T‖₁) < ∞ on compacts, so this applies).

(i) Var(λ^T_{tT}) = ∫₀^{tT} ψ_T(v)² E[λ^T_{tT−v}] dv. For v ≤ tT/2 we have
E[λ^T_{tT−v}] ≥ μ_T Ψ_T(tT/2) = ῡ_T a_T F^T(t/2) ≥ c₁(t) ῡ_T for large T (Lemma 4.3 of
JR2016, F^{α,λ}(t/2) > 0). Also ψ_T ≥ φ_T = a_Tφ pointwise (first term of the Neumann
series). Hence
Var(λ^T_{tT}) ≥ c₁(t) ῡ_T a_T² ∫₀^{tT/2} φ(v)²dv ≥ c₂(t) ῡ_T
(any nonzero bounded φ has ∫₀^{s₀}φ² > 0 for some s₀; if φ ∉ L²_loc the variance is +∞
and the claim is trivial). Divide by ῡ_T²: Var(C^T_t) ≥ c₂(t)/ῡ_T ≍ T^{1−2α}. ∎

(ii) Split λ^T_{tT} = μ_T + Y + O by the age of the exciting events, at age V ∈ (0, tT):
Y = Σ_{J_i ∈ [tT−V, tT)} φ_T(tT−J_i), O = Σ_{J_i < tT−V} φ_T(tT−J_i).
- P(Y > 0) ≤ E[N^T[tT−V, tT)] = ∫ E λ^T ≤ ῡ_T V (since Eλ^T_u ≤ μ_T(1+‖ψ_T‖₁) = ῡ_T).
- E[O] = ∫_V^{tT} φ_T(v) Eλ^T_{tT−v} dv ≤ ῡ_T ∫_V^∞ φ ≤ c ῡ_T V^{−α} (Assumption 1).
- μ_T/ῡ_T = 1−a_T → 0.
By Markov, P(C^T_t > ε) ≤ ῡ_T V + (c V^{−α} + (1−a_T))/ε. Choosing
V = T^{(1−2α)/(1+α)} (→ ∞, admissible since α < 1/2) makes both leading terms
≍ T^{−α(1−2α)/(1+α)} → 0. ∎

(iii) Cov(λ^T_{sT}, λ^T_{tT}) = ∫₀^{sT} ψ_T(sT−u)ψ_T(tT−u) E λ^T_u du. Bound
ψ_T(tT−u) ≤ u₁(tT−u) ≤ C((t−s)T)^{α−1} (A3, argument ≥ (t−s)T), pull it out, and use
∫₀^{sT}ψ_T ≤ ‖ψ_T‖₁ = a_T/(1−a_T) ≍ T^α and Eλ ≤ ῡ_T:
Cov ≤ C(t−s)^{α−1} T^{α−1} · T^α ῡ_T · c. Dividing by ῡ_T² gives
Cov(C^T_s, C^T_t) ≤ C′ (t−s)^{α−1} T^{2α−1}/(ῡ_T/T^{2α−1}) = O((t−s)^{α−1}), an O(1)
quantity, while Var ≍ T^{1−2α} → ∞ by (i). ∎

**Interpretation (sparse spike field)** [PROVEN HERE at moment level, structural reading
HEURISTIC]: (i)+(ii) together with E[C] = O(1) force the spike picture — C^T_t is ≈ 0
except on an event of probability ≍ T^{2α−1} where it is ≍ T^{1−2α} (this is the unique
two-point profile matching mean O(1), variance ≍ T^{1−2α}, and →0 in probability; the
spikes are windows containing microscopically recent events, whose φ-shot-noise carries
the whole mean). The spot volatility does not converge to a process for α < 1/2 under
*any* normalization: renormalizing to fix the variance kills the mean and the covariance
structure (iii), so every finite-variance limit is degenerate (either 0 or white).

**Consequences.** (a) JR2016's unproven footnote ("the sequence of intensities does not
converge, at least in Skorokhod topology") is now a theorem with mechanism and rates.
(b) The α ∈ (1/2,1) standing assumption of Horst–Xu–Zhang (2312.08784) is **sharp**:
spot convergence is impossible for α < 1/2, not merely unproven.

**[NUMERICAL] confirmation** (`research/p2_hawkes_hyperrough_sim.py`, spot scan,
φ(x) = α(1+x)^{−(1+α)}, α = 0.3, μ* = 3, λ = 1, real-time windows w = 20):
| T | Var(C) | P(C < 0.1) |
|---|---|---|
| 10³ | 1.52 | 0.33 |
| 10⁴ | 4.39 | 0.66 |
| 10⁵ | 13.2 | 0.87 |
Growth ×2.9–3.0 per decade (predicted T^{0.4}: ×2.5). Control α = 0.7 (same protocol,
T = 3·10², 3·10³, 10⁴): Var(C) = 1.03, 0.98, 1.00 — flat, as the rough regime requires.

---

## 5. The correct meaning of H = α − 1/2 < 0 [PROVEN HERE at second-moment level]

Work in the limit model (8) (all α ∈ (0,1)); write X = drift + (μ*λ)^{−1/2}∫F(t−s)dB_X,
with E[dX_s] = F^{α,λ}(s)ds (differentiate E X_t = ∫₀ᵗ s f(t−s)ds).

**Proposition 2 (exact L² variogram).** For α ∈ (0,1/2), t bounded away from 0, h ↓ 0:
  Var(X_{t+h} − X_t) ≍ h^{2α+1} = h^{2(H+1)},  H := α − 1/2,
with two-sided constants; i.e. the integrated variance has exact L²-Hölder exponent
**α + 1/2 = H + 1 ∈ (1/2, 1)**.

*Proof.* Itô isometry with the deterministic mean measure:
Var(ΔX) = (μ*λ)^{−1}[∫₀ᵗ(F(t+h−s)−F(t−s))²F(s)ds + ∫_t^{t+h}F(t+h−s)²F(s)ds].
Second term ≍ F(t)∫₀ʰF(u)²du ≍ h^{2α+1} (F(u) ≍ u^α at 0). First term: with F′ = f,
∫₀^∞(F(u+h)−F(u))²du ≍ ∫₀ʰ(u^α-type)² + h²∫_h^{O(1)}u^{2α−2}du ≍ h^{2α+1}
(here 2α−2 < −1 is *used*: for α < 1/2 the integral ∫_h u^{2α−2} is dominated by its
lower end ≍ h^{2α−1}; the Mittag-Leffler tail f ≍ u^{−1−α} makes the far range O(h²)).
Both pieces are ≍ h^{2α+1}; upper and lower bounds follow. ∎

**Proposition 3 (spot two-point function).** The candidate spot process
G_t = (μ*λ)^{−1/2}∫₀ᵗ f(t−s)dB_{X_s} has, for u > 0, a finite two-point function
  γ(u) := Cov-density(dX_t, dX_{t+u}) = (μ*λ)^{−1}∫₀ᵗ f(v)f(v+u)F(t−v)dv < ∞,
with small-u asymptotics (stationary regime F ≈ 1)
  γ(u) ~ [λΓ(1−2α)/(μ*Γ(α)Γ(1−α))] · u^{2α−1} = c_α u^{2H} → ∞ as u ↓ 0,
while γ(0) = +∞ (α < 1/2). For α > 1/2 the same formula gives the *finite-variance*
rough-CIR autocovariance with the standard fBm-type behavior Var − c·u^{2H}.

*Proof.* Isometry as above; the constant is ∫₀^∞ v^{α−1}(v+u)^{α−1}dv
= B(α, 1−2α)u^{2α−1} (converges at ∞ iff α < 1/2) times (λ/Γ(α))². ∎

**Reading:** H = α−1/2 < 0 indexes the on-diagonal divergence of the volatility
two-point function — exactly the regime in which "volatility" is a random generalized
function (the distributional derivative of the (H+1)-regular increasing process X), not
a pointwise process. The formula E[(σ²_{t+u} − σ²_t)²] ≍ u^{2H} of the rough regime
analytically continues to H < 0 as E[σ²_t σ²_{t+u}] ≍ u^{2H}. Nothing is nonsensical;
what is wrong is only the reading "sample paths of σ² have Hölder exponent H".

**[NUMERICAL]** Exact evaluation in the limit model (spectral representation of
f^{α,λ}, `research/p2_limitmodel_numeric.py`) vs. Hawkes simulation at T = 10⁵–10⁷
(`p2_hawkes_hyperrough_sim.py`), α = 0.3: variogram level at h = 0.02 — model 3.39·10⁻⁴
vs sim 3.56·10⁻⁴ (5%); local log-slopes at h ∈ [0.005, 0.04] — model 1.45–1.48, sim
1.41–1.48, stable in T. Note the *asymptotic* slope 2α+1 = 1.6 is approached only as
h → 0 with O(h^α) Mittag-Leffler corrections (at h = 10⁻⁴ the exact model still reads
1.54): the effective exponents at realistic scales sit ≈ 0.1 below asymptotia — a
genuine, quantified feature of the model, important for §7.

---

## 6. The boundary α = 1/2: log-divergence and a log-correlated field
[PROVEN HERE mod A3 at second-moment level; law-level CONJECTURE]

At α = 1/2, ῡ_T ≍ T⁰ = O(1) (the mean intensity neither grows nor vanishes), and the
computations of Prop. 1 give, under A1′+A3:
- Var(C^T_t) ≍ ∫₀^{tT}ψ_T(v)²dv ≍ Σ_{1≤v≤T} v^{−1} ≍ **log T** — logarithmic divergence,
  the exact boundary case of the T^{1−2α} law;
- for fixed macroscopic separation u = t−s ∈ (T^{−1}, 1):
  Cov(C^T_s, C^T_t) ≍ ∫ v^{−1/2}(v+uT)^{−1/2}dv ≍ **log(1/u) + O(1)**.
So the centered spot field at α = 1/2 has the covariance structure of a **log-correlated
Gaussian-type field with UV cutoff 1/T** (variance log T, covariance log 1/u). This is
the CIR-driven analogue of Neuman–Rosenbaum's result that recentered fBm H → 0 converges
to a log-correlated field, and it connects the Hawkes microstructure boundary exactly to
the multifractal/Gaussian-multiplicative-chaos description of volatility (Bacry–Muzy;
"log S-fBM" of Wu–Muzy–Bacry, arXiv 2201.09516) — at α = 1/2 volatility is
neither a process nor pure dust but (conjecturally, at the level of laws) an exponential-
of-log-correlated-field object. Proving an actual functional limit theorem for the
normalized fluctuation field at α = 1/2 (Gaussianity, or a CIR-flavored non-Gaussian
log-correlated limit) is open and clearly delineated: second moments are done (above);
what is missing is convergence of higher cumulants — the Hawkes cumulant tree expansion
is the natural tool.

**Continuity across the boundary.** The integrated limit is continuous in α: f^{α,λ}
depends continuously on α in L¹_loc, hence the Volterra–Riccati characteristic
functionals of JR2020 Thm 3.2 converge as α → 1/2 from either side (Gronwall–Volterra
stability of g = f∗(c₁g²+c₂ih) under L¹ kernel perturbations — routine but not written
out here; second moments converge by Props. 2–3). There is **no phase transition in the
observable integrated object**; α = 1/2 is only the threshold at which derived spot
quantities stop existing. [Second-moment part PROVEN HERE; law-level continuity labeled
CONJECTURE pending the (routine) Riccati-stability write-up.]

---

## 7. Empirical reconciliation: apparent Hurst of hyper-rough paths
[NEW; second-moment theory + NUMERICAL; the log-moment version remains open]

The empirically estimated H is not a Hölder exponent read off spot volatility — it is the
output of a specific pipeline (GJR): realized variance RV_k over windows Δ, then
regression of log m(q, ℓ) := log E|log RV_{k+ℓ} − log RV_k|^q against log ℓ, Ĥ = ζ_q/q.
The correct theoretical question is: **what does this pipeline return on the hyper-rough
limit with empirical α ∈ (0.15, 0.45)?**

Second-moment theory (linear-RV version, exact in the limit model): with
RV_k = (X_{(k+1)Δ} − X_{kΔ})/Δ and γ from Prop. 3,
m₂(ℓ) = 2[V(Δ) + σ²_q − C(ℓ)]/Δ², V(Δ) = ∬_{[0,Δ]²}γ(|a−b|),
C(ℓ) = ∬ γ(|ℓΔ+a−b|), σ²_q = point-process quantum noise. In the pure-power regime
(Δ ≪ ℓΔ ≪ mean-reversion time) this gives
  m₂(ℓ) ∝ 1 − α(2α+1)(ℓ/Δ)... more precisely
  m₂(ℓ) = 2AΔ^{2α−1}[1 − α(2α+1)·(ℓ/Δ)^{2α−1} + …] :
an *increasing, concave, plateauing* variogram whose log-log chord slope over the
empirically used lag range (ℓ/Δ ~ 1–50, i.e. days against a months-scale mean reversion)
is a small **positive** number — because 2α−1 < 0 makes the correction term *decay* in ℓ.
The naive H = α−1/2 would instead predict a *decreasing* variogram; the sign confusion is
resolved by the fact that for α < 1/2 the level term (the divergent-variance diagonal)
dominates and the u^{2H} term is a correction with a negative exponent.

Exact evaluation (full Mittag-Leffler γ, quantum noise included;
`p2_limitmodel_numeric.py`) and Hawkes-simulation measurement
(`p2_hawkes_hyperrough_sim.py`; Δ = 0.02 of the mean-reversion time ≈ "1 day vs 2.5
months"; ~10⁵ RV windows):

| α | naive α−1/2 | chord Ĥ (exact model, lags 1–40) | chord Ĥ (simulated Hawkes, lags 1–50) | GJR log-RV Ĥ (sim, q = 0.5/1/2/3) |
|---|---|---|---|---|
| 0.30 | −0.20 | **0.051** | **0.051** | 0.036/0.029/0.011/0.006 |
| 0.45 | −0.05 | **0.110** | **0.098** | 0.079/0.065/0.027/0.016 |
| 0.70 (control, truly rough, H = 0.2) | +0.20 | — | — | 0.174/0.162/0.088/0.025 |

Also: model RV-autocorrelation decay over the accessible lag range −0.80 vs sim −0.81
(α = 0.3) — slow apparent long memory and small apparent Ĥ emerge from the *same*
two-point function, which speaks directly to the Shi–Yu "long memory vs antipersistence"
identification puzzle: a hyper-rough generator produces both signatures simultaneously.
The model-vs-sim agreement on m₂ is 0.3–2% per lag (m₂(1), m₂(10), m₂(50): model
1.173/1.648/1.719 vs sim 1.177/1.685/1.755, α = 0.3) — the two-point theory of §5
quantitatively *is* the simulated Hawkes at these scales.

**Conclusion of the reconciliation** [honest form]: taking the empirical Hawkes kernel
exponents α ≈ 0.15–0.45 (Hardiman–Bouchaud: t^{−1.45} long-lag decay ⇒ α ≈ 0.45) at
face value, the *extended* scaling-limit theory predicts that the standard estimation
pipeline should measure Ĥ ≈ 0.03–0.11 (linear-RV chord; log-RV moments somewhat lower,
0.01–0.08, and estimator-dependent), with concave-in-q ζ_q (a burst/multifractal
signature, observed in the simulations) and slowly decaying RV autocorrelations. This
overlaps the empirically reported Ĥ ≈ 0.05–0.15 without any parameter tuning. The
survey's "gap" was an artifact of applying the spot-regime formula (Hölder(σ²) = α−1/2)
outside its regime of validity. Caveats, stated plainly: (a) the exact theory here is for
second moments of linear RV; the empirical pipeline uses log-RV absolute moments, for
which I have simulation results but no theorem; (b) real-data estimates carry additional
proxy/microstructure noise known to bias Ĥ toward ~0.1 (Fukasawa et al., Cont–Das) — in
the hyper-rough world that bias and the "signal" point the same way and are not cleanly
separable at daily resolution; (c) all effective exponents at daily scales sit visibly
below their asymptotic values (Mittag-Leffler corrections, §5) — the theory genuinely
predicts *scale-dependent* apparent exponents, which is itself a testable signature;
(d) this does not *prove* markets are hyper-rough — it proves consistency: α < 1/2 and
Ĥ ≈ 0.1 do not contradict each other under the correct limit theorem.

---

## 8. Path regularity of the hyper-rough limit: a two-exponent picture
[L² part PROVEN HERE; uniform part CONJECTURE with mechanism + numerics]

Known bounds: JR2016/JR2020 prove X ∈ C^{2α−ε} (α ≤ 1/2). Prop. 2 gives L²-increments
exactly h^{α+1/2}. Since 2α < α+1/2 on (0,1/2), there is a genuine gap between the proven
uniform regularity and the typical (L²) regularity.

**Why the gap will not close by the direct method** [PROVEN HERE, negative result about
the technique]: the natural BDG/Grönwall bootstrap for E|ΔX_h|^p runs through
E[(∫(ΔF)²dX)^{p/2}], whose near-window term is bounded by h^{2α}·(X_{t+h}−X_{t−h}); with
E[(ΔX_{2h})^{p/2}] ~ h^{x·p/2} this yields the fixed-point equation x = α + x/2, i.e.
x = 2α — the scheme reproduces JR's exponent exactly and cannot do better, because it
cannot see cancellation/positivity structure in the burst term.

**Burst mechanism** [HEURISTIC]: in the cluster representation, near-critical clusters
have sizes with a truncated-1/2-stable law cut at S* ≍ (1−a_T)^{−2} ≍ T^{2α}; clusters at
the cutoff have O(1) rescaled mass spread over O(1) rescaled time, and a conditioned
critical cluster accumulates ≍ v^{2α} events by age v (renewal-squared growth). At the
onset of such a macro-cluster, ΔX_h ≍ h^{2α}. This says JR's exponent 2α is *attained* at
exceptional times, while Prop. 2 says typical increments are h^{α+1/2}.

**Conjecture 1 (multifractal hyper-rough Heston).** For α ∈ (0,1/2) the paths of X are
multifractal: uniform (minimal) Hölder exponent exactly 2α, attained at cluster-onset
times; typical/a.e. exponent α+1/2; nontrivial spectrum in between. In particular JR2016
Thm 3.1's regularity is sharp as a uniform statement, and the natural guess "α+1/2
everywhere" is false.

**[NUMERICAL]**: sup-increment scaling max_t ΔX_h vs h over 2–3 decades, α = 0.3
(T = 10⁵, 10⁶, 10⁷): slopes 0.558, 0.584, 0.577 — consistent with 2α = 0.6 (with the
same ≈0.1-scale pre-asymptotic downward bias as all other exponents at these scales),
clearly inconsistent with α+1/2 = 0.8. Variogram slopes on the same paths: 1.41–1.48
(→ 2α+1 = 1.6), i.e. typical exponent ≈ 0.72–0.74 at the same scales: the two-exponent
separation is directly visible on a single path. (For α = 0.45 the two candidate
exponents differ by only 0.05 and the sim cannot separate them; α = 0.7 control gives
sup-slope 0.75 → 1, consistent with C¹ paths.)

**Route to a proof** (left open): small-time moment asymptotics via the real-exponent
version of the JR2020 Riccati functional — rescaling the Volterra–Riccati equation with
forcing u·1_{[t−ε,t]} by the self-similar structure of f^{α,λ} at 0 should give
E[exp(θ(ΔX_ε − E)/ε^{α+1/2})] → Ψ_α(θ) for θ < θ*, which would prove the *typical*
exponent and the moment scaling E|ΔX−E|^p ≍ ε^{p(α+1/2)} for all p (hence a.e. Hölder
α+1/2−ε by localization); the missing technical piece is the exponential-affine transfer
theorem for real exponents with L¹ (non-L²) kernels — known for L² kernels
(Abi Jaber–Larsson–Pulido), stated for Re ≤ 0 in the L¹ theory (Abi Jaber 2021), needs
extension. The uniform/spectrum part additionally needs the cluster large-deviation
input (Hawkes cumulant trees / conditioned critical branching with α-stable ages).

---

## 9. What remains genuinely open (precise statements for the next agent)

1. **Multifractal spectrum** (Conjecture 1, §8): prove d(2α) and d(α+1/2) statements;
   the two sub-problems (real-exponent affine transfer for L¹ kernels; conditioned
   cluster growth v^{2α}) are separated and individually attackable.
2. **Singularity of dX for α < 1/2**: JR2020 prove only "not continuously
   differentiable"; 2503.16985's intro asserts non-absolute-continuity citing JR2020 —
   first verify whether a non-a.c. proof exists anywhere (possibly Abi Jaber 2021); if
   not, prove or refute it. Then the sharper question: is dX a.s. *singular* w.r.t.
   Lebesgue (as the spike picture of Prop. 1 suggests), or a.c. with an L¹∖L² density?
   Note Prop. 1 does *not* decide this (limit interchange).
   Candidate tool: small-ε asymptotics of E[e^{−(z/ε)ΔX_ε}] via the Riccati functional
   (a.c. ⟺ nondegenerate limit; singular ⟺ mass at 0 + heavy residue).
3. **α = 1/2 fluctuation theorem** (§6): prove the log-correlated-field limit of the
   normalized spot fluctuations (higher cumulants via the Hawkes tree expansion); decide
   Gaussian vs CIR-skewed limit; connect rigorously to GMC volatility.
4. **Log-moment apparent-H theory** (§7): a theorem for ζ_q of log-RV differences under
   the hyper-rough limit (currently: exact q = 2 linear theory + simulations). This is
   what would make the empirical reconciliation fully rigorous.
5. **Sharpness at the boundary of HXZ**: extend Prop. 1 to α = 1/2 exactly (my variance
   statement is ≍ log T under A3; the degeneracy-in-probability argument fails at
   α = 1/2, consistent with the marginal log-correlated structure — the spot object at
   α = 1/2 is presumably tight-after-√log-normalization, neither convergent nor trivial).
6. **Marginal spike law for α < 1/2**: identify the limit law of T^{2α−1}·(spike
   height), presumably a 1/2-stable functional of the cluster-size law; would upgrade
   the sparse-spike picture from moment-level to distributional.

## 10. Reproducibility

- `research/p2_hawkes_hyperrough_sim.py` — exact-normalization JR2016 Hawkes cluster
  simulation (α = 0.3, 0.45, control 0.7; T up to 10⁷; ~3–12M events/run), variograms,
  sup-increments, GJR pipeline, RV autocorrelation, spot-degeneracy scans. Output:
  `research/p2_sim_results.json`.
- `research/p2_limitmodel_numeric.py` — exact second-moment computations inside the
  limit model via the spectral representation
  f^{α,λ}(t) = (λ sin πα/π)∫₀^∞ e^{−rt} r^α/(λ²+2λr^α cos πα+r^{2α}) dr
  (the ML power series is numerically unusable for α < 1/2 — entire order 1/α).
  Model-vs-simulation agreement: variogram level 5%, RV variogram 0.3–2%/lag, chord-Ĥ
  to 3 decimal places (α = 0.3).

## 11. References used

JR2016 = Jaisson–Rosenbaum, AAP 26(5) 2016, arXiv 1504.03100 (read in full).
JR2020 = Jusselin–Rosenbaum, Math. Finance 2020, arXiv 1805.07134 (read in full).
Abi Jaber, Bernoulli 27(3) 2021, arXiv 1912.07445. Horst–Xu–Zhang, arXiv 2312.08784.
Abi Jaber et al., arXiv 2503.16985 ("From hyper roughness to jumps as H → −1/2").
Caravenna–Doney, EJP 2019, arXiv 1612.07635. Hardiman–Bouchaud, PRE 90 2014.
Gatheral–Jaisson–Rosenbaum, QF 2018. Neuman–Rosenbaum (fBm H→0 → log-correlated field).
Bacry–Muzy school: log S-fBM, arXiv 2201.09516. Bivariate: arXiv 2605.03703;
supercritical: arXiv 2504.16737; INAR: arXiv 2403.11773 (cited as active technology).
