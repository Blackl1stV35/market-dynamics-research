# Problem 4, Attempt 16 — the exact composed rate: the |κ|-conjecture is FALSE, the true law is the quadrature Ξ\* = |κ| + √(κ² + (aθ)²), and the norm-certificate program is exactly calibrated

**Date:** 2026-08-18. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in attempts 1–15.
Code (all new this round, in `research/problem4_kyle_back/`): `a16_dual_cascade.py`
(E1 exact mean-channel ODE + constant-coefficient sandwich; E2 Monte-Carlo and closed-form
validation of the dual cascade; E3 tree-vs-continuum resolution study explaining attempt
15's measured rate; E4 the discriminating second family; E5 c̄-independence; E6 certificate
arithmetic → `a16_dual_cascade_out.txt`).

**Task, as set for this round (attempt 15 §7.2 / its verification #1 §5.4, read directly).**
Attempt 15 proved the composed-operator bound `‖Φ_fwd ∘ ℐ_char‖² ≤ C_comp(1+∫G)e^{∫G+2|κ|t1}`
(Theorem X.3, squared-norm rate `Ξ_comp = Ḡ + 2|κ|`, twice adversarially CONFIRMED), and its
**corrected** numerics (verifier #1 found and fixed a normalization bug in the composition
matrix; the fixed measurements are the ones that stand) measured the composed norm rate at
`2.92` (n = 8) and `2.98` (n = 10) over `t1 ∈ [1.5, 3]` — numerically indistinguishable, in
that tested range, from exactly `|κ| = 3`. The handed-over question: **is the true composed
rate exactly `|κ|`** — i.e. does `Ḡ`'s contribution vanish entirely from the true rate — and
if so, by what mechanism; and what would that imply for the certificate frontier and OP-A.

---

## 0. Summary of results

**Verdict in one paragraph.** The exact-`|κ|` conjecture is **FALSE**, and this round
identifies and proves the true law. The instrument is a new, exact piece of machinery: the
**dual forward cascade** — the Hilbert-space adjoint of `ℐ_char` evaluated on a profile pair
is the terminal value of an explicit two-component *forward* linear SDE (Theorem Y.1), and
for the *mean channel* of the composition (the functional `ξ ↦ E[(Φ_fwd∘ℐ_char)ξ]`, i.e.
the deterministic output component that attempt 15's own N2 measured to carry 99.9% of the
composed top singular vector) the second moments of that cascade **close exactly**: the
functional's norm is `(θb/2)·√P₁₁(t1)` where `(P₁₁, P₂₂)` solves the explicit linear ODE
system `P₁₁′ = a²V²P₂₂`, `P₂₂′ = K² + φ²P₁₁`, `P(0) = 0` — no inequality anywhere
(Theorem Y.2). Solving this system (constant-coefficient sandwich + closed form, Theorem
Y.3; matching upper bound for the full operator via the same cascade run on the adjoint,
Theorem Y.4) gives the exact asymptotic law: for every admissible staged family
(`a > 0`, `b > 0`, `θ ∈ (0, b)`, any `c̄ ≤ 0`),

> **`lim_{t1→∞} (1/t1)·log ‖Φ_fwd ∘ ℐ_char‖² = Ξ* := |κ| + √(κ² + (aθ)²)`** —

**the quadrature law**: the forward-flow cost `|κ|` and the tilt cost `G_∞ = aθ` do not add
(X.3's `Ḡ + 2|κ|`) and do not cancel (the conjecture's `2|κ|`); they combine in Pythagorean
quadrature through the resonance of the forward–backward moment cascade, whose z-coordinate
generator `[[−|κ|, A], [B, |κ|]]` has eigenvalues `±√(κ² + AB)` with `AB = G_∞²` exactly.
At the reference family the true norm rate is `(3+√13)/2 = 3.302776` — strictly above the
conjectured `3.000`, strictly below X.3's ceiling `4.000` — and the measured `2.92–2.98`
is a proven discretization artifact: the continuum mean channel **alone** (`≥ 105.6` at
`t1 = 3`, exact ODE) already exceeds the corrected tree's measured *full* composed norm
(`55.4` at `n = 11`), and the tree's own discrete mean channel — whose continuum value is
now known exactly — reproduces the tree's full-norm rate to four digits at every tested `n`
and climbs `2.893 → 2.999` over `n = 8 → 12`, toward `3.3028`. For `aθ ≪ |κ|` the law reads
`Ξ* = 2|κ| + (aθ)²/(2|κ|) + O((aθ)⁴)`: the tilt cost survives at *second order*, which is
exactly why it was numerically invisible at the reference constants (excess `0.3028` per
unit `t1`, inside the tree's resolution bias). Consequences: the certificate frontier of the
entire operator-norm program is now **exactly calibrated** at `2|κ|/Ξ*` (= `0.9083` at the
reference family, up from X.3's `0.600/0.750`) and is **provably `< 1` for every admissible
family** — the norm-certificate route ends strictly short of the blow-up horizon, by the
exact factor `2|κ|/(|κ|+√(κ²+(aθ)²))`. No "major win" scenario materializes; no
multiplicity is constructed; no `H.7` subsector closes. **OP-A remains open.**

Item by item:

1. **(Theorem Y.1 — the dual forward cascade; PROVEN.)** For every adapted
   `h = (h₁, h₂) ∈ ℍ² × ℍ²`,
   > `E∫₀^{t1}(h₁ν₁ + h₂ν₂) du = E[ξ · Y₁(t1)]`, where
   > `dY₁ = (h₁ + aV Y₂) dB`, `dY₂ = (h₂ + φ Y₁) dB`, `Y(0) = 0`
   — i.e. `ℐ_char*(h) = Y₁(t1)`: the adjoint of the backward characteristic solve is an
   explicit *forward* linear SDE whose two components exchange mass through exactly the
   couplings `aV = |m₂₁|` and `φ = |m₁₂|`. (Validated three independent ways: an exact
   Fubini identity on a closed-form chaos-2 datum, Monte-Carlo pathwise simulation, and the
   hand-worked example in §3.3; the derivation is four lines of Itô.)

2. **(Theorem Y.2 — the mean channel of the composition, exactly; PROVEN.)** The
   functional `ξ ↦ E[(Φ_fwd∘ℐ_char)ξ] = −(θb/2)E∫K ν₂ du` has representer
   `−(θb/2)Y₁(t1)` (Y.1 with `h = (0, K)`), and because the cascade is driftless with
   deterministic coefficients its second moments **close exactly**:
   > `E[Y₁] ≡ E[Y₂] ≡ 0`, `E[Y₁Y₂] ≡ 0`, and
   > **`P₁₁′ = a²V²·P₂₂`, `P₂₂′ = K² + φ²·P₁₁`, `P(0) = 0`,**
   with `‖mean functional‖ = (θb/2)√P₁₁(t1)` — an exact, ODE-computable quantity, hence
   > **`‖Φ_fwd ∘ ℐ_char‖ ≥ (θb/2)·√P₁₁(t1)`** at every finite `t1`.
   The representer `Y₁(t1)` is even under the driver flip — exact consistency with Lemma
   X.5's twisted parity (the functional annihilates the odd sector).

3. **(Theorem Y.3 + Y.4 — the sharp rate, both directions; PROVEN.)** The cascade is
   monotone in its (nonnegative) coefficients; the exact frozen flow satisfies the
   two-sided sandwich `a²V²e^{2|κ|τ} ∈ [A⁻, A⁺]`, `φ²e^{−2|κ|τ} ∈ [B⁻, B⁺]` with
   `A^±B^± → (aθ)²` (the `R_∞`-factors cancel identically), and the constant-coefficient
   cascade has the closed form
   > `P₁₁(t1) = (A/2λ)[(e^{(λ+|κ|)t1}−1)/(λ+|κ|) − (1−e^{−(λ−|κ|)t1})/(λ−|κ|)]`,
   > `λ = √(κ² + AB)`.
   Hence `liminf (1/t1)log‖Φ∘ℐ‖² ≥ |κ| + √(κ²+(aθ)²)` (Y.3). For the matching upper
   bound (Y.4): the full adjoint `(Φ_fwd∘ℐ_char)*X = Y₁(t1)` with
   `h = (½bKV·Z^X, −½θbK·E_·[X])`; Young's inequality turns the second moments into a
   *cooperative integral-inequality* version of the same cascade with sources
   `K²V²·E[(Z^X)²]` (bounded via X.1's `KV ≤ C₁` and `∫E[(Z^X)²] ≤ ‖X‖²`) and
   `K²·E[(E_u[X])²]` (`≤ K²`), whose propagator is bounded by the same constant-coefficient
   model; a two-region split (bulk + `O(1)` terminal layer) and `ε ↓ 0` give
   `limsup (1/t1)log‖Φ∘ℐ‖² ≤ |κ| + √(κ²+(aθ)²)`. The limit exists and equals `Ξ*`.

4. **(Corollary Y.5 — the refutation and the located slack; PROVEN.)** The true composed
   squared-norm rate is `Ξ* = |κ| + √(κ²+(aθ)²)`: strictly `> 2|κ|` for every admissible
   family (`aθ > 0`), so **the exact-`|κ|` conjecture is false**; strictly `< Ḡ + 2|κ|`,
   so **Theorem X.3 is correct but not sharp**. X.3's slack is precisely located: its two
   channel estimates decouple the *time profile* of the backward energy from the forward
   weights (a `sup_u` in channel (a), a global Cauchy–Schwarz in channel (b)), spending the
   tilt budget *linearly*; the true extremal profile is the resonant mode of the
   forward–backward cascade, in which the `|κ|`-conversion weights and the `G`-coupling
   combine in *quadrature*. Small-tilt expansion: `Ξ* = 2|κ| + (aθ)²/(2|κ|) + O((aθ)⁴)` —
   the `G`-cost enters at second order, which is why rounds 14–15's numerics could not see
   it. At the reference family: measured (corrected) `2.92–2.98` vs true `3.3028` — the
   gap is quantitatively reproduced by the tree's own exactly-solvable mean channel (E3).

5. **(Corollary Y.6 — exact calibration of the certificate program; PROVEN.)** Any
   rigidity certificate of the form `ω · ‖Φ_fwd∘ℐ_char‖ < 1` (the form of M.3, W.3, X.4)
   has maximal frontier fraction, along the blow-up scaling `ln(1/ω) = |κ|L + O(1)`,
   > **exactly `2|κ|/Ξ* = 2|κ|/(|κ| + √(κ²+(aθ)²))`** —
   reference family `6/(3+√13) = 0.9083`; universally `< 1` (`aθ > 0`), approaching 1 only
   in degenerate corners that kill the blow-up mechanism itself. The progression
   `0.081 → 0.150 → 0.375 → 0.600 → 0.9083` (M.3 → tight → W.3 → X.3 → sharp) is now
   **terminal for this program**: the lower bound is a property of the operator, not of any
   estimate, so no further improvement of norm bounds can close the last `9.2%`. The
   beyond-τ\* kernel question, if it closes at all, must exploit structure the operator
   norm cannot see (the fixed-point/spectral structure of `𝒯`, the oscillation-parity
   structure of `W̃`, or something new). **OP-A remains open.**

6. **(Numerics — NUMERICAL; all six experiments decisive.)** (E1) The exact ODE sits
   inside its proven sandwich at all nine tested horizons; local norm rate `3.302776` from
   `t1 ≥ 2.5` on, agreeing with `(|κ|+λ_∞)/2` to six decimals; continuum mean-channel
   values `0.142 / 3.88 / 105.6` at `t1 = 1/2/3` versus attempt 15's corrected measured
   *full* composed norms `0.131 / 2.82 / 55.4` (n = 11) — the exact lower bound already
   exceeds the measured full norm at `t1 ≥ 2`, proving under-resolution. (E2) Monte-Carlo
   `E[Y₁(t1)²]` matches the ODE to 2.3% (within MC error), and the chaos-2 pairing check
   matches its closed form (two independent quadrature routes agree to `2×10⁻¹²`; MC to
   4.6%, 1.4σ). (E3) On the tree, the discrete full norm and the discrete mean channel
   agree to five digits at `t1 ≥ 2` (the composition is numerically rank-one = mean
   channel), both climb monotonically with `n` toward the continuum value, and the
   discrete rate climbs `2.893 → 2.954 → 2.978 → 2.999` at `n = 8/10/11/12` — attempt
   15's "≈ |κ|" reading reproduced, and revealed as a resolution artifact of exactly the
   quantity this round computes exactly. (E4) The discriminating family `(a,b,θ) =
   (3,4,2)`: predicted rate `5.6056`, fitted `5.6056` (conjecture would say `4.0` — off
   by 1.6 per unit `t1`; the reference family's near-`|κ|` reading was a small-`aθ/|κ|`
   coincidence, not a mechanism). (E5) The rate is independent of `c̄` over
   `{−5, −54.4, −500}`, as the theory requires (`R_∞` cancels from `A·B`). (E6) The
   certificate table above.

**Nothing in attempts 1–15 or their verifications is refuted.** Theorem X.3 remains a
correct upper bound (now known non-sharp, with the slack precisely located); Theorem W.4's
sharpness of `e^{∫G}` for the *single* characteristic map is untouched (the composition is
a different operator — indeed the quadrature law is exactly the measure of how much of that
single-map cost the composition genuinely absorbs); Lemma X.5 and Theorem X.6 are confirmed
and *used*; the corrected a15 numerics are confirmed as computed and re-explained as
under-resolved. The one measured number this round retires is the *interpretation*
"composed rate ≈ |κ|", not any proven statement. **OP-A remains open** — §7 for the
precise account.

---

## 1. Setup

Standing objects of attempts 13–15 (all twice adversarially verified there). Stage 1 of
the staged family: constants `a ∈ (0, Θ]`, `b ∈ (0, L₁]`, `θ ∈ (0, b)`,
`κ = θ(θ−b) < 0`, `k := |κ|`; terminal-matched frozen field `U(t)` with `U′ = κU + 2a`,
`U(t1) = c̄ ≤ 0`; `ρ = 1 − ½bU ≥ 1`, `V = 1/ρ`, `φ = a + θ(ρ−1) ≥ a > 0`;
`m₁₂ = −φ`, `m₂₁ = −aV`; `G = aφV`; `K(u) = e^{k(t1−u)}`. The two operators (attempt 14
Proposition W.2′):

> `ℐ_char : L²(ℱ_{t1}) → ℍ²×ℍ²`, `ξ ↦ (ν₁, ν₂)`, the integrands of the unique solution of
> **(Λ)**  `dΛ₁ = m₁₂ν₂ dt + ν₁ dB`, `Λ₁(t1) = ξ`;  `dΛ₂ = m₂₁ν₁ dt + ν₂ dB`, `Λ₂(t1) = 0`;
> `Φ_fwd : ℍ²×ℍ² → L²(ℱ_{t1})`, `(ν₁,ν₂) ↦ e(t1) = ∫₀^{t1} K(u)[½bV(u)ν₁ dB_u − ½θb ν₂ du]`.

Well-posedness of (Λ) in `(𝒮²)²×(ℍ²)²` for every `ξ ∈ L²(ℱ_{t1})`: bounded-coefficient
linear BSDE (Pardoux–Peng; the class attempt 14 Theorem W.2 already established via the
Riemann transform). Integrability: `Λ₁(t) = E_t[ξ − ∫_t^{t1} m₁₂ν₂ ds]`, so by Doob and
Cauchy–Schwarz `Λ ∈ 𝒮²` (attempt 13 Lemma M.0's pattern with terminal `ξ` in place of the
feedback boundary). All exact frozen-flow formulas: with `τ := t1 − u`, `x := e^{kτ}`,

> `|U|(τ) = x|c̄| + (2a/k)(x − 1)`, so **`ρ(u) = R_∞ x − r₀`**,
> `R_∞ := ½b(|c̄| + 2a/k) > 0`, `r₀ := ab/k − 1`.

Throughout, "rate" of a quantity `Q(t1) > 0` means `(1/t1)·log Q(t1)` as `t1 → ∞`.

---

## 2. Theorem Y.1 — the dual forward cascade

**Theorem Y.1 (PROVEN).** Let `h = (h₁, h₂)` be progressively measurable with
`E∫₀^{t1}(h₁² + h₂²) du < ∞`, and let `(Y₁, Y₂)` be the unique strong solution of

> **(Y)** `dY₁ = (h₁ + aV Y₂) dB`, `dY₂ = (h₂ + φ Y₁) dB`, `Y₁(0) = Y₂(0) = 0`

(bounded deterministic coefficients on `[0, t1]`; existence/uniqueness/`𝒮^p`-moments by
Picard + BDG + Grönwall). Then for every `ξ ∈ L²(ℱ_{t1})`, with `(Λ, ν)` the solution of
(Λ):

> `E∫₀^{t1} (h₁ν₁ + h₂ν₂) du = E[ξ · Y₁(t1)]`.

In particular the Hilbert adjoint of `ℐ_char` is `ℐ_char*(h) = Y₁(t1)`.

*Proof.* Itô's product rule on `S(t) := Y₁(t)Λ₁(t) + Y₂(t)Λ₂(t)`. Writing
`β₁ := h₁ + aVY₂ = h₁ − m₂₁Y₂` and `β₂ := h₂ + φY₁ = h₂ − m₁₂Y₁` for the two
`dB`-integrands of `Y`:

> drift(S) = `Y₁·m₁₂ν₂ + β₁ν₁ + Y₂·m₂₁ν₁ + β₂ν₂`
> = `ν₁(β₁ + m₂₁Y₂) + ν₂(β₂ + m₁₂Y₁) = h₁ν₁ + h₂ν₂` —

the `m`-terms cancel **by construction of the cascade's integrands**: the `aV`-feedback in
`β₁` is exactly `−m₂₁Y₂`, the `φ`-feedback in `β₂` exactly `−m₁₂Y₁`. The martingale part
of `S` has integrand `Y₁ν₁ + Λ₁β₁ + Y₂ν₂ + Λ₂β₂`; each product is (𝒮²)×(ℍ²), so by
BDG + Cauchy–Schwarz (`E[sup|Y₁|·(∫ν₁²)^{1/2}] ≤ ‖Y₁‖_{𝒮²}‖ν₁‖_{ℍ²}`, etc.) the local
martingale is a true martingale. Integrating over `[0, t1]` and taking expectations, with
`S(0) = 0` (both `Y` start at 0) and `S(t1) = ξY₁(t1) + 0·Y₂(t1)`:
`E[ξY₁(t1)] = E∫(h₁ν₁ + h₂ν₂) du`. ∎

**Remark 2.1 (lineage).** This is the same "pair against a forward process whose integrands
are chosen to cancel the couplings" device as attempt 10's Theorem D.2 pairing — but run at
the level of the `(Λ, ν)` *verification* system rather than the primal `(e, δ_Y, σ_Y)`
system, and for inhomogeneous `h`. Attempt 10's adjoint (A1)–(A3) is the homogeneous
special case in different variables. Nothing here is assumed from §4–5 below.

**Remark 2.2 (parity).** For deterministic `h` the flip `S: B ↦ −B` intertwines (Y) as
`Y₁∘S = Y₁`, `Y₂∘S = −Y₂` (substitute and use pathwise uniqueness, exactly as in Lemma
X.5's proof). So `Y₁(t1)` is an **even** functional: the pairing with any odd `ξ`
vanishes — the dual-cascade form of Lemma X.5, and an exact consistency lock between this
round's machinery and attempt 15's.

---

## 3. Theorem Y.2 — the mean channel of the composition, exactly

### 3.1 The functional and its representer

The composed output is `e(t1) = ∫K½bVν₁ dB − ½θb∫Kν₂ du`. The martingale channel has zero
mean (its integrand is in `ℍ²`), so

> `E[(Φ_fwd∘ℐ_char)ξ] = −½θb·ℓ(ξ)`, `ℓ(ξ) := E∫₀^{t1} K(u)ν₂(u) du`,

and by Theorem Y.1 with `h = (0, K)`: `ℓ(ξ) = E[ξ·Y₁(t1)]` with

> **(Y_K)** `dY₁ = aV Y₂ dB`, `dY₂ = (K + φY₁) dB`, `Y(0) = 0`.

So the mean-channel functional has norm `½θb·‖Y₁(t1)‖_{L²}`, and since
`|E[Z]| ≤ ‖Z‖_{L²}`:

> **`‖Φ_fwd ∘ ℐ_char‖ ≥ ½θb·‖Y₁(t1)‖_{L²}`.**

### 3.2 The second moments close

**Theorem Y.2 (PROVEN).** Let `P₁₁(u) := E[Y₁(u)²]`, `P₂₂(u) := E[Y₂(u)²]`,
`P₁₂(u) := E[Y₁(u)Y₂(u)]` for (Y_K). Then `E[Y₁] ≡ E[Y₂] ≡ 0`, `P₁₂ ≡ 0`, and

> **`P₁₁′ = a²V²·P₂₂`, `P₂₂′ = K² + φ²·P₁₁`, `P₁₁(0) = P₂₂(0) = 0`** (exact ODEs),

so `‖mean-channel functional‖ = ½θb·√P₁₁(t1)` exactly.

*Proof.* Means: both components are Itô integrals of `ℍ²`-integrands, hence mean-zero.
Itô on the products: `d(Y₁²) = 2Y₁(aVY₂)dB + a²V²Y₂² du` gives `P₁₁′ = a²V²P₂₂`;
`d(Y₂²) = 2Y₂(K+φY₁)dB + (K+φY₁)² du` gives `P₂₂′ = K² + 2KφE[Y₁] + φ²P₁₁ = K² + φ²P₁₁`;
`d(Y₁Y₂) = […]dB + (aVY₂)(K+φY₁) du` gives `P₁₂′ = aVK·E[Y₂] + aVφ·P₁₂ = G·P₁₂`, and
`P₁₂(0) = 0` forces `P₁₂ ≡ 0`. (All quadratic local martingales are true martingales:
`Y ∈ 𝒮⁴` for bounded-coefficient linear SDEs with `h ∈ ℍ⁴` — here `h₂ = K` deterministic
bounded — standard BDG bookkeeping.) The closure is exact because the coefficients are
deterministic and the cascade is driftless: no inequality is used anywhere. ∎

**Remark 3.1 (what makes this work).** This is the first *exactly solvable* object in the
thread's beyond-τ\* program: every prior bound (M.3a, W.3a, X.2, X.3) estimated the
backward system, whose second moments do not close (BSDE integrands are implicit). The
adjoint direction turns the backward solve into a forward cascade, and *forward*
driftless linear SDEs have closed moment hierarchies. The price is that only
*deterministic-profile* functionals of `ℐ_char` — equivalently, the mean channel of the
composition — are computed exactly; the full norm needs §5's inequality (which turns out
to be rate-sharp).

### 3.3 A worked exact example (used as validation)

For `ξ = B_{t1}² − t1`: the (Λ)-solution is `Λ₁ = (B_t²−t) + β(t)`, `ν₁ = 2B_t`,
`Λ₂ = δ(t)B_t`, `ν₂ = δ(t)` with `δ(t) = 2a∫_t^{t1}V ds` (substitute and match), so
`ℓ(ξ) = ∫₀^{t1}K(u)·2a∫_u^{t1}V ds du`. The dual route: `E[ξY₁(t1)]` obeys
`d E[(B²−t)Y₁]/du = 2aV·E[BY₂]` and `E[BY₂]′ = K`, giving
`E[ξY₁(t1)] = ∫₀^{t1}2aV(u)∫₀^u K ds du` — equal to `ℓ(ξ)` by Fubini on
`{s < u}` vs `{u < s}`. Both routes evaluated numerically agree to `2.2×10⁻¹²` (E2), and
the Monte-Carlo pathwise `E[ξY₁(t1)]` agrees to 4.6% (1.4σ). `E[Y₁(t1)²]` by Monte-Carlo
agrees with the ODE `P₁₁` to 2.3% (within MC error). (NUMERICAL corroboration of a PROVEN
identity; nothing rests on it.)

---

## 4. Theorem Y.3 — the sharp lower bound

### 4.1 Monotone comparison and the sandwich

**Lemma Y.3a (cascade monotonicity; PROVEN).** For `P′ = N(u)P + S(u)`, `P(0) = 0`, with
`N = [[0, α],[β, 0]]`, `α, β ≥ 0`, `S ≥ 0` componentwise: the solution is the Picard
series `P = Σ_{j≥0} (∫N)^{j}∫S` of iterated integrals with nonnegative integrands, hence
`P ≥ 0` componentwise, `P₁₁` is nondecreasing in `u`, and `P` is monotone nondecreasing
in `(α, β, S)` pointwise. ∎

**Lemma Y.3b (the exact sandwich; PROVEN).** Suppose `ab > k` (true for both families
used here; the case `ab ≤ k` is identical with `r₀ ≤ 0` swapping the roles of the two
ends). Then for all `u ∈ [0, t1]`, with `x = e^{kτ}`:

> `V(u)e^{kτ} = x/(R_∞x − r₀) ∈ [1/R_∞, 1/(R_∞ − r₀)]`,
> `φ(u)e^{−kτ} = θR_∞ + (a − θ − θr₀)/x ∈ [θR_∞ − |a−θ−θr₀|, θR_∞ + |a−θ|]`,

hence `a²V²(u) = A(u)e^{−2kτ}` with `A(u) ∈ [A⁻, A⁺] := [a²/R_∞², a²/(R_∞−r₀)²]` and
`φ²(u) = B(u)e^{2kτ}` with `B(u) ∈ [B⁻, B⁺] := [(θR_∞−|a−θ−θr₀|)², (θR_∞+|a−θ|)²]`
(assuming `θR_∞ > |a−θ−θr₀|`, true for the reference family; the general-`c̄` rate
statement below does not need it).

*Proof.* `ρ = R_∞x − r₀` exactly (§1). `V`-part: `x ↦ x/(R_∞x−r₀)` is decreasing for
`r₀ > 0`, with value `1/(R_∞−r₀)` at `x = 1` and limit `1/R_∞`. `φ`-part:
`φ = θρ + (a−θ) = θR_∞x + (a−θ−θr₀)`, so `φ/x = θR_∞ + (a−θ−θr₀)/x`; over `x ≥ 1` this
lies below `θR_∞ + max(0, a−θ−θr₀) ≤ θR_∞ + |a−θ|` (using `θr₀ ≥ 0`) and above
`θR_∞ − |a−θ−θr₀|`. ∎

### 4.2 The constant-coefficient closed form

**Proposition Y.3c (PROVEN).** For constants `A, B > 0`, the system
`P₁₁′ = Ae^{−2kτ}P₂₂`, `P₂₂′ = e^{2kτ} + Be^{2kτ}P₁₁`, `P(0) = 0`, has

> `P₁₁(t1) = (A/2λ)·[(e^{(λ+k)t1} − 1)/(λ+k) − (1 − e^{−(λ−k)t1})/(λ−k)]`,
> **`λ := √(k² + AB)`.**

*Proof.* Substitute `p := e^{kτ}P₁₁`, `q := e^{−kτ}P₂₂` (`τ = t1−u`, so
`d/du e^{±kτ} = ∓k e^{±kτ}`): `p′ = −kp + Aq`, `q′ = kq + Bp + e^{kτ}`, `p(0) = q(0) = 0`,
`P₁₁(t1) = p(t1)`. The matrix `M = [[−k, A],[B, k]]` satisfies `M² = (k²+AB)·I = λ²I`, so
`e^{Mσ} = cosh(λσ)I + (sinh(λσ)/λ)M`, and Duhamel with source `(0, e^{k(t1−u)})` gives
`p(t1) = ∫₀^{t1}[e^{Mσ}]₁₂ e^{kσ} dσ = (A/λ)∫₀^{t1}\sinh(λσ)e^{kσ}dσ`, which integrates
to the display (`λ > k`). ∎

### 4.3 The theorem

**Theorem Y.3 (PROVEN).** (i) *(Finite-`t1`, explicit.)* Under Lemma Y.3b's hypotheses,

> `‖Φ_fwd∘ℐ_char‖² ≥ ¼θ²b²·P₁₁^{A⁻,B⁻}(t1)`

with the closed form of Y.3c — for the reference family, `λ⁻ = 3.598935` and the bound at
`t1 = 3` is `¼θ²b²·2679.4`, i.e. composed norm `≥ 103.5`. (ii) *(Rate, every `c̄ ≤ 0`.)*

> `liminf_{t1→∞} (1/t1)·log ‖Φ_fwd∘ℐ_char‖² ≥ k + √(k² + (aθ)²)`.

*Proof.* (i) Theorem Y.2's exact `P` dominates the `(A⁻, B⁻)`-cascade by Lemmas Y.3a–b
(same source `K²`, smaller coefficients), and §3.1's display lower-bounds the norm.
(ii) Fix `T₀ > 0`. For `u ≤ t1 − T₀` (i.e. `τ ≥ T₀`): `V e^{kτ} ≥ 1/R_∞` always, and
`φe^{−kτ} = θR_∞ + (a−θ−θr₀)/x ≥ θR_∞ − |a−θ−θr₀|·e^{−kT₀} =: √B⁻(T₀) > 0` for `T₀`
large. On `[0, t1−T₀]`
apply Y.3c relative to the subinterval's own horizon `t1′ = t1 − T₀` (so `τ = τ′ + T₀`):
the actual coefficients dominate `A⁻e^{−2kT₀}·e^{−2kτ′}` and `B⁻(T₀)e^{2kT₀}·e^{2kτ′}`
(product of constants `= A⁻B⁻(T₀)`, unchanged — the `e^{∓2kT₀}` offsets cancel in `λ`),
and the actual source dominates `e^{2kT₀}·e^{2kτ′}`; Y.3c then gives
`P₁₁(t1−T₀) ≥ c(T₀)·e^{(λ(T₀)+k)(t1−T₀)}` with `λ(T₀) = √(k² + A⁻B⁻(T₀))` and `c(T₀)`
independent of `t1` (the source's `e^{2kT₀}` cancels the `A`-offset's `e^{−2kT₀}`).
`P₁₁` is nondecreasing (Y.3a), so `P₁₁(t1) ≥ P₁₁(t1−T₀)`. Since
`A⁻B⁻(T₀) → a²·θ²R_∞²/R_∞² = (aθ)²` as `T₀ → ∞` — **the `R_∞`-factors cancel
identically, which is why the rate is `c̄`-independent** — letting `t1 → ∞` then
`T₀ → ∞` gives the claim. ∎

---

## 5. Theorem Y.4 — the matching upper bound

**Step 1 (the adjoint of the composition).** For `X ∈ L²(ℱ_{t1})` write
`X = E[X] + ∫₀^{t1} Z^X dB` (Itô representation) and `m^X(u) := E_u[X]`. Then for every
`ν ∈ ℍ²×ℍ²`, `⟨Φ_fwd ν, X⟩ = ∫½bKV·E[Z^X_u ν₁(u)]du − ∫½θbK·E[m^X(u)ν₂(u)]du`
(Itô isometry/polarization on the martingale channel; `ν₂(u)` is `ℱ_u`-measurable on the
drift channel), i.e. `Φ_fwd* X = (½bKV·Z^X, −½θbK·m^X) ∈ ℍ²×ℍ²`. By Theorem Y.1 (adapted
`h`), `(Φ_fwd∘ℐ_char)*X = Y₁(t1)` for the cascade (Y) with this `h`, and
`‖Φ_fwd∘ℐ_char‖ = sup_{‖X‖=1} ‖Y₁(t1)‖_{L²}`.

**Step 2 (moment inequalities).** With `z(u) := E[(Z^X_u)²]` (`∫₀^{t1} z ≤ ‖X‖² = 1`) and
`m̄(u) := E[m^X(u)²] ≤ 1`, Young's inequality `(x+y)² ≤ (1+ε⁻¹)x² + (1+ε)y²` gives

> `E[Y₁²]′ ≤ (1+ε)a²V²·E[Y₂²] + (1+ε⁻¹)·¼b²K²V²·z(u)`,
> `E[Y₂²]′ ≤ (1+ε)φ²·E[Y₁²] + (1+ε⁻¹)·¼θ²b²K²·m̄(u)`.

**Step 3 (comparison).** *(Cooperative integral inequalities.)* If `f₁ ≤ ∫(αf₂+S₁)`,
`f₂ ≤ ∫(βf₁+S₂)` with `α, β, S ≥ 0`, then `f ≤ Q` where `Q` solves with equality —
iterate the inequalities into each other; every substitution preserves ≤ because all
kernels are nonnegative, and the iteration converges to `Q`'s Picard series. So
`E[Y₁(t1)²] ≤ Q₁(t1)` for the equality system with the Step-2 right-hand sides.

**Step 4 (propagator bounds).** By Lemma Y.3a (monotonicity, applied to the homogeneous
propagator), the propagator of the `(1+ε)`-inflated cascade is dominated entrywise by that
of the constant-coefficient model with `Â := (1+ε)A⁺`, `B̂ := (1+ε)B⁺` (sandwich upper
constants), which is explicit: with `λ̂ = √(k² + ÂB̂)` and `σ = t1 − s`,

> `[Φ(t1,s)]₁₁ = e^{kσ}[cosh λ̂σ − (k/λ̂)sinh λ̂σ] ≤ e^{(k+λ̂)σ}`,
> `[Φ(t1,s)]₁₂ = e^{−kσ}(Â/λ̂)\sinh λ̂σ ≤ (Â/2λ̂)e^{(λ̂−k)σ}`.

Duhamel with the two sources: the `z`-source contributes
`≤ (1+ε⁻¹)¼b²·sup_s[K²V²]·e^{(k+λ̂)t1}·∫z ≤ (1+ε⁻¹)¼b²C₁²·e^{(k+λ̂)t1}` (Theorem X.1(i):
`KV ≤ C₁` uniformly); the `m̄`-source contributes
`≤ (1+ε⁻¹)¼θ²b²(Â/2λ̂)∫e^{(λ̂−k)σ}e^{2kσ}dσ ≤ (1+ε⁻¹)¼θ²b²(Â/2λ̂)·e^{(λ̂+k)t1}/(λ̂+k)`.
Hence `‖Φ∘ℐ‖² ≤ C(ε, params)·e^{(k+λ̂)t1}`.

**Step 5 (two-region refinement and the limit).** As in Y.3(ii), split `[0, t1]` at
`t1 − T₀`. On the bulk, the sandwich constants tighten to
`A⁺(T₀)B⁺(T₀) → (aθ)²` (same `R_∞`-cancellation); on the terminal layer of fixed length
`T₀`, the propagator is bounded by the crude constant-coefficient model with the *global*
constants `A ≤ a²C₁²` (X.1(i) again) and `B ≤ (θR_∞ + |a−θ|)²` — a `(c̄, T₀)`-dependent
constant factor, independent of `t1`. Composing the two entrywise-positive propagator
bounds and letting `t1 → ∞`, then `T₀ → ∞`, then `ε ↓ 0`:

**Theorem Y.4 (PROVEN).** For every admissible family and every `c̄ ≤ 0`,

> `limsup_{t1→∞} (1/t1)·log ‖Φ_fwd∘ℐ_char‖² ≤ k + √(k² + (aθ)²)`. ∎

---

## 6. The consequences

### 6.1 Corollary Y.5 — the exact rate; the conjecture refuted; X.3's slack located

**Corollary Y.5 (PROVEN).** For every admissible staged-family data
(`a > 0`, `b > 0`, `θ ∈ (0,b)`, `c̄ ≤ 0`):

> **`lim_{t1→∞} (1/t1)·log ‖Φ_fwd∘ℐ_char‖² = Ξ* = |κ| + √(κ² + (aθ)²)`,**

and `2|κ| < Ξ* < Ḡ + 2|κ|` strictly. In particular:

- **the exact-`|κ|` conjecture (attempt 15's sharp residue) is FALSE** — the tilt cost
  does not vanish from the true rate;
- **Theorem X.3 is not sharp** — the true rate improves its `Ḡ + 2|κ|` by
  `Ḡ + k − √(k²+(aθ)²) > 0`;
- the correct mechanism is **quadrature, not cancellation**: in the z-coordinates of the
  moment cascade the `±k` conversion weights (the `|κ|`-round-trip) sit on the diagonal
  and the tilt coupling `G_∞ = aθ` off the diagonal of `[[−k, A],[B, k]]`, `AB = G_∞²`;
  the growth is the eigenvalue `√(k² + G_∞²)`, plus one unpaired `k` from the source's own
  forward kernel. Small-tilt expansion: `Ξ* = 2k + (aθ)²/(2k) + O((aθ)⁴/k³)` — the
  `G`-cost enters at *second order*, which is why the reference family's excess
  (`0.3028/unit t1` in norm rate) hid inside the tree numerics' resolution bias, and why
  family `(3,4,2)` (excess `1.61`) refutes the conjecture decisively (E4).

*Where X.3's proof loses exactly this.* X.3's channel (a) bounds
`∫K²V²E[ν₁²]` by `sup_u{K²V²/Ψ}·∫Ψ·E[…]` — a `sup` that charges the *worst single time*
with the full discounted budget; channel (b)'s Cauchy–Schwarz likewise decouples the time
profile of `ν₂`'s energy from `K`'s profile. Both are tight only if the backward energy
could concentrate where the forward weights are largest *simultaneously at every scale*,
which the cascade's resonant mode does not do: the true extremal profile balances
transport against amplification, and the balance is the Pythagorean eigenvalue. The slack
is structural to any estimate that spends `∫G` linearly; no re-weighting of X.2/X.3's form
can reach `Ξ*` (the lower bound Y.3 is attained by an explicit solution component, not an
estimate).

### 6.2 Corollary Y.6 — exact calibration (and terminal status) of the norm-certificate program

**Corollary Y.6 ((i) PROVEN; (ii) PROVEN-modulo M.5(ii)'s constants, inherited verbatim).**
(i) Any certificate of the form `ω·‖Φ_fwd∘ℐ_char‖ < 1` proves `𝒦₀ = {0}` (via R.1/W.2′)
for `t1` at most `(1/Ξ*)·2·ln(1/ω)·(1+o(1))`; conversely no such certificate can exceed
this (Theorem Y.3's lower bound is a property of the operator). (ii) Along the blow-up
scaling `ln(1/ω) = |κ|L + O(1)` (attempt 7 Theorem 5.2's law), the maximal certified
fraction of the blow-up horizon is

> **exactly `2|κ|/Ξ* = 2|κ|/(|κ| + √(κ²+(aθ)²))`** —

reference family `0.9083`; family `(3,4,2)`: `0.7136`; universally `< 1` whenever
`aθ > 0`, i.e. for **every** family in the blow-up class. The certificate-program
progression `0.081 → 0.150 → 0.375 → 0.600 → 0.908` is hereby **terminal**: the missing
`≈ 9%` (at the reference family) is not slack in any estimate — it is the operator's own
norm exceeding `e^{|κ|t1}` by the quadrature excess. Any closure of the beyond-τ\* kernel
question must therefore use structure invisible to `‖𝒯‖`: the spectral/fixed-point
structure of `𝒯` (its norm can exceed 1 while `1 ∉ spec_p`), the oscillation and parity
structure of the specific weight `W̃` (Lemma X.5's odd-sector annihilation of the dominant
mean channel is exactly such structure, unexploited by norm bounds), or a different
architecture altogether. **No frontier-reaches-horizon scenario arises; OP-A remains
open.**

### 6.3 The composed operator is numerically rank-one (NUMERICAL)

E3's sharpest structural finding: on the corrected tree, the full composed norm and the
discrete mean-channel norm agree to **five digits** at `t1 ≥ 2` (e.g. `n = 12, t1 = 3`:
`57.9209` vs `57.9209`), i.e. the composition is numerically indistinguishable from the
rank-one operator `ξ ↦ −½θb·E[ξY₁(t1)]·1`. Combined with Y.2 this suggests (OPEN, natural
next increment) that `‖Φ∘ℐ‖ / (½θb√P₁₁) → 1` as `t1 → ∞` — which would upgrade the rate
theorem to an asymptotic *norm formula* and make the certificate constants sharp, not just
the rate. The fluctuation channels' subdominance is what Y.4's proof bounds crudely (its
`z`-source constant is far from optimal); proving the exact prefactor is a well-posed
residue.

---

## 7. Consequences for OP-A, stress-tests, and honest self-assessment

### 7.1 Status

> Beyond τ\*, for the staged family, the open region is unchanged in kind (attempt 12's
> two subsectors). What this round changes is the *meta-status of the method that rounds
> 13–15 were sharpening*: the operator-norm certificate program is now **exactly
> calibrated and closed as a route to the blow-up horizon** — its true frontier is
> `2|κ|/(|κ|+√(κ²+(aθ)²)) < 1`, attained (in rate) and unimprovable, because the last
> factor is the operator's own resonant growth, not an estimate's slack. The sharp
> residue attempt 15 posed is **resolved, negatively**: the true composed rate is
> `Ξ* = |κ| + √(κ²+(aθ)²)`, not `|κ|`; the tilt cost survives, in quadrature. No
> multiplicity is constructed; no non-existence beyond the (now-sharp) certificate reach
> is established; the equilibrium-realisation gap, `(Q3)`, the Markov-throughout
> families, and OP-B are untouched. **OP-A remains open.**

### 7.2 Stress-tests against the prior fifteen rounds (per the standing discipline)

1. **vs X.3 (a15, twice CONFIRMED):** `Ξ* = 6.6056 < 8.00` (exact-numeric X.3 rate at the
   reference family) — consistent; X.3 stands as a valid bound, now known non-sharp. ✓
2. **vs W.4 (a14, sharpness of `e^{∫G}` for the single map):** no contradiction — W.4 is
   about `ℐ`'s single-characteristic model; the composition absorbs part (not all) of
   that cost: linear `G` → quadratic `G²/2k`. The two results jointly *measure* the
   absorption. ✓
3. **vs X.6 (`Φ_fwd`'s norm rate = `|κ|`):** `Ξ*/2 = 3.3028 > 3 = r_F` — the composition
   grows *faster* than `Φ_fwd` alone; with `r_comp ≤ r_I + r_F` this forces
   `r_I ≥ 0.3028`, consistent with W.3a's ceiling `4.0`. (Attempt 15's prose "the
   composition grows at essentially `Φ_fwd`'s rate alone" is hereby corrected: the excess
   is exactly the quadrature term.) ✓
4. **vs Lemma X.5 (twice CONFIRMED):** the mean-channel representer is even under the
   driver flip (Remark 2.2) — the functional annihilates the odd sector, exactly as X.5
   requires; the machine zeros of a15's N2c are the discrete shadow of Y.1's parity. ✓
5. **vs X.1:** `KV ≤ C₁` is *used* in Y.4 (it is what keeps the `z`-source from adding
   rate) — the round-trip cancellation of a15 is a genuine ingredient of the sharp upper
   bound, not contradicted but completed. ✓
6. **vs the corrected a15 numerics (verifier 1's fix):** fully reconciled, quantitatively:
   the continuum mean channel alone (`105.6` at `t1 = 3`) exceeds the measured full norm
   (`55.4`, `n = 11`); the tree's own mean channel — continuum value now exact — shows
   the identical shortfall (`0.52` at `n = 11, t1 = 3`) and the identical rate
   (`2.978` at `n = 11`), climbing to `2.999` at `n = 12`, toward `3.3028`. The
   "`≈ |κ|`" reading was the coarse-`dt` shortfall of a quantity whose true value is now
   known in closed form. ✓ (E3.)
7. **the buggy-vs-corrected irony, checked:** the pre-fix a15 measurement (`3.27`)
   happened to sit *nearer* the true `3.3028` than the corrected one (`2.98`) — an
   accident: the bug's spurious per-level weights partially offset the discretization
   shortfall. Verified to be coincidence by the resolution trend of the corrected
   quantity (monotone in `n` toward `3.3028` from below, E3); no conclusion of verifier
   1's pass is affected (the fix was correct; the discrete object it computes converges
   to the true one — it is simply not converged at `n ≤ 12` for `t1 ≥ 2`). ✓
8. **frontier discipline (task's own warning):** the sharp frontier `0.9083 < 1` — no
   family-class blow-up horizon is reached; the "major result" contingency does not
   arise, and nothing here narrows H.7's subsectors. ✓

### 7.3 What moved

- **New (the round's core):** Theorems Y.1–Y.4 + Corollaries Y.5–Y.6 — the dual forward
  cascade (the first exactly solvable object in the beyond-τ\* program), the exact
  mean-channel norm, the two-sided sharp rate `Ξ* = |κ| + √(κ²+(aθ)²)`, the refutation
  of the exact-`|κ|` conjecture, the located slack of X.3, and the exact, terminal
  calibration of the norm-certificate frontier at `2|κ|/Ξ*`.
- **Resolved (negatively):** attempt 15's sharp residue ("is the true composed rate
  exactly `|κ|`?"). A clean refutation with the correct rate identified and proven — per
  this thread's standing discipline, as valuable as a confirmation.
- **Corrected (numerics interpretation, not a proven claim):** a15's measured composed
  rates `2.92–2.98` are under-resolved values of a quantity whose continuum rate is
  `3.3028`; the discrete-vs-continuum mechanism is exhibited on an exactly solvable
  channel (E3).
- **New handover (§6.3, §7.4):** the rank-one-dominance conjecture
  (`‖Φ∘ℐ‖ ~ ½θb√P₁₁`), the sharp-constant certificate, the true rate of `‖ℐ_char‖`
  alone (its adjoint has *random* `h`, so the moment closure fails — genuinely open),
  and the spectral (beyond-norm) analysis of `𝒯` as the only remaining certificate-type
  route to the horizon.
- **Unchanged:** both H.7 subsectors OPEN; the equilibrium-realisation gap (attempt 8
  §5.5); `(Q3)`; attempt 2 §4.4's borderline sliver; the Markov-throughout blow-up
  families (outside R.1's scope, hence outside everything here); OP-B.

### 7.4 Honest self-assessment

**What I am confident in.** Y.1 is four lines of Itô with routine integrability, and was
validated three independent ways (closed-form Fubini pair to `2×10⁻¹²`; Monte-Carlo on
both the pairing and the second moment; the parity lock with X.5). Y.2 is exact moment
algebra for a driftless linear SDE — the load-bearing zero `P₁₂ ≡ 0` follows from
`E[Y₂] ≡ 0` and `P₁₂(0) = 0`, both immediate. Y.3's ingredients (Picard positivity,
the exact `ρ = R_∞x − r₀`, `M² = λ²I`) are each elementary, and the ODE/sandwich/rate
agreement in E1 (six decimals, nine horizons, three `c̄`-values, two families) leaves no
realistic room for a rate-level error. Y.4 reuses Y.1's pairing on the adjoint side plus
standard cooperative-comparison and propagator bounds; its only sharpness claim is the
*rate*, and the rate matches the independent lower bound.

**Where a verifier should push hardest.**
1. **Y.1's integrability bookkeeping** (the BDG step making the pairing's local
   martingale true) — routine but foundational for everything here; re-derive.
2. **Y.2's moment closure** — specifically that no Itô cross-term was dropped in
   `P₁₂′ = G·P₁₂` (the `aVK·E[Y₂]` term dies by `E[Y₂] = 0`; check `E[Y₂] ≡ 0` needs
   only `K + φY₁ ∈ ℍ²`).
3. **Y.3(ii)/Y.4's two-region arguments** — the `R_∞`-cancellation in `A^±B^±` is the
   crux of `c̄`-independence; re-derive `A⁻B⁻(T₀) → (aθ)²` and check no hidden
   `c̄`-dependence survives in the *rate* (it must survive only in prefactors — E5
   corroborates).
4. **Y.4 Step 1's adjoint formula** for `Φ_fwd*` (Itô-isometry polarization on the
   martingale channel; conditional-expectation pull on the drift channel) and Step 3's
   cooperative-comparison lemma.
5. **The claim that Y.3(i)'s finite-`t1` bound already exceeds a15's measured norms** —
   re-run E1/E3 and check the tree convergence trend at one more `n` if budget allows
   (n = 13 needs a matrix-free composition apply; the module's structure supports it).
6. **Scope discipline:** the note must nowhere claim (a) a closure of any H.7 subsector,
   (b) a certificate reaching a blow-up horizon, (c) anything for Markov-throughout
   families, or (d) that the *prefactor* (as opposed to rate) of the full norm is known
   — (6.3) is labelled NUMERICAL/OPEN.

**The one place I would bet against myself.** The constants in Y.4's Step 4–5 (the
terminal-layer factor and the `ε`-inflation bookkeeping) — an error there would move
nothing (the statement is a `limsup` rate, and the independent lower bound pins the same
number), but a hostile re-derivation is cheap and should be done. A rate-level error
would have to survive the exact-ODE numerics' six-decimal agreement at two families and
three `c̄`-values *and* the closed-form sandwich — I consider that effectively excluded.

**What is numerical only.** E2–E3's corroborations, §6.3's rank-one observation, and
every statement about *attempt 15's measured values* (which are themselves numerical).
No theorem in this note rests on any numerical result.

**Process note (radical honesty).** The first committed run of E2's Monte-Carlo used an
in-place sequential update (`Y₁` updated before `Y₂`'s increment was formed), which
injects a spurious Itô-correction drift `~ G·h·Y₂` per step and produced garbage
(`E[Y₁²]` off by 122×); the bug was found by the ODE cross-check within the same session
and fixed (increments now formed from same-time values; the fix and its reason are
commented in the script). The committed output is from the fixed script; the episode is
itself a live demonstration of why this thread double-computes everything.

---

## 8. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a16_dual_cascade.py` | E1 exact `P`-ODE (RK4, 60k steps) vs closed-form sandwich, local rates, values-vs-a15 comparison; E2 Monte-Carlo validation of the cascade (`E[Y₁²]` and the chaos-2 pairing, 200k paths) + the exact Fubini pair; E3 corrected-a15 tree (`build_ops` copied verbatim from the post-fix `a15_composition.py`) full-norm and mean-channel norms at `n = 6–12`, `t1 ∈ {1,2,3}`, with rate fits; E4 family `(3,4,2)`; E5 `c̄`-sweep; E6 certificate table | `a16_dual_cascade_out.txt` |

Honest notes. All numbers quoted in this note are from the committed foreground run of
the (fixed) script and appear verbatim in the committed output file. The `n = 12` tree
norm uses power iteration on `CᵀC` (tolerance `10⁻¹²`) rather than dense SVD; `n = 12,
t1 = 1` was skipped (pattern already clear, budget). E2's MC step (`dt = 2×10⁻⁴`) has a
visible weak-discretization/statistical residual (2.3% / 4.6%); the load-bearing
validations are the exact Fubini identity (`2×10⁻¹²`) and the ODE-sandwich agreement, not
the MC. The `local rate` column at `t1 = 0.5` (3.75) reflects the terminal-layer
transient, as the two-region analysis predicts; it converges to `3.302776` by `t1 = 2.5`.

---

## 9. Verification checklist for the adversarial pass

1. Re-run `a16_dual_cascade.py` (foreground, ≈ 4 min); confirm bit-for-bit reproduction.
   Re-derive Y.1 by hand (the cancellation `ν₁(β₁+m₂₁Y₂) + ν₂(β₂+m₁₂Y₁)`); check the
   integrability step (§7.4 item 1).
2. Re-derive Y.2's three moment ODEs, hunting specifically for a dropped cross term; then
   re-derive the worked chaos-2 example (§3.3) independently and check both Fubini routes.
3. Re-derive Y.3c's closed form (the `M² = λ²I` trick) and verify the sandwich Lemma Y.3b
   from `ρ = R_∞x − r₀` exactly; re-check `ab > k` for both families and the stated
   `ab ≤ k` remark.
4. Attack Y.4: Step 1's `Φ_fwd*` formula; Step 3's comparison lemma; Step 4's entrywise
   propagator domination (Peano–Baker positivity); Step 5's two-region composition. The
   prediction to test: no step introduces `c̄` into the rate.
5. Independently re-implement one numerical claim with different code — the natural
   choice is the `P`-ODE by a different integrator (e.g. `scipy.solve_ivp` stiff solver,
   or the z-coordinate form) and/or the tree mean-channel at `n = 13` via a matrix-free
   apply, checking the monotone approach to the continuum value.
6. Check Corollary Y.6's logic: the lower bound really does cap *every* certificate of
   the stated form (the quantifier is over certificates using `‖Φ∘ℐ‖`, not over all
   possible arguments — confirm the note says exactly this and no more).
7. Scope discipline per §7.4 item 6.
8. Literature guard: (a) the moment-closure trick for adjoints of linear BSDE solution
   maps (compute `‖·‖` of a BSDE-integrand functional via a forward variance ODE) — I
   found no instance in the BSDE literature (the closest is the classical
   linear-FBSDE/Riccati moment duality in LQ control); if it exists, Y.1/Y.2 gain a
   citation and nothing changes; (b) the "quadrature of damping and coupling"
   eigenvalue `√(k²+G²)` is standard 2×2 spectral algebra — the content is the
   identification of the objects, not the eigenvalue formula.

---

## Citations (checked against primary sources as noted)

- Attempts 1–15 of this thread and their verifications, as cited inline. Load-bearing
  imports, all previously adversarially verified: attempt 13 §1.1/S9 (the `(Λ, ν)`
  system and `m₁₂ = −φ`, `m₂₁ = −aV`), Lemma M.0 (integrability pattern); attempt 14
  Theorem W.2 (well-posedness class), Proposition W.2′ (the operators and the fixed-point
  form); attempt 15 Theorem X.1 (`KV ≤ C₁` — used in Y.4), Theorem X.3 (the bound this
  round proves non-sharp), Lemma X.5 (parity — consistency lock), Theorem X.6
  (`Φ_fwd`'s structure), and attempt 15 verification #1 (the corrected composition
  matrix and the corrected measured rates `2.92–2.98` that posed this round's question).
- É. Pardoux, S. Peng, *Adapted solution of a backward stochastic differential
  equation*, Systems & Control Letters 14 (1990) 55–61 — cited-standard well-posedness
  for (Λ), as in attempts 14–15 (the estimates used are re-proved self-contained).
- No new external literature is load-bearing; checklist item 8 records where a fresh
  search could add citations.
