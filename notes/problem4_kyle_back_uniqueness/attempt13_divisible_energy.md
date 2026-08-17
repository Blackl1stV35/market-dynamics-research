# Problem 4, Attempt 13 — energy methods on the boundary-divisible branch: the Peng–Wu pairing, the size/oscillation split, and the hyperbolic Grönwall frontier

**Date:** 2026-08-17. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in attempts 1–12.
Code (all new this round, in `research/problem4_kyle_back/`): `a13_symbolic.py` (sympy
machine checks S7–S10: the pairing drift identity, the V₀-heat-weighted change of variables
and its pairing, the terminal-matched verification objects and the specialised M-matrix with
its hyperbolicity sign, the frozen-field closed form → `a13_symbolic_out.txt`);
`a13_oscillation_test.py` (the general-boundary-weight tree operator built on attempt 9's
adversarially-verified machinery; experiments N0–N4 → `a13_oscillation_test_out.txt`).

**Task, as set for this round.** Attempt 12's Theorem H.7 (twice adversarially CONFIRMED)
splits every hypothetical beyond-τ\* kernel element of the staged family into **spectrally
heavy** or **boundary-divisible**, and its Theorem H.9 proves the multiplication/chaos-degree
mechanism — the engine of Theorems C, E.4 and H.7 itself — is *exhausted* on the divisible
branch: after the division `e(t1) = V₀(B_{t1})·X̃` the residual boundary weight
`−(2/b)(1−V₀)` is entire, and there is no pole left to force anything. Attempt 12's own
handover (§9.3): the divisible branch is now a *dynamics* question with a *regular* boundary
weight, "plausibly amenable to energy methods that the singular weight blocked, e.g. a
weighted version of attempt 2's Theorem A machinery on stage 1." This round attacks the
branch with exactly that: attempt 2's Theorem A energy technique (forward-variable
elimination + Pardoux–Peng-type energy estimate), genuinely adapted — via a pairing
functional and V₀-dependent weights — to the R.1 feedback boundary.

---

## 0. Summary of results

**Verdict in one paragraph.** The boundary-divisible branch is **not closed**; what the
round delivers is a precise, quantitative account of exactly what energy methods can and
cannot do on it, with three genuinely new positive results and one precisely-located
obstruction. (1) The R.1 feedback boundary `δ_Y(t1) = U_F(B_{t1})e(t1)` satisfies the
classical Peng–Wu *terminal monotonicity* sign — `U_F ≤ −c₀ < 0` makes the terminal
quadratic form strictly dissipative for the natural pairing `𝔼[e·δ_Y]` — so the same weight
whose *poles* powered rounds 10–12 has a *sign* that helps, not hurts, the energy mechanism
(Theorem M.1); what fails is the *bulk* half of the Peng–Wu monotonicity, and only through
the terms carrying `θ̄` (the same coupling that drives the blow-up). (2) The difficulty of
the boundary weight splits exactly into **size vs. oscillation**: for a *constant* weight
`c ≤ 0` of **any** magnitude, the stage-1 kernel is trivial at **every** duration (Theorem
M.2, with adjoint mirror M.2\*) — so the divisible branch's residual difficulty is purely
the *oscillation* of `U_F`, not its `1/v₀`-size. (3) A weighted energy certificate closes
the **full** stage-1 kernel (not only the divisible branch) under an explicit smallness of
the oscillation `ω` (Theorem M.3); the key structural fact making its constants usable is
that the balanced coupling constant `|m₁₂m₂₁| = a[aV + θ(1−V)] ≤ a·max(a,θ)` is **uniformly
bounded — independent of the duration and of the weight's size** (Lemma M.3b: the same
`V·|U| ≤ 2/b` cancellation as attempt 7's normalised coordinates, and *literally the same
product* as attempt 11 Theorem E.1's `c₁c₂`). This certificate is mean-uniform and reaches
durations ~700× beyond attempt 8's family-uniform `δ₀` at small oscillation, for arbitrary
bounded measurable weights (no PDE theory needed). (4) The obstruction: the certificate's
exponential rate `Ξ = 2(4a·max(a,θ) + 2|κ| + ab + bθ) + 2|κ|` exceeds the blow-up
construction's own rate budget `|κ|` by a fixed factor, so the energy frontier reaches only
the explicit fraction `2|κ|/Ξ` (≈ 8% at the reference constants) of any staged family's own
blow-up horizon — never past it (Proposition M.5, modulo attempt 7's Step-3 constants). The
reason is proved, not guessed: the Λ-coupling matrix of the verification argument is
**hyperbolic** (`m₁₂m₂₁ ≥ 0`), forced by the same no-bluffing/θ̄-signs that force attempt 11
Theorem E.1's hyperbolicity — the third independent appearance of the `ᾱθ̄`-hyperbolic
product in this thread — so every Grönwall-type closure must pay its exponential (Theorem
M.6 + §5.3). **OP-A remains open.**

Item by item:

1. **(Theorem M.1 — the pairing identity; PROVEN, machine-checked S7.)** For every
   (H4)-solution of the stage-1 system with the R.1 feedback boundary,
   > `𝔼[|U_F(B_{t1})| e(t1)²] + 2a‖e‖² + ½b‖d‖² = 𝔼∫₀^{t1} (a e s + κ e δ_Y + ½θb s δ_Y) dt`,
   an exact Peng–Wu-type monotonicity identity in which the boundary weight enters with the
   **dissipative** sign (`U_F ≤ −c₀ < 0`, `c₀ = (2/b)(1/(v₀(1+η)) − 1)`). The R.1 boundary
   satisfies the terminal half of the classical Peng–Wu monotonicity condition ([PW],
   mirrored convention); the bulk half fails exactly through the `θ̄`-carrying cross terms
   (§2.3). At `θ = 0` the identity alone closes at explicitly bounded horizons — consistent
   with attempt 7 Theorem 4.1(iv)'s "no blow-up at `θ̄ = 0`".

2. **(Proposition M.4 — the V₀-heat-weighted problem; PROVEN, machine-checked S8.)** The
   task's question "does the entire residual weight `−(2/b)(1−V₀)` enter as data into a
   weighted version of attempt 2's energy functional?" has an exact affirmative answer:
   weighting the forward variable by the heat extension `v(t,x) := 𝔼[V₀(B_{t1})|B_t = x]`
   (a positive bounded martingale weight) turns the boundary condition into
   `δ_Y(t1) = g'(B_{t1})·ê(t1)` with `ê := e/v`, `ê(t1) = X̃` (the divided variable itself)
   and `g' = −(2/b)(1−V₀)` **exactly** — Theorem H.9's entire residual weight, of size
   `≈ 2/b` with `v₀η`-small oscillation. The full transformed two-point problem is written
   out (§2.4), and the weighted pairing identity is exact (S8). The honest finding: the
   weighting exchanges the large boundary weight for a `v₀`-degenerate bulk dissipation
   (the `ê`-dissipation carries a factor `v`), and the O(1) boundary coupling against the
   `v₀`-small bulk dissipation blocks closure at the same place in a different coordinate —
   quantified in §2.4. The V₀-weighting is the right *language* for the divisible branch
   but not, by itself, a mechanism.

3. **(Theorem M.2 + M.2\* — constant weight, any size, all horizons; PROVEN.)** For the
   stage-1 problem with boundary `δ_Y(t1) = c·e(t1)`, `σ_Y(t1) = 0` and **any constant
   c ≤ 0 — arbitrarily large in magnitude** — the kernel is trivial at **every** duration
   `t1`, and likewise the `𝒜₄`-adjoint kernel (boundary `p(t1) = −c·q₁(t1)`). Mechanism: the
   frozen Riccati flow from terminal data `c ≤ 0` keeps `U ≤ 0`, `ρ ≥ 1` globally (S10), so
   a terminal-matched admissible field exists at every duration; attempt 8's verification
   computation (specialised and re-proved self-contained here, S9) and attempt 11's Theorem
   E.3 pattern finish the two sides. Consequence: **the size of the boundary weight — the
   `1/v₀` largeness that is the entire difficulty for the multiplication mechanism (the
   poles of `1/V₀`) — is *invisible* to the energy/field mechanism; conversely the
   *oscillation* — which is what makes `U_F` non-polynomial and powers rounds 10–12 — is
   the only thing the energy mechanism cannot digest.** The two mechanisms have exactly
   complementary blind spots along the constant/oscillating axis (§3.3).

4. **(Theorem M.3 — oscillation-smallness rigidity with mean-uniform constants; PROVEN.)**
   For any bounded measurable boundary weight `W(x) = c̄ + W̃(x)` with `c̄ ≤ 0` (any size)
   and `‖W̃‖_∞ = ω`, the full stage-1 kernel (and hence, for R.1-form problems, `𝒦₀`
   entirely) is trivial whenever
   > `(4/3) ω² C_e(t1) e^{2(4G + c_w)t1} < 1`,  `G := a·max(a,θ)`, `c_w := 2|κ| + ab + bθ`,
   > `C_e(t1) := ½b² e^{2|κ|t1} max(1, θ²t1)`,
   with every constant **independent of `c̄`**. The proof is attempt 2's Theorem A energy
   estimate transplanted to the verification objects `Λ = (δ_Y − U^{c̄}e, σ_Y)` of the
   constant-weight field, with a *balanced weighted norm* `Λ₁² + w(t)Λ₂²`,
   `w = |m₁₂|/|m₂₁|`, whose coupling constant is the uniformly bounded
   `G(t) = |m₁₂m₂₁| = a[aV + θ(1−V)]` (Lemma M.3b) — the plain unweighted Grönwall gives a
   *double*-exponential-in-`t1`, mean-dependent constant instead (N4a: log₁₀ ≈ 2·10⁸ at the
   reference family) and is recorded as the honest comparison. Coverage: at `ω = 0.02` the
   certificate reaches `t1 ≈ 0.074` — ~700× the family-uniform `δ₀(Θ=2,L₁=4) = 1.04·10⁻⁴`
   — for **arbitrary** `c̄ ≤ 0` and arbitrary measurable oscillation profile (no
   Markov/PDE regularity of the weight needed anywhere).

5. **(Proposition M.5 + Theorem M.6 — the frontier, and why it is where it is; PROVEN /
   PROVEN-modulo.)** M.3's condition *provably* never reaches the blow-up horizon of any
   staged family in attempt 7 Theorem 5.2's proven window: blow-up by duration `L` forces
   `ω ≳ e^{−|κ|L}` (the relative perturbation must climb from `η` to O(1) at rate `≤ |κ|`;
   modulo Theorem 5.2's own Step-3 bootstrap constants), while M.3 needs
   `ω ≲ e^{−Ξt1/2}` with `Ξ > 2|κ|` — so the energy frontier is the fraction `2|κ|/Ξ` of
   the blow-up horizon (≈ 0.081 at the reference constants; N4b). The gap is structural,
   not bookkeeping: the Λ-coupling matrix is `[[0, m₁₂],[m₂₁, 0]]` with
   `m₁₂m₂₁ = (a/ρ)(a + ½bθ|U|) ≥ 0` — **hyperbolic**, forced by the same three signs
   (`ᾱ ≥ 0`, `θ̄ > 0`, `ρ ≥ 1`) as attempt 11 Theorem E.1, and numerically equal to E.1's
   `c₁c₂` (they are involution-images of the same object); the hyperbolic growth is *real*
   (E.1′ proved the comparison flow genuinely unbounded), so no norm can be contractive
   along it and every energy estimate must pay `e^{√(m₁₂m₂₁)·…}`-type factors. The
   precisely-identified missing structural fact (task item 4): an estimate for the
   skew-hyperbolic Λ-system that does not Grönwall against `G` — equivalently, an elliptic
   (rotational) replacement for a coupling this sign structure makes hyperbolic, or a
   chaos-graded energy inequality with genuinely level-dependent gain (§5.4 records why
   naive grading gives none).

6. **(Numerics — NUMERICAL; N0–N4.)** The general-weight tree operator reproduces attempt
   9's operator to the last bit at `W = U_F` (N0: `max|ΔM| = 0.0`). (N1) Constant weights
   of size `−0.5` to `−500`: σ_min decays smoothly in `L` with **no dip anywhere** and
   scales like `1/|c̄|` (pure conditioning, no structural degeneracy) — Theorem M.2's
   discrete shadow at sizes far beyond the reference family's. (N2) Fixed mean `−49.5`,
   oscillation swept 0 → 16.48: the L\*-dip **switches on with the oscillation** (σ_min at
   `L = 1.57`, `n = 8`: `4.9·10⁻⁵ → 4.6·10⁻⁵ → 3.8·10⁻⁵ → 6.7·10⁻⁷` for
   `ω = 0, 1, 4, 16.48`), and the pure-first-harmonic profile at the reference `ω`
   reproduces (indeed slightly deepens) the exact-`U_F` dip. (N3) Fixed `ω = 4`, mean swept
   `−5 → −500`: no dip at any mean; σ_min again `∝ 1/|c̄|`. Together: **the entire
   L\*-degeneracy is an oscillation phenomenon; the size of the weight contributes exactly
   nothing to it** — the numerical form of items 3–4. (N4) The M.3 arithmetic: plain vs
   weighted conditions (log₁₀ LHS `2.09·10⁸` vs `54.1` at the reference family — both fail
   there, as M.5 predicts), and the certified-`t1` table.

7. **(Literature — checked.)** The pairing functional and sign conventions are classical
   continuation-method material: Peng–Wu [PW] (SIAM J. Control Optim. 37(3), 1999,
   825–843; monotonicity assumptions as restated in arXiv:1310.6846 (H3.4), fetched
   directly this round: dissipative generator bracket + opposite-sign monotone terminal
   function `⟨Φ(x)−Φ(x̄), G(x−x̄)⟩ ≥ μ|Gx̂|²`). What this round adds relative to [PW] is not
   the pairing but the analysis of *which half fails here and by how much*: the R.1
   boundary satisfies the terminal half (mirrored sign) for free, the bulk half fails only
   through `θ̄`, and the quantitative frontier of the resulting perturbative closure is
   hyperbolicity-limited. No off-the-shelf FBSDE uniqueness theorem covers the feedback
   boundary with an oscillating random terminal weight (the continuation method needs the
   bulk monotonicity this system lacks; contraction needs small time).

**Nothing in attempts 1–12 or their verifications is refuted.** Theorems M.2/M.3 strictly
extend the thread's rigidity territory (mean-uniform, beyond-`δ₀` durations, arbitrary
measurable weights); M.5/M.6 close off the natural energy-method program on the divisible
branch in its Grönwall-type form, exactly parallel to how H.9 closed the multiplication
program. **OP-A remains open** — §7 for the precise account.

---

## 1. Setup

### 1.1 The stage-1 boundary problem

Standing objects as in attempts 7–12. At the `N = 2` symmetric freeze, stage 1 of the
staged family (attempt 7 Lemma 5.1) has deterministic constant coefficients
`ᾱ ≡ a ∈ [0,Θ]`, `β ≡ b ∈ (0, L₁]`, `θ̄ ≡ θ`, `κ := θ(θ−b)`, on `[0, t1]`:

> **(F)** `de = ½b d dB − (κe + ½θb s) dt`, `e₀ = 0`
> **(B−)** `dδ_Y = −a(s − 2e) dt + d dB`
> **(B+)** `dσ_Y = −a d dt + s dB`,

with the **R.1 feedback boundary** (attempt 9, CONFIRMED; attempt 12 §1)

> `δ_Y(t1) = U_F(B_{t1})·e(t1)`, `σ_Y(t1) = 0`,
> `U_F(x) = −(2/b)(1/V₀(x) − 1)`, `V₀(x) = v₀(1 + η cos kx)`, `0 < η < 1`.

Class: (H4) (attempt 8 §1.1) — `d, s ∈ ℍ²(0,t1)`, `e ∈ 𝒮²`, `δ_Y, σ_Y` continuous adapted.
`𝒦₀^{(1)}` denotes the solutions with `e₀ = 0`; by Theorem R.1, `𝒦₀^{(1)}` is in bijection
with the full kernel `𝒦₀` of the staged family on `[0,T]`, `T = t1 + τ₂`.

**The generalised weight class.** Most results below hold for an arbitrary boundary weight:
`W : ℝ → ℝ` bounded measurable, decomposed as `W = c̄ + W̃` with `c̄ ≤ 0` a constant and
`‖W̃‖_∞ =: ω` (for `U_F`: taking `c̄` = the midpoint of `U_F`'s range gives
`c̄ = −(2/b)(1/(v₀(1−η²)) − 1) ≤ 0` and `ω = 2η/(b v₀(1−η²))`; reference family
`(v₀, η, b) = (10⁻², 0.3, 4)`: `c̄ = −54.445`, `ω = 16.484`). Note `U_F ≤ −c₀ < 0` with
`c₀ := (2/b)(1/(v₀(1+η)) − 1)` (= 37.96 for the reference family) and
`‖U_F‖_∞ = (2/b)(1/(v₀(1−η)) − 1)` (= 70.93).

### 1.2 Lemma M.0 (integrability; PROVEN)

Any (H4)-solution with the feedback boundary has `δ_Y, σ_Y ∈ 𝒮²`.

*Proof.* `δ_Y(t) = 𝔼_t[W(B_{t1})e(t1) + ∫_t^{t1} a(s − 2e) du]`: the conditional
expectation of a fixed `L¹∩L²` variable (`W` bounded, `e(t1) ∈ L²`; `s, e` square
integrable in `dt⊗dℙ`). Doob's `L²` maximal inequality on the martingale
`𝔼_t[W e(t1) + ∫₀^{t1} a(s−2e)du]` plus the pathwise-continuous bounded-in-`L²` correction
`∫₀^t a(s−2e)du` (Cauchy–Schwarz in time) give `𝔼 sup_t δ_Y(t)² < ∞`. Same for `σ_Y` with
terminal `0`. ∎

Consequently all pairing brackets below are finite and all displayed local martingales are
true martingales (BDG: their integrands are (𝒮²)×(ℍ²) products, e.g.
`𝔼[(∫ e²d² du)^{1/2}] ≤ ‖e‖_{𝒮²}‖d‖_{ℍ²}`).

---

## 2. The pairing identities

### 2.1 Theorem M.1 (the Peng–Wu pairing with the feedback boundary; PROVEN, S7)

**Theorem M.1.** Let `y = (e, δ_Y, σ_Y, d, s)` be any (H4)-solution of (F)+(B−)+(B+) on
`[0,t1]` with `e₀ = 0` and boundary `δ_Y(t1) = W(B_{t1})e(t1)`, `σ_Y(t1) = 0`, `W` bounded
measurable. Then, with `‖·‖` the `ℍ²(0,t1)`-norm,

> `𝔼[W(B_{t1}) e(t1)²] = 2a‖e‖² + ½b‖d‖² − 𝔼∫₀^{t1} (a e s + κ e δ_Y + ½θb s δ_Y) dt.`

In particular, for `W = U_F` (so `W ≤ −c₀ < 0`):

> **`𝔼[|U_F| e(t1)²] + 2a‖e‖² + ½b‖d‖² = 𝔼∫₀^{t1} (a e s + κ e δ_Y + ½θb s δ_Y) dt.`**

*Proof.* Itô's product rule on `e·δ_Y`:
`drift = e·(−a(s−2e)) + δ_Y·(−(κe + ½θbs)) + (½b d)·d = 2ae² + ½bd² − aes − κeδ_Y −
½θbsδ_Y` (machine check S7: residual identically 0). The martingale part has integrand
`e·d + δ_Y·½b d ∈` BDG-`ℍ¹` (Lemma M.0), hence integrates to a true martingale. Integrate
over `[0,t1]`, use `e₀ = 0` and the boundary. ∎

### 2.2 What the identity says

Every term on the *left* of the second display is nonnegative, and the boundary term is
**strictly dissipative with weight `≥ c₀`**: the feedback boundary *helps*. This is the
mirrored form of the classical Peng–Wu terminal monotonicity ([PW]; arXiv:1310.6846 (H3.4):
generator bracket `≤ −λ(...)`, terminal `⟨Φ(x)−Φ(x̄), G(x−x̄)⟩ ≥ μ|Gx̂|²` — here, with both
signs flipped, `⟨Wx̂, x̂⟩ ≤ −c₀|x̂|²` plays the terminal role and the bulk bracket should be
`≥ +λ(...)`). Structurally: **the size of `U_F`, which is exactly what carries the poles of
`1/V₀` and hence the entire difficulty of the multiplication mechanism (H.9), enters the
energy mechanism only as extra dissipation.** The two mechanisms see the weight through
disjoint features (poles/oscillation vs. sign/size) — made precise in §3.3.

### 2.3 Where the bulk half fails (PROVEN, elementary)

Closure needs the right side dominated by the left. The three cross terms are *not*
sign-definite, and two of the three carry `θ`: `κ = θ(θ−b)` and `½θb`. At `θ = 0` they
reduce to `a𝔼∫es`, and the slaving estimate `‖s‖² ≤ √2 a² t1 ‖d‖²` (Itô on `σ_Y²` with
zero terminal, then Cauchy–Schwarz — attempt 2 §3's computation verbatim) closes the
identity by Young whenever `(√2/8) a³ t1 < ½b`: **at `θ = 0` the unweighted pairing alone
gives rigidity for `t1 ≤ 4b/(√2 a³)`, any `W ≤ 0` of any size** (reference constants: any
`t1 ≤ 1.41`). This is consistent with — and a quantitative shadow of — attempt 7 Theorem
4.1(iv): the blow-up mechanism needs `θ̄ > 0`, and it is exactly the `θ̄`-carrying terms
that break bulk monotonicity. For `θ > 0` the term `κ𝔼∫eδ_Y` re-imports the boundary
weight into the bulk through `δ_Y(t) = 𝔼_t[W e(t1)] + O(bulk)`, and no unweighted Young
absorption closes at O(1) durations; §4 is the repaired, weighted form.

### 2.4 Proposition M.4 — the V₀-heat-weighted problem (PROVEN, S8), and its honest limit

Define `v(t,x) := 𝔼[V₀(B_{t1}) | B_t = x] = v₀(1 + η e^{−k²(t1−t)/2} cos kx)` — space-time
harmonic, so `v(t, B_t)` is a positive martingale with values in `[v₀(1−η), v₀(1+η)]` and
`dv = v_x dB`; let `λ_v := v_x/v` (bounded: `|λ_v| ≤ ηk/(1−η)`). Set `ê := e/v`,
`ẑ := (½b d − ê v_x)/v`.

**Proposition M.4.** (i) The stage-1 system is equivalent to

> **(F̂)** `dê = ẑ dB − [κ ê + (θb/(2v)) s + λ_v ẑ] dt`, `ê₀ = 0`,
> with `d = (2v/b)(ẑ + λ_v ê)` and (B±) unchanged,

and the R.1 boundary becomes **`δ_Y(t1) = g'(B_{t1})·ê(t1)`** with
`g' := U_F·V₀ = −(2/b)(1−V₀)` — Theorem H.9's entire residual weight, exactly — and
`ê(t1) = X̃`, the divided variable of the divisible branch (H.7(b)). (ii) The weighted
pairing identity holds exactly (machine check S8, both by direct Itô and by the
`1/v`-product route):

> `𝔼[g' ê(t1)²] = 𝔼∫₀^{t1} [2av ê² + (2v/b)ẑ² + (2v/b)λ_v ê ẑ − a ê s − κ ê δ_Y −
> (θb/(2v)) s δ_Y − λ_v ẑ δ_Y] dt`,

with terminal weight `g' ∈ [−(2/b)(1 − v₀(1−η)), −(2/b)(1 − v₀(1+η))]`: **order `2/b`,
oscillation `2v₀η/b` — the `1/v₀`-largeness is gone from the boundary entirely.**

(iii) *(The honest limit — quantified.)* The transformation moves the degeneracy into the
bulk: the `ê`-dissipation `2av ê²` and `(2v/b)ẑ²` carry the factor `v ~ v₀`, while the
boundary-part of `δ_Y` couples at O(1) (`δ_Y ≈ 𝔼_t[g' ê(t1)]` with `‖g'‖_∞ ≈ 2/b`). The
`v₀`-powers cancel identically along the slaving chain (`d, s, σ_Y` and `δ_Y`'s bulk part
are all `O(v₀)·(‖ê‖ + ‖ẑ‖)`, so e.g. `(θb/2v)·‖s‖ ≤ 3θ(1+η)/(1−η)·‖ẑ‖`-type bounds are
`v₀`-free), but the cross term `κ𝔼∫ ê·𝔼_t[g'ê(t1)]` is O(1)·‖ê‖·(𝔼ê(t1)²)^{1/2} against a
`v₀`-weighted `ê`-dissipation: the imbalance is a factor `~1/v₀` at the same location where
the unweighted pairing failed. **The V₀-weighting is the exact change of variables in which
the divisible branch's residual weight appears as boundary data — answering the task's
question 2 affirmatively and explicitly — but it does not by itself restore closure; the
usable repair is the Λ-weighting of §4, which is `c̄`-uniform instead of `v₀`-uniform.** ∎
(All identities in (i)–(ii) are S8-machine-checked; (iii) is elementary bookkeeping from
the displayed system, not used by any later theorem.)

---

## 3. Theorem M.2 — constant weight, any size, all horizons

### 3.1 The terminal-matched frozen field (PROVEN, S10)

For a constant `c ≤ 0` define `U^{c}` on `[0, t1]` as the solution of the frozen Riccati
ODE with terminal value `c`:

> `dU/dt = κU + 2a` on `[0,t1]`, `U(t1) = c`; equivalently, with `τ := t1 − t`,
> `U = e^{−κτ}c − (2a/κ)(1 − e^{−κτ})` (κ ≠ 0; the limit `c − 2aτ` at κ = 0).

Machine check S10: the closed form solves the ODE with the right terminal value, and
`(1−e^{−κτ})/κ ≥ 0` for **either** sign of κ, so both summands are `≤ 0`:
**`U^{c}(t) ≤ 0`, hence `ρ := 1 − ½bU^{c} ≥ 1`, `V := 1/ρ ∈ (0,1]`, at every `t`, every
`t1`, every `c ≤ 0`** — the frozen flow started from nonpositive data never approaches the
singular direction, no matter the size of `c` or the length of the interval. (This is
attempt 6 Theorem 2.3's sign mechanism in its simplest incarnation; numerically verified on
a grid over both κ-signs and `c ∈ {0, −0.5, −54.45, −500}`, S10.)

`(U^{c}, W, û, ŵ) = (U^{c}, 0, 0, 0)` then satisfies attempt 8's Riccati system (Q) on
`[0,t1]` (at `W = û = ŵ = 0`, (Q) collapses to exactly `u = κU + 2a` — S9's specialisation)
— an admissible Riccati solution in the sense of attempt 8 Definition 1.1 *except* that its
terminal value is `c`, not `0`; exactly the terminal-matched pattern R.1 itself used for its
stage-2 field.

### 3.2 The theorem

**Theorem M.2 (PROVEN).** Fix constants `a ≥ 0`, `b > 0`, `θ ∈ ℝ`, any `t1 > 0`, and any
constant `c ≤ 0`. The only (H4)-solution of (F)+(B−)+(B+) on `[0,t1]` with `e₀ = 0` and
boundary `δ_Y(t1) = c·e(t1)`, `σ_Y(t1) = 0` is the zero solution.

*Proof.* Define the verification objects for the terminal-matched field:

> `Λ₁ := δ_Y − U^{c}(t) e`, `Λ₂ := σ_Y`, `ν₁ := ρ d`, `ν₂ := s`.

Direct computation (machine check S9, all four identities exactly 0 — this specialises
attempt 8 Lemma 2.2, whose general `M`-matrix at `W = û = ŵ = 0` is also re-derived in S9):

> `dΛ = M ν dt + ν dB`, `M = [[0, m₁₂],[m₂₁, 0]]`, `m₁₂ = ½bθU^{c} − a`, `m₂₁ = −aV`,

with `M` bounded (`U^{c}` bounded on `[0,t1]`, `V ≤ 1`), and `Λ(t1) = (δ_Y(t1) − c·e(t1),
0) = (0, 0)`. Attempt 8 Corollary 2.3's energy estimate (Itô on `|Λ|²`, Young, backward
Grönwall — using Lemma M.0's `Λ ∈ 𝒮²` and `ν ∈ ℍ²`) gives `Λ ≡ 0`, `ν ≡ 0`. Then `d = Vν₁
≡ 0`, `s = ν₂ ≡ 0`; (F) becomes `de = −κe dt` with `e₀ = 0`, so `e ≡ 0`; `δ_Y = Λ₁ + U^{c}e
≡ 0`, `σ_Y = Λ₂ ≡ 0`. ∎

**Theorem M.2\* (adjoint mirror; PROVEN).** Same constants, any `t1`, any `c ≤ 0`: every
`𝒜₄`-solution of the adjoint system (A1)–(A3) (attempt 10 Definition D.1 / attempt 11 §1.1)
on `[0,t1]` with `q₁(0) = q₂(0) = 0` and boundary `p(t1) = −c·q₁(t1)` vanishes.

*Proof.* The involution field `(m₁, m₂, m̂₁, m̂₂) = (−U^{c}, 0, 0, 0)` is an admissible
(Q\*)-solution with terminal `−c` (Theorem D.6's algebra is terminal-value-agnostic).
Run Theorem E.3's proof verbatim on `[0,t1]` with this field: for each `r`, attempt 8 Lemma
2.1 generates from the primal field a comparison primal solution on `[r, t1]` with
`e′_r = 1`, `e′ > 0`, all moments, and *terminal values* `δ′(t1) = U^{c}(t1)e′(t1) =
c·e′(t1)`, `σ′(t1) = 0`. The pairing `S = pe′ + q₁δ′ + q₂σ′` (drift-free by Theorem D.2's
algebra; true martingale by E.3 Step 1's Hölder splits, verbatim) gives at `r`:
`p_r + q₁(r)U^{c}_r + q₂(r)·0 = 𝔼_r[e′(t1)(p(t1) + c q₁(t1))] = 0` by the adjoint
boundary. Steps 2–4 of E.3 (integrand matching, closed homogeneous SDE for `q`, Grönwall
from `q(0) = 0`) run unchanged: `q ≡ 0`, `p ≡ 0`, `P = 0` a.e. ∎

### 3.3 Complementary blind spots (the structural reading)

Collecting rounds 10–13, for the stage-1 boundary problem with weight `W`:

| mechanism | kills | blind to | powered by |
|---|---|---|---|
| multiplication / chaos degree (Thm C, E.4, H.7) | every finite-chaos kernel, any horizon, any weight *size* | the divisible sector (H.9: no rate condition helps); indifferent to sign of `W` | the **poles / oscillation** of `W` (non-polynomiality) |
| energy / field verification (M.2, M.2\*) | the **entire** kernel, any horizon, for **constant** `W = c ≤ 0` of any size | the **oscillation** of `W` (beyond §4's smallness) | the **sign** of `W` (`ρ ≥ 1` propagation) |

The two mechanisms are exactly complementary along the constant/oscillating axis of the
weight, and both are uniform in the weight's magnitude. The beyond-τ\* difficulty is
therefore *precisely* the combination "oscillating (so the field can die — attempt 7 needs
`η > 0`) with the oscillation too large for §4's perturbative closure": neither mechanism
alone reaches it, and §5 proves the energy side of the pincer is Grönwall-limited. Note
also the honest converse: a constant weight (`η = 0`) has **no blow-up at all** (attempt
7's mechanism needs a non-constant profile), so M.2's all-horizon coverage contains no
actual beyond-τ\* family — its value is the isolation of the difficulty, not new coverage
of the open region.

---

## 4. Theorem M.3 — oscillation-smallness rigidity, mean-uniform

### 4.1 Lemma M.3a (the Λ-estimate with oscillating terminal; PROVEN)

Setting of §3.1–3.2 with general weight `W = c̄ + W̃`, `c̄ ≤ 0`, `‖W̃‖_∞ = ω`, and `a > 0`,
`θ ≥ 0` (the blow-up-relevant signs; edge cases in Remark 4.4). Let `y` be an
(H4)-solution with the `W`-boundary, and `Λ, ν` the verification objects of the
terminal-matched field `U^{c̄}`. Then `dΛ = Mν dt + ν dB` exactly as in M.2 (S9 — the
computation never sees the boundary), but now

> `Λ₁(t1) = δ_Y(t1) − c̄ e(t1) = W̃(B_{t1})·e(t1)`, `Λ₂(t1) = 0`.

Define the **balanced weight** and **balanced coupling**

> `w(t) := |m₁₂(t)|/|m₂₁(t)| = ρ(a + ½bθ|U^{c̄}|)/a ≥ 1`,
> `G(t) := |m₁₂ m₂₁| = (a/ρ)(a + ½bθ|U^{c̄}|) = a[aV + θ(1−V)]`

(using `½bθ|U|/ρ = θ(ρ−1)/ρ = θ(1−V)`, since `|U| = 2(ρ−1)/b`; product identity
machine-checked in S9).

**Lemma M.3b (uniform boundedness of the balanced coupling; PROVEN).**
`G(t) = a[aV(t) + θ(1−V(t))]` with `V(t) ∈ (0,1]`, hence

> **`a·min(a,θ) ≤ G(t) ≤ G := a·max(a,θ)` — uniformly in `t`, `t1`, and `c̄`.**

*Remark (the same cancellation, third appearance).* `V|U^{c̄}| = |U|/ρ ≤ 2/b` is bounded
however large `|U|` grows — the identical normalisation that makes attempt 7's
`n = βg/ρ`-coordinates compact, and `G` is *literally* attempt 11 Theorem E.1's
`c₁c₂ = ᾱ[ᾱV + θ̄(1−V)]` (E.1's display `ᾱ(ᾱ+θg)/(1+g)`, `g = ρ−1`, is the same
expression): the Λ-coupling of the primal verification argument and the adjoint comparison
flow's generation matrix carry the same spectral invariant, as the involution predicts.

**Lemma M.3a (statement).** With `c_w := 2|κ| + ab + bθ` (a bound on `|w′/w|`: from
`|ρ′| = ½b|κU + 2a| ≤ |κ|(ρ−1) + ab` one gets `|ρ′/ρ| ≤ |κ| + ab` and
`θ|ρ′|/(a + θ(ρ−1)) ≤ |κ| + bθ`), every (H4)-solution with the `W`-boundary satisfies

> `𝔼∫₀^{t1} |ν|² dt ≤ (4/3) ω² e^{2(4G + c_w) t1} · 𝔼[e(t1)²].`

*Proof.* `f(t) := 𝔼[Λ₁(t)² + w(t)Λ₂(t)²]`. Itô (true martingales by Lemma M.0 and `w`
bounded on `[0,t1]`):

> `f(t) + 𝔼∫_t^{t1} (ν₁² + wν₂²) du = 𝔼[W̃²e(t1)²] − 𝔼∫_t^{t1} [2Λ₁m₁₂ν₂ + 2wΛ₂m₂₁ν₁ + w′Λ₂²] du.`

Since `|m₁₂| = √(Gw)` and `w|m₂₁| = √(Gw)` (definition of `w`),
`|2Λ₁m₁₂ν₂| = 2(√G|Λ₁|)(√w|ν₂|) ≤ 4GΛ₁² + ¼wν₂²` and
`|2wΛ₂m₂₁ν₁| = 2(√G√w|Λ₂|)|ν₁| ≤ 4GwΛ₂² + ¼ν₁²`; `|w′|Λ₂² ≤ c_w·wΛ₂²`. Absorb:

> `f(t) + ¾𝔼∫_t^{t1}(ν₁² + wν₂²) ≤ ω²𝔼[e(t1)²] + (4G + c_w)∫_t^{t1} f(u) du.`

Backward Grönwall: `f(t) ≤ ω²𝔼[e(t1)²] e^{(4G+c_w)(t1−t)}`; substituting back at `t = 0`
and using `1 + x e^{x} ≤ e^{2x}` (`x ≥ 0`, termwise in the power series) and `w ≥ 1` (so
`|ν|² ≤ ν₁² + wν₂²`):

> `𝔼∫₀^{t1}|ν|² ≤ (4/3) ω² e^{2(4G+c_w)t1} 𝔼[e(t1)²].` ∎

### 4.2 Lemma M.3c (reconstruction; PROVEN)

`d = Vν₁`, `s = ν₂` (definitions of `ν`, since the field has `û = ŵ = W-component ≡ 0`),
so (F) reads `de = ½bVν₁ dB − (κe + ½θb ν₂) dt`, `e₀ = 0`; variation of constants
(`K(u) = e^{−κ(t1−u)}`, `|K| ≤ K̄ := e^{|κ|t1}`), Itô isometry and Cauchy–Schwarz give

> `𝔼[e(t1)²] ≤ C_e(t1)·𝔼∫₀^{t1}|ν|²`, `C_e := ½b²K̄² max(1, θ²t1)` (using `V ≤ 1`). ∎

### 4.3 The theorem

**Theorem M.3 (PROVEN).** Constants `a > 0`, `b > 0`, `θ ≥ 0`, any `t1 > 0`; boundary
weight `W = c̄ + W̃`, `c̄ ≤ 0` **arbitrary**, `‖W̃‖_∞ = ω`, `W` bounded measurable
(no continuity, periodicity, or Markov-profile structure required). If

> **`(4/3) ω² C_e(t1) e^{2(4G + c_w) t1} < 1`,**
> `G = a·max(a,θ)`, `c_w = 2|κ| + ab + bθ`, `C_e = ½b²e^{2|κ|t1}max(1, θ²t1)`,

then the only (H4)-solution on `[0,t1]` with `e₀ = 0`, `δ_Y(t1) = W(B_{t1})e(t1)`,
`σ_Y(t1) = 0` is zero. In particular, for a staged family whose stage-1 data satisfy the
condition, `𝒦₀ = {0}` (via Theorem R.1's bijection).

*Proof.* Compose Lemmas M.3a and M.3c: `‖ν‖² ≤ (4/3)ω²e^{2(4G+c_w)t1}C_e‖ν‖² < ‖ν‖²`
unless `ν ≡ 0`. Then `d ≡ 0`, `s ≡ 0`, `e ≡ 0` (homogeneous ODE from `e₀ = 0`),
`Λ₁(t1) = W̃·0 = 0` so `Λ ≡ 0` (its own linear BSDE with zero data), `δ_Y = Λ₁ + U^{c̄}e ≡
0`, `σ_Y ≡ 0`. ∎

**Remark 4.4 (edge cases).** `a = 0`: `m₂₁ = 0`, so `Λ₂` is a martingale with zero
terminal (`Λ₂ ≡ 0`, `ν₂ = 0`) and `Λ₁` has driver `m₁₂ν₂ = 0`: `𝔼∫ν₁² ≤ ω²𝔼e(t1)²`
directly — the condition improves to `ω²C_e < 1`. `θ < 0`: `m₁₂ = ½bθU − a` can change
sign and the clean factorisation degrades; not needed (blow-up families have `θ > 0` —
attempt 11 E.1's discussion) and not claimed. The `w ≥ 1` step uses `ρ ≥ 1` and
`(a + ½bθ|U|)/a ≥ 1` — both from `c̄ ≤ 0`, `θ ≥ 0`.

**Remark 4.5 (what is genuinely new in coverage — and what is not).** Every constant is
independent of `c̄` and of any regularity of `W̃` beyond boundedness. Numbers (N4b,
reference constants `a=2, b=4, θ=1`): `G = 4`, `c_w = 18`; at `ω = 0.02` the condition
certifies `t1 ≤ 0.0737` — **≈ 700× attempt 8's family-uniform `δ₀(Θ=2, L₁=4) =
1.04·10⁻⁴`** — for a boundary weight of arbitrary size and arbitrary measurable
oscillation profile. For comparison, the *plain* (unweighted) Grönwall version of the same
argument has constant `e^{2m̄²t1}` with
`m̄ = a + ½bθ(e^{|κ|t1}|c̄| + (2a/|κ|)(e^{|κ|t1}−1))` — double-exponential in `t1` and
mean-dependent; at the reference family it exceeds the weighted constant by a factor
`10^{2·10⁸}` (N4a vs N4b). The entire usable content of the theorem lives in Lemma M.3b's
uniform bound. Honest scope note: for *smooth Markov* profiles the Markov field itself
exists well beyond `t1 ≈ 0.07` at these `ω` (such a profile is a tiny perturbation of a
constant, and its field's own blow-up horizon grows like `ln(1/ω)/g`), so on smooth
profiles M.3 does not extend the field mechanism's coverage; what it adds there is a
second, independent proof mechanism with explicit constants. Where it is the *only*
available statement is for irregular weights (bounded measurable `W̃`, e.g.
discontinuous), for which no PDE/field theory exists anywhere in this thread.

---

## 5. The frontier: why the energy method stops at a fixed fraction of the blow-up horizon

### 5.1 Proposition M.5 (the certificate never reaches its own family's blow-up; part (i) PROVEN, part (ii) PROVEN-modulo)

**(i) (Necessary form of M.3's condition; PROVEN.)** The condition of Theorem M.3 at
duration `t1` forces

> `ω < √(3/4)·C_e(t1)^{-1/2}·e^{−(4G + c_w)t1}` — i.e., with the certificate's total
> exponential rate `Ξ := 2(4G + c_w) + 2|κ|`:
> `ln(1/ω) ≥ (Ξ/2)·t1 − ln(b·max(1, θ√t1))` up to absolute constants.

Reference constants: `Ξ = 74.0`.

**(ii) (Blow-up incompatibility; PROVEN-modulo attempt 7 Theorem 5.2's Step-3 bootstrap
constants.)** For a staged family in Theorem 5.2's proven window that blows up by duration
`L` (i.e. `τ\* − τ₂ ≤ L`), the crossing requires the mode-1 perturbation — of initial
relative size `≍ η`, decaying at rate `λ₁ ≥ 0` — to catch the background `≍ v₀e^{−|κ|τ}`
by `τ = L`; Theorem 5.2's own Step-3/Step-4 estimates then force

> `η ≥ c₇ · e^{−|κ|L}`

with `c₇ = c₇(a,b,θ,k,v₀)` an O(1) constant assembled from Step 3's bootstrap. Since
`ω = 2η/(bv₀(1−η²)) ≥ (2/b)η`, M.3's condition at `t1 = L` requires

> `(2c₇/b)·e^{−|κ|L} < √(3/4)·C_e(L)^{-1/2}·e^{−(4G+c_w)L}`,
> i.e. `e^{(Ξ/2 − |κ|)L} < O(1)/c₇` with `Ξ/2 − |κ| = 4G + c_w ≥ 4a² + ab > 0`,

which fails for every `L ≥ L₀ := (4G + c_w)^{-1}·ln(O(1)/c₇)₊` — an explicit threshold.
Asymptotically, with `ln(1/ω) = |κ|L\* + O(1)` along the blow-up scaling, the largest
certified duration is

> **`T_M ≈ (2|κ|/Ξ)·L\*` — an explicit, family-uniform fraction of the blow-up horizon**
> (reference constants: `2|κ|/Ξ = 6/74 ≈ 0.081`; N4b prints this).

*Honest accounting.* Part (ii)'s η-lower bound inherits exactly the "PROVEN modulo
(S1)–(S2)" status of attempt 7 Theorem 5.2 (its Step 3 is where `c₇` lives); no claim is
made for the Markov-throughout blow-up families (outside R.1's scope throughout this
thread), nor for hypothetical staged families outside Theorem 5.2's proven window
(`η ≤ η₀`, oscillatory-regime `k`). Within that window the conclusion is robust: the
certificate's rate `Ξ/2` exceeds the blow-up construction's information budget `|κ|` by
the additive margin `4G + c_w`, and no choice of `(η, v₀, k, τ₂)` closes the gap.

### 5.2 Theorem M.6 (the Λ-coupling is hyperbolic — forced; PROVEN, S9)

For every terminal-matched field `U^{c̄}` with `c̄ ≤ 0` and every `t`:

> `m₁₂(t)·m₂₁(t) = (a/ρ)(a + ½bθ|U^{c̄}|) = a[aV + θ(1−V)] ≥ a·min(a,θ) ≥ 0`,

with strict positivity whenever `a > 0`. The three inputs are exactly attempt 11 Theorem
E.1's: `ᾱ = a ≥ 0` (no-bluffing), `θ > 0` (the blow-up class's own sign), `ρ ≥ 1` (the
`c ≤ 0` frozen flow, §3.1). The Λ-difference system `dΛ = Mν dt + ν dB` therefore carries
a **real-eigenvalue (hyperbolic) coupling of strength `√(m₁₂m₂₁)`** — on the primal
verification side, the same invariant that E.1 proved forces the adjoint comparison flow's
exponential growth, and (at `V → 0`, where `G → aθ`) the square of attempt 7 Theorem 4.1's
wave speed `√(θ̄ᾱ)`. Three independent appearances of one number:

| round | object | invariant |
|---|---|---|
| attempt 7 Thm 4.1 | the (V,P) linearisation's off-diagonal product | wave speed `√(θ̄ᾱ)` |
| attempt 11 Thm E.1 | adjoint stage-2 comparison flow `Θ = [[0,c₁],[c₂,0]]` | `c₁c₂ = ᾱ[ᾱV + θ̄(1−V)]` |
| this round, M.6 | primal verification Λ-coupling `M = [[0,m₁₂],[m₂₁,0]]` | `m₁₂m₂₁ = a[aV + θ(1−V)]` |

### 5.3 What this obstructs

Because the hyperbolic growth is *real* — attempt 11 Proposition E.1′ proved the comparison
flow with this coupling genuinely leaves every `L^∞`-ball with positive probability — no
norm on `(Λ₁, Λ₂)` can be non-expanding along the coupling, and every Grönwall/Young-type
estimate must carry an `e^{O(G)t1}`-type factor (M.3a realises the balanced optimum
`e^{4Gt1}`). This is the precise sense in which the energy technique is **structurally
Grönwall-limited on this problem**: its reach is capped at §5.1's `2|κ|/Ξ`-fraction *not by
loose constants but by a sign structure this thread has now met three times*. If the
coupling were elliptic (`m₁₂m₂₁ < 0` — a rotation), the cross terms would be
norm-conserving and `Ξ` would collapse toward `2|κ| + O(c_w)`. The no-bluffing and
`θ̄ > 0` signs — the very signs that make the *constant-weight* problem globally rigid (§3)
— are what make the perturbation coupling hyperbolic: the signs give with one hand
(`ρ ≥ 1`, global constant-weight fields) and take with the other (hyperbolic perturbation
growth).

### 5.4 What energy methods would additionally need (the task's item 4, answered precisely)

1. **A Grönwall-free mechanism for the skew-hyperbolic pair.** Any closure of the
   divisible branch by energy methods needs an estimate on `(Λ, ν)` whose constant does
   not exponentiate `G·t1`. The only structures in this thread that ever beat a hyperbolic
   Grönwall are (a) exact sign identities (attempt 2's `h ≥ 1` dressing — unavailable
   here: the dressing of the feedback problem *is* the field, which dies at `L\*`), and
   (b) chaos-graded rigidity (rounds 10–12 — norm-blind). A genuinely new ingredient is
   required.
2. **Why naive chaos-grading of the energy estimate gives nothing (checked, honest).**
   Projecting the Λ-BSDE onto chaos level `n`: the constant-field dynamics preserve the
   level, and only the terminal `W̃(B_{t1})e(t1)` mixes levels, with weights decaying at
   H.2's root-exponential rate. The level-wise system of M.3a-estimates has
   level-*independent* constants (`G`, `c_w`, `C_e` never see `n`), so the Schur norm of
   the mixed system is the same `ω`-scale as the ungraded estimate: the grading relocates
   the bookkeeping and produces no level-dependent gain. A graded energy argument would
   need dissipation *growing with the chaos level*; no source for this is visible in the
   stage-1 dynamics (the OU-semigroup level gain of Gaussian analysis is absent — the
   stage-1 generator is not the OU generator in the boundary variable).
3. **The divisibility constraints are invisible to quadratic functionals.** H.7(b)'s extra
   information — fibers of `e(t1)` vanishing on the pole lattice, strip-analyticity of
   `X̃`'s fibers — is a family of linear constraints supported on complex evaluation
   points; a quadratic form in `(e, δ_Y, σ_Y)` at real times cannot see them. Converting
   strip-analyticity into an energy gain would need a functional built on the analytic
   continuation itself (e.g. weighted Hardy-norms of the fibers on `S_λ`) with a dynamics
   estimate for it — an object nothing in this thread supplies. Stated as the honest
   boundary of what was achieved, not as a proposal.

---

## 6. Numerics (NUMERICAL; `a13_oscillation_test.py` → `a13_oscillation_test_out.txt`)

The tree operator generalises attempt 9's adversarially-verified `build_M` (bit-for-bit
reproduced in rounds 9–11) by replacing the hard-coded `U_F` with an arbitrary boundary
weight callable; everything else — `PathTree`, the leaf-circularity closed form, the
residual layout — is imported or reproduced byte-identically.

| exp | what | result |
|---|---|---|
| N0 | consistency: `W = U_F` vs `a9_kernel_test.build_M` | `max|ΔM| = 0.0` exactly, at (n,L) = (6,1.0) and (8,1.57) |
| N1 | constant weights `c̄ ∈ {−0.5, −5, −49.5, −500}`, `L ∈ [0.5, 3]`, `n ∈ {6,8}` | smooth, dip-free decay in `L` at every size; `σ_min ≈ 0.06/|c̄|` at fixed (n,L) for large `|c̄|` (e.g. `(6, 0.5)`: `1.211·10⁻³` at `−49.5` vs `1.209·10⁻⁴` at `−500`) — pure row-scale conditioning, no structural degeneracy: Theorem M.2's discrete shadow |
| N2 | mean fixed at `−49.5`, oscillation `ω ∈ {0, 1, 4, 16.48}` + exact `U_F`, `L`-sweep through `L\* = 1.57` | the dip switches on with `ω`: at `(n,L) = (8, 1.57)`, `σ_min = 4.88·10⁻⁵ (ω=0) → 4.60·10⁻⁵ (1) → 3.77·10⁻⁵ (4) → 6.71·10⁻⁷ (16.48)`; exact `U_F` gives `6.88·10⁻⁶` with the same dip-then-recover shape (the pure first harmonic at the same amplitude dips *deeper* than the true multi-harmonic `U_F`) |
| N3 | oscillation fixed at `ω = 4`, mean `c̄ ∈ {−5, −49.5, −500}` | no dip at any mean; `σ_min ∝ 1/|c̄|` again; the small-mean row (relative oscillation 0.8) is non-monotonic in `L` but stays 3 orders of magnitude above N2's `ω=16.48` dip |
| N4a | plain Grönwall condition at the reference family | log₁₀(LHS) `= 2.09·10⁸` — the unweighted certificate is not merely insufficient but absurd |
| N4b | weighted condition (Theorem M.3) | `G = 4`, `c_w = 18`, `Ξ = 74`, frontier fraction `2|κ|/Ξ = 0.081`; reference family at `L\*`: log₁₀(LHS) `= 54.1` (fails, as M.5 requires); `ω = 0.02`: certified `t1 ≈ 0.0737` (~700× `δ₀`); `ω = 0.2`: `t1 ≈ 0.0115`; `ω ≥ 1`: nothing (the condition needs `ω ≲ 0.3` at `t1 → 0` for these constants) |

Honest notes. All numbers were produced by direct foreground runs of the committed script
and appear verbatim in the committed output file (total runtime ≈ 4s; `n ≤ 8` dense SVDs
only — the qualitative claims N1–N3 are dip-vs-no-dip contrasts far above discretisation
noise, and the `n = 6 → 8` behaviour matches the known non-compactness baseline of rounds
9–11 in every row). N2's "pure cosine dips deeper than exact `U_F`" observation is
reported as measured, not explained; nothing rests on it. N4 is arithmetic on the
theorem's own constants, printed for the record.

---

## 7. Consequences for OP-A, and what moved

### 7.1 Status

> Beyond τ\*, for the staged family, the open region is still H.7's two subsectors
> (spectrally heavy / boundary-divisible), now with the *energy-method* program on the
> divisible branch calibrated exactly: the R.1 feedback boundary has the favorable
> Peng–Wu terminal sign (M.1); the weight's **size** is provably harmless — constant
> weights of any magnitude are rigid at all durations, on both sides of the duality
> (M.2/M.2\*) — so the branch's entire difficulty is the weight's **oscillation**; a
> weighted certificate with mean-uniform, single-exponential constants closes the full
> kernel out to an explicit oscillation-dependent horizon (M.3), but that horizon is
> capped at the fraction `2|κ|/Ξ ≈ 8%` of any staged family's own blow-up horizon
> (M.5), and the cap is forced by a proven hyperbolicity of the verification coupling
> (M.6) — the third appearance of the `ᾱθ̄`-hyperbolic invariant, on the primal side this
> time. Energy methods in Grönwall form are therefore **exhausted short of the open
> region**, exactly as the multiplication mechanism was exhausted *inside* it (H.9); the
> two mechanisms have complementary blind spots (size vs. oscillation), and the open
> region sits precisely in the overlap of the two shadows. **OP-A remains open.**

### 7.2 What moved

- **New:** Theorem M.1 / Proposition M.4 — the exact pairing identities for the feedback
  boundary, unweighted and V₀-heat-weighted; the task's "does the residual weight enter a
  weighted functional as data?" answered affirmatively and exactly (the `ê`-boundary
  weight *is* `−(2/b)(1−V₀)`), with the `v₀`-imbalance that stops the weighted pairing
  quantified.
- **New:** Theorem M.2 + M.2\* — first all-horizon rigidity statements for
  feedback-boundary problems in this thread (constant weight, any size, both sides of the
  duality); the size/oscillation split and the complementary-blind-spots classification.
- **New (the round's positive core):** Theorem M.3 with Lemma M.3b — a mean-uniform,
  measurable-weight, beyond-`δ₀` rigidity certificate whose usable constants come from the
  `G = a[aV + θ(1−V)] ≤ a·max(a,θ)` cancellation; certified durations ~700× `δ₀` at small
  oscillation.
- **New (the round's negative core):** Proposition M.5 + Theorem M.6 — the certificate is
  Grönwall-limited to an explicit fraction of the blow-up horizon, and the limitation is
  traced to a *forced* hyperbolicity of the Λ-coupling, identical in origin (and in
  formula) to attempt 11 Theorem E.1's — closing the natural energy program on the
  divisible branch in the same sense H.9 closed the spectral program.
- **New (numerical):** the size/oscillation decomposition of the L\*-degeneracy (N1–N3):
  the dip is an oscillation phenomenon at every tested mean, and constant weights of any
  size are structurally benign — the discrete shadow of M.2/M.3.
- **Unchanged:** both H.7 subsectors remain open; attempt 8 §5.5's
  equilibrium-realisation gap; `(Q3)`; attempt 2 §4.4's borderline sliver; the
  Markov-throughout blow-up families (outside R.1's scope, hence outside everything
  here); OP-B.

### 7.3 Honest self-assessment

**What I am confident in.** M.1/M.4's identities are one-line Itô computations,
machine-checked (S7, S8) including by an independent second route (the `1/v`-product
derivation). M.2 composes only re-proved-here specialisations (S9: all four verification
identities re-derived from scratch, plus the general-M specialisation as a cross-check)
with attempt 8 Cor 2.3's elementary energy estimate; S10 pins the field's sign. M.2\* runs
attempt 11 Theorem E.3's twice-verified proof with a terminal-matched field — the only new
step is the boundary cancellation in Step 1's pairing, displayed in full. M.3's two lemmas
are short and every constant is tracked; the balanced-weight device is standard
(equilibrating a skew coupling), and Lemma M.3b's uniformity is a two-line identity.

**Where a verifier should push hardest.**
1. **Lemma M.3a's weighted Grönwall**: the `w(t)`-time-dependence (the `w′Λ₂²` term and
   the bound `c_w`), the `|m₁₂| = √(Gw)` bookkeeping, and the `1 + xe^x ≤ e^{2x}` step.
   A sign or factor error here changes `Ξ` and every number in §5 (though not the
   qualitative conclusion unless the error is exponential).
2. **M.2\*'s Step-1 cancellation**: that attempt 8 Lemma 2.1's generated solution from the
   *terminal-matched* field really has `δ′(t1) = c·e′(t1)` (it does — `δ′ = Ue′` with
   `U(t1) = c` — but confirm Lemma 2.1 nowhere uses `U_T = 0`), and that E.3's Hölder
   splits are unaffected by the terminal change.
3. **Proposition M.5(ii)'s η-lower bound**: the reading of attempt 7 Theorem 5.2's Step
   3/4 as forcing `η ≥ c₇e^{−|κ|L}` — check the bootstrap constants' dependence and
   whether the decaying-mode prefactor (non-normal transient) could weaken the exponent
   (it can only *raise* the required η, strengthening M.5; confirm).
4. **The claimed identity `G = c₁c₂`** between M.6's product and attempt 11 E.1's — check
   the involution bookkeeping (`m₁ = −U`, `c₂ = ᾱ + θ̄(ρ−1)`, so
   `c₁c₂ = (ᾱ/ρ)(ᾱ + θ̄(ρ−1)) = ᾱ[ᾱV + θ̄(1−V)]` ✓) and that no factor of 2 differs.
5. **Scope discipline**: the note must nowhere claim M.3 covers any actual beyond-τ\*
   family (it does not — M.5 is precisely the proof that it cannot), nor claim M.2's
   all-horizon coverage includes a blow-up family (constant weight ⟹ no blow-up), nor
   claim anything for Markov-throughout families.

**The one place I would bet against myself.** The constant `c_w` (the `|w′/w|` bound) —
the estimate `θ|ρ′|/(a+θ(ρ−1)) ≤ |κ| + bθ` splits `|ρ′| ≤ |κ|(ρ−1) + ab` across the
denominator's two terms; a hostile re-derivation might find a missing cross term costing a
factor ≤ 2 in `c_w` — moving `Ξ` from 74 to at most ~110 and the frontier fraction from
8% to ~5.5%, changing no conclusion. A qualitative error (a `c̄`-dependence sneaking back
into `G` or `c_w`) would be caught by S9/S10's machine checks and N4b's arithmetic and I
consider it excluded.

**What is numerical only.** §6 in its entirety; no theorem rests on it. N1–N3 are the
discrete shadow of M.2/M.3's structural claim, run at two depths on the same harness whose
operator is bit-identical (N0) to the round-9-verified one.

---

## 8. Numerics: index

| script | what it does | output |
|---|---|---|
| `a13_symbolic.py` | S7 pairing drift identity; S8 the V₀-heat-weighted system + weighted pairing (two independent derivations); S9 the terminal-matched verification objects, the specialised M-matrix, the hyperbolicity factorisation; S10 the frozen-field closed form + sign grid | `a13_symbolic_out.txt` (all PASS) |
| `a13_oscillation_test.py` | general-boundary-weight tree operator (N0 bit-identity check vs `a9_kernel_test.build_M`); N1 constant-weight sweeps; N2 oscillation switch-on of the L\*-dip; N3 mean-sweep at fixed oscillation; N4a/N4b plain-vs-weighted certificate arithmetic and certified-`t1` table | `a13_oscillation_test_out.txt` |

---

## 9. Verification checklist for the adversarial pass

1. **Re-run both scripts** (foreground, ≈5s each); confirm bit-for-bit reproduction.
   Re-derive S7 and S9's four verification identities by hand (they are short).
2. **Attack Lemma M.3a** (§7.3 item 1): re-derive the weighted Grönwall with hostile
   attention to `w(t)`'s time-dependence; check whether `c_w` is off by a bounded factor;
   confirm `w ≥ 1` (needs `c̄ ≤ 0` — where exactly?).
3. **Attack M.2\***: confirm attempt 8 Lemma 2.1 and attempt 11 Theorem E.3's proofs
   nowhere use the zero-terminal of the *field* (as opposed to of Λ/the pairing), so the
   terminal-matched application is legitimate; this is the same pattern R.1 used, but
   check it independently here.
4. **Check Proposition M.5(ii)'s modulo-status** is honestly labeled (it inherits attempt
   7 Thm 5.2 Step 3's (S1)–(S2)); attempt to make `c₇` explicit for the reference family
   and confirm the conclusion survives.
5. **Probe Theorem M.3's sharpness**: is the `ω ≲ 0.3` absolute ceiling (from
   `(4/3)ω²·½b² < 1` at `t1 → 0`) real or an artifact of `C_e`'s crudeness? (A sharper
   `C_e` at small `t1` — the isometry constant → 0 as `t1 → 0` — should lift the ceiling;
   check whether that matters for any conclusion. Prediction: no — the frontier fraction
   is set by the exponents, not the prefactors.)
6. **Test the complementary-blind-spots table** (§3.3) against the numerics: N1–N3
   support it discretely; a genuinely new test would be a *sign-flipped* constant weight
   (`c > 0` large): M.2 does not cover it, and the frozen flow from `c > 2/b` hits
   `ρ = 0` — does the discrete operator show a dip there? (Exploratory; nothing in this
   note depends on it.)
7. **Literature guard**: (a) confirm the Peng–Wu citation and the (H3.4) restatement
   (arXiv:1310.6846, fetched this round) say what §2.2 says they say; (b) check whether
   the "balanced weighting of a skew two-component BSDE coupling" trick appears in the
   FBSDE literature (it is elementary linear algebra, but a citation would be tidy);
   (c) check whether any continuation-method paper treats *random terminal coupling*
   `Y_T = Φ(B_T)·X_T` with sign-definite Φ — M.2 may be known in some form; if so its
   label changes to cited-standard-newly-applied, and nothing else moves.

---

## Citations (checked against primary sources as noted)

- Attempts 1–12 of this thread and their verifications, as cited inline. Load-bearing
  imports: attempt 2 Theorem A's proof technique (the energy estimate this round adapts);
  attempt 7 Lemma 5.1/§2.2/Theorem 4.1(iv)/Theorem 5.2 (the staged family, the frozen
  closed form, the θ̄-sign, the blow-up law); attempt 8 Definition 1.1 / Lemma 2.1 /
  Lemma 2.2 / Corollary 2.3 / Theorem 4.2's `δ₀` (the verification machinery — with the
  Lemma 2.2 specialisation independently re-proved here, S9); attempt 9 Theorem R.1
  (CONFIRMED; the reduction and the terminal-matched-field pattern); attempt 10 Theorem
  D.2/D.6 (the pairing and involution, used in M.2\*); attempt 11 Theorem E.1 (the
  hyperbolicity twin) and Theorem E.3 (the `𝒜₄` rigidity proof M.2\* re-runs); attempt 12
  Theorems H.7/H.9 (the dichotomy and the handover this round answers).
- S. Peng, Z. Wu, *Fully coupled forward-backward stochastic differential equations and
  applications to optimal control*, SIAM J. Control Optim. 37(3) (1999), 825–843 —
  bibliographic record confirmed by search this round; the monotonicity assumptions were
  checked against their restatement as (H3.4) in arXiv:1310.6846 (Fully Coupled
  Forward-Backward Stochastic Functional Differential Equations and Applications to
  Quadratic Optimal Control; HTML full text fetched directly this round): generator
  bracket `⟨A(s,u)−A(s,u′), u−u′⟩ ≤ −λ₁|Gx̂|² − λ₂(|Gᵀŷ|² + |Gᵀẑ|²)`, terminal
  `⟨Φ(x)−Φ(x′), G(x−x′)⟩ ≥ μ|Gx̂|²` — the sign frame §2.2 refers to.
- No other external literature is load-bearing; checklist item 7 records where a further
  search could add citations.
