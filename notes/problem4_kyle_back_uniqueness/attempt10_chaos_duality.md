# Problem 4, Attempt 10 — finite-chaos rigidity beyond τ\*, and the adjoint (dual) linear system

**Date:** 2026-08-15. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in attempts 1–9.
Code (all new this round, in `research/problem4_kyle_back/`): `a10_symbolic.py` (sympy
machine checks S1–S3 of the duality pairing, the adjoint Riccati system, and the involution
→ output reproduced below), `a10_chaos_walsh.py` + `a10_chaos_check.py` +
`a10_chaos_correction.py` (Walsh-chaos spectrum of the near-kernel vector, its validation,
and the profile of its non-deterministic correction → `a10_chaos_walsh_out.txt`,
`a10_chaos_check_out.txt`, `a10_chaos_correction_out.txt`; the n=8 numbers quoted in §5 are
in the first and third of these files alongside n=10, not a separate file).

**Task, as set for this round.** Nine rounds have approached OP-A almost entirely through
the decoupling-field/Riccati architecture, which is now proven horizon-capped as a matter
of the object (attempts 7–8), with what happens beyond τ\*(family) genuinely open: attempt
8 Theorem 5.1's three-way dichotomy — (i) a nonzero kernel `𝒦_t ≠ {0}` (genuine
multiplicity), (ii) inhomogeneous unsolvability (no information), (iii) a pure regularity
failure of the reconstructed field — is undecided, with attempt 9 supplying numerical
(resolution-limited) evidence leaning away from (i). The brief: find a genuinely new
technique or framing, not an incremental extension of round 9's numerics.

**Directions actually pursued: (c) and (f) of the brief, plus the mandated literature
checks for (d) and (e).** Two new tools, neither previously used anywhere in this thread:

- **Wiener-chaos grading** (direction (c)'s Malliavin-adjacent toolbox): the staged
  structure of attempt 7's own blow-up family, through attempt 9's Theorem R.1, reduces
  the kernel question to a constant-coefficient problem with a *multiplicative random
  boundary weight* `U_F(B_{t1})` — and multiplication by a non-polynomial function is
  chaos-*unbounded*, while every other operation in the system shifts chaos by at most
  one. That mismatch is a rigidity mechanism, and it closes (§3).
- **An exact duality**: the linearised system has an adjoint linear FBSDE with forward and
  backward dimensions swapped, an exact martingale pairing, its own Riccati system (Q\*),
  and — the structural surprise — (Q\*) is the image of (Q) under global negation, with
  the *same* singular weight ρ (§4). All three algebraic claims are machine-checked.

---

## 0. Summary of results

1. **(Theorem C — finite-chaos rigidity beyond τ\*; PROVEN.)** For attempt 7's staged
   blow-up family (the only family on which the field's failure has been *proven* to hold
   in every solution class — attempt 8 Corollary 2.6 — as opposed to the additional
   Markov-throughout families of attempt 7 §3/§4.4 where blow-up is numerical/PDE evidence
   only; Theorem R.1's reduction, and hence Theorem C, is specific to the staged
   construction and does not apply to those other families), at **every** horizon `T` — including `T > τ\* ≈ 3.07`, where the decoupling field
   provably does not exist in any solution class (attempt 8 Corollary 2.6) — every kernel
   element `y ∈ 𝒦₀` whose `(d, s)` restricted to stage 1 lies in a **finite Wiener chaos**
   is identically zero. No smallness in the chaos order `N`, no sign hypothesis beyond the
   family's own `(H2)–(H3)`. This is the **first proven no-multiplicity statement at any
   horizon beyond the blow-up** in this thread. Mechanism: attempt 9's Theorem R.1 reduces
   `𝒦₀` to a stage-1 problem whose *only* non-deterministic ingredient is the
   multiplicative boundary weight `U_F(B_{t1})`; the system's own operations move chaos
   degree by at most one, while multiplication by the (bounded, continuous, periodic,
   non-constant, hence non-polynomial) function `U_F` maps every nonzero finite-chaos
   variable *out* of finite chaos — forcing `e(t1) = 0`, after which attempt 2's Theorem A
   (deterministic-coefficient rigidity, all horizons) finishes stage 1 and the stage-2
   field (R.1) finishes the rest.

2. **(Consequence for the conjugate-point dichotomy — PROVEN, and sharper than round 9's
   numerical lean.)** In the finite-dimensional (ODE) analogue that attempt 8 §5.3
   identified as the reason to *expect* multiplicity at τ\*, the conjugate-point kernel is
   a **deterministic** function of time — chaos order zero. Attempt 2's Theorem B, the only
   genuine multiplicity construction anywhere in this thread, exhibits this deterministic
   case (chaos ≤ 1) as its headline instance, though it also allows a non-deterministic
   adapted `d̄` in a special sub-case (§3.3's R3 gives the corrected picture — the relevant
   invariant is the sign hypothesis, not chaos order). Theorem C proves that kernels of
   *any* finite-chaos type — **cannot exist for the blow-up family at any horizon**, under
   that family's own no-bluffing signs. So: if the τ\* crossing is a conjugate point at
   all, its kernel must be an infinite-chaos object with no finite-dimensional counterpart,
   and — since Theorem B's own kernels (finite- or infinite-chaos) all require a sign
   violation this family does not have — no analogue in the one known multiplicity
   mechanism either.
   The naive finite-dimensional transfer is not merely "not automatic" (attempt 9 §3): its
   *conclusion in the form it holds finite-dimensionally* is now refuted for this family.

3. **(The adjoint system and the duality pairing — PROVEN, machine-checked.)** §4 derives
   the adjoint linear FBSDE of `(F)+(B−)+(B+)`: two *forward* martingale components
   `(q₁, q₂)` dual to `(δ_Y, σ_Y)` and one *backward* component `p` dual to `e`, with
   `dq₁ = (ᾱq₂ − ½βP)dB`, `dq₂ = (½θ̄βp + ᾱq₁)dB`, `dp = (κp − 2ᾱq₁)dt + P dB`. The
   bilinear form `S := pe + q₁δ_Y + q₂σ_Y` has **identically vanishing drift** (sympy
   check S1: exact cancellation in all jet variables), so `S` is a martingale under stated
   integrability (Theorem D.2), giving an exact two-point pairing between primal data
   `(e_t; δ_Y(T), σ_Y(T))` and adjoint data `(q(t); p_T)`.

4. **(The adjoint Riccati system and the involution — PROVEN, machine-checked.)** The
   decoupling ansatz `p = m₁q₁ + m₂q₂` yields a Riccati system (Q\*) (sympy check S2), and
   **(Q\*) is exactly the image of (Q) under `(U, W, û, ŵ) ↦ (−U, −W, −û, −ŵ)`, with the
   same weight `ρ\* = ρ`** (sympy check S3; the one non-trivial cancellation is attempt 6
   Lemma 2.2's identity `û + λU = ûV`). Consequences, each one line via the involution +
   attempt 8's Theorem 2.4/Corollary 2.6: the adjoint field exists iff the primal field
   exists; the adjoint Riccati solution is unique whenever it exists; beyond τ\* no
   admissible adjoint field exists in any solution class. **The τ\*-cap is self-dual: there
   is no "adjoint rescue" of the architecture.**

5. **(Adjoint rigidity below τ\*, and a certificate format for case (ii) — PROVEN.)**
   Whenever the (primal) field exists, every bounded adjoint solution with `q(t) = 0`,
   `p_T = 0` vanishes (Theorem D.5 — proof via the pairing against field-generated primal
   solutions; no sign hypothesis). Dually, the pairing turns attempt 8's case (ii) into a
   **certifiable** statement (Corollary D.3): one bounded adjoint kernel element with
   `p₀ ≠ 0`, exhibited beyond τ\*, would *prove* the inhomogeneous problem unsolvable.
   This gives the dichotomy an exactly symmetric functional-analytic shape it did not
   have: below τ\*, both kernels are trivial and both problems solvable; beyond τ\*, the
   possibilities are: primal kernel (multiplicity), adjoint kernel (certified case (ii)),
   or neither (an "essential", non-kernel failure — branch (iii)'s shape).

6. **(Numerics — NUMERICAL, new diagnostic, and a clean synthesis with Theorem C.)** The
   Walsh-chaos spectrum (the discrete chaos grading on the tree) of attempt 9's near-kernel
   vector shows: **the minimal singular direction at `L = L\*` is a *deterministic*
   (Walsh-degree-0) process** to relative energy `3.5·10⁻⁶` (main family, n = 10; control:
   `1.9·10⁻⁹`), with the tiny remainder a boundary layer at the leaf transition (72% of
   the correction's energy in the last level, peak at Walsh degree 2), and **no migration
   of mass to higher chaos under refinement** (correction energy `3.1·10⁻⁶ → 3.5·10⁻⁶`
   from n = 8 to n = 10 — flat). Combined with Theorem C this is the sharpest evidence yet
   against branch (i): *the direction in which the discrete operator is nearly singular is
   exactly the direction in which the continuum operator provably has no kernel*; a genuine
   continuum kernel would require the discrete near-kernel's chaos mass to escape to
   unbounded degree as n → ∞, and it shows no sign of moving at all.

7. **(Literature checks (d), (e) — done, nothing to incorporate.)** §2 reports: the only
   substantive [QZ] follow-ups to date (Qiao–Xia 2026 on dynamic legal risk, which adopts
   [QZ]'s weak formulation) explicitly disclaim existence/uniqueness guarantees for their
   coupled systems and contain no beyond-small-time or blow-up analysis; a fresh search of
   the 2024–2026 stochastic-Riccati/indefinite-LQ literature (Sun–Yong-adjacent
   "equilibrium Riccati" line included) again finds sufficient-condition results only — no
   blow-up ⟺ kernel transfer theorem. Attempt 9 §2's conclusion stands.

**Nothing in attempts 1–9 is refuted.** Theorem C strictly sharpens round 9's numerical
lean into a theorem *on the finite-chaos sector*; the duality is new structure. **OP-A
remains open** — see §6 for the honest account of exactly what is and is not closed.

---

## 1. Setup — recap and standing objects

Attempt 7/8 §1.1 at the `N = 2` symmetric freeze (`b₀ = 0`), in
`e := v·ΔX`, `d := ΔZ¹−ΔZ²`, `s := ΔZ¹+ΔZ²`, `δ_Y := ΔY¹−ΔY²`, `σ_Y := ΔY¹+ΔY²`:

> **(F)**  `de = ½β d dB − (κe + ½θ̄β s) dt`
> **(B−)** `dδ_Y = −ᾱ(s − 2e) dt + d dB`,  `δ_Y(T) = 0`
> **(B+)** `dσ_Y = −ᾱ d dt + s dB`,  `σ_Y(T) = 0`,  `κ := θ̄(θ̄ − β)`,

hypotheses (H1)–(H4) as in attempt 8 §1.1; `𝒦_t` := (H4)-solutions on `[t,T]` with
`e_t = 0` and zero terminal (attempt 8 Def./Thm 5.1). The filtration is the augmented
Brownian one; `ℱ₀` is trivial.

**The staged family** (attempt 7 Lemma 5.1 / Theorem 5.2; the round-9 baseline):
constants `a = 2, b = 4, θ = 1` (`Θ = 2`, `L₁ = 4`, `κ = −3`), wavenumber `k = 1.4`,
profile `V₀(x) = v₀(1 + η cos kx)` with `v₀ = 10⁻²`, `η = 0.3`, stage boundary
`t1 = T − τ₂`, `τ₂ = 1.5`; the Markov field blows up at `τ\* ≈ 3.07`, and by attempt 8
Corollary 2.6 no admissible Riccati solution exists on `[0,T]` for `T > τ\*` in any class.

**Theorem R.1** (attempt 9, adversarially CONFIRMED on this branch): for `t < t1`, `𝒦_t`
is in exact bijection (by restriction) with

> `𝒦_t^{(1)} := {(H4)-solutions of (F)+(B±) on [t, t1], coefficients the deterministic`
> `constants (a, b, θ), e_t = 0, boundary δ_Y(t1) = U_F(B_{t1})·e(t1), σ_Y(t1) = 0}`,

where `U_F(x) := −2(1/V₀(x) − 1)/b` is the closed-form frozen field applied to the
manufactured profile. Everything in §3 runs through this reduction; everything in §4 is
independent of it.

---

## 2. Literature checks (directions (d) and (e) of the brief)

Searched this round (WebSearch + WebFetch, arXiv HTML/abstract level; specifics in the
citations section):

**(e) [QZ] and its follow-ups.** [QZ] (arXiv:2506.12281) has begun to be cited. The one
substantive follow-up found that *uses* its machinery is Qiao–Xia, *Insider and stealth
trading with dynamic legal risk* (arXiv:2605.27684, 2026), which adopts [QZ]'s weak
formulation ("alternative formulation") and extends it to prosecution risk via Cox
processes. On the questions of this thread it is explicitly empty-handed: its own Remark
3.6 states that "because the resulting admissibility set … is noncompact, neither existence
nor the uniqueness of an optimal control can be guaranteed in general", its equilibrium
characterisation is via "convoluted fixed-point systems" with "no guarantee in general" of
existence or uniqueness, and it contains **no** well-posedness-horizon or blow-up analysis.
Nothing to incorporate; no statement about behaviour beyond [QZ]'s small-time horizon
exists anywhere in the citing literature found.

**(d) Stochastic Riccati blow-up vs. LQ/FBSDE solvability, 2024–2026.** A fresh search
(including the "equilibrium Riccati equations: a direct approach" line, arXiv:2410.06090,
and the recent SLQ surveys) confirms attempt 9 §2's reading: the genuinely indefinite /
random-coefficient case continues to be handled by *sufficient* conditions (subsolution
methods, direct constructions for special structures); no necessary-and-sufficient
condition, and in particular **no theorem linking Riccati escape to a kernel of the
associated linear Hamiltonian system**, is on record for this class. The transfer question
remains open mathematics, not an overlooked citation — which is consistent with, and part
of the motivation for, attacking it by the family-specific structural route of §3 instead.

---

## 3. Theorem C — finite-chaos rigidity beyond τ\*

### 3.1 The chaos toolkit

Work on `[0, t1]` with the Wiener space of `(B_u)_{u ≤ t1}`; let `ℋ_n` denote the `n`-th
Wiener chaos and `𝒞_N := ⊕_{n=0}^{N} ℋ_n` (a closed subspace of `L²(ℱ_{t1})`). Call an
adapted process `h ∈ ℍ²(0,t1)` *of chaos order ≤ N* if `h_u ∈ 𝒞_N` for a.e. `u`.

**Lemma C.1 (chaos bookkeeping — PROVEN).** Let `h` be adapted, `∈ ℍ²(0,t1)`, of chaos
order ≤ N, and `f : [0,t1]² → ℝ` bounded measurable deterministic. Then for every
`t ≤ t1`:
(i) `∫₀ᵗ f(u,t) h_u dB_u ∈ 𝒞_{N+1}`;  (ii) `∫₀ᵗ f(u,t) h_u du ∈ 𝒞_N`.

*Proof.* (ii): `𝒞_N` is a closed subspace of `L²`; the Bochner integral of a
`𝒞_N`-valued integrable function stays in `𝒞_N`. (i): expand `h_u = Σ_{n≤N} I_n(g_n(·,u))`
with symmetric kernels supported (by adaptedness) in `{u₁,…,u_n ≤ u}`; then
`∫₀ᵗ f(u,t)h_u dB_u = Σ_{n≤N} I_{n+1}(ĝ_{n+1})` with `ĝ_{n+1}` the symmetrisation of
`g_n(u₁,…,u_n, u)f(u,t)𝟙_{u≤t}` — the standard one-degree shift of the Itô integral
(e.g. Nualart, *The Malliavin Calculus and Related Topics*, §1.1.2); each term lies in
`ℋ_{n+1}`, and the sum is finite. ∎

**Lemma C.2 (tensor splitting over `B_{t1}` ⊥ bridge — PROVEN-modulo cited-standard).**
Let `A := span{𝟙_{[0,t1]}} ⊂ L²[0,t1]` (so the Gaussian variable of `A` is `B_{t1}`) and
`A^⊥` its orthogonal complement (the bridge directions); the σ-fields `σ(B_{t1})` and
`ℬ := σ(∫ f dB : f ∈ A^⊥)` are independent and jointly generate `ℱ_{t1}`. The chaos
decomposition tensorises: `ℋ_m = ⊕_{i+j=m} ℋ_i(A)·ℋ_j(A^⊥)`, where
`ℋ_i(A) = span{He_i(B_{t1}/√t1)}` (Hermite). Consequently, fixing an orthonormal basis
`{Ξ_j}` of `L²(ℬ)` whose elements have definite `A^⊥`-chaos degree `deg_j`, every
`X ∈ L²(ℱ_{t1})` decomposes as `X = Σ_j F_j(B_{t1}) Ξ_j` with
`F_j(B_{t1}) = 𝔼[X Ξ_j | B_{t1}]`, and:

> `X ∈ 𝒞_M  ⟺  for every j, F_j is a polynomial of degree ≤ M − deg_j`
> `(and F_j = 0 whenever deg_j > M).`

*Proof.* Independence of `B_{t1}` and the bridge integrals: uncorrelated jointly Gaussian.
The tensorisation of chaos over an orthogonal splitting of the first Gaussian space is
standard (Janson, *Gaussian Hilbert Spaces*, Thm 4.5 / the Fock-space factorisation
`Γ(A ⊕ A^⊥) = Γ(A) ⊗ Γ(A^⊥)`); `ℋ_i` of a one-dimensional Gaussian space is spanned by the
`i`-th Hermite polynomial of its normalised variable, and `L²(σ(B_{t1})) = ⊕_i ℋ_i(A)`
with `⊕_{i≤K} ℋ_i(A)` = polynomials in `B_{t1}` of degree ≤ K. `F_j = 𝔼[XΞ_j|B_{t1}]`
follows from independence and orthonormality of `{Ξ_j}`. The displayed equivalence is then
the projection of the tensor grading onto `span{Ξ_j}`. ∎

**Lemma C.3 (non-polynomial multiplier — PROVEN).** Let `g : ℝ → ℝ` be bounded,
continuous, periodic and non-constant. If `F` is a polynomial and `g·F` agrees
Lebesgue-a.e. with a polynomial, then `F ≡ 0`.

*Proof.* Suppose `F ≢ 0` and `gF = Q` a.e. with `Q` a polynomial; by continuity of `gF`
and `Q`, `gF = Q` everywhere, so `g = Q/F` off the (finitely many) zeros of `F`. The
rational function `Q/F` has a limit `L ∈ ℝ ∪ {±∞}` as `x → +∞`; since `g` is bounded,
`L` is finite. Pick `x₀, x₁` with `g(x₀) ≠ g(x₁)` (non-constant) and let `τ` be a period;
along `x₀ + mτ` and `x₁ + mτ` (avoiding the finitely many zeros of `F`) the values of `g`
are constantly `g(x₀)` and `g(x₁)`, yet both sequences must converge to `L`.
Contradiction. ∎

### 3.2 The theorem

**Theorem C (finite-chaos rigidity at every horizon — PROVEN).** Fix the staged family of
§1 with any admissible parameters (`a ≥ 0`, `b > 0`, `θ` arbitrary, `v₀ ∈ (0,1]`,
`0 < η < 1` — so that `V₀ > 0` and `U_F` is bounded, continuous, periodic and
non-constant), any `0 < t1 < T`, and **any horizon `T`** — in particular `T > τ\*`, where
no decoupling field exists in any solution class. Let `y = (e, δ_Y, σ_Y, d, s) ∈ 𝒦₀` and
suppose the restriction of `(d, s)` to `[0, t1]` has finite chaos order (some `N < ∞`).
Then `y ≡ 0`.

*Proof.* **Step 1 (reduction).** By Theorem R.1 (with `t = 0`), the restriction
`y|_{[0,t1]}` lies in `𝒦₀^{(1)}`: it solves (F)+(B±) on `[0,t1]` with the deterministic
constants `(a,b,θ)`, `e₀ = 0`, and boundary conditions
`δ_Y(t1) = g·e(t1)`, `σ_Y(t1) = 0`, where `g := U_F(B_{t1})`.

**Step 2 (chaos of `e(t1)` and `δ_Y(t1)`).** Itô on `e^{κt}e_t` gives the pathwise
variation-of-constants formula (κ constant; same computation as attempt 2 §2 Step 1)

> `e_t = ∫₀ᵗ e^{−κ(t−u)} ½b d_u dB_u − ∫₀ᵗ e^{−κ(t−u)} ½θb s_u du.`

By Lemma C.1, `e(t1) ∈ 𝒞_{N+1}`. Integrating (B−) over `[0,t1]`:
`δ_Y(t1) = δ_Y(0) − ∫₀^{t1} a(s−2e)du + ∫₀^{t1} d dB`; `δ_Y(0)` is `ℱ₀`-measurable, hence
a deterministic constant (`𝒞₀`); the three integrals lie in `𝒞_{N+1}` (Lemma C.1 again).
So `δ_Y(t1) ∈ 𝒞_{N+1}`.

**Step 3 (the multiplicative boundary forces `e(t1) = 0`).** Write `X := e(t1) ∈ 𝒞_{N+1}`
and decompose per Lemma C.2: `X = Σ_j F_j(B_{t1})Ξ_j` with each `F_j` a polynomial of
degree ≤ `N+1 − deg_j`. Since `g` is bounded and `σ(B_{t1})`-measurable,
`gX = Σ_j (gF_j)(B_{t1})Ξ_j` (the series converges in `L²`, and
`(gF_j)(B_{t1}) = 𝔼[gXΞ_j | B_{t1}]`). But `gX = δ_Y(t1) ∈ 𝒞_{N+1}`, so by Lemma C.2
applied to `gX`, each `gF_j` agrees γ-a.e. (hence Lebesgue-a.e.) with a polynomial of
degree ≤ `N+1 − deg_j`. The function `g(x) = U_F(x) = −2(1/V₀(x) − 1)/b` is bounded
(`V₀ ≥ v₀(1−η) > 0`), continuous, `2π/k`-periodic and non-constant (`η ≠ 0`). Lemma C.3
gives `F_j ≡ 0` for every `j`, i.e. **`e(t1) = 0`**.

**Step 4 (stage 1 dies).** Now `δ_Y(t1) = g·0 = 0` and `σ_Y(t1) = 0`: the restriction
solves the frozen system on `[0,t1]` with bounded measurable *deterministic* coefficients
`ᾱ = a ≥ 0`, `β = b ≥ 0`, `θ̄ = θ` (any sign), zero terminal data, `e₀ = 0`, in exactly the
class of attempt 2 Theorem A. Theorem A (all horizons, no smallness) gives
`y|_{[0,t1]} ≡ 0`.

**Step 5 (stage 2 dies).** By Theorem R.1's uniqueness step (attempt 8 Theorem 3.1 with
the stage-2 admissible field of R.1's construction), the only (H4)-solution on `[t1,T]`
with `e(t1) = 0` and zero terminal is zero; `y` restricted to `[t1,T]` is such a solution.
Hence `y ≡ 0` on `[0,T]`. ∎

### 3.3 Remarks — what Theorem C does and does not say

**R1 (scope of "finite chaos").** The hypothesis is on `(d,s)` on stage 1 only, for *some*
finite `N` — arbitrarily large, with no constant degrading in `N`. It covers in particular:
deterministic `(d,s)` (chaos 0); all polynomial functionals of the path; every element of
the dense subspace `⋃_N 𝒞_N`. It does **not** cover general `ℍ²` elements: a kernel
element all of whose chaos projections are nonzero is not excluded. That is the honest
boundary, and it is real — the near-degeneracy measured in round 9 shows the operator is
genuinely close to singular at `L\*`, so no argument proving full `𝒦₀ = {0}` can be both
robust and simple. (§5's numerics say the near-singular direction is *not* of the excluded
infinite-chaos type either — but that is evidence, not proof.)

**R2 (the finite-dimensional conjugate point, revisited).** Attempt 8 §5.3's reason to
expect branch (i): in the ODE analogue, Riccati blow-up ⟺ a nontrivial kernel of the
two-point boundary problem. But the ODE kernel is a **deterministic function of time** —
chaos order 0 — and Theorem C proves precisely that no such kernel (nor any finite-chaos
deformation of one) exists here at any horizon. So the finite-dimensional transfer now
fails not merely "for want of compactness" (attempt 9 §3's structural argument) but in its
*conclusion*: the type of kernel the analogy predicts is provably absent. If τ\* is a
conjugate point, its kernel is an object with no finite-dimensional shadow.

**R3 (attempt 2 Theorem B, connected at last — corrected).** The brief's direction (a)
asked whether Theorem B's construction — the thread's only genuine multiplicity — extends
to or beyond τ\*. Theorem B's *headline* kernel elements are built from **deterministic**
`d̄` supported on `{h = 0}` (all solution components then have chaos ≤ 1), but Theorem B
as actually stated (attempt 2 §4.1, and numerically exercised in §4.5's "Family A with
random adapted `d̄` = sgn(B_t)·1_{t≤t1}") *also* admits a genuinely **non-deterministic,
plausibly infinite-chaos** kernel (`d̄` any adapted `ℍ²` process, not merely a polynomial
functional) in the special case `ᾱ ≡ 0` on the plateau `{h=0}` — so it is not accurate to
say Theorem B's mechanism is confined to the finite-chaos sector in general. What *is*
true, and is the substantive point, is that every version of Theorem B's construction
(deterministic or adapted) requires a sign violation (`ᾱ < 0` sustained on a set of
positive measure, so that `Leb{h=0}>0`) that the blow-up family's own no-bluffing
coefficients (`H2`)–(`H3`) never produce. Theorem C's actual contribution is therefore
independent of, not a sharpening of, that classification: for *this* family — no-bluffing
signs, genuinely random second stage — *the entire finite-chaos sector is rigid at every
horizon*, full stop, regardless of how Theorem B's kernel is classified. The two known
phenomena are still cleanly separated, but by the **sign hypothesis**, not by chaos order:
**Theorem B multiplicity requires perverse signs (in any chaos sector); the τ\* blow-up
occurs under no-bluffing signs, where Theorem C now excludes the finite-chaos sector
entirely.** A future counterexample at this family must manufacture an intrinsically
infinite-chaos kernel under no-bluffing signs — a mechanism of which no example (finite-
or infinite-chaos) exists anywhere in this thread.

**R4 (why the argument does not extend to all of `ℍ²`, honestly).** Step 3 is an exact
rigidity of the grading: multiplication by non-polynomial `g` strictly increases the top
chaos of any nonzero finite-chaos variable, while the dynamics move degree by at most one.
An infinite-chaos `X` has no top level, and multiplication by `g` can (and generically
does) map `⋃_N 𝒞_N`-complements to themselves; no contradiction is available. A
quantitative version (e.g. for `X` with exponentially decaying chaos tails, via growth of
Hermite coefficients of `1/V₀`) may be reachable and is the natural next increment; it was
scoped and not attempted this round.

**R5 (which families).** The proof uses the staging (R.1), constancy of stage-1
coefficients, and `U_F` bounded-continuous-periodic-non-constant. This covers attempt 7
Lemma 5.1's staged construction for any target profile of that bounded-continuous-periodic-
non-constant form (in particular Theorem 5.2's own `V₀(x) = v₀(1+η cos kx)`). It does
**not** cover attempt 7 §3/§4.4's other exhibited blow-up families (the round-6 `ᾱ =
Θ((1+cos kx)/2)⁴` family and the two "severity" families), which are Markov *throughout*
(no staging at all) and for which no analogue of Theorem R.1 — hence no route to Theorem C
— currently exists; their blow-up remains numerical/PDE evidence only, exactly as attempt 7
itself labelled it. Any staged family whose profile `V₀` is non-constant periodic is
covered. **Correction (found in round-10 verification #2):** the parenthetical genuinely
in the previous version of this note — "or, more generally, whose `U_F` is bounded
continuous and not a rational function" — is **not** supported by Lemma C.3's actual proof
and is false as a sufficient condition: e.g. `g(x) = 1/(1+x²)` is bounded, continuous,
non-constant, *not* a rational-in-the-naive-sense obstruction, yet `g·(1+x²) ≡ 1`, a
polynomial, with `F = 1+x² ≠ 0` — a genuine counterexample to Lemma C.3 without
periodicity. What Lemma C.3's proof actually needs, and all it needs, is that `g` does
**not converge to a finite limit as `x → +∞`** (periodicity is one convenient sufficient
device for this — a non-constant periodic function cannot converge — but e.g. bounded
non-constant quasi-periodic or other non-convergent-at-`+∞` profiles would work by the
identical argument, since a rational function `Q/F` always has a limit, finite or
infinite, at `+∞`, and `g` bounded forces that limit finite, which then contradicts `g`
failing to converge). So Theorem C's true scope is: staged families (R.1) whose `U_F` is
bounded, continuous, and does *not* converge to a finite limit as `x → +∞` — periodic
non-constant profiles are the natural instance, not the only one, but "not a rational
function" is neither necessary nor sufficient and should not be read as the general
criterion. The theorem is *not* claimed for arbitrary admissible families.

---

## 4. The adjoint linear system: duality, (Q\*), and the involution

Everything in this section is for general admissible coefficients (H1) on `[t,T]` at the
symmetric freeze; no sign hypothesis (H3) is used anywhere.

### 4.1 The adjoint system and the pairing

**Definition D.1 (bounded adjoint solution).** A quadruple `(q₁, q₂, p, P)` of
progressively measurable processes with `q₁, q₂, p` continuous and bounded, `P` bounded,
satisfying on `[t,T]`:

> **(A1)** `dq₁ = (ᾱ q₂ − ½β P) dB`
> **(A2)** `dq₂ = (½θ̄β p + ᾱ q₁) dB`
> **(A3)** `dp  = (κ p − 2ᾱ q₁) dt + P dB.`

Forward/backward roles are swapped relative to the primal: `(q₁, q₂)` are driftless
(martingales) with *constrained integrands* and carry initial data; `p` carries terminal
data. Note the same dangerous structure as the primal — the forward integrands depend on
the backward integrand `P`.

**Theorem D.2 (exact duality pairing — PROVEN; machine check S1).** Let
`y = (e, δ_Y, σ_Y, d, s)` be any (H4)-solution of (F)+(B−)+(B+) on `[t,T]` with
`δ_Y, σ_Y ∈ 𝒮²`, and `(q₁,q₂,p,P)` any bounded adjoint solution. Then
`S := p e + q₁ δ_Y + q₂ σ_Y` is a martingale on `[t,T]`; in particular

> `p_t e_t + q₁(t) δ_Y(t) + q₂(t) σ_Y(t) = 𝔼_t[ p_T e_T + q₁(T) δ_Y(T) + q₂(T) σ_Y(T) ].`

*Proof.* Itô's product rule on each summand. The drift of `S` is

> from `pe`: `p(−κe − ½θ̄βs) + e(κp − 2ᾱq₁) + P·½βd`
> from `q₁δ_Y`: `−ᾱq₁(s − 2e) + (ᾱq₂ − ½βP)·d`
> from `q₂σ_Y`: `−ᾱq₂ d + (½θ̄βp + ᾱq₁)·s`

and the six pair-cancellations `∓½θ̄βps`, `∓2ᾱq₁e`, `±½βPd`, `∓ᾱq₁s`, `±ᾱq₂d` leave
exactly `0` (checked symbolically in all jet variables: `a10_symbolic.py` S1, residual
identically 0). The martingale part of `S` has integrand
`p·½βd + eP + q₁d + δ_Y(ᾱq₂ − ½βP) + q₂s + σ_Y(½θ̄βp + ᾱq₁)`; each term is (bounded
process)×(ℍ²) or (𝒮²)×(bounded), hence in `ℍ²` [e.g.
`𝔼∫ e²P² ≤ ‖P‖²_∞ 𝔼∫ e² < ∞`], so the local martingale is a true martingale. ∎

**Corollary D.3 (certificate for case (ii) — PROVEN).** Suppose that on `[0,T]` there is
a bounded adjoint solution with `q₁(0) = q₂(0) = 0`, `p_T = 0` and `p₀ ≠ 0` (`p₀` is
deterministic, `ℱ₀` being trivial). Then `𝒮₀(x) = ∅` for every `x ≠ 0`: attempt 8
Theorem 5.1's branch (ii) holds, with a certificate. More generally, on `[t,T]` with
`q(t) = 0`, `p_T = 0`: any (H4)-solution with zero terminal satisfies `p_t e_t = 0` a.s.

*Proof.* For `y ∈ 𝒮₀(x)` (zero terminal data), Theorem D.2 at `t = 0` reads
`p₀x + 0 + 0 = 𝔼[0] = 0`. ∎

**Corollary D.4 (orthogonality against a primal kernel — PROVEN).** If `y ∈ 𝒦₀` is a
kernel element, then every bounded adjoint solution with `q₁(0) = q₂(0) = 0` (any
terminal `p_T = η ∈ L^∞`) satisfies `𝔼[η e_T] = 0`. Hence if the adjoint terminal-value
problem `(q(0) = 0, p_T = η)` were solvable in the bounded class for a separating family
of `η`, then every kernel element would have `e_T = 0`. *(Stated as an implication only;
no adjoint solvability beyond τ\* is claimed — see D.7.)*

*Proof.* Theorem D.2 with `x = 0`, zero primal terminal: `0 = 𝔼[η e_T]`. ∎

### 4.2 The adjoint Riccati system and the involution

**Proposition D.5 ((Q\*) — PROVEN; machine check S2).** Substituting the decoupling
ansatz `p = m₁q₁ + m₂q₂`, `dm_i = μ_i dt + m̂_i dB`, `m_i(T) = 0` into (A1)–(A3), with
`ρ\* := 1 + ½βm₁`, `ess inf |ρ\*| > 0`, the integrand matching forces

> `P = (A₁ q₁ + A₂ q₂)/ρ\*`,  `A₁ := m̂₁ + ᾱm₂ + ½θ̄β m₁m₂`,  `A₂ := m̂₂ + ᾱm₁ + ½θ̄β m₂²`,

and the drift matching forces the Riccati system

> **(Q\*)**  `μ₁ = κm₁ − 2ᾱ + ½β(A₁/ρ\*) m̂₁ − (ᾱ + ½θ̄βm₁) m̂₂`
>       `μ₂ = κm₂ − ᾱ m̂₁ + ½β(A₂/ρ\*) m̂₁ − ½θ̄β m₂ m̂₂.`

**Theorem D.6 (the involution — PROVEN; machine check S3).** The map

> `(m₁, m₂, m̂₁, m̂₂) := (−U, −W, −û, −ŵ)`

is a bijection between admissible solutions of the primal Riccati system (Q) (attempt 8
Definition 1.1, `b₀ = 0`) and admissible solutions of (Q\*) on `[t,T]` with zero terminal,
and it preserves the weight: `ρ\* = 1 + ½βm₁ = 1 − ½βU = ρ` **identically**. (The
verification that `μ_i = −u, −w` reproduce (Q\*) reduces, after expansion, to attempt 6
Lemma 2.2's identity `û + λU = ûV`; all residuals vanish symbolically.)

**Corollary D.7 (the cap is self-dual — PROVEN).** (i) An admissible adjoint field exists
on `[t,T]` iff an admissible primal field does. (ii) The admissible (Q\*)-solution is
unique whenever it exists (via the involution and attempt 8 Theorem 2.4). (iii) For the
staged family and `T > τ\*`, (Q\*) has **no** admissible solution on `[0,T]` in any class
(via the involution and attempt 8 Corollary 2.6). In particular the adjoint architecture
offers no rescue of the primal one beyond τ\*, and any certificate per Corollary D.3 must
be constructed *without* an adjoint decoupling field — the difficulty is exactly
symmetric.

*Proof.* All parts are one-line transfers through Theorem D.6's bijection. ∎

### 4.3 Adjoint rigidity below τ\*

**Theorem D.8 (PROVEN; no sign hypothesis).** Suppose an admissible (primal) Riccati
solution `(U, W, û, ŵ)` exists on `[t,T]`. Then every bounded adjoint solution with
`q₁(t) = q₂(t) = 0` and `p_T = 0` vanishes identically.

*Proof.* Fix `r ∈ [t,T]`. Attempt 8 Lemma 2.1 (generation) applied on `[r,T]` with
`x = 1` produces an (H4)-solution with `e_r = 1`, `e > 0` on `[r,T]`, `δ_Y = Ue`,
`σ_Y = We`, zero terminal, and `δ_Y, σ_Y ∈ 𝒮²` (since `e ∈ 𝒮^p` for all `p` and `U, W`
are bounded). Theorem D.2 on `[r,T]` for this primal solution against the adjoint
solution gives

> `p_r·1 + q₁(r)U_r + q₂(r)W_r = 𝔼_r[p_T e_T + 0] = 0`,

i.e. `p = −(U q₁ + W q₂)` on `[t,T]` (both sides continuous, so indistinguishable). Both
sides are semimartingales; equating martingale integrands:
`P = −(ûq₁ + ŵq₂) − U(ᾱq₂ − ½βP) − W(½θ̄βp + ᾱq₁)`, and solving (`ρ = 1 − ½βU`,
`ess inf ρ > 0`), then substituting `p = −(Uq₁+Wq₂)`:

> `P = −V[ (û + ᾱW − ½θ̄βUW) q₁ + (ŵ + ᾱU − ½θ̄βW²) q₂ ]`,

a bounded-coefficient linear expression in `(q₁, q₂)`. Substituting `P` and `p` into
(A1)–(A2) yields a closed homogeneous linear SDE system `dq = (Θ_r q) dB` with `Θ`
bounded progressive and `q(t) = 0`; Itô on `|q|²` and Grönwall give `q ≡ 0`. Then
`p = −(Uq₁+Wq₂) ≡ 0`, and from (A3) `P dB = dp − (κp − 2ᾱq₁)dt = 0`, so `P = 0`
`dt⊗dℙ`-a.e. ∎

### 4.4 What the duality buys, and what it does not

Below τ\* the picture is now exactly symmetric and complete: primal kernel trivial
(attempt 8 Thm 3.1), adjoint kernel trivial (Theorem D.8), both inhomogeneous problems
solvable (attempt 8 Lemma 2.1; its adjoint mirror follows from the involution field by
the same generation pattern — not written out, not needed below). Beyond τ\*, attempt 8's
trichotomy acquires a symmetric, certifiable shape:

- **branch (i)** ⟺ a primal kernel element (must be infinite-chaos on stage 1, by
  Theorem C);
- **branch (ii)** would be *proved* by one bounded adjoint kernel element with `p₀ ≠ 0`
  (Corollary D.3) — a concrete certificate format the thread did not have;
- **neither kernel** ⟹ the failure is "essential" (no eigenvector on either side): the
  reconstruction of a field from the still-bijective-or-nearly-so linear problem fails
  only through unboundedness — branch (iii)'s shape, and the shape §5's numerics favour.

What the duality does **not** do: it supplies no Fredholm/index statement (the operator
remains non-compact, exactly as attempt 8 §5.3 and attempt 9 §3 diagnose), so "neither
kernel" cannot be converted into "invertible"; and by Corollary D.7 the adjoint side is
precisely as hard as the primal side — the symmetry is informative, not a shortcut. A
natural next increment: the adjoint mirror of Theorem C (via an adjoint R.1, whose
stage-2 field is supplied by the involution), which would put the finite-chaos exclusion
on both sides of the pairing; scoped, not attempted this round.

*(Remark: at the discrete level the duality is invisible — the tree operator `M` and its
transpose have the same singular values, so attempt 9's σ_min test never distinguished
primal from adjoint near-kernels. The Walsh diagnostic of §5 probes along an axis the
SVD magnitude cannot see.)*

---

## 5. Numerics: the Walsh-chaos spectrum of the near-kernel

### 5.1 The diagnostic

On the depth-`n` tree, level-`k` node values are functions on `{−1,+1}^k`; the Walsh
characters `χ_S(σ) = Π_{i∈S} σ_i` grade them by degree `|S|` — the standard discrete
chaos. `a10_chaos_walsh.py` computes, for the minimal right singular vector of attempt
9's reduced stage-1 operator (built by `a9_kernel_test.build_M`, **unchanged**), the
energy-by-Walsh-degree profile, aggregated over all levels and both components.
Theorem C's discrete shadow: if the near-degeneracy at `L\* = 1.570` were a genuine
continuum kernel forming, its chaos mass would have to escape to unbounded degree as
`n → ∞` (the continuum kernel cannot be finite-chaos); a profile pinned at low degree
under refinement is evidence the near-singularity is not a kernel.

Validation (`a10_chaos_check.py`): a random Gaussian vector's profile spreads
binomially across degrees 0–9 (peak at degree 4) — the transform bookkeeping is correct;
and the *second*-smallest singular vector is pure Walsh degree 1 — the grading is real
and nearly respected at the bottom of the spectrum.

### 5.2 Findings (family `a=2, b=4, θ=1, k=1.4, v₀=10⁻², η=0.3`; control `η=0`)

| run | n | dim | σ_min | 1 − mass(deg 0) of min vector |
|---|---|---|---|---|
| main, L = L\* | 8 | 510 | 6.881e−06 | **3.116e−06** |
| main, L = L\* | 10 | 2046 | 3.331e−06 | **3.512e−06** |
| ctrl, L = L\* | 8 | 510 | 4.879e−05 | 9.448e−09 |
| ctrl, L = L\* | 10 | 2046 | 2.112e−05 | 1.885e−09 |
| main, L = 1.0 | 8, 10 | | 9.236e−05, 4.457e−05 | ≤ 1e−03 (profile 1.000 at deg 0) |

(σ_min values agree with attempt 9's tables to all reported digits — same harness.)

- **The minimal singular direction is a deterministic (Walsh-degree-0) process**, at L\*
  and away from it, in both the main family and the control: level-wise constant to
  relative energy `3.5·10⁻⁶` (main) and `1.9·10⁻⁹` (control, where the deterministic
  sector is exactly invariant).
- **No chaos-mass migration under refinement**: the main family's non-deterministic
  residue moves `3.1·10⁻⁶ → 3.5·10⁻⁶` from n = 8 to n = 10 — flat, five orders of
  magnitude below any escaping-mass scenario.
- The residue itself (`a10_chaos_correction.py`) is a **boundary layer at the leaf
  transition**: 72% of its energy in the last level, 18% in the second-to-last, Walsh
  degree peaked at 2 — the small stochastic dressing that the R.1 feedback boundary
  `δ_Y(t1) = U_F(B_{t1}) e(t1)` (with its `|U_F| ~ 50` gain) sews onto the deterministic
  backbone; not a bulk mode.

### 5.3 Reading, honestly

The near-kernel at L\* is a deterministic backbone plus a leaf boundary layer. Theorem C
proves the continuum operator has **no kernel at all in that sector** (deterministic, or
any finite chaos) at any horizon. So, within the tested range: the discrete
near-degeneracy points in a direction where the continuum kernel provably cannot live,
and shows no drift toward the (infinite-chaos) sector where one still could. This is a
qualitatively different — and, for branch (i), more damaging — piece of evidence than
round 9's scalar ratio stabilisation: that showed the singularity is not deepening; this
shows the singular *direction* is of provably non-kernel type.

Limits, stated plainly: two resolutions (n = 8, 10), one family and one parameter point
beyond attempt 9's own sweep; the discrete Walsh grading is the standard analogue of, but
not identical to, the continuum chaos grading; the diagnostic sees only the extreme
singular direction (near-degenerate *subspaces* of higher dimension would need more
vectors); and none of this decides the infinite-chaos sector, which is exactly where
Theorem C is silent.

---

## 6. Consequences for OP-A, and what moved relative to round 9

### 6.1 Status

> Rigidity at the symmetric freeze holds at every horizon at which the field exists;
> the field and its adjoint (a new object) exist and die **together**, at the same
> self-dual τ\*(family); and beyond τ\* — for the only family on which the field's failure
> has been *proven* (not merely numerically observed) in every solution class — **the
> entire finite-chaos sector is now proven rigid at every
> horizon** (Theorem C), while the measured near-singular direction lies inside that
> proven-rigid sector and shows no movement toward its complement. A genuine
> counterexample to OP-A at this freeze must now be an intrinsically infinite-chaos
> kernel (no finite-dimensional analogue, no analogue in attempt 2's Theorem B, no
> numerical trace at dimensions up to 8190 across rounds 9–10), *and* must additionally
> survive attempt 8 §5.5's equilibrium-realisation gap. **OP-A remains open**, but the
> region where a negative answer could hide has been reduced by a proven, structural
> exclusion — not merely by numerical disfavour.

### 6.2 What moved

- **New (the round's core):** Theorem C — the first proven no-multiplicity statement
  beyond τ\* anywhere in this thread; kills the finite-chaos sector at every horizon for
  the staged family, connecting attempt 2's Theorem B (direction (a)), the Malliavin/
  chaos toolbox (direction (c)), and attempt 9's Theorem R.1 in one argument.
- **New:** the adjoint linear FBSDE, the exact pairing (Theorem D.2), the adjoint
  Riccati (Q\*), and the involution (Q\*) = −(Q) with ρ\* = ρ (Theorem D.6) — a
  previously invisible symmetry of the architecture; corollaries: self-dual cap,
  adjoint uniqueness and non-existence beyond τ\*, adjoint rigidity below τ\*
  (Theorem D.8), and a certificate format for branch (ii) (Corollary D.3).
- **New:** the Walsh-chaos diagnostic and its finding that the near-kernel direction is
  deterministic + boundary layer — the first structural (not magnitude-based)
  characterisation of what the L\* near-degeneracy actually is.
- **Sharpened:** attempt 8 §5.3's finite-dimensional-analogy argument for branch (i) is
  now refuted in the form the analogy would predict (deterministic kernels excluded);
  the dichotomy's branch (i) survives only in a form strictly stronger than anything the
  analogy supports.
- **Checked, unchanged:** directions (d) and (e) — the [QZ] follow-up literature and the
  2024–26 indefinite-SRE literature contain nothing this thread has not incorporated.
- **Unchanged:** the infinite-chaos sector beyond τ\* (OPEN); attempt 8 §5.5's
  equilibrium-generated-subclass gap; `(Q3)` (path-dependent families beyond `δ₀`);
  attempt 2 §4.4's borderline sliver; all of OP-B.

---

## 7. Honest self-assessment

**What I am confident in.** Theorem C's proof is short and each ingredient is either
standard (C.1, C.2 — with the tensorisation cited to Janson and used in its textbook
form), elementary (C.3), or previously verified in this thread (R.1, Theorem A, attempt 8
Thm 3.1). The duality algebra is machine-checked three ways (S1–S3, all residuals
identically zero symbolically); Theorem D.2's integrability bookkeeping is elementary
given the deliberately conservative "bounded adjoint" class; Theorem D.8's proof pattern
(pair against generated solutions, then close a homogeneous linear SDE) reuses devices
with prior adversarial pedigree.

**Where a verifier should push hardest.**
1. **Theorem C, Step 3** is the load-bearing novelty. Check: (a) Lemma C.2's equivalence
   in *both* directions (the "⟸" direction is used for `X`, the "⟹" direction for `gX`);
   (b) that `(gF_j)(B_{t1}) = 𝔼[gXΞ_j|B_{t1}]` really identifies the components of `gX`
   (this uses only `g` being `σ(B_{t1})`-measurable and bounded); (c) that γ-a.e. equality
   to a polynomial upgrades to Lebesgue-a.e. (Gaussian and Lebesgue measures are mutually
   absolutely continuous on ℝ) and that C.3's continuity argument is airtight.
2. **Theorem C, Step 2**: the variation-of-constants formula and Lemma C.1(i)'s
   one-degree shift for *adapted* integrands (the kernels' support condition) — re-derive
   independently.
3. **The class in Theorem D.2**: the "bounded adjoint" hypotheses were chosen to make all
   six martingale integrands square-integrable. Check nothing lighter was silently used,
   and check `δ_Y, σ_Y ∈ 𝒮²` holds for the primal solutions the corollaries apply it to
   (kernel elements: yes, via `δ_Y(t) = 𝔼_t[∫…]` and Doob; generated solutions: yes, via
   `e ∈ 𝒮^p` and bounded `U, W`).
4. **Theorem D.8's integrand-matching step**: equating martingale parts of two
   indistinguishable continuous semimartingales, and the solve for `P` (needs
   `ess inf ρ > 0` — part of admissibility).
5. **The Walsh diagnostic's bit conventions** (tree child-ordering vs. transform
   ordering) — checked here via the random-vector and second-vector controls, but an
   independent re-derivation is cheap and worthwhile.
6. **A gap I could not close and did not paper over**: Theorem C's mirror for the adjoint
   system (via an adjoint R.1) and any quantitative extension to decaying-chaos-tail
   kernels (R4). Both are stated as not attempted.

**What is numerical only.** §5 in its entirety. No theorem in this note rests on it; it
is the empirical complement of Theorem C (which sector the near-degeneracy occupies), not
evidence for any proven claim.

**The one place I would bet against myself.** If anything in this round is wrong, it is
most likely a class/integrability subtlety in the duality section (e.g. an adjoint
solution class for which the pairing corollaries are vacuous because no nonzero bounded
adjoint solutions exist where they would be needed) — the *algebra* is machine-checked,
but algebra is never where FBSDE arguments die. Theorem C is independent of §4 entirely.

---

## 8. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a10_symbolic.py` | sympy: S1 pairing drift ≡ 0; S2 (Q\*) derivation residuals ≡ 0; S3 involution residuals ≡ 0, ρ\* = ρ | `a10_symbolic_out.txt` (all passed) |
| `a10_chaos_walsh.py` | Walsh-degree profile of the minimal right singular vector, main vs control, n ∈ {8,10}, L ∈ {1.0, L\*} | `a10_chaos_walsh_out.txt` |
| `a10_chaos_check.py` | diagnostic validation: random-vector profile (binomial spread), transform-free level-variance check, 2nd-vector contrast (pure degree 1) | `a10_chaos_check_out.txt` |
| `a10_chaos_correction.py` | correction relative energies for n ∈ {8,10}, main and control (the refinement trend), plus degree/level profile of the correction at (n, L) = (10, L\*) | `a10_chaos_correction_out.txt` |

Honest notes: all reported numbers were produced by direct runs of the committed scripts
in this session and written to the committed output files (every table entry in §5
appears verbatim in one of them); `build_M` and `PathTree` are attempt 9's,
byte-identical, with prior bit-for-bit adversarial reproduction. Dense SVDs only (max
dim 2046 this round); no background jobs were left running.

---

## 9. Verification checklist for the adversarial pass

1. **Attack Theorem C directly** (§7 items 1–2). Additionally: construct an explicit
   finite-chaos *near*-kernel candidate (e.g. the deterministic backbone measured in §5)
   and verify the proof's mechanism concretely — where exactly does it fail to be an
   exact kernel? (Prediction: at the boundary condition, by C.3.)
2. **Check R.1-dependence.** Theorem C inherits any flaw in R.1; R.1 was CONFIRMED in
   round 9's verification, but the composition here uses it at `t = 0` with the bijection
   read in both directions — confirm that is within R.1's proven scope.
3. **Re-run `a10_symbolic.py`** and re-derive (Q\*) by hand for one of the two drift
   equations; check the involution's sign pattern is forced (try `(+U, −W)` and
   `(−U, +W)` — both should fail).
4. **Probe Theorem D.2's class** (§7 item 3) and try to *weaken* it (P ∈ BMO instead of
   L^∞) — does the pairing survive? If yes, Corollaries D.3/D.4 strengthen for free.
5. **Test the discrete-duality remark**: build `Mᵀ`'s minimal singular vector and check
   whether it is also deterministic-backbone-shaped (the involution suggests it should
   be, with signs flipped in the (δ, σ)-blocks).
6. **The Walsh conventions** (§7 item 5).
7. **Literature guard:** the chaos-grading rigidity mechanism of Theorem C (multiplication
   by a non-polynomial function is chaos-unbounded; a linear FBSDE with deterministic
   coefficients is chaos-bounded; hence no finite-chaos kernel with multiplicative random
   terminal coupling) is elementary but I have not seen it used for FBSDE uniqueness.
   Check for prior art in: Malliavin-calculus approaches to FBSDEs (∂-differentiability
   of FBSDE solutions), the "polynomial chaos rigidity" corner of Gaussian analysis, and
   the linear-FBSDE solvability literature (Yong's mixed initial-terminal papers). If the
   mechanism exists elsewhere, the theorem's label gains a citation; its content here is
   unaffected.

---

## Citations (all checked against the primary source this round unless noted)

- **[QZ]** B. Qiao, J. Zhang, *A New Approach for the Continuous Time Kyle–Back Strategic
  Insider Equilibrium Problem*, arXiv:2506.12281 — base paper of the thread (read in
  full in round 1; re-checked this round for new versions/citing works).
- B. Qiao, W. Xia, *Insider and stealth trading with dynamic legal risk*,
  arXiv:2605.27684 (2026) — fetched this round (HTML + abstract); quotes in §2 are from
  its Remark 3.6 and equilibrium-characterisation discussion as served by arXiv HTML.
- *Solvability of Equilibrium Riccati Equations: A Direct Approach*, arXiv:2410.06090 —
  abstract-level check this round (sufficient-condition line; no transfer theorem).
- Kohlmann–Tang (2002), Tang (2003), Hu–Zhou (2003), Du (arXiv:1402.1483) — as verified
  in round 9's literature check (attempt9_verification.md §3); not re-fetched.
- S. Janson, *Gaussian Hilbert Spaces*, CUP 1997 — Fock-space/tensor decomposition of
  Wiener chaos over an orthogonal splitting (Lemma C.2's cited-standard step). Standard
  textbook content; not independently re-derived here beyond the sketch given.
- D. Nualart, *The Malliavin Calculus and Related Topics*, 2nd ed., Springer 2006,
  §1.1.2 — chaos expansion of adapted processes and the one-degree shift of the Itô
  integral (Lemma C.1's cited-standard step).
- Attempts 1–9 of this thread and their verifications, as cited inline; the load-bearing
  imports are: attempt 2 Theorem A, attempt 6 Lemma 2.2's identity, attempt 7
  Lemma 5.1/Theorem 5.2, attempt 8 Lemma 2.1 / Theorem 2.4 / Theorem 3.1 / Corollary 2.6 /
  Theorem 5.1, attempt 9 Theorem R.1.
