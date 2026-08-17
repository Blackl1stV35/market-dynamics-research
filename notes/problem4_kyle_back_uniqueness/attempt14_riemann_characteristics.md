# Problem 4, Attempt 14 — Riemann invariants for the hyperbolic coupling: solving along characteristics, the sharp e^{∫G} crossing cost, and the ½-cap

**Date:** 2026-08-18. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in attempts 1–13.
Code (all new this round, in `research/problem4_kyle_back/`): `a14_symbolic.py` (sympy
machine checks S11–S16: the concrete coupling is the hyperbolic normal form; the
Riemann-invariant drift identities; the completed square; the balanced-norm identity; the
adjoint-flow diagonalization; the sign/monotonicity facts behind the log-ratio lemma; the
E.1-twin identity → `a14_symbolic_out.txt`); `a14_certificate.py` (rate accounting,
certificate comparison table, frontier fractions, Girsanov-representation validation →
`a14_certificate_out.txt`).

**Task, as set for this round.** Three prior rounds each met, in a different coordinate
system, a 2×2 linear coupling matrix of the form `[[0, m₁₂], [m₂₁, 0]]` with
`m₁₂m₂₁ ≥ 0` forced by the no-bluffing sign (H3) plus the model's other standing signs —
attempt 7's damped-wave mechanism (speed `√(θ̄ᾱ)`), attempt 11's Theorem E.1 (the adjoint
stage-2 comparison flow, `c₁c₂ = ᾱ[ᾱV + θ̄(1−V)] ≥ 0`, forced unconditionally by
`ᾱ ≥ 0`, `θ̄ > 0`, `ρ ≥ 1`), and attempt 13's Theorem M.6 (the primal verification
Λ-coupling, `m₁₂m₂₁ = a[aV + θ(1−V)]` — literally the same invariant). All three prior
rounds treated the hyperbolicity as an obstacle to be *bounded around* (a PDE stability
analysis, an eigenvalue-magnitude argument, a Grönwall estimate) and each hit a wall. The
brief for this round: stop bounding and *solve* — diagonalize the hyperbolic system via
Riemann invariants, the way one actually solves a wave equation by characteristics, and
pursue whatever the explicit structure reveals (an explicit multiplicity, an explicit
non-existence proof, or a sharper characterization of the obstruction).

---

## 0. Summary of results

**Verdict in one paragraph.** The Riemann-invariant diagonalization *works*, exactly, on
the system closest to the actual kernel question (attempt 13's stage-1 verification pair —
choice justified in §1.3), and what it reveals is outcome (c) of the brief, in a sharp
quantitative form, plus a genuine quantitative gain: (1) in Riemann coordinates the
hyperbolic coupling is not a growth term to be estimated at all — it is a pair of
**opposite Girsanov tilts** `∓√G` of the Brownian driver, so each invariant is a
**martingale under its own tilted measure** (up to a bounded weight-rotation term), and the
stochastic analogue of d'Alembert's two traveling waves is the pair of exponential
martingales `ℰ(±∫√G dB)` — which are, verbatim, attempt 11's "unbounded comparison flow":
**the wall of rounds 7/11/13 is not an estimate artifact; it is a solution component**;
(2) solving along characteristics (a completed square replacing attempt 13's Young
absorption) collapses the certificate's hyperbolic cost from `e^{8Ḡt1}` (M.3 as stated) /
`e^{4Ḡt1}` (verifier-tightened) to the exact Girsanov variance `e^{∫G dt}` — plus an
integrated weight-rotation cost that is `2|κ|t1 + O(1)` instead of `c_w·t1` — giving a new
certificate (Theorem W.3) whose frontier reaches the fraction `2|κ|/(Ḡ+4|κ|)` of the
blow-up horizon (reference family: **0.375 closed-form, 0.428 exact-numeric**, vs 0.081 for
M.3 as stated and 0.150 tightened); (3) the `e^{∫G}` cost is **sharp** — it is the squared
`L²`-operator norm of the characteristic map `ξ ↦ E^{Q^∓}[ξ]`, attained at `ξ` proportional
to the characteristic martingale itself (Theorem W.4) — so within `L²`-estimates of the
backward characteristic representation nothing further can be squeezed from the hyperbolic
block; and (4) the certificate family's frontier fraction is **provably < ½ for every
admissible family** (`Ξ_char = Ḡ + 4|κ| > 4|κ|`): even solving the hyperbolic block
*exactly* leaves the certificate short of any staged family's blow-up horizon, with the
remaining gap now attributable entirely to the two `|κ|`-costs (forward flow and weight
rotation), **not** to the hyperbolic coupling, which this round retires as the binding
obstruction. No multiplicity is constructed and no full non-existence proof is reached;
the kernel question is reduced to an explicit fixed-point equation for a single random
variable (Proposition W.2′), the most concrete form it has had. **OP-A remains open.**

Item by item:

1. **(Theorem W.1 — the exact diagonalization; PROVEN, machine-checked S11–S13.)** For
   the stage-1 two-point problem of the staged family (attempt 13 §1.1, R.1 boundary),
   with the terminal-matched field `U^{c̄}` (`c̄ ≤ 0`), the verification pair
   `(Λ₁, Λ₂) = (δ_Y − U^{c̄}e, σ_Y)` with coupling `M = [[0, m₁₂], [m₂₁, 0]]`,
   `m₁₂ = −√(Gw)`, `m₂₁ = −√(G/w)` (both strictly negative; `G = a[aV + θ(1−V)]`,
   `w = ρ(a+θ(ρ−1))/a` — attempt 13's own invariant and balanced weight) transforms under
   the **Riemann invariants**
   > `R± := Λ₁ ± √w Λ₂`,  `I± := ν₁ ± √w ν₂`
   into two scalar equations
   > **`dR₊ = I₊ (dB − √G dt) + γ(R₊ − R₋) dt`**
   > **`dR₋ = I₋ (dB + √G dt) − γ(R₊ − R₋) dt`**,  `γ := w′/(4w)`, `|γ| ≤ c_w/4`,
   with common terminal datum `R₊(t1) = R₋(t1) = ξ := W̃(B_{t1})e(t1)`. The hyperbolic
   coupling is entirely absorbed into the two opposite drifts `∓√G dt` — i.e. into
   **Girsanov tilts** of the driver; the only surviving cross-coupling is the bounded
   scalar weight-rotation `γ`. Moreover `R₊² + R₋² = 2(Λ₁² + wΛ₂²)`: attempt 13's balanced
   norm *is* the Riemann-invariant norm — M.3a was already using the right coordinates
   without knowing it, and lost a factor of the exponent only in how it handled the cross
   term (Young absorption vs. the completed square available in these coordinates).

2. **(Theorem W.2 + Proposition W.2′ — the characteristic solution, and the kernel as an
   explicit fixed point; PROVEN-modulo cited-standard.)** Given the terminal datum
   `ξ ∈ L²(ℱ_{t1})`, the pair `(R±, I±)` exists, is unique in `𝒮² × ℍ²` (a linear BSDE
   system with bounded coefficients — Pardoux–Peng), and is given by the characteristic
   representation
   > `R₊(t) = E^{Q⁻}_t[ξ − ∫_t^{t1} γ(R₊−R₋) ds]`, `R₋(t) = E^{Q⁺}_t[ξ + ∫_t^{t1} γ(R₊−R₋) ds]`,
   where `Q^∓` are the measures with densities `ℰ(±∫√G dB)` — the exact stochastic
   d'Alembert formula: two "traveling waves", one along each tilted driver, coupled only
   through the bounded rotation `γ`. Consequently (Proposition W.2′) the stage-1 kernel
   `𝒦₀^{(1)}` — hence, via Theorem R.1, the full kernel `𝒦₀` at **any** horizon including
   `T > τ*` — is in **exact bijection with the fixed points of one explicit bounded linear
   operator on one random variable**:
   > `X = 𝒯X`, `𝒯 := Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·)`,
   with `ℐ_char` the backward characteristic solution map `ξ ↦ (ν₁, ν₂)` and `Φ_fwd` the
   forward variation-of-constants map `(ν₁,ν₂) ↦ e(t1)`. This is the two-point boundary
   value problem the task's step 3 asked for, in closed operator form.

3. **(Theorem W.3 — the characteristic certificate; PROVEN.)** Solving along the
   characteristics (completed square, not Young):
   > `E∫₀^{t1}|ν|² dt ≤ 8 E[ξ²] · E_g`,  `E_g := exp(∫₀^{t1} G(u)du + ln(w(0)/w(t1)))`,
   and hence `‖𝒯‖ ≤ ω·(8 C_e(t1) E_g)^{1/2}`: the stage-1 kernel (and so `𝒦₀`) is trivial
   whenever
   > **`8 ω² C_e(t1) E_g(t1) < 1`.**
   The two ingredients of `E_g` are individually controlled: `∫G ≤ Ḡt1`
   (`Ḡ = a·max(a,θ)`, Lemma M.3b), and — the second new structural gain —
   `∫|w′/w| = ln(w(0)/w(t1))` **exactly** (w is monotone, Lemma W.3b), which is
   `≤ 2|κ|t1 + C₀` with `C₀ = ln(1+ab/|κ|) + ln(1+θb/|κ|)` an additive constant, *not* a
   rate: attempt 13's rate constant `c_w = 2|κ| + ab + bθ` collapses to `2|κ|` plus an
   additive `O(1)`. Net rate (the note's Ξ-convention): **`Ξ_char = Ḡ + 4|κ|`** versus
   M.3's `Ξ = 2(4Ḡ+c_w) + 2|κ| = 74` and the verifier-tightened `40`; reference value
   `Ξ_char = 16`, exact-numeric `≈ 14.01` (because the actual `∫G/t1 ≈ aθ = 2 < Ḡ` along
   the trajectory). Certified durations at `ω = 0.02`: `t1 ≈ 0.261` (2507×`δ₀`), vs
   `0.0737` (M.3) and `0.136` (tightened). Honest converse: the unoptimized prefactor 8
   makes the small-`t1` `ω`-ceiling *worse* than M.3's (`ω < 1/8` vs `ω < 0.306`), so at
   `ω = 0.2` M.3 still certifies more; the certificates are all valid sufficient
   conditions and may be combined (take the best); the frontier is set by the exponents.

4. **(Theorem W.4 — sharpness: the crossing cost e^{∫G} is exact, and it is E.1′'s own
   object; PROVEN.)** For the decoupled model equation `dY = Z(dB − √G dt)`,
   `Y(t1) = ξ` (one characteristic, `γ ≡ 0`), the solution map is `Y(t) = E^{Q⁻}_t[ξ] =
   E_t[ℰ_t^{t1} ξ]` with `ℰ` the characteristic exponential, and its `L²`-operator norm is
   **exactly** `‖ℰ‖_{L²} = e^{∫G/2}`, attained at `ξ ∝ ℰ`. So the factor `e^{∫G}` in
   Theorem W.3 is not slack: it is the squared operator norm of the characteristic map,
   and the extremizer is the characteristic martingale itself — which is, up to the
   eigenvector weights, attempt 11 Proposition E.1′'s genuinely-unbounded comparison flow
   (§5.2, machine check S14: the flow `dq = Θq dB` diagonalizes into
   `y± = ℰ(±∫√(c₁c₂)dB)`-type exponentials modulo bounded rotation). The hyperbolic wall
   is therefore a *solution*, not an estimate: any `L²`-based closure of the backward map
   must pay `e^{∫G}` because a genuine solution component has exactly that norm. This
   sharpens attempt 13 Theorem M.6/§5.3 ("no norm is contractive along the coupling") to
   an exact statement with an exact extremizer.

5. **(Corollary W.5 — the ½-cap; part (i) PROVEN, part (ii) PROVEN-modulo as M.5(ii).)**
   The characteristic certificate's frontier fraction is `2|κ|/Ξ_char = 2|κ|/(Ḡ + 4|κ|)`,
   which is **< ½ for every admissible family** (`Ḡ > 0`), with the reference family at
   0.375 (closed bound) / 0.428 (exact numeric) — approaching ½ as `Ḡ/|κ| → 0`. Combined
   with W.4's sharpness, the frontier decomposes exactly: of the total rate
   `Ξ_char = Ḡ + 2|κ| + 2|κ|`, the hyperbolic part `Ḡ` is now at its sharp value and is
   *not* the binding term at the reference family (`Ḡ = 4` vs `4|κ| = 12`); the binding
   costs are the **forward flow's** `e^{2|κ|t1}` (Lemma M.3c's variation-of-constants
   kernel) and the **weight rotation's** `e^{2|κ|t1}` (the frozen field's own
   log-derivative, exact at large `|c̄|` by S15b). The round therefore *retires the
   hyperbolic coupling as the binding obstruction* and re-locates the wall: any further
   progress on the divisible branch by estimates of this two-point problem must reduce a
   `|κ|`-cost, i.e. exploit cancellation between the forward flow and the backward tilts —
   a precisely-stated open problem (§7.3) that is genuinely different from the one attempt
   13 handed over.

6. **(§5 — the three appearances unified, with one refinement; PROVEN algebra + structural
   reading.)** The recurring invariant is `G = ᾱ[ᾱV + θ̄(1−V)]` (`→ θ̄ᾱ` as `V → 0`); the
   three prior appearances are three drivers for the same block: (i) in attempt 7's PDE
   the coupling acts through `∂_x`, whose Fourier symbol `ijk` *squares to −k²*, so the
   mode matrices `M_j` have off-diagonal product `−θ̄ᾱj²k² ≤ 0` — the modes **rotate**
   (attempt 7's own complex eigenvalues and the observed standing oscillation, §3.3
   there), which is precisely the classical statement that a hyperbolic PDE has
   oscillating Fourier modes and *real characteristic speeds* `±√(θ̄ᾱ)`; the blow-up there
   is driven by the damping asymmetry `κ` on the diagonal, not by the coupling's own
   growth; (ii)–(iii) in the Itô-driven appearances (E.1's flow, M.6's Λ-coupling) the
   coupling acts through `dB`, whose "square" is `+dt` with no sign flip, so the same
   invariant produces genuine exponential growth `±√G` — and the characteristics are not
   translations `x ± ct` but the exponential tilts `ℰ(±∫√G dB)`. One invariant, two
   quadratic forms of the driver: rotation for `∂_x`, growth for `dB`. This is the precise
   sense in which the three appearances are one object, and it explains structurally why
   attempt 7's linear modes stay bounded while E.1's flow does not.

7. **(Numerics — NUMERICAL.)** S11–S16 all pass (residuals identically 0; the S15b grid
   confirms `∫|w′/w| = ln(w(0)/w(t1))` to 3·10⁻⁴ and the `2|κ|t1 + C₀` bound, with the
   log-ratio ≈ `2|κ|t1` exactly at large `|c̄|`: 9.44 vs 9.42 at `t1 = 1.57`). N1–N3: the
   exact per-`t1` rate is 14.01–14.04 across `t1 ∈ [0.5, 3]` (the closed bound gives 16);
   certified-`t1` and frontier tables as quoted above; all four certificates fail at the
   reference beyond-τ\* point (`log₁₀` values 54.11 / 30.93 / 16.28 / 13.99 — as
   Proposition M.5's logic requires). N4: the characteristic representation validated to
   machine precision by Gauss–Hermite quadrature (Cameron–Martin closed form matched to
   3·10⁻¹⁶) and by Monte Carlo; the density second moment `e^{c²t1}` to 2·10⁻¹⁵.

**Nothing in attempts 1–13 or their verifications is refuted.** Theorem W.3 strictly
improves Theorem M.3's constants by a change of method (M.3's own statement remains
correct); Theorem W.4 sharpens M.6's diagnosis to an exact statement; the balanced-norm
identity (S13) shows M.3a was already in Riemann coordinates up to the cross-term
treatment. **OP-A remains open** — §7 for the precise account.

---

## 1. Setup, and the choice of coordinate system

### 1.1 The stage-1 two-point problem (the exact object)

Standing objects as in attempts 7–13. Stage 1 of the staged family (attempt 7 Lemma 5.1)
on `[0, t1]`, deterministic constants `ᾱ ≡ a ∈ (0,Θ]`, `β ≡ b ∈ (0, L₁]`, `θ̄ ≡ θ ≥ 0`,
`κ := θ(θ−b)`:

> **(F)** `de = ½b d dB − (κe + ½θb s) dt`, `e₀ = 0`
> **(B−)** `dδ_Y = −a(s − 2e) dt + d dB`
> **(B+)** `dσ_Y = −a d dt + s dB`,

with the R.1 feedback boundary (attempt 9, CONFIRMED)

> `δ_Y(t1) = W(B_{t1})·e(t1)`, `σ_Y(t1) = 0`,

for a bounded measurable weight `W = c̄ + W̃`, `c̄ ≤ 0`, `‖W̃‖_∞ = ω` (attempt 13 §1.1's
generalized weight class; for `W = U_F` the reference values are `c̄ = −54.445`,
`ω = 16.484`). Class (H4); `𝒦₀^{(1)}` = solutions with `e₀ = 0`; by Theorem R.1, for
staged families `𝒦₀^{(1)} ≅ 𝒦₀` on `[0,T]`, `T = t1 + τ₂`, at any horizon including
`T > τ*`. Lemma M.0 (attempt 13): any (H4)-solution has `δ_Y, σ_Y ∈ 𝒮²`.

**The verification objects** (attempt 13 §3, S9, twice-verified): with the
terminal-matched frozen field `U := U^{c̄}` (`U′ = κU + 2a`, `U(t1) = c̄ ≤ 0`; `U ≤ 0`,
`ρ = 1 − ½bU ≥ 1`, `V = 1/ρ`):

> `Λ₁ := δ_Y − U e`, `Λ₂ := σ_Y`, `ν₁ := ρ d`, `ν₂ := s`:
> `dΛ₁ = m₁₂ ν₂ dt + ν₁ dB`, `dΛ₂ = m₂₁ ν₁ dt + ν₂ dB`,
> `m₁₂ = ½bθU − a = −φ`, `φ := a + θ(ρ−1)`;  `m₂₁ = −a/ρ = −aV`;
> `Λ₁(t1) = W̃(B_{t1}) e(t1) =: ξ`, `Λ₂(t1) = 0`,

and the forward equation in these variables: `d = Vν₁`, `s = ν₂`, so

> **(F′)** `de = ½bV ν₁ dB − (κe + ½θb ν₂) dt`, `e₀ = 0`.

Both `m₁₂, m₂₁ < 0` (strictly, since `a > 0`); the invariant and balanced weight
(Lemma M.3b, S16):

> `G := m₁₂m₂₁ = a[aV + θ(1−V)] ∈ [a·min(a,θ), Ḡ]`, `Ḡ := a·max(a,θ)`,
> `w := |m₁₂|/|m₂₁| = φρ/a ≥ 1`,  `|m₁₂| = √(Gw)`, `|m₂₁| = √(G/w)`  (S11).

### 1.2 What "hyperbolic" concretely blocked, restated

Attempt 13's Lemma M.3a estimated the pair `(Λ₁, Λ₂)` in the balanced norm
`Λ₁² + wΛ₂²`, absorbing the cross terms `2Λ₁m₁₂ν₂`, `2wΛ₂m₂₁ν₁` by Young against
quarter-fractions of the `ν`-quadratic — cost `e^{4Gt1}` (as stated `e^{8Ḡt1}` after the
crude Grönwall step both round-13 verifiers flagged; `e^{4Ḡt1}` tightened). Theorem M.6
proved `m₁₂m₂₁ ≥ 0` is forced (same three signs as E.1) and §5.3 argued no quadratic
functional can avoid an `e^{O(G)t1}` cost. This round asks the question the wave analogy
suggests: *in which coordinates is the drift of each component proportional to its own
martingale integrand?* — because in those coordinates the cross term is not estimated at
all; it is a Girsanov drift.

### 1.3 Why this system (task step 1's choice, justified)

Three candidate coordinate systems carry the recurring block. Chosen: **attempt 13's
stage-1 verification pair** (§1.1 above), because (i) it is *exact* — the S9 identities
are algebraic, not a linearization about a background (attempt 7's `(V,P)` system is the
Markov linearization about a spatially uniform state, one approximation away from the
kernel question, and its blow-up question is already settled by rounds 7–8); (ii) it
carries the kernel question *directly*: through R.1, `𝒦₀` at any horizon is exactly this
system's two-point solution set — no other appearance of the block has that property;
(iii) the other two appearances are recovered from it: the adjoint stage-2 flow is the
involution image (attempt 13 §5.2's table; S14/S16 below), and attempt 7's mode matrices
are the Fourier shadow of the same invariant (§5.3 below). The diagonalization is carried
out for the *actual* time-dependent coefficients — the variable parts of `m₁₂, m₂₁` enter
through the single bounded scalar `γ = w′/(4w)` (task step 2's requirement), not through
any frozen-coefficient idealization.

---

## 2. Theorem W.1 — the exact Riemann-invariant diagonalization

**Theorem W.1 (PROVEN; machine checks S11–S13).** In the setting of §1.1 define

> `μ := √w`, `R± := Λ₁ ± μΛ₂`, `I± := ν₁ ± μν₂`, `γ := μ′/(2μ) = w′/(4w)`.

Then, exactly:

> **(R₊)** `dR₊ = I₊ (dB − √G dt) + γ(R₊ − R₋) dt`, `R₊(t1) = ξ`
> **(R₋)** `dR₋ = I₋ (dB + √G dt) − γ(R₊ − R₋) dt`, `R₋(t1) = ξ`,

with `|γ| ≤ c_w/4` (`c_w = 2|κ| + ab + bθ`, attempt 13 Lemma M.3a's bound, twice
verified), and the inverse transformation `Λ₁ = (R₊+R₋)/2`, `Λ₂ = (R₊−R₋)/(2μ)`,
`ν₁ = (I₊+I₋)/2`, `ν₂ = (I₊−I₋)/(2μ)` (`μ ≥ 1`). Moreover

> `R₊² + R₋² = 2(Λ₁² + wΛ₂²)`

— the Riemann norm is attempt 13's balanced norm, identically.

*Proof.* `dR± = dΛ₁ ± μ dΛ₂ ± μ′Λ₂ dt = [m₁₂ν₂ ± μ m₂₁ν₁ ± μ′Λ₂]dt + (ν₁ ± μν₂)dB`.
Substituting `m₁₂ = −√(Gw) = −√G·μ` and `μm₂₁ = −μ√(G/w) = −√G` (S11):
`drift(R₊) = −√G(ν₁ + μν₂) + μ′Λ₂ = −√G I₊ + μ′Λ₂` and
`drift(R₋) = −√G μν₂ + √G ν₁ − μ′Λ₂ = +√G I₋ − μ′Λ₂` (S12a–b). Since
`Λ₂ = (R₊−R₋)/(2μ)`, `μ′Λ₂ = (μ′/2μ)(R₊−R₋) = γ(R₊−R₋)` (S12c). Terminal values:
`R±(t1) = Λ₁(t1) ± μ(t1)·0 = ξ`. The norm identity is S13. `w ≥ 1` gives the inverse
bounds. ∎

**Remark W.1′ (what the coordinates mean).** In `(Λ₁, Λ₂)` the drift of each component is
proportional to the *other* component's integrand — the cross-coupling that every prior
estimate had to absorb. In `(R₊, R₋)` the drift of each component is `∓√G` times its *own*
integrand: exactly the structure `dY = Z(dB ∓ √G dt)` of a driftless equation under a
tilted measure. The wave has been "solved": the two characteristics of the hyperbolic
block are the two tilted drivers `B ∓ ∫√G dt`, and the residual coupling `γ` is the slow
rotation of the eigenvector frame (nonzero because `m₁₂/m₂₁` is time-dependent — the
task's variable-coefficient caveat, handled exactly, not frozen).

---

## 3. Theorem W.2 — the characteristic solution, and the kernel as a fixed point

**Theorem W.2 (PROVEN-modulo cited-standard).** For every `ξ ∈ L²(ℱ_{t1})` the system
(R₊)+(R₋) has a unique solution `(R₊, R₋, I₊, I₋) ∈ (𝒮²)² × (ℍ²)²` on `[0, t1]`. It
satisfies the characteristic representation

> `R₊(t) = E^{Q⁻}_t[ ξ − ∫_t^{t1} γ(R₊−R₋) ds ]`, `R₋(t) = E^{Q⁺}_t[ ξ + ∫_t^{t1} γ(R₊−R₋) ds ]`,

where `dQ^∓/dP := ℰ(±∫₀^· √G dB)_{t1}` (bounded deterministic tilts, `√G ≤ √Ḡ`; under
`Q^∓` the process `B ∓ ∫√G dt` is Brownian). In particular for `γ ≡ 0` each invariant is
the tilted conditional expectation of the common terminal datum — the exact stochastic
d'Alembert formula — and for `γ ≠ 0` the solution is the (geometrically convergent)
Picard series of the displayed pair around it.

*Proof.* (R₊)+(R₋) is a 2-dimensional linear BSDE `dR = (A(t)R + B(t)I)dt + I dB`,
`R(t1) = (ξ, ξ)`, with `A` (the `γ`-terms) and `B = diag(−√G, +√G)` bounded measurable
deterministic — a uniformly Lipschitz driver. Existence and uniqueness in `𝒮² × ℍ²` is
Pardoux–Peng (1990) (cited-standard; the thread has used this class of result since
attempt 2, and the energy estimate of §4 below is self-contained, so nothing downstream
rests on the citation beyond well-posedness of the representation). Girsanov with the
bounded deterministic kernel `±√G` (Novikov trivial) makes `B ∓ ∫√G dt` a `Q^∓`-Brownian
motion; under `Q^∓`, (R₊) reads `dR₊ = I₊ dB^{Q⁻} + γ(R₊−R₋)dt`, so
`R₊(t) + ∫₀^t γ(R₊−R₋)ds` is a `Q⁻`-martingale (integrability: `R ∈ 𝒮²(P)`, `I ∈ ℍ²(P)`
and the density has all moments, so the localized martingale is uniformly integrable
under `Q⁻` by Cauchy–Schwarz), giving the displayed conditional-expectation form; same
for (R₋) under `Q⁺`. The Picard/Volterra convergence for the `γ`-coupled pair is the
standard contraction for bounded-kernel linear Volterra systems (on intervals of length
`< 4/c_w`, concatenated). ∎

**Proposition W.2′ (the kernel as an explicit fixed point; PROVEN).** Define the bounded
linear operators

> `ℐ_char : L²(ℱ_{t1}) → ℍ² × ℍ²`, `ξ ↦ (ν₁, ν₂) = ((I₊+I₋)/2, (I₊−I₋)/(2μ))` (Theorem W.2);
> `Φ_fwd : ℍ² × ℍ² → L²(ℱ_{t1})`, `(ν₁,ν₂) ↦ e(t1) = ∫₀^{t1} e^{−κ(t1−u)}[½bV ν₁ dB_u − ½θb ν₂ du]`;
> `𝒯 := Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·) : L²(ℱ_{t1}) → L²(ℱ_{t1})`.

Then `y ↦ e(t1)` is a linear bijection from `𝒦₀^{(1)}` onto `{X ∈ L²(ℱ_{t1}) : X = 𝒯X}`.
In particular (via R.1) multiplicity beyond `τ*` for the staged family is *equivalent* to
`1 ∈ spec_p(𝒯)`, and `‖𝒯‖ < 1` implies `𝒦₀ = {0}`.

*Proof.* Given `y ∈ 𝒦₀^{(1)}`: its `(Λ, ν)` satisfy (R₊)+(R₋) with `ξ = W̃(B_{t1})e(t1)`
(Theorem W.1; class membership by Lemma M.0 and boundedness of `μ` on `[0,t1]`), so by
W.2-uniqueness `(ν₁,ν₂) = ℐ_char[W̃·e(t1)]`; (F′) and variation of constants give
`e(t1) = Φ_fwd[ν]`, i.e. `X := e(t1)` satisfies `X = 𝒯X`. Injectivity: if `e(t1) = 0`
then `ξ = 0`, so `(R, I) ≡ 0` (W.2-uniqueness), so `ν ≡ 0`, so `e ≡ 0` (homogeneous ODE
from `e₀ = 0`), `δ_Y = Λ₁ + Ue ≡ 0`, `σ_Y ≡ 0`. Surjectivity: given a fixed point `X`,
build `(R, I)` from `ξ := W̃X` (W.2), set `(ν₁, ν₂)`, `e` by (F′), `Λ` by the inverse
transform, `δ_Y := Λ₁ + Ue`, `σ_Y := Λ₂`, `d := Vν₁`, `s := ν₂`. The S9 identities read
backward give (F)+(B−)+(B+); terminal values: `e(t1) = Φ_fwd[ν] = 𝒯X = X`, so
`δ_Y(t1) = Λ₁(t1) + U(t1)X = W̃X + c̄X = W(B_{t1})X` ✓ and `σ_Y(t1) = Λ₂(t1) = 0` ✓ —
the R.1 boundary. ∎

*(This is the operator whose non-recombining-tree discretization is exactly attempt 9's
`I − 𝐓` harness — the SVD experiments of rounds 9–13 are, in hindsight, numerical probes
of `1 ∈ spec(𝒯)`. Nothing here re-litigates those numerics; what is new is the closed
operator form and the norm bound below.)*

---

## 4. Theorem W.3 — the characteristic certificate

### 4.1 Lemma W.3a (the completed-square energy identity; PROVEN)

**Lemma W.3a.** For any (H4)-solution with the `W`-boundary, with
`F(t) := E[R₊(t)² + R₋(t)²]` and `g(u) := G(u) + |w′/w|(u)`:

> `F(t) + E∫_t^{t1}[(I₊ − √G R₊)² + (I₋ + √G R₋)²] du ≤ 2E[ξ²] + ∫_t^{t1} g(u) F(u) du`,

and consequently `F(t) ≤ 2E[ξ²] e^{∫_t^{t1} g}` and

> `E∫₀^{t1} (ν₁² + ν₂²) du ≤ 8 E[ξ²] · E_g`, `E_g := e^{∫₀^{t1} g(u) du}`.

*Proof.* Itô on `R₊²` (true martingale part: integrand `2R₊I₊`, `R ∈ 𝒮²`, `I ∈ ℍ²`, BDG —
Lemma M.0's bookkeeping):

> `d(R₊²) = 2R₊I₊ dB + [I₊² − 2√G R₊I₊ + 2γR₊(R₊−R₋)] dt`,

and the **completed square** `I₊² − 2√G R₊I₊ = (I₊ − √G R₊)² − G R₊²` (S12d) — the step
unavailable in `(Λ₁, Λ₂)` coordinates, where the drift multiplies the *other* component's
integrand. Integrating over `[t, t1]` and taking expectations:

> `E[R₊(t)²] + E∫_t^{t1}(I₊−√GR₊)² = E[ξ²] + E∫_t^{t1}[G R₊² − 2γR₊(R₊−R₋)]`,

and the mirror identity for `R₋` with `(I₋+√GR₋)²` and `+2γR₋(R₊−R₋)`. Summing, the two
`γ`-terms combine to `−2γ(R₊−R₋)²` (S12e), bounded by
`2|γ|(R₊−R₋)² ≤ 4|γ|(R₊²+R₋²) = |w′/w|·(R₊²+R₋²)`; the `G`-terms give `G(R₊²+R₋²)`. This
is the display. Backward Grönwall (F bounded, `g ∈ L¹`) gives
`F(t) ≤ 2E[ξ²]e^{∫_t^{t1}g}`. Substituting back at `t = 0` with the exact integration
`∫₀^{t1} g(u)e^{∫_u^{t1}g}du = E_g − 1` (the round-13 verifiers' tightening, adopted):

> `E∫₀^{t1}[(I₊−√GR₊)² + (I₋+√GR₋)²] ≤ 2E[ξ²] + 2E[ξ²](E_g − 1) = 2E[ξ²]E_g`,
> `E∫₀^{t1} G(R₊²+R₋²) ≤ ∫ gF ≤ 2E[ξ²](E_g − 1)`.

Then `I₊² ≤ 2(I₊−√GR₊)² + 2GR₊²` and likewise for `I₋`:

> `E∫(I₊²+I₋²) ≤ 2·2E[ξ²]E_g + 2·2E[ξ²](E_g−1) ≤ 8E[ξ²]E_g`,

and `ν₁² + ν₂² = ((I₊+I₋)/2)² + ((I₊−I₋)/(2μ))² ≤ (I₊²+I₋²)/2 + (I₊²+I₋²)/(2w) ≤
I₊²+I₋²` (`w ≥ 1`). ∎

### 4.2 Lemma W.3b (the log-ratio lemma: rotation is 2|κ| + O(1), not c_w; PROVEN for κ ≠ 0)

**Lemma W.3b.** `w` is nonincreasing on `[0, t1]`, so `∫₀^{t1}|w′/w| du = ln(w(0)/w(t1))`
exactly, and for `κ ≠ 0`:

> `ln(w(0)/w(t1)) ≤ 2|κ|t1 + C₀`, `C₀ := ln(1 + ab/|κ|) + ln(1 + θb/|κ|)`,

uniformly in `c̄ ≤ 0` and `t1`. Hence `E_g ≤ exp(∫₀^{t1}G du + 2|κ|t1 + C₀)
≤ exp((Ḡ + 2|κ|)t1 + C₀)`.

*Proof.* Monotonicity: `U′ = κU + 2a ≥ 2a > 0` (`U ≤ 0`, `κ ≤ 0`; S15a), so
`ρ′ = −½bU′ < 0` and `φ′ = θρ′ ≤ 0`; `w = ρφ/a` is a product of positive nonincreasing
functions, hence nonincreasing, and `∫|w′/w| = ln w(0) − ln w(t1)` (S15b confirms to
3·10⁻⁴ on the grid). Split `ln(w(0)/w(t1)) = ln(ρ(0)/ρ(t1)) + ln(φ(0)/φ(t1))`. For the
first: `|U(τ)| ≤ e^{|κ|τ}|c̄| + (2a/|κ|)(e^{|κ|τ} − 1)` (variation of constants on
`|U|′ ≤ |κ||U| + 2a`), so
`ρ(0) ≤ 1 + e^{|κ|t1}(ρ(t1) − 1) + (ab/|κ|)e^{|κ|t1} ≤ e^{|κ|t1}[ρ(t1) + ab/|κ|]`,
giving `ln(ρ(0)/ρ(t1)) ≤ |κ|t1 + ln(1 + ab/(|κ|ρ(t1))) ≤ |κ|t1 + ln(1 + ab/|κ|)`
(`ρ(t1) ≥ 1`). For the second:
`φ(0) = a + θ(ρ(0)−1) ≤ e^{|κ|t1}[a + θ(ρ(t1)−1) + θab/|κ|] ≤ e^{|κ|t1}φ(t1)(1 + θb/|κ|)`
(`φ(t1) ≥ a`), giving `ln(φ(0)/φ(t1)) ≤ |κ|t1 + ln(1 + θb/|κ|)`. ∎

*(At `κ = 0` the same computation gives `ln(w(0)/w(t1)) ≤ ln(1+abt1) + ln(1+θbt1)` —
logarithmic in `t1`, even better; not needed since the blow-up class has `κ < 0`
strictly. The numerics (S15b, N1): at the reference family with `|c̄| = 54.4`, the exact
log-ratio is `2|κ|t1` to within 0.3% — the `2|κ|` rate is tight within this bound, not
slack.)*

### 4.3 The certificate

**Theorem W.3 (PROVEN).** Constants `a > 0`, `b > 0`, `θ ≥ 0`, any `t1 > 0`; boundary
weight `W = c̄ + W̃`, `c̄ ≤ 0` arbitrary, `‖W̃‖_∞ = ω`, `W` bounded measurable. If

> **`8 ω² C_e(t1) E_g(t1) < 1`**, `C_e = ½b²e^{2|κ|t1}max(1, θ²t1)` (Lemma M.3c),
> `E_g = exp(∫₀^{t1}G du + ln(w(0)/w(t1))) ≤ exp((Ḡ + 2|κ|)t1 + C₀)`,

then the only (H4)-solution on `[0,t1]` with `e₀ = 0` and the `W`-boundary is zero; via
Theorem R.1, `𝒦₀ = {0}` for the corresponding staged family at any horizon. Equivalently
`‖𝒯‖ ≤ ω(8C_e E_g)^{1/2} < 1` in Proposition W.2′.

*Proof.* `E[ξ²] ≤ ω²E[e(t1)²]` (`|W̃| ≤ ω`); Lemma W.3a gives
`E∫|ν|² ≤ 8ω²E[e(t1)²]E_g`; Lemma M.3c (attempt 13, twice verified — uses only (F′),
`V ≤ 1`, `|e^{−κ(t1−u)}| ≤ e^{|κ|t1}`) gives `E[e(t1)²] ≤ C_e E∫|ν|²`. Composing:
`E∫|ν|² ≤ 8ω²C_eE_g · E∫|ν|² < E∫|ν|²` unless `ν ≡ 0`. Then `e` solves `de = −κe dt`,
`e₀ = 0`, so `e ≡ 0` and `ξ = 0`; the pair `(R₊, R₋)` then solves the pathwise linear ODE
system `dR₊ = γ(R₊−R₋)dt`, `dR₋ = −γ(R₊−R₋)dt` with zero terminal:
`d(R₊−R₋) = 2γ(R₊−R₋)dt` backward from 0 gives `R₊ ≡ R₋`, then `dR₊ = 0` gives
`R₊ ≡ R₋ ≡ 0`, so `Λ ≡ 0`, `δ_Y = Λ₁ + Ue ≡ 0`, `σ_Y ≡ 0`. ∎

**Remark 4.4 (numbers; NUMERICAL, N2–N3).** Reference constants (`a=2, b=4, θ=1`,
`|κ|=3`): `Ḡ = 4`, `C₀ = 2.147`. Rates in the note's `Ξ`-convention (certificate needs
`ln(1/ω) ≳ (Ξ/2)t1`): M.3 as stated `Ξ = 74`; round-13-verifier-tightened `40`;
characteristic closed bound **`Ξ_char = Ḡ + 4|κ| = 16`**; exact numeric (N1: the true
`∫G/t1 ≈ aθ = 2` because `V` is small along the trajectory, and the true log-ratio rate
is `2|κ|`) **`Ξ_exact ≈ 14.01`**. Certified durations at `ω = 0.02`: 0.0737 / 0.136 /
0.095 / **0.261** (= 2507×`δ₀`; the closed bound's 0.095 is prefactor-limited, the exact
`E_g` version is the honest best). Honest converse (N2): the unoptimized prefactor 8
gives a small-`t1` ceiling `ω < 1/8`, worse than M.3's `ω < 0.306`; at `ω = 0.2` M.3
certifies 0.0115 and the characteristic certificate certifies nothing. All four
certificates are valid sufficient conditions; the certified region is their union; the
*frontier* (large-`t1` reach) is set by the exponents, where the characteristic form
strictly dominates. All four fail at the reference beyond-τ\* point (`t1 = 1.57`,
`ω = 16.48`) by 14–54 orders of magnitude (N2), as Proposition M.5's logic requires.

---

## 5. Sharpness, the ½-cap, and the three appearances unified

### 5.1 Theorem W.4 (the crossing cost is exact, and it is a solution; PROVEN)

**Theorem W.4.** Let `√G(·)` be bounded measurable deterministic and consider the single
characteristic model equation on `[0, t1]` (the `γ ≡ 0` normal form of one Riemann
invariant): `dY = Z(dB − √G dt)`, `Y(t1) = ξ ∈ L²(ℱ_{t1})`. Then:

(i) `Y(t) = E_t[ℰ^t ξ]` with `ℰ^t := exp(∫_t^{t1}√G dB − ½∫_t^{t1}G du)`, and the
solution map `ξ ↦ Y(0)` has `L²(P)`-operator norm **exactly**
`‖ℰ⁰‖_{L²} = e^{½∫₀^{t1}G du}`, attained at `ξ = ℰ⁰/‖ℰ⁰‖`.

(ii) Consequently any estimate of the form `E[Y(0)²] ≤ C·E[ξ²]` valid for all terminal
data must have `C ≥ e^{∫₀^{t1}G}`: the factor `E_g`'s `e^{∫G}`-part in Theorem W.3 is not
improvable within `L²`-bounds on the backward characteristic map.

(iii) The extremizer `ℰ(∫√G dB)` is the characteristic exponential — the object that, in
the adjoint stage-2 coordinates, *is* the comparison flow attempt 11 Proposition E.1′
proved unbounded: by S14, the flow `dq₁ = c₁q₂ dB`, `dq₂ = c₂q₁ dB` diagonalizes exactly
as `y± := √c₂ q₁ ± √c₁ q₂` with
`dy± = ±√(c₁c₂)·y± dB + [(√c₂)′q₁ ± (√c₁)′q₂] dt` — two exponential-martingale
characteristics `ℰ(±∫√(c₁c₂)dB)` up to the bounded weight rotation, with `c₁c₂ = G`
identically under the involution dictionary (S16). The hyperbolic wall is a genuine
solution component with `L²`-norm `e^{½∫G}`, not an artifact of any estimate.

*Proof.* (i) Girsanov as in W.2: `Y` is a `Q⁻`-martingale, `Y(t) = E^{Q⁻}_t[ξ] =
E_t[ℰ^t ξ]` (Bayes; `ℱ₀` trivial at `t = 0`). The map `ξ ↦ E[ℰ⁰ξ]` is a rank-one-composed
multiplication functional whose norm is `‖ℰ⁰‖_{L²}` by Cauchy–Schwarz with equality at
`ξ ∝ ℰ⁰`; `E[(ℰ⁰)²] = e^{∫G}·E[ℰ(2∫√G dB)] = e^{∫G}` (deterministic `G`). (ii) is (i)
squared. (iii) is S14 + S16; E.1′'s conclusion (`sup|q|` unbounded in `L^∞`, all moments
finite) is re-read through the explicit `y±`: the `+`-characteristic
`ℰ(+∫√(c₁c₂)dB)` has `L²`-norm `e^{½∫c₁c₂}` and `L^∞`-norm `∞` — one line, where E.1′
needed the support theorem for the pathwise statement. ∎

### 5.2 Corollary W.5 (the ½-cap; part (i) PROVEN, part (ii) PROVEN-modulo)

**(i)** The characteristic certificate's rate satisfies `Ξ_char = Ḡ + 4|κ| > 4|κ|`, so
its frontier fraction obeys

> **`2|κ|/Ξ_char = 2|κ|/(Ḡ + 4|κ|) < ½` for every admissible family**,

approaching ½ only as `Ḡ/|κ| → 0`. Reference: 0.375 closed / 0.428 exact (N3).

**(ii)** (Inheriting Proposition M.5(ii)'s modulo-status verbatim — attempt 7 Theorem
5.2's Step-3 constants.) For a staged family blowing up by duration `L`, `ω ≳ e^{−|κ|L}`,
while Theorem W.3 needs `ω ≲ e^{−(Ξ_char/2)t1}`; since `Ξ_char/2 = Ḡ/2 + 2|κ| > |κ|`, the
certificate never reaches the blow-up horizon — capped at the fraction in (i).

**Remark W.5′ (what this relocates).** Decompose `Ξ_char = Ḡ + 2|κ| + 2|κ|`: the
hyperbolic term `Ḡ` is now at its sharp value (W.4) *and is not the binding term* at the
reference family (`Ḡ = 4` against `4|κ| = 12`; exact: `∫G/t1 ≈ 2` against 12). The two
`|κ|`-costs are (a) the forward flow's `e^{2|κ|t1}` (Lemma M.3c: the variation-of-constants
kernel of (F′), squared) and (b) the weight rotation's `e^{2|κ|t1}` (Lemma W.3b, tight at
large `|c̄|` by S15b/N1). The round therefore **retires the hyperbolic coupling as the
binding obstruction on the divisible branch**: what stands between the certificate and
the blow-up horizon is no longer the wave-type growth that three rounds fought, but the
`|κ|`-round-trip — the compounding of the forward flow against the backward tilts. A
Grönwall-free treatment of *that* pair (e.g. an exact forward-backward cancellation in the
`𝒯`-composition, which the operator form of W.2′ now makes a concrete, well-posed
question) is the precisely-stated residue (§7.3).

### 5.3 The three appearances unified (PROVEN algebra + structural reading)

The invariant `G = ᾱ[ᾱV + θ̄(1−V)]` (`→ θ̄ᾱ` as `V → 0`) appears three times; the
diagonalization identifies what each appearance *is*:

| round | object | driver | off-diag. product | modes | characteristics |
|---|---|---|---|---|---|
| a7 Thm 4.1 | `(V,P)` linearization | `∂_x` (symbol `ijk`) | `−θ̄ᾱj²k² ≤ 0` | **rotate** (damped wave; a7's own complex eigenvalues, the §3.3 standing oscillation) | translations `x ± √(θ̄ᾱ)τ` |
| a11 Thm E.1 | adjoint stage-2 flow | `dB` (`(dB)² = +dt`) | `c₁c₂ = G ≥ 0` | **grow** at `±√G` | `ℰ(±∫√(c₁c₂)dB)` (S14) |
| a13 Thm M.6 | primal Λ-coupling | `dB` | `m₁₂m₂₁ = G ≥ 0` | grow at `±√G` | tilted measures `Q^∓` (W.1) |

One invariant, two quadratic forms of the driver: `∂_x` squares to `−k²` (rotation — a
hyperbolic *PDE* has oscillating Fourier modes and real characteristic *speeds*), `dB`
squares to `+dt` (growth — the Itô "wave" propagates in measure space, its characteristics
are exponential tilts, and d'Alembert's two traveling waves become two exponential
martingales). This refines, without contradicting, the three-appearances framing: it
explains structurally why attempt 7's linear modes stay bounded (its blow-up needs the
diagonal damping asymmetry `κ`, per its own Theorem 4.1(ii)) while E.1's flow and M.6's
coupling grow outright — and why no coordinate change can turn the Itô appearances into
rotations (round-13 verifier #2's same-sign invariance argument, now with the mechanism
visible: there is no `i` in `dB·dB = dt`).

---

## 6. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a14_symbolic.py` | S11 concrete coupling = hyperbolic normal form (`m₁₂ = −√(Gw)`, `m₂₁ = −√(G/w)`, `G` = M.3b's invariant); S12 Riemann drift identities + completed square + summed γ-form; S13 balanced-norm identity; S14 adjoint-flow diagonalization; S15 sign/monotonicity + numeric grid for the log-ratio lemma (3 values of `c̄`, `t1 = 1.57`); S16 `c₁c₂ = G` | `a14_symbolic_out.txt` (ALL CHECKS PASSED) |
| `a14_certificate.py` | N1 exact rate accounting (`∫G`, `ln(w0/w1)`, per-`t1` rate ≈ 14.01–14.04); N2 four-certificate comparison (certified `t1` at `ω ∈ {0.02, 0.2}`; all four fail at the beyond-τ\* reference point); N3 frontier fractions (0.0811 / 0.1500 / 0.3750 / 0.4283, cap < ½); N4 Girsanov-representation validation (Cameron–Martin closed form vs 201-node Gauss–Hermite quadrature: 3·10⁻¹⁶; vs MC 2·10⁵ paths: 3·10⁻³; density second moment to 2·10⁻¹⁵) | `a14_certificate_out.txt` |

Honest notes. All numbers quoted in this note were produced by direct foreground runs of
the two committed scripts and appear verbatim in the committed output files; no background
jobs, no interactive-only numbers. The N4 validation exercises the representation on the
solvable constant-`G` model equation, not on the full `γ`-coupled pair (whose validation
is the symbolic S12 plus the standard Pardoux–Peng well-posedness); a tree-level
cross-check of `𝒯` against attempt 9's operator was scoped and not run this round (the
operator identity is established by construction — W.2′'s `𝒯` is the continuum object the
a9 harness discretizes — but an explicit numerical diff would still be a worthwhile
verifier exercise). The `0.428` "exact" frontier fraction is measured at `t1 = 3` for the
reference `c̄`; it is a property of this family's trajectory, not a theorem (the theorem
is the closed bound 0.375 and the universal `< ½`).

---

## 7. Consequences for OP-A, and honest self-assessment

### 7.1 Status

> Beyond τ\*, for the staged family, the open region is unchanged in kind — attempt 12's
> two subsectors (spectrally heavy / boundary-divisible) — but the *method landscape* on
> the divisible branch is now exactly calibrated: the hyperbolic coupling that blocked
> three rounds is **solved, not bounded** (Riemann invariants → opposite Girsanov tilts;
> the balanced norm of M.3a was already the right norm, and the completed square along
> characteristics extracts the coupling's exact `L²`-cost `e^{∫G}`, attained by the
> characteristic martingale = E.1′'s unbounded flow). The resulting certificate reaches
> the fraction `2|κ|/(Ḡ+4|κ|)` (< ½ always; 0.375–0.428 at the reference family) of the
> blow-up horizon — 4.6× attempt 13's as-stated frontier, 2.5× its verifier-tightened
> one — and the kernel question itself is reduced to the explicit fixed-point equation
> `X = 𝒯X` of Proposition W.2′. What now separates the certificate from the blow-up
> horizon is provably *not* the hyperbolic block (sharp, and sub-dominant at the
> reference constants) but the two `|κ|`-costs: the forward flow and the weight rotation.
> **OP-A remains open**; no multiplicity is constructed, no non-existence proof beyond the
> certificate's reach is obtained.

### 7.2 What moved

- **New (the round's core):** Theorem W.1 — the exact Riemann-invariant diagonalization
  of the recurring hyperbolic block: the coupling is a pair of opposite Girsanov tilts;
  the residual coupling is one bounded scalar (the weight rotation). The task's step-2
  program executed exactly, variable coefficients included.
- **New:** Theorem W.2 / Proposition W.2′ — the characteristic (stochastic d'Alembert)
  solution of the backward half, and the kernel question as an explicit fixed-point
  equation for one operator on one random variable — the most concrete form of the
  beyond-τ\* question to date, and the identification of the a9–a13 SVD harness as its
  discretization.
- **New:** Theorem W.3 — the characteristic certificate: prefactor-8, rate
  `Ξ_char = Ḡ + 4|κ|` (16 vs 74/40 at reference), frontier fraction 0.375/0.428 vs
  0.081/0.150; the `c_w`-rate collapses to `2|κ| + O(1)` via the exact log-ratio
  (Lemma W.3b).
- **New:** Theorem W.4 + Corollary W.5 — sharpness (`e^{∫G}` = squared operator norm of
  the characteristic map, attained at the characteristic martingale — E.1′'s object) and
  the universal ½-cap; the hyperbolic coupling is retired as the binding obstruction and
  the wall is relocated to the `|κ|`-round-trip, stated as a concrete open problem.
- **New (structural):** §5.3's unification — one invariant `G`, two quadratic forms of
  the driver (`∂_x` → rotation, `dB` → growth); why attempt 7's modes stay bounded while
  the Itô appearances grow; why no coordinate change can make the Itô coupling elliptic.
- **Unchanged:** both H.7 subsectors OPEN; the equilibrium-realisation gap (attempt 8
  §5.5); `(Q3)`; attempt 2 §4.4's borderline sliver; the Markov-throughout blow-up
  families (outside R.1's scope, hence outside everything here); OP-B.

### 7.3 The handover (precisely-stated residue)

1. **The `|κ|`-round-trip.** `𝒯 = Φ_fwd ∘ ℐ_char ∘ (W̃·)` pays `e^{|κ|t1}` in `Φ_fwd`
   (the forward kernel) and `e^{|κ|t1}` in the rotation of `w` — but these are *the same
   frozen Riccati flow's* growth, entering once forward and once backward. Whether the
   composition cancels part of it (the norms multiply; the operators might not attain
   their norms on the same elements — the extremizer of `ℐ_char` is `ℰ(∫√GdB)`-shaped,
   while `Φ_fwd`'s norm is attained on integrands concentrated where `e^{−κ(t1−u)}` is
   largest) is now a well-posed, purely quantitative question about one explicit operator.
   Any improvement there raises the ½-cap.
2. **The fixed-point equation as a numerical object.** `X = 𝒯X` with `ℐ_char` given by
   tilted martingale representations is directly discretizable by quadrature/MC in ways
   different in kind from the a9 tree (e.g. Wiener-chaos Galerkin per H.7's grading);
   a spectral estimate of `𝒯` at the reference family beyond τ\* by such an independent
   discretization would be the sharpest numerical probe of branch (i) yet.
3. **The heavy branch** remains untouched by this round entirely, as it was by round 13.

### 7.4 Honest self-assessment

**What I am confident in.** W.1 is short algebra, machine-checked at both the normal-form
level (S12) and the concrete-coefficient level (S11), with the balanced-norm identity
(S13) as a consistency lock to twice-verified round-13 material. W.3's proof reuses the
round-13 chain (M.0, M.3c, S9) at exactly the points where two adversarial passes
confirmed it, and its new steps (completed square, exact Grönwall integration, log-ratio)
are each elementary and separately checked (S12d/e, S15). W.4(i–ii) is a two-line
computation. The certificate numbers are direct arithmetic on the committed formulas
(N2–N3), cross-checked against attempt 13's own N4 values where they overlap (the M.3
column reproduces 0.0737/0.0115 and log₁₀ = 54.1 exactly).

**Where a verifier should push hardest.**
1. **W.1's sign conventions.** The assignments `m₁₂ = −√(Gw)`, `m₂₁ = −√(G/w)` use
   `m₁₂, m₂₁ < 0` (true here: `a > 0`, `θ ≥ 0`, `c̄ ≤ 0`); re-derive S12a–b by hand and
   check the `γ`-term's sign in both equations (the antisymmetry is what makes the summed
   γ-form a perfect square, S12e — a sign slip there would silently break Lemma W.3a).
2. **W.2's integrability bookkeeping** for the `Q^∓`-martingale property (the localized
   argument with the density's moments), and whether Pardoux–Peng's class matches the
   `(𝒮²)²×(ℍ²)²` claim for this 2-d system (it does — bounded coefficients — but confirm
   no dimension-specific subtlety).
3. **Lemma W.3a's chain**: the exact-integration step (adopted from the round-13
   verifiers), the `I² ≤ 2(I∓√GR)² + 2GR²` split, and the final `|ν|² ≤ I₊²+I₋²`
   inequality (uses `w ≥ 1` — where exactly). Prediction: prefactor 8 is not optimal
   (a sharper split should give ~4–6); the rate is.
4. **Lemma W.3b's two log-ratio bounds** — re-derive; check the `κ = 0` remark; check
   `C₀`'s `c̄`-uniformity claim (`ρ(t1) ≥ 1` is where `c̄ ≤ 0` enters).
5. **W.4(iii)'s identification** of the extremizer with E.1′'s flow: S14 is exact, but the
   "up to bounded rotation" clause deserves an independent hand-check (the rotation is
   `(√c₂)′q₁ ± (√c₁)′q₂`, bounded by the same `c_w`-type constants — confirm).
6. **Scope discipline**: the note must nowhere claim the certificate reaches any actual
   beyond-τ\* family (it cannot — W.5), nor anything for Markov-throughout families, nor
   that the ½-cap applies to methods outside the certificate family of §4 (it is a cap on
   *this* certificate's fraction, plus W.4's sharpness for the hyperbolic factor only —
   the `|κ|`-costs carry no sharpness theorem, which is exactly why §7.3(1) is open).
7. **Literature guard.** The Girsanov representation of scalar linear BSDEs is classical
   (El Karoui–Peng–Quenez 1997; also Liang–Lionnet–Qian arXiv:1011.3228 for a nonlinear
   variant); a WebSearch this round for Riemann-invariant diagonalization of coupled
   FBSDE/BSDE systems into *opposite* Girsanov tilts found nothing (closest: Riemann
   invariants for deterministic hyperbolic balance laws; Girsanov for scalar BSDEs). If a
   verifier finds prior art for the two-opposite-tilts diagonalization, W.1/W.2's labels
   gain a citation; the certificate and sharpness content are unaffected.

**The one place I would bet against myself.** The constant chain in Lemma W.3a's second
half (the passage from the completed-square identity to `E∫(I₊²+I₋²) ≤ 8E[ξ²]E_g`) — an
error there would change the prefactor 8 (and the small-`t1` `ω`-ceiling), not the rate
`Ξ_char`, which is pinned independently by the Grönwall integrand `g = G + |w′/w|` and
verified numerically (N1's per-`t1` rate 14.01 ≈ `aθ + 4|κ|` exactly as the formula
predicts). A rate-level error would have to survive S12's identities, N1's measured
rates, and the certificate's cross-checks against attempt 13's committed numbers — I
consider that effectively excluded.

**What is numerical only.** §6 in its entirety; the 0.428 exact-numeric fraction; N4's
validation. No theorem rests on numerics.

---

## 8. Verification checklist for the adversarial pass

1. Re-run both scripts (foreground, ~40s + ~5s); confirm bit-for-bit reproduction.
   Re-derive S12a/b and S12e by hand (short; the round's load-bearing algebra).
2. Attack Lemma W.3a per §7.4 item 3; attempt to tighten the prefactor 8 and confirm the
   rate is unchanged.
3. Attack Lemma W.3b per §7.4 item 4; verify S15b's grid claim independently (the
   log-ratio = `2|κ|t1` + 0.3% at `|c̄| = 54.4`).
4. Check Theorem W.2's measure-change bookkeeping (§7.4 item 2), and that Proposition
   W.2′'s bijection argument correctly re-assembles the R.1 boundary (the
   `W̃X + c̄X = WX` step).
5. Re-derive W.4(i)'s operator-norm computation and check the claim that `E[ℰ(2∫√GdB)] = 1`
   is where deterministic `G` is used.
6. Probe W.5: is the ½-cap really universal over the admissible class (any `a, b, θ, c̄`
   with the standing signs), or does some degenerate corner (e.g. `θ → 0` with `κ → 0`)
   evade it? (Prediction: `θ → 0` makes `|κ| → 0` and the fraction `2|κ|/(Ḡ+4|κ|) → 0`,
   not ½ — the cap holds; but the blow-up class itself needs `θ ∈ (0,b)`, so check the
   fraction's supremum over that class.)
7. The identification of the a9 harness as a discretization of `𝒯` (W.2′ remark): make it
   exact — diff the tree operator against a direct discretization of
   `Φ_fwd ∘ ℐ_char ∘ (W̃·)` at small `n` (this round did not; §6's honest note).
8. Literature guard per §7.4 item 7.

---

## Citations (checked against primary sources as noted)

- Attempts 1–13 of this thread and their verifications, as cited inline. Load-bearing
  imports, all previously adversarially verified: attempt 7 Lemma 5.1 / Theorem 4.1
  (the staged family; the mode matrices `M_j` quoted in §5.3); attempt 8 Definition 1.1 /
  (H4); attempt 9 Theorem R.1 (the reduction); attempt 11 Theorem E.1 / Lemma E.0 /
  Proposition E.1′ (the adjoint flow and its unboundedness); attempt 13 §1.1/M.0
  (setup, integrability), S9 (the verification identities and `M`-matrix), Lemma M.3b
  (the `G`-invariant), Lemma M.3c (`C_e`), Lemma M.3a's `c_w` (used only as the bound on
  `|γ|`), Proposition M.5(ii) (whose modulo-status Corollary W.5(ii) inherits verbatim).
- É. Pardoux, S. Peng, *Adapted solution of a backward stochastic differential equation*,
  Systems & Control Letters 14 (1990) 55–61 — cited-standard for well-posedness of the
  linear system in Theorem W.2 (textbook-classical; the estimate actually used downstream
  is re-proved self-contained in Lemma W.3a, so no conclusion rests on the citation).
- N. El Karoui, S. Peng, M.-C. Quenez, *Backward stochastic differential equations in
  finance*, Mathematical Finance 7(1) (1997) 1–71 — cited-standard for the Girsanov/
  linear-BSDE representation used in Theorem W.2/W.4 (same status: the specific facts are
  re-proved inline).
- G. Liang, A. Lionnet, Z. Qian, *On Girsanov's transform for backward stochastic
  differential equations*, arXiv:1011.3228 — found by this round's literature search
  (WebSearch, arXiv listing confirmed); a nonlinear Cameron–Martin/Girsanov line for
  BSDEs, cited as the nearest located prior art for measure-change methods on BSDEs; it
  does not contain the two-opposite-tilts diagonalization (checklist item 8 asks the
  verifier to double-check this reading).
