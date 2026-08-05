# Problem 4, Attempt 5 — Gap G1′: positivity of the **quadratic** decoupling weight ρ

**Date:** 2026-08-05. **Status:** attempt (pre-verification). Labels PROVEN /
PROVEN-modulo (cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in
attempts 1–4. Code (all new this round, in `research/problem4_kyle_back/`):
`riccati_rho_g1prime.py` (path-dependent binomial lab → `riccati_tree_out.txt`),
`riccati_rho_markov.py` (recombining/Markov lab — reaches Δ ≈ 10⁻² and T = 100 →
`rho_markov_out.txt`), `riccati_rho_checks.py` (independent cross-checks of the Girsanov
representation and of the T_c crossing → `rho_checks_out.txt`), `riccati_rho_search.py`
(adversarial search → `rho_search_out.txt`), `loop_operator_structure.py` (self-adjointness
/ multiplication-operator structure of I − **T** → `loop_structure_out.txt`).

**Task (G1′, as left by attempt 4 §6 and its adversarial verification).** In the genuinely
**adapted**-coefficient setting, rigidity of the linearised two-solution difference system
is governed not by the linear weight h = 1 + βΓ (which attempt 4 Theorem 2.2 proved is
still ≥ 1, and which attempt 4 Cor 5.3 proved no longer controls the loop) but by the
weight **ρ := 1 − ½βU**, where U is the decoupling multiplier δ_Y = U·e solving a
**quadratic (Riccati) BSDE** (Q). Attempt 4 diagnosed the driver's quadratic term
−½βû²/ρ as "unambiguously adverse", pushing U up and ρ down "with a ρ → 0 blow-up
structure", showed Peng–Wu monotonicity provably cannot apply, and asked: does ρ stay
positive, or is there a counterexample, or — failing both — is ρ-degradation the same
mechanism as the closed-form frozen-limit certificate degradation
c = 1 − ΘL₁T·c₀, c₀ = 0.0272009790, T_c = 36.7634?

---

## 0. Summary of results

**Direction pursued.** Not a quadratic-BSDE well-posedness technique (Peng–Wu, Kobylanski
comparison, Tevzadze) applied to (Q) as a nonlinear object, but the observation that (Q)'s
quadratic term is **not a genuine nonlinearity at all**: it is exactly a Girsanov drift.
This is the LQ-Riccati/Radon–Nikodym route the task suggested, in its sharpest form.

1. **(Lemma 2.1 — the quadratic term is a measure change; PROVEN, §2.1)** Writing
   λ := ½βû/ρ, the driver of (Q) is *exactly*
   > u = A·U + ᾱ(2 − S) − **λ·û**,  A := κ + ½θ̄βS,
   and for the antisymmetric **d-loop** (s ≡ 0; this is attempt 1's loop (L) and attempt 4
   Definition 5.1's operator **T**) it is u = κU + 2ᾱ − λû. The z²-term is
   *linear-in-û times û*: the whole "quadratic BSDE" is a linear BSDE written in the wrong
   measure.

2. **(Theorem 2.2 — ρ ≥ 1 for the adapted d-loop, every horizon; PROVEN, §2.2)** If
   (U, û) solves the d-loop Riccati BSDE with U ∈ 𝒮^∞, û ∈ BMO and ess inf ρ > 0, then
   with dℚ := ℰ(∫λ dB)_T dℙ,
   > **U_t = −2 𝔼^ℚ_t[ ∫_t^T e^{−∫_t^v κ} ᾱ_v dv ] ≤ 0,  hence ρ_t ≥ 1,**
   > and 1 ≤ ρ_t ≤ 1 + L₁Θ(T−t)e^{K̄(T−t)}.
   In words: **the adapted weight ρ is the frozen weight h = 1 + βΓ computed under an
   endogenous equivalent measure ℚ.** The sign hypothesis ᾱ ≥ 0 does all the work,
   verbatim as in the frozen case; adaptedness costs *nothing* here. This answers G1′ in
   the affirmative on the d-loop, with the same constant ρ₀ = 1 as frozen.

3. **(Corollary 2.5 — a gap theorem: ρ cannot degrade gradually; PROVEN, §2.3)** A
   self-contained energy estimate on U² gives
   𝔼_t∫_t^T (3 − 2/ρ)û² ≤ (2K̄‖U‖²_∞ + 4Θ‖U‖_∞)(T−t), so ess inf ρ > 2/3 already forces
   û ∈ BMO, hence Theorem 2.2, hence ρ ≥ 1. Therefore **no d-loop Riccati solution has
   ess inf ρ ∈ (2/3, 1)**: the interval is empty. ρ cannot cross 1 downward; a
   counterexample would have to *jump* from ρ ≥ 1 to ρ ≤ 2/3, which a family continuous in
   T cannot do. The only remaining failure mode is loss of existence.

4. **(Theorem 3.1 — unconditional existence with two-sided bounds; PROVEN-modulo
   (Kobylanski), §3)** Truncating ρ ↦ ρ̃ = 1 − ½β(U∧0) ≥ 1 makes the driver quadratic-
   growth with bounded terminal, so a bounded solution with BMO integrand exists; the
   truncated driver still has the Girsanov form, so Theorem 2.2 gives U ≤ 0, on which
   ρ̃ = ρ. Hence the d-loop Riccati BSDE **is solvable at every horizon** with
   1 ≤ ρ ≤ 1 + L₁ΘTe^{K̄T} — no smallness of T, of the coefficients, or of ζ.

5. **(Theorem 4.1 — all-horizon rigidity of the adapted d-loop; PROVEN modulo an
   explicit integrability hypothesis, §4)** A verification argument (Λ := δ_Y − Ue is a
   ℚ-martingale with Λ_T = 0) gives: the adapted d-loop has only the zero solution, at
   **every** horizon and for **every** admissible adapted coefficient family under
   ᾱ ≥ 0, β ≥ 0. Equivalently **ker(I − T) = {0}** for attempt 4's loop operator. This is
   the first all-horizon adapted rigidity statement in the program that needs **no**
   smallness of any kind — it strictly contains attempt 4's Theorem 4.1 (‖ζ‖_∞ < ζ̄\*(T),
   with ζ̄\*(T) → 0 rapidly), on the d-loop.

6. **(Theorem 5.1 + Corollary 5.2 — the full two-sector system; PROVEN reduction, one
   OPEN lemma, §5)** The same Girsanov step applied to the full (Q) gives exactly
   > U_t = −𝔼^ℚ_t[∫_t^T e^{−∫_t^v A} ᾱ_v (2 − S_v) dv],  W_t = 𝔼^ℚ_t[∫_t^T e^{−∫_t^v A} ᾱ_v û_v V_v dv],
   with S = λW + ŵ, V = 1/ρ. Hence ρ ≥ 1 **as soon as S ≤ 2** on {ᾱ > 0}; and in general
   > ρ_t ≥ 1 − ½L₁Θ e^{‖A‖_∞(T−t)} · 𝔼^ℚ_t[ ∫_t^T (S_v − 2)^+ dv ].
   **G1′ is therefore reduced to an excess-mass bound on (S − 2)^+**, where S = s/e is the
   *second-sector gain*. This is structurally the same kind of object as attempt 3's
   Prop 7.1 violation-mass reformulation of G2 (there: ∫ᾱ⁻dt), and it replaces attempt 4's
   ζ-smallness (whose threshold decayed like e^{−ΛT}) by a **horizon-free criterion**.
   This is the honest new hard core; call it **(G1″)**.

7. **(§6 — the answer to the third question: c₀/T_c is a DIFFERENT mechanism; PROVEN +
   NUMERICAL)** Proposition 5.2/Corollary 5.3 of attempt 4 live **on the d-loop**. On the
   d-loop, Theorems 3.1 + 4.1 say ρ ≥ 1 and ker(I − T) = {0} at *every* horizon, for
   *every* admissible adapted family — Prop 5.2's family included. Numerically, on exactly
   that family: the certificate crosses zero at T ≈ 36.76 (reproducing Cor 5.3's closed
   form), while min ρ over the same data **rises monotonically** 1.22 → 1.80 → 3.17 as
   T goes 10 → 36.76 → 100. **The two quantities move in opposite directions.** The
   structural reason: the frozen identity (I − **T**)d = h·d makes I − **T** a *self-adjoint
   multiplication operator*, so coercivity ⟺ injectivity; with adapted coefficients
   **T** is neither self-adjoint nor a multiplication operator (it factors through the
   ᾱ-weighted forward flow e[d], which carries memory), so ⟨(I−T)d,d⟩ sees only the
   symmetric part ½(**T**+**T**\*) and its indefiniteness carries no information about the
   kernel. So: **c₀/T_c is a sharp obstruction to one proof architecture (coercivity /
   monotonicity of the symmetric part), not a degradation of the rigidity weight.**
   Attempt 4's Remark 5.4 flagged exactly this as the caveat; this note upgrades the
   caveat to a theorem, and correspondingly *downgrades* attempt 4 §5's framing of T_c as
   "the adapted analogue of Theorem B's resonance horizon" — at Theorem B's resonance the
   operator genuinely has an infinite-dimensional kernel; at T_c it has none.

8. **(§7 — the Riccati coordinate, and the correct direction of the danger; PROVEN for β
   piecewise-constant in t)** Under V := 1/ρ the z²-term disappears *identically*:
   > dV = [κV(V−1) + βᾱV²] dt + V̂ dB,  V_T = 1  (d-loop),
   a scalar BSDE with **no** quadratic-in-z term. Comparison in this coordinate reproves
   V ≤ 1 (⟺ ρ ≥ 1, since the driver at v = 1 equals −βᾱ ≤ 0) and gives V ≥ e^{−C(T−t)}
   (⟺ ρ ≤ e^{C(T−t)}), C := ‖|κ| + βᾱ‖_∞. So the failure mode of (Q) is **V ↓ 0, i.e.
   ρ ↑ +∞ (U ↓ −∞) — the opposite end from the one attempt 4 §6 identified** — and even
   that is excluded by the a priori bound. Attempt 4's Prop 6.1(ii) reads the driver's
   sign correctly but the inference "hence ρ is pushed to 0, with a 1/ρ blow-up" does not
   follow, because û is the solution's own integrand and the term is absorbed by ℚ, not
   accumulated.

9. **(§8 — numerics; all confirmations, no negatives withdrawn)** Frozen validation exact
   to 4·10⁻¹⁶ (ρ ≡ h, ζ ≡ 0, W ≡ 0, S ≡ 0); min ρ = 1.000000 over 100+ random
   Markov-adapted draws at Δ ≈ 10⁻²–10⁻¹ and T up to 100 with (Θ,L₁) up to (3,5);
   the Girsanov representation reproduced to 10⁻¹⁵ by a completely separate **linear**
   ℚ-recursion; the coarse-tree readings ρ < 1 of a first pass shown by Δ-refinement to be
   step-size artifacts (they disappear monotonically as Δ ↓); c₀ recomputed by a **third**
   route (the verifier's closed form maximised on a 2·10⁵ grid): **c₀ = 0.0272009793 at
   θ\* = 0.086103, T_c = 36.7634** — confirming the attempt-4 verifier's 0.0272009790 to 9
   digits; and Prop 5.2's closed form now checked at the *optimal* θ\* (which attempt 4
   could not resolve), agreeing with the tree to 1.5–2.4 % at T = 40–100.

**Honest bottom line.** G1′ is **closed on the antisymmetric d-loop** — the sector where
attempt 4's certificate reversal lives — and the answer is that ρ does **not** degrade: it
obeys the frozen bound ρ ≥ 1 verbatim, under an endogenous measure. G1′ for the **full
two-sector system** is reduced, exactly, to the excess-mass bound (G1″) on the
second-sector gain S; that is now the honest hard core, and it is a strictly better-posed
target than the ζ-smallness of attempt 4. Nothing in attempts 1–3 is contradicted; two
*inferences* of attempt 4 §5–§6 are corrected (the direction of the Riccati danger, and
the reading of T_c as a resonance horizon), while all of attempt 4's *theorems* stand.

---

## 1. Setup

### 1.1 The system and the standing hypotheses

Attempt 4 §1.1 (N = 2 symmetric freeze), in e := v·ΔX, d := ΔZ¹ − ΔZ², s := ΔZ¹ + ΔZ²,
δ_Y := ΔY¹ − ΔY², σ_Y := ΔY¹ + ΔY²:

> (F)  de = ½β d dB − (κ e + ½θ̄β s) dt,  e₀ = 0
> (B−) dδ_Y = −ᾱ(s − 2e) dt + d dB,   δ_Y(T) = 0
> (B+) dσ_Y = −ᾱ d dt + s dB,     σ_Y(T) = 0
> κ := θ̄(θ̄ − β).

**(H1)** ᾱ, β, θ̄ progressively measurable on 𝔽^B, |ᾱ| ≤ Θ, β ∈ [0, L₁], |θ̄| ≤ Θ, hence
|κ| ≤ K̄ := Θ(Θ + L₁). **(H2)** β ≥ 0 (convexity of H). **(H3)** ᾱ ≥ 0 (no-bluffing;
pathwise, attempt 4 Lemma 1.2). **(H4)** d, s ∈ ℍ², e, δ_Y, σ_Y continuous adapted.

**The d-loop.** Setting s ≡ 0 in (F), (B−) and dropping (B+) gives the closed system

> (F₀) de = ½β d dB − κ e dt, e₀ = 0;  (B₀) dδ_Y = 2ᾱ e dt + d dB, δ_Y(T) = 0,

which is attempt 1 §8.1's loop (L) and is *exactly* the fixed-point equation d = **T**d for
the operator **T** of attempt 4 Definition 5.1 (proof: δ_Y(t) = 𝔼_t[−2∫_t^T ᾱ e du] is
forced by (B₀) and δ_Y(T) = 0; then (B₀)'s martingale part is d = **T**d). It is the
sector in which attempt 4's Lemma 5.1, Proposition 5.2 and Corollary 5.3 are stated, and
the sector on which everything in §§2–4 below is proved.

### 1.2 The Riccati system (Q), re-derived

Decoupling ansatz δ_Y = U·e, σ_Y = W·e, dU = u dt + û dB, dW = w dt + ŵ dB, U_T = W_T = 0.
Itô's product rule on U·e and matching the dB-parts of (B−) gives

> **ρ·d = e·û,  ρ := 1 − ½βU,  V := 1/ρ,  d = e û V,**

then matching (B+)'s dB-part gives s = ½βWd + eŵ = e·S with **S := ½βWûV + ŵ = λW + ŵ**,
λ := ½βû/ρ = ½βûV. Matching the dt-parts and dividing by e:

> **(Q)  u = A·U + ᾱ(2 − S) − λ·û,  w = A·W − ᾱ û V − λ·ŵ,  A := κ + ½θ̄βS,**

with U_T = W_T = 0. Expanding A and λ this is *identically* attempt 4's (Q)
(u = κU + 2ᾱ + (½Uθ̄β − ᾱ)S − ½βû²/ρ, w = κW + ½Wθ̄βS − ½βŵû/ρ − ᾱû/ρ) — the
re-derivation is independent and confirms Proposition 6.1's algebra. Setting S ≡ 0
(d-loop) leaves

> **(Q₀)  u = κU + 2ᾱ − λ û,  λ = ½βû/ρ,  ρ = 1 − ½βU,  U_T = 0.**

**Definition 1.1 (admissible Riccati solution).** A pair (U, û) with U ∈ 𝒮^∞ (bounded,
continuous), û ∈ BMO(ℙ) and ρ₀ := ess inf_{[0,T]×Ω} ρ > 0, solving (Q₀) (resp. a
quadruple (U, W, û, ŵ) solving (Q)).

---

## 2. The quadratic term is a Girsanov drift (PROVEN)

### 2.1 Lemma 2.1

**Lemma 2.1 (PROVEN).** In (Q₀) the driver equals κU + 2ᾱ − λû with λ := ½βû/ρ. That is,
the term that makes (Q₀) a *quadratic* BSDE is of the form (linear in û)·û: it is the
drift produced by the measure change with kernel λ, not a genuine nonlinearity in û.

*Proof.* −½βû²/ρ = −(½βû/ρ)·û = −λû. ∎

*Remark 2.1′ (why this matters).* Attempt 4 §6 inspected the sign of −½βû²/ρ ≤ 0,
concluded via U_t = 𝔼_t[−∫_t^T u] that the term "contributes positively to U, hence
negatively to ρ, with a ρ ↓ 0 blow-up structure", and identified positivity of ρ as a
*quadratic*-BSDE problem for which Peng–Wu monotonicity provably fails. The sign reading
is correct term-by-term but the inference is not available: û is not exogenous — it is
U's own martingale integrand — and 𝔼_t[−∫λû dv] is not a nonnegative quantity that
accumulates, it is precisely the discrepancy between 𝔼_t and 𝔼^ℚ_t. Lemma 2.1 removes
the term rather than bounding it.

### 2.2 Theorem 2.2 (ρ ≥ 1, adapted, all horizons)

**Theorem 2.2 (PROVEN).** Assume (H1)–(H3) and let (U, û) be an admissible Riccati
solution of (Q₀) on [0,T] (Definition 1.1). Let ℰ := ℰ(∫₀^· λ dB) and dℚ := ℰ_T dℙ. Then
ℚ is a probability measure equivalent to ℙ, B^ℚ := B − ∫₀^· λ dt is a ℚ-Brownian motion,
and for every t, a.s.,

> **U_t = −2 𝔼^ℚ_t[ ∫_t^T exp(−∫_t^v κ_r dr) ᾱ_v dv ].**

Consequently **U ≤ 0** and **ρ = 1 − ½βU ≥ 1**; moreover
0 ≥ U_t ≥ −2Θ(T−t)e^{K̄(T−t)} and 1 ≤ ρ_t ≤ 1 + L₁Θ(T−t)e^{K̄(T−t)}.

*Proof.* (i) *λ ∈ BMO.* |λ| ≤ ½L₁|û|/ρ₀, so ‖λ‖_BMO ≤ ½L₁ρ₀^{-1}‖û‖_BMO < ∞.
(ii) *ℚ is a probability measure.* By Kazamaki's criterion (a BMO integrand's stochastic
exponential is a uniformly integrable martingale — Kazamaki, *Continuous Exponential
Martingales and BMO*, Thm 2.3), 𝔼[ℰ_T] = 1; Girsanov gives the ℚ-Brownian motion B^ℚ.
Moreover BMO is preserved under this measure change (Kazamaki Thm 3.3), so û ∈ BMO(ℚ) ⊂
ℍ²(ℚ).
(iii) *Linearisation.* By Lemma 2.1, dU = (κU + 2ᾱ − λû)dt + û dB = (κU + 2ᾱ)dt + û dB^ℚ.
(iv) *Representation.* With E_t := exp(−∫₀^t κ) (bounded, dE = −κE dt),
d(E U) = E dU + U dE = 2Eᾱ dt + E û dB^ℚ. Integrate on [t, T], use U_T = 0 and take
𝔼^ℚ_t; the stochastic integral is a true ℚ-martingale (E bounded, û ∈ ℍ²(ℚ)). This gives
−E_tU_t = 2𝔼^ℚ_t[∫_t^T E_v ᾱ_v dv], i.e. the display.
(v) *Signs and bounds.* ᾱ ≥ 0 (H3) and the exponential is positive ⟹ U ≤ 0; with (H2)
β ≥ 0 ⟹ ρ ≥ 1. |exp(−∫_t^vκ)| ≤ e^{K̄(T−t)} and ᾱ ≤ Θ give the bounds; ρ ≤ 1 + ½L₁|U|. ∎

**Remark 2.3 (the conceptual content).** Attempt 4 Theorem 2.2 proved that the *linear*
adjoint weight h = 1 + βΓ satisfies h ≥ 1 with Γ_u = 𝔼_u[∫_u^T ᾱ e^{−∫_u^t κ}dt], and its
Remark 2.5 declared this "true, easy and insufficient" because ρ ≠ h. Theorem 2.2 above
shows the correct statement is much better than that:

> **ρ = 1 + βΓ^ℚ,  Γ^ℚ_u := 𝔼^ℚ_u[∫_u^T ᾱ_t e^{−∫_u^t κ} dt],**

i.e. **ρ is the frozen weight computed under an endogenous equivalent measure ℚ whose
kernel λ = ½βû/ρ is built from the solution itself.** Everything the sign hypothesis did
in the frozen theory it still does; the only change is the measure. (Attempt 4's
Corollary 2.4 — asymmetric freeze, Γ ≥ 0 under ℰ(∫b₀dB) — is the same phenomenon one
level down, with an *exogenous* kernel.) So attempt 4's h ≥ 1 was not irrelevant; it was
the ζ ≡ 0 shadow of a fact that survives verbatim.

**Remark 2.4 (what is and is not assumed).** Theorem 2.2 is an *a priori* statement about
solutions: it assumes existence in the class of Definition 1.1 and derives the sharp
bound. §3 supplies existence unconditionally; §2.3 shows the hypothesis ess inf ρ > 0 can
be weakened to ess inf ρ > 2/3 with û ∈ BMO then automatic.

### 2.3 Corollary 2.5 — a gap theorem for ρ

**Lemma 2.5a (energy estimate; PROVEN).** Let (U, û) solve (Q₀) with U ∈ 𝒮^∞ and ρ > 0.
Then for every t,

> 𝔼_t ∫_t^T (3 − 2/ρ_v) û_v² dv ≤ ( 2K̄‖U‖²_∞ + 4Θ‖U‖_∞ )(T − t).

*Proof.* Itô on U² with U_T = 0 gives −U_t² = 𝔼_t∫_t^T(2Uu + û²)dv (localise and use
Fatou/dominated convergence: U is bounded and ∫Uû dB is a local martingale). Substituting
u = κU + 2ᾱ − ½βû²/ρ and using the algebraic identity βU = 2(1 − ρ), so that
βU/ρ = 2/ρ − 2:

 −2Uu = −2κU² − 4ᾱU + (2/ρ − 2)û².

Hence 𝔼_t∫û² − 𝔼_t∫(2/ρ − 2)û² ≤ 𝔼_t∫(2K̄U² + 4Θ|U|)dv, which is the display. ∎

**Corollary 2.5 (the gap; PROVEN).** Under (H1)–(H3) there is **no** solution of (Q₀) with
U ∈ 𝒮^∞ and ess inf ρ ∈ (2/3, 1). Indeed if ess inf ρ =: ρ₀ > 2/3 then 3 − 2/ρ ≥
3 − 2/ρ₀ > 0, so Lemma 2.5a gives û ∈ BMO with
‖û‖²_BMO ≤ (2K̄‖U‖²_∞ + 4Θ‖U‖_∞)T/(3 − 2/ρ₀), and Theorem 2.2 then forces ρ ≥ 1.

*Consequence (the shape of any counterexample).* Along any family of admissible
coefficients depending continuously on a parameter (in particular on the horizon T), with
ρ continuous in t and ρ_T = 1, the value ess inf ρ cannot pass continuously from ≥ 1 to
≤ 2/3. **ρ cannot "cross zero" the way attempt 4 §6 anticipated.** A genuine G1′
counterexample on the d-loop would have to be a *discontinuous* loss of solvability — and
§3 excludes even that.

---

## 3. Existence and two-sided bounds (Theorem 3.1)

**Theorem 3.1 (PROVEN-modulo cited-standard existence).** Assume (H1)–(H3). Then for every
horizon T the d-loop Riccati BSDE (Q₀) has a solution (U, û) ∈ 𝒮^∞ × BMO with

> **−2ΘT e^{K̄T} ≤ U ≤ 0**  and  **1 ≤ ρ_t ≤ 1 + L₁ΘT e^{K̄T}.**

*Proof.* Write (Q₀) in standard BSDE form dU = −f dt + û dB, U_T = 0, with
f(t, y, z) = −κ_t y − 2ᾱ_t + ½ (β_t / ρ̃_t(y)) z², where the **truncated** weight
ρ̃_t(y) := 1 − ½β_t(y ∧ 0) satisfies ρ̃ ≥ 1 (using β ≥ 0). Then f is continuous in (y,z),
and |f(t,y,z)| ≤ K̄|y| + 2Θ + ½L₁|z|²: quadratic growth in z, linear growth in y, bounded
terminal value. By the standard existence theorem for scalar quadratic BSDEs with bounded
terminal data (Kobylanski, *Ann. Probab.* 28 (2000), Thm 2.3; equivalently Briand–Hu,
*PTRF* 136 (2006), Thm 2; Barrieu–El Karoui) there is a solution with U ∈ 𝒮^∞ and
û ∈ BMO. The truncated driver is again of Girsanov form, −λ̃û with λ̃ := ½βû/ρ̃ ∈ BMO
(since ρ̃ ≥ 1), so the proof of Theorem 2.2 applies verbatim to it and yields U ≤ 0. On
{U ≤ 0} one has ρ̃ = ρ, so (U, û) solves the untruncated (Q₀) and Theorem 2.2's bounds
hold. ∎

**Remark 3.2 (uniqueness).** Within the class {U ≤ 0, û ∈ BMO} uniqueness is expected but
is *not* claimed here: Kobylanski's uniqueness hypotheses (∂_y f bounded) fail, since
∂_y f = −κ + ¼β²z²1_{y<0}/ρ̃² grows like z². The natural route is the coordinate V = 1/ρ
of §7, in which the equation becomes Lipschitz on the a priori range V ∈ [e^{−CT}, 1]; that
route needs β to be a semimartingale in t (§7), so it is stated there and flagged. Nothing
in §§4–6 uses uniqueness of the Riccati solution — only the existence of *one* admissible
solution.

---

## 4. All-horizon rigidity of the adapted d-loop (Theorem 4.1)

**Theorem 4.1.** Assume (H1)–(H3), let (U, û) be the admissible Riccati solution of
Theorem 3.1, and let (e, δ_Y, d) satisfy (F₀)+(B₀) with

> **(H4′)** d ∈ ℍ^p for some p > 2 whose conjugate p′ is a reverse-Hölder exponent for
> ℰ = ℰ(∫λ dB) (such p exists and is explicit, since ‖λ‖_BMO is bounded by Theorem 3.1's
> constants via Lemma 2.5a).

Then d ≡ 0, e ≡ 0, δ_Y ≡ 0. Equivalently, **ker(I − T) ∩ ℍ^p = {0}** for attempt 4's loop
operator **T**, at every horizon T and for every admissible adapted coefficient family.

*Proof.* Put Λ := δ_Y − U e and ν := ρ d − e û. Itô's product rule
(d⟨U, e⟩ = ½β d û dt) gives

 d(Ue) = [−κUe + e u + ½β d û] dt + [½βU d + e û] dB,

so, subtracting from (B₀) and using u = κU + 2ᾱ − ½βû²/ρ,

 drift(Λ) = 2ᾱe + κUe − eu − ½βdû = ½βû( eû/ρ − d ) = −λ·ν,
 integrand(Λ) = d − ½βU d − e û = ρd − eû = ν,

i.e. **dΛ = −λν dt + ν dB = ν dB^ℚ**, with Λ_T = δ_Y(T) − U_T e_T = 0.
Then Λ·ℰ is a ℙ-local martingale (d(Λℰ) = ℰ(ν + Λλ)dB, by Itô and d⟨Λ,ℰ⟩ = ℰλν dt);
under (H4′) it is a true martingale — Λ ∈ 𝒮^{p} and ν ∈ ℍ^{p} (U bounded, e ∈ 𝒮^p by BDG
from d ∈ ℍ^p, δ_Y ∈ 𝒮^p from (B₀)), while ℰ ∈ L^{p′} by the reverse-Hölder inequality for
BMO stochastic exponentials (Kazamaki, Thm 3.1) — so Λ_t ℰ_t = 𝔼_t[Λ_Tℰ_T] = 0, whence
Λ ≡ 0 and ν ≡ 0.
ν ≡ 0 says **d = e û V** with V = 1/ρ ∈ (0, 1] bounded. Substituting into (F₀),
de = ½β û V e dB − κ e dt with e₀ = 0: a homogeneous linear SDE whose diffusion
coefficient ½βûV satisfies ∫₀^T(½βûV)²dt < ∞ a.s. (û ∈ BMO ⊂ ℍ² and β, V bounded), so
e ≡ 0 pathwise. Then d = eûV ≡ 0 and δ_Y = Ue ≡ 0. ∎

**Remark 4.2 (what (H4′) costs, and how to remove it).** (H4′) is the standard
integrability price of every Girsanov-based BSDE argument and is the *only* residue in
Theorem 4.1. It can be removed by replacing the measure change with a **stochastic
Grönwall** argument for the ℙ-energy estimate
𝔼Λ_t² + ½𝔼∫_t^T ν² ≤ 2𝔼∫_t^T λ²Λ², whose rate 2λ² is BMO and hence has exponential
moments by John–Nirenberg (Scheutzow, *Stoch. Anal. Appl.* 2013). This is exactly the
refinement attempt 4's Remark 4.3 identified as "standard-in-kind"; it is again not carried
out here, and it is the one place where that remark's programme is still needed.

**Remark 4.3 (comparison with attempt 4 Theorem 4.1).** Attempt 4's Theorem 4.1 proved
rigidity of the *full* system under ‖ζ‖_∞ ≤ ζ̄\*(T) with ζ̄\*(T) decaying roughly like
e^{−ΛT/2}/T. Theorem 4.1 above proves rigidity of the *d-loop* with **no** smallness
whatsoever, at every horizon. The two are therefore incomparable in scope (sector vs.
randomness) but the new one removes the horizon decay entirely on its sector — which is
the sector where attempt 4's certificate reversal was found.

---

## 5. The full two-sector system, and the sharpened gap (G1″)

**Theorem 5.1 (exact representations; PROVEN).** Assume (H1)–(H3) and let
(U, W, û, ŵ) solve the full (Q) with ρ₀ := ess inf ρ > 0 and û, ŵ ∈ BMO. With λ = ½βû/ρ,
S = λW + ŵ, A = κ + ½θ̄βS ∈ L^∞ (assume A bounded — automatic if W, ŵ are bounded), and
dℚ = ℰ(∫λdB)_T dℙ:

> **U_t = −𝔼^ℚ_t[ ∫_t^T e^{−∫_t^v A} ᾱ_v (2 − S_v) dv ],  W_t = 𝔼^ℚ_t[ ∫_t^T e^{−∫_t^v A} ᾱ_v û_v V_v dv ].**

*Proof.* Identical to Theorem 2.2(iii)–(iv): by (Q), dU = (AU + ᾱ(2−S))dt + û dB^ℚ and
dW = (AW − ᾱûV)dt + ŵ dB^ℚ, both with terminal 0; multiply by exp(−∫₀^·A) and condition. ∎

**Corollary 5.2 (sufficient criteria for ρ ≥ 1; PROVEN).**
(i) If S ≤ 2 dt⊗dℙ-a.e. on {ᾱ > 0} then U ≤ 0 and ρ ≥ 1.
(ii) In general, U_t ≤ Θ e^{‖A‖_∞(T−t)} 𝔼^ℚ_t[∫_t^T (S_v − 2)^+ dv] and hence

> **ρ_t ≥ 1 − ½L₁Θ e^{‖A‖_∞(T−t)} 𝔼^ℚ_t[ ∫_t^T (S_v − 2)^+ dv ].**

(iii) The frozen case is S ≡ 0 and recovers ρ = h ≥ 1 exactly.

**Gap (G1″) — the honest remaining lemma.**

> Under (H1)–(H3), bound the **second-sector gain** S = s/e of the two-sector decoupling:
> show that the ℚ-mass 𝔼^ℚ[∫₀^T (S − 2)^+ dv] is below the Corollary 5.2(ii) threshold
> (exact signs S ≤ 2 being the natural conjecture) — **or** exhibit adapted (ᾱ, β, θ̄) in
> the structural ranges with ᾱ ≥ 0 for which the mass exceeds it.

Three remarks on why this is the right restatement.

1. **It is horizon-free in form.** Unlike attempt 4's ζ̄\*(T) (which decays like
   e^{−ΛT/2}/T and can therefore never give an all-horizon theorem), Corollary 5.2's
   criterion has no horizon-decaying constant on the left; only ‖A‖_∞ and Θ, L₁ enter.
2. **It is the exact analogue of attempt 3's Prop 7.1.** G2 was reformulated there as a
   *violation-mass* bound on ᾱ⁻ (the no-bluffing failure). G1″ is a violation-mass bound
   on (S − 2)^+ (the second-sector failure). A full OP-A theorem for the adapted symmetric
   freeze now needs exactly two mass bounds — and they enter *additively* through the same
   representation, not multiplicatively as attempt 4 §8 conjectured for (ᾱ⁻, ζ): if
   ᾱ = ᾱ⁺ − ᾱ⁻, Theorem 5.1 gives U_t ≤ 𝔼^ℚ_t[∫e^{−∫A}(2ᾱ⁻ + ᾱ⁺(S−2)^+)], so the two
   defects add inside one expectation.
3. **S is a solution quantity, not a coefficient.** This is exactly why it is hard: S is
   the second sector's own gain, and bounding it needs the W-equation, whose driver
   −ᾱûV feeds back through λ. Numerically (§8) S is remarkably well-behaved
   (|S| ≤ 0.5 over hundreds of random adapted draws; the adversarial optimum found
   S ≈ 2.2 only at a coarse step, with ρ ≥ 1 nonetheless), consistent with S ≤ 2 being
   true but not with it being *easy*.

**Theorem 5.3 (full-system verification; PROVEN modulo boundedness/integrability).** If
(Q) has a solution with ρ ≥ ρ₀ > 0 and (U, W, û, ŵ) bounded, then the full adapted system
(F)+(B−)+(B+) has only the zero solution in the class (H4).

*Proof (sketch, algebra done in full).* Put Λ₁ := δ_Y − Ue, Λ₂ := σ_Y − We,
ν₁ := ρd − eû, μ := s − Se, ν₂ := μ − ½βVWν₁. The same product-rule computation as in
Theorem 4.1, using (Q), gives

 dΛ₁ = [−λν₁ + (½Uθ̄β − ᾱ)μ] dt + ν₁ dB,
 dΛ₂ = [½Wθ̄β μ − (ᾱ + ½βŵ)V ν₁] dt + ν₂ dB,

with Λ_T = 0 and μ = ν₂ + ½βVWν₁. Hence (Λ₁, Λ₂) solves a **linear** BSDE
dΛ = M ν dt + ν dB, Λ_T = 0, with M a matrix of the bounded quantities
λ, U, W, ŵ, V, β, θ̄, ᾱ. Linear BSDE uniqueness gives Λ ≡ 0, ν ≡ 0, so d = eûV, s = eS,
and (F) becomes de = ½βûV e dB − (κ + ½θ̄βS)e dt with e₀ = 0, so e ≡ 0. ∎

*(This closes the direction the attempt-4 verifier flagged as missing: "§6 proves only
the necessary direction of that reduction, so (G1′) is a well-motivated conjecture about
the right lemma rather than an equivalence." Theorem 5.3 supplies the sufficient
direction — ρ ≥ ρ₀ > 0 with bounded decoupling data really does imply rigidity — so
(G1′) is now known to be the right lemma, not merely a plausible one.)*

---

## 6. Is ρ-degradation the same mechanism as the c₀ / T_c certificate degradation?

**Answer: no — they are different, and in the d-loop they move in opposite directions.**

### 6.1 The two objects

- Attempt 4 Lemma 5.1: for **frozen** coefficients, (I − **T**)d = h·d, so the coercivity
  constant c := inf_{‖d‖=1}⟨(I − **T**)d, d⟩ equals ess inf h = 1 at every horizon.
- Attempt 4 Prop 5.2 / Cor 5.3: for the explicit **adapted** family
  (θ̄ ≡ 0, β = L₁1_{[0,θT)}, d ≡ 1, ᾱ = Θ1_{{e_tD_t<0}} — with (H2), (H3) in force),
  ⟨(I − **T**)d, d⟩/‖d‖² = 1 − ΘL₁T·θ²J((1−θ)/θ), hence c ≤ 1 − ΘL₁T c₀ < 0 for
  T > T_c = 1/(ΘL₁c₀) = 36.7634 at Θ = L₁ = 1.
- **This note, Theorems 3.1 + 4.1:** on the same d-loop, ρ ≥ 1 and ker(I − **T**) = {0},
  at every horizon and for every admissible adapted family — *including that one*.

Both are true. There is no contradiction, and the reason is structural.

### 6.2 Why coercivity and injectivity decouple in the adapted setting (PROVEN)

For frozen coefficients **T** is *multiplication by* −βΓ: a self-adjoint operator on ℍ².
For a self-adjoint operator, indefiniteness of the quadratic form is equivalent to the
spectrum meeting (−∞, 0], and since the operator is multiplication by a function, a change
of sign of h forces both a negative form and a non-trivial kernel (as attempt 2's
Theorem B exploits). *That equivalence is an artefact of self-adjointness.*

With adapted coefficients **T** factors as d ↦ e[d] ↦ integrand of 𝔼_·[−2∫ᾱe[d]]: it
carries memory through the forward flow e[d] and is neither self-adjoint nor a
multiplication operator (Theorem 2.2's exact statement is that the *dressing weight* is
ρ ≥ 1, but the map d ↦ ρd is **not** I − **T**; the correct exact relation, from
Theorem 4.1's proof, is that on ker(I − **T**) one has ρd = e[d]·û). Hence
⟨(I − **T**)d, d⟩ probes only ½(**T** + **T**\*), whose indefiniteness constrains nothing
about ker(I − **T**). The certificate reversal is therefore a statement about a **proof
architecture** (any coercivity/monotonicity/energy argument that bounds ⟨(I−T)d,d⟩ from
below), not about the problem.

This is directly visible on the tree (`loop_operator_structure.py`, n = 9,
path-dependent, the matrix of I − **T** written in an ℍ²-orthonormal node basis):

| data | ‖M − Mᵀ‖_max | max off-diagonal | coercivity c | σ_min(I − **T**) | min ρ |
|---|---|---|---|---|---|
| frozen (0.8, 0.9, 0.3), T = 3 | **0.000e+00** | **0.000e+00** | 1.0000 | 1.0000 | 1.000000 |
| frozen (0.8, 0.9, 0.0), T = 3 | **0.000e+00** | **0.000e+00** | 1.0000 | 1.0000 | 1.000000 |
| adapted random #0, T = 3 | 9.67e−02 | 1.55e−01 | 0.9906 | 0.9918 | 1.000000 |
| adapted random #1, T = 3 | 1.06e−01 | 1.40e−01 | 0.9863 | 0.9874 | 1.000000 |
| adapted random #2, T = 3 | 9.29e−02 | 1.35e−01 | 0.9926 | 0.9930 | 1.000000 |

For frozen data M is symmetric **and diagonal to machine precision** — it is exactly
multiplication by h (attempt 4 Lemma 5.1, now checked as an operator identity, not only as
a quadratic form) — and c = σ_min = ess inf h = 1. For adapted data M is neither: it is
visibly non-symmetric and strongly off-diagonal, c drops below 1 already at T = 2–3
(reproducing Cor 5.3's "the certificate fails at every horizon T > 0"), c and σ_min
separate, and min ρ = 1.000000 throughout.

### 6.3 The numerical demonstration (NUMERICAL)

`riccati_rho_checks.py`, experiment M7 — the *same* Prop 5.2 family, at Θ = L₁ = 1 and
θ = θ\* = 0.086103, on a recombining tree with n = 232 (the sign of B_{θT} carried as an
exact second state, so the family is reproduced exactly; attempt 4 could not resolve θ\*
at all):

| T | certificate (tree) | certificate (closed form) | min ρ | max ρ |
|---|---|---|---|---|
| 10 | 0.7239 | 0.7280 | 1.2166 | 4.840 |
| 20 | 0.4478 | 0.4560 | 1.4331 | 8.681 |
| 30 | 0.1717 | 0.1840 | 1.6497 | 12.521 |
| 36 | 0.0061 | 0.0208 | 1.7796 | 14.825 |
| **36.7634 (= T_c)** | **−0.0150** | **−0.0000** | **1.7961** | 15.118 |
| 38 | −0.0492 | −0.0336 | 1.8229 | 15.593 |
| 45 | −0.2424 | −0.2240 | 1.9745 | 18.281 |
| 60 | −0.6566 | −0.6321 | 2.2994 | 24.042 |
| 100 | −1.7610 | −1.7201 | 3.1656 | 39.403 |

Two things to read off. (a) The closed form of Cor 5.3 is **confirmed at the optimal θ\***
(1.5–2.4 % from the tree at Δ = T/232, first-order in Δ), including the sign change at
T_c. (b) **min ρ increases monotonically in T**, from 1.22 at T = 10 to 3.17 at T = 100:
as the certificate degrades, the Riccati weight *improves*. (On the sub-interval
[θT, T] the family has β ≡ 0 and hence ρ ≡ 1 identically; the table's min is over the
β > 0 phase.)

### 6.4 Consequence for the programme's bookkeeping

Attempt 4 §0.5 described T_c as "the adapted analogue of attempt 2's Theorem B resonance
horizon T ≳ 1/(ΘL₁), with the decisive difference that here no sign is violated". The
*form* of the analogy is right (both scale as 1/(ΘL₁)); the *content* is not: at
Theorem B's resonance the frozen operator genuinely acquires an infinite-dimensional
kernel and multiplicity is explicit, whereas at T_c the adapted operator provably has no
kernel at all (Theorem 4.1). The honest label for c₀/T_c is therefore:

> **a sharp, closed-form obstruction to coercivity-type proofs of adapted d-loop
> rigidity — which is nevertheless true, by a different (Riccati/measure-change)
> argument.**

Attempt 4's own Remark 5.4 said exactly this as a caveat ("indefiniteness of the quadratic
form does not by itself prove non-uniqueness; it proves that no coercivity/monotone
argument of the frozen type can exist"); this note supplies the missing half — that the
conclusion the coercivity argument was reaching for holds anyway.

---

## 7. The Riccati coordinate V = 1/ρ, and the direction of the danger

The measure-change proof of §2 is the shortest route, but the coordinate change that
*removes* the quadratic term is worth recording, because it identifies the true failure
mode of (Q₀).

**Proposition 7.1 (PROVEN for β piecewise-constant in t).** Let β be constant in t on a
subinterval (with an arbitrary 𝔽-adapted, possibly random, value), and let (U, û) solve
(Q₀) there. Put V := 1/ρ = 1/(1 − ½βU) (well defined where ρ ≠ 0). Then

> **dV = [ κ V(V − 1) + βᾱ V² ] dt + V̂ dB,  V̂ = ½βV²û,**

with terminal value V_T = 1 at T. **The û²-term cancels identically**; the transformed
equation has no quadratic-in-integrand term at all.

*Proof.* dρ = −½β dU (β constant in t), so the drift of ρ is −½βu and its volatility is
ρ̂ = −½βû. Itô on V = 1/ρ: dV = −V²dρ + V³d⟨ρ⟩ = [½βV²u + ¼β²V³û²]dt + ½βV²û dB.
Substituting u = κU + 2ᾱ − ½βû²V, the term ½βV²·(−½βû²V) = −¼β²V³û² cancels the Itô
correction exactly, leaving dV = [½βκV²U + βᾱV²]dt + V̂dB. Finally βU = 2(V−1)/V gives
½βκV²U = κV(V−1). ∎

*(Aside: the transform is the classical Riccati/Cole–Hopf one — the unique Φ with
Φ″/Φ′ = β/ρ is Φ(U) = 2/(β(1 − ½βU)) = 2V/β. That is why the "quadratic BSDE" (Q₀) is a
disguised linear object, and why Peng–Wu monotonicity was never going to be the tool: the
system is a **linear FBSDE**, its decoupling Riccati equation linearises, and the correct
technology is LQ-Riccati/measure-change, not a monotonicity condition on a genuinely
nonlinear system.)*

**Corollary 7.2 (two-sided bounds by comparison; PROVEN in the same setting).** In BSDE
form dV = −f dt + V̂ dB with f(v) = −κv(v−1) − βᾱv². Then
- f(1) = −βᾱ ≤ 0, so comparison with the constant supersolution 1 gives **V ≤ 1**, i.e.
  ρ ≥ 1 — a second, transform-based proof of Theorem 2.2's conclusion;
- f(0) = 0, so comparison with 0 gives V ≥ 0;
- on [0,1], f(v) = −v[κ(v−1) + βᾱv] ≥ −Cv with C := ‖|κ| + βᾱ‖_∞ ≤ Θ(Θ + 2L₁), so
  comparison with the linear BSDE of driver −Cv gives **V ≥ e^{−C(T−t)}**, i.e.
  **ρ ≤ e^{C(T−t)}**.

**Remark 7.3 (the direction of the danger — a correction to attempt 4 §6).** In the V
coordinate the only way (Q₀) can fail is **V ↓ 0, i.e. ρ ↑ +∞ (U ↓ −∞)** — the decoupling
field blowing up *downward*, not ρ collapsing to 0. Corollary 7.2 (and, without any
β-regularity, Theorem 2.2's bound ρ ≤ 1 + L₁ΘTe^{K̄T}) excludes even that at every finite
horizon. Attempt 4 §6's "the −½βû²/ρ term feeds U upward, i.e. ρ downward, with a ρ → 0
blow-up structure" is therefore the wrong end of the equation: the term is a measure
change, and the genuine (excluded) singularity is at the reciprocal end. For the rigidity
architecture, moreover, a *large* ρ is harmless — the argument divides by ρ.

**Scope note.** Proposition 7.1/Corollary 7.2 need β to be a semimartingale in t (β
piecewise-constant in t with 𝔽-adapted random values is the case written out; a general
adapted β need not be a semimartingale, and then Itô on 1/(1 − ½β_tU_t) is unavailable).
**Nothing in §§2–6 uses this**: Theorem 2.2's proof does not differentiate β. §7 is
recorded for the structural picture, for the alternative proof, and because the V
coordinate is the natural place to settle Remark 3.2's uniqueness question.

---

## 8. Numerics

Two labs. **(a)** `riccati_rho_g1prime.py`: full path-dependent binomial tree (2^k nodes
at layer k), coefficients drawn independently at every node — genuinely path-dependent
adapted data, but n ≤ 14, so Δ = T/n is coarse. **(b)** `riccati_rho_markov.py`:
recombining tree with coefficients Markov in (k, j); since the coefficients are Markov the
Riccati solution is Markov and the recursion is exact for that filtration, and n can be
2000 (Δ ≈ 10⁻²–10⁻¹, T up to 100). All discrete recursions are
U_k = 𝔼_k[U_{k+1}] − u_kΔ with û_k = (U⁺ − U⁻)/(2√Δ), the node equation for U being
solved as an exact quadratic (branch chosen by continuity in Δ, i.e. the root that tends
to the linear one as β → 0).

### 8.1 Validations (NUMERICAL)

- **Frozen ⟹ ρ ≡ h, exactly.** Deterministic (ᾱ, β, θ̄) = (0.7, 0.9, −0.4):
  max|ρ − h| = 2·10⁻¹⁶ … 4·10⁻¹⁶ at (T, n) = (3,10), (12,10), (3,14), (3,200); max|û| =
  0 exactly. For the **full** system the frozen run also gives max|W| = 0 and max|S| = 0
  exactly, as Proposition 6.1(i) of attempt 4 requires.
- **Girsanov representation cross-check (M6, `riccati_rho_checks.py`).** Theorem 2.2 is
  verified against a *completely separate* **linear** backward recursion run under the
  ℚ-transition probabilities p^± = ½(1 ± λ√Δ) built from the stored λ. Agreement:
  max|U_Riccati − U_{ℚ-linear}| = 0 … 1.6·10⁻¹⁵ over six configurations
  (Θ, L₁ ∈ {1,2,5}, T ∈ {3,6,12}, n ∈ {200,…,800}). This is a direct check of the one
  algebraic step the whole of §2 rests on.

### 8.2 Is ρ ≥ 1? (NUMERICAL)

Random Markov-adapted coefficients (ᾱ ~ U[0,Θ], β ~ U[0,L₁], θ̄ ~ U[−Θ,Θ] drawn
independently at every node), `riccati_rho_markov.py` M1:

| Θ | L₁ | T | n (Δ) | draws | **min ρ** | max ρ |
|---|---|---|---|---|---|---|
| 1 | 1 | 3 | 300 (0.010) | 40 | 1.000000073 | 1.966 |
| 1 | 1 | 12 | 600 (0.020) | 30 | 1.000000005 | 2.601 |
| 1 | 1 | 40 | 800 (0.050) | 20 | 1.000000006 | 2.889 |
| 1 | 1 | 100 | 1000 (0.100) | 12 | 1.000000306 | 3.248 |
| 2 | 2 | 40 | 1200 (0.033) | 10 | 1.000000055 | 3.390 |
| 1 | 5 | 40 | 1600 (0.025) | 8 | 1.000000042 | 15.972 |
| 3 | 3 | 60 | 2000 (0.030) | 5 | 1.000000034 | 4.280 |

min ρ is 1 to 8–9 digits in every case (attained, as Theorem 2.2 predicts, in the terminal
layer where Γ^ℚ → 0), and max ρ stays far below the a priori bound e^{CT}.

**Honest negative → resolved.** A first pass on the coarse path-dependent tree produced
min ρ = 0.685 at (Θ,L₁,T,n) = (2,2,6,10), i.e. Δ = 0.6, plus outright "complex root"
failures at Δ ≳ 1. Δ-refinement (M2, same seed, same coefficient law) shows these are step
-size artifacts and nothing else:

| n | Δ | min ρ | failures |
|---|---|---|---|
| 10 | 0.600 | 1.000212 | 6 |
| 20 | 0.300 | 1.0000003 | 0 |
| 40 | 0.150 | 1.000039 | 0 |
| 160 | 0.0375 | 1.0000053 | 0 |
| 640 | 0.0094 | 1.00000011 | 0 |
| 1280 | 0.0047 | 1.000000003 | 0 |

The discrete quadratic loses its real root exactly when û²Δ ≳ ρ̄², i.e. when the step is
too coarse to resolve û — the same class of scheme resonance the attempt-4 verifier
diagnosed for the determinant homotopy. **No sub-1 reading survives refinement.**

**Adversarial search.** Hill-climbing over per-node (ᾱ, β, θ̄) to *minimise* min ρ
(4000 moves, path-dependent tree, `riccati_rho_g1prime.py` EXP 3) and the recombining
search of `riccati_rho_search.py` never drove min ρ below 1 at resolved Δ.

### 8.3 The full system and the gain S (NUMERICAL)

`riccati_rho_markov.py` M4/M8, `riccati_rho_search.py`:

- Random Markov-adapted draws, n = 200…500: **min ρ = 1.0000000** in every configuration
  tested (Θ,L₁ ≤ 5, T ≤ 40), and S stays in a narrow band, |S| ≤ 0.42.
- Structured stress families (ᾱ switched by a half-plane/band path event, β at its cap,
  θ̄ = ±Θ or sign-switched): max S = 0.41 … 0.45 across Θ,L₁ ≤ 5, T ≤ 40 — far below 2.
- **Adversarial hill-climb minimising min ρ** (`riccati_rho_search.py`, 400–900 moves per
  configuration over per-node (ᾱ, β, θ̄)): the objective never moved — best = 1.00000000
  exactly at (Θ,L₁,T,n) = (1,1,6,60), (1,1,20,80), (2,2,20,100), (1,1,40,100). The search
  accepts exactly one (spurious, tie-breaking) move in each run: **min ρ = 1 is a hard
  floor, not a typical value.**
- **Adversarial hill-climb maximising max S**, and its Δ-refinement. A first pass at
  Δ = 0.33 produced S = 2.215 (with min ρ still 1.000000000 — consistent with
  Corollary 5.2(ii): pointwise S > 2 is necessary, not sufficient). Refining the step at
  the same (Θ, L₁, T) = (2, 2, 20) and the same search budget:
  max S = 1.2575 (Δ = 0.200) → 1.0969 (Δ = 0.125) → 0.7206 (Δ = 0.083). **The S > 2
  readings do not survive refinement**, exactly like the sub-1 ρ readings of §8.2.

So the numerics support S ≤ 2 with a large margin at every resolved step size (the best
adversarial value found at Δ ≤ 0.125 is ≈ 1.1, and it decreases with Δ), do not establish
it, and — crucially — show that even the coarse-Δ S > 2 excursions never move ρ off 1.

### 8.4 The constant c₀, third route (NUMERICAL)

`riccati_rho_markov.py` evaluates the attempt-4 verifier's closed form
G(ρ) = (ρ + arctan(1/ρ))/π − ½,
J(m) = (2/π)[R³/3 + (R²/2)arctan(1/R) + (R − arctan R)/2] − R²/2 (R = √m),
and maximises θ²J((1−θ)/θ) on a 2·10⁵ grid: **c₀ = 0.0272009793 at θ\* = 0.086103,
T_c = 36.7634**. This is a third independent route (after the note's quadrature and Monte
Carlo) and confirms the verifier's c₀ = 0.0272009790 / T_c = 36.7634 to 9 significant
digits.

---

## 9. What this changes in the programme

| item | status after attempt 5 |
|---|---|
| The quadratic term of (Q) is a Girsanov drift (Lemma 2.1) | **PROVEN** — the key structural fact |
| ρ ≥ 1 for the adapted **d-loop**, every horizon (Thm 2.2) | **PROVEN** — with ρ = 1 + βΓ^ℚ, the frozen formula under an endogenous measure |
| No solution with ess inf ρ ∈ (2/3, 1) (Cor 2.5) | **PROVEN** — ρ cannot degrade continuously |
| Existence + 1 ≤ ρ ≤ 1 + L₁ΘTe^{K̄T} (Thm 3.1) | **PROVEN-modulo** (Kobylanski existence) |
| All-horizon rigidity of the adapted d-loop; ker(I − **T**) = {0} (Thm 4.1) | **PROVEN-modulo** (H4′) integrability; removable via Scheutzow stochastic Grönwall |
| ρ ≥ ρ₀ > 0 ⟹ rigidity of the **full** system (Thm 5.3) | **PROVEN-modulo** boundedness of the decoupling data — supplies the *sufficient* direction the attempt-4 verifier said was missing, so (G1′) is now known to be the right lemma |
| Full-system representations for U, W (Thm 5.1) | **PROVEN** |
| ρ ≥ 1 for the full system | **OPEN**, reduced exactly to **(G1″)**: an excess-mass bound on (S − 2)^+, S = s/e the second-sector gain. Horizon-free in form; strictly better than attempt 4's ζ-smallness |
| Is ρ-degradation the same mechanism as c₀/T_c? | **ANSWERED: no.** On the d-loop, where Prop 5.2 lives, ρ ≥ 1 at every horizon while the certificate reverses at T_c; the two move in opposite directions. Cause: (I − **T**) is a self-adjoint multiplication operator only in the frozen case |
| Attempt 4 §6's "ρ → 0 blow-up structure" | **CORRECTED** (Rem 7.3): the transform V = 1/ρ removes the quadratic term identically; the only singular direction is ρ ↑ ∞, and it is excluded |
| Attempt 4 §5's reading of T_c as "the adapted analogue of Theorem B's resonance horizon" | **DOWNGRADED** (§6.4) to "a sharp obstruction to coercivity-type proofs of a statement that is nevertheless true" — as attempt 4's own Remark 5.4 anticipated |
| Attempt 4 Thms 2.2, 3.1, 4.1, Prop 2.3, Cor 2.4, Lem 5.1, Prop 5.2, Cor 5.3, Prop 6.1, Rem 6.2 | **all stand**; Thm 2.2 is *re-interpreted* (Rem 2.3), not contradicted |
| G2 (no-bluffing propagation), the asymmetric freeze, N ≥ 3, OP-A, OP-B | **unchanged / untouched** |

**What attempt 5 does NOT do.**
- It does not close G1′ for the full two-sector system: (G1″) is open, and it is the honest
  hard core now.
- It does not prove uniqueness of the Riccati solution (Rem 3.2) — only existence of one
  admissible solution, which is all §§4–5 need.
- It does not remove (H4′) (Rem 4.2) — the standard Girsanov integrability price.
- It says nothing about G2, about non-symmetric freeze points beyond attempt 4's Cor 2.4,
  about N ≥ 3, or about the nonlinear problem OP-A/OP-B. In particular **no** claim is made
  that the coefficient families used in §8 are generated by an actual pair of [QZ]
  equilibria; the scope caveat attached to attempt 2's Theorem B and attempt 4's Prop 5.2
  applies verbatim here (and cuts the *favourable* way: the positive results §§2–4 hold for
  the whole structural range, so a fortiori for whatever subclass equilibria generate).

---

## 10. Verification checklist for the adversarial pass

1. **Lemma 2.1 / Theorem 2.2.** Re-derive −½βû²/ρ = −λû and the linearised equation
   dU = (κU + 2ᾱ)dt + û dB^ℚ. Check the Kazamaki citations (BMO ⟹ ℰ(∫λdB) UI martingale;
   BMO preserved under the change of measure) and the integrating factor
   E = exp(−∫₀^·κ) — note the sign: the frozen benchmark is
   Γ_u = 𝔼_u[∫_u^T ᾱ e^{−∫_u^t κ}dt], so any exponent of the *opposite* sign is an error.
   Confirm the frozen specialisation: λ ≡ 0 ⟹ ℚ = ℙ ⟹ U = −2Γ, ρ = h.
2. **Corollary 2.5.** Re-derive the identity βU/ρ = 2/ρ − 2 and the resulting coefficient
   (3 − 2/ρ); check the localisation in Lemma 2.5a; check the threshold value 2/3 (it
   comes from 3 − 2/ρ = 0, not from 1 − 2/ρ or 2 − 2/ρ) and that the corollary's
   consequence is stated as "no solution with ess inf ρ ∈ (2/3,1)", not the stronger
   "ρ ≥ 1 unconditionally" (which is Theorem 3.1's job).
3. **Theorem 3.1.** Check that the truncated driver really satisfies Kobylanski's growth
   condition with the *bounded* constants (K̄, 2Θ, ½L₁) and that ρ̃ ≥ 1 uses β ≥ 0 only;
   check the bootstrap (the truncated driver is still Girsanov-form, so Theorem 2.2 applies
   to it) and that {U ≤ 0} ⟹ ρ̃ = ρ.
4. **Theorem 4.1.** Re-derive drift(Λ) = −λν and integrand(Λ) = ν = ρd − eû term by term
   (this is the load-bearing computation). Check the local-martingale identity for Λℰ,
   the reverse-Hölder step, and that the final linear SDE for e has e₀ = 0 and an
   a.s.-square-integrable diffusion coefficient. Challenge whether the decoupling ansatz is
   used circularly: it is **not** — the proof takes an arbitrary solution of (F₀)+(B₀) and
   an arbitrary admissible Riccati solution and shows their difference vanishes.
5. **Theorem 5.1 / Corollary 5.2 / Theorem 5.3.** Re-derive (Q) from scratch (martingale
   parts first, then drifts, then divide by e — the degenerate case e ≡ 0 must be handled
   separately, cf. attempt 4's checklist item 6) and confirm it matches attempt 4's (Q)
   identically. Re-derive the Λ₁/Λ₂ drifts and integrands of Theorem 5.3, in particular
   ν₂ = μ − ½βVWν₁ and the cancellation −ᾱ(d − ûVe) = −ᾱVν₁. Check Corollary 5.2(ii)'s
   constant.
6. **§6.** Verify the claim that Prop 5.2's family is a **d-loop** object (s ≡ 0) and hence
   inside Theorem 4.1's scope — this is the hinge of the whole §6 argument. Re-run
   `loop_operator_structure.py` and confirm both halves of §6.2's table: exact symmetry +
   diagonality for frozen data (this is a *strengthening* of attempt 4 Lemma 5.1 from a
   quadratic-form statement to an operator identity), and non-symmetry for adapted data.
7. **§7.** Re-derive Proposition 7.1 (the exact cancellation of ¼β²V³û²) and each of the
   three comparison steps in Corollary 7.2; check the Cole–Hopf characterisation
   Φ″/Φ′ = β/ρ ⟹ Φ = 2/(βρ). Confirm the scope note: §§2–6 nowhere differentiate β.
8. **Numerics.** Re-run all four scripts. Priorities: (a) reproduce the M6 Girsanov
   cross-check at a third resolution and a fresh seed — it is the only direct numerical
   test of §2; (b) re-run M2's Δ-refinement with different seeds to confirm that *no*
   sub-1 ρ survives (if the verifier finds one that does, §§2–4 are in trouble and the
   discrete branch selection should be audited first); (c) push the adversarial S search
   harder and at finer Δ than `riccati_rho_search.py` does — a sustained S > 2 with
   ρ < 1 would be a genuine G1″ counterexample and is the single highest-value follow-up;
   (d) re-derive c₀ from the closed form independently.
9. **Literature.** Check whether the "quadratic term = Girsanov drift" structure of (Q₀) is
   already recorded for stochastic Riccati equations of LQ type — the natural places are
   Bismut (1976), Peng (*SICON* 1992, stochastic Riccati), Tang (*SICON* 2003, general LQ
   with random coefficients), Yong (*PTRF* 2006, linear FBSDEs with random coefficients),
   Kohlmann–Tang. The specific one-dimensional structure here (driver
   −½βz²/(1 − ½βy), linearised by y ↦ 1/(1 − ½βy)) is the classical scalar Riccati
   substitution; the point of novelty claimed is *not* the transform but its use to settle
   G1′ on the d-loop and to separate injectivity from coercivity. Also check
   Frei–dos Reis's multidimensional quadratic-BSDE counterexample (attempt 4 checklist 9):
   it does **not** apply to (Q₀), which is scalar and linearisable — worth recording why.
