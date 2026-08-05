# Problem 4, Attempt 4 — Gap G1: do the sign-rigidity arguments survive **adapted** coefficients?

**Date:** 2026-08-04. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard) / NUMERICAL / OPEN as in attempts 1–3. Code (all new this round, in
`research/problem4_kyle_back/`): `c0_constant.py` (the constant c₀ of §5, two independent
routes → `c0_out.txt`); `prop52_tree_check.py` (independent check of §5's operator identity
→ `prop52_out.txt`); `adapted_g1_tree.py` (tree machinery, h ≥ 1 check, frozen validation,
coercivity search); `adapted_g1_robust.py` (→ `robust_out.txt`); `adapted_g1_det.py`
(determinant-homotopy test → `det_out.txt`; **its frozen validation fails — see §7.3**).

**Task.** Attempts 1–3 established a complete, sharp rigidity/resonance theory for the
**frozen-coefficient** linearization of the two-solution difference system of the [QZ]
Kyle–Back FBSDE (arXiv:2506.12281): under the no-bluffing sign ᾱ ≥ 0 and the structural
sign β ≥ 0, the frozen system has only the zero solution at **every** horizon (attempt 2,
Theorem A), and without the sign it has explicit infinite-dimensional multiplicity
(Theorem B). Both are proven for coefficients ᾱ, β, θ̄ that are **deterministic** functions
of t. **Gap G1** asks whether this survives when the coefficients are what the real problem
delivers: **adapted (path-dependent) processes**, since ᾱ, β, θ̄ are difference quotients
evaluated along the two realized solution paths.

**Answer, in one line.** The sign hypothesis survives *pathwise* and the *linear* adjoint
weight h = 1 + βΓ is still ≥ 1 (proven here, §2 — so the gap is **not** where attempt 1
§8.4 placed it); but h ≥ 1 is no longer the weight that governs rigidity. The exact
reduction acquires two correction terms carried by ζ = the martingale volatility of Γ (§3),
the frozen proof's coercivity certificate is **not merely lost but reversed** beyond an
explicit horizon (§5, closed form + numerics), and the weight that actually governs
rigidity solves a **quadratic (Riccati) BSDE with an unambiguously adverse quadratic term**
that vanishes precisely when the coefficients are deterministic (§6). Net: **outcome (b)**
— a specific, three-level obstruction — plus two genuine positive theorems (§2, §4) and a
correction to the program's own formulation of G1.

---

## 0. Summary of results

1. **(Lemma 1.2 — the sign hypothesis is pathwise; PROVEN, §1.3)** "No-bluffing ⟹ ᾱ ≥ 0"
   is a chord-slope statement about the convex H evaluated at the realized (Ẑ, Ẑ̃) of the
   two solutions. It is a statement for a.e. (t, ω) separately and uses no measurability
   in t beyond progressive measurability. **It transfers verbatim to adapted
   coefficients.** So the task's sub-question "does no-bluffing-implies-h≥1 still go
   through pathwise?" splits: the *no-bluffing ⟹ ᾱ ≥ 0* half is unaffected.

2. **(Theorem 2.2 — the adapted weight exists, is bounded, and h ≥ 1 a.s.; PROVEN, §2)**
   Define Γ as the unique solution of the **linear** BSDE
   dΓ = −(ᾱ − κΓ)dt + ζ dB, Γ_T = 0, i.e. Γ_u = 𝔼_u[∫_u^T ᾱ_t e^{−∫_u^t κ} dt]. Then Γ is
   adapted, bounded by C_Γ := ΘT e^{K̄T}, and under ᾱ ≥ 0 it is **nonnegative pathwise**
   (the integrand is pathwise ≥ 0). Hence **h := 1 + βΓ ≥ 1 a.s.** exactly as in the
   frozen case. Moreover ζ is automatically a **BMO** integrand with the explicit bound
   ‖ζ‖²_BMO ≤ 2C_Γ(Θ + K̄C_Γ)T (Prop 2.3). **Corollary 2.4:** the same argument covers the
   **asymmetric freeze point** (attempt 2 §3 Remark 4) — there the adjoint acquires a
   Z-term b₀ζ and the representation becomes an expectation under an equivalent measure
   ℰ(∫b₀dB)·ℙ, so Γ ≥ 0 and h ≥ 1 still hold. *Consequence:* attempt 1 §8.4's statement of
   G1 ("prove h_t ≥ h₀ > 0 for the adapted weight process — a comparison theorem") is
   **true and easy**; it is simply **not sufficient**. G1 must be restated.

3. **(Theorem 3.1 — the exact adapted reduction; PROVEN, §3)** Replacing the stochastic
   Fubini step of attempt 2 §2 by Itô's product rule against the adjoint Γ (a *Fubini-free*
   proof, which also removes attempt 2's one appeal to a stochastic Fubini theorem), the
   change of variables **ψ := δ_Y + 2Γe** gives, exactly and for adapted coefficients,

   > (R−) dψ = (−a·s + βζ·d) dt + (h·d + 2ζ·e) dB, ψ_T = 0,
   > (R+) dφ = −ᾱ·d dt + s dB, φ_T = 0, φ = σ_Y,
   > with a := ᾱ + θ̄βΓ, h := 1 + βΓ.

   Setting ζ ≡ 0 returns attempt 2's reduced pair verbatim, so **the frozen theorem is
   exactly the ζ ≡ 0 case**. The two ζ-terms are the entire content of G1 at this level:
   (i) the ψ-integrand is contaminated by the forward variable e, so **the forward equation
   is no longer eliminated** — the object is still an FBSDE, not a BSDE; (ii) an extra
   drift βζd appears whose coefficient is only BMO, not bounded.

4. **(Theorem 4.1 — a genuine partial extension; PROVEN, §4)** If in addition
   ζ ∈ L^∞(dt⊗dℙ) with ‖ζ‖_∞ ≤ ζ̄ and ζ̄ below an explicit threshold ζ̄\*(Θ, L₁, T)
   (formula in §4), then the **adapted** system has only the zero solution — at that
   horizon, with no smallness of ᾱ, β, θ̄ or of T beyond what sits in the threshold. Since
   ζ̄\* > 0 for every T and ζ̄ = 0 satisfies it at every T, Theorem 4.1 **strictly contains**
   attempt 2's Theorem A and interpolates continuously between the frozen theory and the
   general problem, with the *coefficient randomness* (not the horizon) as the small
   parameter. Honest limitation: ζ̄\*(T) → 0 rapidly as T → ∞, and ζ is only guaranteed
   BMO, not bounded; an L⁴/BMO version is stated as a concrete refinement (Remark 4.3, not
   carried out).

5. **(Proposition 5.2 + Corollary 5.3 — the frozen certificate is reversed; PROVEN
   closed-form, §5)** Encode the frozen mechanism as an operator statement: for the d-loop
   (s ≡ 0), (I − T)d = h·d in the frozen case, so the coercivity constant
   c := inf_{‖d‖=1} ⟨(I − T)d, d⟩_{H²} equals ess inf h = **1** for every horizon and every
   admissible frozen coefficient family. For **adapted** coefficients, with the *no-bluffing
   sign intact* (ᾱ ≥ 0 everywhere), the explicit family
   β = L₁·1_{[0,θT)}, θ̄ ≡ 0, ᾱ_t = Θ·1_{\{e_t D_t < 0\}}, d ≡ 1 gives in **closed form**

   > ⟨(I − T)d, d⟩ / ‖d‖² = **1 − Θ L₁ T c₀**, c₀ := max_{θ∈(0,1)} θ²·J((1−θ)/θ),
   > J(m) = ∫₀^m G(√w) dw, G(ρ) = 𝔼[(Z₁² + ρZ₁Z₂)^-], Z₁,Z₂ iid N(0,1).

   So (i) the certificate **fails at every horizon T > 0**, and (ii) it is **negative** —
   the form is indefinite — for T > T_c := 1/(ΘL₁c₀). Two independent computations give
   **c₀ = 0.02720 (quadrature) / 0.02727 (Monte Carlo), agreeing to 0.26%**, attained at
   θ\* ≈ 0.086; for the reference example ([QZ] Example 4.6: Θ = L₁ = 1) this is
   **T_c ≈ 36.8**, and T_c scales as 1/(ΘL₁). This is the adapted analogue of attempt 2's
   Theorem B resonance horizon T ≳ 1/(ΘL₁), with the decisive difference that **here no
   sign is violated**: the no-bluffing hypothesis is in force and still fails to deliver
   the certificate. Caveat stated in full in Remark 5.4: indefiniteness of the quadratic
   form does **not** by itself prove non-uniqueness; it proves that no coercivity/monotone
   argument of the frozen type can exist. (T_c ≈ 36.8 is an *upper* bound on the true
   reversal horizon — it comes from one explicit family; free numerical search over adapted
   coefficients suggests the true threshold is several times smaller, but only
   corroboratively, §7.2.)

6. **(§6 — the correct formulation of G1; PROVEN reduction, OPEN lemma)** The weight that
   actually governs adapted rigidity is not h = 1 + βΓ but **ρ := 1 − ½βU**, where U is
   the decoupling multiplier δ_Y = U·e, solving a **quadratic** BSDE whose driver contains
   the term **−½βû²/ρ** (û = volatility of U). In the frozen case û ≡ 0, U = −2Γ, ρ = h,
   and the sign hypothesis gives ρ ≥ 1. With adapted coefficients the −½βû²/ρ term feeds
   U **upward**, i.e. ρ **downward**, with a ρ → 0 blow-up structure. **Gap G1, restated:**
   prove ρ ≥ ρ₀ > 0 (equivalently U ≤ 0) for the quadratic system (Q) of §6 under
   ᾱ ≥ 0, β ∈ [0, L₁], |θ̄| ≤ Θ at every horizon — or exhibit adapted coefficients where ρ
   reaches 0. Proposition 5.2 shows the linear certificate cannot be the route.

7. **(§7 — numerics: confirmations, and two honest negatives)** Confirmed: h ≥ 1 over 300
   adapted random draws (Thm 2.2); ζ ≡ 0 and (I − **T**) = h·multiplication for frozen
   coefficients, with O(Δt) discretization error (Lem 5.1); the frozen coercivity constant
   is 1.000000 at every tested n and T; and Proposition 5.2's closed form is reproduced on
   an exact discrete filtration to ≤ 0.7% at resolved parameters, with O(Δt) convergence.
   **Two negatives, reported as such:** (i) "σ_min of the full two-sector operator" is
   **not** a valid singularity diagnostic — it is already ≈3·10⁻³ for *frozen* coefficients
   where uniqueness is a theorem; (ii) the determinant-homotopy test designed to replace it
   **failed its own frozen validation** (frozen coefficients also produce determinant sign
   changes on the tree). Conclusion: the binomial discretization has resonances of its own
   at usable step sizes and is **unsuitable** for the non-uniqueness question. All
   search-based near-kernels are therefore **withdrawn**; this round produces **no**
   numerical evidence for or against actual adapted non-uniqueness, and §5's reversal
   result rests entirely on the closed form.

**Honest bottom line.** G1 is **not closed**, and — contrary to the task's optimistic
scenario — it is **not** a matter of invoking adapted-coefficient BSDE theory. The
Pardoux–Peng/El Karoui–Peng–Quenez machinery is indeed completely insensitive to whether
coefficients are deterministic or adapted, and §2 exploits exactly that. But the step in
attempt 2's proof that needs determinism is not a BSDE step: it is the **FBSDE → BSDE
reduction**, and it genuinely breaks. What is delivered: the gap is relocated (h ≥ 1 is
true, and irrelevant), quantified (the ζ-terms, with an explicit smallness theorem), and
shown to be a **real boundary rather than a technical nuisance** (the certificate reverses
sign at an explicit horizon with the sign hypothesis in force).

---

## 1. Setup

### 1.1 The system

Attempt 2 §1.1, at the N = 2 symmetric freeze, in the variables
e := v·ΔX, d := ΔZ¹ − ΔZ², s := ΔZ¹ + ΔZ², δ_Y := ΔY¹ − ΔY², σ_Y := ΔY¹ + ΔY²:

> (F)  de = ½β d dB − κ e dt − ½θ̄β s dt,  e₀ = 0
> (B−) dδ_Y = −ᾱ(s − 2e) dt + d dB,   δ_Y(T) = 0
> (B+) dσ_Y = −ᾱ d dt + s dB,      σ_Y(T) = 0
> κ := θ̄(θ̄ − β).

**The change from attempts 1–3.** There, ᾱ, β, θ̄ were bounded measurable **deterministic**
functions of t. Here they are bounded, progressively measurable **processes** on the
Brownian filtration 𝔽^B — which is what the actual difference system delivers, since
ᾱ_t(ω), β_t(ω) are chord slopes of H and ∂_zH between the two solutions' realized Ẑ^i_t(ω),
and θ̄_t(ω) = ∂_zH(Ẑ¹_t(ω)) (attempt 1 §3).

**Standing hypotheses (H).**
- (H1) ᾱ, β, θ̄ progressively measurable, |ᾱ| ≤ Θ, β ∈ [0, L₁], |θ̄| ≤ Θ; hence
  |κ| ≤ K̄ := Θ(Θ + L₁). (Θ = ‖∂_zH‖_∞, L₁ = Lip(∂_zH), the [QZ] Assumption 3.1 data.)
- (H2) **Structural sign:** β ≥ 0 (convexity of H — automatic, attempt 1 §3).
- (H3) **No-bluffing sign:** ᾱ ≥ 0 (dt⊗dℙ-a.e.).
- (H4) Solution class: d, s ∈ ℍ² := L²(dt⊗dℙ) adapted; e, δ_Y, σ_Y continuous adapted, with
  e ∈ 𝒮² (automatic given d, s ∈ ℍ² and (H1), by (F)).

Everything below is at the symmetric freeze except Corollary 2.4. As in attempt 2, the
freeze itself is a separate idealization; G1 is about (H1)'s "processes, not functions".

### 1.2 What determinism was doing in attempt 2

Exactly one place (attempt 2 §2, Step 2): after solving (F) by variation of constants with
kernel K(u,t) = e^{−∫_u^t κ}, a **stochastic Fubini** was applied to
∫₀^T ᾱ_t e_t dt, producing the weight Γ(u) = ∫_u^T ᾱ_t e^{−∫_u^t κ} dt. Stochastic Fubini
(e.g. Protter Thm IV.65) requires the resulting integrand u ↦ Γ(u)·½β_u d_u to be
**predictable**. With adapted coefficients Γ(u) depends on ᾱ_t, κ_t for t > u and is only
ℱ_T-measurable, so the theorem does not apply and the resulting expression is not a
stochastic integral. This is the whole of G1 at the surface level. §3 replaces the step by
one that *is* legitimate, and reads off exactly what is lost.

### 1.3 The sign hypothesis is pathwise

**Lemma 1.2 (PROVEN).** Let H be convex with H(0) = 0, ∂_zH(0) = 0, and let (Ẑ^i, Ẑ̃^i) be
the effective signals of the two solutions. If Ẑ¹_t(ω) ≥ 0 and Ẑ̃¹_t(ω) ≥ 0, then
α¹_t(ω) := [H(Ẑ¹) − H(Ẑ̃¹)]/[Ẑ¹ − Ẑ̃¹] ≥ 0; symmetrically for type 2. Hence (H3) holds at
every (t, ω) where both solutions satisfy no-bluffing.

*Proof.* Verbatim attempt 3 Lemma 1.1: convexity plus ∂_zH(0) = 0 makes H nondecreasing on
[0, ∞); a chord of a nondecreasing function has nonnegative slope. Both endpoints are
evaluated at the same (t, ω); no property of t ↦ ᾱ_t is used. ∎

**Remark 1.3.** This answers one half of the task's option-(b) question directly: the
"no-bluffing ⟹ ᾱ ≥ 0" argument is a pointwise convexity fact and is completely unaffected
by adaptedness. The same is true of β ∈ [0, L₁]. So the *hypotheses* transfer; the question
is entirely about the *proof*. §2 shows even the conclusion "h ≥ 1" transfers. §§5–6 show
that this is not enough.

---

## 2. The adapted weight process: existence, boundedness, positivity (PROVEN)

**Definition 2.1.** Under (H1), let (Γ, ζ) ∈ 𝒮^∞ × ℍ² be the unique solution of the linear
BSDE

> **(ADJ)  dΓ_t = −(ᾱ_t − κ_tΓ_t) dt + ζ_t dB_t, Γ_T = 0.**

Existence/uniqueness: Pardoux–Peng (1990) — driver f(t, y) = ᾱ_t − κ_t y is uniformly
Lipschitz in y with bounded random coefficients and f(·, 0) = ᾱ ∈ ℍ². *No determinism is
used*: Pardoux–Peng requires only progressive measurability. Set

> **h_t := 1 + β_tΓ_t, a_t := ᾱ_t + θ̄_tβ_tΓ_t.**

**Theorem 2.2 (PROVEN).** Under (H1)–(H3):
(i) Γ_u = 𝔼_u[∫_u^T ᾱ_t exp(−∫_u^t κ_v dv) dt] a.s., for every u;
(ii) 0 ≤ Γ_u ≤ C_Γ := Θ T e^{K̄T} a.s.;
(iii) **h_t ≥ 1** and 1 ≤ h ≤ 1 + L₁C_Γ, |a| ≤ C_a := Θ(1 + L₁C_Γ), all a.s.;
(iv) if ᾱ and κ are deterministic then ζ ≡ 0 and Γ, h, a coincide with attempt 2's
     deterministic Γ, h, a.

*Proof.* (i) is the standard explicit formula for a linear BSDE with no Z-term in the
driver (El Karoui–Peng–Quenez 1997, Prop. 2.2, with adjoint
E_u^t := exp(−∫_u^t κ)): multiply (ADJ) by E_0^t, note d(E_0^tΓ_t) = −E_0^tᾱ_t dt +
E_0^tζ_t dB_t, integrate on [u, T], use Γ_T = 0 and take 𝔼_u; the stochastic integral is a
true martingale because E_0^· is bounded and ζ ∈ ℍ². (ii): the integrand in (i) is
**pathwise nonnegative** — ᾱ_t ≥ 0 by (H3) and the exponential is positive — so Γ_u ≥ 0
a.s.; the upper bound is |ᾱ| ≤ Θ, |κ| ≤ K̄, T − u ≤ T. (iii) follows from β ≥ 0 and (ii).
(iv) with deterministic ᾱ, κ the right-hand side of (i) is deterministic, so its martingale
part vanishes. ∎

**Proposition 2.3 (ζ is BMO; PROVEN).** Under (H1)–(H3),
𝔼_t[∫_t^T ζ_u² du] ≤ 2C_Γ(Θ + K̄C_Γ)(T − t) a.s.; in particular
‖ζ‖²_BMO ≤ 2C_Γ(Θ + K̄C_Γ)T < ∞.

*Proof.* Itô on Γ²: since Γ_T = 0,
−Γ_t² = 𝔼_t∫_t^T[−2Γ_u(ᾱ_u − κ_uΓ_u)] du + 𝔼_t∫_t^T ζ_u² du (the local martingale
∫2Γζ dB is a true martingale: Γ bounded, ζ ∈ ℍ²). Hence
𝔼_t∫_t^T ζ² du = −Γ_t² + 2𝔼_t∫_t^T Γ(ᾱ − κΓ) du ≤ 2C_Γ(Θ + K̄C_Γ)(T − t). ∎

**Corollary 2.4 (asymmetric freeze; PROVEN).** At an asymmetric freeze point the forward
equation carries an extra e-proportional diffusion, de = (b₀e + ½βd)dB − (κe + ½θ̄βs)dt
with b₀ bounded (attempt 2 §3, Remark 4). The adjoint identity then forces
dΓ = −(ᾱ − κΓ + b₀ζ)dt + ζdB, Γ_T = 0 — a linear BSDE **with** a Z-term. By the
EPQ representation, Γ_u = 𝔼^ℚ_u[∫_u^T ᾱ_t e^{−∫_u^t κ}dt] with dℚ/dℙ = ℰ(∫b₀dB)_T (Novikov
holds, b₀ bounded). The integrand is again pathwise ≥ 0, so **Γ ≥ 0 ℚ-a.s., hence ℙ-a.s.,
and h ≥ 1**. So the *positivity* half of the asymmetric-freeze residue of attempt 2 is
closed as well; what remains open there is the same as here (§§5–6).

**Remark 2.5 (this refutes the shape of attempt 1's G1).** Attempt 1 §8.4 wrote: "**Gap
G1:** prove h_t ≥ h₀ > 0 for the adapted weight, equivalently a comparison/positivity
theorem for that adjoint BSDE under β ≥ 0, ᾱ ≥ 0. … This is the sharpest point of the
whole problem." Theorem 2.2 proves exactly that statement, in four lines, with h₀ = 1 —
and §§3–6 show it does not close the gap. The genuinely load-bearing failure in attempt 1's
own diagnosis was the *other* clause in the same paragraph ("the ansatz φ = Λe fails to
close … producing an extra unsigned martingale-correction term"), which §3 now makes exact
and §6 identifies as a quadratic-BSDE positivity problem, not a linear one.

---

## 3. The exact adapted reduction (PROVEN)

**Theorem 3.1.** Assume (H1) and let (e, δ_Y, σ_Y, d, s) satisfy (F), (B−), (B+) in the
class (H4). Let (Γ, ζ) solve (ADJ) and put **ψ := δ_Y + 2Γe**, φ := σ_Y. Then, exactly,

> **(R−) dψ = (−a·s + βζ·d) dt + (h·d + 2ζ·e) dB, ψ_T = 0,**
> **(R+) dφ = −ᾱ·d dt + s dB, φ_T = 0.**

*Proof.* Itô's product rule (both factors are continuous semimartingales; ⟨Γ, e⟩ has
density ζ·½βd):

d(Γe) = Γ[½βd dB − (κe + ½θ̄βs)dt] + e[−(ᾱ − κΓ)dt + ζdB] + ½ζβd dt
    = {−ᾱe − ½Γθ̄βs + ½ζβd} dt + {½Γβd + eζ} dB.

Integrating on [t, T] and using Γ_T = 0 gives the **adapted replacement for (Fub)**:

> ∫_t^T ᾱ_u e_u du = Γ_t e_t − ∫_t^T ½Γθ̄βs du + ∫_t^T ½ζβd du + ∫_t^T (½Γβd + eζ) dB.

Substituting into δ_Y(t) = ∫_t^T ᾱ(s − 2e) du − ∫_t^T d dB (which is (B−) integrated, using
δ_Y(T) = 0) gives

δ_Y(t) = −2Γ_t e_t + ∫_t^T (ᾱ + Γθ̄β)s du − ∫_t^T βζ d du − ∫_t^T (hd + 2ζe) dB,

i.e. ψ_t = δ_Y(t) + 2Γ_te_t = ∫_t^T (a s − βζ d) du − ∫_t^T (hd + 2ζe) dB, which is (R−) in
differential form with ψ_T = 0. (R+) is (B+) unchanged. All integrals converge: Γ, h, a, β
are bounded (Thm 2.2), ζ ∈ ℍ² with e ∈ 𝒮², d, s ∈ ℍ². ∎

**Remark 3.2 (three things this buys).**
1. *No stochastic Fubini anywhere.* Attempt 2's Step 2 invoked Protter IV.65; Theorem 3.1
   uses only the product rule. Specializing to deterministic ᾱ, κ (so ζ ≡ 0 by Thm 2.2(iv))
   reproduces attempt 2's reduced pair **exactly**, so attempt 2 §2–§3 is re-proven here
   without its one measure-theoretic citation. (This is a small tightening of the frozen
   result, not a new theorem.)
2. *The gap is now two explicit terms.* (R−) differs from the frozen reduced equation only
   by the drift βζ·d and the integrand contamination 2ζ·e. **ζ ≡ 0 ⟺ the frozen case.**
3. *What breaks, precisely.* The frozen proof concludes from the energy estimate that
   𝔼∫h²d² = 0, then divides by h ≥ 1. Here the vanishing quantity is
   𝔼∫(hd + 2ζe)², whose zero set is {hd = −2ζe} — the forward variable is **still present**,
   so the object is an FBSDE, not a BSDE, and the Pardoux–Peng step no longer applies. Also
   the extra drift's coefficient βζ is only in BMO (Prop 2.3), not L^∞, so even the driver
   is no longer uniformly Lipschitz with a bounded random constant.

**Remark 3.3 (why "just cite adapted-coefficient BSDE theory" cannot work).** The task
flagged the possibility that G1 is a matter of noting that Pardoux–Peng-type well-posedness
holds for adapted bounded coefficients as well as deterministic ones. That observation is
correct — and is used twice above (Definition 2.1, Corollary 2.4) — but it is not where
determinism entered. Attempt 2's architecture is: *(step 1)* convert the FBSDE into a pure
BSDE, *(step 2)* apply linear-BSDE uniqueness. Step 2 is adaptedness-insensitive; step 1 is
not a BSDE statement at all. Theorem 3.1 is the sharpest available version of step 1 for
adapted coefficients, and it does not complete the conversion.

---

## 4. Theorem 4.1 — a genuine partial extension (PROVEN)

Notation from Theorem 2.2, plus c_E := e^{K̄T}, c_m := ½c_EL₁, c_n := ½c_EΘL₁ (bounds for
1/E, m := ½Eβ, n := ½Eθ̄β where E_t := exp(∫₀^t κ), so that the pathwise solution of (F) is
e_t = E_t^{-1}[∫₀^t m d dB − ∫₀^t n s du]).

**Theorem 4.1.** Assume (H1)–(H4) and in addition **ζ ∈ L^∞(dt⊗dℙ)** with ‖ζ‖_∞ ≤ ζ̄ ≤ 1.
Put Λ := max{4C_a² + 16L₁², 16Θ²} and Q_T := 1 + ΛTe^{ΛT}. If

> **ζ̄² < ζ̄\*² := min{ 3 / (64 c_E² c_m² T Q_T), 3 / (32 c_E² c_n² T² Q_T) },**

then the adapted system (F)+(B−)+(B+) has only the zero solution in the class (H4), at that
horizon T. Since ζ̄ = 0 satisfies the condition for **every** T, Theorem 4.1 contains
attempt 2's Theorem A as the special case ζ ≡ 0.

*Proof.* Write N_d := 𝔼∫₀^T d² dt, N_s := 𝔼∫₀^T s² dt, g(t) := 𝔼[ψ_t² + φ_t²].

*(a) Forward bound.* From e_t = E_t^{-1}[∫₀^t m d dB − ∫₀^t n s du] and (a + b)² ≤ 2a² + 2b²,
Itô isometry and Cauchy–Schwarz,
𝔼[e_t²] ≤ 2c_E²(c_m²𝔼∫₀^T d² du + T c_n²𝔼∫₀^T s² du); integrating in t,

> 𝔼∫₀^T e² dt ≤ 2c_E²T(c_m²N_d + T c_n²N_s). (4.1)

*(b) Backward estimate.* ψ, φ ∈ 𝒮² (ψ = δ_Y + 2Γe with Γ bounded and δ_Y, e ∈ 𝒮²), and the
integrands hd + 2ζe, s ∈ ℍ², so the stochastic integrals in Itô's formula for ψ², φ² are
true martingales (BDG + Cauchy–Schwarz). With ψ_T = φ_T = 0,

𝔼[ψ_t²] + 𝔼∫_t^T (hd + 2ζe)² du = 2𝔼∫_t^T ψ(a s − βζ d) du,
𝔼[φ_t²] + 𝔼∫_t^T s² du = 2𝔼∫_t^T φ ᾱ d du.

Use (x + y)² ≥ ½x² − y² with x = hd, y = 2ζe and h ≥ 1: (hd + 2ζe)² ≥ ½d² − 4ζ̄²e². Bound
the right sides by Young's inequality (2AB ≤ γA² + B²/γ):
2ψ a s ≤ 4C_a²ψ² + ¼s²; −2ψβζd ≤ 2|ψ|L₁ζ̄|d| ≤ 16L₁²ζ̄²ψ² + (1/16)d² (using ζ̄ ≤ 1 in Λ);
2φᾱd ≤ 16Θ²φ² + (1/16)d². Adding,

> g(t) + 𝔼∫_t^T (⅜d² + ¾s²) du ≤ Λ∫_t^T g(u) du + 4ζ̄²𝔼∫₀^T e² du. (4.2)

*(c) Closing the loop.* Let C_e := 4ζ̄²𝔼∫₀^T e² du, finite by (4.1). Dropping the positive
term in (4.2) and applying backward Grönwall (g bounded on [0,T] since ψ, φ ∈ 𝒮²) gives
g(t) ≤ C_e e^{Λ(T−t)}. Feeding this back into (4.2) at t = 0:

⅜N_d + ¾N_s ≤ Λ∫₀^T g du + C_e ≤ C_e(1 + ΛTe^{ΛT}) = C_e Q_T
      ≤ 8ζ̄² c_E² T Q_T (c_m²N_d + T c_n²N_s).

Under the stated smallness both coefficients on the right are strictly below the matching
coefficients on the left, forcing N_d = N_s = 0. Then d = s = 0 in ℍ²; (F) with zero input
and e₀ = 0 gives e ≡ 0 pathwise; (B−), (B+) with zero drivers, zero integrands and zero
terminal values give δ_Y ≡ σ_Y ≡ 0. ∎

**Remark 4.2 (what the threshold means).** ζ measures how strongly the *future-response
weight* Γ reacts to the current shock, i.e. exactly how far the coefficient family is from
being a deterministic function of time. Theorem 4.1 says the frozen rigidity is **stable
under small coefficient randomness at every horizon**, with an explicit, checkable modulus.
It is *not* horizon-free: ζ̄\*(T) decays roughly like e^{−ΛT/2}/T with Λ ≳ 4C_a² and
C_a ≍ ΘL₁·ΘTe^{K̄T}, so the admissible randomness shrinks very fast in T. §5 shows that
*some* decay in T is unavoidable **for this proof architecture** (the certificate the
architecture rests on reverses beyond T_c at fixed (Θ, L₁)); it does **not** show that the
conclusion fails, so the true optimal ζ̄\*(T) may well decay far more slowly than the above.

**Remark 4.3 (the natural refinement, OPEN).** Proposition 2.3 gives ζ ∈ BMO always, never
L^∞. Replacing ‖ζ‖_∞ by ‖ζ‖_BMO requires (i) 𝔼∫ζ²e² dt ≤ √2‖ζ‖²_BMO‖e‖²_{𝒮⁴} (Hölder +
the BMO energy inequality 𝔼[⟨N⟩_T^p] ≤ p!‖N‖_BMO^{2p}), hence an L⁴ rather than L² version
of step (b) (L^p BSDE theory, Briand–Delyon–Hu–Pardoux–Stoica 2003), and (ii) a stochastic
Grönwall lemma (Scheutzow 2013) for the random rate 16L₁²ζ² ∈ BMO — whose exponential
moments exist by John–Nirenberg. Both are standard-in-kind; neither is carried out here. A
BMO version would be a strictly stronger theorem but, by §5, still could not be horizon-free.

---

## 5. The frozen certificate is not just lost — it is reversed (PROVEN)

### 5.1 The loop operator and the coercivity certificate

**Definition 5.1.** For d ∈ ℍ² let e[d] be the solution of (F) with s ≡ 0, and let
**T**d ∈ ℍ² be the martingale integrand of M_t := 𝔼_t[−2∫₀^T ᾱ_u e[d]_u du]. **T** is a
bounded linear operator on ℍ² (‖**T**d‖² ≤ 4Θ²T·𝔼∫e² ≤ C‖d‖²). The s ≡ 0 branch of (B−)
is exactly the fixed-point equation **d = Td**, i.e. the antisymmetric loop (L) of attempt
1 §8.1. Define the **coercivity constant**

> c(ᾱ, β, θ̄; T) := inf{ ⟨(I − **T**)d, d⟩_{ℍ²} : ‖d‖_{ℍ²} = 1 }.

**Lemma 5.1 (frozen benchmark; PROVEN).** For deterministic coefficients satisfying
(H1)–(H3), **T**d = −βΓ·d, so (I − **T**)d = h·d and

> c = ess inf_{[0,T]} h = **1** (the infimum is attained at t = T, where Γ_T = 0),

for **every** horizon and every admissible frozen family.

*Proof.* Theorem 3.1 with s ≡ 0 and ζ ≡ 0 gives ∫₀^T ᾱ e du = ∫₀^T ½Γβ d dB (a martingale),
so M_t = −∫₀^t Γβ d dB and **T**d = −Γβd. Then ⟨(I−**T**)d,d⟩ = 𝔼∫h d² ≥ ‖d‖² with equality
approached by d concentrating near T. ∎

So "h ≥ 1" and "c = 1" are the same statement. Lemma 5.1 is the exact operator-theoretic
content of the frozen sign-rigidity mechanism.

### 5.2 Proposition 5.2: an adapted family with c < 1, and c < 0 beyond an explicit horizon

**Proposition 5.2 (PROVEN, closed form).** Fix Θ, L₁ > 0, T > 0 and θ ∈ (0,1). Take

> θ̄ ≡ 0 (so κ ≡ 0, E ≡ 1), β_t := L₁·1_{[0,θT)}(t), d ≡ 1,
> **ᾱ_t := Θ·1_{\{e_t D_t < 0\}}**, where e_t = ½L₁B_{t∧θT}, D_t := ∫₀^t d dB = B_t.

These coefficients are adapted, satisfy (H1)–(H3) — in particular **ᾱ ≥ 0: the no-bluffing
sign is in force** — and

> **⟨(I − T)d, d⟩ / ‖d‖²_{ℍ²} = 1 − Θ L₁ T · θ² J((1−θ)/θ),**
> J(m) := ∫₀^m G(√w) dw, G(ρ) := 𝔼[(Z₁² + ρZ₁Z₂)^-] = 𝔼[ρ|Z|φ(|Z|/ρ) − Z²Φ(−|Z|/ρ)],

with Z, Z₁, Z₂ iid N(0,1), φ, Φ the standard normal density and cdf.

*Proof.* With s ≡ 0, κ ≡ 0, the forward equation gives e_t = ∫₀^t ½β_u d_u dB_u =
½L₁B_{t∧θT}. Since M is a martingale with M_T = −2∫₀^T ᾱ e du and D_t = ∫₀^t d dB,

⟨**T**d, d⟩ = 𝔼[⟨M, D⟩_T] = 𝔼[M_T D_T] = −2∫₀^T 𝔼[ᾱ_u e_u D_T] du
      = −2∫₀^T 𝔼[ᾱ_u e_u 𝔼_u[D_T]] du = −2∫₀^T 𝔼[ᾱ_u e_u D_u] du,

using that ᾱ_ue_u is ℱ_u-measurable and D is a martingale. With the stated ᾱ,
ᾱ_ue_uD_u = −Θ(e_uD_u)^-, so ⟨**T**d, d⟩ = 2Θ∫₀^T 𝔼[(e_uD_u)^-] du. For u ≤ θT,
e_uD_u = ½L₁B_u² ≥ 0 contributes nothing; for u > θT, e_uD_u = ½L₁B_{θT}B_u, so

⟨**T**d, d⟩ = ΘL₁∫_{θT}^T 𝔼[(B_{θT}B_u)^-] du.

Scaling: with t₁ := θT and u = t₁(1 + w), write B_{t₁} = √t₁Z₁ and
B_u = √t₁Z₁ + √(u − t₁)Z₂, so B_{t₁}B_u = t₁(Z₁² + √w Z₁Z₂) and
𝔼[(B_{t₁}B_u)^-] = t₁G(√w). Hence ∫_{t₁}^T 𝔼[…] du = t₁²∫₀^{(T−t₁)/t₁}G(√w)dw = t₁²J(m)
with m = (1−θ)/θ. Since ‖d‖²_{ℍ²} = T, dividing gives the stated ratio. The formula for G
is the conditional-Gaussian computation: given Z₁ = z, Z₁² + ρZ₁Z₂ ~ N(z², ρ²z²) and
𝔼[W^-] = sφ(μ/s) − μΦ(−μ/s) for W ~ N(μ, s²). ∎

**Corollary 5.3 (PROVEN).** Let c₀ := max_{θ∈(0,1)} θ²J((1−θ)/θ) > 0. Then for adapted
coefficients inside the same structural ranges and **with the no-bluffing sign intact**:

- the frozen certificate **fails at every horizon**: c ≤ 1 − ΘL₁Tc₀ < 1 for all T > 0;
- the form is **indefinite** — c < 0 — as soon as **T > T_c := 1/(ΘL₁c₀)**.

*Proof.* Immediate from Prop 5.2, maximizing over θ; c₀ > 0 because G(ρ) > 0 for ρ > 0. ∎

**Remark 5.4 (what this does and does not establish — read this before quoting §5).**
- It **does** establish that Lemma 5.1 — the exact operator content of attempts 1–2's sign
  mechanism — is **false** for adapted coefficients, quantitatively and with an explicit
  horizon threshold of the same structural form 1/(ΘL₁) as attempt 2's Theorem B resonance
  horizon. Crucially, **no sign is violated**: (H2) and (H3) hold throughout. So the
  answer to "does the sign hypothesis still deliver rigidity when coefficients are
  adapted?" is: *not through this mechanism, and not through any coercivity/monotonicity
  refinement of it.*
- It does **not** establish non-uniqueness. ⟨(I − **T**)d, d⟩ < 0 for some d means the
  symmetric part of I − **T** is indefinite; it does not make I − **T** singular. A genuine
  counterexample needs a kernel element; §7.3 reports the attempt to find one.
- Coefficient realism: as in attempt 2's Theorem B, the family lives in the structural
  *magnitude ranges* (|ᾱ| ≤ Θ, β ∈ [0,L₁], |θ̄| ≤ Θ), not in the (unknown) set of
  coefficient families actually generated by a pair of [QZ] equilibria. ᾱ and β are in
  reality chord slopes of H and ∂_zH over the *same* interval, hence linked; the
  construction uses a time-varying β and an ᾱ switched by a path event, which no known
  equilibrium pair is shown to produce. This is the same scope caveat the verifier accepted
  for Theorem B, and it must be carried with any citation of Corollary 5.3.

### 5.3 The constant c₀ (NUMERICAL, two independent routes)

`c0_constant.py` computes c₀ twice, by routes that share no algebra:

- **Route A (quadrature).** G on a 3001-point |z| grid via the conditional-Gaussian
  formula; F(r) := ∫₀^r 2ρG(ρ)dρ by cumulative trapezoid on a 6000-point ρ grid up to
  R = 13; J(m) = F(√m); maximize θ²F(√((1−θ)/θ)) over 2000 values of θ.
  **c₀ = 0.027201 at θ\* = 0.0859.**
- **Route B (Monte Carlo).** Direct simulation of Brownian paths and brute-force
  evaluation of max_θ ∫_θ^1 𝔼[(B_θB_u)^-] du (600 000 paths, 200 steps) — no conditioning
  and no closed form used anywhere. **c₀ = 0.027272 at θ\* = 0.080.**
- **Agreement: 0.26%.**

Sanity: G(ρ) = 0.00160, 0.01157, 0.06831, 0.28420, 0.85122, 2.08606 at ρ = 0.25, 0.5, 1, 2,
4, 8, approaching the proven large-ρ asymptote ρ/π = 0.0796, …, 2.546 from below, as it
must (G(ρ) → ρ𝔼[(Z₁Z₂)^-] = ρ/π).

Consequences for the reference example ([QZ] Example 4.6, Θ = L₁ = 1, so K̄ = 2):
**T_c = 1/c₀ ≈ 36.8**; the deficit at the nonlinear gain-crossing horizon τ\* ≈ 3.09 is
1 − 3.09·c₀ ≈ 0.916. For steeper models the horizon falls as 1/(ΘL₁): (Θ, L₁) = (1, 2)
gives T_c ≈ 18.4, (2, 2) gives T_c ≈ 9.2, (1, 5) gives T_c ≈ 7.4.

**Remark 5.5.** T_c is an *upper* bound on the true reversal horizon: Proposition 5.2 uses
one explicit family (d ≡ 1, a single β-plateau, the pointwise-optimal ᾱ), not the supremum
over all admissible adapted data. Free numerical search does better (§7.2).

---

## 6. The correct formulation of G1: a quadratic, not a linear, weight (PROVEN reduction)

Theorem 2.2 shows the *linear* adjoint weight stays ≥ 1; Corollary 5.3 shows that weight no
longer controls the loop. The object that does is the **decoupling multiplier**.

**Setup.** For the linear homogeneous system (F)+(B−)+(B+) with e₀ = 0 and zero terminal
values, look for adapted multipliers with **δ_Y = U·e, σ_Y = W·e**, dU = u dt + û dB,
dW = w dt + ŵ dB, U_T = W_T = 0. Itô's product rule and matching martingale parts give

> ρ·d = e·û, with **ρ := 1 − ½βU**; s = ½Wβ d + e ŵ, i.e. s = e·S, S := ½Wβû/ρ + ŵ,

and matching drifts (dividing by e) gives the **quadratic BSDE system**

> **(Q)  u = κU + 2ᾱ + (½Uθ̄β − ᾱ)S − ½βû²/ρ,**
> **   w = κW + ½Wθ̄βS − ½βŵû/ρ − ᾱû/ρ,  U_T = W_T = 0.**

**Proposition 6.1 (PROVEN).** (i) In the frozen case û = ŵ = 0, S = 0, and (Q) reduces to
the linear ODE U′ = κU + 2ᾱ, U_T = 0, whose solution is **U = −2Γ**, hence
**ρ = 1 + βΓ = h**. So ρ is the exact adapted generalization of the frozen weight h, and
the sign hypothesis gives ρ ≥ 1 in the frozen case.
(ii) For adapted coefficients, ρ ≠ h in general, and the driver of U contains the term
**−½βû²/ρ**, which under (H2) and ρ > 0 is **≤ 0**. Since U_t = 𝔼_t[−∫_t^T u du], this term
contributes **positively** to U, hence **negatively** to ρ = 1 − ½βU, with a 1/ρ blow-up as
ρ ↓ 0.

*Proof.* (i) Setting û = ŵ = 0 in (Q) kills S and the quadratic terms; integrating
U′ − κU = 2ᾱ backward from U_T = 0 gives U_t = −2∫_t^T ᾱ_v e^{−∫_t^v κ}dv = −2Γ_t, and
ρ = 1 − ½β(−2Γ) = 1 + βΓ. (ii) is the sign inspection of the displayed driver. ∎

**Gap G1, restated (the honest remaining lemma).**

> **(G1′)** Under (H1)–(H3), show that any solution of (Q) with U_T = W_T = 0 satisfies
> ρ = 1 − ½βU ≥ ρ₀ > 0 on [0,T] for every horizon T — equivalently U ≤ 0, or a quantified
> weakening — **or** exhibit adapted (ᾱ, β, θ̄) in the structural ranges with ᾱ ≥ 0 for
> which ρ reaches 0 in finite horizon.

Two things make (G1′) the right statement and explain why it is hard.
1. **It cannot be attacked by the sign alone.** In (Q) the sign hypothesis gives ᾱ ≥ 0
   (favourable, it pushes U down) and β ≥ 0 — but β ≥ 0 is exactly what makes −½βû²/ρ
   adverse. Corollary 5.3 shows the adverse channel genuinely wins at large horizon at the
   level of the linear certificate.
2. **It is a quadratic-BSDE positivity problem**, i.e. of the same family as Riccati BSDEs
   for stochastic LQ control and linear FBSDEs with random coefficients (Yong, *Linear
   FBSDEs with random coefficients*, PTRF 2006; Hu–Peng and Peng–Wu's method of
   continuation; Ma–Wu–Zhang–Zhang AAP 2015). Global (all-horizon) solvability in that
   literature is obtained either under monotonicity conditions (Peng–Wu) — which this
   system fails, see Remark 6.2 — or under smallness. Theorem 4.1 is the smallness result;
   the monotonicity route is what Corollary 5.3 closes off.

**Remark 6.2 (Peng–Wu monotonicity fails; PROVEN by inspection).** With G ∈ ℝ^{2×1} the
Peng–Wu (SICON 1999) form A(λ) = (−G^⊤f, Gb, Gσ) applied to (F)+(B±) yields cross terms
−κ e (g₁δ_Y + g₂σ_Y) and −½θ̄βs(g₁δ_Y + g₂σ_Y) of indefinite sign and of size |e||δ_Y|,
|s||δ_Y|; monotonicity ⟨A(λ), λ⟩ ≤ −β₁|Gx̂|² − β₂(|G^⊤ŷ|² + |G^⊤ẑ|²) with β₁, β₂ > 0 then
requires smallness of κ and θ̄β, which the frozen theorem needs no part of. So the standard
arbitrary-horizon FBSDE monotonicity theorem does **not** apply here, and its failure is
structural rather than a bad choice of G.

---

## 7. Numerics (NUMERICAL; confirmations, and two honest negatives)

Experiments use an n-step binomial (CRR) filtration, ΔB_k = √Δ·ξ_k with ξ_k = ±1 iid,
Δ = T/n, on which martingale representation is exact, so the discrete (F), (B−), (B+) are
genuine BSDEs *for that filtration*. §7.4 records why this turned out to be an unsuitable
laboratory for the one question it was built for.

### 7.1 Confirmations of proven statements

`adapted_g1_tree.py` §§1–2, `adapted_g1_robust.py` Q1/Q2:

- **h ≥ 1 for adapted coefficients** (Theorem 2.2): 300 random adapted draws (ᾱ ~ U[0,Θ],
  β ~ U[0,L₁], θ̄ ~ U[−Θ,Θ] drawn independently at *every node*), n = 10: min over all draws
  and all nodes of Γ is 1·10⁻⁶ ≥ 0 and of h is 1.000000 ≥ 1 — as proven, with the infimum
  at the terminal layer where Γ → 0.
- **ζ ≡ 0 exactly** for deterministic coefficients (Thm 2.2(iv)): max|ζ| = 0.000e+00.
- **Frozen (I − T) = h·multiplication** (Lemma 5.1): the relative deviation of (I − **T**)d
  from h·d is first order in Δ (0.389, 0.329, 0.286, 0.252, 0.226, 0.205 at n = 4,…,9 with
  T = 3, i.e. ∝ Δ = T/n), and the **frozen coercivity constant is 1.000000** at every
  tested n ∈ {4,…,9}, every tested T ∈ {1, 3, 6, 12, 24, 48} and every tested frozen family
  (60 random frozen draws included) — matching ess inf h = 1 exactly.

### 7.2 Proposition 5.2 / Corollary 5.3

- **c₀ by two independent routes: 0.027201 vs 0.027272, agreeing to 0.26%** (§5.3).
- **Independent check of the operator identity** (`prop52_tree_check.py`). Route A/B check
  the Gaussian algebra but not the step ⟨**T**d,d⟩ = −2∫𝔼[ᾱ_ue_uD_u]du. Evaluating
  Proposition 5.2's family on the tree at a *resolved* plateau: at θ = 0.5 the tree value
  converges to the closed form at O(Δ) (differences +0.0170, +0.0126, +0.0100, +0.0082 at
  Δ = 0.375, 0.25, 0.1875, 0.15 for (Θ,L₁,T) = (1,1,3) — ratio to Δ constant at ≈0.05,
  extrapolating to 0); at θ = 0.25 with the plateau boundary on a grid point and n = 12, 20
  the agreement is **−0.0012, −0.0023, −0.0046** absolute across (Θ,L₁) = (1,1), (1,2),
  (2,2) at T = 3, i.e. ≤ 0.7% relative, *including* the strongly reversed case
  (2,2): tree 0.7541 vs closed 0.7595. At the *optimal* θ\* = 0.0859 the plateau occupies
  8.6% of [0,T] — 1–2 tree steps at n ≤ 16 — and is not resolvable; that table is reported
  in `prop52_out.txt` as unresolved, not as agreement.
- **Free search, corroborative only.** Hill-climbing over per-node (ᾱ, β, θ̄) at n = 7,
  T = 3, Θ = L₁ = 1 drives the coercivity constant to **0.797**, against 1.000000 for 60
  random *frozen* families on the same code. The deficit 0.203 is ≈2.6× the analytic
  family's 1 − 3c₀ = 0.082, i.e. Proposition 5.2's family is far from optimal — as Remark
  5.5 says. This is **corroboration of the mechanism, not a measurement**: at Δ = 0.43 the
  scheme's own bias on the analytic family is up to +0.15 (in the conservative direction on
  every row tested, but not provably so for arbitrary coefficients). The load-bearing
  statement is the closed form, not this number.

### 7.3 Two negatives: no usable singularity test

**(a) σ_min is not discriminating.** `adapted_g1_robust.py` Q1: σ_min(Φ) for *frozen*
coefficients at T = 3 is 0.079, 0.041, 0.075, **0.0032**, 0.052, 0.024 for n = 4,…,9 —
already near zero where attempt 2's Theorem A *proves* uniqueness. So the adapted values
found by search (≈10⁻⁵–10⁻⁶, `adapted_g1_tree.py` §5, `adapted_g1_robust.py` Q3/Q5) carry
no information and the near-kernels they produce are **withdrawn as evidence**.

**(b) The determinant homotopy failed its own validation.** The replacement test was:
homotope ᾱ ↦ λᾱ, λ ∈ [0,1] (admissible for every λ); at λ = 0 all drivers vanish so
Φ = −Id and det Φ₀ ≠ 0; det Φ_λ is a polynomial in λ, so a **sign change** would *prove*
det Φ_{λ\*} = 0 for some λ\* ∈ (0,1) — a genuine nonzero solution, independent of
conditioning. Attempt 2's Theorem A forbids this for frozen coefficients, so the frozen
scan is a built-in validation. **It fails** (`adapted_g1_det.py`, `det_out.txt`): frozen
(ᾱ,β,θ̄) = (1,1,0) and (1,1,1) produce 1–3 sign changes at T = 3, n = 5; T = 3, n = 6;
T = 6, n = 6; T = 12, n = 7. The failures line up exactly with the step size:
**every frozen sign change has Δ ≥ 0.5, and there is none at Δ ≤ 0.2.** The adapted
"hits" occur in exactly the same regime — 0/25 at Δ = 0.2, 0/25 at Δ = 0.6, 4/20 at
Δ = 0.5, 18/20 at Δ = 1.0, 20/20 at Δ ∈ {2, 4} — so every one of them sits where the
scheme is already singular on data the theorem covers. **Verdict: the discrete model has
resonances of its own at exactly the step sizes where the computation is affordable; it
cannot answer the non-uniqueness question, and no adapted "counterexample" from it is
claimed.** (The one bisected hit, λ\* = 0.9436 with σ_min = 7.7·10⁻¹⁶ and residual
1.5·10⁻¹⁵, is a genuine kernel *of the discrete scheme at Δ = 0.5* and nothing more.)

### 7.4 Scope of the numerics

Two separate limitations, now both live. (i) Even if the discrete system were faithful, the
binomial filtration is strictly coarser than the Brownian one, so a discrete kernel element
need not extend — it would be a recipe, not a proof. (ii) §7.3(b) shows the discrete system
is *not* faithful for this question at usable Δ. What survives as diagnostic are the checks
of proven statements (§7.1) and the resolved-parameter cross-check of Proposition 5.2
(§7.2) — both of which are confirmations, not discoveries. **A genuine adapted
counterexample, if it exists, will have to be constructed analytically (§6), not found by
search.**

---

## 8. What this changes in the program

- **G1 as stated in attempt 1 §8.4 ("prove h ≥ h₀ > 0 for the adapted weight"): PROVEN
  (Theorem 2.2) and INSUFFICIENT.** The gap accounting inherited from attempts 1–3 was
  pointed at the wrong lemma. The linear adjoint weight is nonnegative for the simple
  reason that it is a conditional expectation of a pathwise nonnegative random variable —
  no comparison theorem is even needed.
- **G1 restated: (G1′) of §6** — positivity of the *quadratic* decoupling weight ρ. This is
  strictly harder and is the honest hard core.
- **New unconditional deliverables:** Lemma 1.2 (pathwise sign transfer), Theorem 2.2 +
  Prop 2.3 + Cor 2.4 (adapted weight; BMO bound; asymmetric freeze), Theorem 3.1 (exact
  adapted reduction; Fubini-free re-proof of attempt 2 §2), Theorem 4.1 (rigidity under
  small coefficient randomness at any horizon), Prop 5.2 + Cor 5.3 (closed-form reversal of
  the coercivity certificate with the sign hypothesis intact), Prop 6.1 + Remark 6.2
  (the quadratic weight; failure of Peng–Wu monotonicity).
- **Interaction with G2.** Attempt 3 reformulated G2 as a *violation-mass* bound
  (Prop 7.1 there): rigidity tolerates ∫ᾱ⁻dt below an explicit threshold. That proposition
  is a **frozen** statement. Its adapted analogue is *not* Theorem 2.2 (which needs ᾱ ≥ 0
  only to sign Γ, and would tolerate small ᾱ⁻ mass the same way) but Theorem 4.1, which
  additionally needs ζ small. So the two gaps compose multiplicatively rather than
  independently: a full OP-A theorem needs *both* a violation-mass bound *and* control of ζ
  (or of ρ). This is a mild strengthening of attempt 3's §0.1 scope note.
- **OP-A: still open. OP-B: untouched.** Nothing in attempts 1–3 is contradicted. What is
  corrected is one *formulation* (attempt 1 §8.4's G1) and one implicit expectation (that
  G1 would be a routine adapted-coefficient upgrade of a BSDE theorem).

---

## 9. Status after attempt 4

| item | status |
|---|---|
| No-bluffing ⟹ ᾱ ≥ 0 with adapted coefficients | **PROVEN** (Lemma 1.2), pathwise, unaffected |
| Adapted weight Γ ≥ 0, h = 1 + βΓ ≥ 1 | **PROVEN** (Thm 2.2), incl. asymmetric freeze (Cor 2.4) |
| Exact adapted reduction; frozen = ζ ≡ 0 | **PROVEN** (Thm 3.1); removes attempt 2's Fubini citation |
| All-horizon rigidity, adapted, small ‖ζ‖_∞ | **PROVEN** (Thm 4.1); contains attempt 2 Thm A |
| Same with ‖ζ‖_BMO | **OPEN** (Rem 4.3): L⁴ BSDE + stochastic Grönwall, standard-in-kind |
| Frozen coercivity certificate c = 1 | **PROVEN** (Lem 5.1) + reproduced numerically to 6 digits |
| Certificate for adapted coefficients | **REVERSED** (Prop 5.2, Cor 5.3): c = 1 − ΘL₁Tc₀, c₀ = 0.0272 (two routes, 0.26%), sign hypothesis intact; T_c ≈ 36.8 at Θ = L₁ = 1 |
| Non-uniqueness for adapted coefficients | **NOT ESTABLISHED, and no numerical evidence either way** — both singularity diagnostics failed their own validations (§7.3) |
| G1 (restated as (G1′): ρ ≥ ρ₀ > 0 for the quadratic weight) | **OPEN** — the honest hard core |
| OP-A / OP-B | **OPEN** / untouched |

---

## 10. Verification checklist for the adversarial pass

1. **Theorem 2.2.** Re-derive the EPQ representation for (ADJ) (multiply by the adjoint
   exponential, integrate, condition); check the true-martingale justification; check that
   nothing in Pardoux–Peng existence requires deterministic coefficients (it does not —
   confirm against Pardoux–Peng 1990 / Zhang's *BSDEs* book Ch. 4). Check Cor 2.4's
   Girsanov kernel sign (+b₀, from f + AΓ + Bζ = ᾱ − κΓ + b₀ζ).
2. **Theorem 3.1.** Re-derive d(Γe) including the bracket term ζ·½βd; verify ψ = δ_Y + 2Γe;
   verify that setting ζ ≡ 0 returns attempt 2 §2's (R−) *exactly* (including a = ᾱ + θ̄βΓ
   and h = 1 + βΓ). Confirm the claim that no stochastic Fubini is used anywhere.
3. **Theorem 4.1.** Recompute the Young constants (the ⅜d² + ¾s² left-hand budget), the
   forward bound (4.1), the backward Grönwall, and the final absorption. Check the ζ̄ ≤ 1
   convention inside Λ. Confirm ζ̄ = 0 gives Theorem A at every T (it must).
4. **Proposition 5.2.** Re-derive ⟨**T**d,d⟩ = −2∫𝔼[ᾱ_ue_uD_u]du (the step
   𝔼_u[D_T] = D_u is where adaptedness of ᾱ is used — check it); re-derive the scaling to
   G(ρ) and J(m); recompute c₀ independently (a Monte Carlo estimate of
   𝔼∫(e_uD_u)^- du at the optimal θ is a fully independent route); check that the family
   satisfies (H1)–(H3) including ᾱ ∈ [0,Θ] and β ∈ [0,L₁].
5. **Lemma 5.1.** Check c = ess inf h = 1 and *not* min over the interior — the terminal
   layer is what pins it at 1; confirm the numerics reproduce 1.000000 and not min_k h_k.
6. **Proposition 6.1.** Re-derive (Q) independently (matching martingale parts first, then
   drifts, then dividing by e); check the sign of −½βû²/ρ and the claim
   U_t = 𝔼_t[−∫_t^T u du]; verify the frozen specialization U = −2Γ, ρ = h. Challenge
   whether the ansatz δ_Y = Ue, σ_Y = We is WLOG for the homogeneous linear system (it is
   the standard decoupling field; the degenerate case e ≡ 0 must be treated separately —
   check that e ≡ 0 forces βd = 0 and θ̄βs = 0).
7. **Remark 6.2.** Recompute the Peng–Wu form for this system with a general G ∈ ℝ^{2×1};
   confirm no choice of G removes the indefinite cross terms.
8. **Numerics.** Re-run all five scripts. Priorities: (a) reproduce c₀ by a *third* route
   (e.g. 2-d Gauss–Hermite on (Z₁, Z₂) directly, no conditioning) — the constant is the
   only load-bearing number in §5; (b) re-check the resolved-θ tree agreement in
   `prop52_out.txt` (θ = 0.25, n = 12/20) and the O(Δ) trend at θ = 0.5; (c) re-check
   §7.3's two *negatives*, since they retract otherwise dramatic-looking results — in
   particular verify that frozen coefficients really do produce determinant sign changes at
   Δ ≥ 0.5 (if the verifier finds instead that this is a bug in the discrete recursions
   rather than a genuine scheme resonance, then the determinant test may be salvageable at
   small Δ and should be re-run, which would be the single highest-value follow-up);
   (d) check whether the discrete Γ recursion's Euler convention (1 + κΔ)^{-1} versus the
   forward recursion's (1 − κΔ) is the source of the mismatch, and re-run with matched
   conventions.
9. **Literature.** Confirm that no existing arbitrary-horizon FBSDE well-posedness theorem
   covers this system: Peng–Wu monotonicity (SICON 1999), Hu–Peng, Yong PTRF 2006 (linear
   FBSDEs with random coefficients — check whether his Riccati-BSDE solvability conditions
   cover (Q); this is the closest prior art and the most likely place a partial answer to
   (G1′) already exists), Ma–Wu–Zhang–Zhang AAP 2015 (decoupling fields), Delarue 2002.
   Also check the quadratic-BSDE literature (Kobylanski 2000; Briand–Hu 2006/2008;
   Tevzadze 2008; Frei–dos Reis counterexamples for *systems*) for whether (Q)'s
   multidimensional quadratic structure is known to be ill-posed at large horizon — the
   Frei–dos Reis counterexample to multidimensional quadratic BSDEs is the natural place to
   look for a genuine G1 counterexample and should be checked explicitly.
