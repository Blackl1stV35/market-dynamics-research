# Problem 4, Attempt 2 — closing the symmetric-sector gap in the frozen sign-rigidity theorem

**Date:** 2026-08-02. **Status:** attempt (pre-verification). Labels PROVEN / NUMERICAL /
OPEN as in attempt 1. Code: `research/problem4_kyle_back/frozen_full_system_check.py`.

**Task.** Round 1's Theorem 8.1 (attempt1.md §8) proved all-horizon uniqueness of the
frozen-coefficient linearized two-solution difference system — but, as the adversarial
verification found, only on the **antisymmetric sector** (ΔZ² = −ΔZ¹). The full frozen
linearization has a second, **symmetric sector** (s = ΔZ¹+ΔZ², σ_Y = ΔY¹+ΔY²) carrying
an extra −½θ̄βs·dt term, and {s ≡ 0} is not obviously invariant. This note: (1) writes
the full frozen system and its coupling structure; (2) proves the **complete** rigidity
theorem (both sectors jointly — they are genuinely coupled, so a joint argument is
mandatory); (3) proves the theorem is **sharp**: when the no-bluffing sign fails, the
frozen system has an explicit, infinite-dimensional space of nonzero L² solutions —
which **refutes** attempt 1's Remark 8.2.3 as stated; (4) answers where no-bluffing acts
and why round 1 missed the second sector; (5) records what remains open.

---

## 0. Summary of results

1. **(Full frozen system — PROVEN, §1)** In variables e := v·ΔX, d := ΔZ¹−ΔZ²,
   s := ΔZ¹+ΔZ², δ_Y := ΔY¹−ΔY², σ_Y := ΔY¹+ΔY², the frozen linearization is the
   coupled system (F)+(B−)+(B+) below. The verifier's −½θ̄βs·dt term sits in the
   *forward* equation. The coupling is **off-diagonal in the martingale integrands**
   (d drives σ_Y; s drives δ_Y and e): neither sector is an invariant subspace, so
   two sector-by-sector arguments cannot exist even in principle — only a joint one.

2. **(Theorem A: complete sign-rigidity, both sectors — PROVEN, §3)** For every
   horizon T and all bounded measurable deterministic frozen coefficients with the
   structural sign β ≥ 0 (convexity) and the no-bluffing sign ᾱ ≥ 0, the full coupled
   frozen system has only the zero L² solution. No smallness, no condition on θ̄'s
   sign. Proof: eliminate the forward variable e by variation of constants +
   stochastic Fubini — this converts the linear FBSDE into a **pure 2-dimensional
   linear BSDE** with deterministic weight h = 1 + βΓ ≥ 1 dressing d; a
   Pardoux–Peng-type weighted-energy estimate (self-contained, ~10 lines) then gives
   zero at every horizon. This simultaneously (i) subsumes the verifier's suggested
   Pardoux–Peng repair of Theorem 8.1's own Girsanov integrability gap (the old
   theorem becomes a corollary, with no Girsanov step at all), and (ii) requires
   integrability only on (d, s) ∈ L²(dt×dℙ) — nothing on the Y-components beyond
   continuity.

3. **(Theorem B: sharpness / explicit multiplicity — PROVEN, §4; NUMERICAL check)**
   If the no-bluffing sign is dropped, the coefficient ranges allowed by the model
   (|ᾱ| ≤ Θ, β ∈ [0, L₁], |θ̄| ≤ Θ) admit frozen data with h ≡ 0 on an interval, and
   then the frozen system has an **explicit infinite-dimensional linear space of
   nonzero L² solutions** (closed form, verified pathwise numerically at two step
   sizes, two seeds, two coefficient families — including one with σ_Y ≢ 0). This
   refutes attempt 1's Remark 8.2.3 ("no L² multiplicity even when h touches 0"):
   the zero-terminal/driver-coupled structure (S2) does *not* forbid linear
   resonance; only the no-bluffing sign does. Combined statement: for deterministic
   frozen coefficients, **multiplicity ⇔ Leb{h = 0} > 0** (up to a borderline
   integrability sliver, §4.4) — and no-bluffing is exactly the condition that
   forces Leb{h = 0} = 0 (indeed h ≥ 1).

4. **(Where no-bluffing acts, and why round 1 missed the sector — PROVEN, §5)**
   No-bluffing constrains the *coefficients* (sign of ᾱ), not a sector of solution
   space; through h ≥ 1 it protects **both** sectors at once. The symmetric sector's
   own integrand s enters with weight 1 (no dressing) and needs no sign help; the
   dressed integrand is the antisymmetric d. Round 1 missed the gap because it
   *assumed* the antisymmetric ansatz (ΔY² = −ΔY¹, ΔZ² = −ΔZ¹), which solves the
   restricted loop (L) consistently but is not exhaustive — and because the σ_Y
   equation, which round 1 never wrote down, carries an extra constraint (−ᾱd dt
   must be the drift of a martingale-plus-s-integral) that is invisible from
   inside the ansatz.

5. **(Consequences, §6)** Gap G0 (symmetric-sector completion) is **closed**. The
   headline claim of round 1 is now established at its intended scope: *linear
   resonance cannot produce multiplicity in the [QZ] model class at frozen
   coefficients under the equilibrium sign structure* — and, sharper, the sign
   structure is not a convenience but the exact boundary: without it, linear
   resonance *does* produce multiplicity, with an explicit construction. Gaps G1
   (adapted coefficients) and G2 (propagation of no-bluffing) remain open; G2 is
   now elevated — it is precisely the fence between Theorem A and Theorem B, and
   the concrete counterexample target for the nonlinear problem is stated in §6.3.

Honest bottom line: the frozen-coefficient linear theory is now **complete and
sharp** (rigidity under equilibrium signs, explicit multiplicity without them). The
nonlinear/random-coefficient problem (OP-A) remains open, with G1/G2 unchanged in
status but sharpened in meaning.

---

## 1. The full frozen linearization (PROVEN)

### 1.1 Setup and derivation

Freeze the §3 (attempt 1) difference system at the N = 2 symmetric point: v = ±1,
X̃¹ = X̃² = ½, θ¹ = −θ² = θ̄, β¹ = β² = β ∈ [0, L₁], α¹ = −α² = ᾱ, X̄ = ½θ̄ − ½θ̄ = 0;
ᾱ, β, θ̄ bounded measurable **deterministic** functions of t. Conservation gives
ΔX² = −ΔX¹; set e := v·ΔX = 2ΔX¹. Abbreviate

  d := ΔZ¹ − ΔZ², s := ΔZ¹ + ΔZ², δ_Y := ΔY¹ − ΔY², σ_Y := ΔY¹ + ΔY²,
  ΔẐ^i = ΔZ^i − e, κ := θ̄(θ̄ − β).

From the §3 formulas (each line re-derived from scratch, twice):

  ΔX̄ = θ̄(ΔX¹ − ΔX²) + ½β(ΔẐ¹ + ΔẐ²) = (θ̄ − β)e + ½βs,
  Δσ¹ = ΔX¹(θ¹ − X̄) + X̃¹(βΔẐ¹ − ΔX̄) = ½βΔZ¹ − ¼βs = ¼βd = −Δσ²,
  forward drift of ΔX¹ = −[Δσ¹·X̄ + σ̃¹·ΔX̄] = −½θ̄[(θ̄ − β)e + ½βs].

Hence the **full frozen system** (e₀ = 0; δ_Y(T) = σ_Y(T) = 0):

  (F)  de = ½βd·dB − κe·dt − ½θ̄βs·dt
  (B−) dδ_Y = −ᾱ(s − 2e)dt + d·dB
  (B+) dσ_Y = −ᾱd·dt + s·dB

Checks: restricting to s ≡ 0, d = 2ΔZ¹ reproduces attempt 1's loop (L) exactly
(de = βΔZ¹dB − κe dt; dΔY¹ = −ᾱ(ΔZ¹ − e)dt + ΔZ¹dB via ΔY¹ = ½(δ_Y + σ_Y) when
also σ_Y ≡ 0). The −½θ̄βs·dt term found by the verifier appears in (F). Solution
class: d, s ∈ H² := L²(dt×dℙ) adapted; e, δ_Y, σ_Y continuous adapted (no further
integrability needed — see §3.3).

### 1.2 Coupling structure: the sectors are NOT decoupled (PROVEN)

The system is block-coupled **off-diagonally in the martingale integrands**:

- the antisymmetric integrand d drives the *symmetric* equation (B+) through −ᾱd·dt;
- the symmetric integrand s drives the *antisymmetric* equation (B−) through −ᾱs·dt
  and the forward equation (F) through −½θ̄βs·dt;
- e (antisymmetric, since ΔX² = −ΔX¹) feeds only (B−).

Consequently {s ≡ 0, σ_Y ≡ 0} is **not** invariant: on it, (B+) reads
0 = −ᾱd·dt, forcing ᾱd ≡ 0 — an extra constraint the restricted loop (L) never
sees. Conversely {d ≡ 0, δ_Y ≡ 0, e ≡ 0} forces ᾱs ≡ 0 ≡ θ̄βs via (B−)/(F). So
neither sector can be treated alone: any complete rigidity statement must be joint.
(This confirms the verifier's finding and sharpens it: the issue is not merely that
the symmetric sector was unexamined, but that sector-wise examination is impossible.)

---

## 2. Reduction: eliminating the forward variable (PROVEN)

Throughout §2–§3, coefficients are deterministic (the frozen setting); this is used
exactly once — to keep the Fubini weight adapted — and its failure for random
coefficients is precisely Gap G1 (§6.2).

**Step 1 (variation of constants).** Given (d, s) ∈ H², the linear SDE (F) has the
pathwise-unique continuous solution

  e_t = ∫₀ᵗ K(u,t)·½β_u d_u dB_u − ∫₀ᵗ K(u,t)·½θ̄_u β_u s_u du,  K(u,t) := e^{−∫ᵤᵗ κ}.

(Uniqueness: the difference of two solutions satisfies a pathwise linear ODE with
zero initial value.)

**Step 2 (stochastic Fubini).** Define the deterministic weight

  **Γ(u) := ∫ᵤᵀ ᾱ_t e^{−∫ᵤᵗ κ} dt,  h(u) := 1 + β_u Γ(u),  a(u) := ᾱ_u + θ̄_u β_u Γ(u).**

Bounded kernels and d, s ∈ H² justify stochastic Fubini (e.g. Protter, Thm IV.65),
giving the **pathwise identity**

  ∫₀ᵀ ᾱ_t e_t dt = ∫₀ᵀ Γ(u)·½β_u d_u dB_u − ∫₀ᵀ Γ(u)·½θ̄_u β_u s_u du.  (Fub)

**Step 3 (the reduced pair).** Integrating (B−) over [0,T] with δ_Y(T) = 0 gives
δ_Y(0) = ∫₀ᵀ ᾱ(s − 2e)dt − ∫₀ᵀ d dB; δ_Y(0) is 𝔽₀-measurable, hence a.s. equal to a
constant R. Substituting (Fub):

  **R = ∫₀ᵀ a·s dt − ∫₀ᵀ h·d dB.**

Define ψ_t := R − ∫₀ᵗ a s du + ∫₀ᵗ h d dB. Then ψ_T = 0 pathwise, ψ ∈ S² (Doob +
Cauchy–Schwarz), and, with φ := σ_Y (already ∈ S² by integrating (B+)):

  **(R−) dψ = −a·s dt + (h d)·dB, ψ_T = 0**
  **(R+) dφ = −ᾱ·d dt + s·dB,  φ_T = 0.**

Every L² solution of the full frozen system yields a solution of (R±) with the same
(d, s). The forward variable is gone; its entire effect is the deterministic dressing
h of the antisymmetric integrand and the shift ᾱ → a in the symmetric driver. Note
the reduced pair retains the off-diagonal Z-coupling: s drives ψ, d drives φ.

---

## 3. Theorem A — complete sign-rigidity of the frozen system (PROVEN)

**Theorem A.** Let ᾱ, β, θ̄ be bounded measurable deterministic functions on [0,T],
with **β ≥ 0** (structural: convexity of H) and **ᾱ ≥ 0** (no-bluffing). Then for
**every** horizon T, the full coupled frozen system (F)+(B−)+(B+) has only the zero
solution in the class of §1.1. No condition on the sign of θ̄, no smallness of
anything. More generally, the conclusion holds for arbitrary signs whenever
Leb{h = 0} = 0 and ∫₀ᵀ (ᾱ/h)²·1_{h>0} dt < ∞.

*Proof.* Under β ≥ 0, ᾱ ≥ 0: Γ ≥ 0, hence **h ≥ 1** and a is bounded (all
coefficients bounded, T finite). Work with the reduced pair (R±). Itô on ψ² + φ²
(the stochastic integrals are true martingales: ψ, φ ∈ S² and hd, s ∈ H², via BDG +
Cauchy–Schwarz), using the terminal values 0:

  𝔼[ψ_t² + φ_t²] + 𝔼∫ₜᵀ (h²d² + s²) du = 𝔼∫ₜᵀ (2aψs + 2ᾱφd) du.

Bound the right side: 2aψs ≤ 2a²ψ² + ½s², and 2ᾱφd = 2(ᾱ/h)φ·(hd) ≤ 2(ᾱ/h)²φ² +
½h²d² (h ≥ 1 makes ᾱ/h bounded; in the general-sign variant this uses the assumed
L² bound on ᾱ/h and that {h = 0, ᾱ ≠ 0} is Lebesgue-null). Absorbing:

  g(t) + ½𝔼∫ₜᵀ (h²d² + s²) du ≤ ∫ₜᵀ λ(u) g(u) du,  g(t) := 𝔼[ψ_t² + φ_t²],

with λ := 2a² + 2(ᾱ/h)² ∈ L¹[0,T]. Dropping the positive term, backward Grönwall
(iterate: g ≤ ‖g‖_∞ (∫ₜᵀλ)ⁿ/n! → 0) gives g ≡ 0; plugging back gives
𝔼∫₀ᵀ (h²d² + s²) = 0. Hence s ≡ 0 and hd ≡ 0 in H²; h ≥ 1 (resp. h ≠ 0 a.e.) gives
**d ≡ 0**. Then e solves de = −κe dt, e₀ = 0, so e ≡ 0 pathwise; (B−) becomes
dδ_Y = 0·dt + 0·dB with δ_Y(T) = 0, so δ_Y ≡ 0; likewise σ_Y ≡ 0. ∎

**Remarks.**
1. *(Relation to Pardoux–Peng.)* In variables Z¹ := hd, Z² := s, (R±) is the
   2-dimensional linear BSDE dY = −F(t,Z)dt + Z dB, Y_T = 0, with Lipschitz driver
   F(t,z) = (a_t z², (ᾱ_t/h_t) z¹); the proof above is exactly the classical
   Pardoux–Peng (1990) uniqueness estimate, kept self-contained. In particular the
   verifier's proposed repair of Theorem 8.1's Girsanov integrability gap (replace
   Girsanov+QV by linear-BSDE uniqueness) is confirmed and subsumed: **no Girsanov
   argument appears anywhere**, and the only integrability used is d, s ∈ H².
   Attempt 1's Theorem 8.1 is now the corollary of Theorem A obtained by forgetting
   (B+) — with its proof gap repaired en route.
2. *(Why all horizons.)* The FBSDE resonance danger (Example 5.1 of attempt 1) lives
   in the forward–backward coupling. The reduction of §2 removes the forward
   equation entirely at the price of the weight h; a pure BSDE with Lipschitz driver
   is unconditionally well-posed on any [0,T]. All horizon-dependence is inside
   Γ — and the signs keep h ≥ 1 *uniformly in T*.
3. *(Where each sign works.)* β ≥ 0 and ᾱ ≥ 0 enter only through h ≥ 1, i.e. only to
   invert the dressing of d. The symmetric integrand s is undressed (weight 1) and
   needs no sign. The sign of θ̄ appears only inside κ (an exponential — any sign)
   and in a (whose sign is irrelevant: only |a| enters the estimate).
4. *(Scope: symmetric freeze.)* At an asymmetric freeze point (X̃¹ ≠ ½ or
   θ¹ ≠ −θ²), the e-equation acquires a nonzero dB-coefficient of e itself
   (b₀ ≠ 0), so variation of constants produces a *stochastic-exponential* kernel —
   random, hence an anticipating Fubini weight. This is the same obstruction as
   Gap G1 and is left open; Theorem A's scope is the symmetric freeze, matching
   attempt 1 §8.1 and the verifier's framing.

---

## 4. Theorem B — sharpness: explicit multiplicity when the sign fails (PROVEN + NUMERICAL)

### 4.1 Statement

**Theorem B.** Let ᾱ, β, θ̄ be bounded measurable deterministic with β ≥ 0, and
suppose **Leb{h = 0} > 0** (possible only if ᾱ < 0 somewhere, by Theorem A's h ≥ 1).
Write I := {h = 0}. Then for every deterministic 0 ≠ d̄ ∈ L²(I) (extended by 0 off
I), the full frozen system has the explicit **nonzero** L² solution

  d = d̄, s ≡ 0, e_t = ∫₀ᵗ K(u,t)·½β_u d̄_u dB_u,
  σ_Y(t) = ∫ₜᵀ ᾱ_u d̄_u du (deterministic),
  δ_Y(t) = −2(M_t − ∫₀ᵗ ᾱ_u e_u du), M_t := ∫₀ᵗ ½β_uΓ(u) d̄_u dB_u,
  ΔY^{1,2} = ½(σ_Y ± δ_Y), ΔZ^{1,2} = ±½d̄, ΔX¹ = −ΔX² = e/2.

The solution set therefore contains a linear space of dimension dim L²(I) = ∞. If
moreover ᾱ ≡ 0 on I, d̄ may be any **adapted** process in H² supported on I.

*Proof.* s ≡ 0 and supp d̄ ⊂ I ⊂ {h = 0}:
(i) (F): e is the variation-of-constants solution of de = ½βd̄ dB − κe dt (s = 0). ✓
(ii) (B+): σ_Y is deterministic (d̄ deterministic), σ_Y(T) = 0, dσ_Y = −ᾱd̄ dt with
martingale part 0 = s. ✓ (If instead ᾱ ≡ 0 on I and d̄ is adapted: σ_Y ≡ 0 and
−ᾱd̄ ≡ 0, so (B+) reads 0 = 0.) ✓
(iii) (B−): by the same computation as (Fub) applied on [0,t] with conditioning
(𝔼_t[e_u] = ∫₀ᵗ K(w,u)·½β_w d̄_w dB_w for u ≥ t), the martingale
𝔼_t[∫₀ᵀ ᾱ_u e_u du] equals M_t, so δ_Y as defined satisfies δ_Y(T) =
−2(M_T − ∫₀ᵀᾱe du) = 0 (by (Fub) with s = 0) and

  dδ_Y = −2dM + 2ᾱe dt = −βΓ d̄ dB + 2ᾱe dt.

The required equation is dδ_Y = −ᾱ(0 − 2e)dt + d̄ dB = 2ᾱe dt + d̄ dB. The drifts
match identically; the martingale parts match iff −βΓ d̄ = d̄, i.e. **h d̄ = 0** —
exactly the condition supp d̄ ⊂ {h = 0}. ✓ All components are in the §1.1 class
(e is a Gaussian-type Wiener functional; d̄, s ∈ H²). Nonzero: d̄ ≠ 0 in H². ∎

### 4.2 The tuned coefficient families (explicit h ≡ 0 on an interval)

{h = 0} of positive measure is *constructible inside the structural magnitude
ranges* (|ᾱ| ≤ Θ, β ∈ [0, L₁], |θ̄| ≤ Θ) once the sign of ᾱ is freed. Fix
0 < t₁ < T. Requiring h ≡ 0 on [0, t₁] means βΓ ≡ −1 there, i.e. (from
Γ′ = −ᾱ + κΓ) ᾱ = −κ/β on [0, t₁] plus the terminal-loading condition Γ(t₁) = −1/β:

- **Family A (κ = 0):** θ̄ = β ≡ 1; ᾱ = 0 on [0,t₁], ᾱ = −c on (t₁,T] with
  c := 1/(T−t₁). Then Γ ≡ −1 and h ≡ 0 on [0,t₁]. Since ᾱ ≡ 0 on I, **random
  adapted** d̄ is allowed. Needs c ≤ Θ, i.e. **T ≥ t₁ + 1/Θ** — an explicit
  resonance horizon (for the reference-example constants Θ = L₁ = 1: T > 1, the
  linear shadow of the nonlinear gain-crossing τ\* ≈ 3.09; same form as attempt 1
  Remark 8.2.2's threshold 1/(|ᾱ|β)).
- **Family B (κ ≠ 0; σ_Y ≢ 0):** θ̄ ≡ 2, β ≡ 1 (κ = 2); ᾱ = −2 on [0,t₁],
  ᾱ = −κ/(1−e^{−κ(T−t₁)}) on (t₁,T]. Exercises the symmetric-sector coupling: the
  solution has σ_Y(t) = −2(t₁−t)⁺ ≠ 0.

In Family A the solution simplifies to the closed form
ΔY¹ = c(T − t∨t₁)·e_t, ΔY² = −ΔY¹, e_t = ½∫₀^{t∧t₁} d̄ dB — verified both by direct
substitution into (B−) (drift and martingale parts checked separately on [0,t₁] and
(t₁,T]) and numerically below.

### 4.3 What Theorem B overturns and what it does not

- **Refuted (attempt 1, Remark 8.2.3):** "even the perverse frozen loop has no L²
  multiplicity — kernel elements would have to be supported on the null set
  {h = 0}". The unexamined case is {h = 0} of *positive* measure, which the
  coefficient ranges allow via the tuned plateau (Γ′ = 0 ⇔ ᾱ = κΓ); on it, an
  infinite-dimensional kernel exists. The zero-terminal/driver-coupled structure
  (S2) does **not** forbid linear resonance; it only makes it non-generic
  (codimension: h must vanish on a set of positive measure, a tuned event).
  Note the refuted remark was itself flagged "sketch, not PROVEN" by the verifier;
  Theorem B settles it negatively.
- **Not claimed:** Theorem B does *not* produce two equilibria of the nonlinear
  [QZ] model. It is a statement about the frozen linear system with coefficients in
  the structurally allowed *ranges*; whether an actual pair of equilibria can
  generate difference-quotient coefficients with ᾱ < 0 sustained enough that
  βΓ ≤ −1 on positive measure is exactly the nonlinear question (§6.3). The §7.4
  numerics of attempt 1 say the computed equilibrium branch satisfies no-bluffing
  (hence ᾱ ≥ 0) at every tested horizon.

### 4.4 The dichotomy, and the remaining sliver (PROVEN / OPEN)

For deterministic frozen coefficients (β ≥ 0):

- **Leb{h = 0} > 0 ⟹ multiplicity** (Theorem B, deterministic d̄ — no further
  conditions).
- **Leb{h = 0} = 0 and ∫(ᾱ/h)² dt < ∞ ⟹ rigidity** (Theorem A, general-sign
  variant). Under no-bluffing, h ≥ 1: both conditions hold automatically.
- **OPEN (borderline):** Leb{h = 0} = 0 but ∫(ᾱ/h)² dt = ∞ (h touching 0, e.g.
  like |t−t₀|^γ with γ ≥ ½, with ᾱ not vanishing there). Here neither argument
  applies. This sliver is measure-zero-tuned and irrelevant under equilibrium
  signs, but it is the honest boundary of the frozen classification.

### 4.5 Numerical verification (NUMERICAL)

`research/problem4_kyle_back/frozen_full_system_check.py` (numpy, Euler /
exponential-Euler, T = 3, t₁ = 1; dt ∈ {4·10⁻⁴, 10⁻⁴}, seeds 0, 1; both families;
Family A with *random adapted* d̄ = sgn(B_t)·1_{t≤t₁}, Family B with d̄ = 1_{[0,t₁]}):

- Both backward equations are satisfied by the closed-form solution with discrete
  residual ≤ 5·10⁻¹⁴ (machine level: given h ≡ 0 on supp d̄, the discrete increments
  agree *identically* — the resonance identity at work; this checks the algebra,
  not convergence).
- The genuinely convergent quantities converge at first order in dt: pathwise
  Fubini identity |∫ᾱe dt − ∫½βΓd̄ dB| = 1.1·10⁻⁴ → 5.1·10⁻⁶ (A), 2.9·10⁻⁴ →
  3.1·10⁻⁵ (B); terminal |ΔY^i_T| same magnitudes; Γ-quadrature vs closed form
  2·10⁻⁴ → 5·10⁻⁵. Family A's independent shortcut formula matches to the same
  order. Forward Euler vs exponential-Euler ≤ 9.2·10⁻⁵.
- h ≡ 0 on [0,t₁] exactly (piecewise-analytic Γ); h > 0 on (t₁,T) with h(t₁⁺) = 0
  continuously, h(T) = 1.
- Sign lemma: 200 random draws of piecewise-constant **nonnegative** (ᾱ, β, θ̄)
  (values in [0,3], 10 pieces, θ̄ arbitrary relative to β so κ takes both signs):
  min h over all draws and all t = 1.000005 ≥ 1, as Theorem A's h ≥ 1 predicts.

---

## 5. Where no-bluffing acts; why round 1 missed the symmetric sector (PROVEN)

**Answer to task question 5.** The paper's no-bluffing structure (Ẑ¹ ≥ 0 ≥ Ẑ², §7.4
of attempt 1) constrains the frozen system only through the **sign of the
coefficient ᾱ** (mean slope of H over an interval of constant sign: α¹ ∈ [0,Θ],
α² ∈ [−Θ,0], so at the symmetric freeze ᾱ = α¹ = −α² ≥ 0). It is not a condition
"on the antisymmetric sector": coefficients multiply both sectors' equations. In
the joint argument it acts at exactly one point — Γ ≥ 0, hence h ≥ 1 — which
protects **both** sectors simultaneously, because the dressed integrand hd is the
antisymmetric one while the symmetric integrand s enters undressed and needs no
sign at all. So the correct statement is neither "no-bluffing constrains only the
antisymmetric sector" nor "it constrains the symmetric one too, separately": the
sectors do not admit separate treatments (§1.2), and the single sign ᾱ ≥ 0 closes
the joint system.

**Why round 1 missed it.** Two compounding reasons, both now visible:

1. *An ansatz mistaken for a decomposition.* Round 1 imposed ΔZ² = −ΔZ¹ **and**
   (implicitly, by working with ΔY¹ alone) ΔY² = −ΔY¹, obtaining the closed loop
   (L). That restriction is self-consistent — Theorem B's Family A solution
   actually lives inside it — but the complement is not an invariant sector, since
   the coupling is off-diagonal in (d, s) (§1.2). A true decomposition would
   require the coupling matrix to be block-diagonal; it is block-*anti*-diagonal.
2. *The lost equation.* The σ_Y equation (B+) never appears in round 1. It is the
   only place the constraint "−ᾱd dt must be representable against s dB with zero
   terminal" lives; inside the ansatz {σ_Y = 0, s = 0} it silently reads ᾱd ≡ 0,
   which is *false* for general solutions of (L) — so (L) alone both over-restricts
   (misses symmetric solutions) and under-restricts (drops a constraint on
   antisymmetric ones). Completeness required writing all five scalar equations.

---

## 6. Consequences for the research program

### 6.1 Gap accounting (updated)

- **G0 (symmetric-sector completion — the verifier's unlisted gap): CLOSED** by
  Theorem A. Round 1's headline, corrected scope: *at frozen deterministic
  coefficients, linear resonance cannot produce multiplicity in the [QZ] class
  under the equilibrium sign structure (ᾱ ≥ 0, β ≥ 0) — at any horizon.* This is
  now proven for the full linearization, not half of it.
- **Theorem 8.1's integrability gap: CLOSED** (the Pardoux–Peng-type energy proof
  replaces Girsanov+QV entirely; the verifier's suggested repair is confirmed to
  work and is subsumed).
- **Remark 8.2.3: REFUTED** and replaced by the sharp dichotomy of §4.4.
- **G1 (adapted random coefficients): OPEN, sharpened.** The obstruction is
  unchanged (anticipating Fubini weight), but Theorem B adds real information: any
  extension must *use* the sign hypothesis essentially — a sign-free
  random-coefficient rigidity theorem is impossible, since deterministic perverse
  coefficients already give multiplicity. The right formulation of G1 is now:
  positivity (h ≥ h₀ > 0) of the adjoint weight process solving the linear BSDE
  dh_t = (…)dt + (…)dB with h_T = 1 under ᾱ ≥ 0, β ≥ 0 — a comparison-theorem
  statement, with Theorem B marking the sharp boundary of what comparison must
  deliver.
- **G2 (propagation of no-bluffing / belief-monotonicity): OPEN, elevated.** G2 is
  no longer a technical convenience: by Theorems A/B it is *the* fence between
  all-horizon rigidity and explicit linear resonance. If no-bluffing propagates,
  frozen-linear multiplicity is impossible; if it can fail, §6.3 gives the recipe
  for where multiplicity would live.

### 6.2 Status of the two conjectures

Conjecture A (global uniqueness, [QZ] class) is *strengthened* in plausibility: the
complete frozen linear theory is now rigid under the (numerically confirmed,
§7.4) equilibrium signs, and the only multiplicity mechanism at the linear level
requires a sign violation that the equilibrium structure appears to exclude.
Nothing here proves it; G1 + G2 remain exactly the missing steps.

### 6.3 The concrete counterexample target (if multiplicity exists at all)

Theorem B converts "look in the symmetric sector" (the verifier's pointer) into a
sharper prescription. A genuine nonlinear counterexample would need a pair of
solutions whose difference quotients satisfy, on some interval of positive length:

1. **ᾱ < 0 sustained** — i.e. at least one solution bluffs (Ẑ¹ < 0 with positive
   dt⊗dℙ-mass, breaking the sign that convexity + ∂zH(0) = 0 impose *at*
   equilibrium but not off the computed branch); and
2. **the resonance tuning** ∫ᵤᵀ ᾱ e^{−∫κ} dt ≈ −1/β on that interval (h ≈ 0), the
   analogue of Family A/B's plateau — magnitude-wise this needs horizon
   T ≳ 1/(ΘL₁) (for the reference example: T ≳ 1; the nonlinear gain crossing is
   at τ\* ≈ 3.09, comfortably beyond).

Notably, the *solution* realizing frozen multiplicity can sit in the antisymmetric
sector (Family A has s ≡ 0, σ_Y ≡ 0) — the symmetric sector's role is to supply
the extra equation that any candidate must respect (ᾱd compatibility), not
necessarily to host the multiplicity itself. Family B shows σ_Y ≢ 0 configurations
exist too. So the hunt is not "symmetric-sector solutions" but "bluffing branches":
a search for [QZ]-class models (perhaps strongly asymmetric v, p, or
time-inhomogeneous H) whose equilibrium set includes a branch violating
Ẑ¹ ≥ 0 ≥ Ẑ² — none is currently known, and §7.4's numerics plus the structural
origin of the signs argue against existence in the symmetric model.

---

## 7. Honest accounting

**What is proven here.**
- The full frozen linearization and its coupling structure (§1) — exact algebra,
  re-derived twice, antisymmetric restriction matches attempt 1's (L), the
  −½θ̄βs·dt term matches the verifier's finding.
- Theorem A: joint, all-horizon, no-smallness rigidity of the full frozen system
  under β ≥ 0, ᾱ ≥ 0 (and the general-sign variant under Leb{h=0} = 0,
  ᾱ/h ∈ L²). Self-contained proof; subsumes and repairs Theorem 8.1.
- Theorem B: explicit infinite-dimensional multiplicity when Leb{h=0} > 0, with
  closed-form solutions and constructible coefficient families inside the
  structural magnitude ranges; refutes Remark 8.2.3; establishes sharpness of the
  sign hypothesis.

**What is numerical only.** The pathwise verification of Theorem B's closed forms
(§4.5) is corroboration of proven algebra, not load-bearing. No new claims rest on
numerics.

**What remains open.**
- The borderline sliver of §4.4 (h touching 0 non-integrably).
- G1 (random coefficients) and G2 (sign propagation) — unchanged, restated more
  sharply in §6.1.
- The asymmetric freeze point (§3, Remark 4) — reduces to a G1-type obstruction.
- OP-A (global uniqueness, [QZ] class) and OP-B (classical costless class):
  **still open**. This note completes the *linear* theory only.

## 8. Verification checklist for the adversarial pass

1. Re-derive the frozen algebra of §1.1 from attempt 1 §3 (ΔX̄, Δσ¹, the forward
   drift; the exact cancellations Δσ¹ = ¼βd and X̄ = 0). Confirm (F)'s s-term
   coefficient is −½θ̄β and that s = 0 reproduces (L).
2. Check §1.2's non-invariance claims by substitution.
3. Verify Step 1–3 of §2: pathwise uniqueness of (F) given (d,s); the stochastic
   Fubini conditions; 𝔽₀-triviality ⟹ R constant; ψ ∈ S² via Doob; that (R+) is
   literally (B+).
4. Scrutinize Theorem A's proof: the true-martingale justification (BDG), the
   absorption constants, the backward Grönwall with λ ∈ L¹ only, and that the
   general-sign variant's a.e. bound on {h = 0, ᾱ ≠ 0} is used correctly.
5. Theorem B: re-check (iii)'s conditional-expectation/Fubini computation
   (𝔼_t[e_u] for u ≥ t with adapted d̄) and that h d̄ = 0 is exactly the matching
   condition; verify Family A's shortcut form by direct substitution; confirm the
   families' coefficients satisfy the claimed magnitude ranges and that Γ(t₁) =
   −1/β holds (Family B: c′ = κ/(1−e^{−κ(T−t₁)})).
6. Re-run `frozen_full_system_check.py`; vary T, t₁, seeds; try a third family
   with non-constant β on the plateau (ᾱ = κΓ with Γ = −1/β now *time-varying*:
   the plateau condition becomes ᾱ = −(κ/β) + (β′/β²) — check the construction
   still closes, or flag if β ∈ C¹ is genuinely needed).
7. Challenge §5: is there any way to see the σ_Y-equation constraint from inside
   the (L) ansatz? (We claim no — it involves s's representation property.)
8. Challenge §6.3's assessment that the multiplicity can sit in the antisymmetric
   sector (Family A) — this contradicts a naive reading of the verifier's "look in
   the symmetric sector" pointer and should be double-checked against §1.2.
9. Literature: confirm no prior complete treatment of this frozen system
   (Pardoux–Peng 1990 for the BSDE step; Ma–Wu–Zhang–Zhang 2015 and Delarue 2002
   do not cover σ(z)-coupled linear FBSDEs with this weight structure at general
   horizon; check also Yong's linear-FBSDE solvability papers — closest known
   prior art, solvability of linear FBSDEs via Riccati — for whether the
   h-dressing trick appears).
