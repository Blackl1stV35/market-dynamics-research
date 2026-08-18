# Problem 4, Attempt 21 — the realizable slice in closed form: the class-ℛ variational system, its one-sided weight ρ_gen = 1 − ψ′, and rigidity under the equilibrium's own gradient field

**Date:** 2026-08-18. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–20. Code (all new this round, in `research/problem4_kyle_back/`):
`a21_symbolic.py` (S1–S4: the general-position variational system, the D-solve and
ρ_gen = 1 − ψ′, the verification identity, the sign/dictionary facts →
`a21_symbolic_out.txt`); `a21_quadratic_family.py` (CTRL: attempt 1's reference model
reproduced; MAIN: the explicit realizable family Q(c,R), its equilibrium branch, signs,
gain crossing, ρ_gen certificate, and the two identity checks →
`a21_quadratic_family_out.txt`).

**Task, as set for this round (attempt 20 §7, read directly, plus its RG.3/RG.4
warnings).** Attempt 20 (twice CONFIRMED) proved that the operator whose kernel attempt 19
established is the linearization of **no** [QZ] equilibrium (RG.1/RG.2), that
deterministic-constant coefficient blocks with β > 0 are unrealizable outright (RG.3,
killing the staged class and the R.1 reduction as tools for realizable families), and that
the frozen class of rounds 2–19 contains no equilibrium linearization at all (RG.4). Its
§7 roadmap for round 21+: the bifurcation route to an OP-A counterexample needs the
variational operator `𝐋_T = DF[Y₀(T)]` of a *genuine* equilibrium — class ℛ of Definition
5.1: diagonal (α ≡ θ), one-function (H) freedom, posterior-pinned weights, general-position
couplings, "random coefficients riding the posterior" — with the staging/Fourier machinery
unavailable and "the a10–a12 chaos grading the plausible survivor." The brief for this
round: first determine the ACTUAL scope (what kind of family survives RG.1 + RG.3 + RG.4),
then construct an explicit realizable example, then begin whatever spectral analysis
honestly transfers — without forcing either a resolution or a reuse-the-old-tools claim.

---

## 0. Summary of results

**Verdict in one paragraph.** The scope determination (task step 1) changes the round's
shape, and the honest finding is *structural, and points the opposite way from the frozen
slice*: the class-ℛ variational system can be written down in closed form (Theorem V.0 —
the exact general-position linearization for N = 2, coefficient septuple
`(θ¹, θ², β¹, β², x)` riding the equilibrium, all coefficient bounds automatic), and its
decoupling structure turns out to be governed by a weight that this thread computed in its
very first round and then never met again: the generated-integrand solve of the
variational system is invertible exactly with determinant

> **ρ_gen = 1 − ψ′ — attempt 1 Lemma 6.1's consistency-map derivative — and under the
> equilibrium sign structure (belief-monotonicity + convexity) ρ_gen ≥ 1, uniformly, at
> every horizon** (Theorem V.1; at the freeze it collapses to rounds 2–19's ρ = 1 − ½βU,
> which identifies attempt 6 Theorem 2.3's ρ ≥ 1 as the frozen shadow of Lemma 6.1).

On that structure the a5/a8 verification pattern rebuilds in general position (Theorem
V.2, PROVEN, machine-checked, self-contained): *given* an admissible variational field,
the class-ℛ kernel is trivial against arbitrary path-dependent competitors — no
smallness, no Markov hypothesis on the competitor, no sign condition beyond the weight
bound. And the admissible field for a Markov equilibrium is not a new object to be
constructed: it is **the equilibrium's own gradient field** `U^i = ∂ₓu_i(t, X_t)` — the
chain-rule Proposition V.3 (hand-proved, numerically locked at finite-difference level
along a computed branch) shows it solves the general-position Riccati system (Q_ℛ)
exactly. Consequently (Corollary V.4, conditional): **at every horizon at which the
Markov equilibrium exists with belief-monotone signs and bounded first/second
x-derivatives — i.e. under exactly Gap G2's numerically-supported regularity — the
variational operator 𝐋_T has trivial kernel; there is no spectral crossing to find on
the realizable slice, at any horizon, including far beyond every blow-up horizon of the
frozen program.** The a17–a19 crossing is thereby localized: it *needed* the two freedoms
(determinism, freeze) that RG.3/RG.4 showed realizability removes — removing them does
not merely block the old proof route, it (conditionally) reverses the spectral verdict.
Task step 2 is delivered as the explicit minimal-randomness realizable family Q(c,R)
(capped-quadratic cost): β^i ≡ 1/c deterministic, θ^i = Ẑ^i/c random riding the
posterior, equilibrium branch computed to τ = 8 with signs exact, cap provably inactive,
gain crossing τ\*_quad ≈ 1.789, and the certificate ρ_gen ∈ [1, 1 + g] measured along the
branch — the seed data any future realizable-slice round needs. Honest scoping of task
step 3: on the Markov slice **no spectral machinery is needed at all** (the a10–a12
chaos grading included — the correct tool was the thread's oldest structure, not its
newest); what remains for OP-A's counterexample direction is exactly {G2 failure,
non-Markov equilibria, finite-separation multiplicity}, each stated precisely in §7.
**OP-A remains open in both directions.**

Item by item:

1. **(Theorem V.0 — the class-ℛ variational system in closed form; PROVEN,
   machine-checked S1.)** The exact linearization of the N = 2 [QZ] system at a single
   equilibrium, in reduced variables: five scalar processes `(ξ, ΔY¹, ΔY², ΔZ¹, ΔZ²)`
   (ξ := ΔX¹; conservation gives ΔX² = −ξ), coefficient septuple
   `(θ¹, θ², β¹, β², x)` with θ^i = ∂zH(Ẑ^i), β^i = ∂²H(Ẑ^i), x = X¹ the posterior.
   All (H1)-type bounds are automatic (|θ^i| ≤ Θ, β^i ∈ [0, L₁], x ∈ [0,1]); under
   no-bluffing θ¹ ≥ 0 ≥ θ² and β^i ≥ 0 are forced, not assumed. The freeze
   specialization (x ≡ ½, θ¹ = −θ² = θ̄, β^i = β) reproduces attempt 2 §1.1's frozen
   system on the diagonal ᾱ = θ̄ exactly, and the general-position couplings RG.4
   identified as lost are present with explicit coefficients. This is task step 1's
   characterization: a coefficient family is an equilibrium linearization iff it is this
   system evaluated along an admissible equilibrium — one convex function H (plus
   priors, horizon) of freedom, nothing else.

2. **(Theorem V.1 — the variational weight; PROVEN, machine-checked S2/S4.)** For any
   field ansatz ΔY^i = U^i ξ, the integrand-matching solve for (ΔZ¹, ΔZ²) is a 2×2
   linear system with determinant
   > `ρ_gen = 1 − x(1−x)(β¹U¹ − β²U²) = 1 − ψ′(Lemma 6.1, w_i → U^i)`,
   and closed-form solution `S = (p₀ + p₁û¹ + p₂û²)/ρ_gen`, `D^i = U^i S + û^i`. Under
   `U¹ ≤ 0 ≤ U²`, `β^i ≥ 0` (belief-monotonicity + convexity): **ρ_gen ≥ 1** — the
   one-sided resonance of attempt 1, now load-bearing. Frozen dictionary: at the freeze
   ρ_gen = 1 − ½β·U_frozen with U_frozen = (U¹−U²)/2 — rounds 2–19's ρ exactly.

3. **(Theorem V.2 — general-position rigidity given a field; PROVEN, self-contained,
   machine-checked S3.)** If an admissible variational field exists on [0,T]
   ((U, û) ∈ L^∞, (Q_ℛ)-solution, ess inf ρ_gen > 0 — automatic ≥ 1 under the signs),
   then the only (H4)-solution of the class-ℛ system with ξ₀ = 0 and zero terminal data
   is zero: **ker 𝐋_T = {0}**, against arbitrary progressively-measurable competitors.
   Mechanism: Λ^i := ΔY^i − U^i ξ has martingale integrand `(I − U⊗p)ν` and drift
   `M̃ν` — exactly linear in ν := ΔZ − Dξ with **no residual ξ-dependence** (the
   machine-checked cancellation, the general-position analogue of a8 Lemma 2.2) — and
   M̃ contains no ρ_gen at all; energy + backward Grönwall finishes.

4. **(Proposition V.3 — the gradient field solves (Q_ℛ); PROVEN-modulo (REG),
   numerically locked.)** At a Markov equilibrium `Y^i = u_i(t, X_t)`,
   `U^i := ∂ₓu_i(t, X_t)`, `û^i := ∂²ₓu_i·σ` solves (Q_ℛ) — the proof is the
   x-derivative of the equilibrium PDE plus two exact identities: S = ∂ₓσ (the
   implicit-function derivative of the consistency fixed point — measured at relative
   1.5·10⁻³ along the computed branch) and R = ∂ₓX̄ (measured 3.5·10⁻³); the full
   (Q_ℛ)-residual check passes at finite-difference level (deep-interior relative
   ~10⁻³).
   (REG) = u_i ∈ C^{1,2} with bounded ∂ₓu, ∂²ₓu up to the (degenerate) boundary — Gap
   G2's regularity half, honestly a hypothesis.

5. **(Corollary V.4 — no crossing on the realizable slice; conditional.)** Under (REG)
   + belief-monotonicity (the measured sign structure) + existence of the equilibrium
   branch at horizon T: ker 𝐋_T = {0}. Hence the a20 §7 roadmap's steps 2–3 (kernel +
   transversality) **cannot be satisfied on the belief-monotone Markov branch at any
   horizon** — the realisation program's remaining obstructions {determinism, freeze}
   are not repairable gaps in the crossing argument; their removal (conditionally)
   *reverses the spectral verdict*. Consistency: attempt 20 §6's diagonal-frozen D1
   crossing stands — D1 is not realizable and its (frozen) field blows up at L\*(D1),
   so V.2's hypothesis correctly fails there; on the realizable slice the candidate
   field is the equilibrium's own gradient, and nothing in 21 rounds of numerics shows
   it blowing up (reference branch smooth to τ = 20; Q(1,3) branch smooth to τ = 8 with
   ρ_gen growing *away* from degeneracy).

6. **(The explicit realizable family Q(c,R) — task step 2; NUMERICAL branch data,
   PROVEN admissibility.)** Capped-quadratic cost H(z) = z²/2c (|z| ≤ R), Θ = R/c,
   L₁ = 1/c: on the computed branch the cap is *never active* (max|Ẑ^i| = 2 < R = 3,
   uniform margin 1), so along the equilibrium β^i ≡ 1/c **deterministic** and
   θ^i = Ẑ^i/c random — the minimal-randomness member of ℛ, showing RG.3's determinism
   obstruction binds exactly α, never β. Branch to τ = 8 (M = 201/301, two steps):
   no-bluffing and belief-monotonicity exact at all τ; gain crossing
   **τ\*_quad = 1.7885** (refined; 1.7945 coarse) — earlier than the reference model's
   3.0902 (no ∂²H self-quenching), so this family enters the beyond-all-Lipschitz-
   certificates regime early while its variational weight satisfies ρ_gen ∈ [1, 1+g]
   (max 4.50 at τ = 8): **the larger the feedback gain, the further the weight moves
   from degeneracy** — the one-sidedness in action, measured. Control: the same solver
   at the reference model reproduces attempt 1 §7.1's committed gain table
   (0.3024/0.6425/0.9714 at τ = 1/2/3; τ\* = 3.0907 vs 3.0902) at coarse resolution.

7. **(Task step 3, scoped honestly.)** On the Markov realizable slice no spectral
   machinery is needed — not the staging/Fourier chain (unavailable, RG.3/RG.4), and
   not the a10–a12 chaos grading either (the mandate's flagged "plausible survivor" is
   not in fact needed here): the correct instrument was the thread's oldest structure
   (Lemma 6.1 + the a5/a8 verification pattern), rebuilt in general position. The chaos
   grading's natural future role is the **non-Markov-equilibrium** regime, where no
   PDE/field handle exists — but no concrete non-Markov equilibrium candidate exists to
   attack, and this round does not manufacture one.

**Nothing in attempts 1–20 or their verifications is refuted.** Attempt 19's Theorem
CM.5 and attempt 20's §6 probe concern the frozen/staged operator and stand exactly as
stated; this round explains *why* their crossing cannot survive realisation
(conditionally), rather than contradicting it. Attempt 1 §8.5's twenty-rounds-old
promissory note ("if G2 holds … a conditional theorem worth writing out") is finally
written out, at the linearized level, in the exact form the realisation program needs.
**OP-A remains open in both directions**; §7–§8 state precisely what remains.

---

## 1. Scope determination (task step 1): what survives RG.1 + RG.3 + RG.4

### 1.1 The primary objects (attempt 1 §1.3/§3, re-read from source)

N = 2, values v = (+1, −1) (the thread's normalization; general values rescale), prior
p₁ ∈ (0,1). Equilibrium = bounded-X solution of

> **(F)** `dX^i = X^i(θ^i − X̄)(dB − X̄ dt)`, `X̄ = Σ_j X^j θ^j`, `θ^i = ∂_zH(Ẑ^i)`,
> **(B)** `Y^i_t = ∫_t^T H(Ẑ^i)ds − ∫_t^T Z^i dB`, `Ẑ^i = v_i + Z^i − v·X`,

H convex, H(0) = 0, ∂_zH(0) = 0, ‖∂_zH‖_∞ = Θ, Lip(∂_zH) = L₁. The exact two-solution
difference system (attempt 1 §3) has chord coefficients `(α^i, β^i, θ^i, X̃^i)`; in the
coalescence limit (RG.1) `α^i → θ^i = ∂_zH(Ẑ^i)`, `β^i → ∂²H(Ẑ^i)`, `X̃^i → X^i`. The
variational (linearized) system at a single equilibrium is therefore the difference
system with those substitutions made — no freezing, no staging, no freed processes.

### 1.2 What the three obstructions jointly leave

- **(RG.1, diagonal):** the backward drift slopes are the *rates themselves* — one
  process θ^i per type, playing both roles.
- **(RG.3, determinism):** wherever β^i > 0 on the support of Ẑ^i, the coefficient
  θ^i = ∂_zH(Ẑ^i) is a nondegenerate function of the (random) operating point — the
  coefficients are genuinely random, except in the degenerate flat spots of H.
  *Sharpness anchor (new, small):* the flat-cost model H(z) = ½ max(|z| − z₀, 0)²
  (capped), z₀ > 2, has the no-trade equilibrium X ≡ p, Y ≡ 0, Z ≡ 0 with linearization
  coefficients (θ^i, β^i, x) ≡ (0, 0, p₁) — deterministic constants, realizable, with
  β = 0: RG.3's boundary case is attained, and its kernel is trivially empty. The
  deterministic corner of ℛ exists and is rigid; everything interesting is random.
- **(RG.4, freeze):** the weights are the posterior diffusion x_t itself, and all the
  general-position couplings (the `(θ¹+θ²)/2·d` drift in the δ_Y-equation, the
  x-asymmetric β-weights, the revived X̄-drift) must be carried.

So the answer to "what kind of family CAN satisfy (a)+(b)+(c)" is: exactly the system of
Theorem V.0 below, evaluated along an admissible equilibrium — with the coefficient
randomness *derived* (via H's derivatives at the equilibrium's own operating points),
never prescribed. The only freedom is H (and priors, horizon), threaded through the
nonlinear equilibrium — Definition 5.1's (C1)–(C4), now with the system written out.

### 1.3 Standing classes

**(H4-gen)** solutions `(ξ, ΔY¹, ΔY², ΔZ¹, ΔZ²)`: ΔZ^i ∈ ℍ², ξ ∈ 𝒮², ΔY^i continuous
adapted (then automatically ∈ 𝒮², §4). Competitors are arbitrary progressively
measurable processes in this class — no Markov structure anywhere.

**Kernel.** `𝒦₀(𝐋_T) := {(H4-gen)-solutions on [0,T] with ξ₀ = 0, ΔY^i_T = 0}`. A
Lyapunov–Schmidt/bifurcation construction of a second equilibrium from the branch needs
𝒦₀(𝐋_T) ≠ {0} at some T (a20 §7 step 2); Corollary V.4 is the (conditional) statement
that this input never materializes on the belief-monotone Markov branch.

---

## 2. Theorem V.0 — the class-ℛ variational system in closed form (PROVEN)

**Theorem V.0.** Let (X, Y, Z) be an admissible N = 2 equilibrium, and write x := X¹,
θ^i := ∂_zH(Ẑ^i), β^i := ∂²H(Ẑ^i) (defined a.e.; everywhere if H ∈ C²),
X̄ = xθ¹ + (1−x)θ², σ := x(1−x)(θ¹ − θ²) (= σ¹ = −σ², the posterior's diffusion). The
variational system at (X, Y, Z), in the variables (ξ, ΔY^i, ΔZ^i) with ΔX¹ = ξ = −ΔX²
(conservation) and v·ΔX = 2ξ, is *exactly*:

> **(VF)** `dξ = Δσ¹ dB − [Δσ¹ X̄ + σ ΔX̄] dt`,
> `ΔX̄ = (θ¹−θ²)ξ + xβ¹(ΔZ¹ − 2ξ) + (1−x)β²(ΔZ² − 2ξ)`,
> `Δσ¹ = ξ(θ¹ − X̄) + x(β¹(ΔZ¹ − 2ξ) − ΔX̄)`,
> **(VB^i)** `dΔY^i = −θ^i(ΔZ^i − 2ξ) dt + ΔZ^i dB`, `ΔY^i_T = 0`.

All coefficient processes are automatically bounded (|θ^i| ≤ Θ, β^i ∈ [0, L₁],
x ∈ [0,1]); under no-bluffing (Ẑ¹ ≥ 0 ≥ Ẑ², the measured equilibrium sign structure,
attempt 1 §7.4) the signs θ¹ ≥ 0 ≥ θ², β^i ≥ 0 are forced by convexity + ∂_zH(0) = 0.

*Proof.* Linearize (F)+(B) directly: Δθ^i = β^iΔẐ^i with ΔẐ^i = ΔZ^i − 2ξ;
Δ(X̄) as displayed; ΔH^i = θ^iΔẐ^i (chord → derivative, RG.1); the forward equation's
linearization is `dΔX¹ = [ΔX¹(θ¹−X̄) + X¹(Δθ¹ − ΔX̄)](dB − X̄dt) − X¹(θ¹−X̄)ΔX̄ dt
= Δσ¹dB − [Δσ¹X̄ + σΔX̄]dt`. Machine check (`a21_symbolic.py` S1): in the
(e, d, s, δ_Y, σ_Y) variables of rounds 2–20 (e = 2ξ, d = ΔZ¹−ΔZ², s = ΔZ¹+ΔZ²) the
reduction gives, with b_x := xβ¹+(1−x)β², b_d := xβ¹−(1−x)β²,

> `ΔX̄ = e[(θ¹−θ²)/2 − b_x] + ½ b_x s + ½ b_d d`,
> `δ_Y-drift = −[(θ¹−θ²)/2·s + (θ¹+θ²)/2·d − (θ¹−θ²)e]` (RG.4's display, α = θ),
> `σ_Y-drift = −[(θ¹+θ²)/2·s + (θ¹−θ²)/2·d − (θ¹+θ²)e]`,

all residuals identically 0; the freeze specialization (x = ½, θ¹ = −θ² = θ̄,
β^i = β) reproduces attempt 2 §1.1's frozen system with ᾱ = θ̄ term-for-term (four
zero residuals: ΔX̄, Δσ¹ = ¼βd, the ξ-drift −(κe + ½θ̄βs)/2, and the ΔY¹-drift); and
the general-position d-coefficient of the δ_Y-drift is −(θ¹+θ²)/2 — RG.4's lost
coupling, present with its exact coefficient. ∎

**Remark V.0′ (what "characterized" means).** Theorem V.0 + (C1)–(C4) is a complete
answer to task step 1 at the linearized level: any realizable family *is* this system
along an equilibrium; conversely every admissible equilibrium generates one. The
degrees of freedom are H (one convex function), (p_i, v_i), T — exactly Definition 5.1's
accounting, now with the system's coefficients and couplings explicit rather than
abstract.

---

## 3. Theorem V.1 — the variational weight is Lemma 6.1's one-sided factor (PROVEN)

**Setup.** A *variational field* is a pair of semimartingales
`dU^i = u^i dt + û^i dB`, `U^i_T = 0`, intended to decouple ΔY^i = U^i ξ. Matching the
martingale integrands of ΔY^i = U^iξ requires `ΔZ^i = U^iΔσ¹ + û^iξ`, and since Δσ¹ is
itself linear in (ξ, ΔZ¹, ΔZ²), this is a 2×2 linear solve. Write

> `p₀ := ∂Δσ¹/∂ξ = (θ¹ − X̄) + x(−2β¹ − r₀)`, `r₀ := (θ¹−θ²) − 2(xβ¹ + (1−x)β²)`,
> `p₁ := ∂Δσ¹/∂ΔZ¹ = x(1−x)β¹`, `p₂ := ∂Δσ¹/∂ΔZ² = −x(1−x)β²`,
> `r₁ := ∂ΔX̄/∂ΔZ¹ = xβ¹`, `r₂ := ∂ΔX̄/∂ΔZ² = (1−x)β²`.

**Theorem V.1.** (i) The integrand solve `(I − U⊗p)ΔZ = (U^ip₀ + û^i)ξ` has determinant

> **`ρ_gen := det(I − U⊗p) = 1 − x(1−x)(β¹U¹ − β²U²) = 1 − ψ′`**,

where ψ′ is attempt 1 Lemma 6.1's consistency-map derivative with (w₁, w₂) → (U¹, U²);
whenever ρ_gen ≠ 0 the solution is `ΔZ^i = D^iξ` with

> **`S := Δσ¹/ξ = (p₀ + p₁û¹ + p₂û²)/ρ_gen`, `D^i = U^i S + û^i`,**
> `R := ΔX̄/ξ = r₀ + r₁D¹ + r₂D²`.

(ii) **Sign rigidity:** if `U¹ ≤ 0 ≤ U²` (belief-monotonicity) and β^i ≥ 0 (convexity),
then `ρ_gen − 1 = x(1−x)[β¹(−U¹) + β²U²] ≥ 0`: **ρ_gen ≥ 1**, for every horizon, with
no smallness anywhere. (iii) **Frozen dictionary:** at x ≡ ½, β^i = β,
ρ_gen = 1 − ½β·U_frozen with U_frozen := (U¹ − U²)/2 (the δ_Y = U_frozen·e field) —
rounds 2–19's weight ρ exactly; attempt 6 Theorem 2.3's ρ ≥ 1 is the frozen shadow of
(ii).

*Proof.* (i) is the rank-one-update determinant plus direct substitution (machine
checks S2(a)–(d): the residuals `ρ_gen − (1−ψ′)`, both integrand-matching residuals,
`S − Δσ¹/ξ`, and `det − ρ_gen` are all identically 0). (ii) is the displayed
decomposition (machine check S4, plus a 2·10⁵-draw grid check: min ρ_gen = 1.0000
over sign-respecting draws). (iii) is direct substitution (machine check S4, residual
0). ∎

**Remark V.1′ (the structural point).** The dangerous direction for the weight is
ρ_gen → 0 (degenerate solve — the resonance direction) or U unbounded (field blow-up).
The equilibrium sign structure *pins the weight away from 0 unconditionally*: a large
feedback gain g = |ψ′| makes ρ_gen = 1 + g *larger*. This is attempt 1 §6's one-sided
resonance, surfacing 20 rounds later as the exact invertibility condition of the
realizable variational solve. What the signs do NOT control is boundedness of U itself —
that is Gap G2's other half, and it is exactly where the frozen program's blow-up lived
(|U| ↑ ∞ at τ\* for freed families, attempt 7). The dividing line between the frozen
crossing and realizable rigidity is therefore *not* the weight's sign — both have
ρ ≥ 1 — but whether the field stays bounded, which for freed families provably fails
(a7/a8) and for the equilibrium's own gradient field is (REG)/G2.

---

## 4. Theorem V.2 — general-position rigidity given an admissible field (PROVEN)

**Definition 4.1 (admissible variational field).** On [0,T]: progressively measurable
`(U¹, U², û¹, û²) ∈ L^∞` with U^i continuous, `dU^i = u^i dt + û^i dB`, `U^i_T = 0`,
satisfying the **general-position Riccati system**

> **(Q_ℛ)** `u^i = U^i(S X̄ + σ R) − û^i S − θ^i(D^i − 2)`, `i = 1, 2`,

with S, D^i, R as in Theorem V.1(i), and `ess inf ρ_gen ≥ ρ₀ > 0`. Under the sign
structure `U¹ ≤ 0 ≤ U²`, β^i ≥ 0 the weight condition holds automatically with ρ₀ = 1
(Theorem V.1(ii)). Note S, D^i, R are then bounded (numerators bounded by model
constants and ‖U‖, ‖û‖; denominator ≥ ρ₀), and `(I − U⊗p)^{-1}` is bounded (entries of
the adjugate bounded, determinant ≥ ρ₀).

**Theorem V.2.** Let the coefficient processes `(θ¹, θ², β¹, β², x)` be those of any
admissible equilibrium (or, more generally, any progressively measurable processes with
|θ^i| ≤ Θ, β^i ∈ [0, L₁], x ∈ [0,1], with X̄, σ defined by the same formulas). If an
admissible variational field exists on [0,T], then the only (H4-gen)-solution of
(VF)+(VB¹)+(VB²) on [0,T] with ξ₀ = 0 and ΔY^i_T = 0 is the zero solution:
**𝒦₀(𝐋_T) = {0}**. No Markov, sign, or smallness hypothesis on the competitor.

*Proof.* Let (ξ, ΔY, ΔZ) be such a solution. Set `ν^i := ΔZ^i − D^iξ` (∈ ℍ²: ΔZ ∈ ℍ²,
D bounded, ξ ∈ 𝒮²) and `Λ^i := ΔY^i − U^iξ`. First, ΔY^i ∈ 𝒮²: from (VB^i) with zero
terminal, `ΔY^i_t = 𝔼_t[∫_t^T θ^i(ΔZ^i − 2ξ)ds]`, and Doob + Cauchy–Schwarz give the
𝒮²-bound from ΔZ ∈ ℍ², ξ ∈ 𝒮². Hence Λ ∈ 𝒮².

*Step 1 (the two identities; machine checks S3(a)–(c), each residual identically 0 in
all jet variables).* Using Δσ¹ = Sξ + p·ν and ΔX̄ = Rξ + r·ν (linearity of the
variational quantities plus the definitions of S, D, R):

> `integrand(Λ^i) = ΔZ^i − U^iΔσ¹ − û^iξ = [(I − U⊗p)ν]^i` — the ξ-terms cancel by
> the definition of D;
> `drift(Λ^i) = −θ^i(ΔZ^i − 2ξ) + U^i(Δσ¹X̄ + σΔX̄) − u^iξ − û^iΔσ¹ = [M̃ν]^i`,

where the ξ-coefficient vanishes **identically given (Q_ℛ)** (this is exactly how (Q_ℛ)
is derived, and the cancellation is the machine-checked general-position analogue of
attempt 8 Lemma 2.2's `∂_e drift(Λ) ≡ 0`), and

> `M̃^i_j = −θ^i δ_{ij} + U^i(X̄ p_j + σ r_j) − û^i p_j`

is **bounded** — note M̃ contains no ρ_gen and no D: only model constants and (U, û).

*Step 2 (energy).* Itô on |Λ|² between τ and T with Λ_T = 0; the local martingale
`∫Λ·(I−U⊗p)ν dB` is a true martingale (Λ ∈ 𝒮², integrand ∈ ℍ², BDG + Cauchy–Schwarz).
Writing w := (I−U⊗p)ν and C₀ := ‖M̃(I−U⊗p)^{-1}‖_∞ < ∞:

> `𝔼|Λ_τ|² + 𝔼∫_τ^T |w|² = 2𝔼∫_τ^T Λ·M̃ν ≤ 2C₀𝔼∫_τ^T|Λ||w|
> ≤ 2C₀²𝔼∫_τ^T|Λ|² + ½𝔼∫_τ^T|w|²`,

so `𝔼|Λ_τ|² ≤ 2C₀²𝔼∫_τ^T|Λ|²` and backward Grönwall gives Λ ≡ 0, then w ≡ 0 in ℍ²,
then ν ≡ 0 (bounded inverse).

*Step 3 (forward closure).* ΔZ^i = D^iξ, so Δσ¹ = Sξ, ΔX̄ = Rξ and (VF) becomes the
homogeneous linear SDE `dξ = ξ[S dB − (SX̄ + σR)dt]` with bounded coefficients and
ξ₀ = 0: ξ ≡ 0 (the solution is ξ₀ times a stochastic exponential). Then ΔZ ≡ 0 and
ΔY = Λ + Uξ ≡ 0. ∎

**Remark V.2′ (scope).** (i) The theorem quantifies over arbitrary path-dependent
competitors — the same scope pattern as attempt 5 Theorem 5.3 / attempt 8 Theorem 3.1,
now for the general-position system. (ii) At the freeze it recovers the diagonal
(ᾱ = θ̄) case of the frozen rigidity theory; the frozen theory's freed ᾱ has no slot
here, by RG.1 — realizable systems simply do not have that dial. (iii) Existence of an
admissible field on a *short* horizon for arbitrary admissible coefficient processes
should follow by an a8-Theorem-4.2-type fixed point; this round does not redo it,
because §5 supplies the field globally (conditionally) in the case that matters.

---

## 5. Proposition V.3 + Corollary V.4 — the field is the equilibrium's own gradient

### 5.1 The chain-rule proposition

**Proposition V.3 (PROVEN-modulo (REG)).** Let the equilibrium be Markov:
`Y^i = u_i(t, x_t)`, `Z^i = w_i σ` with `w_i = ∂ₓu_i`, σ the consistency-fixed-point
diffusion (attempt 1 §7), and assume

> **(REG)** u_i(τ,·) ∈ C³ in x with ∂ₓu_i, ∂ₓ²u_i bounded on [0,T]×[0,1], the PDE
> satisfied classically, and the consistency root nondegenerate (ρ_gen > 0 — automatic
> ≥ 1 under belief-monotonicity).

Then `U^i := w_i(t, x_t)`, `û^i := ∂ₓw_i·σ` is an admissible variational field on
[0,T]: it solves (Q_ℛ), and moreover

> `S = ∂ₓσ` and `R = ∂ₓX̄` — the D-solve of Theorem V.1 *is* the implicit-function
> derivative of the consistency fixed point.

*Proof.* Two exact identities first. Differentiating the fixed point
`σ = x(1−x)[∂H(A₁ + w₁σ) − ∂H(A₂ + w₂σ)]` in x and solving for ∂ₓσ gives
`∂ₓσ·ρ_gen = p₀ + p₁û¹/σ·σ + …` — collecting terms, exactly `∂ₓσ = (p₀ + p₁∂ₓw₁σ +
p₂∂ₓw₂σ)/ρ_gen = S`; similarly `∂ₓX̄ = (θ¹−θ²) + xβ¹Ẑ¹' + (1−x)β²Ẑ²'` with
`Ẑ^i' = A_i' + ∂ₓ(w_iσ) = −2 + D^i`, i.e. `∂ₓX̄ = r₀ + r₁D¹ + r₂D² = R`. Now
differentiate the equilibrium PDE `∂_τu_i = ½σ²∂ₓ²u_i − σX̄∂ₓu_i + H(Ẑ^i)` in x:

> `∂_τw_i = σS·∂ₓw_i + ½σ²∂ₓ²w_i − (SX̄ + σR)w_i − σX̄∂ₓw_i + θ^i(D^i − 2)`.

The Itô drift of `U^i = w_i(t, x_t)` (state drift −σX̄, diffusion σ, ∂_t = −∂_τ) is
`u^i = −∂_τw_i − σX̄∂ₓw_i + ½σ²∂ₓ²w_i`; substituting the displayed ∂_τw_i, the
`±σX̄∂ₓw_i` and `±½σ²∂ₓ²w_i` pairs cancel and

> `u^i = −S·(σ∂ₓw_i) + (SX̄ + σR)w_i − θ^i(D^i − 2) = U^i(SX̄ + σR) − û^iS −
> θ^i(D^i − 2)`,

which is (Q_ℛ). Boundedness and U^i_T = 0 (u_i(0,·) ≡ 0) are part of (REG). ∎

**Numerical lock (`a21_quadratic_family.py` ID1/ID2; NUMERICAL).** Along the computed
Q(1,3) branch (§6): `max|S − ∂ₓσ| = 1.5·10⁻³ / 2.2·10⁻³` at τ = 2 / 5 (relative
1.5·10⁻³ / 3.3·10⁻³ — finite-difference level), `max|R − ∂ₓX̄| = 3.5·10⁻³` (debug
pass), and the full (Q_ℛ)-residual `max|u^i − (Q_ℛ)^i|` on the deep interior
x ∈ [0.15, 0.85] is 5.6·10⁻³/5.0·10⁻³ (τ = 2, scale 3.45) and 6.9·10⁻³/6.1·10⁻³
(τ = 5, scale 7.46) — relative ~10⁻³, third-x-derivative finite-difference level; the
max-norm figure over the wider core (3–5% of scale) is concentrated in the
near-boundary layer where the one-sided stencils degrade — both figures in the
committed output. An initial run had a factor-2 time-stencil bug in the
∂_τw finite difference (spanning two steps, dividing by one) producing an O(1) fake
residual; found, fixed, and the fixed check passes — recorded honestly since the
committed output supersedes it.

### 5.2 The conditional corollary, and what it does to the a20 §7 roadmap

**Corollary V.4 (conditional on (REG) + (SGN) + branch existence).** Let H be any
admissible cost, and suppose the Markov equilibrium branch exists on [0,T] with (REG)
and belief-monotone signs (SGN): `w₁ ≤ 0 ≤ w₂` (plus the structural β^i ≥ 0). Then
**𝒦₀(𝐋_T) = {0}**: the variational operator of the equilibrium has trivial kernel at
horizon T, against arbitrary path-dependent perturbations. In particular no
Lyapunov–Schmidt / bifurcation construction can produce a second equilibrium from this
branch at any such horizon — a20 §7's steps 2–3 have no input to work with on the
belief-monotone Markov branch.

*Proof.* V.3 gives the admissible field (ρ_gen ≥ 1 by V.1(ii) under (SGN)); V.2
finishes. ∎

**Reading, carefully.**
1. **The frozen crossing does not survive realisation — conditionally, it reverses.**
   Rounds 17–19 proved the crossing for the staged family, and a20 §6 showed it
   survives the diagonal constraint (C1). This round shows it does *not* survive the
   removal of {determinism, freeze}: on the realizable slice the crossing's
   prerequisite (no admissible field — by a8 Theorem 5.1's dichotomy the kernel can
   only open where the field fails) is exactly a G2 failure of the equilibrium itself,
   for which no evidence exists anywhere in 21 rounds. The two freed dials RG.3/RG.4
   identified were not conveniences of the old analysis: they were the *mechanism*.
2. **Consistency with a20 §6 (D1).** D1's crossing lives at frozen-deterministic
   coefficients where the frozen field provably blows up at L\*(D1) = 1.918 — V.2's
   hypothesis fails there, as it must. No contradiction; the dividing line is field
   existence, and realizable data (conditionally) keep the field alive at every
   horizon because the field is the equilibrium's own bounded gradient.
3. **What is genuinely conditional.** (a) *(REG)*: interior + up-to-the-degenerate-
   boundary regularity with bounded first/second x-derivatives — Gap G2's regularity
   half; numerically true to τ = 20 (reference, attempt 1 §7) and τ = 8 (Q(1,3), §6),
   never proven. (b) *(SGN)*: propagation of belief-monotonicity — G2's sign half;
   measured exact on both branches at every tested horizon, structurally motivated
   (attempt 1 §8.3), never proven. (c) *branch existence beyond [QZ]'s small time* —
   numerically robust, never proven. All three are 20-rounds-old known gaps; the new
   content is that **they are now the *only* gaps on the counterexample side of the
   Markov realizable slice** — everything else (the spectral theory, the crossing, the
   staging) is resolved or moot there.

---

## 6. The explicit realizable family Q(c, R) — task step 2

### 6.1 Specification (PROVEN admissibility)

> **Q(c, R):** `H(z) = z²/(2c)` for |z| ≤ R, `= (R/c)|z| − R²/(2c)` beyond; here
> c = 1, R = 3. Then ∂H = clip(z, −R, R)/c (bounded by Θ = R/c = 3, Lipschitz
> L₁ = 1/c = 1), H convex, H(0) = 0, ∂H(0) = 0 — [QZ] Assumption 3.1 admissible.
> Values ±1, priors (½, ½).

On the event `{|Ẑ^i| ≤ R}` the linearization data are

> **β^i ≡ 1/c (deterministic constant), θ^i = α^i = Ẑ^i/c (random, affine in the
> operating point, riding the posterior), x = the true posterior** —

the minimal-randomness member of ℛ: all coefficient randomness is carried by θ^i, and
β is the simplest possible. Note the consistency with RG.3: the determinism obstruction
binds α (θ), never β — a realizable family can and here does have deterministic β
while its rates are genuinely random. Together with §1.2's flat-cost anchor (β = 0,
everything deterministic, kernel empty) this brackets the realizable class's
deterministic boundary exactly.

### 6.2 The computed branch (NUMERICAL; `a21_quadratic_family.py` MAIN)

Solver: attempt 1's own backward-PDE architecture (vectorized Newton on the consistency
root — perfectly conditioned since ρ_gen ≥ 1 — explicit time stepping), M = 201,
dτ = 2·10⁻⁵ to τ = 8, refinement M = 301, dτ = 10⁻⁵ near the crossing. **Control
(CTRL):** the same solver on attempt 1's reference model reproduces the committed §7.1
gain table — gain(1/2/3) = 0.3024/0.6425/0.9714 vs committed 0.302/0.643/0.971, and
τ\* = 3.0907 vs committed 3.0902 — at coarse resolution (M = 101), validating the
harness against a twice-adversarially-verified target before it is trusted on Q(1,3).

Q(1,3) branch findings (all rows in the committed output):

1. **Signs exact at every τ ≤ 8:** min_x Ẑ¹ = 0 = max_x Ẑ² (no-bluffing, equality
   only at the degenerate boundaries, as in attempt 1 §7.4) and w₁ ≤ 0 ≤ w₂
   (belief-monotonicity) — (SGN) holds on the whole computed branch.
2. **The cap is never active:** max_x |Ẑ^i| = 2.0000 < R = 3 at every τ (the sup is
   the boundary value |A_i| = 2; the w_iσ contribution is inward) — so along the
   branch the model is *exactly* quadratic and β^i ≡ 1 exactly, PROVEN given the
   branch (the margin is 1.0, far above numerical error).
3. **Gain crossing:** g(τ) = max_x |ψ′| is 0.377/0.651/0.881 at τ = 0.5/1/1.5 and
   crosses 1 at **τ\*_quad = 1.7945 (M = 201) / 1.7885 (M = 301)** — grid-stable to
   0.4%. Beyond it g grows without saturation (2.02 at τ = 5, 3.50 at τ = 8) —
   *faster* than the reference model (which reaches only 2.7 by τ = 10), exactly
   because ∂²H ≡ 1/c has no self-quenching. Q(1,3) enters the
   beyond-every-Lipschitz-certificate regime at horizon ≈ 1.79.
4. **The weight certificate:** min_x ρ_gen = 1.00000 (attained at the boundaries,
   where x(1−x) = 0) and max_x ρ_gen = 1 + g at every τ — 2.08 at the crossing, 4.50
   at τ = 8. The variational solve is *best*-conditioned exactly where the gain is
   largest. This is the measured content of Theorem V.1(ii) along a genuine
   equilibrium branch.
5. **Housekeeping:** symmetry u₂(τ,x) = u₁(τ,1−x) at 10⁻¹⁵–10⁻¹⁶; boundary identity
   u₁(τ,0) = τH(2) = 2τ at ≤ 7·10⁻¹¹.

### 6.3 Why this family is the right seed

Any future round attacking the remaining conditional gaps needs a concrete realizable
family in the interesting regime (beyond its own Lipschitz frontier) with the simplest
possible coefficient structure. Q(1,3) is that: its variational system has β ≡ 1,
θ^i = Ẑ^i(t, x_t) explicit affine functions of the state, x_t an explicit diffusion,
and everything tabulated by the committed solver. A G2-attack (prove (REG)/(SGN) for
this H), a G2-refutation hunt (find gradient blow-up for some other H), or a
non-Markov analysis would all start here.

---

## 7. Task step 3, honestly scoped: what transfers, what is needed, what is moot

**What was expected.** The mandate (a20 §7.2) flagged "the a10–a12 chaos grading is the
plausible survivor" for the realizable-slice spectral problem, with staging/Fourier
machinery unavailable by RG.3/RG.4.

**What is actually the case (this round's finding).** On the *Markov* realizable slice
there is no spectral problem left to attack, conditionally: the kernel question
collapses to field existence (V.2), the field is the equilibrium's own gradient (V.3),
and its global health is Gap G2 — a **PDE-regularity question** (degenerate quasilinear
system on [0,1]: Bernstein/Krylov–Safonov-type gradient bounds, sign propagation by
maximum principle, exactly the program attempt 1 §8.5 sketched), not a spectral one.
None of a9–a19's machinery is needed there — and none of it transfers either, which no
longer matters. The honest inventory:

| machinery | transfers to ℛ (Markov)? | needed? |
|---|---|---|
| a2/a5/a8 verification pattern (Λ, ν, M) | YES — rebuilt in general position (V.2) | load-bearing |
| a1 Lemma 6.1 (one-sided consistency) | YES — it *is* ρ_gen ≥ 1 (V.1) | load-bearing |
| a7 normalised coordinates / wave mechanism | no (freed-family device) | moot (its analogue = G2 failure) |
| a9 R.1 staging reduction | no (RG.3) | moot |
| a10–a12 chaos grading / Hermite decay | not needed in the Markov sector | future: non-Markov regime only |
| a13–a19 energy/Riemann/spectral chain | no (frozen-operator-specific) | moot |

**Where the chaos grading could still matter.** [QZ]'s own caveat — the unique
small-time equilibrium "may not be Markovian" — means the realizable class may contain
non-Markov equilibria, for which no PDE gradient field exists and V.3 has no analogue.
There, a field would have to be constructed as a genuinely random (Q_ℛ)-solution, and
the chaos/Hermite decay theory (built family-agnostically in a10–a12) is the natural
candidate toolbox. But: no concrete non-Markov [QZ] equilibrium is known (existence of
*any* is open beyond [QZ]'s abstract small-time solution), so this is a direction
without a target — honestly OPEN, not a program.

**Literature (fresh searches this round).** (i) No new [QZ] follow-up with
beyond-small-time uniqueness/multiplicity content (the arXiv:2506.12281 line unchanged).
(ii) A 2026 preprint (arXiv:2601.09872, continuous-time Kyle with price-responsive
traders) reports "potential multiplicity of equilibria" under strong feedback in a
*different* (Gaussian/Kalman, momentum-trader) model — thematically consonant with this
thread's feedback-gain picture, not load-bearing for OP-A (different model class, no
[QZ]-style admissibility). (iii) Nothing found on bifurcation/variational-kernel
analysis of FBSDE equilibria — the general variational-FBSDE literature concerns
regularity/stability, not multiplicity. No new external citation is load-bearing.

---

## 8. Consequences for OP-A, and honest self-assessment

### 8.1 Status after this round

> **OP-A remains open, in both directions.** What this round settles: (i) the class-ℛ
> variational system is written down exactly, with all coefficient bounds automatic and
> the RG.4 couplings explicit (V.0 — task step 1 closed); (ii) its decoupling weight is
> ρ_gen = 1 − ψ′ ≥ 1 under the equilibrium sign structure — attempt 1 Lemma 6.1
> resurfacing as the exact invertibility condition, with the frozen ρ of rounds 2–19 as
> its x ≡ ½ shadow (V.1); (iii) rigidity given an admissible field, in general
> position, against arbitrary path-dependent competitors (V.2, PROVEN); (iv) the
> admissible field for a Markov equilibrium is its own gradient field (V.3,
> PROVEN-modulo (REG)); hence (v) **conditionally on Gap G2 (+ branch existence), the
> realizable variational operator has trivial kernel at every horizon — the
> bifurcation route to an OP-A counterexample has no crossing to find on the
> belief-monotone Markov branch, and the a17–a19 crossing is a frozen-slice phenomenon
> that realisation (conditionally) reverses rather than merely blocks.** What it does
> NOT settle: G2 itself ((REG)+(SGN)); branch existence beyond small time; non-Markov
> equilibria; finite-separation (non-bifurcation) multiplicity; the positive
> (uniqueness) direction of OP-A, for which kernel-triviality of one branch's
> linearization is necessary-for-bifurcation but far from sufficient globally; and all
> of OP-B.

### 8.2 The updated counterexample map (the honest replacement for a20 §7's roadmap)

An OP-A counterexample must now come from one of:

1. **G2 failure**: an admissible H whose equilibrium loses belief-monotonicity or has
   gradient blow-up at finite horizon (making V.3's field inadmissible and — by the
   a8-Theorem-5.1 dichotomy pattern — opening a kernel). This is the realizable
   analogue of a7's manufactured V₀ → 0, but with the manufacturing dial removed: the
   initial data of the realizable "field flow" are pinned by the equilibrium itself.
   No candidate exists; the signs are structural (convexity + ∂H(0) = 0 + the
   self-stabilizing filter loop); 21 rounds of numerics on three different H's show
   the opposite (gradients bounded, signs exact, ρ_gen moving away from degeneracy).
   My honest assessment: this direction is *unpromising but is the only live one* in
   the Markov sector, and a serious attack on it is identical to a serious attack on
   proving G2 — the same PDE estimates decide it either way.
2. **Non-Markov equilibria**: no example known, no existence theory beyond [QZ]'s
   abstract small-time result, no field theory (§7). Fully open, no tool.
3. **Finite-separation multiplicity** (two far-apart equilibria, no bifurcation):
   governed by chord systems, not linearizations (Remark RG.2′ applies verbatim);
   outside every tool in 21 rounds.

Conversely, the *positive* program (Conjecture A) now has a precise conditional
skeleton: G2 (+ branch existence) ⇒ no Markov-branch bifurcation at any horizon; a
nonlinear uniqueness statement would additionally need the chord-system analogue of
V.2 — attempt 1's Gap G1 in general position — which this round does not touch.

### 8.3 Honest self-assessment

**What I am confident in.** V.0–V.2 are complete: the algebra is machine-checked
(twelve identically-zero residuals), the V.2 proof is self-contained and follows the
twice-adversarially-verified a5/a8 pattern with the new (harder) general-position
bookkeeping done by sympy, and every constant in it is explicit. The frozen dictionary
(V.1(iii)) and the freeze specialization checks tie the new system to the old one at
exactly the right seam. The CTRL reproduction of attempt 1's committed table validates
the numerical harness independently.

**Where a verifier should push hardest.**
1. **V.0's completeness**: that the coalescence limit of attempt 1 §3's difference
   system is exactly (VF)+(VB) — i.e. no linearization term is dropped (the Δθ^i-terms
   inside both Δσ¹ and ΔX̄, and the σΔX̄ drift, are the easy ones to lose). Re-derive
   by hand from (F)+(B) directly, as S1 does symbolically.
2. **V.2's integrability bookkeeping**: ΔY ∈ 𝒮² from the equation; the true-martingale
   justification; whether ess inf ρ_gen > 0 plus (U,û) ∈ L^∞ really bounds everything
   used (S, D, R, M̃, (I−U⊗p)^{-1}) — I claim yes and the formulas are explicit.
3. **V.3's (REG)**: the boundary is degenerate (σ vanishes at x ∈ {0,1}); my (REG)
   asks for classical regularity up to the boundary, which is stronger than what the
   interior argument needs and is where a sharper statement (weighted spaces) would
   live. The numerics support it; the label PROVEN-modulo is doing real work.
4. **The honest process note**: the first ID2 run had a factor-2 stencil bug (fake
   O(1) residual); the committed script and output are the fixed ones; the debug
   trail is described in §5.1. Re-run both.
5. **Scope discipline**: the note must nowhere claim OP-A resolved, G2 proven, the
   frozen results refuted, or the a17–a19 crossing "wrong" — it is a theorem about a
   different (unrealizable) operator, and Corollary V.4 is *conditional*.

**The one place I would bet against myself.** (REG) up to the degenerate boundary. If
the equilibrium's u_i genuinely loses C¹-up-to-boundary at large τ for some admissible
H (the numerics say gradients grow roughly linearly in τ — bounded on every fixed
horizon, but the constant grows), then V.4's field argument needs a localized/weighted
refinement near x ∈ {0,1} (where, note, the *kernel dynamics are themselves degenerate*
— σ and all p_j vanish — so the boundary should be harmless; making that precise is a
concrete, bounded task for a verifier or a future round rather than a hole I can wave
away).

---

## 9. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a21_symbolic.py` | S1 the general-position system, reduction + freeze + RG.4 couplings; S2 the D-solve, ρ_gen = 1 − ψ′, closed forms; S3 the verification identity (integrand + drift, ξ-freeness, M̃); S4 sign decomposition + 2·10⁵-draw grid + frozen dictionary — all residuals identically 0 | `a21_symbolic_out.txt` |
| `a21_quadratic_family.py` | CTRL: reference-model gain table vs attempt 1 §7.1 (harness validation); MAIN: Q(1,3) branch to τ = 8 (signs, cap margin, gain, ρ_gen range, symmetry/boundary residuals), crossing bisection + M = 301 refinement, ID1 (S = ∂ₓσ) and ID2 ((Q_ℛ)-residual) checks at τ = 2, 5 | `a21_quadratic_family_out.txt` |

**Honest notes.**
- The ID2 finite-difference check uses third x-derivatives by repeated central
  differences; its max-norm residual (3–5% of scale) is concentrated in the
  near-boundary stencil-degradation layer; the deep-interior residual is the honest
  headline and is reported separately in the committed output.
- The first MAIN run (superseded, not committed) had the §5.1 factor-2 stencil bug in
  ID2's ∂_τw term; ID1 and all branch rows were unaffected (bit-identical across the
  two runs).
- The gain-crossing value τ\*_quad = 1.789 is a two-grid interpolation (0.4% spread),
  adequate for its purpose (locating the interesting regime), not a five-digit claim
  like attempt 7's L\*.
- No experiment in this round bears on non-Markov equilibria or on (REG)'s truth
  beyond the tested horizons; nothing here is evidence about OP-B.

---

## 10. Verification checklist for the adversarial pass

1. **V.0 is the foundation — attack it directly.** Linearize attempt 1 §1.3's (F)+(B)
   by hand (do NOT start from the difference system if you want independence; the
   coalescence route via attempt 1 §3 + RG.1 is the cross-check). Confirm every term
   of ΔX̄ and Δσ¹, the conservation reduction ΔX² = −ΔX¹, v·ΔX = 2ξ, and the freeze
   specialization residuals of S1.
2. **V.1**: re-derive p₀, p₁, p₂, r₀, r₁, r₂ independently; confirm the rank-one
   determinant; confirm ρ_gen = 1 − ψ′ against attempt 1 Lemma 6.1's own display
   (ψ(σ) = x(1−x)[∂H(A₁+w₁σ) − ∂H(A₂+w₂σ)]); confirm the frozen dictionary against
   attempt 2 §1.1 (U_frozen = (U¹−U²)/2 needs the σ_Y-field = 0 identification —
   check whether the dictionary requires W_frozen = (U¹+U²)/2 = 0 and whether that is
   consistent or a scope restriction [it is the symmetric-sector statement; the full
   frozen field has both components and the dictionary as stated maps onto the
   δ_Y-component — verify this is honest]).
3. **V.2 is the load-bearing theorem and its proof is short — re-derive it.** The two
   identities of Step 1 by hand for one component; the (Q_ℛ)-cancellation is the
   general-position analogue of a8 Lemma 2.2's ∂_e-check — re-run S3 and re-do the
   ξ-coefficient extraction independently. Check the energy step's constants and the
   final inversion. Check that no step uses ξ₀ = 0 before Step 3.
4. **V.3**: re-derive the implicit-function identities S = ∂ₓσ, R = ∂ₓX̄ by hand;
   re-derive the x-differentiated PDE; check the Itô-drift sign conventions
   (∂_t = −∂_τ, state drift −σX̄). Re-run ID1/ID2; push the finite-difference
   resolution if cheap. Scrutinize (REG)'s boundary content per §8.3.
5. **CTRL**: confirm the harness reproduces attempt 1 §7.1 (independently re-run;
   optionally at M = 201 to see the committed five-digit τ\*).
6. **Q(1,3)**: confirm cap-inactivity is exact (the branch never sees the cap, so the
   quadratic model's linearization data are exactly as claimed); confirm the sign
   columns; confirm τ\*_quad at a third grid if desired.
7. **Consistency sweep**: V.4 vs a19 CM.5 and a20 §6 (the frozen crossings) — the
   note's claim is that they are about a different operator whose field fails; check
   the a8 Theorem 5.1 dichotomy reading. Also check Remark V.2′(ii)'s claim that the
   freed-ᾱ dial "has no slot" in the realizable system.
8. **Scope discipline**: the note must nowhere claim OP-A resolved/refuted, G2
   proven, a17–a19 refuted, or V.4 unconditional. Check §0, §5.2, §8.1 say
   "conditional" wherever they must.
9. **Literature guard**: re-run the searches (Kyle-Back uniqueness 2026; variational
   FBSDE bifurcation); check arXiv:2601.09872 is honestly characterized as
   thematic-only; check no known theorem already gives V.2 (the linear-FBSDE
   uniqueness literature — Yong's solvability, Ma–Wu–Zhang–Zhang decoupling fields —
   is the place to look; the general-position system's z-coupled forward diffusion
   with random coefficients is outside their stated scope, as it was for the frozen
   case in a5/a8, but re-verify).

## Citations

- Attempts 1–20 of this thread and their verifications, as cited inline. Load-bearing:
  attempt 1 §1.3/§3 (the [QZ] system, the exact difference system), §6 (Lemma 6.1 —
  now the structural core), §7 (the reference branch and gain table), §8.5 (Gap G2,
  the conditional-theorem promissory note); attempt 2 §1.1/Theorem A (the freeze seam);
  attempt 5 Theorem 5.3 / attempt 8 Lemma 2.2, Theorem 3.1, Theorem 5.1 (the
  verification pattern and the field/kernel dichotomy); attempt 6 Theorem 2.3 (frozen
  ρ ≥ 1); attempt 7 (the freed-family blow-up, for contrast); attempt 20 RG.1–RG.4,
  Definition 5.1, §6–§7 (the mandate).
- B. Qiao & J. Zhang, arXiv:2506.12281 ([QZ]) — the model class, Assumption 3.1, and
  the "may not be Markovian" caveat that bounds §7's scope.
- arXiv:2601.09872 (2026, continuous-time Kyle with price-responsive traders) —
  thematic context only (multiplicity under strong feedback in a different model
  class); not load-bearing.

