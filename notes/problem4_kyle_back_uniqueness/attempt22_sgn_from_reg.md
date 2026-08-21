# Problem 4, Attempt 22 — G2's sign half is downstream of its regularity half: (REG) ⟹ (SGN) by a decoupled maximum principle, and Gap G2 collapses to a single gradient bound

**Date:** 2026-08-21. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in attempts 1–21.
Code (all new this round, in `research/problem4_kyle_back/`): `a22_sgn_check.py`
(S1 sympy derivation guard for the differentiated w-system and its boundary collapse;
S2 Monte-Carlo of the threshold lemma on both benchmark H's, plus the above-threshold
negative-root witness showing the lemma's constant does real work; S3 Monte-Carlo of the
interior-nondegeneracy bound; S4 log-chart coefficient identities; S5 branch corroboration
on the Q(1,3) family → `a22_sgn_check_out.txt`).

**Task, as set for this round.** Attempt 21 (twice CONFIRMED) reduced the entire
counterexample side of the Markov realizable slice to Gap G2 = (REG) + (SGN) (+ branch
existence): Corollary V.4 gives ker 𝐋_T = {0} at EVERY horizon on the belief-monotone
Markov branch, conditional on exactly those hypotheses. The brief: attack (REG)/(SGN) as
attempt 21 precisely defines them, with PDE regularity theory rather than the
stochastic/spectral toolkit of rounds 13–21; a rigorous partial result — e.g. proving one
condition from the other — is named as genuine progress on a gap that has been open since
rounds 1–3.

---

## 0. Summary of results

**Verdict in one paragraph.** Gap G2's two named conditions are not independent:
**(SGN) is a theorem given (REG)** — Theorem S.1, PROVEN, for N = 2 and any admissible
H ∈ C². The mechanism is a maximum principle for the gradient pair (w₁, w₂) alone,
decoupled — for the first time in the thread — from the no-bluffing components whose
propagation has been the actual 20-round obstruction (attempt 3's Gap G2-M). The
decoupling is possible for exactly one reason, and it is recent: attempt 21's Theorem
V.1(ii) made *belief-monotonicity alone* the load-bearing sign condition
(ρ_gen ≥ 1 needs only U¹ ≤ 0 ≤ U², β ≥ 0), whereas rounds 2–19 needed the chord sign
ᾱ ≥ 0, i.e. no-bluffing, forcing attempt 3's four-part invariant whose F-touching case
never closed. The new ingredient making the decoupled argument work is elementary
(Lemma T.1, the threshold lemma): *a violation of belief-monotonicity of size below the
explicit structural threshold 2/Θ cannot reverse the sign of the consistency root σ* —
this supplies, at positive-violation extrema, the operating-point sign that attempt 3
obtained from the no-bluffing invariant, with no invariant needed. The boundary is
handled by attempt 3 §6.1's (adversarially verified) collapse to explicit ODEs, whose
sources are favorably signed *unconditionally* — the degenerate boundary, attempt 21
§8.3's self-declared weakest point, is for the sign half the easiest part of the
domain. Consequences: **Gap G2 = (REG) + (SGN) collapses to (REG) alone** (Corollary
S.3: attempt 21's Corollary V.4 now conditions on (REG) + branch existence only); the
ρ_gen > 0 clause inside (REG) is *derived* with the quantitative bound ρ_gen ≥ 1
(Corollary S.2); and along any classical branch, **sign failure and consistency-root
degeneracy can never be the first failure** — an OP-A counterexample through G2 must be
a pure regularity blow-up with the sign structure provably intact up to it (Corollary
S.4), killing the "bluffing-branch/sign-flip" half of attempt 21 §8.2's route 1. On
(REG) itself — the surviving, now-single gap — the round delivers two proven structural
reductions (Prop R.1: the diffusion is pinned between multiples of x(1−x) while
gradients are bounded, so interior degeneracy is not an independent failure mode; Prop
R.2: the logit chart makes the system uniformly parabolic on ℝ with bounded
coefficients — the boundary degeneracy is removable at the operator level), one exact
calibration (Observation 6.4: the true sup-gradient growth is *exponential* in τ, from
attempt 3's own boundary ODE — every committed "roughly linear" gradient table is an
interior/unresolved-layer reading), a precise post-reduction statement of the remaining
question (Conjecture R: the interior cannot outrun the boundary ODEs' exponential), and
a checked inventory of why each off-the-shelf regularity theory (LSU/Kruzhkov scalar
1-D, Amann diagonal systems, Krylov–Safonov/DGNM, Kimura/Epstein–Mazzeo,
invariant-region theory) falls short of it as-is. **G2 is not resolved; OP-A remains
open in both directions.**

Item by item:

1. **(Lemma W.0 — the gradient system; PROVEN, machine-checked.)** The x-derivative of
   the equilibrium PDE in the exact form used throughout (= attempt 3 §6.2's
   differentiated PDE = attempt 21's (Q_ℛ) in field variables).
2. **(Lemma B.1 — boundary collapse; PROVEN under (REG°), unconditional in signs.)**
   σ, X̄ vanish on both boundary lines; (W) collapses there to explicit scalar ODEs:
   w₁(·,1) ≡ 0 ≡ w₂(·,0), w₁(τ,0) = (2/q)(1−e^{q²τ}) ≤ 0, w₂(τ,1) = (2/q̃)(e^{q̃²τ}−1)
   ≥ 0 (q = ∂zH(2), q̃ = −∂zH(−2)). Belief-monotonicity holds identically on the
   boundary before any interior information. (Core identities are attempt 3 §6.1's,
   verified there; restated and completed with the w₂ mirror.)
3. **(Lemma T.1 — the threshold lemma; PROVEN, new.)** At any point where w₁ ≤ m and
   w₂ ≥ −m with mΘ < 2, every root of the consistency equation satisfies σ ≥ 0. The
   constant does real work: above threshold, genuinely negative roots exist (explicit
   witness, committed). Special case m = 0: σ > 0 in the open interval under strict
   monotonicity.
4. **(Theorem S.1 — (REG) ⟹ (SGN); PROVEN, new — the round's headline.)** Under
   (REG°) on [0,T] (the classical, jointly-continuous reading of attempt 21's (REG) —
   the reading its own V.3 uses; §2.2): w₁ ≤ 0 ≤ w₂ on [0,T]×[0,1].
   Proof: exponential-weight maximum principle + the m₀ = 1/Θ bootstrap; at an interior
   positive-violation extremum, Lemma T.1 gives σ ≥ 0, hence the operating point
   Ẑ¹ = A₁ + m̃σ ≥ 0 sits on the favorable side with no help from no-bluffing, and the
   source −2θ¹ + θ¹Sm̃ is beaten by the weight.
5. **(Corollaries; PROVEN.)** S.2: ρ_gen ≥ 1, 0 ≤ σ ≤ 2Θχ (σ > 0 interior),
   Ẑ¹ > Ẑ² everywhere, Ẑ¹ ≤ A₁, Ẑ² ≥ A₂. S.3: **G2 = (REG)**; Corollary V.4 holds
   conditional on (REG) + branch existence alone. S.4: failure ordering — sign loss and
   ρ_gen-degeneracy are provably never first; the G2-failure counterexample channel is
   gradient blow-up with signs intact, only.
6. **(Partial progress on (REG); PROVEN reductions + OPEN core.)** Prop R.1
   (quantitative interior nondegeneracy σ ≥ 2β₀χ/(1+β₀K/2)); Prop R.2 (logit chart:
   uniformly parabolic on ℝ, bounded coefficients, χ-free consistency identity
   q = ∂zH(A₁+qg₁) − ∂zH(A₂+qg₂), ρ_gen = 1 − (β¹g₁−β²g₂)); Observation 6.4
   (exponential sup-gradient calibration); Conjecture R (the precise surviving
   statement); §6.3 (tool-by-tool shortfall inventory, with fresh literature checks).
7. **(What is explicitly NOT claimed.)** No-bluffing propagation (G2-M) remains open
   exactly as attempt 3 left it — but is now off the critical path of Corollary V.4.
   (REG) remains open. N ≥ 3 untouched (attempt 3's refutation of exact no-bluffing
   there stands). OP-A and OP-B remain open.

**Nothing in attempts 1–21 or their verifications is refuted.** The one soft
recalibration: attempt 21 §8.3's discussion-level impression that gradients grow
"roughly linearly" is corrected to exponential-at-the-boundary (Observation 6.4, using
attempt 3's own verified ODE) — an interior-vs-sup-norm distinction, not an error in
any labeled claim.

---

## 1. The target, verbatim, and the prior art

### 1.1 (REG) and (SGN) as attempt 21 defines them (read from source)

Attempt 21 Proposition V.3 (for the N = 2 Markov equilibrium `Y^i = u_i(t, x_t)`,
`w_i := ∂ₓu_i`):

> **(REG)** u_i(τ,·) ∈ C³ in x with ∂ₓu_i, ∂ₓ²u_i bounded on [0,T]×[0,1], the PDE
> satisfied classically, and the consistency root nondegenerate (ρ_gen > 0 — automatic
> ≥ 1 under belief-monotonicity).

Attempt 21 Corollary V.4:

> **(SGN)** belief-monotone signs: `w₁ ≤ 0 ≤ w₂` (plus the structural β^i ≥ 0).

Corollary V.4 (conditional on (REG) + (SGN) + branch existence): **𝒦₀(𝐋_T) = {0}** at
every horizon T — no bifurcation route to an OP-A counterexample exists on the
belief-monotone Markov branch. Note carefully what (SGN) does *not* contain: the
**no-bluffing** signs `Ẑ¹ ≥ 0 ≥ Ẑ²` are NOT part of (SGN). Attempt 21's rigidity chain
needs only `ρ_gen ≥ 1`, and Theorem V.1(ii) derives that from `U¹ ≤ 0 ≤ U²` and
`β^i ≥ 0` alone. The structural β^i ≥ 0 is free (convexity of H). So the load-bearing
sign condition is belief-monotonicity of the gradient field, nothing more.

### 1.2 Where these conditions came from (rounds 1 and 3)

- **Attempt 1 §8.5 (the original Gap G2, 2026-08-02):** "Propagation of
  belief-monotonicity (w₁ ≤ 0 ≤ w₂) and an a-priori gradient bound γ(t) := ‖∇u(t,·)‖ < ∞
  for the quasilinear system of §7 for all T." It sketches a touching-point argument for
  the sign half and stops at: "what remains to control are the cross-terms through σ(w₂)
  entering the second-order coefficient … Not completed." The same section carries the
  twenty-rounds-old promissory note that attempt 21 finally wrote out (Corollary V.4).
- **Attempt 3 (branch `attempts/problem4-gap-g2`, adversarially CONFIRMED):** the direct
  G2 round. Its §6 ran the maximum-principle program for the **four-part** invariant
  **(I)**: `F := Ẑ¹ ≥ 0`, `G := −Ẑ² ≥ 0`, `w₁ ≤ 0 ≤ w₂`, and found: the boundary is
  fully protected (§6.1: `w₁(τ,1) ≡ 0`, `w₂(τ,0) ≡ 0`, closed boundary ODEs, collar
  bounds); **three of the four touching cases close** (§6.2: interior touching of w₁ or
  w₂ obeys `∂τw₁ ≤ −a·∂zH(Ẑ¹) ≤ aL₁·F⁻`, Grönwall-compatible *given control of the
  F-violation*; F and G cannot touch simultaneously); and **the F-touching case does NOT
  close** — the exact unsigned residue `½A₁σσ″ + A₁σX̄′ + (…)·∂τw₂`, every term
  proportional to A₁ rather than to F, is isolated as **Gap G2-M** (§6.3), "the honest
  hard core of N = 2 G2 at large horizon". Attempt 3 also REFUTED exact per-type
  no-bluffing for N ≥ 3 (its Corollary 3.3) and reformulated G2 as a violation-mass
  bound (its Prop 7.1).

### 1.3 The observation this round turns into a theorem

Attempt 3's four cases are **entangled only through no-bluffing**: its w-touching
closure bounds the source by the F-violation (`aL₁·F⁻`), so propagating the w-signs
appeared to require propagating the Ẑ-signs, and the Ẑ-sign case (G2-M) is the one that
never closed. That entanglement was forced by the *pre-attempt-21* architecture: rounds
2–19's rigidity needed the chord-slope sign ᾱ ≥ 0, which is a no-bluffing consequence
(attempt 3 Lemma 1.1) — so the four-part invariant was the only statement worth having,
and its weakest link blocked everything.

Attempt 21 changed which statement is load-bearing. (SGN) is the w-half alone. And the
w-half, it turns out, **closes autonomously**: at an interior extremum of the
w-violation, the sign of θ^i = ∂zH(Ẑ^i) needed for the source estimate does not require
the F/G invariant at all — it follows from `A₁ ≥ 0 ≥ A₂`, the extremal value of w itself,
and a new elementary lemma (Lemma T.1 below): *a violation of belief-monotonicity of size
below an explicit structural threshold cannot reverse the sign of the consistency root σ*.
This decouples the w-system's maximum principle from Gap G2-M entirely. The result
(Theorem S.1): **(REG) ⟹ (SGN)** — attempt 21's two named conditions reduce to one, and
the twenty-rounds-old obstruction G2-M, while still open, is no longer on the critical
path of Corollary V.4.

## 2. Setup: the equilibrium PDE system and the gradient system

### 2.1 The system (attempt 1 §7, thread normalization)

N = 2, values v = (+1, −1) (spread a = 2; general spreads rescale — Remark 2.3), prior
p₁ ∈ (0,1) (the PDE does not see it), H convex with H(0) = 0, ∂zH(0) = 0,
‖∂zH‖_∞ = Θ, Lip(∂zH) = L₁. Backward time τ = T − t, state x ∈ [0,1]:

> **(P)** `∂τu_i = ½σ²u_i″ − σX̄u_i′ + H(Ẑ_i)`, `u_i(0,·) = 0`, i = 1, 2,
> `Ẑ_i = A_i + w_iσ`, `w_i := u_i′ = ∂ₓu_i`, `A₁(x) = 2(1−x)`, `A₂(x) = −2x`,
> `θ^i := ∂zH(Ẑ_i)`, `X̄ = xθ¹ + (1−x)θ²`,
> **(C)** `σ = ψ(σ) := x(1−x)[∂zH(A₁ + w₁σ) − ∂zH(A₂ + w₂σ)]` (consistency root).

Write χ := x(1−x) ≤ ¼. Two unconditional pointwise facts used throughout:
`|σ| = χ|θ¹−θ²| ≤ 2Θχ ≤ Θ/2`, and `A₁ ≥ 0 ≥ A₂` with `A₁ − A₂ = 2`, `A_i′ = −2`.

### 2.2 Standing regularity, stated precisely

**(REG°) (this round's working form of attempt 21's (REG); H ∈ C²).** On [0,T]:
u_i(τ,·) ∈ C³([0,1]) for each τ, with u_i, w_i = u_i′, w_i′ = u_i″, w_i″ = u_i‴ jointly
continuous and bounded on [0,T]×[0,1]; the PDE (P) and the identity (C) hold pointwise
on [0,T]×[0,1]; and σ(τ,·) ∈ C¹([0,1]) with S := ∂ₓσ jointly continuous on
[0,T]×[0,1]. Write R := ∂ₓX̄ (continuous: θ^i = ∂zH(Ẑ_i) with Ẑ_i ∈ C¹ given w, σ ∈ C¹
and H ∈ C²).

*Relation to attempt 21's (REG):* two honest notes. (a) (REG)'s literal wording is
per-τ ("u_i(τ,·) ∈ C³ in x"); (REG°) asks joint (τ,x)-continuity of the same
derivatives up to u‴. The joint reading is the one attempt 21 itself uses — V.3 takes
the Itô drift of w_i(t, x_t), which needs w_i ∈ C^{1,2} jointly — so (REG°) is
(REG)-as-used; a verifier preferring the literal per-τ reading should note that the
standard parabolic interior upgrade would supply joint continuity, but that upgrade is
not performed here and (REG°) is the honest hypothesis (flagged again in §8.2 item 3).
(b) (REG) contains ρ_gen > 0, whose only role at this stage is to grant σ ∈ C¹ via the
implicit function theorem (ρ_gen = 1 − χ(β¹w₁ − β²w₂) is exactly `∂σ[σ − ψ(σ)]`,
attempt 21 Theorem V.1 = attempt 1 Lemma 6.1); (REG°) postulates σ ∈ C¹ directly, and
Corollary S.2 below then *derives* ρ_gen ≥ 1 — the ρ_gen clause moves from hypothesis
to conclusion. Nothing in this round weakens (REG)'s regularity content; the point of
(REG°) is only to make explicit which clauses each step consumes.

**Time-regularity of w (derived, not assumed).** Under (REG°), ∂τu_i equals the RHS of
(P), which is C¹ in x (u ∈ C³, σ ∈ C¹, H ∈ C²); hence ∂ₓ∂τu_i exists and is continuous,
and by the standard Schwarz criterion (f, ∂ₓf, ∂τf exist, ∂ₓ∂τf exists and is
continuous ⟹ ∂τ∂ₓf exists and equals it) **∂τw_i exists, is continuous, and equals
∂ₓ(RHS of (P))**. This is the only mixed-derivative fact the round uses.

### 2.3 Lemma W.0 (the gradient system; PROVEN, machine-checked S1)

Under (REG°) (H ∈ C²), on [0,T]×[0,1] (one-sided in x at the endpoints):

> **(W)** `∂τw_i = ½σ²w_i″ + σ(S − X̄)w_i′ − (SX̄ + σR)w_i + θ^i·(−2 + w_iS + σw_i′)`.

*Proof.* Differentiate (P) in x: `∂ₓ(½σ²u_i″) = σS w_i′ + ½σ²w_i″` (u_i″ = w_i′,
u_i‴ = w_i″); `∂ₓ(−σX̄u_i′) = −(SX̄ + σR)w_i − σX̄w_i′`;
`∂ₓH(Ẑ_i) = θ^i·Ẑ_i′ = θ^i(A_i′ + ∂ₓ(w_iσ)) = θ^i(−2 + w_i′σ + w_iS)`. Sum. This is
identical to attempt 3 §6.2's differentiated PDE (their σ′ = S, X̄′ = R) and to attempt
21 §5.1's x-differentiated PDE ((Q_ℛ) in field variables, with D^i − 2 = Ẑ_i′). Machine
check: `a22_sgn_check.py` S1, residual identically 0 in the jet variables. ∎

**Remark 2.3 (normalizations).** General values v₁ > v₂ replace 2 by the spread
a = v₁ − v₂ throughout (A₁ = a(1−x), A₂ = −ax, A_i′ = −a); every statement below holds
with 2 → a and the threshold constant in Lemma T.1 becoming a/Θ in place of 2/Θ.
Time-dependent H = H(t,z) with the standing normalization ∂zH(t,0) = 0 for all t goes
through verbatim (no step differentiates in t). H ∈ C² is used to make θ^i
differentiable in x; for the [QZ] class in general (∂zH merely Lipschitz) (W) holds only
a.e. and the pointwise evaluations below would need a mollification argument — not done
here; both benchmark families (reference H ∈ C^∞; Q(c,R) away from its provably
inactive cap) are C² on the operating range.

## 3. Lemma B.1 — the boundary collapse (attempt 3 §6.1, restated under (REG°))

**Lemma B.1 (PROVEN under (REG°); no sign hypothesis anywhere).** On [0,T]:

(i) `σ(τ,0) = σ(τ,1) = 0`; `Ẑ¹(τ,0) = 2`, `Ẑ²(τ,0) = 0`, `Ẑ¹(τ,1) = 0`,
`Ẑ²(τ,1) = −2`; hence `θ¹(τ,1) = θ²(τ,0) = ∂zH(0) = 0` and
**`X̄(τ,0) = X̄(τ,1) = 0`**.

(ii) `S(τ,0) = (θ¹−θ²)(τ,0) = ∂zH(2) =: q ≥ 0` and
`S(τ,1) = −(θ¹−θ²)(τ,1) = −(−∂zH(−2)) = ∂zH(−2) =: −q̃ ≤ 0` (q̃ := −∂zH(−2) ≥ 0).

(iii) The gradient system (W) restricted to the boundary lines collapses to linear ODEs
in τ, with explicit solutions:

> `∂τw₁(τ,1) = 0` ⟹ **`w₁(·,1) ≡ 0`**;  `∂τw₂(τ,0) = 0` ⟹ **`w₂(·,0) ≡ 0`**;
> `∂τw₁(τ,0) = q(−2 + q·w₁(τ,0))` ⟹ **`w₁(τ,0) = (2/q)(1 − e^{q²τ}) ≤ 0`**
> (if q = 0: w₁(·,0) ≡ 0);
> `∂τw₂(τ,1) = q̃(2 + q̃·w₂(τ,1))` ⟹ **`w₂(τ,1) = (2/q̃)(e^{q̃²τ} − 1) ≥ 0`**
> (if q̃ = 0: w₂(·,1) ≡ 0).

In particular **`w₁ ≤ 0 ≤ w₂` holds identically on the two boundary lines, for every τ,
unconditionally** — before any sign information in the interior.

*Proof.* (i): σ = χ(θ¹−θ²) with θ's bounded and χ(0) = χ(1) = 0; then
Ẑ_i(τ,0) = A_i(0) + w_i·0 = A_i(0), Ẑ_i(τ,1) = A_i(1); X̄(τ,0) = 0·θ¹ + 1·θ²(τ,0) =
∂zH(Ẑ²(τ,0)) = ∂zH(0) = 0, symmetrically at x = 1. (ii): S = ∂ₓσ =
(1−2x)(θ¹−θ²) + χ·∂ₓ(θ¹−θ²); the second term vanishes at x ∈ {0,1} (χ = 0, ∂ₓθ^i
bounded under (REG°)), the first evaluates as displayed using (i). (iii): substitute
into (W). At x = 1: σ = 0 kills the diffusion and both transport terms; X̄ = 0 kills the
zeroth-order term; θ¹(τ,1) = 0 kills the source — ∂τw₁(τ,1) = 0 with w₁(0,1) = 0.
At x = 0: σ = 0 and X̄ = 0 as before, leaving ∂τw₁(τ,0) = θ¹(τ,0)(−2 + w₁S)(τ,0) =
q(−2 + qw₁): a scalar linear ODE with constant coefficients (q is τ-independent because
Ẑ¹(τ,0) = 2 identically); solve. The w₂ lines are the mirror computations. All ODE
solutions have the displayed signs because q, q̃ ≥ 0 (∂zH nondecreasing through
∂zH(0) = 0). ∎

*Provenance.* (iii)'s identities `w₁(τ,1) ≡ 0` and the x = 0 ODE
`w₁(τ,0) = (a/q)(1 − e^{q²τ})` are attempt 3 §6.1's, adversarially verified there
(numerically ×3, including the grid-refinement test showing attempt 1's "max w₁"
column is the one-sided-FD artifact −½u₁ₓₓ(τ,1)h). What is added here is only the
observation that they need no invariant hypothesis — the sources have the right signs
unconditionally — and the explicit w₂(τ,1) mirror. The degenerate boundary, which
attempt 21 §8.3 named as "the one place I would bet against myself" for (REG), is for
the *sign* half the easiest part of the domain: the maximum principle never has to fight
it, because the invariant is pinned there by ODEs.

## 4. Lemma T.1 — the threshold lemma (new)

The single new ingredient. It supplies, at points of *positive* sign violation, exactly
the fact that attempt 3 obtained from the F/G (no-bluffing) invariant — the sign of σ —
from the w-data alone.

**Lemma T.1 (PROVEN).** Let H be convex with ∂zH nondecreasing, ∂zH(0) = 0,
‖∂zH‖_∞ = Θ. Fix a point (x, W₁, W₂) ∈ [0,1]×ℝ² and let σ₀ be **any** real number
satisfying the consistency identity

> `σ₀ = x(1−x)[∂zH(A₁ + W₁σ₀) − ∂zH(A₂ + W₂σ₀)]`.

If `W₁ ≤ m` and `W₂ ≥ −m` for some `m ≥ 0` with **`mΘ < 2`**, then `σ₀ ≥ 0`.

*Proof.* Suppose σ₀ < 0. From the identity, |σ₀| ≤ 2Θχ ≤ Θ/2. Write
Ẑ¹ − Ẑ² = (A₁ − A₂) + (W₁ − W₂)σ₀ = 2 + (W₁ − W₂)σ₀. Two cases. If W₁ − W₂ ≤ 0, then
(W₁ − W₂)σ₀ ≥ 0 and Ẑ¹ − Ẑ² ≥ 2 > 0. If 0 < W₁ − W₂ ≤ m − (−m) = 2m (using the two
one-sided bounds), then (W₁ − W₂)σ₀ ≥ 2m·σ₀ ≥ −2m|σ₀| ≥ −mΘ, so
Ẑ¹ − Ẑ² ≥ 2 − mΘ > 0. In both cases Ẑ¹ > Ẑ², hence ∂zH(Ẑ¹) ≥ ∂zH(Ẑ²) (monotonicity),
hence σ₀ = χ[∂zH(Ẑ¹) − ∂zH(Ẑ²)] ≥ 0 — contradicting σ₀ < 0. ∎

**Remarks.**
1. *(Scope.)* The lemma is pointwise and root-agnostic: it constrains **every** root of
   the consistency equation at such a point, not a selected branch. No regularity, no
   PDE, no other invariant component is used — only the identity, convexity, and
   ∂zH(0) = 0. In particular it applies along any (REG°) branch at any point where the
   current violation of belief-monotonicity is < 2/Θ.
2. *(The constant is sharp in kind, and the hypothesis does real work.)* For violations
   well above the threshold genuinely negative roots exist inside the model's own
   coefficient ranges: e.g. reference H (Θ = 1), x = ½, W₁ = +10 = −W₂ (violation 10)
   has THREE roots, {−0.4839, −0.1261, +0.4930} — two of them negative (computed and
   committed, `a22_sgn_check.py` S2 witness row; the MC — 3·10⁴ draws per model at the
   near-critical threshold m₀ = 1.9/Θ, violation magnitudes up to 50 on the
   sign-respecting side — finds no negative root on either benchmark H, minima
   +1.3·10⁻⁵ / +1.4·10⁻⁴, as the lemma proves). So the lemma is not vacuous
   monotonicity — the threshold separates two genuinely different regimes of the
   consistency map, on the far side of which even root-*uniqueness* fails.
3. *(Special case m = 0.)* Under exact belief-monotonicity, σ ≥ 0 everywhere; if
   moreover ∂zH is strictly increasing on [A₂(x), A₁(x)], the case analysis gives
   Ẑ¹ − Ẑ² ≥ 2 − (W₂ − W₁)·0 ⟹ at σ₀ = 0 the identity would read
   0 = χ[∂zH(A₁) − ∂zH(A₂)] > 0 for x ∈ (0,1): **σ > 0 in the open interval** — the
   diffusion is nondegenerate in the interior (quantified in Proposition R.1 below).

## 5. Theorem S.1 — (REG) ⟹ (SGN) (new), and its corollaries

### 5.1 The theorem

**Theorem S.1 (PROVEN).** Let H ∈ C² be convex with H(0) = 0, ∂zH(0) = 0,
‖∂zH‖_∞ = Θ < ∞, and let (u₁, u₂, σ) satisfy (REG°) on [0,T] (§2.2). Then

> **`w₁ ≤ 0 ≤ w₂` on [0,T]×[0,1]** — (SGN) holds on the whole interval.

*Proof.* Set the violation size `v(τ) := max{ sup_x w₁(τ,x)⁺, sup_x w₂(τ,x)⁻, 0 }`
(continuous in τ under (REG°); v(0) = 0 since w_i(0,·) ≡ 0). Fix the threshold
m₀ := 1/Θ (so m₀Θ = 1 < 2, satisfying Lemma T.1 with margin), and the constants

> `C₁ := sup_{[0,T]×[0,1]} |SX̄ + σR| < ∞`, `C₂ := sup |S| < ∞`, `λ := C₁ + ΘC₂ + 1`,

finite by (REG°) (continuity on a compact set).

**Step 1 (bootstrap set).** Let 𝒯 := { τ̄ ∈ [0,T] : v(τ) ≤ m₀ for all τ ∈ [0, τ̄] }.
𝒯 is a nonempty closed interval [0, τ̄\*] (v continuous, v(0) = 0 < m₀).

**Step 2 (exponential-weight maximum principle on [0, τ̄\*]).** Claim: v ≡ 0 on
[0, τ̄\*]. Suppose first M := sup_{[0,τ̄\*]×[0,1]} e^{−λτ}w₁ > 0. The sup is attained at
some (τ₀, x₀) (continuity, compactness), with τ₀ > 0 (w₁(0,·) = 0) and — by Lemma B.1 —
x₀ ∈ (0,1) (on the boundary lines w₁ ≤ 0 < e^{λτ₀}M). Write m̃ := w₁(τ₀,x₀) =
e^{λτ₀}M > 0; note m̃ ≤ v(τ₀) ≤ m₀ and w₂(τ₀,x₀) ≥ −v(τ₀) ≥ −m₀ (definition of 𝒯).

At (τ₀,x₀): interior max in x of φ := e^{−λτ}w₁ gives `w₁′ = 0`, `w₁″ ≤ 0`; max in τ
along x = x₀ over [0, τ̄\*] attained at τ₀ > 0 gives `∂τφ(τ₀,x₀) ≥ 0` (left derivative
if τ₀ = τ̄\*), i.e. `∂τw₁ ≥ λm̃`. By **Lemma T.1** (violations ≤ m₀ at (τ₀,x₀),
m₀Θ < 2, and (C) holds pointwise): `σ(τ₀,x₀) ≥ 0`. Hence
`Ẑ¹(τ₀,x₀) = A₁(x₀) + m̃·σ(τ₀,x₀) ≥ 0` (all three factors nonnegative), so
`θ¹(τ₀,x₀) = ∂zH(Ẑ¹) ≥ ∂zH(0) = 0`, and `0 ≤ θ¹ ≤ Θ`. Now evaluate (W) at (τ₀,x₀):

> `∂τw₁ = ½σ²w₁″ + σ(S−X̄)·0 − (SX̄+σR)m̃ + θ¹(−2 + m̃S + σ·0)`
> `≤ 0 + C₁m̃ + (−2θ¹) + θ¹|S|m̃ ≤ (C₁ + ΘC₂)·m̃ = (λ−1)m̃`,

using w₁″ ≤ 0, |SX̄+σR| ≤ C₁, θ¹ ≥ 0 (so −2θ¹ ≤ 0), and 0 ≤ θ¹ ≤ Θ, |S| ≤ C₂.
This contradicts ∂τw₁ ≥ λm̃ > (λ−1)m̃. Hence M ≤ 0, i.e. w₁ ≤ 0 on [0,τ̄\*]×[0,1].

The mirror case: suppose M₂ := sup e^{−λτ}(−w₂) > 0, attained at interior (τ₀,x₀)
(boundary excluded by Lemma B.1: w₂ ≥ 0 there), value m̃ := −w₂(τ₀,x₀) ∈ (0, m₀].
Interior min of w₂ gives w₂′ = 0, w₂″ ≥ 0; the weight gives ∂τw₂ ≤ λw₂ = −λm̃. Lemma
T.1 gives σ ≥ 0 at the point, so `Ẑ²(τ₀,x₀) = A₂(x₀) − m̃σ ≤ 0`, `−Θ ≤ θ² ≤ 0`. Then

> `∂τw₂ = ½σ²w₂″ + 0 + (SX̄+σR)m̃ + θ²(−2 − m̃S) ≥ 0 − C₁m̃ − Θ C₂ m̃ = −(λ−1)m̃`,

(θ²(−2) = 2|θ²| ≥ 0; |θ²Sm̃| ≤ ΘC₂m̃) — contradicting ∂τw₂ ≤ −λm̃. Hence w₂ ≥ 0 on
[0,τ̄\*]×[0,1]. So v ≡ 0 on [0, τ̄\*].

**Step 3 (continuity extension).** If τ̄\* < T: v(τ̄\*) = 0 and v is continuous, so
there is δ > 0 with v ≤ m₀ on [0, τ̄\* + δ] — contradicting maximality of τ̄\*. Hence
τ̄\* = T and, by Step 2, v ≡ 0 on [0,T]: w₁ ≤ 0 ≤ w₂ everywhere. ∎

### 5.2 Why this does not contradict twenty rounds of "G2 open"

The proof has exactly two non-classical ingredients, and both are recent or new:
(i) the *statement* — belief-monotonicity alone, without no-bluffing — only became the
load-bearing sign condition with attempt 21's Theorem V.1(ii) (ρ_gen ≥ 1 from U-signs
alone); rounds 2–19 needed the chord sign ᾱ ≥ 0, i.e. no-bluffing, so the natural
invariant was attempt 3's four-part (I), whose F-touching case (G2-M) is genuinely
obstructed — nothing here closes it. (ii) the *mechanism* — Lemma T.1 replaces the F/G
invariant at positive-violation extrema; attempt 3's w-touching estimate
`∂τw₁ ≤ aL₁·F⁻` was correct but pessimistic in exactly this respect: at a w₁-extremum
the operating point Ẑ¹ = A₁ + w₁σ is *automatically* on the favorable side, given only
the σ-sign, which the threshold lemma extracts from the fixed point with no help. The
perpetual-touching difficulty (w ≡ 0 at τ = 0 and on the pinned boundary lines — no
"first touching time" with strict pre-touch inequality) is handled by the quantitative
m₀-bootstrap rather than a first-touch argument; this is why attempt 1 §8.5's
touching-point sketch could not be completed as sketched.

### 5.3 Corollaries

**Corollary S.2 (the derived sign package; PROVEN under (REG°)).** On [0,T]×[0,1]:
(i) `ρ_gen = 1 − χ(β¹w₁ − β²w₂) ≥ 1` pointwise (attempt 21 Theorem V.1(ii) applied to
the now-proven signs; β^i = ∂²H(Ẑ_i) ≥ 0 by convexity) — attempt 21's (REG) clause
"consistency root nondegenerate" is *derived*, with the quantitative bound ≥ 1;
(ii) `0 ≤ σ ≤ 2Θχ`, with σ > 0 on (0,1) wherever ∂zH is strictly increasing on
[A₂(x), A₁(x)] (Lemma T.1 Remark 3);
(iii) `Ẑ¹ − Ẑ² = 2 + (w₁ − w₂)σ ≤ 2` ((w₁−w₂)σ ≤ 0), and **Ẑ¹ > Ẑ² everywhere**:
if Ẑ¹ ≤ Ẑ² at a point then monotonicity gives σ = χ(θ¹−θ²) ≤ 0, so σ = 0 by (ii), and
then Ẑ¹ − Ẑ² = 2 > 0 — contradiction; (iv) `Ẑ¹ ≤ A₁` and `Ẑ² ≥ A₂` (w₁σ ≤ 0 ≤ w₂σ).

**Corollary S.3 (Gap G2 collapses to (REG); attempt 21 Corollary V.4 restated).** Let H
be admissible (as in S.1) and suppose the Markov equilibrium branch exists on [0,T] and
satisfies (REG). Then (SGN) holds (Theorem S.1), ρ_gen ≥ 1 (Corollary S.2), and hence
— by attempt 21 Propositions V.3 + Theorem V.2, whose hypotheses are now all supplied —

> **𝒦₀(𝐋_T) = {0}: the realizable variational operator has trivial kernel at horizon
> T, conditional on (REG) + branch existence ALONE.**

The conditional structure of Corollary V.4 loses one of its three named hypotheses;
G2 = (REG) + (SGN) reduces to G2 = (REG).

**Corollary S.4 (failure ordering; the sign-flip counterexample route is closed).**
Define the maximal classical horizon `τ_max ∈ (0, ∞]` of a branch as the supremum of T
such that (REG°) holds on [0,T]. Then on [0, τ_max): (SGN) holds, ρ_gen ≥ 1, and
σ ∈ [0, 2Θχ]. Consequently, along any classical branch:
(a) **loss of belief-monotonicity can never be the first failure** — a sign violation
at some τ would contradict Theorem S.1 applied on [0, τ] ⊂ [0, τ_max);
(b) **degeneracy of the consistency root (ρ_gen → 0) can never be the first failure** —
ρ_gen ≥ 1 up to τ_max;
(c) therefore attempt 21 §8.2's counterexample route 1 ("an admissible H whose
equilibrium loses belief-monotonicity or has gradient blow-up") narrows to its second
half only: **a G2 failure must be a regularity failure — gradient/classicality blow-up
at a finite τ_max — with the sign structure intact on all of [0, τ_max)**. A
"bluffing-branch" or "sign-flip" counterexample on the Markov realizable slice does not
exist as a first failure mode.

**Remark S.5 (what is NOT proven).** (i) No-bluffing (Ẑ¹ ≥ 0 ≥ Ẑ²) is *not* derived:
under (SGN) alone, Ẑ¹ = A₁ + w₁σ can in principle go negative near x = 1 if
(−w₁)σ > A₁ — the region where attempt 3's G2-M residue lives. G2-M stands exactly as
attempt 3 left it; it is simply no longer needed for Corollary V.4 (it remains relevant
to the chord-sign hypotheses of the *frozen* theory and to any future general-position
nonlinear (G1-type) argument that needs chord signs). (ii) Theorem S.1 is N = 2. At
N ≥ 3 attempt 3 Corollary 3.3 refutes exact per-type no-bluffing on the equilibrium
branch itself; whether the N ≥ 3 analogue of belief-monotonicity (whatever the correct
statement is — plausibly the single-crossing property of attempt 3 §3.6) propagates is
untouched. (iii) Nothing here proves (REG) — see §6.

## 6. Partial progress on (REG): nondegeneracy, the log chart, and the honest remaining gap

(REG) itself — global-in-horizon classical regularity with bounded first/second
x-derivatives — is not proven this round and I do not claim otherwise. What follows are
two proven structural reductions that reshape what (REG) *is*, and a precise statement
of what remains with an honest account of why each off-the-shelf tool falls short.

### 6.1 Proposition R.1 — quantitative interior nondegeneracy (PROVEN)

**Proposition R.1.** Assume (SGN) at a point (τ,x) (available from Theorem S.1 wherever
(REG°) holds up to that time), `max(|w₁|, w₂) ≤ K`, and ∂²H ≥ β₀ > 0 on
[−Z_K, Z_K] where Z_K := 2 + ΘK/2 (note |Ẑ_i| ≤ |A_i| + K|σ| ≤ 2 + KΘ/2 = Z_K always;
if additionally no-bluffing holds, Ẑ_i ∈ [−2, 2] by Corollary S.2(iv) and one may take
Z_K = 2). Then

> **`σ ≥ 2β₀χ / (1 + 2β₀Kχ) ≥ 2β₀χ/(1 + β₀K/2)`,  χ = x(1−x).**

*Proof.* By Corollary S.2, σ ≥ 0 and Ẑ¹ > Ẑ² with
Ẑ¹ − Ẑ² = 2 − (w₂ − w₁)σ ≥ 2 − 2Kσ. Both operating points lie in [−Z_K, Z_K], where
∂zH has modulus of increase ≥ β₀: θ¹ − θ² ≥ β₀(Ẑ¹ − Ẑ²) ≥ β₀(2 − 2Kσ). Hence
σ = χ(θ¹ − θ²) ≥ 2β₀χ − 2β₀Kχσ; solve for σ. ∎

**Reading.** Together with the unconditional upper bound σ ≤ 2Θχ this pins the
diffusion between two multiples of χ: **the only interior degeneracy mechanism is
gradient blow-up** (K → ∞ degrades the constant; no independent "σ collapses in the
interior" failure mode exists while gradients are bounded and H is locally uniformly
convex on the operating range). For the reference model β₀ = (1 + Z_K²)^{−3/2} > 0 for
every K; for Q(c,R) uniform convexity holds on the operating range exactly while the
cap is inactive — |Ẑ| ≤ 2 < R = 3 is guaranteed by Corollary S.2(iii)/(iv) whenever
no-bluffing holds, and measured with margin 1 on the computed branch (attempt 21 §6.2);
without no-bluffing the guarantee needs ΘK/2 < R − 2, an honest smallness in K.

### 6.2 Proposition R.2 — the log chart removes the boundary degeneracy (PROVEN)

Let `y := log(x/(1−x))`, `x = e^y/(1+e^y)`, `dx/dy = χ`, and set
`ũ_i(τ,y) := u_i(τ,x(y))`, `g_i := ∂_yũ_i = χw_i`, `q := σ/χ = θ¹ − θ²`.

**Proposition R.2.** (i) Under (REG°) the system (P) is equivalent on (0,1) to

> **(P̃)** `∂τũ_i = ½q²∂_y²ũ_i + b·∂_yũ_i + H(Ẑ_i)`, `b := ½q² tanh(y/2) − qX̄`,
> `Ẑ_i = A_i(x(y)) + q·g_i`,

with the consistency identity in the χ-free form
**`q = ∂zH(A₁ + qg₁) − ∂zH(A₂ + qg₂)`** and
`ρ_gen = 1 − (β¹g₁ − β²g₂)` (attempt 21's weight, χ-free in the g-variables).
(ii) All coefficients are bounded by model constants: |q| ≤ 2Θ, and
|b| ≤ |½q² tanh(y/2)| + |qX̄| ≤ 2Θ² + 2Θ² = 4Θ². (iii) Under the hypotheses of
Proposition R.1 with K := sup ‖w‖_∞, the system (P̃) is **uniformly parabolic on all of
ℝ**: `q ≥ q₀(K) := 2β₀/(1 + β₀K/2) > 0`. (iv) `|g_i| ≤ Kχ(y) → 0` as y → ±∞, and the
boundary lines x ∈ {0,1} are pushed to y = ±∞, where the dynamics are the explicit ODEs
of Lemma B.1.

*Proof.* (i)–(ii): ∂ₓ = (1/χ)∂_y, ∂ₓ² = (1/χ²)∂_y² − (χ′/χ²)∂_y with χ′ = 1 − 2x =
−tanh(y/2); substitute and use σ = qχ, w_iσ = g_iq; the χ in (C) cancels. Machine
check: `a22_sgn_check.py` S4, residuals identically 0. (iii): Proposition R.1 divided
by χ. (iv): |g_i| = χ|w_i|. ∎

**Reading.** Attempt 21 §8.3 flagged "(REG) up to the degenerate boundary" as the note's
weakest point. Proposition R.2 says the degeneracy is a coordinate artifact at the level
of the *equation*: in the log chart the problem is a uniformly parabolic (given a
gradient bound and local uniform convexity) quasilinear diagonal 2-system on ℝ with
bounded smooth coefficient functions of (y, g₁, g₂) — no boundary, no degeneracy, and
the implicit coefficient q(y, g₁, g₂) is C¹ wherever ρ_gen > 0 (implicit function
theorem — and ρ_gen ≥ 1 under the signs, which Theorem S.1 provides). The honest
residue: (REG)'s norm is ‖w‖_∞ = ‖g/χ‖_∞ — a *weighted* gradient bound in the chart
(decay of g at the rate χ(y) ~ e^{−|y|}) — so the chart removes the degeneracy of the
operator but not the weight in the target norm; Lemma B.1 pins the boundary values of w
themselves (bounded explicitly, e.g. |w₁(τ,0)| = (2/q)(e^{q²τ}−1)), so what remains is
the transition layer between the ODE lines and the uniformly parabolic interior.

### 6.3 The remaining gap, stated precisely (OPEN), and why each standard tool falls short

**Gap (REG), post-reduction form.** For admissible H (C², locally uniformly convex on
the operating range) and each T < ∞: show that the maximal classical branch of (P)
(equivalently (P̃)) starting from u ≡ 0 satisfies
`sup_{[0,T]} ‖∂ₓu(τ,·)‖_∞ + ‖∂ₓ²u(τ,·)‖_∞ < ∞` — equivalently, that its maximal
existence horizon is +∞. By Corollary S.4 this is the *only* remaining failure mode on
the Markov realizable slice; by §6.1–6.2 it is a pure gradient-bound question for a 1-D
uniformly parabolic diagonal quasilinear 2-system whose shared diffusion coefficient
½q(y, g₁, g₂)² depends on **both** components' gradients through an implicit (but
C¹-nondegenerate, ρ_gen ≥ 1) scalar equation.

Why the natural tools do not close it as-is (each checked against the actual structure,
with fresh literature searches this round; citations at end):

1. **Scalar 1-D quasilinear theory (LSU Ch. V–VI; Kruzhkov; Lieberman).** Delivers
   global gradient bounds for a *single* equation a(x,u,u′)u″ + b under structure
   conditions. Our principal coefficient depends on the *other* component's gradient;
   the classical Bernstein computation for v := w_i² produces cross terms
   `σS·w_i′` with S linear in **both** w₁′, w₂′ — at an extremum of w₁ nothing controls
   w₂′. No scalar theorem applies.
2. **Diagonal-systems theory (Amann's dynamic theory / maximal regularity).** Gives
   local existence, a maximal solution, and continuation criteria — but the criteria
   are in norms at least as strong as the C¹-type norm one is trying to bound (typically
   an interpolation norm between C¹ and C²; global existence requires an a priori bound
   in such a norm plus nondegeneracy). So Amann's theory converts (REG) into exactly the
   gradient bound above — useful framing (it is why "gradient bound" and "(REG)" are
   interchangeable here), not a proof. (Checked at statement level against Amann's
   maximal-regularity survey; the precise criterion norm was not independently
   re-derived and no step here leans on it.)
3. **Krylov–Safonov / De Giorgi–Nash–Moser.** Give interior Hölder continuity of *u*
   for linear equations with measurable coefficients — two derivatives short of what
   (REG) needs; gradient-level regularity needs coefficient continuity that itself
   involves the unknown gradients (the loss-of-derivative loop). The 1-D divergence-form
   rewrite `∂τu = (½σ²u′)′ − σ(S+X̄)u′ + H` re-introduces S in the drift: same loop.
4. **Kimura/Epstein–Mazzeo degenerate theory.** Their operators degenerate *linearly*
   (x∂ₓ²-type) at the boundary with a specific structure theory (anisotropic Hölder
   spaces); our degeneracy is *quadratic* (σ² ~ χ²) and quasilinear. Feller-wise the
   boundary is natural/inaccessible rather than exit/entrance; Proposition R.2 is the
   correct normalization, and it shows the Kimura theory is not the right frame here at
   all (and is not needed).
5. **Invariant-region theory (Chueh–Conley–Smoller / Weinberger).** Requires
   reaction-coupled systems with diffusion independent of the gradient and
   quasi-monotone coupling; already checked and found inapplicable by attempt 3
   (checklist 9). Theorem S.1 is *not* an instance of it — the coupling runs through
   the gradient-dependent principal part and the implicit fixed point, which is exactly
   why Lemma T.1 was needed.

**What a proof of (REG) most plausibly looks like from here** (assessment, not a
result): a Bernstein-type estimate in the log chart for a functional of (g₁, g₂)
adapted to the shared implicit diffusion — the natural candidates are
`P := ½(g₂ − g₁) ≥ 0` (equal to ½(|g₁|+|g₂|) under the now-proven signs, so a single
scalar controls both gradients) and the weight ρ_gen = 1 − (β¹g₁ − β²g₂) ≥ 1 itself,
whose logarithm is a natural Lyapunov candidate — combined with the explicit boundary
ODEs of Lemma B.1 as barriers for the transition layer. The obstruction to a naive such
computation is concrete: differentiating (P̃) in y produces the cross term
`(∂_yq)·∂_yg_i` with ∂_yq = (implicit-function formula) linear in both ∂_yg₁, ∂_yg₂ —
at an extremum of any scalar functional of (g₁,g₂) the *other* gradient combination
survives unsigned. For the capped-quadratic family Q(c,R) there is a family-specific
cancellation worth recording: β¹ = β² = 1/c on the no-cap event, so the coefficient of
the aligned-gradient direction in ∂_yq is x(1−x)(β¹ − β²)-type sums that partially
collapse — a concrete first target for a future round (attack (REG) for Q(1,3) before
general H). The numerically-measured (grid-resolved, interior-dominated) gradient
tables grow roughly linearly in τ on all computed branches (reference to τ = 20;
attempt 3's spread-3 to τ = 8 and asymmetric-H to τ = 6; Q(1,3) to τ = 8) — but the
*exact* boundary traces of Lemma B.1 grow exponentially, and the two must be reconciled
honestly:

**Observation 6.4 (the true gradient growth is exponential-in-τ at the boundary, and
this calibrates (REG)'s difficulty; PROVEN given Lemma B.1).** Lemma B.1 gives, exactly,
`|w₁(τ,0)| = (2/q)(e^{q²τ} − 1)` with q = ∂zH(2) (reference model: q² = (2/√5)² = 0.8;
Q(1,3): q² = 4). So `‖w(τ)‖_∞ ≥ (2/q)(e^{q²τ} − 1)` grows **exponentially** in the
horizon on every (REG°) branch with q > 0. Three consequences. (a) Any proof of (REG)
must produce an exponential-in-T bound — attempt 3's τ_D-type identification arguments
(which need 2NB·L² < 1, i.e. small gradients) can never reach large τ, consistent with
that round's own diagnosis ("the boundary-layer growth of |∂ₓu| is what stalls it").
(b) This does *not* threaten (REG) itself: (REG) asks finiteness at each fixed T, and
the boundary traces are finite for every finite τ. (c) The "roughly linear" growth
visible in every committed gradient table (attempt 1 §7.1's max|w₁| column; attempt 21's
maxw1/minw2 columns) is the *interior* gradient: the exponential lives in a boundary
layer that no committed grid resolves — attempt 3 §6.1's FD-artifact analysis already
established this mechanism at x = 1, and its numerics matched the x = 0 exponential ODE
to 1–5% until the layer outran the grid. Attempt 21 §8.3's passing impression
("gradients grow roughly linearly in τ") should be read as an interior statement; the
sup-norm statement is exponential, exactly. The correct conjecture is:

> **Conjecture R (the surviving quantitative form of (REG)).** For admissible H ∈ C²,
> locally uniformly convex on [−2, 2], the maximal classical branch has
> `‖∂ₓu(τ,·)‖_∞ ≤ C₁(H) e^{C₂(H) τ}` for all τ, with C₂ of the order of
> max(∂zH(2)², ∂zH(−2)²) — i.e. gradient growth is governed by the boundary ODEs and
> never blows up in finite time.

This is where the problem now stands: not "prove a gradient bound" in the abstract, but
prove that the *interior* cannot outrun the boundary ODEs' exponential — a comparison /
barrier statement for which the log-chart uniform parabolicity (Prop R.2) plus the
pinned boundary data (Lemma B.1) are exactly the right ingredients, and which no
off-the-shelf theorem supplies because of the two-component implicit coupling in q.

## 7. Consistency sweep against attempts 1–21

Because a resolution of a 20-round-old gap component must be checked against everything
that ever touched it, each contact point is listed with its resolution:

1. **Attempt 1 §8.5 (the sketch).** Its touching-point computation is the m̃ = 0 slice
   of Step 2; its stated obstruction ("cross-terms through σ(w₂) entering the
   second-order coefficient") dissolves because at an interior max the diffusion term
   ½σ²w₁″ is ≤ 0 for *any* σ — the cross-dependence of σ on w₂ never needs to be
   controlled, only σ's **sign** does, and only at positive-violation points (Lemma
   T.1). Attempt 1 §7.4's numerics (signs exact at all tested horizons) are what
   Theorem S.1 predicts. No conflict.
2. **Attempt 2 Theorem B (frozen multiplicity under sign violation).** Needs frozen
   coefficients with chord sign ᾱ < 0 sustained (a no-bluffing-type violation of the
   *chord* data of a solution pair, not a belief-monotonicity violation of one
   equilibrium's gradient), and attempt 20 RG.4 proved the frozen class contains no
   equilibrium linearization anyway. Theorem S.1 does not claim chord signs; no
   contact, no conflict.
3. **Attempt 3.** The direct predecessor. Nothing in it is refuted: its §6.1 boundary
   structure is *used* (Lemma B.1); its §6.2 w-touching estimate is correct and is here
   strengthened (the F⁻ term removed via Lemma T.1); its §6.3 G2-M obstruction stands
   — it obstructs **no-bluffing** propagation, which Theorem S.1 does not claim
   (Remark S.5(i)); its Corollary 3.3 (N ≥ 3 refutation of exact no-bluffing) concerns
   Ẑ-signs at N ≥ 3 and is untouched by an N = 2 w-sign theorem. Its Prop 7.1
   (violation-mass reformulation) remains the right target for the *frozen/chord*
   architecture; the *realizable-slice* architecture no longer needs it.
4. **Attempts 4–6 (G1 line), 7–8 (blow-up/non-Markov).** Concern the freed-coefficient
   Riccati field of the *difference* system, whose blow-up (attempt 7 Theorem 5.2,
   attempt 8 Corollary 2.6) is a property of manufactured non-equilibrium coefficient
   families. Theorem S.1 concerns the equilibrium's own PDE branch. The two dividing
   lines were already reconciled by attempt 21 (Remark V.1′, §5.2): the freed field
   blows up; the equilibrium's gradient field is healthy iff (REG). Consistent.
5. **Attempts 9–19 (staged/spectral chain, the proven crossing).** All live on the
   staged/frozen operator that RG.1/RG.3/RG.4 (attempt 20, twice CONFIRMED) proved
   unrealizable. Attempt 19's kernel is real and stands; it is not the linearization of
   any equilibrium; Theorem S.1 says nothing about it. No conflict.
6. **Attempt 20 §6 (diagonal-slice crossing D1).** Frozen-deterministic family, field
   blows up at L\*(D1); attempt 21 already reconciled this with V.4 (different
   operator). Theorem S.1 adds: on the *realizable* slice the sign hypotheses of V.4
   are not merely plausible but derived from (REG) — sharpening, not contradicting.
7. **Attempt 21.** Theorems V.0–V.2 are used as proven; Proposition V.3's (REG) is the
   hypothesis this round consumes; Corollary V.4's three conditions become two
   (Corollary S.3). The one soft correction: a21 §8.3's aside that "the numerics say
   gradients grow roughly linearly in τ" is an interior-gradient statement — the exact
   sup-norm growth is exponential (Observation 6.4, via attempt 3's own boundary ODE) —
   this corrects an impression in a discussion section, not any labeled claim.
8. **Numerics across the thread.** Every committed branch (reference τ ≤ 20; attempt
   3's spread-3 τ ≤ 8, asymmetric-H τ ≤ 6; Q(1,3) τ ≤ 8) shows exact belief-monotone
   signs — mandatory, given Theorem S.1, wherever those branches are classical; the
   theorem also *explains* why no numerical experiment across 21 rounds ever found a
   sign violation on an equilibrium branch: there is none to find while the branch
   stays classical, at any horizon.

## 8. Honest self-assessment

### 8.1 What is delivered, at what strength

- **Theorem S.1 ((REG) ⟹ (SGN)): PROVEN**, for N = 2, H ∈ C² admissible, under
  (REG°) — the classical, jointly-continuous reading of attempt 21's (REG), which is
  the reading V.3 itself uses (§2.2 note (a)). The proof is short,
  self-contained, elementary (one new lemma + a weighted maximum principle + attempt
  3's verified boundary structure), and machine-guarded where it is mechanical (S1/S4
  residuals; S2/S3 Monte-Carlo corroboration of the two lemmas' inequalities). It is a
  *conditional* sign theorem — exactly the reduction the task named as genuine progress
  ("a proof that (SGN) follows from (REG) …, reducing two conditions to one") — not a
  resolution of G2.
- **Corollaries S.2–S.4: PROVEN** given S.1 (pointwise algebra + the theorem applied on
  subintervals).
- **Propositions R.1, R.2, Observation 6.4: PROVEN** (elementary; machine-checked where
  mechanical).
- **Conjecture R and §6.3's tool inventory: OPEN / assessment**, clearly labeled.

### 8.2 Where a verifier should push hardest

1. **Theorem S.1's Step 2 is the load-bearing novelty; attack the estimate.** The
   specific claims to re-derive by hand: (a) the boundary exclusion really needs only
   Lemma B.1 (all four boundary lines, unconditional); (b) at the interior max, the
   *only* facts used about the point are w₁ = m̃ ∈ (0, m₀], w₁′ = 0, w₁″ ≤ 0,
   w₂ ≥ −m₀, plus (C) pointwise — check no hidden use of no-bluffing, of the σ-root
   selection, or of ρ_gen; (c) the σ ≥ 0 ⟹ θ¹ ≥ 0 step uses A₁ ≥ 0 and m̃ > 0 — check
   the mirror case's signs (A₂ ≤ 0, θ² ≤ 0) independently; (d) the weight arithmetic
   (λ = C₁ + ΘC₂ + 1 strictly beats the estimate).
2. **Lemma T.1.** Re-derive; check the case split is exhaustive (W₁ − W₂ of either
   sign), that |σ₀| ≤ Θ/2 needs only the identity and |∂zH| ≤ Θ, and that the lemma
   never selects a root. Re-run the S2 witness (violation 10 ⟹ negative root exists)
   and MC.
3. **The Schwarz/mixed-derivative step (§2.2).** Check the stated criterion is
   correctly applied — i.e. that (REG°) really implies ∂τw_i exists and equals
   ∂ₓ(RHS(P)) up to the closed boundary (one-sided at endpoints). This is the one place
   where a weaker reading of attempt 21's (REG) (e.g. u only C³ in x for a.e. τ) would
   force a mollification detour; the honest position is that (REG) was always intended
   classically (V.3 takes Itô drifts of w_i(t, x_t)), and S.1 consumes exactly that.
4. **Lemma B.1(ii)'s S-values at the corners** need ∂ₓθ^i bounded, i.e. (REG°)'s
   u ∈ C³ + H ∈ C²; check the x = 0/1 evaluations line by line (S1 does the
   substitution symbolically).
5. **Scope discipline.** The note must nowhere claim: G2 resolved (it is reduced);
   (REG) proven (it is not); no-bluffing proven (explicitly disclaimed, Remark S.5);
   OP-A moved (it has not — see §8.3); anything about N ≥ 3 or OP-B.

### 8.3 What this changes for OP-A, stated conservatively

OP-A remains **open in both directions**. What moved is the conditional structure of
the Markov-realizable counterexample map (attempt 21 §8.2): its route 1 previously read
"loses belief-monotonicity or has gradient blow-up"; it now reads "**has gradient
blow-up (with signs provably intact up to it)**". Equivalently: the entire realizable
Markov sector of OP-A — both the conditional rigidity (Corollary S.3) and the only
remaining counterexample channel — now rests on the single analytic question (REG),
i.e. Conjecture R. The positive direction of OP-A additionally still needs everything
it always needed beyond kernel-triviality (the chord-level/G1-type program), and the
non-Markov and finite-separation channels of attempt 21 §8.2 are untouched.

### 8.4 The one place I would bet against myself

The regularity bookkeeping at the corners (τ, x) ∈ {0} × {0, 1} and the exchange of
mixed partials there: (REG°) postulates joint continuity up to the closed square, which
is what the boundary ODE arguments integrate. If a verifier finds the classical reading
too strong at the corner (u(0,·) ≡ 0 is smooth, so I believe it is fine — the
coefficients are continuous at τ = 0 and the ODEs start from 0), the repair is to run
Lemma B.1 on [ε, T] and let ε ↓ 0 by continuity; I did not write that variant out.

## 9. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a22_sgn_check.py` | S1: sympy guard for Lemma W.0 (differentiated PDE residual ≡ 0) and Lemma B.1's boundary collapse (symbolic substitution x ∈ {0,1} + the ODE solution); S2: Monte-Carlo of Lemma T.1 (3·10⁴ draws per model at near-critical m₀ = 1.9/Θ, all roots of (C) located by sign-scan + bisection: none negative, minima +1.3·10⁻⁵/+1.4·10⁻⁴) plus the above-threshold witness (violation 10: roots {−0.4839, −0.1261, +0.4930}); S3: Monte-Carlo of Prop R.1's lower bound under exact signs (K = 5, 2·10⁴ draws, worst margin +8.7·10⁻⁵ ≥ 0); S4: sympy guard for Prop R.2's logit-chart identities; S5: branch corroboration — Q(1,3) re-solved at M = 401, dτ = 2·10⁻⁶ to τ ∈ {0.1, 0.25, 0.5} (attempt 21's committed solver imported unmodified): the x = 0 boundary ODE (2/q)(1−e^{q²τ}), q² = 4, matched by the 2nd-order one-sided FD with ratio **1.000 / 0.999 / 0.972** at τ = 0.1/0.25/0.5 (layer outrunning the grid at 0.5, as expected); w₂(·,0) and w₁(·,1) sit exactly at the FD-artifact scale ½\|u″\|dx (0.00061 vs 0.00061 at τ = 0.1); sign columns exact, ρ_min = 1.00000 | `a22_sgn_check_out.txt` |

**Honest notes.**
- Every mathematical claim of §§2–6 is proved in the text; the script is a guard
  against algebra slips (S1/S4), a corroboration of two inequalities on random draws
  (S2/S3 — sampling, not proof), and a consistency probe of the boundary lemma on a
  computed branch (S5 — subject to the same FD-layer limitation attempt 3 §6.1
  analyzed; the expected signature is smallness at the artifact scale, not machine
  zeros, and that is what is measured).
- S5 is also the first numerical confirmation of the boundary ODE on a *second* family
  (attempt 3 checked it on the reference model only): on Q(1,3) the exponential
  1 − e^{4τ} is matched to the displayed 4 digits at τ = 0.1 (−0.4918 vs −0.4918,
  ratio 1.000) — direct support for Observation 6.4's exponential calibration, on the
  family where the exponent is largest.
- The S2/S3 MC draw ranges (magnitudes up to 50, K = 5) are wide but finite; the
  lemmas themselves are proved for all magnitudes, so the MC is a guard against a
  mis-stated inequality, not the evidence for it.
- No experiment this round bears on (REG)'s truth, on no-bluffing at large τ, on
  N ≥ 3, or on OP-B.

## 10. Verification checklist for the adversarial pass

1. **Theorem S.1 — attack Step 2 directly** (§8.2 item 1's four sub-checks). Re-derive
   the interior-max inequality by hand for both components; verify no step uses
   no-bluffing, root selection, or ρ_gen; verify the boundary exclusion cites only
   Lemma B.1; check the bootstrap's topology (𝒯 closed; the continuity extension).
2. **Lemma T.1** — re-derive; check case-exhaustiveness and root-agnosticism; re-run S2
   and the witness; check the threshold constant's role (it comes from A₁ − A₂ = 2 and
   |σ₀| ≤ 2Θχ ≤ Θ/2 — verify both — and check the m₀ = 1/Θ choice leaves real margin).
3. **Lemma B.1** — substitute x ∈ {0,1} into (W) by hand; re-derive the four ODEs and
   their solutions; check S(τ,0) = ∂zH(2) needs (REG°)'s ∂ₓθ bounded; cross-check
   against attempt 3 §6.1's committed identities and numerics.
4. **Lemma W.0 / §2.2** — re-derive the differentiated PDE; scrutinize the Schwarz
   step (§8.2 item 3) and the corner regularity (§8.4).
5. **Corollaries S.2–S.4** — check each pointwise algebra step; in S.4, check the
   "first failure" logic (Theorem S.1 applied on subintervals of [0, τ_max)).
6. **Props R.1/R.2, Observation 6.4** — re-derive; re-run S3/S4; check R.2's
   coefficient bounds and the χ-free consistency identity; check Observation 6.4's
   claim about attempt 1/21's gradient columns against those tables.
7. **Consistency sweep (§7)** — re-check items 2, 3, 5 against the cited primary texts
   (especially: does anything in rounds 2–19 *use* belief-monotonicity-only in a way
   that would have already implied this result, and does attempt 3's G2-M text really
   concern only the F/G components).
8. **Scope discipline** — the note must nowhere claim G2 resolved, (REG) proven,
   no-bluffing proven, or OP-A moved; check §0, §5.3, §8.
9. **Literature guard** — the round's searches found no off-the-shelf theorem covering
   Theorem S.1 (gradient-sign propagation for a diagonal system with shared implicit
   gradient-dependent diffusion) or the post-reduction (REG) (§6.3's inventory);
   re-run the searches, in particular for: invariant regions with gradient-dependent
   diffusion; sign preservation for quasilinear filtering/Kyle-type systems; 1-D
   diagonal quasilinear systems gradient bounds.

## Citations

- Attempts 1–21 of this thread and their verifications, as cited inline. Load-bearing:
  attempt 1 §6 (Lemma 6.1), §7 (the PDE (P)), §8.5 (Gap G2 as originally stated);
  attempt 3 (branch `attempts/problem4-gap-g2`, adversarially CONFIRMED) §6.1–6.3 (the
  boundary structure used in Lemma B.1; the four-part invariant; Gap G2-M), Lemma 1.1,
  Cor 3.3, Prop 7.1; attempt 20 RG.1–RG.4 (realizability constraints); attempt 21
  Theorems V.0–V.2, Proposition V.3 ((REG)), Corollary V.4 ((SGN); the target).
- B. Qiao & J. Zhang, *A New Approach for the Continuous Time Kyle-Back Strategic
  Insider Equilibrium Problem*, arXiv:2506.12281 ([QZ]) — the model class and
  Assumption 3.1 (re-checked this round: no new version or follow-up with
  beyond-small-time uniqueness content).
- O.A. Ladyzhenskaya, V.A. Solonnikov, N.N. Uraltseva, *Linear and Quasi-linear
  Equations of Parabolic Type* (AMS 1968) — scalar quasilinear gradient-bound theory
  (§6.3 item 1; consulted as background, no statement of it is load-bearing here).
- H. Amann, *Dynamic theory of quasilinear parabolic equations* I–III (Nonlinear Anal.
  1988; Diff. Int. Eq. 1990; Math. Z. 202 (1989) 219–250) and *Quasilinear parabolic
  problems via maximal regularity* (Adv. Differential Equations 10 (2005) 1081–1110) —
  maximal solutions and continuation criteria for quasilinear systems (§6.3 item 2;
  checked at statement level via secondary sources this round — the exact criterion
  norm is NOT independently verified and nothing here depends on it).
- C.L. Epstein & R. Mazzeo, *Degenerate Diffusion Operators Arising in Population
  Biology*, Annals of Mathematics Studies 185, Princeton UP 2013 — Kimura-type
  (linear-degeneracy) boundary theory (§6.3 item 4: checked to be the wrong degeneracy
  class for (P); cited to close the "is there an off-the-shelf degenerate theory"
  question, not used).
- K. Chueh, C. Conley, J. Smoller, *Positively invariant regions for systems of
  nonlinear diffusion equations*, Indiana Univ. Math. J. 26 (1977) — invariant-region
  theory (§6.3 item 5; inapplicable here, as attempt 3 already recorded).
- G. Barles, *Local gradient estimates … by the weak Bernstein's method*,
  arXiv:1705.08673 — representative of what Bernstein methods deliver for scalar
  equations (§6.3 items 1/§6.3-assessment; background only).
