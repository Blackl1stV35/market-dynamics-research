# Problem 4, Attempt 11 — the adjoint mirror of Theorem C: the boundedness obstruction is structural, and it is repairable

**Date:** 2026-08-16. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in attempts 1–10.
Code (all new this round, in `research/problem4_kyle_back/`): `a11_adjoint_mirror.py`
(sympy machine checks S4–S6 of the adjoint generation identity, the stage-2 flow matrix,
and the sign identity; Monte Carlo of the comparison flow's moments and sup-growth; the
Girsanov-skeleton computation; the Walsh profile of the minimal *left* singular vector →
`a11_adjoint_mirror_out.txt`), `a11_left_diag.py` (full degree/level profiles of the left
near-null direction, main vs control, weighted and unweighted → `a11_left_diag_out.txt`).

**Task, as set for this round.** Attempt 10's second adversarial verification
(`attempt10_verification2.md` §6) seriously attempted the "adjoint mirror of Theorem C"
that attempt 10 §4.4 had scoped and not attempted — the finite-chaos exclusion for the
*adjoint* kernel beyond τ\*, which would put attempt 10's rigidity mechanism on both sides
of the duality pairing — and found the natural route **blocked** at a precisely-located
point: the field-generated adjoint comparison solution on stage 2 solves a driftless
linear SDE whose 2×2 generation matrix `Θ = [[0, c₁], [c₂, 0]]` has `c₁c₂ ≥ 0` on the
whole admissible grid (numerically confirmed on a 40×60 sweep), hence **real** eigenvalues
`±√(c₁c₂)`, hence an exponentially-growing-in-`B` flow that is *not* in Definition D.1's
bounded class — so Theorem D.8 (stated for bounded adjoint solutions) could not be invoked
on the difference. The brief for this round: attack that obstruction directly — determine
(a) whether the real eigenvalues are structural or an artifact, (b) whether a weaker
solution class survives the unboundedness, (c) whether a different comparison functional
avoids it, or (d) whether the adjoint-mirror approach is a genuine, provable dead end.

---

## 0. Summary of results

**The answer is (a) *and* (b), and they interlock: the obstruction is real, structural,
and provably forced for the entire relevant family class — and it is not fatal, because
the boundedness it obstructs was never the integrability the argument actually needed.**
The adjoint mirror of Theorem C **holds** (Theorem E.4 below). Item by item:

1. **(Theorem E.1 — the eigenvalues are real *structurally*; PROVEN, machine-checked.)**
   For the staged family's stage-2 comparison flow, `c₁ = ᾱ₂/ρ` and
   `c₂ = ᾱ₂ + θ̄(ρ − 1)` **exactly** (symbolic derivation S5, no numerics), and
   `c₁ ≥ 0`, `c₂ ≥ 0` are forced by precisely three ingredients, each already a theorem
   or a definition of this thread: **no-bluffing** `ᾱ₂ ≥ 0` (H3, part of attempt 7
   Lemma 5.1's own class), **`θ̄ > 0`** (Lemma 5.1's own hypothesis `θ ∈ (0, b)` — and
   not incidental: attempt 7 Theorem 4.1(iv) shows `θ̄ ≤ 0` kills the blow-up mechanism,
   so every staged family for which the beyond-τ\* question exists has `θ̄ > 0`), and
   **`ρ ≥ 1`** (attempt 6 Theorem 2.3 / R.1's admissibility computation). Verifier 2's
   grid finding is therefore not an artifact of attempt 7's parameters: *no admissible
   parameter choice in the relevant class makes the comparison flow elliptic/rotational.*
   The same signs that produce the blow-up produce the hyperbolicity. This answers (a).

2. **(Proposition E.1′ — the flow is genuinely unbounded; PROVEN-modulo cited-standard.)**
   Wherever `ᾱ₂ > 0` (everywhere, for every manufactured blow-up profile), the comparison
   flow from any nonzero initial state has unbounded support at the terminal time:
   `ℙ(sup|q| > K) > 0` for every `K`, so it lies in **no** `L^∞`-ball. Proof via the
   Stroock–Varadhan support theorem, with the skeleton-growth lemma (the only
   problem-specific step) proved in full and computed explicitly in `a11_adjoint_mirror.py`
   N1(d). Combined with Theorem E.3's uniqueness (item 4), this **completes the dead end
   for the bounded class**: the field-generated flow is the *only* moments-class adjoint
   solution with the required data, and it is not bounded — so Definition D.1's class
   contains *no* comparison solution at all, and no alternative comparison functional
   inside any class containing the bounded one can exist either. **This settles (c) in
   the negative by uniqueness, not by failure to find one**: verifier 2's choice was not
   one reasonable choice among several; it was the only object available, and the repair
   therefore had to be the solution *class*, not the comparison functional.

3. **(Lemma E.2 — adjoint generation; PROVEN, machine-checked S4.)** The mirror of
   attempt 8 Lemma 2.1, missing until now on the adjoint side: an admissible primal
   field's involution `m = (−U, −W, −û, −ŵ)` *generates*, from any `ℱ_t`-measurable
   initial data `y ∈ L⁴`, a genuine solution of the adjoint system (A1)–(A3) on `[t,T]`
   with `p_T = 0` — closed driftless linear SDE for `(q₁, q₂)` with bounded coefficients,
   `p = m₁q₁ + m₂q₂`, `P = (A₁q₁ + A₂q₂)/ρ*`. The (A3)-compatibility is an exact identity
   in all jet variables given (Q) (sympy S4: drift and integrand residuals both
   identically 0). The generated solution has **all polynomial moments**
   (`q ∈ 𝒮^p` for every `p` with `L^p` data) — unbounded in `L^∞` only.

4. **(Theorem E.3 — moments-class adjoint rigidity; PROVEN.)** Theorem D.8 extends from
   Definition D.1's bounded class to the class `𝒜₄` (`q₁, q₂, p ∈ 𝒮⁴`,
   `𝔼[(∫P²)²] < ∞`): *whenever an admissible primal field exists on `[t,T]`, every
   `𝒜₄`-adjoint solution with `q(t) = 0`, `p_T = 0` vanishes.* The proof is D.8's own
   proof with Hölder replacing boundedness — possible because the primal solutions the
   pairing tests against (attempt 8 Lemma 2.1's generated flows) have moments of every
   order. This is exactly the asymmetry verifier 2 diagnosed, repaired: on the primal
   side, admissibility was always a property of the *field* while the generated system
   solution was allowed to be merely `𝒮^p`; Definition D.1 had (without needing to, it
   turns out) demanded boundedness of the adjoint *system solution* itself. The repair is
   the same `L^∞`-vs-integrability-class move this thread has made twice before (attempt
   2's Pardoux–Peng replacement of Theorem 8.1's Girsanov step; attempt 8 Theorem 4.2 /
   Corollary 4.4's BMO device), which is what the round's brief predicted might work.
   This answers (b), affirmatively.

5. **(Theorem E.4 — the adjoint mirror of Theorem C; PROVEN.)** For the staged family
   (Theorem C's exact scope), at **every** horizon `T` — including `T > τ\*`, where
   neither the primal nor the adjoint field exists in any solution class — every
   `𝒜₄`-adjoint solution on `[0,T]` with `q₁(0) = q₂(0) = 0`, `p_T = 0` whose `(q₂, P)`
   restricted to stage 1 lies in a finite Wiener chaos is identically zero. In
   particular (Corollary E.5): **any Corollary-D.3 certificate of branch (ii) must be an
   intrinsically infinite-chaos object on stage 1** — exactly as any branch-(i)
   multiplicity witness must be (Theorem C). The finite-chaos exclusion now stands on
   *both* sides of the duality pairing, completing what attempt 10 §4.4 scoped. The proof
   is verifier 2's own seven-step plan, with its broken step 4 replaced by
   E.2 + E.3.

6. **(Numerics — NUMERICAL.)** (i) The comparison flow's moment structure confirmed by
   Monte Carlo: second moments stable across time-step and sample size
   (`𝔼|q_T|² = 1111–1122` over two step counts × two sample sizes, a ~1% band), while
   the sample maximum of `sup|q|` keeps growing with sample size (371.7 → 656.0 and
   451.6 → 757.7 over 20k → 200k paths, at the two step counts respectively) — all
   moments finite, `L^∞`-norm infinite, exactly the E.1′/E.3 picture. (ii) The Girsanov
   skeleton's reachable norm grows without bound in the drift parameter (19.5 → 4.96·10⁴
   over λ = 1 → 8). (iii) New diagnostic: the minimal **left** singular vector of attempt
   9's reduced operator (the discrete shadow of the adjoint near-kernel) is essentially
   **pure Walsh degree 1** (mass ≥ 0.968 at degree 1, remainder at degree 3, ≤ 5.7·10⁻⁴
   above degree 3), is **identical between the main family and the control** to the
   displayed precision — and the control provably has no continuum kernel at any horizon
   (attempt 2 Theorem A) — and shows **no chaos-mass migration** from n = 8 to n = 10.
   So the adjoint-side near-degeneracy, like the primal-side one measured in attempt 10
   §5, sits inside the sector Theorem E.4 now proves kernel-free, and its main/control
   identity marks it as generic discretisation conditioning rather than a forming mode.

**Nothing in attempts 1–10 or their verifications is refuted.** Verifier 2's negative
finding is *confirmed and upgraded* — from "the natural route is blocked for this family,
numerically located" to "the block is structural and provable for the whole class
(E.1/E.1′), the blocked class was provably empty of alternatives (E.3-uniqueness), and
the theorem it blocked is true anyway, by a class relaxation (E.4)." **OP-A remains
open** — §6 for the honest account.

---

## 1. Setup — recap, and the obstruction restated precisely

### 1.1 Standing objects (attempts 7–10)

At the `N = 2` symmetric freeze, primal linear system on `[0,T]`
(`κ := θ̄(θ̄ − β)`; hypotheses (H1)–(H4) as in attempt 8 §1.1):

> **(F)** `de = ½β d dB − (κe + ½θ̄β s) dt`
> **(B−)** `dδ_Y = −ᾱ(s − 2e) dt + d dB`, `δ_Y(T) = 0`
> **(B+)** `dσ_Y = −ᾱ d dt + s dB`, `σ_Y(T) = 0`.

Adjoint system (attempt 10 Definition D.1):

> **(A1)** `dq₁ = (ᾱ q₂ − ½β P) dB`
> **(A2)** `dq₂ = (½θ̄β p + ᾱ q₁) dB`
> **(A3)** `dp = (κ p − 2ᾱ q₁) dt + P dB`,

with the exact pairing (Theorem D.2): `S := pe + q₁δ_Y + q₂σ_Y` has identically vanishing
drift. Adjoint rigidity below τ\* (Theorem D.8): if an admissible primal field exists on
`[t,T]`, every **bounded** adjoint solution with `q(t) = 0`, `p_T = 0` vanishes. The
involution (Theorem D.6): `(m₁, m₂, m̂₁, m̂₂) := (−U, −W, −û, −ŵ)` maps admissible primal
Riccati solutions of (Q) bijectively to admissible solutions of (Q\*), with `ρ* = ρ`.

**The staged family** (attempt 7 Lemma 5.1 / Theorem 5.2): constants `b ∈ (0, L₁]`,
`θ ∈ (0, b)` (so `κ = θ(θ − b) < 0`), stage-1 rate `ᾱ ≡ a ∈ [0, Θ]` on `[0, t1)`,
stage-2 rate `ᾱ ≡ ᾱ₂(B_{t1}) ∈ [0, Θ]` on `[t1, T]` manufacturing the profile
`V₀(x) = v₀(1 + η cos kx)` at `t1`; reference parameters `(a, b, θ) = (2, 4, 1)`,
`k = 1.4`, `v₀ = 10⁻²`, `η = 0.3`, `τ₂ := T − t1 = 1.5`; Markov field blows up at
`τ\* ≈ 3.07` and by attempt 8 Corollary 2.6 no admissible Riccati solution exists on
`[0,T]` for `T > τ\*` in any class. **Theorem R.1** (attempt 9, CONFIRMED): stage 2's
admissible field is the frozen closed form `U^{(2)}(r,ω) = U_F(ᾱ₂(B_{t1}); T − r)`,
`W ≡ 0`, `û = ŵ ≡ 0`, with `ρ(τ) = 1 + bΓ(τ) ≥ 1`, `Γ(τ) = ᾱ₂(1 − e^{−κτ})/κ ≥ 0`,
and `m₁(t1) = −U^{(2)}(t1) = 2(1/V₀(B_{t1}) − 1)/b = −U_F(B_{t1})` in Theorem C's
notation. **Theorem C** (attempt 10, CONFIRMED twice): at every horizon, every primal
kernel element whose `(d, s)` has finite chaos on stage 1 vanishes.

### 1.2 The obstruction (verifier 2's §6), restated

To mirror Theorem C on the adjoint side one needs, at the stage boundary, the forced
relation `p(t1) = m₁(t1) q₁(t1)` — the adjoint analogue of R.1's boundary condition. The
natural route: *generate* a comparison adjoint solution on `[t1, T]` from the involution
field with the given initial data `(q₁, q₂)(t1)`, then invoke adjoint rigidity on the
difference. Verifier 2 computed the comparison flow explicitly: eliminating `P` and `p`
via the field ansatz gives the closed driftless system

> `dq₁ = c₁ q₂ dB`, `dq₂ = c₂ q₁ dB`, `c₁ = ᾱ₂/ρ*`, `c₂ = ᾱ₂ + ½θ̄β m₁`,

and found `c₁c₂ ≥ 0` on the entire admissible `(ᾱ, τ)`-grid (minimum `≈ 1.04·10⁻⁶ > 0`),
i.e. real eigenvalues `±√(c₁c₂)`: an exponential-growth flow, not a bounded rotation —
outside Definition D.1's class, so Theorem D.8 (which requires *both* solutions bounded)
cannot be applied to the difference. Verifier 2 traced this to a structural asymmetry:
primal admissibility (attempt 8 Definition 1.1) constrains the *field* and lets the
generated system solution be merely `𝒮^p`; adjoint admissibility (Definition D.1)
constrains the *system solution itself*.

This round resolves that obstruction in both directions at once: §2 proves the
hyperbolicity is forced (the dead end for the bounded class is real and structural), §3–§4
prove the boundedness demand was never necessary (generation + moments-class rigidity),
and §5 assembles the adjoint mirror theorem.

---

## 2. Theorem E.1 — the real eigenvalues are structural, and the bounded-class route is provably dead

### 2.1 The flow matrix, derived exactly

**Lemma E.0 (stage-2 flow matrix — PROVEN; machine check S5).** Let the primal field on
`[t1, T]` be R.1's frozen stage-2 field (`W = û = ŵ = 0`, `U = U^{(2)}`,
`m₁ = −U^{(2)} ≥ 0`, `ρ* = ρ = 1 + ½βm₁`). Then Lemma E.2's closed system (§3) reduces
exactly to

> `dq₁ = c₁ q₂ dB`, `dq₂ = c₂ q₁ dB`,
> **`c₁ = ᾱ₂/ρ`**, **`c₂ = ᾱ₂ + ½θ̄β m₁ = ᾱ₂ + θ̄(ρ − 1)`** (using `m₁ = 2(ρ−1)/β`).

*Proof.* With `m₂ = m̂₁ = m̂₂ = 0`: `A₁ = 0`, `A₂ = ᾱm₁`, so `P = (ᾱm₁/ρ*) q₂` and the
(A1) integrand is `ᾱq₂ − ½βP = ᾱ(1 − ½βm₁/ρ*) q₂ = (ᾱ/ρ*) q₂` since
`ρ* − ½βm₁ = 1`; the (A2) integrand is `½θ̄βm₁ q₁ + ᾱq₁`. Substituting
`m₁ = 2(ρ−1)/β` gives `½θ̄βm₁ = θ̄(ρ−1)`. All three simplifications verified
symbolically (`a11_adjoint_mirror.py` S5, residuals 0). ∎

### 2.2 The sign theorem

**Theorem E.1 (PROVEN; machine check S6).** For every staged family in attempt 7
Lemma 5.1's class (constants `b ∈ (0, L₁]`, `θ ∈ (0, b)`, measurable
`ᾱ₂ : ℝ → [0, Θ]`), everywhere on `[t1, T] × Ω`:

> `c₁ = ᾱ₂/ρ ≥ 0` and `c₂ = ᾱ₂ + θ(ρ − 1) ≥ 0`,
> hence `c₁c₂ = ᾱ₂(ᾱ₂ + θ(ρ−1))/ρ ≥ 0`: the generation matrix has **real** eigenvalues
> `±√(c₁c₂)` everywhere, with strict hyperbolicity (`c₁c₂ > 0`) wherever `ᾱ₂ > 0`.

The three inputs are exactly: **(i)** `ᾱ₂ ≥ 0` — the no-bluffing sign (H3), built into
Lemma 5.1's class; **(ii)** `θ > 0` — Lemma 5.1's own hypothesis `θ ∈ (0, b)`, which is
not a convenience: `κ < 0` (equivalently `θ̄ ∈ (0, β)`) is what the blow-up mechanism
needs (attempt 7 Theorem 4.1(iv): `θ̄ ≤ 0` gives no relative growth or a background
moving away from the constraint), so every staged family for which a beyond-τ\* regime
*exists* has `θ > 0`; **(iii)** `ρ ≥ 1` — attempt 6 Theorem 2.3, re-proved for this field
by R.1's own closed-form computation (`Γ ≥ 0` for `ᾱ₂ ≥ 0`, either sign of `κ`).

*Proof.* Substitute and inspect: each factor is a sum of products of nonnegative
quantities. The factorisation `c₁c₂ = ᾱ(ᾱ + θg)/(1+g)` with `g := ρ − 1 ≥ 0` is
machine-checked (S6). Strictness: `ᾱ₂ > 0` makes both factors strictly positive. ∎

**Remark (what this settles).** Verifier 2's parameter sweep found `c₁c₂ ≥ 0` for
attempt 7's `(a,b,θ) = (2,4,1)`; Theorem E.1 shows this is forced for the *entire class*:
the hyperbolicity is produced by the same signs that produce the blow-up. There is no
tuning of `(b, θ, ᾱ₂, v₀, η, τ₂)` inside the staged-blow-up class under which the
comparison flow becomes a bounded rotation. (For `θ < 0` the flow *can* be elliptic —
`c₂ = ᾱ₂ − |θ|(ρ−1)` can go negative — but `θ < 0` families have `κ > 0`, no blow-up
mechanism, and global field existence in every case this thread has ever exhibited, so
the adjoint mirror is not needed there.) **This answers task item (a): structural and
forced, not an artifact.**

### 2.3 Unboundedness, and the completed dead end for the bounded class

**Proposition E.1′ (PROVEN-modulo cited-standard: the support theorem).** Fix a staged
family and condition on `ℱ_{t1}` at an outcome with `ᾱ₂(B_{t1}) > 0` (for any
manufactured blow-up profile, `V₀ < 1` everywhere, so `ᾱ₂ > 0` everywhere). Let `q` solve
`dq₁ = c₁(r)q₂ dB`, `dq₂ = c₂(r)q₁ dB` on `[t1, T]` from `q(t1) = y ≠ 0` (deterministic
after conditioning). Then for every `K > 0`, `ℙ(sup_{r ≤ T} |q_r| > K) > 0`. In
particular `q ∉ L^∞(Ω × [t1,T])`.

*Proof.* After conditioning, `c₁, c₂` are continuous strictly positive deterministic
functions of `r` (E.1, with `c_min := min_r min(c₁, c₂) > 0`, `c_max < ∞`). In
Stratonovich form, `dq = Θ(r)q ∘ dB − ½ c₁c₂ q dr` (Itô–Stratonovich correction:
`Θ² = c₁c₂ I`). The Stroock–Varadhan support theorem (Stroock–Varadhan 1972; the modern
proof of Millet–Sanz-Solé 1994; time-dependence of the coefficients is handled by
adjoining time as a state component with zero diffusion, and the linear growth in `q` by
stopping at the exit of a large ball, inside which the coefficients are smooth and
bounded) gives: the support of the law of `q` on path space contains the closure of the
skeleton solutions `φ̇ = −½c₁c₂ φ + ḣ Θ(r)φ`, `h ∈ H¹`. It therefore suffices to
exhibit skeletons of arbitrarily large terminal norm.

*Skeleton-growth lemma.* `Θ(r)` has eigenpairs `μ(r) = √(c₁c₂)` with
`v±(r) = (√c₁, ±√c₂)ᵀ`, both fields continuous in `r`, `μ ≥ c_min > 0`. Since
`{v₊(t1), v₋(t1)}` is a basis, `y` has a nonzero component `y_± ≠ 0` along at least one;
choose the control `ḣ ≡ ελ` with the sign `ε ∈ {+1, −1}` for which `εΘ(t1)` expands
that component (for `v₊` take `ε = +1`; for `v₋`, `Θv₋ = −μv₋`, take `ε = −1`). Work on
the shrinking window `[t1, t1 + λ^{−1/2}]`: writing `Θ(r) = Θ(t1) + E(r)` with
`‖E(r)‖ ≤ L·(r − t1)` (`Θ` Lipschitz in `r`, constant `L`), the expanding-component
`ξ(r) := ⟨φ(r), w(r ≡ t1)⟩` (frozen dual eigenvector) satisfies
`ξ' ≥ λμ(t1)ξ − λ‖E‖C|φ| − C|φ|` and `|φ(t1+s)| ≤ |y| e^{λμ(t1)s + λLCs² + Cs}`;
for `s ≤ λ^{−1/2}` the excess exponent `λLCs² ≤ LC` is a λ-independent constant, so the
accumulated error is
`∫₀^{λ^{−1/2}} (λLCs + C)|φ(t1+s)| ds ≤ (LC√λ + C)·|y|e^{LC+o(1)}·(e^{μ(t1)√λ} − 1)/(λμ(t1))`
— note the crucial `1/(λμ)` gained by integrating the exponential — i.e. at most
`C′|y| (L C/(μ(t1)√λ)) e^{LC} e^{μ(t1)√λ}`, whence
`|ξ(t1 + λ^{−1/2})| ≥ (|y_±| − o(1)) e^{μ(t1)√λ}` as `λ → ∞`. Hence `sup_λ |φ| = ∞`: for any `K` pick λ with
`|φ| > 2K` inside the window and continue with `ḣ = 0` (the flow `φ̇ = −½c₁c₂φ` from
then on shrinks the norm by at most the fixed factor `e^{−½c_max²(T−t1)}`, so choose
`2K` inflated by its inverse). The support theorem then gives positive probability of the
tube `{sup_r |q_r − φ_r| < K/2}` around this skeleton, on which `sup|q| > K`. ∎

*(The skeleton's growth is computed explicitly in `a11_adjoint_mirror.py` N1(d):
reachable norm 19.5 → 4.96·10⁴ over λ = 1 → 8 for the reference family at `x' = 0`. The
Monte Carlo in N1(b)–(c) corroborates the split conclusion: sample maxima of `sup|q|`
grow with sample size — 371.7 → 656.0 and 451.6 → 757.7 over 20k → 200k paths at the two
step counts — while second moments sit in the ~1% band 1111–1122 across all four runs.)*

**Corollary E.1″ (the dead end, completed — PROVEN, given E.3 below).** For the staged
family, `T > τ\*` or not, and any `ℱ_{t1}`-measurable `y ∈ L⁴` with
`ℙ(y ≠ 0) > 0`: Definition D.1's bounded class contains **no** adjoint solution on
`[t1, T]` with `(q₁, q₂)(t1) = y` and `p_T = 0`. Consequently the bounded-class version
of the adjoint-mirror argument (verifier 2's step 4 with Theorem D.8 as stated) is not
merely blocked at its comparison step — **the object it needs does not exist**, and no
alternative comparison functional valued in any class contained in `𝒜₄` can supply it.

*Proof.* By Theorem E.3 (rigidity in `𝒜₄`, §4) applied to differences, the
field-generated solution of Lemma E.2 is the *unique* `𝒜₄`-class adjoint solution with
data `(y, p_T = 0)` on `[t1,T]` (any two differ by an `𝒜₄`-solution with zero data, which
vanishes). A bounded solution with that data would lie in `𝒜₄` and hence coincide with
the generated flow; but on `{y ≠ 0}` (conditioning further on `ᾱ₂ > 0`, which holds
surely for blow-up profiles) the generated flow is not essentially bounded (E.1′). ∎

**This settles task item (c) definitively**: there was no different comparison object to
find. The only degree of freedom was the solution class, which is §3–§4.

---

## 3. Lemma E.2 — adjoint generation (the mirror of attempt 8 Lemma 2.1)

**Lemma E.2 (PROVEN; machine check S4).** Let `(U, W, û, ŵ)` be an admissible primal
Riccati solution on `[t,T]` (attempt 8 Definition 1.1: bounded, `ess inf ρ > 0`,
`U_T = W_T = 0`), and `m = (m₁, m₂, m̂₁, m̂₂) := (−U, −W, −û, −ŵ)` its involution
(Theorem D.6), `ρ* = ρ`, `V = 1/ρ`,

> `A₁ := m̂₁ + ᾱm₂ + ½θ̄β m₁m₂`, `A₂ := m̂₂ + ᾱm₁ + ½θ̄β m₂²` (Prop. D.5),
> `Θ := [[ −½βA₁V , ᾱ − ½βA₂V ], [ ᾱ + ½θ̄βm₁ , ½θ̄βm₂ ]]` — bounded progressive.

For any `ℱ_t`-measurable `y ∈ L⁴(ℱ_t; ℝ²)`, let `(q₁, q₂)` be the unique strong solution
of `dq = Θ q dB`, `q_t = y`, and set `p := m₁q₁ + m₂q₂`, `P := (A₁q₁ + A₂q₂)V`. Then
`(q₁, q₂, p, P)` solves (A1)–(A3) on `[t,T]` with `p_T = 0`, and lies in the class `𝒜₄`
of §4 (indeed `q₁, q₂, p ∈ 𝒮^m` for every `m` for which `y ∈ L^m`).

*Proof.* Existence/uniqueness/moments for the linear SDE with bounded progressive `Θ` are
standard (Picard + BDG + Grönwall: `𝔼 sup_{[t,T]}|q|^m ≤ C_m(‖Θ‖_∞, T) 𝔼|y|^m`).

(A1): the required integrand is `ᾱq₂ − ½βP = −½βA₁V q₁ + (ᾱ − ½βA₂V) q₂`, which is row 1
of `Θq` — by construction. (A2): `½θ̄βp + ᾱq₁ = (ᾱ + ½θ̄βm₁)q₁ + ½θ̄βm₂ q₂` — row 2, by
construction.

(A3) is the substantive check. Itô on `p = m₁q₁ + m₂q₂` with `dm_i = μ_i dt + m̂_i dB`
(`μ₁ = −u`, `μ₂ = −w`, the negated (Q)-drifts, by Theorem D.6) and `dq_i = I_i dB`
(`I₁, I₂` = the two integrands above; cross-variation `d⟨m_i, q_i⟩ = m̂_i I_i dt`):

> `dp = (μ₁q₁ + μ₂q₂ + m̂₁I₁ + m̂₂I₂) dt + (m̂₁q₁ + m̂₂q₂ + m₁I₁ + m₂I₂) dB`.

The two identities required by (A3),

> `μ₁q₁ + μ₂q₂ + m̂₁I₁ + m̂₂I₂ = κp − 2ᾱq₁` and `m̂₁q₁ + m̂₂q₂ + m₁I₁ + m₂I₂ = P`,

hold **identically in the jet variables** `(U, W, û, ŵ, ᾱ, β, θ̄, q₁, q₂)` once the
(Q)-drifts are substituted for `(u, w)`: machine check S4 (`a11_adjoint_mirror.py`,
sympy — both residuals exactly 0), and by hand in the frozen sub-case
(`W = û = ŵ = 0`: drift `= −(κU + 2ᾱ)q₁ = κp − 2ᾱq₁` since `p = −Uq₁`; integrand
`= m₁ᾱq₂ − ½βm₁P`, and `P(1 + ½βm₁) = ᾱm₁q₂` is exactly `P = A₂Vq₂` ✓).

`p_T = m₁(T)q₁(T) + m₂(T)q₂(T) = 0` because `U_T = W_T = 0`. Class membership: `p` and
`P` are bounded-coefficient linear images of `q`. ∎

*(Relation to prior rounds: this is the adjoint analogue of attempt 8 Lemma 2.1, which
was never written down — attempt 10 §4.4 used only the involution at the level of the
Riccati systems, and its "adjoint mirror … via an adjoint R.1, whose stage-2 field is
supplied by the involution" is exactly Lemma E.2 specialised by Lemma E.0.)*

---

## 4. Theorem E.3 — adjoint rigidity in the moments class

**Definition (the class `𝒜₄[t,T]`).** Quadruples `(q₁, q₂, p, P)` of progressively
measurable processes, `q₁, q₂, p` continuous, solving (A1)–(A3) on `[t,T]`, with

> `q₁, q₂, p ∈ 𝒮⁴` (i.e. `𝔼 sup_{[t,T]} |·|⁴ < ∞`) and `𝔼[(∫_t^T P² du)²] < ∞`.

Definition D.1's bounded class is contained in `𝒜₄`; so is Lemma E.2's generated class.

**Theorem E.3 (PROVEN).** Suppose an admissible primal Riccati solution `(U, W, û, ŵ)`
exists on `[t,T]`. Then every `(q₁, q₂, p, P) ∈ 𝒜₄[t,T]` with `q₁(t) = q₂(t) = 0` and
`p_T = 0` vanishes identically (`q ≡ 0`, `p ≡ 0`, `P = 0` a.e.).

*Proof.* The proof is Theorem D.8's, with each boundedness use replaced by Hölder.

**Step 1 (pairing at each `r`).** Fix `r ∈ [t,T]`. Attempt 8 Lemma 2.1 on `[r,T]` with
`x = 1` produces a primal solution `(e′, δ′, σ′, d′, s′)`: `e′ > 0`,
`e′ ∈ 𝒮^m` for every `m` (stochastic exponential with bounded kernels), `δ′ = Ue′`,
`σ′ = We′`, `d′ = De′`, `s′ = Se′` with `D = ûV`, `S = λW + ŵ` bounded, and zero
terminal (`δ′_T = U_T e′_T = 0`, `σ′_T = 0`). Set `S_v := p_v e′_v + q₁(v)δ′_v +
q₂(v)σ′_v`. Its drift vanishes identically (Theorem D.2's algebra — pointwise
cancellation, needing only that both quintuples solve their equations; machine check S1
of round 10, unchanged). Its martingale integrand is

> `𝔐 = p·½βd′ + e′P + q₁d′ + δ′(ᾱq₂ − ½βP) + q₂s′ + σ′(½θ̄βp + ᾱq₁)`.

Each term is in `ℍ²(r,T)` by Cauchy–Schwarz between an `𝒜₄`-component and an
all-moments primal component, e.g.

> `𝔼∫(e′P)² ≤ 𝔼[sup e′² ∫P²] ≤ (𝔼 sup e′⁴)^{1/2} (𝔼(∫P²)²)^{1/2} < ∞`,
> `𝔼∫(δ′ᾱq₂)² ≤ ‖ᾱ‖²_∞ (T−t) 𝔼[sup δ′² sup q₂²] ≤ ‖ᾱ‖²_∞ (T−t)(𝔼 sup δ′⁴)^{1/2}(𝔼 sup q₂⁴)^{1/2} < ∞`,

and the remaining four terms likewise (`d′, s′` inherit `𝔼(∫(d′)²)² < ∞` from
`d′ = De′`, `D` bounded, `e′ ∈ 𝒮⁴`). So `S` is an `L²`-martingale on `[r,T]`, and
`p_r + q₁(r)U_r + q₂(r)W_r = S_r = 𝔼_r[S_T] = 𝔼_r[p_T e′_T] = 0`.

**Step 2 (identification).** `r` arbitrary and both sides continuous:
`p = −(Uq₁ + Wq₂)` up to indistinguishability on `[t,T]`.

**Step 3 (integrand matching).** Both sides of Step 2 are continuous semimartingales;
uniqueness of the semimartingale decomposition (a pathwise fact, no integrability
demanded) equates martingale integrands:
`P = −U(ᾱq₂ − ½βP) − q₁û − W(½θ̄βp + ᾱq₁) − q₂ŵ`; solving with `ρ = 1 − ½βU`,
`ess inf ρ > 0`, and substituting `p = −(Uq₁ + Wq₂)`:

> `P = −V[(û + ᾱW − ½θ̄βUW) q₁ + (ŵ + ᾱU − ½θ̄βW²) q₂]`

— a bounded-coefficient linear expression in `q` (identical to D.8's formula; verifier 1
re-derived it by hand in round 10).

**Step 4 (closed system, Grönwall).** Substituting Step 3's `P` and Step 2's `p` into
(A1)–(A2) yields `dq = (Θ̃_r q) dB` with `Θ̃` bounded progressive and `q(t) = 0`. Since
`q ∈ 𝒮⁴`, the integrand `2q·Θ̃q` of Itô on `|q|²` is in `ℍ²` (`𝔼∫|q|⁴ < ∞`), so
`𝔼|q_r|² = 𝔼∫_t^r |Θ̃q|² du ≤ ‖Θ̃‖²_∞ ∫_t^r 𝔼|q_u|² du`; Grönwall (with
`r ↦ 𝔼|q_r|²` bounded) gives `q ≡ 0`. Then `p ≡ 0` (Step 2) and `P = 0` a.e. (Step 3,
or (A3)). ∎

**Remark E.3′ (what changed relative to D.8, and what did not).** D.8 is the special
case `𝒜₄ ⊇ L^∞`. The *only* point where D.8's proof used boundedness of the adjoint
solution was Step 1's true-martingale verification, where (bounded)×(𝒮²) sufficed; the
relaxation costs one Hölder split and the strengthened exponents `𝒮⁴`/`ℍ^{2,4}`, paid
for by the generated primal solutions having all moments. Nothing else moves. This is
the same repair pattern as attempt 8 Corollary 4.4's BMO device — an integrability class
chosen to match what the comparison objects actually satisfy, rather than what is
convenient to state — exactly the possibility the round's brief flagged under (b).

**Remark E.3″ (scope of the certificate corollaries).** Corollary D.3's *reading* (an
adjoint kernel element with `p₀ ≠ 0` certifies branch (ii)) pairs the certificate against
arbitrary `(H4)`-primal solutions with `δ_Y, σ_Y ∈ 𝒮²`; for a **bounded** certificate
that is Theorem D.2 as it stands. For an `𝒜₄`-certificate the same pairing needs the
primal competitor in `𝒮⁴`, which `(H4)` alone does not guarantee — so the certificate
interpretation for the *widened* class holds against `𝒮⁴`-primal competitors. Theorem
E.4 below excludes finite-chaos certificates from the whole of `𝒜₄`, hence in particular
from the bounded class where D.3's interpretation is unconditional. No claim beyond that
is made.

---

## 5. Theorem E.4 — the adjoint mirror of Theorem C

**Theorem E.4 (PROVEN).** Fix a staged family in Theorem C's scope (attempt 7 Lemma 5.1
with any admissible parameters such that `U_F` is bounded, continuous, and does not
converge to a finite limit at `+∞` — e.g. any non-constant periodic profile
`V₀(x) = v₀(1 + η cos kx)`, `0 < η < 1`), any stage boundary `0 < t1 < T`, and **any**
horizon `T` — including `T > τ\*`, where neither the primal nor the adjoint decoupling
field exists in any solution class (attempt 8 Corollary 2.6; attempt 10 Corollary D.7).
Let `(q₁, q₂, p, P) ∈ 𝒜₄[0,T]` solve (A1)–(A3) with

> `q₁(0) = q₂(0) = 0`, `p_T = 0`,

and suppose the restriction of `(q₂, P)` to `[0, t1]` has finite Wiener chaos order
(some `N < ∞`). Then `(q₁, q₂, p, P) ≡ 0`.

*Proof.* Write `a, b, θ` for the stage-1 constants, `κ = θ(θ−b)`,
`g(x) := −U_F(x) = 2(1/V₀(x) − 1)/b` — bounded (`V₀ ≥ v₀(1−η) > 0`), continuous,
periodic, non-constant.

**Step 1 (chaos of `q₁` on stage 1).** On `[0, t1]`, (A1) reads
`q₁(v) = q₁(0) + ∫₀^v (a q₂ − ½b P) dB` with `q₁(0) = 0`. The integrand is adapted, in
`ℍ²` (from `𝒜₄`), of chaos order ≤ N (deterministic constants preserve the grading), so
Lemma C.1(i) gives `q₁(v) ∈ 𝒞_{N+1}` for every `v ≤ t1`.

**Step 2 (chaos of `p(t1)`).** Variation of constants on (A3) with constant `κ`:
`d(e^{−κv} p) = e^{−κv}(−2a q₁ dv + P dB)`, so

> `p(t1) = e^{κt1} p(0) − 2a ∫₀^{t1} e^{κ(t1−v)} q₁(v) dv + ∫₀^{t1} e^{κ(t1−v)} P dB`.

`p(0)` is `ℱ₀`-measurable, hence a deterministic constant (`𝒞₀`); the `dv`-integral is in
`𝒞_{N+1}` (Step 1 + Lemma C.1(ii)); the `dB`-integral is in `𝒞_{N+1}` (Lemma C.1(i),
`P` of chaos ≤ N). So `p(t1) ∈ 𝒞_{N+1}`.

**Step 3 (the boundary relation, forced).** R.1's stage-2 primal field is admissible on
`[t1, T]` (bounded, `ρ ≥ 1`, zero terminal). Lemma E.2 (specialised by Lemma E.0) with
initial data `y := (q₁, q₂)(t1) ∈ L⁴(ℱ_{t1})` produces a comparison solution
`(q^c, p^c, P^c) ∈ 𝒜₄[t1,T]` with `q^c(t1) = y` and `p^c_T = 0`. The difference of the
given solution's restriction and the comparison lies in `𝒜₄[t1,T]`, solves (A1)–(A3),
and has `q`-difference`(t1) = 0`, `p`-difference`(T) = 0`; Theorem E.3 on `[t1,T]` (with
R.1's field) makes it vanish. Hence the given solution coincides with the comparison on
`[t1,T]`; at `r = t1`,

> `p(t1) = p^c(t1) = m₁(t1) q₁(t1) = g(B_{t1}) · q₁(t1)`.

**Step 4 (the multiplicative boundary kills `q₁(t1)`).** `X := q₁(t1) ∈ 𝒞_{N+1}`
(Step 1) and `gX = p(t1) ∈ 𝒞_{N+1}` (Steps 2–3), with `g` bounded,
`σ(B_{t1})`-measurable, continuous, and non-convergent at `+∞` (periodic non-constant).
Lemmas C.2 and C.3 — applied verbatim as in Theorem C's Step 3, with `(X, gX)` in place
of `(e(t1), δ_Y(t1))` — give `q₁(t1) = 0`, hence `p(t1) = 0`.

**Step 5 (stage 1 dies).** On `[0, t1]` the coefficients are the deterministic constants
`(a, b, θ)`, and the frozen primal field `U^{(1)}(v) := U_F^{froz}(a; t1 − v)`, `W = û =
ŵ ≡ 0` (attempt 7 §2.2's closed form, terminal 0 at `t1`, `ρ^{(1)} ∈ [1, ρ_max] `
bounded) is admissible on `[0, t1]`. Theorem E.3 on `[0, t1]`, with hypotheses
`q(0) = 0` (given) and `p(t1) = 0` (Step 4), gives `(q, p, P) ≡ 0` on `[0, t1]` — in
particular `q₁(t1) = q₂(t1) = 0`.

**Step 6 (stage 2 dies).** Theorem E.3 on `[t1, T]` (R.1's field) with `q(t1) = 0`
(Step 5) and `p_T = 0` (given) gives `≡ 0` on `[t1, T]`. ∎

**Corollary E.5 (both trichotomy witnesses are now excluded from the finite-chaos
sector — PROVEN).** For the staged family and any `T > τ\*`:

- **(branch (i))** any primal kernel element (`y ∈ 𝒦₀`) has `(d, s)` of infinite chaos
  order on stage 1 — attempt 10 Theorem C;
- **(branch (ii))** any adjoint kernel element in `𝒜₄` — in particular any bounded
  Corollary-D.3 certificate `(q(0) = 0, p_T = 0, p₀ ≠ 0)` — has `(q₂, P)` of infinite
  chaos order on stage 1 — Theorem E.4.

The finite-chaos exclusion holds on both sides of the duality pairing. Consequently: any
*finite-chaos-representable* resolution of attempt 8 Theorem 5.1's dichotomy, in either
direction — a multiplicity witness for (i), or a non-solvability certificate for (ii) —
is provably impossible; whichever branch holds beyond τ\*, its decisive object (if it is
a kernel element on either side at all) lives in the infinite-chaos sector.

**Remark E.5′ (hypothesis placement).** The chaos hypothesis on `(q₂, P)` mirrors Theorem
C's on `(d, s)`: it is placed on the two processes that break the system's feedback loop
(hypothesising `(q₂, P)` determines the chaos of `q₁` and `p` by one integration each;
hypothesising, say, `(q₁, P)` works equally — then `p` is one integration from `(q₁,P)`
and `q₂` two, and Step 4 runs unchanged — the statement is given in the form matching
verifier 2's plan). As in Theorem C, the hypothesis does *not* cover general `𝒜₄`
elements: an adjoint kernel element all of whose chaos projections are nonzero is not
excluded. That boundary is real and is inherited, not new (attempt 10 R1/R4 apply
verbatim on this side too).

---

## 6. Consequences for OP-A, and what moved

### 6.1 Status

> Beyond τ\*, for the staged family: the primal kernel (branch (i)'s witness) and the
> adjoint kernel (branch (ii)'s certificate) are **both** now provably empty in the
> entire finite-chaos sector, at every horizon (Theorem C + Theorem E.4). The
> discrete near-null directions measured on both sides — right singular vector: Walsh
> degree 0 (attempt 10 §5); left singular vector: Walsh degree 1, identical between main
> family and control (this round, N2) — both lie inside their respective provably
> kernel-free sectors and show no chaos-mass migration under refinement. A resolution of
> attempt 8's trichotomy via a kernel element on either side must be an intrinsically
> infinite-chaos object; no such object, mechanism, or numerical trace exists anywhere
> in this thread. **OP-A remains open**, unchanged in formal status; the region where
> either a counterexample or a case-(ii) certificate could hide is again strictly
> smaller, now symmetrically on both sides of the duality.

### 6.2 What moved

- **New:** Theorem E.1 / Proposition E.1′ / Corollary E.1″ — verifier 2's obstruction
  upgraded from a numerically-located block to a proven structural theorem (the
  hyperbolicity is forced by no-bluffing + `θ > 0` + `ρ ≥ 1`, for the whole staged
  class), with the dead end for the bounded class *completed* (the needed bounded
  comparison object provably does not exist), and task item (c) settled negatively by
  uniqueness.
- **New:** Lemma E.2 (adjoint generation — the missing mirror of attempt 8 Lemma 2.1)
  and Theorem E.3 (adjoint rigidity in the moments class `𝒜₄`, subsuming Theorem D.8).
  The primal/adjoint asymmetry verifier 2 diagnosed in Definition D.1 is repaired rather
  than worked around.
- **New (the round's core):** Theorem E.4 + Corollary E.5 — the adjoint mirror of
  Theorem C, closing the item attempt 10 §4.4 scoped-and-did-not-attempt and verifier 2
  attempted-and-found-blocked. The finite-chaos exclusion is now two-sided.
- **New (numerical):** the left-singular-vector Walsh diagnostic (attempt 10 checklist
  item 5, previously untested): the adjoint-shadow near-null direction is essentially
  pure Walsh degree 1, *identical* between main family and control, with no migration
  n = 8 → 10 — the adjoint-side analogue of attempt 10 §5's synthesis, with the
  main/control identity as an additional (new-in-kind) argument that the measured
  near-degeneracy is generic conditioning, not a forming mode.
- **Unchanged:** the infinite-chaos sector on both sides (OPEN); attempt 8 §5.5's
  equilibrium-realisation gap; `(Q3)`; attempt 2 §4.4's borderline sliver; OP-B; the
  Markov-throughout blow-up families (outside R.1's scope, hence outside both Theorem C
  and Theorem E.4).

### 6.3 What this changes about the reach of the round-10 machinery

Attempt 10 left the duality "informative, not a shortcut" — the adjoint side was exactly
as hard as the primal side (Corollary D.7), and its rigidity theorem (D.8) was strictly
weaker in class than the primal one (Theorem 3.1's competitors need only `(H4)`). After
this round the two sides are genuinely symmetric in *machinery*: generation (Lemma 2.1 ↔
E.2), rigidity against a field (Theorem 3.1 ↔ E.3), finite-chaos exclusion beyond τ\*
(Theorem C ↔ E.4). What the symmetry still does **not** supply is any Fredholm/index
statement linking the two kernels — "both kernels empty (in a sector)" still cannot be
converted into "invertible (in that sector)", for exactly the non-compactness reasons of
attempt 8 §5.3 / attempt 9 §3, which are untouched here.

---

## 7. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a11_adjoint_mirror.py` | S4 generation identity (general field, sympy, residuals ≡ 0); S5 stage-2 flow matrix `c₁ = ᾱ/ρ`, `c₂ = ᾱ + θ̄(ρ−1)` (symbolic); S6 sign identity `c₁c₂ = ᾱ(ᾱ+θg)/(1+g)` (symbolic); N1 comparison-flow MC (hyperbolicity along the trajectory, moment stability, sup-growth, Girsanov skeleton); N2 Walsh profile of the minimal left singular vector | `a11_adjoint_mirror_out.txt` |
| `a11_left_diag.py` | full degree/level/component profiles of the left near-null direction, main vs control, n ∈ {8,10}, unweighted and probability-weighted, plus the 2nd-smallest left vector | `a11_left_diag_out.txt` |

**Honest notes.**

- All numbers quoted in this note were produced by direct foreground runs of the two
  committed scripts in this session and appear verbatim in the committed output files.
  No background jobs; no interactively-produced-then-quoted numbers.
- N1's fourth-moment estimates (`𝔼|q_T|⁴ ≈ 0.8–1.2·10⁷` across runs) fluctuate by
  ±30% between sample-size/step combinations: the flow's fourth moment is heavy-tailed
  and 2·10⁵ paths do not pin it. Its *finiteness* is a theorem (bounded-coefficient
  linear SDE, BDG + Grönwall — Lemma E.2), not a numerical claim; the MC's load-bearing
  observations are the *second*-moment stability and the sup-growth, both clean.
- N2's left-vector ↔ adjoint-solution correspondence is exact only up to the
  discretisation's basis and scaling choices (the tree operator is assembled in the
  unweighted per-node inner product; `a11_left_diag.py` reports the probability-weighted
  rescaling too — same conclusion, mass 0.994+ at degree 1). The diagnostic is labelled
  NUMERICAL and nothing in §2–§5 rests on it.
- The left near-null direction's *identity* between main and control (to all displayed
  digits, both n) was unexpected and is reported as measured; its natural reading —
  the direction is a property of the shared discretised σ_Y-recursion, insensitive to
  the boundary profile that distinguishes the families — is interpretation, not theorem.
- The `c₁c₂` minimum along the trajectory (`4.09·10⁻¹` over the x-extremes × τ-grid of
  the reference family) is much larger than verifier 2's grid minimum (`1.04·10⁻⁶`)
  because verifier 2 swept `ᾱ ∈ [0, Θ]` including `ᾱ ≈ 0`, which the manufactured
  profile never realises (its `ᾱ₂ ∈ [0.20, 1.20]` — the admissibility check in N1).
  Both numbers are correct for their own domains.

---

## 8. Honest self-assessment

**What I am confident in.** Theorem E.1 is two lines on top of machine-checked algebra
(S5/S6) and previously-verified inputs (`ρ ≥ 1`; Lemma 5.1's class definition). Lemma
E.2's only substantive content is the (A3)-identity, machine-checked in all jet variables
(S4) and hand-checked in the frozen sub-case; the rest is construction-by-definition plus
standard linear-SDE moments. Theorem E.3 is Theorem D.8's own proof with Hölder
bookkeeping; every step that could hide an issue (the true-martingale verification, the
semimartingale-decomposition matching, the Grönwall closure) is written out above.
Theorem E.4 is verifier 2's own seven-step plan with the broken step replaced; Steps 1–2
and 4 are verbatim transplants of Theorem C's chaos steps (twice-verified in round 10).

**Where a verifier should push hardest.**
1. **Theorem E.3, Step 1's integrability.** The Hölder splits are elementary but the
   class bookkeeping (`𝒮⁴` vs `ℍ^{2,4}`, and that `d′, s′` genuinely satisfy
   `𝔼(∫(d′)²)² < ∞`) is exactly the kind of place FBSDE arguments die. Re-derive the six
   term-bounds independently.
2. **Lemma E.2's moment estimate** for the linear SDE with progressive (not
   deterministic) bounded `Θ` — standard, but confirm the BDG + Grönwall chain and that
   `y ∈ L⁴(ℱ_t)` (not `L^∞`) suffices everywhere it is used (Theorem E.4 Step 3 uses
   exactly `L⁴`).
3. **Proposition E.1′.** The support theorem is cited-standard; the skeleton-growth
   lemma's `λ^{−1/2}`-window perturbation argument is this round's own and should be
   re-derived (the point to check: the error term's exponent excess `λ·δ(ε)·ε` really is
   λ-independent for `ε = λ^{−1/2}` and Lipschitz eigen-fields). Note E.1′ is
   load-bearing only for the *dead-end* half (E.1″); Theorems E.2–E.4 are independent
   of it.
4. **Theorem E.4, Step 3**: the difference argument needs the comparison solution's
   membership in `𝒜₄[t1,T]` *and* the given solution's restriction in `𝒜₄[t1,T]` —
   both are immediate, but confirm no circularity (E.3 is applied with R.1's stage-2
   field, whose admissibility is round-9-verified, not established here).
5. **The chaos steps' transplant**: Step 1 needs the stage-1 coefficients deterministic
   (they are constants `a, b` — but confirm no hidden use of `q₂`'s own equation, which
   would re-enter the feedback loop the hypothesis breaks).
6. **Sign conventions in Lemma E.0** against verifier 2's `c₂ = ᾱ + θ(ρ−1)` (they
   match; both trace to `m₁ = +2(ρ−1)/β ≥ 0`).

**The one place I would bet against myself.** If anything here is wrong it is most
likely the exponent bookkeeping in E.3 Step 1 (a missing fourth-moment where an
eighth-moment is silently needed, or vice versa) — the *shape* of the argument is safe
(all objects have all moments except the given adjoint solution, which has exactly the
`𝒜₄` that every displayed bound consumes), but the constants discipline deserves a
hostile re-derivation. A failure there would force `𝒜₄ → 𝒜_{4+ε}` or `𝒜₈`, changing
no conclusion (Lemma E.2's comparison objects have all moments, and Definition D.1's
bounded class sits inside every `𝒜_p`).

**What is numerical only.** §7's N1–N2 in their entirety. No theorem rests on them; N1
corroborates E.1′/E.2's moment split, N2 is the adjoint-side analogue of attempt 10 §5's
diagnostic.

---

## 9. Verification checklist for the adversarial pass

1. **Re-run `a11_adjoint_mirror.py` and `a11_left_diag.py`** (foreground, ~3 min total);
   confirm bit-for-bit reproduction of the committed outputs. Re-derive S4's two
   identities by hand for at least one more sub-case beyond the frozen one (suggest:
   `W = 0`, `û ≠ 0`).
2. **Attack Theorem E.3's Step 1** (item 1 of §8). Also check the claim that Step 3's
   semimartingale-decomposition matching needs no integrability at all.
3. **Attack Theorem E.4's Step 3–4 seam**: the boundary relation is derived via
   uniqueness *in* `𝒜₄`, and the chaos argument then runs on the boundary variables.
   Confirm the two steps compose without the given solution needing any chaos property
   on stage 2 (it does not — check).
4. **Proposition E.1′'s skeleton lemma** (item 3 of §8): re-derive; alternatively replace
   it by any independent proof of unboundedness (e.g. an exact computation in a
   constant-coefficient sub-limit) — the proposition's conclusion, not its method, is
   what E.1″ consumes.
5. **Probe the class boundary**: is there a natural class between `𝒜₄` and `L^∞` in
   which E.3 fails? (Prediction: no — the proof only ever uses the four displayed
   moments.) Conversely, can `𝒜₄` be weakened to `𝒮^{2+ε}`? (Prediction: yes with
   `ℍ^{1+ε/2,·}`-type bookkeeping, at zero gain for any current application.)
6. **The left-vector diagnostic**: check the bit conventions (reuses `a10_chaos_walsh`'s
   `fwht` + `degree_profile` unchanged, which verifier 1 cross-implemented in round 10),
   and test the main/control identity finding at a third `(n, L)` point. If the identity
   breaks somewhere, the interpretation (§7, note 4) weakens but nothing else changes.
7. **Literature guard**: the moments-class relaxation (field-admissibility on one side,
   `𝒮^p`-solutions on the other) is the standard decoupling-field asymmetry
   (Ma–Wu–Zhang–Zhang; Fromm–Imkeller), already flagged as such in attempt 8 Remark
   2.5′; check whether the *adjoint-side* version (generation from the involution field)
   appears anywhere in the linear-FBSDE literature (Yong's mixed initial-terminal
   solvability papers are the natural place). If found, Lemma E.2/Theorem E.3 gain a
   citation; the content here is unaffected.
8. **Scope discipline**: confirm the note nowhere claims Theorem E.4 for the
   Markov-throughout blow-up families (it must not — no R.1, no route), and that
   Corollary E.5's "certificate" language stays within Remark E.3″'s stated pairing
   scope.

---

## Citations (checked against primary sources as noted)

- Attempts 1–10 of this thread and their verifications, as cited inline. Load-bearing
  imports: attempt 6 Theorem 2.3 (`ρ ≥ 1`), attempt 7 Lemma 5.1 / §2.2 / Theorem 4.1(iv)
  / Theorem 5.2, attempt 8 Definition 1.1 / Lemma 2.1 / Theorem 3.1 / Corollary 2.6,
  attempt 9 Theorem R.1 (CONFIRMED round 9), attempt 10 Theorem C / Lemmas C.1–C.3 /
  Theorems D.2, D.5, D.6, D.8 / Corollary D.7 (CONFIRMED twice, round 10), and
  attempt 10 verification #2 §6 (the obstruction this round resolves).
- D. W. Stroock, S. R. S. Varadhan, *On the support of diffusion processes with
  applications to the strong maximum principle*, Proc. Sixth Berkeley Symp. Math.
  Statist. Prob., vol. III (1972), 333–359 — verified this round (projecteuclid /
  Berkeley proceedings record: title, authors, venue, pages).
- A. Millet, M. Sanz-Solé, *A simple proof of the support theorem for diffusion
  processes*, Séminaire de Probabilités XXVIII (1994), 36–48 — verified this round
  (numdam record: authors, title, volume, year, pages). Used as the cited-standard
  input of Proposition E.1′ only; the time-dependent-coefficient extension is by the
  standard device of adjoining time as a state component, flagged in the proof.
- No new arXiv-level literature was needed for this round's positive results (the repair
  reuses this thread's own machinery); checklist item 7 records the one place a fresh
  search could add a citation.
