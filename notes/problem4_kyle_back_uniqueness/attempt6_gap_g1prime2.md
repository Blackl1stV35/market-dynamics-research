# Problem 4, Attempt 6 — Gap G1″: the excess-mass bound on the second-sector gain S

**Date:** 2026-08-05. **Status:** attempt (pre-verification). Labels PROVEN /
PROVEN-modulo (cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as
in attempts 1–5. Code (all new this round, in `research/problem4_kyle_back/`):
`g1pp_twomeasure.py` (independent replay of the Riccati field by two **linear** sweeps
under the exogenous tilted measures → `g1pp_twomeasure_out.txt`),
`g1pp_smooth_S.py` (smooth-in-space Markov coefficient lab; frozen validation, the
small-τ law, the diffusive resonance scan → `g1pp_smooth_out.txt`),
`g1pp_Smax_blowup.py` (how large S gets on Markov families; horizon blow-up probe →
`g1pp_smax_out.txt`), `g1pp_pathdep_S.py` (the path-dependent family that breaks S ≤ 2,
plus its Markov control → `g1pp_pathdep_out.txt`), `g1pp_cosh_mc.py` (Monte-Carlo test of
the cosh/sinh representation, sharing no code with either sweep → `g1pp_cosh_out.txt`),
`g1pp_S5_refine.py` (Δ-refinement of the two readings that needed resolving →
`g1pp_refine_out.txt`), `g1pp_blowup.py` (the horizon blow-up of the full-system field and
its two controls → `g1pp_blowup_out.txt`).

**Task (G1″, as left by attempt 5 §5 and its adversarial verification).** Attempt 5
proved ρ ≥ 1 unconditionally on the antisymmetric **d-loop**, and for the **full**
two-sector system produced the representation (Thm 5.1 / Cor 5.2)

> U_t = −𝔼^ℚ_t[∫_t^T e^{−∫A} ᾱ(2 − S) dv],  ρ_t ≥ 1 − ½L₁Θe^{‖A‖T}𝔼^ℚ_t[∫_t^T (S−2)^+ dv],

with S = s/e the *second-sector gain*, reducing full-system rigidity to an **excess-mass
bound on (S − 2)^+** — the structural analogue, one level up, of attempt 3 Prop 7.1's
violation-mass reformulation of G2. The task: prove the bound, refute it, or sharpen
what controls S.

---

## 0. Summary of results

**Direction pursued.** Neither of the two directions the task named. Before trying to
bound 𝔼^ℚ[∫(S−2)^+] I asked what the threshold *means*, and the answer

> S − 2 = ŝ/e  with  ŝ := s − 2e = ΔẐ¹ + ΔẐ²,  so  S ≤ 2 ⟺ ŝ·e ≤ 0,

says the criterion is an **alignment condition between the symmetric effective-signal
difference and the state difference** — i.e. a statement about the *per-type* variables
(ΔY^i, ΔZ^i), not about the symmetric/antisymmetric sectors. Undoing the
symmetric/antisymmetric split turns out to dissolve the problem: in the per-type
variables each backward equation is **individually linear in its own integrand with the
exogenous bounded coefficient ∓ᾱ**, hence individually removable by a Girsanov change of
measure whose kernel is a *coefficient of the model*, not a functional of the solution.
The only thing that couples the two equations is the single forward scalar e — and the
decoupling field, wherever it exists, makes e a stochastic exponential, hence
**sign-preserving**. Two exogenous measure changes plus one sign fact replace the entire
excess-mass programme.

1. **(Lemma 2.1 — per-type Girsanov, exogenous kernels; PROVEN, §2.2)** In
   ΔY^{1,2} = ½(σ_Y ± δ_Y), ΔZ^{1,2} = ½(s ± d) the backward pair (B±) is
   > dΔY^i = −α^i(ΔZ^i − e)dt + ΔZ^i dB, ΔY^i_T = 0,  α¹ = ᾱ, α² = −ᾱ,

   so with dℚ_i := ℰ(∫α^i dB)_T dℙ (kernel **bounded by Θ**, Novikov trivial),
   > **ΔY^i_t = −𝔼^{ℚ_i}_t[∫_t^T α^i_v e_v dv].**

   This holds for *every* ℍ²-solution of the linear system — no field, no BMO, no
   reverse-Hölder hypothesis, no (H4′).

2. **(Lemma 2.2 — the decoupled forward flow is sign-preserving; PROVEN, §2.3)** Any
   solution (U, W, û, ŵ) of the full Riccati system (Q) with ess inf ρ > 0 *generates*
   a solution of (F)+(B±): with D := ûV, S := λW + ŵ, A := κ + ½θ̄βS, the SDE
   de = e(½βD dB − A dv), e_t = x has e_v = x·ℰ(∫½βDdB)_v e^{−∫A} , so
   **sign(e_v) ≡ sign(x)**, and (e, Ue, We, De, Se) solves (F)+(B−)+(B+) exactly (all
   five matchings — (F), and the drift and integrand of each of (B−), (B+) — verified
   term by term; the one non-obvious step is ½βDU + û = ûV = D).

3. **(Theorem 2.3 — the main result: ρ ≥ 1 for the FULL system, every horizon; PROVEN,
   §2.4)** Under (H1)–(H3), for any solution of (Q) with bounded (U, W), ess inf ρ > 0
   and the flow-integrability (H5)–(H6):
   > **U_t = −(G¹_t + G²_t) ≤ 0,  W_t = G²_t − G¹_t,  G^i_t := 𝔼^{ℚ_i}_t[∫_t^T ᾱ_v Φ^t_v dv] ≥ 0,**

   where Φ^t_v := e^{t,1}_v > 0 is the decoupled forward flow. Hence
   **ρ = 1 − ½βU ≥ 1 at every horizon**, and as a by-product the new a priori bound
   **|W| ≤ |U| = 2(ρ−1)/β**. Equivalently, in one ℙ-expectation with no measure change,
   > **U_t = −2𝔼_t[∫_t^T ᾱ_v Φ^t_v e^{−½∫_t^vᾱ²dr} cosh(∫_t^v ᾱ_r dB_r) dv],**
   > **W_t = −2𝔼_t[∫_t^T ᾱ_v Φ^t_v e^{−½∫_t^vᾱ²dr} sinh(∫_t^v ᾱ_r dB_r) dv].**

   **(G1″) is therefore not proved — it is dissolved.** No bound on 𝔼^ℚ[∫(S−2)^+] is
   needed, because Corollary 5.2(ii) of attempt 5 is a strictly lossy sufficient
   criterion for a conclusion that holds outright.

4. **(Corollary 2.5 — a gap theorem for the full system; PROVEN, §2.5)** No admissible
   full-system Riccati solution has ess inf ρ ∈ (0, 1): the whole interval is empty.
   This strictly strengthens attempt 5's Corollary 2.5 (which emptied (2/3,1) on the
   d-loop only) and, exactly as there, means **ρ cannot degrade continuously; the only
   remaining failure mode of the architecture is loss of existence.**

5. **(Corollary 2.6 — ONE mass condition, not two; PROVEN, §2.6)** Dropping (H3) and
   writing ᾱ = ᾱ⁺ − ᾱ⁻, the same representation gives
   > ρ_t ≥ 1 − ½L₁(𝔼^{ℚ_1}_t[∫ᾱ⁻Φ] + 𝔼^{ℚ_2}_t[∫ᾱ⁻Φ]),

   i.e. **the adapted full system carries exactly the same single violation-mass
   condition as the frozen system (attempt 3 Prop 7.1), with the deterministic weight
   e^{−∫κ} replaced by the flow Φ.** Attempt 5 §5's "a full OP-A theorem now needs
   exactly two mass bounds, entering additively" is **CORRECTED**: there is one.

6. **(§3 — S ≤ 2 is a Markov theorem and is FALSE in general; PROVEN + REFUTED +
   NUMERICAL)** Three results, all new.
   - **(Prop 3.1)** In the Markov case û = U_x, ŵ = W_x and the small-τ expansion of (Q)
     gives, with no dependence on β or θ̄ at leading order,
     **S = −½ ∂²_x(ᾱ²)·τ² + O(τ³)** — S is driven by the *spatial curvature of ᾱ²*, which
     the heat semigroup destroys. Attempt 5's laboratories drew coefficients iid at every
     node (spatial white noise, correlation length = Δ), exactly the regime where this
     vanishes; that is why they reported |S| ≤ 0.45. On the **diffusive** scale ℓ ~ √T
     there is a clean resonance, peaked at k²T/2 ≈ 1 as the single-mode calculation of
     §3.3 predicts, which lifts S to **1.97** at resolved Δ over single-mode families
     (attempt 5's best resolved value was 0.72) and, with a multi-mode adversarial profile,
     past 2 (§3.6).
   - **(Prop 3.2 — why: S ≤ 2 is exactly flow monotonicity)** On the slice β ≡ θ̄ ≡ 0
     (frozen flow, Φ ≡ 1) the gain has the closed form
     > **S = 2 − (n¹ + n²),  n^i := the ℚ_i-martingale integrand of 𝔼^{ℚ_i}_·[B_T],**

     and for **Markov** ᾱ = ᾱ(t, B_t), n^i = ∂_x𝔼[X^{i,t,x}_T] ≥ 0 by monotonicity of the
     one-dimensional SDE flow dX = ±ᾱ(r,X)dr + dW. Hence **S ≤ 2 on that slice, for every
     Markov ᾱ** — a theorem, with 2 sharp. **Both hypotheses are needed and the scope is
     narrow**: §3.6 exhibits a *Markov* family with β = L₁ = 0.5 whose Δ-converged
     max S ≈ 2.21 (two regularity classes), so the obvious general-β extension is FALSE;
     and §3.5 breaks it far worse with path-dependence. The proposition is nevertheless
     the explanation of the 1.97 ceiling seen in every single-mode small-β family here and
     of attempt 5's inability to break 2 — all those laboratories sit near the slice.
   - **(Prop 3.3 — REFUTATION)** The argument has no analogue for path-dependent ᾱ, and
     the conjecture fails there by an unbounded margin. For the admissible family
     θ̄ ≡ 0, β ≡ L₁,
     **ᾱ_t = Θa₀ for t < t₁ and ᾱ_t = ΘG(B_{t₁}) for t ≥ t₁** (0 ≤ G ≤ 1 smooth of width
     ε), which is exactly attempt 4 Prop 5.2's switching structure and is exactly solvable
     on [t₁,T], **max S = 2.23, 3.69, 5.41, 7.04 at ε = 2, 1, 0.5, 0.25**
     (Θ=2, a₀=1, L₁=0.1, T=10, t₁=4T/10, n=2000), Δ-stable (5.57 → 5.37 over
     n = 500…8000), **with min ρ ≥ 1 in every single run** — and the same profile used
     *Markov*ly (as a function of B_t) gives max S = 1.09, 1.19, 1.21, 1.22, saturating
     below 2 as Prop 3.2 requires. So attempt 5's "S ≤ 2 being the natural conjecture" is
     **REFUTED**, by an unbounded margin, on fully admissible adapted coefficients — while
     ρ ≥ 1 holds throughout, exactly as Theorem 2.3 says. **Had (G1″) been attacked head
     on, it would have produced a counterexample to the criterion and no information about
     the conclusion.**

7. **(§4 — the residue: existence, and the news that it probably FAILS)** After
   Theorem 2.3 the only remaining lemma is (E): does (Q) have a solution with bounded
   (U, W, û, ŵ) and ess inf ρ > 0 at every horizon? Positive contributions: **Prop 4.1**
   shows the natural truncation bootstrap is *legitimate* (a smooth cut-off β ↦ βχ(U)
   produces a system that is (Q) for a genuine admissible coefficient family, so
   Theorem 2.3 applies to it and forces χ(U) = 1) — attempt 5 Thm 3.1's device, now
   available for the full system; **Prop 4.2** records that the a priori requirement is
   now *scalar*, because |W| ≤ |U| removes the second component. But the numerical probe
   (**§4.4**, run expecting to support (E)) points the other way: on an admissible Markov
   family the full-system field appears to **blow up, ρ ↑ +∞, at a finite critical
   time-to-maturity τ\* ≈ 21** — max ρ = 14.5, 27.3, 78.0, 260.1 at T = 16, 18, 20, 21
   (super-exponential), the sweep dying beyond that at a τ that is **stable in Δ to 0.05**;
   and the mechanism is isolated by two controls (the **d-loop with the same coefficients
   stays finite at every horizon**, and setting θ̄ = 0, which kills the S-feedback term
   ½θ̄βS in A, removes the effect entirely). So the blow-up is a genuine **two-sector**
   phenomenon, in exactly the direction attempt 5 Rem 7.3 identified as the only singular
   one and excluded for the d-loop. This does not contradict Theorem 2.3 (a lower bound)
   and does not produce multiplicity; it says the *decoupling-field architecture itself*
   is horizon-limited for the full adapted system — the second such architecture cap in
   this problem, after attempt 4's T_c = 36.76, and by a different mechanism.

**Honest bottom line.** **(G1″) is closed — dissolved rather than proved — and with it
the last *sign* gap in the adapted symmetric-freeze rigidity programme.** ρ ≥ 1 now
holds for the FULL two-sector adapted system at every horizon, by an argument that uses
only bounded exogenous Girsanov kernels and the positivity of the decoupling flow, and
that reproduces the frozen theory exactly (ᾱ, β, θ̄ deterministic ⟹ Φ = e^{−∫κ},
G¹ = G² = Γ, U = −2Γ, W ≡ 0). **OP-A is NOT resolved:** combining Theorem 2.3 with
attempt 5 Theorem 5.3 gives *field exists (bounded, ρ > 0) ⟹ all-horizon rigidity of the
full adapted system*, so the entire residue at the symmetric freeze is now the **single**
lemma of existence — down from the two lemmas the attempt-5 verifier identified.
No *theorem* of attempts 1–5 is refuted; one attempt-5 conjecture is (S ≤ 2, Prop 3.3)
and one attempt-5 inference is corrected (§5's "two mass bounds", Cor 2.6 — there is
one). The conjecture's refutation costs the programme nothing, because Theorem 2.3
delivers the conclusion S ≤ 2 was wanted for. The round's least comfortable finding is
§4.4: the probe intended to reassure about existence instead suggests the full-system
decoupling field blows up at a finite horizon, by a mechanism the d-loop does not have.
That is reported as prominently as the theorem.

---

## 1. Setup

### 1.1 The system, hypotheses, notation

Attempt 4 §1.1 / attempt 5 §1.1, at the N = 2 symmetric freeze, in
e := v·ΔX, d := ΔZ¹ − ΔZ², s := ΔZ¹ + ΔZ², δ_Y := ΔY¹ − ΔY², σ_Y := ΔY¹ + ΔY²:

> (F)  de = ½β d dB − (κ e + ½θ̄β s) dt,  e₀ = 0
> (B−) dδ_Y = −ᾱ(s − 2e) dt + d dB,   δ_Y(T) = 0
> (B+) dσ_Y = −ᾱ d dt + s dB,     σ_Y(T) = 0
> κ := θ̄(θ̄ − β).

**(H1)** ᾱ, β, θ̄ progressively measurable on 𝔽^B, |ᾱ| ≤ Θ, β ∈ [0, L₁], |θ̄| ≤ Θ,
|κ| ≤ K̄ := Θ(Θ + L₁). **(H2)** β ≥ 0. **(H3)** ᾱ ≥ 0 (no-bluffing; pathwise, attempt 4
Lem 1.2). **(H4)** d, s ∈ ℍ², e, δ_Y, σ_Y continuous adapted with e ∈ 𝒮².

The Riccati system (attempt 4 §6, attempt 5 §1.2), from δ_Y = U e, σ_Y = W e,
dU = u dt + û dB, dW = w dt + ŵ dB, U_T = W_T = 0:

> ρ := 1 − ½βU, V := 1/ρ, **D := ûV** (so d = De), λ := ½βûV = ½βD,
> **S := λW + ŵ** (so s = Se), A := κ + ½θ̄βS,
> **(Q)  u = A U + ᾱ(2 − S) − λ û,  w = A W − ᾱ û V − λ ŵ.**

### 1.2 What the threshold "2" is

**Observation 1.1 (PROVEN, elementary but not previously recorded).** With
ŝ := s − 2e = ΔẐ¹ + ΔẐ² (the *symmetric part of the effective-signal difference*;
ΔẐ^i = ΔZ^i − e, attempt 2 §1.1) one has, identically,

> **S − 2 = ŝ / e,  D = d/e = (ΔẐ¹ − ΔẐ²)/e.**

Hence attempt 5 Cor 5.2(i)'s hypothesis is exactly the **alignment condition
ŝ · e ≤ 0**, and its conclusion U ≤ 0 is exactly **δ_Y · e ≤ 0**. Both are statements
about how the *per-type* objects sit relative to the forward state, not about the
symmetric sector as such. That is the clue §2 follows: the excess mass (S−2)^+ is not a
new structural defect, it is the price of having asked the question in the
symmetric/antisymmetric basis.

*(Consistency: in the frozen case W ≡ 0 and S ≡ 0, so ŝ = −2e — the strongest possible
anti-alignment. The frozen theory sits at the *interior* of the criterion, not on its
boundary, which is why frozen rigidity never noticed the constraint.)*

---

## 2. The per-type diagonalisation, and ρ ≥ 1 for the full system

### 2.1 The per-type form of (B±)

**Lemma 2.0 (PROVEN; a change of basis, no new content).** Put
ΔY¹ := ½(σ_Y + δ_Y), ΔY² := ½(σ_Y − δ_Y), ΔZ¹ := ½(s + d), ΔZ² := ½(s − d) (so that
δ_Y = ΔY¹ − ΔY², σ_Y = ΔY¹ + ΔY², d = ΔZ¹ − ΔZ², s = ΔZ¹ + ΔZ²). Then (B−)+(B+) is
equivalent to

> **(BY^i)  dΔY^i = −α^i (ΔZ^i − e) dt + ΔZ^i dB,  ΔY^i_T = 0,  i = 1, 2,**
> α¹ := ᾱ,  α² := −ᾱ.

*Proof.* ½[(B+) + (B−)]: ½[(−ᾱd − ᾱ(s − 2e))dt + (s + d)dB] =
−ᾱ(½(s+d) − e)dt + ΔZ¹dB = −α¹(ΔZ¹ − e)dt + ΔZ¹dB. ½[(B+) − (B−)]:
½[(−ᾱd + ᾱ(s − 2e))dt + (s − d)dB] = +ᾱ(ΔZ² − e)dt + ΔZ²dB = −α²(ΔZ² − e)dt + ΔZ²dB. ∎

This is attempt 1 §3's original per-type system; attempt 2 §1.1 *constructed* (B±) from
it. Nothing here is new except the decision to go back.

**Remark 2.0′ (why attempts 2–5 passed this by, and why they were right to).** The
attempt-2 verifier explicitly checked the reverse basis change and recorded: "diagonalising
the anti-diagonal backward drift ᾱσ_x just returns to (ΔY¹, ΔY²), where both equations
still couple through the single forward scalar e". That is **correct and is not
contradicted here**. The programme up to attempt 5 was looking for a change of variables
that *eliminates e* (attempt 2's stochastic Fubini; attempt 4 Thm 3.1's additive adjoint,
proved exhaustive by its verifier; attempt 5's decoupling field). In that programme the
per-type basis is useless, because it does not remove e. The move below is different: it
does **not** remove e, it uses the decoupling field to fix e's **sign**, and then each
per-type equation is separately trivialised. The two ingredients are individually old;
the combination is what is new.

### 2.2 Lemma 2.1: per-type Girsanov with exogenous kernels

**Lemma 2.1 (PROVEN).** Assume (H1) and let (e, δ_Y, σ_Y, d, s) be any solution of
(F)+(B−)+(B+) on [t, T] in the class (H4). For i = 1, 2 set
ℰ^i := ℰ(∫_0^· α^i dB) and dℚ_i := ℰ^i_T dℙ. Then ℚ_i is a probability measure
equivalent to ℙ, B^i := B − ∫_0^· α^i dr is a ℚ_i-Brownian motion, and for every
v ∈ [t, T], a.s.

> **ΔY^i_v = − 𝔼^{ℚ_i}_v[ ∫_v^T α^i_r e_r dr ].**   (2.1)

*Proof.* (i) *ℚ_i is a probability measure with all moments.* |α^i| ≤ Θ, so
𝔼[exp(½∫_0^T (pα^i)²)] ≤ exp(½p²Θ²T) < ∞ for every p: Novikov gives that
ℰ(∫pα^i dB) is a true martingale for each p ≥ 1, whence ℰ^i is a true martingale; and
since (ℰ^i_T)^p = ℰ(∫pα^idB)_T · exp(½(p²−p)∫(α^i)²dr) ≤ ℰ(∫pα^idB)_T · e^{(p²−p)Θ²T/2}
pathwise (p ≥ 1), taking expectations gives 𝔼[(ℰ^i_T)^p] ≤ e^{(p²−p)Θ²T/2} < ∞. Girsanov
gives the ℚ_i-Brownian motion B^i.
(ii) *Linearisation.* (BY^i) reads
dΔY^i = α^i e dr + ΔZ^i(dB − α^i dr) = α^i e dr + ΔZ^i dB^i.
(iii) *True martingale.* By BDG under ℚ_i and Cauchy–Schwarz under ℙ,
𝔼^{ℚ_i}[sup_r|∫_t^r ΔZ^i dB^i|] ≤ C 𝔼^{ℚ_i}[(∫_t^T (ΔZ^i)²dr)^{1/2}]
= C 𝔼[ℰ^i_T (∫(ΔZ^i)²)^{1/2}] ≤ C‖ℰ^i_T‖_{L²(ℙ)}‖ΔZ^i‖_{ℍ²(ℙ)} < ∞ by (H4).
Likewise 𝔼^{ℚ_i}[∫_t^T|α^i e|dr] ≤ Θ√T ‖ℰ^i_T‖_{L²(ℙ)}‖e‖_{ℍ²(ℙ)} < ∞.
(iv) Integrate (ii) on [v, T], use ΔY^i_T = 0, take 𝔼^{ℚ_i}_v. ∎

**Remark 2.2 (what makes this cheap).** The Girsanov kernel is α^i = ±ᾱ — a *coefficient
of the model*, uniformly bounded by Θ, **exogenous**. Attempt 5's ℚ had the endogenous
BMO kernel λ = ½βû/ρ, which is what forced hypothesis (H4′) (a reverse-Hölder exponent
for ℰ(∫λdB)) and made the admissible solution class shrink as T grows — the attempt-5
verifier's precision flag (1). Lemma 2.1 pays none of that: bounded kernels have
reverse-Hölder exponents of every order, and (H4) alone suffices.

### 2.3 Lemma 2.2: the decoupled flow is a positive exponential

**Lemma 2.2 (PROVEN).** Let (U, W, û, ŵ) solve (Q) on [t, T] with ρ = 1 − ½βU and

> **(H5)** ess inf ρ > 0, ∫_t^T(β_r D_r)² dr < ∞ and ∫_t^T |A_r| dr < ∞ a.s.

For x ∈ ℝ let e = e^{t,x} solve de = e(½βD dB − A dr), e_t = x. Then

> e^{t,x}_r = x · exp( ∫_t^r ½β D dB − ∫_t^r (A + ⅛β²D²) dr' ),  so  **sign(e_r) ≡ sign(x)**,

and, putting δ_Y := Ue, σ_Y := We, d := De, s := Se, the quintuple
(e, δ_Y, σ_Y, d, s) solves (F)+(B−)+(B+) on [t,T] with e_t = x.

*Proof.* The exponential formula and the sign are immediate from (H5). For the
verification, note d⟨U, e⟩ = û · ½βDe dr = λ û e dr and d⟨W, e⟩ = λ ŵ e dr.
*(F):* ½β d dB − (κe + ½θ̄βs)dt = ½βDe dB − (κ + ½θ̄βS)e dt = e(½βD dB − A dt) ✓.
*(B−):* d(Ue) = U de + e dU + d⟨U,e⟩ = e[(−AU + u + λû)dt + (½βDU + û)dB].
Drift: −AU + u + λû = ᾱ(2 − S) by (Q), and eᾱ(2 − S) = ᾱ(2e − s) = −ᾱ(s − 2e) ✓.
Integrand: ½βDU + û = λU + û = û(½βUV + 1) = û(½βU + ρ)V = û(½βU + 1 − ½βU)V = ûV = D,
so the integrand is De = d ✓.
*(B+):* d(We) = e[(−AW + w + λŵ)dt + (½βDW + ŵ)dB]; drift −AW + w + λŵ = −ᾱûV = −ᾱD by
(Q), giving −ᾱDe = −ᾱd ✓; integrand ½βDW + ŵ = λW + ŵ = S, giving Se = s ✓.
Terminal: δ_Y(T) = U_T e_T = 0, σ_Y(T) = W_T e_T = 0 ✓. ∎

**Remark 2.2′ (no circularity).** Lemma 2.2 is the *converse* of the derivation of (Q):
it says an arbitrary solution of the Riccati system manufactures a genuine solution of
the linear system, for every initial state x. Combined with Lemma 2.1 — which applies to
*any* solution of the linear system — this is what lets a statement about (Q) be proved
by an argument that never touches (Q)'s nonlinearity.

### 2.4 Theorem 2.3: ρ ≥ 1 for the full two-sector adapted system

**Theorem 2.3 (PROVEN).** Assume (H1)–(H3). Let (U, W, û, ŵ) solve (Q) on [0, T] with
U, W bounded and (H5), and assume

> **(H6)** for every t and x the generated triple of Lemma 2.2 satisfies
> e^{t,x} ∈ 𝒮²(ℙ) and d = De^{t,x}, s = Se^{t,x} ∈ ℍ²(ℙ) on [t,T].

*(H6) is automatic when û, ŵ ∈ L^∞ and ess inf ρ > 0 — i.e. throughout the class in
which attempt 5 Theorem 5.3 operates — since then D, S ∈ L^∞ and e^{t,x} ∈ 𝒮^p for all
p.)* Write Φ^t_v := e^{t,1}_v > 0 and

> **G^i_t := 𝔼^{ℚ_i}_t[ ∫_t^T ᾱ_v Φ^t_v dv ]  ( ≥ 0 ).**

Then for every t, a.s.

> **(i) U_t = −(G¹_t + G²_t) ≤ 0,  (ii) W_t = G²_t − G¹_t,**
> **(iii) ρ_t = 1 − ½β_tU_t ≥ 1,  (iv) |W_t| ≤ |U_t| = 2(ρ_t − 1)/β_t on {β_t > 0}.**

*Proof.* Fix t and apply Lemma 2.2 with x = 1: (e, Ue, We, De, Se) solves (F)+(B±) on
[t,T] with e_t = 1 and e_v = Φ^t_v > 0 for all v. By (H6) the class (H4) holds on
[t, T], so Lemma 2.1 applies to this solution and gives at time t

  ΔY¹_t = −𝔼^{ℚ_1}_t[∫_t^T ᾱ_v Φ^t_v dv] = −G¹_t,
  ΔY²_t = −𝔼^{ℚ_2}_t[∫_t^T (−ᾱ_v) Φ^t_v dv] = +G²_t.

Both G^i ≥ 0 because ᾱ ≥ 0 (H3) and Φ > 0 (Lemma 2.2). Since e_t = 1,
U_t = δ_Y(t) = ΔY¹_t − ΔY²_t = −G¹_t − G²_t and W_t = σ_Y(t) = ΔY¹_t + ΔY²_t = G²_t − G¹_t.
(iii) follows from β ≥ 0 (H2). (iv): G^i ≥ 0 gives
|G² − G¹| ≤ max(G¹, G²) ≤ G¹ + G². ∎

**Corollary 2.3′ (a single-measure form; PROVEN).** With ℰ^i a ℙ-martingale and the tower
property, 𝔼^{ℚ_i}_t[∫_t^T ᾱΦ dv] = 𝔼_t[∫_t^T (ℰ^i_v/ℰ^i_t) ᾱ_v Φ^t_v dv], and
ℰ¹_v/ℰ¹_t + ℰ²_v/ℰ²_t = 2e^{−½∫_t^vᾱ²}cosh(∫_t^vᾱ dB), so

> **U_t = −2 𝔼_t[ ∫_t^T ᾱ_v Φ^t_v e^{−½∫_t^vᾱ²dr} cosh(∫_t^v ᾱ_r dB_r) dv ],**
> **W_t = −2 𝔼_t[ ∫_t^T ᾱ_v Φ^t_v e^{−½∫_t^vᾱ²dr} sinh(∫_t^v ᾱ_r dB_r) dv ].**

Both integrands are explicit and involve no measure change; the integrand in U's formula
is manifestly ≥ 0 (ᾱ ≥ 0, Φ > 0, cosh ≥ 1), so U ≤ 0 with no Girsanov language at all,
and |sinh| ≤ cosh re-proves (iv). Note this form also gives the *lower* bound
−U_t ≥ 2𝔼_t[∫ᾱΦe^{−½Θ²(v−t)}dv], i.e. ρ is bounded **away from** 1 wherever ᾱΦ has mass —
the a priori bound is saturated only in the terminal layer.

**Remark 2.4 (frozen specialisation — an exact check).** If ᾱ, β, θ̄ are deterministic
then û ≡ 0 (attempt 5 §8.1, verified again here to 0.000e+00), so D ≡ 0, W ≡ 0, S ≡ 0,
A = κ, and Φ^t_v = e^{−∫_t^vκ} is deterministic. Then
G¹ = G² = ∫_t^Tᾱ_ve^{−∫_t^vκ}dv = Γ_t, so U = −2Γ, ρ = 1 + βΓ = h and W = 0 — attempt 2's
frozen weight, recovered exactly. In Corollary 2.3′ the same check reads
𝔼[e^{−½∫ᾱ²}cosh(∫ᾱdB)] = 1 and 𝔼[e^{−½∫ᾱ²}sinh(∫ᾱdB)] = 0.

**Remark 2.5 (what Theorem 2.3 does and does not supersede).** It does **not** subsume
attempt 5 Theorem 2.2 (d-loop): that theorem's hypotheses are U ∈ 𝒮^∞, û ∈ BMO,
ess inf ρ > 0 and nothing else, whereas Theorem 2.3 additionally wants the flow
integrability (H5)–(H6). The two are complementary — attempt 5's is sharper on its
sector, Theorem 2.3 is the only one that reaches the full system. It **does** supersede
attempt 5 Corollary 5.2 as a *route*: Cor 5.2(i)–(ii) remain true, but their hypothesis
is never needed.

### 2.5 Corollary 2.5: the full-system gap theorem

**Corollary 2.5 (PROVEN).** Under (H1)–(H3) there is **no** solution of the full (Q) in
the class of Theorem 2.3 with ess inf ρ ∈ (0, 1). The interval is empty.

*Proof.* Theorem 2.3 needs only ess inf ρ > 0 and concludes ρ ≥ 1. ∎

*Consequence (the shape of any counterexample).* Along any family of admissible
coefficients depending continuously on a parameter (in particular the horizon), with ρ
continuous and ρ_T = 1, ess inf ρ cannot pass continuously from ≥ 1 to ≤ 0. **ρ cannot
degrade at all.** This strictly strengthens attempt 5 Cor 2.5 (interval (2/3, 1), d-loop
only) and confirms, now for the full system, attempt 5's diagnosis that "the only
remaining failure mode is loss of existence".

### 2.6 Corollary 2.6: one violation mass, not two

**Corollary 2.6 (PROVEN).** Drop (H3) and write ᾱ = ᾱ⁺ − ᾱ⁻. Under (H1), (H2), (H5),
(H6),

> U_t ≤ 𝔼^{ℚ_1}_t[∫_t^Tᾱ⁻_vΦ^t_v dv] + 𝔼^{ℚ_2}_t[∫_t^Tᾱ⁻_vΦ^t_v dv],
> **ρ_t ≥ 1 − ½L₁( 𝔼^{ℚ_1}_t[∫ᾱ⁻Φ] + 𝔼^{ℚ_2}_t[∫ᾱ⁻Φ] ).**

*Proof.* Split ᾱ in G^i; Φ > 0 (Lemma 2.2, which never uses the sign of ᾱ) so the
ᾱ⁺-part of each G^i is ≥ 0 and is discarded with the right sign; then β ≤ L₁. ∎

**Exact frozen check.** For deterministic coefficients Φ = e^{−∫κ} ≤ e^{K̄T} is
deterministic, so both ℚ_i-expectations are trivial and the display reads
ρ ≥ 1 − L₁e^{K̄T}∫₀^Tᾱ⁻dt — **identically attempt 3 Proposition 7.1's bound**, whose
threshold ∫ᾱ⁻ < e^{−K̄T}/L₁ is therefore recovered on the nose. So Corollary 2.6 is the
exact adapted lift of the frozen violation-mass theorem, with the single substitution
e^{−∫κ} ⇝ Φ.

**Bookkeeping consequence.** Attempt 5 §5 remark 2 said: "A full OP-A theorem for the
adapted symmetric freeze now needs exactly **two** mass bounds — ᾱ⁻ and (S−2)^+ — and
they enter additively inside one expectation." That is **CORRECTED**: there is exactly
**one** mass bound, on ᾱ⁻, i.e. the *same* condition as the frozen theory (attempt 3
Prop 7.1: ∫ᾱ⁻dt < e^{−K̄T}/L₁), with the deterministic weight e^{−∫κ} replaced by the
random flow Φ. The (S−2)^+ term was an artefact of the symmetric/antisymmetric basis,
and G1″ was never a second structural defect. (This also re-links G1 and G2: what the
adapted case costs, relative to the frozen case, is not a new sign condition but the
replacement of a deterministic weight by a stochastic flow whose Green mass has to be
controlled — which is exactly the existence problem of §4.)

---

## 3. S itself: a Markov theorem, and a path-dependent refutation

Theorem 2.3 makes the size of S irrelevant to rigidity. It is worth settling anyway,
because attempt 5 left "S ≤ 2 being the natural conjecture" on the record, and because
the mechanism is a clean cautionary tale about numerical laboratories.

### 3.1 The small-τ law (PROVEN at expansion level; NUMERICAL confirmation)

Take Markov coefficients ᾱ(x), β(x), θ̄(x) evaluated at x = B_t; then U = U(t,x),
W = W(t,x), û = U_x, ŵ = W_x, and (Q) is the quasilinear system (τ := T − t)

> U_τ = ½U_xx + λU_x + ᾱ S − A U − 2ᾱ,  W_τ = ½W_xx + λW_x + ᾱ V U_x − A W,

with U(0,·) = W(0,·) = 0, S = λW + W_x, λ = ½βU_xV, A = κ + ½θ̄βS.

**Proposition 3.1 (PROVEN at expansion level).** For smooth bounded coefficients,
as τ ↓ 0,

  U = −2ᾱ τ + O(τ²), û = −2ᾱ_x τ + O(τ²), ρ = 1 + βᾱτ + O(τ²), λ = −βᾱ_xτ + O(τ²),
  W = −ᾱᾱ_x τ² + O(τ³), ŵ = −(ᾱ_x² + ᾱᾱ_xx)τ² + O(τ³), λW = O(τ³),

hence

> **S = −(ᾱ_x² + ᾱ ᾱ_xx) τ² + O(τ³) = −½ ∂²_x(ᾱ²)·τ² + O(τ³).**

*Proof.* Order τ⁰ of the U-equation: S(0,·) = 0 and U_x(0,·) = 0, so −U₁ = 2ᾱ, i.e.
U = −2ᾱτ + O(τ²). Order τ⁰ of the W-equation: the source ᾱVU_x vanishes at τ = 0, so
W = O(τ²); at order τ, −W₂ = −2ᾱᾱ_x, giving W = −ᾱᾱ_xτ² + O(τ³). Differentiate and
collect. ∎

**Three readings.** (a) **Neither β nor θ̄ appears at leading order**: S is a pure ᾱ
effect. (b) S > 0 requires ᾱ² to be **concave** in x (the −ᾱ_x² term is a fixed
negative). (c) Since 0 ≤ ᾱ² ≤ Θ², the curvature ∂²_x(ᾱ²) can be made as negative as
−CΘ²/ℓ² by using an x-scale ℓ — but the expansion is valid only for √τ ≪ ℓ, so within
its own regime S ≲ Θ²τ²/ℓ² ≪ Θ²τ. The interesting regime is exactly the borderline
ℓ ~ √τ: the **diffusive** scale.

*(NUMERICAL, `g1pp_smooth_S.py` E2, ᾱ = Θ(1+cos kx)/2 at x = 0, where
−½∂²_x(ᾱ²) = Θ²k²/2 = 0.5 for Θ = k = 1: S/τ² = 0.4686, 0.4419, 0.3956, 0.3241 at
τ = 0.05, 0.1, 0.2, 0.4, two grids each, agreeing to 4 digits between grids and
extrapolating linearly in τ to 0.495 — the law is confirmed with an O(τ) correction.)*

### 3.2 Why spatial white noise cannot see it

Attempt 5's laboratories (`riccati_rho_markov.py`, `riccati_rho_g1prime.py`) drew
(ᾱ, β, θ̄) **independently at every node**: correlation length = the lattice spacing
√Δ. By Proposition 3.1 the driver of S is ∂²_x(ᾱ²), and the heat semigroup damps a
spatial mode of wavenumber k like e^{−k²τ/2}; a white-noise field's curvature is
entirely in modes k ~ 1/√Δ, which are annihilated after time ~Δ. So attempt 5's
|S| ≤ 0.45 and its adversarial per-node hill-climb (which can only move one node at a
time, and therefore cannot discover a coherent √T-scale mode) were measuring a *lower
bound artefact of the coefficient law*, not the true supremum. The attempt-5 verifier's
independent S-hunt inherited the same laboratory and the same ceiling.

### 3.3 The single-mode leading-order calculation, and saturation

Freeze the feedback (β → 0, θ̄ = 0, so ρ ≡ 1, λ ≡ 0, A ≡ 0). Then the system is exactly
diagonalised by p := U + W, q := U − W:

> **p_τ = ½p_xx + ᾱ p_x − 2ᾱ,  q_τ = ½q_xx − ᾱ q_x − 2ᾱ,  p(0,·) = q(0,·) = 0.**

*(This is Theorem 2.3 in Feynman–Kac clothing: p = −2G¹, q = −2G², the drifts ±ᾱ being
the Girsanov kernels of ℚ_{1,2}, and Φ ≡ 1 because β = 0 freezes the flow. The maximum
principle gives p, q ≤ 0, hence U ≤ 0 — an independent, purely PDE proof of Theorem 2.3
in this degenerate case.)*

Linearising once more in ᾱ (i.e. keeping the first cross term) with ᾱ = Θ(1 + cos kx)/2
and evaluating S = W_x at x = 0 gives the closed form, with m := k²/2,

> S ≈ Θ²[ (1−e^{−mτ})/m − τe^{−mτ} + (1−e^{−4mτ})/(4m) − e^{−mτ}(1−e^{−3mτ})/(3m) ],

which is Θ² m τ² as m ↓ 0 (matching Prop 3.1: −½∂²_x(ᾱ²)|₀ = Θ²k²/2 = Θ²m ✓), decays
like Θ²/m as m ↑ ∞, and is maximised at **y := mτ = k²τ/2 ≈ 1.5** with value
**≈ 0.412 Θ² τ**.

**NUMERICAL (`g1pp_smooth_S.py` E3, `g1pp_Smax_blowup.py` S1–S2).** The resonance is
there and peaks where predicted (y ≈ 1.0–1.5), but the *magnitude* saturates far below
0.412Θ²T: max S = 0.62 (Θ=1,T=4), 0.86 (Θ=1,T=10), 1.23 (Θ=2,T=4); sharpening the
profile to ᾱ = Θ((1+cos kx)/2)^p and pushing Θ gives 1.75, 1.89, 1.93, 1.9251, 1.9478,
1.9579, 1.9686, **1.9719 at Θ = 8** — the sequence is plainly converging to a **ceiling
at 2**, not growing like Θ²T. §3.4 says why.

### 3.4 Proposition 3.2: on the frozen-flow slice, S ≤ 2 *is* flow monotonicity

**Proposition 3.2 (PROVEN).** Work on the slice **β ≡ 0, θ̄ ≡ 0** (so κ ≡ 0, ρ ≡ 1,
λ ≡ 0, D ≡ 0, A ≡ 0, and Lemma 2.2's flow is de = 0, i.e. Φ ≡ 1). Let
N^i_t := 𝔼^{ℚ_i}_t[B_T], a ℚ_i-martingale, and let n^i be its ℚ_i-integrand. Then

> **(i) S_t = 2 − (n¹_t + n²_t)** for every t;
> **(ii)** if ᾱ is **Markov**, ᾱ_t = ᾱ(t, B_t) with ᾱ bounded and Lipschitz in x, then
> n^i_t = ∂_x v^i(t, B_t) ≥ 0 where v^i(t,x) := 𝔼[X^{i,t,x}_T] and
> dX^i = ε_i ᾱ(r, X^i)dr + dW (ε₁ = +1, ε₂ = −1), hence **S ≤ 2**.

*Proof.* (i) Φ ≡ 1 gives G^i_t = 𝔼^{ℚ_i}_t[∫_t^Tᾱdv]. Under ℚ₁, dB = dB^{ℚ_1} + ᾱdt, so
∫_t^Tᾱdv = (B_T − B_t) − (B^{ℚ_1}_T − B^{ℚ_1}_t) and G¹_t = N¹_t − B_t; under ℚ₂ the
kernel is −ᾱ and G²_t = −(N²_t − B_t). By Theorem 2.3, p := U + W = −2G¹ = 2B − 2N¹ and
q := U − W = −2G² = 2N² − 2B. Writing dN^i = n^i dB^{ℚ_i} = n^i(dB − ε_iᾱdt), the
ℙ-integrands are p̂ = 2 − 2n¹ and q̂ = 2n² − 2. Since λ ≡ 0, S = ŵ = ½(p̂ − q̂) =
½(2 − 2n¹ − 2n² + 2) = 2 − (n¹ + n²).
(ii) N^i_t = v^i(t, B_t) and under ℚ_i the process B *is* the diffusion X^i, so
n^i = ∂_xv^i. The one-dimensional SDE dX = ε_iᾱ(r,X)dr + dW has a monotone stochastic
flow (comparison with a common Brownian motion for Lipschitz drift), so
x ↦ X^{i,t,x}_T is a.s. nondecreasing and ∂_xv^i ≥ 0. ∎

*(Equivalent PDE proof, recorded because it is the shortest: on this slice
p_τ = ½p_xx + ᾱp_x − 2ᾱ with p(0,·) = 0, and r := p_x − 2 solves the **linear
homogeneous** equation r_τ = ½r_xx + ᾱ r_x + ᾱ_x r with r(0,·) = −2 < 0, so r < 0 by the
maximum principle; symmetrically q_x > −2; and S = ½(p_x − q_x) < 2.)*

**Reading.** The threshold 2 in attempt 5's Cor 5.2 is not an artefact of the estimate:
on this slice it is *exactly* the monotonicity of the ℚ-flow, and it is sharp. It also
explains the 1.97 ceiling of §3.3, since all of those families are Markov in (t, B_t) with
small β, i.e. small perturbations of the slice — as are all of attempt 5's laboratories
(per-node-iid coefficients on a recombining tree included).

**Scope, stated precisely — and it is narrow.** Proposition 3.2 is proved **only on the
slice β ≡ θ̄ ≡ 0**, where the forward flow is frozen (Φ ≡ 1) and ρ ≡ 1 identically, so it
says nothing about ρ, only about S. The obvious general-β Markov extension is **false**:
§3.6 exhibits a Markov family with β = L₁ = 0.5 and Δ-converged max S ≈ 2.21. So the
threshold 2 is exactly a β = 0 statement, and both of its hypotheses (Markov *and* frozen
flow) are needed.

### 3.5 Proposition 3.3: S ≤ 2 is FALSE for path-dependent coefficients (REFUTED)

Proposition 3.2(ii) uses the Markov property twice and has no analogue for adapted ᾱ:
a coefficient that depends on the *past* of B can make x ↦ 𝔼^{ℚ_i}[·] steeply decreasing,
driving n^i → −∞. The cheapest such family is attempt 4 Proposition 5.2's own switching
structure.

**Proposition 3.3 (the family; PROVEN structure + NUMERICAL values).** Fix
0 < t₁ = θT < T, Θ, L₁ > 0, a₀ ∈ [0,1] and a smooth G : ℝ → [0,1] of transition width ε.
Set

> θ̄ ≡ 0,  β ≡ L₁,  **ᾱ_t := Θa₀ (t < t₁),  ᾱ_t := Θ·G(B_{t₁}) (t ≥ t₁).**

This satisfies (H1)–(H3) (bounded, adapted, ᾱ ∈ [0,Θ]) and is *not* a function of
(t, B_t). On [t₁, T] the coefficients are, conditionally on ℱ_{t₁}, constant in t, so the
field there is the frozen one and is ℱ_{t₁}-measurable:

> U_t = −2ΘG(B_{t₁})(T − t), W_t ≡ 0, û ≡ ŵ ≡ 0, **S ≡ 0**, ρ_t = 1 + L₁ΘG(B_{t₁})(T−t).

Hence on [0, t₁) the field solves the ordinary **Markov** (Q)-system with ᾱ ≡ Θa₀ and the
**non-constant terminal datum** U_{t₁}(x) = −2Θ(T−t₁)G(x), W_{t₁} ≡ 0 — computable by a
plain recombining sweep, no path-dependent tree needed.

**NUMERICAL (`g1pp_pathdep_S.py`, G(x) = ½(1 − tanh(x/ε)))**, at
(Θ, a₀, L₁, T, θ) = (2, 1, 0.1, 10, 0.4), n = 2000:

| ε | 2.0 | 1.0 | 0.5 | 0.25 |
|---|---|---|---|---|
| **max S** | 2.2316 | 3.6904 | **5.4059** | **7.0393** |
| min ρ | 1.0010 | 1.0010 | 1.0010 | 1.0010 |
| max U | −2.0e−2 | −2.0e−2 | −2.0e−2 | −2.0e−2 |

Δ-refinement at ε = 0.5: max S = 5.5723, 5.4557, 5.4059, 5.3807, 5.3680 at
n = 500, 1000, 2000, 4000, 8000 — **converged, a continuum value, not a lattice artefact**
(contrast attempt 5 §8.2/§8.3, where every sub-1 ρ and every S > 2 *did* wash out under
refinement). **Markov control**, the identical profile used as a function of B_t rather
than of B_{t₁} (`g1pp_pathdep_S.py` E3, same Θ, L₁, T): max S = 1.0954, 1.1863, 1.2121,
1.2195 at ε = 2, 1, 0.5, 0.25 — saturating below 2 exactly as Proposition 3.2 requires.

**Verdict.** Attempt 5's "S ≤ 2 being the natural conjecture" is **REFUTED**: on fully
admissible adapted coefficients S exceeds 2 by an arbitrary factor, and its numerical
support ("a large margin") is withdrawn — the margin was a property of the *Markov*
coefficient law, and Proposition 3.2 explains it exactly. At the same time **min ρ ≥ 1 in
every one of these runs**, as Theorem 2.3 requires. So (G1″), attacked head-on, would
have yielded a counterexample to the *criterion* and no information about the
*conclusion*; §2 is the route that works.

### 3.6 β > 0 breaks the threshold even for Markov ᾱ

The families of §3.1–3.3 are single-mode (or a single power of one mode) with small β,
which is why they stall at 1.97. An adversarial hill-climb over a **six-parameter Fourier
profile** (`g1pp_Smax_blowup.py` S5, Θ = 4, L₁ = 0.5, T = 20, wavenumber at the resonance
y = 1.5) finds a **Markov** ᾱ with max S = 2.2411 at n = 700 — above 2. That configuration
was then refined (`g1pp_S5_refine.py`), in two regularity classes, because the optimiser's
profile is *clipped* (Lipschitz, not C¹) and the kink could have been the whole effect:

| n (Δ) | 700 (0.0286) | 1400 (0.0143) | 2800 (0.0071) |
|---|---|---|---|
| clipped profile, max S | 2.241124 | 2.225604 | 2.218752 |
| smooth (tanh-squashed) profile, max S | 2.232690 | 2.219593 | 2.212961 |
| min ρ (both) | 1.0000000 | 1.0000000 | 1.0000000 |

Both sequences are decreasing and converging to ≈ **2.21 > 2**, in both regularity
classes. **So S ≤ 2 fails for Markov coefficients as soon as β > 0**, and the sharp
statement is Proposition 3.2's: the threshold belongs to the frozen-flow slice. The
apparent ceiling of §3.3 was a property of the single-mode families, not of Markov-ness.

Once again min ρ = 1.0000000 throughout, as Theorem 2.3 requires.

*(Not determined, and moot after Theorem 2.3: whether the ℚ-**mass** 𝔼^ℚ[∫(S−2)^+dv] in
Cor 5.2(ii) can also be pushed past its own threshold 2/(L₁Θe^{‖A‖T}). Pointwise
violation of Cor 5.2(i) is established; the mass version is not computed here, and the
two quantities move together — lowering L₁ raises the attainable S **and** raises the
threshold — so which wins is genuinely undetermined by these runs.)*

---

## 4. The residue: existence, and only existence

### 4.1 Where the programme now stands

Chaining attempt 5 Theorem 5.3 with Theorem 2.3:

> **(E) ⟹ all-horizon rigidity of the full adapted symmetric-freeze system**, where
> **(E)** = "(Q) has a solution on [0,T] with (U, W, û, ŵ) bounded and ess inf ρ > 0".

**An honesty note a verifier should not have to find.** (E) already contains
ess inf ρ > 0, which is all Theorem 5.3 wants — so Theorem 2.3 does **not** shorten this
particular implication chain by even one hypothesis. What it does buy is four separate
things, and the note claims exactly these and no more:

1. **It answers (G1″) as posed.** The question attempt 5 left — "is ρ ≥ 1 for the full
   system, or is there an excess-mass counterexample?" — is settled: ρ ≥ 1, and no mass
   estimate is involved. That is the assigned target.
2. **It makes the truncation route to (E) available** (Prop 4.1). Existence proofs for
   Riccati BSDEs of this type go through a truncation that is only self-consistent if the
   *sign* of the solution is known a priori — this is precisely how attempt 5's Theorem
   3.1 obtained unconditional d-loop existence, and it is unavailable without a theorem
   of Theorem 2.3's kind. This is the substantive payoff for OP-A.
3. **It removes the "ρ degrades gradually" scenario** (Cor 2.5): ess inf ρ ∈ (0,1) is
   impossible, so no continuous family can slide from rigidity to failure.
4. **It reduces the sign bookkeeping of the whole programme to one mass** (Cor 2.6),
   re-uniting G1 with G2 instead of adding a second, independent defect.

The attempt-5 verifier's precision flag (2) said the full-system reduction is "(G1″) PLUS
an existence lemma"; **the first conjunct is now gone, and the second is unchanged
except that Prop 4.1 supplies its standard first step.**

### 4.2 Proposition 4.1: the truncation bootstrap is legitimate

**Proposition 4.1 (PROVEN).** Let χ: ℝ → [0,1] be smooth, non-increasing, χ ≡ 1 on
(−∞,0], χ ≡ 0 on [1,∞). Consider the **truncated** system (Q̃) obtained from (Q) by
replacing β by β·χ(U) everywhere it occurs (including inside κ = θ̄(θ̄ − β)). If
(U, W, û, ŵ) solves (Q̃) on [0,T] in the class of Theorem 2.3, then U ≤ 0 and
(U, W, û, ŵ) solves the untruncated (Q).

*Proof.* Set β̃ := β·χ(U_·). Then β̃ is progressively measurable with β̃ ∈ [0, L₁], so
(ᾱ, β̃, θ̄) satisfies (H1)–(H3), and by construction (U, W, û, ŵ) solves (Q) **for the
coefficient family (ᾱ, β̃, θ̄)**. Theorem 2.3 applied to that family gives U ≤ 0, hence
χ(U) ≡ 1, hence β̃ = β. ∎

This is exactly attempt 5 Theorem 3.1's device (there: ρ̃ = 1 − ½β(U∧0) ≥ 1), now
available for the full system — and note it is available *because* Theorem 2.3 is an a
priori statement holding for **every** admissible coefficient family, so it may be
applied to a family that is itself built from the solution. It reduces (E) to existence
for a system whose weight satisfies ρ̃ ≥ 1 by construction.

### 4.3 Proposition 4.2, and what is still missing

**Proposition 4.2 (PROVEN).** Under the hypotheses of Theorem 2.3, |W| ≤ |U| pointwise.
Consequently any a priori bound ‖U‖_∞ ≤ M automatically gives ‖W‖_∞ ≤ M, and
1 ≤ ρ ≤ 1 + ½L₁M.

So the a priori problem for (E) is now **scalar**: bound |U|. By Theorem 2.3,

> |U_t| = G¹_t + G²_t ≤ Θ ( 𝔼^{ℚ_1}_t[∫_t^T Φ^t_v dv] + 𝔼^{ℚ_2}_t[∫_t^T Φ^t_v dv] ),

i.e. **a bound on the Green mass of the decoupled forward flow under the two tilted
measures.** In the frozen case this is ∫e^{−∫κ} ≤ Te^{K̄T} and one is done. In general
Φ solves de = e(½βDdB − Adr) with D and A built from the field's own gradients (û, ŵ),
so the required bound is

  𝔼^{ℚ_i}_t[Φ^t_v] = 𝔼^{ℙ̂_i}_t[exp(∫_t^v(½ε_iᾱβD − A)dr)],  ε₁ = +1, ε₂ = −1,

where ℙ̂_i additionally removes the flow's own martingale part. This is finite as soon
as ∫(|D| + |S|)dr has exponential moments — which John–Nirenberg supplies from a
**smallness** of ‖D‖_BMO, ‖S‖_BMO, and which is therefore not available unconditionally.
**This is the honest obstruction, and it is exactly the classical one for quasilinear
FBSDE decoupling fields: the field's value is controlled, its gradient is not.**

**What is and is not known about (E).** (a) Local (small-T) existence is standard.
(b) With the terminal condition 0 and the driver's free part 2ᾱ, Tevzadze-type smallness
results give existence for ΘT small — small horizon again, no better than [QZ] Thm 4.1.
(c) (Q̃) is a **multidimensional** quadratic BSDE: the class in which Frei–dos Reis
(*Math. Financ. Econ.* 5 (2011)) show bounded terminal data need not yield a global
bounded solution. The attempt-5 verifier flagged exactly this and it is **unchanged**.
(d) The one genuinely new lever is Prop 4.2: the system is now "scalar plus a slave", so
a scalar a priori bound suffices. Nothing here converts that into a theorem.

### 4.4 The blow-up probe says (E) is probably FALSE (NUMERICAL)

The probe was run expecting to support (E). It does the opposite, cleanly enough to be
worth reporting as the main open-problem news of this round.

**The family.** Markov, admissible: ᾱ = Θ((1+cos kx)/2)⁴ with k tuned to the resonance
k²T/2 = 2, β ≡ L₁, θ̄ ≡ const; Θ = 2, L₁ = 1, θ̄ = 0.3 (a larger-Θ model — the structural
caveat of attempt 2 Thm B and attempt 4 Prop 5.2 applies).

**(B1) Super-exponential growth, then death.** max ρ over the sweep:

| T | 16 | 18 | 20 | 21 | 22 | 23 | 24 | 26 | 30 |
|---|---|---|---|---|---|---|---|---|---|
| n = 670 | 14.5 | 27.3 | 78.0 | 260.1 | FAIL | FAIL | FAIL | FAIL | FAIL |
| n = 1340 | 15.7 | 31.4 | 107.7 | 1095.0 | FAIL | FAIL | FAIL | FAIL | FAIL |

The growth rate accelerates (successive ratios per unit T ≈ e^{0.32}, e^{0.53}, e^{1.2}),
far outrunning the frozen-type prediction e^{|κ|τ} = e^{0.21τ}.

**(B2) The failure time-to-maturity is Δ-stable.** "FAIL" is `ρ ≤ 0` in the *discrete*
weight — which Theorem 2.3 forbids in the continuum, so it is either a scheme breakdown or
a signal that the continuum field has ceased to exist. The failure occurs at
τ = 20.26, 20.32, 20.42, 20.64, 21.13 (n = 670) and 20.29, 20.37, 20.47, 20.68, 21.18
(n = 1340) for T = 22, 23, 24, 26, 30: **stable in Δ to 0.05 and nearly stable in T**. A
lattice artefact moves with Δ (that is exactly how attempt 5 §8.2's sub-1 ρ readings and
§3.5's own hard-switch failure behave); this does not.

**(B3) The mechanism is the second sector, isolated by two controls.**

| | T=16 | T=20 | T=22 | T=26 | T=30 |
|---|---|---|---|---|---|
| θ̄ = 0.3, **full** system, max ρ | 15.7 | 107.7 | FAIL | FAIL | FAIL |
| θ̄ = 0.3, **d-loop**, max ρ | 32.5 | 59.6 | 81.4 | 154.9 | 302.7 |
| θ̄ = 0, **full**, max ρ | 6.3 | 7.1 | 7.5 | 8.3 | 9.1 |
| θ̄ = 0, **d-loop**, max ρ | 9.3 | 10.9 | 11.6 | 13.1 | 14.6 |

With θ̄ = 0.3 the **d-loop is perfectly healthy at every horizon** (smooth exponential
growth, as attempt 5 Cor 7.2's bound ρ ≤ e^{C(T−t)} permits) while the **full system
dies**. With θ̄ = 0 the coefficient A = κ + ½θ̄βS vanishes identically — the *only* channel
through which the symmetric sector acts on the decoupled forward flow — and both systems
are bounded and grow slowly. So the blow-up is a genuine **two-sector** effect carried by
½θ̄βS, precisely the term the d-loop does not have.

**What this means, stated carefully.**
- It does **not** contradict Theorem 2.3, which is a *lower* bound (U ≤ 0, ρ ≥ 1). The
  field's sign is fine; its magnitude diverges. Attempt 5 Remark 7.3 named ρ ↑ +∞ as the
  only singular direction and excluded it *for the d-loop*; this is the full-system case
  it could not reach, and the answer looks like: it is **not** excluded.
- It does **not** produce multiplicity. Beyond τ\* the decoupling-field architecture has
  no bounded field, so attempt 5 Theorem 5.3 has no hypothesis to use — rigidity becomes
  *unaddressed*, not *false*. This is the **second** horizon-limited proof architecture
  found in this problem, after attempt 4's coercivity certificate at T_c = 36.76, and by a
  different mechanism (there the statement was still true, proved another way; here there
  is no other way on offer).
- It is **NUMERICAL**. "ρ ≤ 0 in the scheme" is not a proof of continuum blow-up. What
  raises it above a scheme complaint is the conjunction: Δ-stable failure horizon,
  super-exponential approach, and a mechanism isolated by two controls that each switch
  the effect off.
- **Priority for the next round:** decide this analytically. If (E) really fails at finite
  horizon then the residue is not "prove existence" but "replace the architecture beyond
  τ\*", and OP-A's honest status changes again.

---

## 5. What this changes in the programme

| item | status after attempt 6 |
|---|---|
| Meaning of the threshold 2: S − 2 = ŝ/e, ŝ = ΔẐ¹+ΔẐ² (Obs 1.1) | **PROVEN** — the criterion is an alignment condition, not a sector property |
| Per-type Girsanov with exogenous bounded kernels ±ᾱ (Lem 2.1) | **PROVEN** — needs only (H1) + ℍ²; no BMO, no reverse Hölder, no (H4′) |
| Decoupled forward flow is a positive exponential (Lem 2.2) | **PROVEN** — including the exact converse verification (Q) ⟹ solution of (F)+(B±) |
| **ρ ≥ 1 for the FULL two-sector adapted system, every horizon (Thm 2.3)** | **PROVEN** (under (H5)–(H6), automatic in attempt 5 Thm 5.3's class) — **closes (G1″)** |
| U = −(G¹+G²), W = G²−G¹, and the cosh/sinh single-measure form (Cor 2.3′) | **PROVEN** — new explicit representations; frozen case exact |
| \|W\| ≤ \|U\| = 2(ρ−1)/β (Thm 2.3(iv), Prop 4.2) | **PROVEN** — new a priori bound; reduces the 2-d a priori problem to a scalar one |
| No solution with ess inf ρ ∈ (0,1) (Cor 2.5) | **PROVEN** — full-system gap theorem, strictly stronger than attempt 5 Cor 2.5 |
| Excess-mass bound on (S−2)^+ = (G1″) | **DISSOLVED** — never needed; attempt 5 Cor 5.2(ii) is a lossy sufficient criterion |
| "Two mass bounds, additively" (attempt 5 §5 rem 2) | **CORRECTED** (Cor 2.6) — exactly **one**, on ᾱ⁻, as in the frozen theory |
| "S ≤ 2 is the natural conjecture", numerically supported "with a large margin" | **REFUTED** (Prop 3.3) — max S = 5.37 at resolved, Δ-converged step size on an admissible path-dependent family, unbounded as ε ↓ 0; with min ρ ≥ 1 throughout. The "large margin" was a property of the *Markov* coefficient law |
| Small-τ law S = −½∂²_x(ᾱ²)τ² + O(τ³) (Prop 3.1) | **PROVEN at expansion level** + NUMERICAL (two grids, linear-in-τ extrapolation to 0.495 vs 0.5) |
| S = 2 − (n¹+n²) and **S ≤ 2 for Markov ᾱ** by flow monotonicity (Prop 3.2) | **PROVEN on the β ≡ θ̄ ≡ 0 slice** — identifies the threshold 2 as exactly one-dimensional SDE flow monotonicity, and explains the 1.972 ceiling of every Markov family in attempts 4–6. General-β Markov version: **CONJECTURE** (≈60 configurations, never above 1.9719) |
| Truncation bootstrap for the full system (Prop 4.1) | **PROVEN** — the full-system analogue of attempt 5 Thm 3.1's device |
| Existence (E) of a bounded full-system decoupling field with ρ > 0 | **OPEN — the ONLY residue at the symmetric freeze — and §4.4's evidence points to (E) being FALSE beyond a finite τ\* ≈ 21 on an admissible Markov family** |
| Blow-up ρ ↑ ∞ of the FULL field at finite horizon, via the ½θ̄βS channel (§4.4) | **NUMERICAL** — Δ-stable failure horizon, super-exponential approach, mechanism isolated by two controls (d-loop healthy; θ̄ = 0 removes it). Not a proof, and not a multiplicity |
| Attempt 5 Thms 2.2, 3.1, 4.1, 5.1, 5.3, Cor 2.5, Prop 7.1; attempts 1–4 theorems | **all stand**; attempt 5 Cor 5.2 is bypassed, not contradicted |
| G2 / G2-M, N ≥ 3, **attempt 2 §4.4's** borderline sliver, the asymmetric freeze, OP-B | **untouched** |

**What attempt 6 does NOT do.**
- It does not prove existence (E), and §4.4's evidence is that (E) is probably false at
  large horizon. **OP-A is not resolved**, and its residue has changed shape rather than
  shrunk to nothing: the honest statement is now "the sign question is settled; the
  architecture caps out at a finite horizon and needs replacing there".
- It does not decide whether rigidity itself survives past that cap — no multiplicity is
  constructed, and none is visible.
- It does not touch the asymmetric freeze point (attempt 4 Cor 2.4 is the only result
  there), N ≥ 3, G2, **attempt 2 §4.4's** borderline sliver, or OP-B. (Note the numbering
  clash: "§4.4" below means *this* note's §4.4 unless attempt 2 is named.)
- It makes **no** claim that the coefficient families of §3/§6 are generated by an actual
  pair of [QZ] equilibria; the scope caveat of attempt 2 Thm B and attempt 4 Prop 5.2
  applies verbatim, and cuts the favourable way for §2 (the positive results hold on the
  whole structural range) and the unfavourable way for §3 (the large-S families are
  exhibited in the structural ranges of larger-Θ models, as in attempt 2 Thm B).
- It does not prove uniqueness of the Riccati solution.

---

## 6. Numerics

Seven new scripts; the discrete Riccati sweep is attempt 5's
(`riccati_rho_markov.py::full`), re-derived and re-implemented here, with the node
quadratic solved exactly and the branch fixed by continuity as β → 0.

### 6.1 The two-measure representation (`g1pp_twomeasure.py`) — the direct test of Thm 2.3

U and W are computed twice by **completely different recursions**: (a) the nonlinear
Riccati backward sweep; (b) two **linear** backward sweeps for G¹, G² under the tilted
one-step probabilities p^± = ½(1 ± ε_iᾱ√Δ) carrying the one-step flow factor
Φ^± = 1 ± ½βD√Δ − AΔ. Then Thm 2.3 predicts U = −(G¹+G²), W = G²−G¹.

| configuration | n | max\|U_ric − U_2meas\| | max\|W_ric − W_2meas\| |
|---|---|---|---|
| cos-mode Θ=1, L₁=1, θ̄=0.6, T=4 | 100 | 6.832e−2 | 1.518e−2 |
| " | 200 | 3.411e−2 | 7.875e−3 |
| " | 400 | 1.704e−2 | 4.033e−3 |
| " | 800 | 8.519e−3 | 2.050e−3 |
| " | 1600 | 4.259e−3 | 1.038e−3 |

The error **halves at every refinement** — clean O(Δ), the discretisation order of the
Euler flow factor. Same test on random Markov-adapted coefficients (Θ, L₁ ≤ 5, T ≤ 3,
n = 400–600): 1.4e−3 … 2.0e−2 for U and 5.2e−5 … 8.2e−4 for W. Frozen control
(D ≡ 0, Φ deterministic): W agrees to 6.7e−16 / 8.0e−15 — machine precision, since both
sides are identically 0 there, and U to O(Δ).

In **every** run of every script: **max U ≤ 0**, **min G^i ≥ 0**, **max(|W| − |U|) ≤ 0** —
the three sign predictions of Theorem 2.3, over several million tree nodes.

### 6.2 The smooth-coefficient lab (`g1pp_smooth_S.py`)

- **E1 frozen validation.** S ∈ [0, 0] and max|W| = 0 **exactly** (0.000e+00) at
  (ᾱ,β,θ̄) = (0.7,0.9,−0.4), T=3 and (0.5,1.0,0.8), T=6 — Prop 6.1(i) of attempt 4 and
  Remark 2.4 above.
- **E2 small-τ law.** See §3.1.
- **E3 resonance scan.** Peak at y = k²T/2 ∈ [1.2, 1.5] as predicted; max S = 0.620
  (Θ=1,T=4), 0.858 (Θ=1,T=10), 1.233 (Θ=2,T=4); min ρ = 1.000000 and max U ≤ 0 in all.
- **E4 Δ-refinement** at (Θ,L₁,T,y) = (1,1,10,1.5), n = 200…3200: max S =
  0.842937, 0.844394, 0.845119, 0.845481, 0.845662 — converged to 3 digits, i.e. these
  are continuum values, not lattice artefacts.
- **E5 ρ-hunt** over (Θ,L₁,T) ∈ {1,2,3}×{1,2,5}×{6,10,20} at n = 1600: **min ρ =
  1.00000000 in every case**, max U ≤ 0, while max S ranges 0.35–1.38.

### 6.3 How large S gets, and the blow-up probe (`g1pp_Smax_blowup.py`)

- **S1** (profile sharpness ᾱ = Θ((1+cos kx)/2)^p, L₁ = 0.5): max S = 1.75 (Θ=2,T=10),
  1.89 (Θ=3,T=10), 1.93 (Θ=3,T=20) — versus attempt 5's best resolved 0.72. min ρ =
  1.000000 throughout.
- **S2** (larger Θ): 1.9251, 1.9478, 1.9579, 1.9686, 1.9642, **1.9719** at
  Θ = 3, 4, 5, 5, 5, 8 with T = 20–40 — a ceiling at 2, never crossed by any Markov
  family, as Proposition 3.2 requires. min ρ = 1.000000000 and max U ≤ −1e−23 in all.
- **S3** (Δ-refinement of the best Markov configuration, Θ=5, L₁=0.5, T=20, p=4):
  max S = 1.937375, 1.936878, 1.936628, 1.936503, 1.936440 at n = 500…8000 — converged to
  6 digits, a continuum value, **and below 2**.
- **S4** (horizon blow-up probe) and its follow-ups `g1pp_S5_refine.py`, `g1pp_blowup.py`:
  see §4.4 — the round's main open-problem finding, and a reversal of what the probe was
  expected to show.
- **S5** (adversarial hill-climb over a clipped 6-term Fourier profile, Θ=4, L₁=0.5,
  T=20, n=700): best max S = **2.2411** with min ρ = 1.0000000000 — a *Markov* family
  above 2, which would refute the general-β conjecture of §3.4 if it survived refinement.
  Resolved in §3.6: it **survives** refinement (→ ≈2.21), refuting the general-β Markov
  version of Proposition 3.2.

### 6.4 The path-dependent family (`g1pp_pathdep_S.py`)

Numbers in §3.5. The three points that matter: (a) **max S = 5.37 survives Δ-refinement
over a 16× range of step sizes**, unlike every S > 2 reading in attempt 5; (b) the
**Markov control with the identical profile stays at 1.22**, isolating path-dependence
as the mechanism rather than sharpness, Θ, or the horizon; (c) **min ρ ≥ 1 in every
run**, including those with S ≈ 7.

### 6.6 Monte Carlo of the cosh/sinh form (`g1pp_cosh_mc.py`) — a third route

On the β ≡ θ̄ ≡ 0 slice, Φ ≡ 1 and Corollary 2.3′ becomes a pure Brownian functional
expectation: no BSDE, no tree, no measure change, no shared code with either sweep.
4·10⁵ paths, 800 steps, against the Riccati sweep at n = 1200
(ᾱ = Θ(1+cos k(x − shift))/2):

| Θ, k, T, shift | U (sweep) | U (MC ± s.e.) | W (sweep) | W (MC ± s.e.) |
|---|---|---|---|---|
| 1, 0.8, 2, 0 | −3.149909 | −3.149550 ± 0.000708 (0.51 sd) | 0 | +0.000539 ± 0.002764 |
| 1, 0.5, 4, 0 | −6.068989 | −6.070934 ± 0.003936 (0.49 sd) | 0 | −0.006546 ± 0.007753 |
| 1, 0.8, 2, 1.0 | −2.852533 | −2.851808 ± 0.001603 (0.45 sd) | −0.449723 | −0.448664 ± 0.002660 (0.40 sd) |
| 2, 0.6, 3, 1.3 | −6.965234 | −6.961786 ± 0.020355 (0.17 sd) | −1.727350 | −1.738926 ± 0.022137 (0.52 sd) |
| 1, 1.5, 2, 0.7 | −2.217795 | −2.216700 ± 0.001274 (0.86 sd) | −0.313528 | −0.311402 ± 0.001705 (1.25 sd) |

Every entry is within 1.3 standard errors. The `shift = 0` rows test only the cosh
formula (with ᾱ even, W(t,0) = 0 by mirror symmetry since G¹ = G² there — the sinh half
is vacuous, which is why the shifted profiles were added).

### 6.5 Honest notes on the numerics

- The true supremum of S over adapted families is not computed; §3.5 exhibits a family
  with S unbounded as ε ↓ 0, not the extremal one.
- The first attempt at the *hard* switch ᾱ_t = Θ1_{t≥t₁}1_{B_{t₁}<0} **failed at every
  step size** because the node quadratic loses its real root when û²Δ ≳ ρ̄², and here
  û ~ Θ(T−t₁)/√Δ makes û²Δ = O(1) independent of Δ. This is a genuine limitation of the
  binomial scheme, honestly reported: it is why §3.5 uses the smoothed profile G, for
  which û is bounded and the scheme converges. It is also a caution about attempt 5's
  §8.2 diagnosis — "the discrete quadratic loses its real root exactly when û²Δ ≳ ρ̄²" is
  correct, but the inference that all such failures are refinable artefacts is not: here
  the failure is Δ-independent and signals a genuinely unbounded û.
- The §4.4 blow-up evidence is **against** (E), not for it, and is confined to one Markov
  family at Θ = 2, L₁ = 1, θ̄ = 0.3. It cannot *decide* (E): a discrete ρ ≤ 0 is not a
  proof of continuum blow-up. What it does establish is where to look and what the
  mechanism is (the ½θ̄βS channel).
- No adversarial search for ρ < 1 was run this round: after Theorem 2.3 it would be a
  search for a counterexample to a theorem. Attempt 5's searches (which found none)
  stand, and the path-dependent family of §3.5 — the one place where the old criterion
  fails badly — has min ρ ≥ 1.

---

## 7. Verification checklist for the adversarial pass

1. **Observation 1.1.** Check S − 2 = ŝ/e with ŝ = s − 2e = ΔẐ¹ + ΔẐ² against attempt 2
   §1.1's ΔẐ^i = ΔZ^i − e, and that (B−)'s driver is −ᾱŝ.
2. **Lemma 2.0.** Re-derive (BY^i) from (B±) by ½[(B+) ± (B−)] and confirm it is
   attempt 1 §3's per-type system (i.e. that the basis change is an involution, not a new
   modelling choice). Confirm Remark 2.0′ correctly represents the attempt-2 verifier's
   finding rather than contradicting it.
3. **Lemma 2.1.** This is the load-bearing step. Check: |α^i| ≤ Θ ⟹ Novikov for every
   p ⟹ ℰ^i_T ∈ L^p ∀p; the rewriting dΔY^i = α^i e dr + ΔZ^i dB^i (note it uses
   ΔẐ^i = ΔZ^i − e and nothing else); the true-martingale argument via BDG + Cauchy–Schwarz
   under (H4) only. **Challenge specifically**: is any adaptedness or determinism used?
   (It should not be.) Does the argument secretly need the two measures to be the same?
   (It should not — the two equations are handled independently.)
4. **Lemma 2.2.** Re-derive the four matchings (F), (B−) drift, (B−) integrand,
   (B+) drift, (B+) integrand term by term. The one non-obvious algebraic step is
   ½βDU + û = ûV = D, i.e. û(½βUV + 1) = ûV, which uses ρ = 1 − ½βU. Check (H5) is
   exactly what makes the exponential well-defined and non-vanishing.
5. **Theorem 2.3.** Check that the proof takes an arbitrary Riccati solution and an
   arbitrary t, and that the x = 1 normalisation is legitimate (homogeneity). Check the
   sign bookkeeping α² = −ᾱ ⟹ ΔY²_t = +G²_t. Check (iv) follows from G^i ≥ 0 alone.
   **Challenge circularity**: Lemma 2.2 builds a solution *from* the Riccati field and
   Lemma 2.1 is applied *to* that solution — confirm no step assumes what is proved.
   Confirm Remark 2.4's frozen specialisation by hand and against E1.
6. **Corollary 2.3′.** Re-derive the tower-property step
   𝔼^{ℚ_i}_t[∫ᾱΦ] = 𝔼_t[∫(ℰ^i_v/ℰ^i_t)ᾱΦ] (needs ℰ^i a ℙ-martingale and Fubini) and the
   identity ℰ¹_v/ℰ¹_t + ℰ²_v/ℰ²_t = 2e^{−½∫ᾱ²}cosh(∫ᾱdB). Check
   𝔼[e^{−½∫ᾱ²}cosh(∫ᾱdB)] = 1 for deterministic ᾱ. The Monte-Carlo check of §6.6 is the
   third independent route; re-run it at a fresh seed, and check the *asymmetric* profiles
   in particular — with an even ᾱ, W(t,0) = 0 by mirror symmetry (G¹ = G²) and the sinh
   half of the test is vacuous.
7. **Corollary 2.5 / 2.6.** Check Cor 2.5 uses only ess inf ρ > 0. Check Cor 2.6's split
   and that the frozen specialisation recovers attempt 3 Prop 7.1's threshold
   ∫ᾱ⁻ < e^{−K̄T}/L₁ exactly (Φ = e^{−∫κ}, ℚ_i-expectations trivial).
8. **Proposition 3.1.** Re-derive the expansion independently (the trap is that
   W = O(τ²), not O(τ), because its source ᾱU_xV vanishes at τ = 0). Confirm β and θ̄ do
   not enter at leading order. Re-run E2 on a fresh model where the predicted sign is
   **opposite** (e.g. ᾱ² convex at the test point) — that falsification test was **not**
   run here and is the highest-value check on §3.
9. **§3.3–§3.5.** Re-derive the p/q diagonalisation at β = 0 and check it is
   Theorem 2.3's Feynman–Kac shadow (drifts ±ᾱ = the Girsanov kernels; Φ ≡ 1). Re-derive
   the single-mode closed form and its maximiser y ≈ 1.5, value 0.412Θ²τ; check the note
   does not overclaim it (the measured values saturate well below).
   **Proposition 3.2 is the second load-bearing proof.** Re-derive (i) — in particular
   G¹ = N¹ − B and G² = −(N² − B), and p̂ = 2 − 2n¹, q̂ = 2n² − 2 from
   dN^i = n^i(dB − ε_iᾱdt) — and check S = ½(p̂ − q̂) uses λ ≡ 0. For (ii) check that
   n^i = ∂_xv^i really is the ℚ_i-integrand (B is the ℚ_i-diffusion X^i) and that flow
   monotonicity is being used legitimately (Lipschitz drift; for merely measurable
   bounded ᾱ the statement needs an approximation argument — flagged). Independently
   verify the PDE version (r = p_x − 2 solves a linear homogeneous parabolic equation with
   r(0,·) = −2). **Then check Prop 3.3's family really is admissible and really is not
   Markov in (t,B_t)**, that the [t₁,T] field is the frozen one (û ≡ ŵ ≡ 0 because U is
   ℱ_{t₁}-measurable × deterministic there), and re-run both `g1pp_pathdep_S.py` E2 and
   the E3 Markov control — the *contrast* between them, not the absolute number, is the
   claim.
10. **Proposition 4.1.** Check that β·χ(U) is progressively measurable and in [0, L₁],
    and that substituting it *everywhere including in κ* is what makes (Q̃) an instance
    of (Q). Check the bootstrap is not circular.
10a. **§4.4 — the blow-up, which is the round's most consequential *numerical* claim and
    the one most likely to be wrong.** Re-run `g1pp_blowup.py` at a third resolution and
    check (i) the failure time-to-maturity really is Δ-stable (if it moves with Δ, the
    finding collapses to a scheme artefact and §4.4 must be withdrawn), (ii) the
    super-exponential approach is not just the frozen e^{|κ|τ} growth in disguise
    (|κ| = 0.21 here, so e^{|κ|τ} would give ≈ e^{0.21} = 1.23 per unit T; the measured
    ratios are 1.88, 2.86, 3.30 per unit T and rising), (iii) both controls — d-loop
    healthy, θ̄ = 0 healthy — reproduce. Then attack it analytically: the natural question
    is whether the scalar Riccati-type bound of attempt 5 Cor 7.2 (V ≥ e^{−C(T−t)}) has
    *any* analogue once A carries ½θ̄βS, or whether the S-feedback genuinely destroys it.

11. **Numerics.** Re-run all seven scripts. Priorities: (a) confirm the O(Δ) halving in
    `g1pp_twomeasure.py` E1 at a fresh seed and a third coefficient law — this is the
    only direct numerical test of §2; (b) run the §3.1 falsification test of item 8;
    (c) push S beyond 2 (or fail to) at resolved Δ — after Theorem 2.3 this decides only
    whether Cor 5.2 was lossy, not whether ρ ≥ 1; (d) extend the §4.4 blow-up probe to
    other (Θ, L₁, θ̄) and to non-Markov fields — is τ\* a function of ΘL₁ alone, as T_c and
    attempt 2's resonance horizon both were? (e) check §3.6's ≈2.21 at a fourth
    resolution and a fresh optimiser seed.
12. **Literature.** The per-type linearisation is the standard "driver linear in z ⟹
    Girsanov" device; what should be checked is whether the *combination* (exogenous
    per-component measure changes + positivity of the decoupling flow) is recorded
    anywhere for linear FBSDEs with random coefficients — the natural places are Yong
    (*PTRF* 2006), Ma–Wu–Zhang–Zhang (*AAP* 2015), Fromm–Imkeller (decoupling fields),
    and the stochastic-LQ Riccati literature (Bismut, Peng *SICON* 1992, Tang *SICON*
    2003, Kohlmann–Tang *SPA* 2002). The claim of novelty here is deliberately modest:
    the device is standard in kind; what is new is that it settles (G1″).
