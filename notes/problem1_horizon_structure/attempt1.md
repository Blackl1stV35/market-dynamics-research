# OP1 attempt 1 — A spectral theory of the momentum/reversal horizon structure

**Date:** 2026-08-02.
**Status:** ATTEMPT (pre-verification). Per repo discipline, every claim below is labeled
PROVEN / VERIFIED-NUMERICALLY / ASSUMED / CONJECTURE. Numerical support:
`research/op1_numerics/verify_attempt1_v2.py` and `verify_attempt1_v2_results.json`
(all numbers quoted below are from that run).
**Problem attacked:** OP1 of `papers/efficiency_predictability_survey.md` — derive the
horizons at which the sign of return predictability flips
(reversal → momentum → reversal) from order-flow/impact primitives
(flow-memory exponent γ, impact-decay exponent β, metaorder duration cutoffs,
feedback-trader timescales).

---

## 0. Summary of what is achieved

1. **An exact sign criterion (Lemma 1, PROVEN):** the momentum/reversal sign at horizon
   ℓ — defined as the sign of the autocovariance of consecutive ℓ-period returns
   A(ℓ) — equals, for locally power-law return spectra, the sign of the local
   log-log slope of the return spectral density at frequency ~1/ℓ, with an exact
   constant. This reduces the whole horizon-structure problem to a question about the
   *shape of the return spectral density*, where the propagator machinery is transparent.
2. **A no-go theorem (Proposition 2, PROVEN, elementary):** the scale-free
   propagator/LMF framework — pure power laws, no cutoffs — *cannot* produce any sign
   flip at any horizon, and no formula h\*(γ, β) built from the dimensionless exponents
   alone can exist. Every flip horizon must be proportional to a *dimensionful* timescale
   of the primitives. This explains precisely why OP1 was open: the microstructure
   literature's scaling-regime idealization discards exactly the objects (cutoff scales)
   that horizon selection must come from.
3. **The fast layer (Proposition 3, PROVEN band-by-band):** restoring the two cutoff
   scales that the scaling regime hides — the metaorder sign-memory cutoff τ_m and the
   impact-relaxation crossover τ_G — the calibrated propagator model *generically*
   produces residual predictability bands: a momentum tilt at horizons below τ_m
   (permanent-impact leakage of flow long-memory) and a reversal band on [~τ_m, ~τ_c]
   (liquidity relaxation outliving the flow correlation), with the first sign flip
   pinned at h₁\* ≈ τ_m up to an explicit O(1) factor. Exact multi-band efficiency is
   impossible in this class (Proposition 4).
4. **The slow layer (Proposition 5, PROVEN factor-by-factor):** closing the loop with
   trend-following and value-trading feedback flows (memory scales τ_f ≪ τ_v, gains
   κ_f, κ_v) yields a momentum band at [~h₂\*, ~h₃\*] and a final reversal band beyond
   h₃\* ≈ √(τ_f τ_v) × gain factor, together with an *existence threshold*: the momentum
   band exists only if trend-follower gain beats the residual liquidity-relaxation slope,
   κ_f ≳ β·(τ_G/τ_f)^β. The full empirical sign sequence (+, −, +, −) is reproduced
   with flip horizons matching the closed forms (VERIFIED-NUMERICALLY).
5. **Honest failures, documented:** the criterion linking A(ℓ) to the spectral slope
   is proven only for exact power laws; its localized version fails numerically when a
   band is narrow (~1 decade) next to a strongly amplified band — the precise missing
   lemma is stated in §8. The momentum/long-reversal horizons depend on feedback-agent
   parameters that are *behavioral*, not microstructural — and by the no-go this is
   unavoidable, not a defect of this particular construction.

---

## 1. Objects and standing assumptions

Work in continuous time. All processes are real, jointly stationary, zero-mean, with
spectral densities; equalities between processes are in the L² sense.

**Definition 1 (returns, aggregate returns, the sign functional).**
Let r = (r_t) be the return process (formally r = dp/dt for log-price p), weakly
stationary with spectral density S_r ∈ L¹_loc(ℝ), normalized so that
Cov(r_t, r_{t+τ}) = ∫ (dω/2π) S_r(ω) e^{iωτ}. The ℓ-horizon aggregate return is
R_ℓ(t) = p_{t+ℓ} − p_t = ∫_t^{t+ℓ} r_s ds, with variance

    V(ℓ) = ∫ (dω/2π) S_r(ω) · 4 sin²(ωℓ/2)/ω².

The **horizon-sign functional** is the autocovariance of consecutive non-overlapping
ℓ-returns:

    A(ℓ) := Cov(p_{t+ℓ} − p_t, p_{t+2ℓ} − p_{t+ℓ}).

A(ℓ) > 0 is *momentum at horizon ℓ*; A(ℓ) < 0 is *reversal at horizon ℓ*. A(ℓ) is
exactly the numerator of the time-series-momentum regression coefficient with matched
lookback and holding period (Moskowitz–Ooi–Pedersen-type TSM with L = H = ℓ), so the
empirical sign structure "weekly reversal → 1–12m momentum → 3–5y reversal" is a
statement about the sign of A on three ℓ-intervals. The problem is: derive the zeros
of A from primitives.

**Standing assumption (LINEAR-GAUSSIAN CLOSURE) [ASSUMED].** All agents act through
causal linear filters on observables, and all exogenous inputs are stationary Gaussian.
This is the right first pass for a *second-order* (sign-of-autocovariance) question,
since A(ℓ) is a second-moment functional; but real momentum traders use nonlinear
(sign/threshold) rules, and corrections from nonlinearity are not quantified here
(see §8, R4).

---

## 2. Lemma 1: the exact spectral sign criterion

By stationarity, V(2ℓ) = 2V(ℓ) + 2A(ℓ), so

    A(ℓ) = ½ [V(2ℓ) − 2V(ℓ)] = ∫ (dω/2π) S_r(ω) · B(ωℓ)/ω²,

where (using 1 − cos 2x = 2(1 − cos²x)):

    B(x) := −2(1 − cos x) + (1 − cos 2x) = 2 cos x · (1 − cos x) ∈ [−4, ½]. (2.1)

B is positive for |x| < π/2 and oscillates with decaying influence beyond: A(ℓ) probes
the spectrum near ω ~ 1/ℓ against a zero-mean kernel.

Two elementary but load-bearing properties:

**(P1) Constants are killed.** ∫₀^∞ x^{−2}(1 − cos ax) dx = aπ/2 gives
∫₀^∞ B(x)/x² dx = −2(π/2) + 2(π/2) = 0. Hence **A(ℓ) is invariant under
S_r → S_r + const**: white noise — including microstructure news noise and any i.i.d.
pricing-error component — contributes nothing to A at any horizon. (It *does* enter
V(ℓ), so it dilutes the normalized predictability A/V without moving the zeros of A.)
[PROVEN; also checked numerically: white-noise A ≈ 0.4% of the component integrals.]

**(P2) Exact power laws.**

**Lemma 1.** Let S_r(ω) = c|ω|^{−θ} with θ ∈ (−1, 1), c > 0. Then for every ℓ > 0,

    A(ℓ) = (c/π) · (2^{1+θ} − 2) · C_{1+θ} · ℓ^{1+θ},
    C_s := ∫₀^∞ y^{−1−s}(1 − cos y) dy = −Γ(−s) cos(πs/2) > 0  for s ∈ (0,2),
           (removable singularity at s = 1 with value π/2).

In particular **sign A(ℓ) = sign θ for all ℓ**, and A ≡ 0 iff θ = 0.

*Proof.* Substitute (2.1) into the A-integral and use
∫₀^∞ x^{−2−θ}(1 − cos ax) dx = a^{1+θ} C_{1+θ} (substitution y = ax), applied to the
a = 1 and a = 2 pieces of B. Convergence: B(x) = x² − (7/12)x⁴ + O(x⁶) as x → 0, so the
integrand ~ x^{−θ} at 0 (integrable iff θ < 1); |B| ≤ 4 at ∞, integrand ≤ 4x^{−2−θ}
(integrable iff θ > −1). C_s > 0 because 1 − cos y ≥ 0. The closed form for C_s is the
standard Mellin transform of 1 − cos; sign of the prefactor is sign(2^{1+θ} − 2)
= sign θ. ∎

[PROVEN. Numerically confirmed to relative error ≤ 2.3% (θ = −0.6) and ≤ 0.05%
(θ ∈ {±0.2, ±0.4, +0.6}); the θ = −0.6 error is quadrature discretization.]

**Interpretation.** θ(ω) := −d ln S_r/d ln ω is the *local spectral slope*. Lemma 1
says: for self-similar return processes (fGn: S_r ∝ ω^{1−2H}, θ = 2H − 1), momentum ⇔
H > 1/2, exactly as expected — and gives the exact constant. The operational content
for non-self-similar spectra is the

**Localization principle [CONJECTURE with proven endpoints + numerical support and a
documented failure mode].** If S_r is a product/sum of components each power-law on
wide, well-separated log-frequency bands, then for ℓ log-interior to a band,
sign A(ℓ) = sign θ(1/ℓ), and the zeros of A(ℓ) sit at ℓ ≈ x₀/ω_i where ω_i are the
zeros of θ(ω), x₀ = O(1). Support: exact for a single band (Lemma 1); numerically the
A-zeros track the θ-zeros within 10–30% in all *wide-band* configurations tested
(§7, e.g. flips [1.75, 30.0, 292] vs θ-roots [2.27, 36.5, 287]). Failure mode: in a
configuration where the middle reversal band is only ~1 decade wide next to a
feedback-amplified momentum band, θ has three zeros (3.9, 30, 225) but A has only one
(257) — the narrow band is present in the spectrum but *masked* in A, because the A-kernel
B(ωℓ)/ω² has ℓ²-mass at ω ≪ 1/ℓ that imports the neighboring band's (amplified)
contribution. The precise missing lemma is stated in §8 (R1). Everything downstream
that depends on localization is flagged where used.

---

## 3. Proposition 2: the scale-free no-go, and a dimensional obstruction

The single-asset propagator model (Bouchaud et al. 2004; TQP ch. 13): price = past
order flow passed through a decaying impact kernel,
p_t = ∫_{−∞}^t G(t−s) q_s ds + noise, so in transfer-function form
r̂(ω) = T(ω) q̂(ω) + ξ̂(ω), T(ω) := iω Ĝ(ω), and

    S_r(ω) = |T(ω)|² S_q(ω) + S_ξ.                                          (3.1)

The Lillo–Mike–Farmer mechanism gives order-flow sign long-memory
C_q(τ) ~ τ^{−γ}, γ = α − 1 ∈ (0,1), i.e. S_q(ω) ~ c_γ ω^{γ−1} (ω → 0); the empirical
propagator is G(ℓ) ~ ℓ^{−β}, i.e. T(ω) ~ t₀(iω)^β; and the diffusivity balance is
β = (1−γ)/2. The classical result drops out of (3.1) in one line:
|T|²S_q ∝ ω^{2β+γ−1} = const iff 2β = 1 − γ.

**Proposition 2 (no-go).** In the scale-free idealization — T(ω) = t₀(iω)^β and
S_q(ω) = c_γ ω^{γ−1} exactly, on all of (0, ∞) — S_r is an exact power law plus a
constant, hence by Lemma 1 and (P1), A(ℓ) has **constant sign on (0, ∞)**:

- β = (1−γ)/2 ⟹ A ≡ 0 (no predictability at any horizon);
- β < (1−γ)/2 ⟹ A(ℓ) > 0 for all ℓ; β > (1−γ)/2 ⟹ A(ℓ) < 0 for all ℓ.

**No sign flip at any horizon is possible.** Moreover: γ and β are dimensionless, so no
function h\*(γ, β) can have the dimension of time; *every* flip horizon in *any* theory
must be proportional to a dimensionful timescale among the primitives, with the
exponents entering only through O(1) prefactors and through selecting *which* scale.
[PROVEN — trivial, but it is the precise reason OP1 was open: the propagator/LMF
literature works in the scaling regime, where the answer is identically "no flips";
the flips live in the cutoff structure that the scaling regime deliberately discards.
It also implies the task "derive h\* from (γ, β)" as literally posed is impossible; the
correct target is h\* as (scale) × (function of γ, β, gains), which is what follows.]

---

## 4. The fast layer: restoring the two microstructural cutoffs

### 4.1 Model [ASSUMED structure, empirically motivated]

- **(F1) Flow memory with cutoff.** S_u(ω) = c_u (τ_m^{−2} + ω²)^{(γ−1)/2}
  (Matérn form: C_u(τ) ~ τ^{−γ} for τ ≪ τ_m, exponential cutoff beyond).
  τ_m = the longest correlated-execution scale (metaorder duration/splitting-memory
  cutoff). Via LMF, τ_m ≈ Q_max/(η V̄): execution time of the largest metaorders
  (participation rate η, market volume rate V̄). Empirically days-to-weeks
  (sign-ACF power law measured out to ~2 weeks, Lillo–Farmer 2004).
- **(F2) Impact kernel = permanent + transient.**
  T(ω) = G_∞ + g̃ (iω)^β, with g̃ := G_∞ τ_G^β. τ_G is the **impact-crossover time**:
  the lag at which the remaining transient impact equals the permanent level
  (G(τ_G) − G_∞ = G_∞). Permanent components of metaorder impact are standard
  (plateau at ~2/3 of peak in the metaorder literature); slow transient relaxation over
  days-to-weeks is documented (Brokmann–Sérié–Kockelkoren–Bouchaud 2015 — memory-cited,
  re-verify). Variant (F2′): transient truncated at τ_c > τ_G,
  T(ω) = G_∞ + g̃[(1/τ_c + iω)^β − τ_c^{−β}], G_eff := T(0) = G_∞ requires the stated
  parameterization; note τ_c > τ_G is *required* for the effective permanent impact at
  intermediate frequencies to stay positive — with τ_c < τ_G the truncation removes the
  transient while it still exceeds the permanent level and the effective plateau goes
  negative (found the hard way in numerics v1; documented in the v2 script header).
- **(F3) High-frequency balance.** β = (1−γ)/2. IMPOSTED, not derived — this is the
  empirically enforced diffusivity balance; *why* the market self-organizes to it is the
  microstructure survey's OP4 and is inherited, not solved, here.
- **(F4) News noise.** S_ξ ≥ 0 constant. By (P1) it never moves a zero of A.

### 4.2 Band structure [PROVEN, band-by-band asymptotics]

Write q := ωτ_G, c_β := cos(πβ/2), and split the local slope
θ(ω) = θ_u(ω) + θ_T(ω), where

    θ_u(ω) = −d ln S_u/d ln ω = (1−γ) ω²/(τ_m^{−2} + ω²)  ∈ (0, 1−γ),  strictly ↑,
    θ_T(ω) = −d ln|T|²/d ln ω = −2β (c_β q^β + q^{2β}) / (1 + 2c_β q^β + q^{2β}) ∈ (−2β, 0).

**Sub-lemma (monotonicity of θ_T).** With z := q^β, f(z) := (c_β z + z²)/(1 + 2c_β z + z²)
has f′(z) ∝ c_β + 2z + c_β z² > 0, so θ_T = −2β f(q^β) is strictly decreasing in ω, from
0 (ω → 0) to −2β (ω → ∞). [PROVEN — direct differentiation, shown in full in the
derivation; the numerator of f′ is c_β + 2z + c_β z².]

Assume **Ordering I: τ_m < τ_G** (flow memory shorter than impact relaxation — the
empirically relevant case if Brokmann-type slow relaxation holds). Using 2β = 1 − γ:

- **Band HF (ω ≫ 1/τ_m):** θ_u ≈ 2β(1 − (ωτ_m)^{−2}), θ_T ≈ −2β(1 − c_β q^{−β}), so
      θ(ω) ≈ 2β c_β (ωτ_G)^{−β} − 2β(ωτ_m)^{−2} > 0  for ω large.
  **Momentum tilt at horizons below τ_m.** Mechanism: the balance β = (1−γ)/2 whitens
  only the transient²×flow-memory component of S_r; the *permanent-impact × flow-memory*
  component G_∞²S_u ∝ ω^{γ−1} and the cross term ∝ ω^{β+γ−1} are **not** compensated and
  both rise toward low ω. Permanent impact of long-memory flow trends the price:
  **momentum leakage**. Its relative amplitude at ω is ~2c_β(ωτ_G)^{−β}, i.e. grows like
  ℓ^β up to ℓ ~ τ_m.
- **Band MID (1/τ_G ≪ ω ≪ 1/τ_m):** θ_u ≈ 2β(ωτ_m)² ≈ 0, θ_T ≈ −2β:
      θ ≈ −2β = −(1−γ) < 0.
  **Reversal band.** Mechanism: the transient response — calibrated to compensate
  power-law flow memory — keeps mean-reverting the price at lags where the metaorder
  correlation that justified it is exhausted. Uncompensated liquidity relaxation.
- **Band LOW (ω ≪ 1/τ_G, untruncated):** θ ≈ −2β c_β (ωτ_G)^β → 0⁻: reversal decaying
  to zero; the market is efficient in the ℓ → ∞ limit *from the reversal side*.
  Under (F2′), θ instead decays like ω² below 1/τ_c (analytic corrections), i.e. the
  reversal pressure is *exhausted* beyond τ_c — this distinction decides h₂\* in §5.

**Proposition 3 (first flip pinned at τ_m).** Under Ordering I, θ is continuous,
negative on Band MID and positive in Band HF, so it has at least one zero
ω₁ ∈ (1/τ_G-side, ∞); since θ(1/τ_m) ≈ β − 2βμ < 0 where
μ := f(z₁), z₁ := (τ_G/τ_m)^β, every zero satisfies ω₁ > 1/τ_m, and the root equation
θ_u(ω₁) = |θ_T(ω₁)| with the monotonicity sub-lemma gives the estimate

    h₁\* = 1/ω₁ ≈ τ_m · √((1−μ)/μ),   μ = (c_β z₁ + z₁²)/(1 + 2c_β z₁ + z₁²).   (4.1)

**h₁\* < τ_m always**, approaching τ_m as τ_G/τ_m → 1⁺. γ and β enter only through the
prefactor, as Proposition 2 requires. *Uniqueness* of the zero is NOT proven (θ is a sum
of an increasing and a decreasing function); it holds numerically for all tested
parameters. [PROVEN except uniqueness; VERIFIED-NUMERICALLY: γ = 0.5, τ_m = 5, τ_G = 50
⟹ (4.1) gives h₁\* ≈ 0.74·τ_m = 3.7; measured θ-zero 3.55, measured A-zero 3.17.]

**Proposition 4 (no exact multi-horizon efficiency) [PROVEN].** In model (F1)–(F4) with
G_∞ > 0 and g̃ > 0, S_r is real-analytic on (0, ∞) and non-constant (θ(ω) → 0⁻ or 0⁺ at
the ends but is ≠ 0 on interior bands as computed above); hence S_r cannot be constant
on any open interval (real-analyticity: constancy on an interval forces constancy
everywhere, contradicting the band asymptotics), so **A(ℓ) ≢ 0: residual predictability
at some horizon is unavoidable**. The diffusivity balance can enforce efficiency only
asymptotically, never uniformly across horizons — "liquidity molasses" is necessarily
leaky at its edges.

**Ordering II (τ_G < τ_m), for completeness:** the mid band flips to momentum
(uncompensated flow memory through permanent impact), giving sign(band) =
sign(τ_m − τ_G): *flow memory outliving compensation ⟹ momentum; compensation
outliving flow memory ⟹ reversal.* [PROVEN by the same band computation;
VERIFIED-NUMERICALLY: τ_m = 20, τ_G = 2 gives momentum out to ℓ ≈ 2τ_m, then weak
residual reversal.]

The empirically relevant assignment for equities/indices — sub-week/monthly-scale
positive index autocorrelation (Lo–MacKinlay) coexisting with ~1-month reversal
(the "skip month" of the momentum literature) — corresponds to Ordering I with
τ_m ~ days–2 weeks, τ_c ~ 1–2 months. The *individual-stock* weekly reversal is
stronger because idiosyncratic flow has a larger transient/inventory share (larger
g̃ relative to G_∞ at those scales) — consistent with the model's amplitude-dependence
of the HF-band sign, but this cross-sectional statement is [CONJECTURE].

---

## 5. The slow layer: feedback closure and the momentum band

### 5.1 Model [ASSUMED structure]

Two feedback populations act on top of the exogenous flow u:

- **Trend followers**, flow q^f_t = g_f · EMA_{τ_f}[r]_t: in Fourier,
  q̂^f = g_f r̂/(1 + iωτ_f). τ_f = trend lookback scale (months).
- **Value traders**, flow q^v_t = −g_v (p_t − EMA_{τ_v}[p]_t): mean-revert price toward
  a slowly-updated anchor, memory τ_v (years). In Fourier,
  (p − EMA_{τ_v}[p])^ = [iωτ_v/(1+iωτ_v)] p̂ = [τ_v/(1+iωτ_v)] r̂ (since r̂ = iω p̂), so
  q̂^v = −g_v τ_v r̂/(1 + iωτ_v): **value trading is exactly anti-trend at long
  timescale** — the two populations differ only in sign and memory scale.

Closing r̂ = T(q̂_u + q̂^f + q̂^v) + ξ̂:

    S_r(ω) = S_r^{(0)}(ω) / |D(ω)|²,   D(ω) := 1 − T(ω)F(ω),
    F(ω) = (g_f τ_f/(1+iωτ_f)) − (g_v τ_v/(1+iωτ_v))  ... (units: with the EMA
    convention above, g_f τ_f ↦ effective gain; define dimensionless
    κ_f := G_∞ g_f τ_f,  κ_v := G_∞ g_v τ_v.)                              (5.1)

At the frequencies where feedback matters (ω ≪ 1/τ_c), T ≈ G_∞, so
D(ω) ≈ 1 − κ_f/(1+iωτ_f) + κ_v/(1+iωτ_v).

**Stability [PROVEN, Routh–Hurwitz].** The closed-loop poles are the zeros of
(1+sτ_f)(1+sτ_v)D(s) = τ_fτ_v s² + [τ_f + τ_v + κ_vτ_f − κ_fτ_v]s + (1 − κ_f + κ_v).
Both coefficients positive ⟺ stable ⟺

    κ_f < 1 + κ_v   and   κ_f < 1 + τ_f/τ_v + κ_v τ_f/τ_v  (binding: κ_f ≲ 1 + κ_v τ_f/τ_v).

κ_f ↑ threshold ⟹ poles approach the imaginary axis ⟹ underdamped stochastic
oscillation of price around value with natural frequency
ω_n = √((1−κ_f+κ_v)/(τ_fτ_v)) — the Chiarella/extended-Chiarella endogenous cycle
recovered as the resonance of this loop. In the underdamped regime A(ℓ) would show
*additional* sign flips at multiples of the half-period (echoes); their empirical
absence (long-horizon estimates show one reversal, noisily) suggests near-critical
damping. [Echo prediction: CONJECTURE, not numerically explored here.]

### 5.2 Sign structure [PROVEN factor monotonicity; flip formulas asymptotic]

For τ_f ≪ τ_v the two factors separate approximately:
|D|² ≈ [((1−κ_f)² + x²)/(1 + x²)] · [((1+κ_v)² + y²)/(1 + y²)], x = ωτ_f, y = ωτ_v.

- Trend factor: ((1−κ_f)²+x²)/(1+x²) is strictly increasing in x for κ_f ∈ (0, 2)
  [PROVEN: d/dx² = (1 − (1−κ_f)²)/(1+x²)² > 0]. Its contribution to θ is
      s_f(x) = 2x²(1 − a_f)/((a_f + x²)(1 + x²)) > 0,  a_f := (1−κ_f)²,
  peaked at x = a_f^{1/4} with peak value **2κ_f/(2−κ_f)** — momentum injection
  centered at horizon ~τ_f.
- Value factor: ((1+κ_v)²+y²)/(1+y²) is strictly decreasing in y [same computation,
  a_v := (1+κ_v)² > 1]. Contribution s_v(y) = −2y²(a_v − 1)/((a_v + y²)(1 + y²)) < 0 —
  reversal injection centered at horizon ~τ_v.

**Proposition 5 (existence threshold for the momentum band).** The total slope at the
trend factor's peak is ≈ 2κ_f/(2−κ_f) − θ_res(1/τ_f) + O(τ_f/τ_v terms), where
θ_res is the residual fast-layer reversal slope (§4.2 Band LOW):
θ_res(ω) = 2β c_β (ωτ_G)^β untruncated, or exhausted beyond τ_c under (F2′). Hence a
momentum band exists iff (leading order, wide separation)

    2κ_f/(2−κ_f)  >  2β cos(πβ/2) (τ_G/τ_f)^β        [untruncated],       (5.2)

i.e. **trend-following gain must exceed a threshold set by microstructure** — the
residual liquidity-relaxation slope at the trend horizon. For β = 1/4,
τ_G/τ_f = 50/125: threshold κ_f ≈ 0.27. This inequality is the genuine
micro-behavioral bridge in this construction: the momentum band's *location* is
behavioral (τ_f), but its *existence* is gated by the microstructure exponent β and
scale τ_G. [Slope inequality PROVEN at the stated order; its transfer to A via
localization is subject to §2's caveat — and the masking counterexample in §7 is
exactly a violation of (5.2)'s sufficiency for *visibility in A* at modest separation.]

**Flip horizons.** Zeros of θ between the bands (exact root equations are explicit
rational/power balances; closed forms in the wide-separation, small-slope limit):

- **h₂\* (reversal → momentum):** balance s_f-tail against θ_res.
  Untruncated: 2(1−a_f)(ωτ_f)^{−2}/a_f·(a_f+…) ≈ 2βc_β(ωτ_G)^β at the crossing gives
      h₂\* ≈ [ β c_β τ_G^β τ_f² a_f / (1−a_f) ]^{1/(2+β)}   (weighted geometric mean
      of τ_f and τ_G, exponent weights 2/(2+β) and β/(2+β));
  truncated (F2′): the reversal pressure dies at τ_c, so h₂\* is pinned in [τ_c/2, τ_f],
  moving toward τ_f as κ_f ↓ (weaker trend takes longer to overcome the residue).
  [Asymptotics PROVEN; numbers: measured h₂ ranges 30–244 across the sweep exactly per
  this monotonicity.]
- **h₃\* (momentum → long reversal):** balance the trend factor's low-frequency tail
  s_f ≈ 2x²(1−a_f)/a_f against the value factor's high-frequency tail
  |s_v| ≈ 2(a_v−1)/y²:

      h₃\* ≈ √(τ_f τ_v) · [ (1−a_f) / (a_f (a_v − 1)) ]^{1/4},
      a_f = (1−κ_f)², a_v = (1+κ_v)².                                       (5.3)

  **The momentum→reversal flip sits at the geometric mean of the trend and value
  memory scales**, modulated by a fourth root of the gain ratio. Monotonicity sanity:
  ↑κ_f pushes the flip out; ↑κ_v pulls it in. With τ_f ≈ 6 months, τ_v ≈ 5 years,
  κ_f = 0.5, κ_v = 1: h₃\* ≈ 1.6 years — squarely between the empirical momentum band
  (≤ 1y) and the long reversal (3–5y). [Derivation PROVEN in the stated limit; the
  small-x/large-y tail approximation overestimates the true root by ~25–35% at the
  tested parameters (predicted 395 vs measured θ-root 287) — the exact root equation
  should be used quantitatively, (5.3) is the scaling law.]

---

## 6. Synthesis

**Main result (conditional theorem + numerics).** Under: linear-Gaussian closure;
fast layer (F1)–(F4) in Ordering I with truncation τ_c > τ_G; feedback layer (5.1) with
stability, 0 < κ_f satisfying (5.2), κ_v > 0; and scale separation
τ_m < τ_G < τ_c ≪ τ_f ≪ τ_v — the local spectral slope θ(ω) is:
positive on (1/τ_m, ∞), negative on (1/τ_c, 1/τ_m), positive on (1/h₃\*, 1/h₂\*),
negative on (0, 1/h₃\*) [each band-sign PROVEN; "exactly three zeros"
VERIFIED-NUMERICALLY only], and A(ℓ) realizes the sign sequence

    momentum (ℓ < h₁\*) → reversal (h₁\* < ℓ < h₂\*) → momentum (h₂\* < ℓ < h₃\*)
    → reversal (ℓ > h₃\*)

with h₁\* ≈ τ_m·√((1−μ)/μ) [eq. 4.1], h₂\* ∈ [τ_c/2, τ_f] [§5.2], h₃\* ≈ √(τ_fτ_v)
× gain factor [eq. 5.3] — PROVIDED the localization principle applies (bands wide and
strong enough; see §7 for both the confirming run and the masking counterexample).

**Answer to "why several flips, not one":** each flip is the crossover between a
*stabilizing* and a *destabilizing* channel adjacent in timescale. In increasing order:
permanent-impact leakage of metaorder flow (destabilizing, ≤ τ_m) → liquidity
relaxation (stabilizing, τ_m…τ_c) → trend-following (destabilizing, ~τ_f) →
value-anchoring (stabilizing, ≥ τ_v). Four channels, alternating character, three
interior crossovers. The alternation itself is an *input* (the ecology happens to
alternate in timescale); a selection argument for why fast destabilizers and slow
stabilizers must alternate (fast positive feedback would be removed by blow-up;
un-anchored slow ends would be non-stationary) is [HEURISTIC].

**Table: flip horizons vs measurable primitives.**

| flip | formula (leading order) | primitives | how to measure |
|---|---|---|---|
| h₁\*: momentum→reversal | τ_m √((1−μ)/μ), μ = f((τ_G/τ_m)^β) | τ_m (sign-memory cutoff), γ, β, τ_G | departure of order-sign ACF from power law; broker metaorder data (τ_m ≈ Q_max/ηV̄) |
| h₂\*: reversal→momentum | ∈ [τ_c/2, τ_f]; untruncated: (βc_βτ_G^βτ_f²a_f/(1−a_f))^{1/(2+β)} | τ_c (impact-relaxation exhaustion), κ_f, τ_f | metaorder impact-decay curves; trend-fund flows/AUM |
| h₃\*: momentum→reversal | √(τ_fτ_v)·[(1−a_f)/(a_f(a_v−1))]^{1/4} | τ_f, τ_v, κ_f, κ_v | fund turnover & rebalancing horizons; value-strategy AUM |
| momentum-band existence | 2κ_f/(2−κ_f) > 2βc_β(τ_G/τ_f)^β | κ_f vs (β, τ_G) | joint |

Falsifiable implications: (i) markets/epochs with thinner trend-following capital
(κ_f ↓) should show *later and weaker* momentum onset, with the band vanishing below
the (5.2) threshold; (ii) shrinking MM relaxation times (electronic market-making:
τ_G, τ_c ↓) shrink the short-reversal band — qualitatively consistent with the
post-1990s disappearance of index weekly autocorrelation; (iii) instruments with
longer metaorder splitting (τ_m ↑) have their first flip later.

---

## 7. Numerical verification (all numbers from `verify_attempt1_v2_results.json`)

Method: S_r built directly from the transfer functions; C_r by FFT (2²⁴ points,
ω_max = 512 rad/day); A(ℓ) by the exact triangular-kernel sums
A(ℓ) = ∫₀^ℓ uC(u)du + ∫_ℓ^{2ℓ}(2ℓ−u)C(u)du; θ-roots independently from the analytic
spectrum on a log grid. Daily units; parameters chosen for empirical plausibility
(γ = 0.5 ⟹ β = 0.25; τ_m = 5d; τ_G = 15–50d; τ_c = 60d; τ_f = 125–500d;
τ_v = 10τ_f; κ_f = 0.2–0.5; κ_v = 1).

1. **Lemma 1 constant:** matches to ≤ 0.05% (≤ 2.3% at θ = −0.6, discretization).
2. **Fast layer, Ordering I** (τ_m = 5, τ_G = 50, no feedback): signs
   (+,+,+,+ | −,−,…) across ℓ = 0.1…15000 with single flip at 3.17;
   θ-root 3.55; formula (4.1): 3.7. Normalized ρ(ℓ) = A/V reaches −0.11 in the
   reversal band, +0.05 in the leakage band — sane magnitudes.
3. **Ordering II** (τ_m = 20, τ_G = 2): momentum out to ℓ ≈ 41 ≈ 2τ_m, then weak
   reversal — confirms sign(band) = sign(τ_m − τ_G).
4. **Full model, truncated transient** (τ_m 5, τ_G 15, τ_c 60, κ_f .5, τ_f 125,
   κ_v 1, τ_v 1250): **A-flips [1.75, 30.0, 292] vs θ-roots [2.27, 36.5, 287]** —
   the full (+,−,+,−) sequence, localization good to 10–30%. ρ: −0.04 (short
   reversal), +0.10 (momentum), −0.3 (long reversal; somewhat stronger than the
   empirical ~−0.1, uncalibrated).
5. **Masking counterexample (untruncated variant):** θ-roots [3.9, 30, 225] but A-flip
   only [257]: the 1-decade reversal band is masked in A by the amplified trend band
   (min|D|² = 0.17 ⟹ ×5.7 amplification). Localization is NOT parameter-free.
6. **Sweep:** across κ_f ∈ {.2,.3,.5}, τ_f ∈ {250,500}, τ_G ∈ {15,40}: whenever flips
   are visible in A they sit within ~10–30% of θ-roots; visibility requires κ_f ≥ ~0.3
   at these separations; h₂ moves out as κ_f ↓ (46→244) exactly as §5.2 predicts.

---

## 8. What is missing — the precise open remainder

- **R1 (the missing localization lemma).** Needed statement: *let S = S₀·Π_j M_j(ω)
  with each ln M_j of bounded log-derivative and slope features at scales ω_j with
  separations σ = min|ln(ω_j/ω_{j+1})| and strengths s_j = sup|d ln M_j/d ln ω|; then
  each zero of θ produces a zero of A within distance C(s)/σ in log-horizon, provided
  [a quantitative condition of the form: band log-width × band strength ≳ neighboring
  band strength × kernel leakage ℓ²∫_{far} (S−S_ref)]*. The ℓ²-mass of B(ωℓ)/ω² at
  ωℓ ≪ 1 is the obstruction; the T4-A run is a genuine counterexample to any
  condition-free version. I could not close this lemma cleanly — the far-band integral
  ∫(S − S_ref) is not sign-definite and partial summation did not yield a usable bound
  before this attempt's time ran out. This is the single gap between "the spectrum has
  the multi-band sign structure" (proven band-by-band) and "A(ℓ) flips at the stated
  horizons" (currently: proven for exact power laws + verified numerically in wide-band
  regimes).
- **R2.** Exactness of the zero count of θ (three) is numerical; uniqueness of the
  Proposition-3 zero likewise.
- **R3.** κ_f, τ_f, κ_v, τ_v are exogenous. The mean-field-game route (approach (b) of
  the task) — deriving the feedback kernels from optimizing agents with heterogeneous
  reaction lags — was not attempted; it is the natural continuation and would turn
  (5.2)/(5.3) from "given the ecology" statements into equilibrium statements. Note the
  no-go says some behavioral/institutional timescale *must* appear; MFG would derive
  *which*.
- **R4.** Linear-Gaussian closure: real trend followers are nonlinear (sign, breakout);
  A is second-order so the linear theory captures the right object, but nonlinear
  feedback can shift thresholds and add harmonics — unquantified.
- **R5.** The HF balance β = (1−γ)/2 is imposed (inherited OP4); h₂\* depends on the
  untested truncation form of the transient kernel between τ_G and τ_f.
- **R6 (literature positioning, to be adversarially checked).** Believed-new: the
  no-go/dimensional obstruction as an explanation of OP1's openness; the sign
  criterion with exact constant; the [τ_m, τ_c] reversal band with sign(τ_m − τ_G)
  classification; the existence threshold (5.2); the √(τ_fτ_v) law (5.3). Known-adjacent
  (memory-cited): trend+value two-timescale models (Chiarella; Majewski–Ciliberti–
  Bouchaud 2020) produce oscillations but take *both* timescales as behavioral inputs
  and do not couple to the propagator layer or derive the short-reversal band;
  multi-timescale latent liquidity (Benzaquen–Bouchaud 2018) treats impact, not the
  sign structure of A. A verification pass must confirm none of this is a relabeled
  known result.

## 9. Relation to the M1 validation data (xauusd_system) — stated honestly

The empirical numbers there (XAUUSD signal-edge insignificant beyond h ≈ 40 M1 bars;
USDJPY beyond h ≈ 10; GBPJPY none) measure **signal-conditional forward-return decay**,
not the unconditional A(ℓ); and they live at ℓ ≈ 5–160 minutes, inside this theory's
sub-τ_m leakage band, far below the daily-to-yearly flips the theory targets. The only
contact: in the model, conditional-edge persistence at sub-τ_m horizons increases with
the flow-memory cutoff τ_m and the permanent/transient mix; "XAUUSD decays slower than
USDJPY" is *consistent* with gold carrying longer metaorder-splitting memory than
M1 dealer-dominated USDJPY, and GBPJPY's null edge with its flow being largely
triangular-arbitrage-derived — but no per-instrument (γ, τ_m, τ_G) measurements exist
in either repo, so this is a consistency narrative, not a validation. To make it a
test: estimate per-instrument sign-ACF cutoffs from tick data and check the ordering
τ_m(XAU) > τ_m(JPY). I explicitly decline to claim the M1 numbers support the theory.

## 10. Honest self-assessment

Proven, self-contained: Lemma 1 (+P1), Proposition 2 (no-go + dimensional
obstruction), the band-slope computations and monotonicity sub-lemmas, Proposition 4,
stability, factor monotonicities, and the flip-horizon asymptotics *as statements about
θ(ω)*. Numerically verified but not proven: the transfer from θ to A beyond exact
power laws (with a real counterexample bounding what can be true), zero counts, and
closed-form accuracy (~30%). Not derived: the feedback ecology's parameters — provably
cannot be derived from (γ, β) alone, so the theory's honest claim is: **microstructure
fixes the first flip and the short-reversal band and *gates* the momentum band's
existence; the momentum and long-reversal horizons are set by the feedback ecology's
timescales through (5.2)/(5.3).** That is a real, falsifiable, partially-proven bridge
— not yet a theorem end-to-end, and the missing piece is exactly R1.
