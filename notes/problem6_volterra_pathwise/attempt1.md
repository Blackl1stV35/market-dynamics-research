# Problem 6, Attempt 1 — Pathwise uniqueness for the Volterra square-root SDE (rough Heston)

Date: 2026-08-02. Attempt agent: Fable-5. Builds on `papers/rough_volatility_survey.md` §2.2 and §5 (P1).
Awaiting adversarial verification per repo process; labels below are the attempt agent's own.

**Outcome in one line:** P1 remains OPEN, as expected — but this attempt (i) upgrades the survey's
[RECENT-UNVERIFIED] atom-at-zero claim to verified (two independent June-2026 proofs located, the
core of one checked line by line), (ii) identifies the *exact* quantitative mechanism by which the
best known pathwise-uniqueness theorem (Prömel–Scheffels) excludes the square-root case — a
two-sided exponent squeeze whose demand becomes *infinite*, not merely unmet, at ξ = 1/2, and
(iii) proves two modest but (to my knowledge) new results with full proofs: pathwise uniqueness up
to the first zero-hitting time with separation-only-at-the-boundary (Theorem A), and the
impossibility of the solution sitting at zero on any time interval — "memory resurrection"
(Theorem B). Together with the 2026 boundary results, Theorem B shows the zero set is, with
positive probability, a nowhere-dense closed set of *positive Lebesgue measure* — a
fat-Cantor-type, sticky-like boundary structure with no classical diffusion analogue. This
localizes P1 entirely at the boundary and sharpens the case that the answer is more likely
negative (no strong solution / pathwise uniqueness fails) than positive, while identifying one
concrete mechanism (memory pinning of excursion starts) that could still save uniqueness.

---

## 1. Setup and conventions

The object (survey P1): the scalar Volterra square-root (rough Heston variance / Volterra CIR)
equation

    (RH)   V_t = v0 + ∫_0^t K(t−s) (b − κ V_s) ds + ν ∫_0^t K(t−s) √(V_s) dW_s ,

with v0 > 0, b ≥ 0, κ ≥ 0, ν > 0, and fractional kernel

    K(t) = K_H(t) = t^{H−1/2} / Γ(H+1/2),   H ∈ (0, 1/2).

Three exponent conventions coexist in the literature; fix the dictionary once:

| quantity | here | Abi Jaber et al. / FGW | Prömel–Scheffels (PS) |
|---|---|---|---|
| kernel | t^{H−1/2} | t^{α−1}/Γ(α), α = H + 1/2 ∈ (1/2,1) | (t−s)^{−α_PS}, α_PS = 1/2 − H ∈ (0,1/2) |
| path Hölder regularity of V | H− | (α − 1/2)− | (1/2 − α_PS)− |

Standing known facts (all [PROVEN], see survey §2.2):
- Weak existence of a continuous nonnegative solution and uniqueness in law:
  Abi Jaber–Larsson–Pulido, *Affine Volterra processes*, AAP 2019 (arXiv 1708.08796), Thm 6.1;
  Fourier–Laplace transform via the Riccati–Volterra equation.
- Moment bound for **any** solution (not just the constructed one): AJLP Lemma 3.1 —
  sup_{t≤T} E|V_t|^p < ∞ for all p, under linear growth. (Their proof is exactly the truncation
  f_n(t) = E[|X_t|^p 1_{t<τ_n}] + singular-Grönwall argument; I rely on this below.)
- Pathwise uniqueness / strong existence: **open** for (RH). Best general result:
  Prömel–Scheffels, arXiv 2212.08029 (SPDE: Anal. Comp. 2025), analyzed in §3.

Pathwise uniqueness here always means: two solutions on the *same* filtered space, driven by the
*same* Brownian motion, with the same data, are indistinguishable.

---

## 2. The June-2026 boundary results: located and verified

The survey cited arXiv 2606.07482 as [RECENT-UNVERIFIED] ("atom at zero … if it holds up").
Both the paper and an independent companion are real; I fetched both LaTeX sources and verified
the mechanism of the first in detail.

### 2.1 Bourdon–Jeannin (arXiv 2606.07482) — the atom, verified

A. Bourdon, T. Jeannin (CERMICS), *Moments and Boundary Attainment in Volterra Volatility
Models: Bergomi and Rough Heston*, submitted 2026-06-05. Their Theorem 3: for every T > 0,

    P(V_T = 0) ≥ exp( − v0 · [4H Γ(1/2−H)² / (ν² Γ(1−2H)²)] · T^{−2H}
                      − b · [8H Γ(1/2−H) / (ν² (1−2H) Γ(1−2H))] · T^{1/2−H} )  > 0,

for **all** parameter values v0 > 0, b ≥ 0, κ ≥ 0, ν > 0, H ∈ (0,1/2). Hence
P(inf_{t≤T} V_t = 0) > 0 for every T: no Feller-type condition can make the boundary
inaccessible in the rough regime.

**Mechanism (reconstructed and checked).** Affine transform: E[e^{−λV_T}] =
exp(−v0 (R_H * y_λ)(T) − b ∫_0^T y_λ), where y_λ solves the Riccati–Volterra equation
y_λ = λK_H − K_H * (κ y_λ + (ν²/2) y_λ²) and R_H(dt) = t^{−H−1/2}/Γ(1/2−H) dt is the
resolvent of the first kind (R_H * K_H = 1). The two key steps:

1. Applying the Riemann–Liouville derivative D^{H+1/2} to the Riccati equation *annihilates
   the λ-dependence*: D^{H+1/2} y_λ = −κ y_λ − (ν²/2) y_λ² for t > 0, for every λ.
2. The power function ȳ(t) = A t^{−(H+1/2)} is a strict supersolution of this fractional ODE
   for A > A_* := 4H Γ(1/2−H)/(ν² Γ(1−2H)), because
   D^{H+1/2}( t^{−H−1/2} ) = [Γ(1/2−H)/Γ(−2H)] t^{−2H−1} = −[2H Γ(1/2−H)/Γ(1−2H)] t^{−2H−1},
   (I re-derived this via Γ(−2H) = Γ(1−2H)/(−2H); signs check out), so the (ν²/2)ȳ² term
   dominates for A > A_*. A Riemann–Liouville endpoint maximum principle (Al-Refai type; they
   verify the needed C¹ regularity of y_λ on (0,∞) via Abel regularization, and y_λ ≤ λK_H
   gives y_λ = o(t^{−H−1/2}) at 0+, so the barrier dominates initially) yields the
   **λ-uniform** bound 0 ≤ y_λ(t) ≤ A t^{−H−1/2}.

Since H + 1/2 < 1, this bound is *integrable at 0*; both −v0(R_H*y_λ)(T) (Beta integral) and
−b∫y_λ stay bounded uniformly in λ, and monotone convergence e^{−λV_T} → 1_{V_T=0} gives the
atom. **I verified the barrier computation, the supersolution inequality, the maximum-principle
step and the Beta-function evaluations by hand; the inputs taken on faith are the AJLP transform
formula and Riccati theory, which are established literature. Verification status: the
computational core is CONFIRMED by me; I did not re-derive the Abel-regularization regularity
lemma but its statement is standard (Gorenflo–Vessella).**

**Where the classical case escapes.** For K ≡ 1 (H = 1/2 formally), the same scheme gives the
ODE Riccati blow-down y_λ(t) ~ 2/(ν² t) as λ → ∞, which is *not* integrable at 0: the b-penalty
exp(−b∫_0^T y_λ) → 0, killing the lower bound — consistent with the classical fact that CIR with
b > 0 has no atom. The entire phenomenon is the integrability of the fractional Riccati
blow-down t^{−(H+1/2)}, i.e. exactly H < 1/2. This is the cleanest possible statement of "why
roughness creates the atom".

### 2.2 Friesen–Gerhold–Wiedermann (arXiv 2606.07290) — independent, two-sided, more general

M. Friesen, S. Gerhold, K. Wiedermann, *Boundary behaviour of the Volterra square-root
process*, contemporaneous and independent (each cites the other as such). For completely
monotone kernels, K(t) = t^{α−1} ℓ(t)/Γ(α), ℓ slowly varying at 0, α = H + 1/2 ∈ (1/2, 1):

- **Rough case:** two-sided small-time bounds
  exp(−(1−ε) C*(α) Λ_α(t)/σ²) ≥ P[X_t = 0] ≥ exp(−(1+ε) C_*(α) Λ_α(t)/σ²) > 0, and for the
  pure fractional kernel with β = 0 (no linear drift) an **exact formula**
  P[X_t = 0] = exp(−C_*(α) Λ_α(t)/σ²). Their lower bound coincides with Bourdon–Jeannin's.
- **Regular case (K ∈ C¹(R_+), K(0) < ∞):** P[X_t = 0] = 0 for all t > 0, finiteness of
  negative moments under a time-dependent Feller-type condition
  γ_−(t) = 2(x0 L_0(t) + b)/(σ² K(0)) > p, and non-attainment of zero up to T when γ_−(T) ≥ 1.
- **Consequence they draw (their EMM section), important for us:** with
  L_t = ∫_0^t 1_{{X_s = 0}} ds, Fubini gives E[L_t] = ∫_0^t P[X_s = 0] ds > 0, so
  **P[Leb{s ≤ t : X_s = 0} > 0] > 0**: the rough Volterra CIR spends positive Lebesgue time at
  the boundary, with positive probability. (They use this to kill ∫ X_s^{−1/2} ds < ∞, hence
  equivalent martingale measures with market-price-of-risk λ0/√X; not our concern here.)
- Numerically (their Table 1, b = 0.02, β = −0.3, σ = 0.3, x0 = 0.02): at α = 0.55
  (**H = 0.05, the empirically calibrated roughness regime**) the atom mass at t ∈ [0.1, 0.9]
  is between ≈ 0.72 and ≈ 0.95. The variance process of the calibrated rough Heston model is
  *at* zero most of the time. Aside: this is a modeling pathology worth remembering
  independently of P1 (real variance is never exactly zero).

I did not line-verify FGW's proofs; but the atom now has two independent derivations (one of
which I checked), so I treat boundary attainment as **[PROVEN]** going forward, and the survey's
P1 assessment paragraph should be updated accordingly.

**The phase boundary.** Combining FGW's two regimes: the atom appears exactly when
K(0+) = ∞, which is exactly when the solution stops being a semimartingale, which is exactly
when all known pathwise-uniqueness proofs fail (§3, §5.4). The three transitions coincide at the
same threshold. This alignment is circumstantial evidence, not a proof, that strong
well-posedness genuinely changes character there.

---

## 3. Anatomy of the Prömel–Scheffels threshold (task (b): why exactly is √x excluded?)

### 3.1 Their theorem, precisely

PS (arXiv 2212.08029) consider X_t = x0(t) + ∫_0^t (t−s)^{−α_PS} μ(s,X_s) ds
+ ∫_0^t (t−s)^{−α_PS} σ(s,X_s) dB_s, α_PS ∈ [0, 1/2), and prove L^p-pathwise uniqueness
(p > 3 + 6α_PS/(1−2α_PS)) under: (i) linear growth; (ii) μ Lipschitz, σ ξ-Hölder in space
uniformly in time with

    ξ ∈ [1/2, 1],   ξ > 1/(2(1−α_PS))     (equality allowed only at α_PS = 0);

(iii) |μ(t,x)−μ(t,y)| / |σ(t,x)−σ(t,y)| locally bounded (needed for a Girsanov step).

Two observations before the anatomy:
- Condition (iii) is *satisfied* by CIR coefficients: |μ-diff|/|σ-diff| = κ(√x+√y)/ν, locally
  bounded. **Only the Hölder threshold excludes rough Heston.**
- In the fractional dictionary, the condition reads ξ > 1/(2H + 1)... wait, carefully:
  1/(2(1−α_PS)) with α_PS = 1/2 − H is 1/(2(1/2 + H)) = 1/(1 + 2H). So PS need
  **ξ > 1/(1+2H)**, while the square root has ξ = 1/2 < 1/(1+2H) for every H < 1/2. At H = 1/2
  (classical), 1/(1+2H) = 1/2 = ξ: the classical Yamada–Watanabe boundary case, which classical
  YW covers with equality but PS's method covers only for α_PS = 0 with equality. The rough
  Heston case misses the PS condition by the *finite* margin 1/(1+2H) − 1/2 = (1/2 − H)/(1+2H)
  in ξ; but as shown in §3.3, the *internal* failure is not marginal at all.

This generalizes Mytnik–Salisbury (arXiv 1502.05513), who proved the drift-free
time-homogeneous case with the same threshold; PS's contribution is general Lipschitz drift
(via Girsanov, hence (iii)) and time-inhomogeneity.

### 3.2 The architecture: SVE = SPDE with a point noise source

The proof runs through an exact lift (their Lemma "transformation into an SPDE"): choose θ > 0
with α_PS = 1/(2+θ) and let p_t^θ(x) = c_θ t^{−α_PS} exp(−|x|^{1/α_PS}/(2t)), the fundamental
solution of ∂_t u = Δ_θ u with the degenerate Bessel-type operator
Δ_θ = 2α_PS² ∂_x |x|^{−θ} ∂_x. Since p_{t−s}^θ(0) ∝ (t−s)^{−α_PS}, the random field
X(t,x) := x0(t) + ∫_0^t p_{t−s}^θ(x) μ(s,X_s) ds + ∫_0^t p_{t−s}^θ(x) σ(s,X_s) dB_s satisfies
X(t,0) = X_t, and weak-form testing gives, for test functions Φ,

    d⟨X(t,·),Φ⟩ = ⟨X, Δ_θΦ⟩ dt + Φ(0) μ(t, X(t,0)) dt + Φ(0) σ(t, X(t,0)) dB_t :

a heat-type SPDE whose noise enters **only at the single spatial point x = 0** ("point source"),
the diagonal of the field being the SVE solution. Smearing in space restores the semimartingale
property, so Yamada–Watanabe can be attempted on φ_n(⟨X¹−X², Φ_x^m⟩) with φ_n → |·| the YW
sequence (support [a_n, a_{n−1}], ∫_{a_n}^{a_{n−1}} du/u = n, a_n = e^{−n(n+1)/2}) and
Φ_x^m → δ_x. This is the Mytnik–Salisbury implementation of the Mytnik–Perkins SPDE program.

### 3.3 The two-sided exponent squeeze — the exact breaking point

Everything reduces to a single window condition on an auxiliary exponent ζ ∈ (0,1) — the
Hölder-type flatness order of the *difference field* X̃ = X¹ − X² near its zero set, measured at
the parabolic scale (time ε, space ε^{α_PS}) of Δ_θ. Their stopping time T_{ζ,K} freezes the
argument on the event that this flatness holds: |X̃(t, x̂)| ≤ ε^ζ at some point x̂ near x forces
|X̃(t, y)| ≲ ε^ζ for all y within ε^{α_PS} of x. Two competing constraints:

**(L) The smearing demand (their Lemma 13, the I_4 term — the YW quadratic-variation error).**
The Itô second-order term of the smeared YW functional is
(1/2)∫ ψ_n(|⟨X̃,Φ_x^n⟩|) Φ_x^n(0)² (σ(X¹(s,0)) − σ(X²(s,0)))² ds. On the YW support,
the smeared difference is ≈ a_{n−1}; the T_{ζ,K}-flatness converts this into a pointwise bound
|X̃(s,0)| ≲ a_{n−1} at the noise point, so the σ-difference contributes a_{n−1}^{2ξ}; ψ_n
contributes 1/(n a_n); and the *smearing cost* is ∫ Φ_x^n(0)² dx ≈ m^{(n)} = (window)^{−1}.
Coupling the window to the YW scale through the flatness exponent, (window) = a_{n−1}^{α_PS/ζ},
one gets exactly their display:

    E|I_4| ≲ (1/n) · a_{n−1}^{2ξ − α_PS/ζ} / a_n  →  0   iff   2ξ − α_PS/ζ > 1,

i.e.  **ζ > α_PS / (2ξ − 1)**.  [At α_PS = 0 — classical SDE — no smearing is needed and the
constraint disappears; this is why the classical case tolerates ξ = 1/2 exactly.]

**(R) The bootstrap ceiling (their regularity step, the constraint ζ₁ < ζξ + (1/2 − α_PS)).**
Where does flatness of X̃ come from? Self-improvement: near a zero of size ε^ζ, the noise
driving X̃ has coefficient |σ(X¹) − σ(X²)| ≲ |X̃|^ξ ≈ ε^{ζξ}, and the point-source stochastic
convolution has time-regularity (1/2 − α_PS)−, so one Hölder-improvement step yields flatness
of order ζ' for any ζ' < ζξ + (1/2 − α_PS). Iterating from the base regularity, the fixed point
caps the achievable flatness at

    ζ < ζ* := (1/2 − α_PS) / (1 − ξ).

**The window (their Lemma 14).** The method works iff (L) and (R) are compatible:

    α_PS/(2ξ−1) < ζ < (1/2 − α_PS)/(1 − ξ)
    ⟺ (1/2 − α_PS)(2ξ − 1) > α_PS (1 − ξ)
    ⟺ ξ(1 − α_PS) > 1/2
    ⟺ ξ > 1/(2(1 − α_PS)).

Their published condition is *identical* to the nonemptiness of this window — no slack
anywhere else in the proof consumes exponents. (I checked: the condition is invoked exactly
twice in the source — once in Lemma 14 to choose ζ, once trivially to recall ξ > 1/2.)

**What happens at ξ = 1/2.** The left endpoint α_PS/(2ξ−1) = α_PS/0 = +∞. The demand is not
"slightly above the ceiling": it is **infinite**. With ξ = 1/2, the QV error scales as
(1/n) a_{n−1}^{1 − α_PS/ζ}/a_n, and a_{n−1}/a_n = e^n ↑, so *no finite flatness order ζ — no
matter how good a regularity theory one proves for the difference field — can make the smeared
YW argument close*. The only thing that would close it at ξ = 1/2 is flatness of infinite
order (e.g. exponential flatness |X̃| ≲ exp(−c/dist^κ) near zeros of X̃), i.e. a qualitatively
different phenomenon, not an improved exponent.

### 3.4 Artifact of the method, or real obstruction? Three-level answer

1. **Within the PS architecture: structural, not sloppy.** Both endpoints are used exactly
   once and sharply; constants don't matter; the window degenerates identically at ξ = 1/2 for
   every α_PS > 0. No refinement of *their* estimates moves either endpoint: (L) is forced by
   the point-source geometry (the noise lives on a measure-zero set of the space on which the
   semimartingale structure lives — smearing is what buys the Itô formula, and its cost is
   dimensional), and (R) is forced by the additive time-regularity (1/2 − α_PS) of the
   stochastic convolution, which is the kernel's, not the method's.
2. **Cross-architecture evidence: thresholds of this type are semi-sharp — for signed
   solutions.** In the space-time-white-noise analogue (∂_t u = Δu/2 + |u|^ξ Ẇ), the naive
   smearing count gives a worse threshold than the true one: Mytnik–Perkins (2011) reached
   ξ > 3/4 with a far more refined version of the same program (local-time / occupation
   techniques instead of sup-flatness), and Mueller–Mytnik–Perkins (2014) proved ξ < 3/4 is
   genuinely non-unique *for signed solutions*. By analogy: (a) the PS threshold 1/(2(1−α_PS))
   can plausibly be *lowered* by occupation-time refinements — an open technical opportunity,
   flagged; (b) some threshold strictly above 1/2 is plausibly *genuine* for signed σ(x) =
   sgn(x)|x|^ξ with singular kernels, and the natural first negative result in this area would
   be an MMP-style excursion-splicing counterexample adapted to the point-source Volterra
   setting, below the (possibly improved) threshold.
3. **For rough Heston itself (nonnegative, ξ = 1/2): the question is exactly SBM-hard.** The
   classical rescue at ξ = 1/2 — Yamada–Watanabe for CIR — uses the semimartingale Itô formula
   at the point, unavailable here (this is the precise sense in which "the classical YW argument
   breaks for convolution kernels": it is not an estimate that degrades, it is the Itô formula
   for φ_n(X¹_t − X²_t) that does not exist, the difference being a non-semimartingale).
   Nonnegativity of both solutions — the one unused structural resource — is precisely the
   resource that has failed to decide pathwise uniqueness for super-Brownian motion
   (∂_t u = Δu/2 + √u Ẇ, nonneg solutions) for three decades, the SPDE problem of which our
   point-source problem is the "one-point" sibling. P1 at ξ = 1/2 inherits that hardness.

**Does restricting to the rough Heston power kernel help PS's method?** No: their proof sees
the kernel only through the exponents α_PS (diagonal singularity, spatial scaling) and
1/2 − α_PS (time regularity), which for the fractional kernel are exactly the general-case
values; complete monotonicity is never used. Any kernel-special positive result must inject a
genuinely new mechanism (the affine structure — used for *weak* uniqueness — is the obvious
untapped candidate; see §5.4).

---

## 4. New results (task (c): partial positive results, with proofs)

Throughout: (RH) with fractional kernel K = K_H, H ∈ (0,1/2) (α = H + 1/2 ∈ (1/2,1)),
v0 > 0, b ≥ 0, κ ≥ 0, ν > 0. "Solution" = continuous nonnegative adapted process satisfying
(RH) a.s. on a fixed filtered space carrying the Brownian motion W. Recall (AJLP Lemma 3.1)
every solution satisfies sup_{t≤T} E V_t^p < ∞ for all p < ∞.

### Lemma 1 (singular Grönwall; standard).
Let f: [0,T] → [0,∞) be bounded measurable and f(t) ≤ C ∫_0^t (t−s)^{−β} f(s) ds with
β ∈ (0,1). Then f ≡ 0.
*Proof.* Iterate; by the Beta identity the n-fold iterate gives
f(t) ≤ C^n Γ(1−β)^n t^{n(1−β)} / Γ(n(1−β)+1) · ‖f‖_∞ → 0. ∎
(Also: [Kruse, Lemma A.2], cited by PS.)

### Theorem A (pathwise uniqueness up to the boundary; separation only at zero). [NEW proof; statement folklore-adjacent]
Let X, Y be two solutions of (RH) on the same space with the same W and the same data. Define
the separation time σ := inf{ t ∈ [0,T] : X_t ≠ Y_t } ∧ T — the début of the open set
{|X−Y| > 0}, capped at T. Then:
(a) X = Y on [0, σ] a.s.;
(b) on {σ < T}: X_σ = Y_σ = 0 a.s.
In particular X = Y on [0, T_0] where T_0 := inf{t : X_t = 0} is the (then common) first
zero-hitting time, and any two solutions have the same T_0. Pathwise uniqueness can only fail
by two solutions splitting at a visit to the boundary.

*Proof.* Since X, Y are continuous and adapted and the filtration satisfies the usual
conditions, σ is a stopping time (début theorem; alternatively σ = lim_n σ_n with
σ_n = inf{t: |X_t − Y_t| ≥ 1/n} hitting times of closed sets, which needs no completeness).
(a) is immediate from continuity: |X − Y| = 0 on [0, σ) by definition of the début of the open
set {|X−Y| > 0}, and at t = σ by continuity.

(b) Fix c > 0. Define the stopping time ρ_c := inf{ t ≥ σ : X_t ∧ Y_t ≤ c } ∧ T (≥ σ). We
claim X = Y on [σ, ρ_c] a.s.; since on the event {σ < T, X_σ > c} continuity forces ρ_c > σ,
this contradicts the definition of σ unless P(σ < T, X_σ > c) = 0; as c > 0 is arbitrary and
X_σ = Y_σ ≥ 0, claim (b) follows.

To prove the claim, set Δ_t := X_t − Y_t and f(t) := E[ 1_{{σ ≤ t ≤ ρ_c}} Δ_t² ], which is
bounded (moment lemma) and measurable in t. Subtracting the two copies of (RH), the v0- and
b-terms cancel and, since Δ_s = 0 for s ≤ σ,

    Δ_t = −κ ∫_0^t K(t−s) Δ_s 1_{{s ≥ σ}} ds + ν ∫_0^t K(t−s) (√X_s − √Y_s) dW_s .

On the event {σ ≤ t ≤ ρ_c}: every s ∈ [0,t] with s ≥ σ satisfies s ≤ ρ_c, and on [σ, ρ_c] both
processes are ≥ c, so |√X_s − √Y_s| ≤ |Δ_s| / (2√c) there, while √X_s − √Y_s = 0 for s < σ.
Let g_s := (√X_s − √Y_s) 1_{{σ ≤ s ≤ ρ_c}}. On {σ ≤ t ≤ ρ_c} the integrands
(√X_s − √Y_s) and g_s agree for Lebesgue-a.e. s ≤ t, so by the local property of the Itô
integral, ∫_0^t K(t−s)(√X_s − √Y_s) dW_s = ∫_0^t K(t−s) g_s dW_s a.s. on that event; the drift
integrand may likewise be replaced by Δ_s 1_{{σ ≤ s ≤ ρ_c}} on that event. Hence, bounding
1_{{σ≤t≤ρ_c}} ≤ 1 after the replacement and using (a+b)² ≤ 2a² + 2b², Cauchy–Schwarz with
weight 1 on the drift (|∫_0^t K a ds|² ≤ t ∫_0^t K² a² ds), and the Itô isometry:

    f(t) ≤ 2κ² T ∫_0^t K(t−s)² E[Δ_s² 1_{{σ≤s≤ρ_c}}] ds
           + 2ν² (1/(4c)) ∫_0^t K(t−s)² E[Δ_s² 1_{{σ≤s≤ρ_c}}] ds
         = C_c ∫_0^t K(t−s)² f(s) ds ,

with K(t)² = t^{2H−1}/Γ(H+1/2)², a weakly singular kernel (2H − 1 ∈ (−1,0); this is where
K ∈ L²_loc, i.e. H > 0, enters). Lemma 1 gives f ≡ 0, so Δ_t 1_{{σ≤t≤ρ_c}} = 0 a.s. for each
t; taking a rational union and using continuity, X = Y on [σ, ρ_c] a.s. This proves the claim,
hence (b). For the final statements: X > 0 on [0, T_0) forces σ ≥ T_0 by (b), so X = Y on
[0, T_0] and the zero sets' débuts coincide. ∎

*Remarks.* (i) The statement "uniqueness before hitting zero" is asserted in passing (without
proof or reference) in Bourdon–Jeannin's introduction; I could not find a proved statement in
the literature, and part (b) — separation can only *begin* at the boundary, even after
earlier zero visits — appears to be new in this precise form. Confidence: high (~95%); the only
delicate points are the local property of the Itô integral on events (standard) and the début
measurability (standard under the usual conditions).
(ii) The proof visibly generalizes to any decreasing kernel K ∈ L²_loc with
∫_0^h K² ≲ h^{2γ} (use convolution-power bounds in place of Lemma 1) and to any locally
Lipschitz drift and any σ locally Lipschitz away from 0 — the structure is: *the degeneracy
set of the diffusion coefficient is the only possible separation locus*.
(iii) **Reduction.** By (b) and the restart decomposition below, P1 is *equivalent* to
pathwise uniqueness for the family of boundary restarts: for t > σ,

    V_t = h(t) + ∫_σ^t K(t−s)(b − κV_s) ds + ν ∫_σ^t K(t−s) √V_s dW_s,
    h(t) := v0 + ∫_0^σ K(t−s)(b − κV_s) ds + ν ∫_0^σ K(t−s) √V_s dW_s,

where the F_σ-measurable input curve h is *common* to both solutions (Theorem A) and satisfies
h(σ+) = V_σ = 0. So P1 = uniqueness for the Volterra square-root equation started *at* the
degenerate boundary from a memory-generated input curve. This is where any counterexample must
live, and Theorem B constrains what it can look like.

### Theorem B (no zero intervals — the memory forbids absorption). [NEW]
Let V be any solution of (RH) with fractional kernel, v0 > 0 (or v0 ≥ 0 with b > 0),
b ≥ 0, κ ≥ 0. Then a.s. the zero set Z := { t ∈ [0,T] : V_t = 0 } contains no interval:
P( ∃ 0 ≤ t1 < t2 ≤ T with V ≡ 0 on [t1,t2] ) = 0.

*Proof.* It suffices (countable union, continuity of V) to show P(A) = 0 for each fixed pair
of rationals 0 ≤ q1 < q2 ≤ T, where A := {V_s = 0 ∀s ∈ [q1, q2]}. (The case q1 = 0 is empty
when v0 > 0 by continuity; assume q1 > 0 or v0 = 0, b > 0.)

Fix such q1 < q2 and work on A. For t ∈ (q1, q2], split (RH) at q1. On A the drift over
[q1, t] equals b ∫_{q1}^t K(t−s) ds = b (t−q1)^{H+1/2} / Γ(H+3/2), and the noise integrand
√V_s vanishes on [q1, t], so by the local property of the Itô integral, for each fixed t,
∫_{q1}^t K(t−s)√V_s dW_s = 0 a.s. on A. Hence a.s. on A, for every rational t ∈ (q1, q2]:

    0 = V_t = G(t) := v0 + ∫_0^{q1} K(t−s)(b − κV_s) ds
                        + b (t−q1)^{H+1/2}/Γ(H+3/2) + ν M(t),
    M(t) := ∫_0^{q1} K(t−s) √V_s dW_s .

**Step 1: G extends to a real-analytic function of t on (q1, ∞), a.s.** For the Lebesgue
integral: (t,s) ↦ K(t−s)(b − κV_s(ω)) is, for fixed ω, holomorphic in t on {Re z > q1}
(branch of (z−s)^{H−1/2} on Re(z−s) > 0), locally uniformly integrable in s ∈ [0,q1]; Morera +
Fubini give analyticity. For the stochastic term, integrate by parts pathwise: with
N_u := ∫_0^u √V_r dW_r (a continuous L²-martingale on [0, q1], by the moment bound) and
s ↦ K(t−s) of class C¹ on [0, q1] for each fixed t > q1, the Itô product rule gives

    M(t) = K(t−q1) N_{q1} + (H−1/2)/Γ(H+1/2) ∫_0^{q1} (t−s)^{H−3/2} N_s ds     (a.s., each fixed t),

(note H−1/2 < 0, so the second term is a negative multiple of the integral).

Both sides are continuous in t on (q1, ∞) (dominated convergence for the right side;
the left side M inherits continuity from the identity on rationals plus continuity of the right
side — i.e. use the right side as the definition of the modification), so a single null set
works for all t, and the right-hand side is manifestly analytic in t on (q1, ∞) for each fixed
ω (same Morera argument, N_·(ω) bounded continuous on [0,q1]). Also (t−q1)^{H+1/2} is analytic
on (q1, ∞). Hence G is a.s. analytic on (q1, ∞).

**Step 2: identity propagation and contradiction.** On A (up to a null set), G vanishes on the
rationals of (q1, q2], hence by continuity on all of (q1, q2], hence by analyticity
G ≡ 0 on all of (q1, ∞). But pathwise, as t → ∞:
|∫_0^{q1} K(t−s)(b−κV_s) ds| ≤ (b + κ sup_{[0,q1]} V) q1 K(t−q1) → 0;
|K(t−q1) N_{q1}| → 0;
|∫_0^{q1} (t−s)^{H−3/2} N_s ds| ≤ q1 (t−q1)^{H−3/2} sup_{[0,q1]} |N| → 0;
and b(t−q1)^{H+1/2}/Γ(H+3/2) → +∞ if b > 0, ≡ 0 if b = 0. Hence G(t) → v0 > 0 (if b = 0) or
+∞ (if b > 0), contradicting G ≡ 0. So P(A) = 0. ∎

*Remarks.* (i) Confidence: high (~90%). The two points to audit: the pathwise
integration-by-parts modification argument in Step 1 (standard but fiddly), and the local
property on A (standard). The extension of (RH) beyond T needed for "t → ∞" is immaterial: G
is defined by the frozen history on [0, q1] only — no extension of the solution is used.
(ii) The proof uses only: K analytic on (0,∞), K(∞) = 0, K̄(t) = ∫_0^t K → ∞ *not* required —
only v0 > 0 or (b > 0 with K̄(∞) = ∞ or even just K̄ bounded away from 0 eventually). It
therefore extends verbatim to any completely monotone kernel with K(t) → 0 (complete
monotonicity = Laplace transform of a measure ⇒ analyticity on (0,∞); the IBP needs
K ∈ C¹((0,∞)) ✓ and K ∈ L²_loc for the martingale part ✓).
(iii) Contrast with the classical case: for K ≡ 1 and b = 0, V is absorbed at zero — the zero
set is a terminal *interval* — and uniqueness still holds. Theorem B says the fractional
memory destroys absorption: the kernel re-weights the pre-hit noise as t advances and
"resurrects" the process (quantitatively: the frozen-history term K(t−q1)N_{q1} +
∫(t−s)^{H−3/2}N_s ds decays only polynomially, while v0 persists). Zero is *attained* (BJ/FGW)
but never *held*.

### Corollary B′ (fat-Cantor boundary structure). [NEW, combining Theorem B with FGW]
With positive probability, Z = {t ≤ T: V_t = 0} is a closed, nowhere-dense set of positive
Lebesgue measure.
*Proof.* Closedness: continuity. Nowhere-dense: Theorem B (a closed set with empty interior).
Positive measure with positive probability: E[Leb Z] = ∫_0^T P(V_s = 0) ds > 0 by the atom
(BJ Thm 3 / FGW rough-case theorem) and Fubini. ∎

**Interpretation.** This answers, in a precise sense, the question Bourdon–Jeannin pose in
their conclusion ("whether the process leaves zero immediately after hitting it or spends a
non-negligible amount of time there"): *both* — it leaves immediately in the interval sense
(Theorem B), yet occupies zero for a positive-measure set of times (FGW). No one-dimensional
diffusion has this boundary structure except *sticky* ones — and stickiness is exactly the
classical regime where strong solvability fails (§5.2).

---

## 5. Toward an answer: counterexample vs. proof (tasks (a) and honest assessment)

### 5.1 The dichotomy that frames everything

Uniqueness in law for (RH) is known (AJLP). By the Cherny dichotomy (Cherny 2002: weak
uniqueness + strong existence ⟹ pathwise uniqueness; in the general Yamada–Watanabe–Engelbert
framework of Kurtz 2014, which accommodates Volterra-type equations as "general stochastic
equations" — *transfer to be re-checked by the verifier, I consider it low-risk*), exactly one
of the following holds:

  (P) pathwise uniqueness holds AND every solution is a strong solution (W-adapted); or
  (N) no W-adapted solution exists at all AND pathwise uniqueness fails.

So P1 is equivalent to the cleaner-sounding question: **is the rough Heston variance process
measurable with respect to its driving Brownian motion?** A counterexample need not construct
two explicit solutions; it suffices to show non-adaptedness of any single one.

### 5.2 The sticky analogy (the case for (N))

Sticky Brownian motion (dX = 1_{{X≠0}} dB + boundary occupation condition; Chitashvili 1989;
Engelbert–Peskir 2014, Warren 1997) is the canonical example of: weak existence + uniqueness in
law + positive-measure nowhere-dense zero set + **no strong solution** — the times and
compositions of excursions from the sticky boundary require randomness beyond the driver,
because at the boundary the equation attaches zero noise. The rough CIR at zero now looks
structurally similar (Corollary B′): √V = 0 on Z, so on the (positive-measure!) zero set the
driving noise is *disconnected* from the solution, and W carries no direct information about
when the next excursion begins. If excursion-start times have any conditional randomness given
W, we are in case (N) and P1 is resolved negatively.

### 5.3 The memory-pinning counter-consideration (the case for (P)) — and a cautionary control

Two facts temper §5.2.

*Control case.* Classical CIR with b = 0 has an atom at zero (absorption) AND pathwise
uniqueness. Atoms per se prove nothing about uniqueness; it is the *recurrent* sticky structure
(atom + no-intervals + resurrection) that has no uniquely-solvable classical analogue.

*Memory pinning.* Unlike sticky BM — whose boundary mechanism is memoryless, leaving the
excursion clock genuinely free — the Volterra boundary is governed by the frozen-history curve
h (§4, Theorem A remark (iii)): V_t = h(t) + (post-σ terms), with h analytic on (σ, ∞) and
h(σ+) = 0. Whether V *can* stay at 0 near σ, and how it must leave, is strongly constrained by
the sign and vanishing order of the *deterministic-given-the-past* function
h(t) + b(t−σ)^{H+1/2}/Γ(H+3/2). If, for a.e. realization of the past, this function is
eventually strictly positive at rate incompatible with any alternative continuation (Theorem B
is a global version of exactly this rigidity), the memory may *pin* the excursion structure and
enforce uniqueness — a mechanism with no analogue in the sticky-BM world. I could not convert
this into a proof: the obstruction is that near σ the comparison "V ≥ solution of the
noiseless equation" fails (no comparison principle available — see §5.4), and the local
behavior of h at σ (its vanishing order, whether h > 0 or oscillates just after σ) is
exactly the fine boundary-local information that no current estimate controls.

### 5.4 Routes attempted / assessed, and where each dies

1. **Classical YW at the point.** Dead before starting: X¹ − X² is not a semimartingale (no
   Itô formula for φ_n(Δ_t)); this is the precise, minimal statement of "classical YW breaks".
2. **PS/M–S field-level YW.** Dies at the infinite smearing demand (§3.3). Refinements à la
   Mytnik–Perkins (occupation-time flatness instead of sup flatness) can plausibly lower the
   threshold toward some ξ*(α_PS) ∈ (1/2, 1/(2(1−α_PS))) — worthwhile, publishable, but cannot
   reach ξ = 1/2 by any exponent count I can devise: every variant I tried retains a factor
   (window)^{−1} → ∞ against a gain a_{n−1}^{2ξ−1} → 1 at ξ = 1/2.
3. **Local-time / Le Gall arguments.** Need semimartingale local time of the difference — dead
   as in 1; the field-level substitute is 2.
4. **Comparison/coupling.** No comparison principle is available for SVE diffusion
   coefficients (known to be delicate even for Lipschitz σ; the classical Ikeda–Watanabe proof
   is again a local-time argument). Drift comparison exists (Abi Jaber et al.) but the two
   solutions share the drift.
5. **Duality/affine structure.** Gives *laws*, not paths (this is how weak uniqueness is
   known). To make it pathwise one would need an L²(Ω)-valued version of the Riccati transform
   conditional on W — i.e. compute E[e^{−λV_t} | F^W_T]. If that conditional Laplace transform
   could be shown a.s. equal to e^{−λv(t,ω)} for some W-adapted field v (degenerate conditional
   law), (P) follows; if shown non-degenerate, (N) follows. **I consider this the single most
   promising concrete attack on P1 in either direction**, because it converts a pathwise
   question into a (hard) conditional-law computation on which the affine machinery has
   partial grip. I did not find a way to compute it: conditioning the *driving* noise of a
   non-Markovian equation is not covered by existing filtering or Markovian-projection tools.
6. **Markovian lifts + limit.** For smooth-kernel lifts K_n (n-exponential, K_n(0) ↑ ∞):
   pathwise uniqueness and strong existence *hold at every level n* (semimartingale setting;
   Abi Jaber–El Euch; Prömel–Scheffels' regular-kernel paper; Alfonsi–Szulda 2402.19203 —
   whose theorem, I checked, requires K ∈ C², K(0) > 0). But the YW error terms carry explicit
   K_n(0)² factors (Alfonsi–Szulda's bound III ≤ (1/k)·T·K_n(0)² makes this visible), and
   FGW's regular-case Feller function γ_− ∝ 1/K_n(0) → 0: every quantitative handle on
   uniqueness *degenerates at the exact rate the kernel roughens*. Pathwise uniqueness does
   not pass to limits, so this cannot prove (P); but it is the right frame for a *disproof*:
   each lift's solution V^n is σ(W)-measurable; if one could show
   liminf_n Var(V^n_t | F^W_T) > 0 — extra randomness appearing in the limit — that would
   establish (N). The missing step is precisely an estimate on the conditional laws that
   survives K_n(0) → ∞; the atom results say the *unconditional* laws develop a singular
   component (the atom) exactly in this limit, which is suggestive but not sufficient.
7. **Regularization by noise / stochastic sewing.** Engineered for irregular *drift* with
   nondegenerate noise; here the noise coefficient *vanishes exactly at the contested
   boundary* — there is no noise to regularize with at the only place uniqueness is in doubt.

### 5.5 Conjecture and confidence

**Conjecture (stated, not proven).** For H ∈ (0, 1/2), v0 > 0, b ≥ 0: the rough Heston
variance process admits no strong solution; equivalently (given weak uniqueness and the
dichotomy), pathwise uniqueness fails for (RH). The failure mechanism is conditional
randomness of excursion starts from the fat-Cantor zero set, i.e. a memory-modulated sticky
boundary.

Confidence: **genuinely uncertain — I put ~55% on (N) (the conjecture), ~45% on (P)**, with
the split driven by: for (N) — the sticky analogy (5.2), the coincidence of the three phase
transitions at K(0+) = ∞ (§2.2), the MMP signed counterexample culture below Hölder
thresholds, and the structural (not marginal) failure of every known positive method; for
(P) — the memory-pinning rigidity (5.3, of which Theorem B is a rigorous fragment: the memory
*does* dictate boundary behavior at interval scale), and the sobering control case 5.3 showing
boundary pathology per se does not break uniqueness. I explicitly flag that a competent expert
could reasonably hold the opposite lean.

---

## 6. Precisely what is missing (per outcome)

- **For a positive result (P):** a mechanism producing *infinite-order* flatness of X¹ − X²
  at its zeros (to feed §3.3's (L) at ξ = 1/2), or a pathwise version of the affine transform
  (5.4-#5), or a boundary-local comparison principle for the restarted equation of Theorem A
  remark (iii). All three are beyond current technology; the second seems least hopeless.
- **For a counterexample (N):** either (i) adapt Mueller–Mytnik–Perkins excursion splicing to
  the point-source SPDE of §3.2 for *signed* σ = sgn(x)|x|^ξ, ξ < 1/(2(1−α_PS)) — this would
  prove PS-threshold sharpness for signed solutions and is, in my judgment, the most tractable
  publishable step in the whole problem area (though it would *not* yet decide rough Heston,
  exactly as MMP did not decide SBM); or (ii) prove non-degeneracy of the conditional law
  given W along Markovian lifts (5.4-#6). 
- **For the intermediate refinement:** lower the PS threshold via occupation-time flatness
  (M–P style) — improves the frontier, cannot close it (§5.4-#2).

## 7. Updates this attempt makes to the survey's P1 entry

1. arXiv 2606.07482 is real, is Bourdon–Jeannin, and its rough-Heston part is verified here
   (§2.1): the atom statement should be upgraded from [RECENT-UNVERIFIED] toward [PROVEN]
   (independent second proof: FGW arXiv 2606.07290, with two-sided bounds and an exact formula
   for β = 0).
2. P1's "angle (ii) — construct two solutions differing after a zero-hitting time" must
   respect two new constraints proven here: solutions cannot differ *before or at arrival* at
   a zero (Theorem A), and no continuation may sit at zero on an interval (Theorem B) — any
   counterexample is a splicing of nontrivial excursions over a fat-Cantor zero set.
3. P1's assessment "counterexample may be more likely than a proof" survives, sharpened to the
   strong-solution dichotomy formulation (§5.1) with explicit confidence (§5.5).

## 8. References (beyond the survey's list)

- A. Bourdon, T. Jeannin, *Moments and Boundary Attainment in Volterra Volatility Models:
  Bergomi and Rough Heston*, arXiv 2606.07482 (June 2026). [atom at zero; verified §2.1]
- M. Friesen, S. Gerhold, K. Wiedermann, *Boundary behaviour of the Volterra square-root
  process*, arXiv 2606.07290 (June 2026). [two-sided atom bounds; regular-case Feller theory;
  positive occupation of the boundary]
- D. J. Prömel, D. Scheffels, *Pathwise uniqueness for singular stochastic Volterra equations
  with Hölder coefficients*, arXiv 2212.08029; SPDE: Anal. Comp. (2025). [analyzed §3]
- L. Mytnik, T. S. Salisbury, *Uniqueness for Volterra-type stochastic integral equations*,
  arXiv 1502.05513. [precursor of PS: drift-free case, same threshold]
- E. Abi Jaber, M. Larsson, S. Pulido, *Affine Volterra processes*, Ann. Appl. Probab. 29(5),
  2019; arXiv 1708.08796. [weak theory; moment lemma for any solution]
- A. Alfonsi, G. Szulda, *On non-negative solutions of stochastic Volterra equations with
  jumps and non-Lipschitz coefficients*, arXiv 2402.19203. [pathwise uniqueness for K ∈ C²,
  K(0) > 0 with jumps; the K(0)² dependence of its YW terms is used in §5.4-#6]
- L. Mytnik, E. Perkins, *Pathwise uniqueness for SPDEs with Hölder continuous coefficients:
  the white noise case*, Probab. Theory Relat. Fields 149 (2011). [the 3/4 theorem]
- C. Mueller, L. Mytnik, E. Perkins, *Nonuniqueness for a parabolic SPDE with 3/4−ε Hölder
  diffusion coefficients*, Ann. Probab. 42 (2014). [signed counterexample; sharpness]
- H.-J. Engelbert, G. Peskir, *Stochastic differential equations for sticky Brownian motion*,
  Stochastics 86 (2014); R. Chitashvili (1989 preprint / 1997). [no strong solution for sticky
  boundaries]
- A. S. Cherny, *On the uniqueness in law and the pathwise uniqueness for stochastic
  differential equations*, Theory Probab. Appl. 46 (2002). [dichotomy, §5.1]
- T. G. Kurtz, *Weak and strong solutions of general stochastic models*, Electron. Commun.
  Probab. 19 (2014). [Yamada–Watanabe–Engelbert framework used for the Volterra transfer]
- A. Bondi, S. Pulido, Feller-type boundary criteria for smooth-kernel Volterra equations
  (cited in BJ/FGW as BP24/BondiPulido2024). [regular-kernel non-attainment; the 2b ≥ K(0)ν²
  heuristic]

---
*Working sources: LaTeX of 2606.07482, 2606.07290, 2212.08029, 1708.08796, 2402.19203 fetched
from arXiv on 2026-08-02; lemma/equation references above follow the arXiv source versions.*
