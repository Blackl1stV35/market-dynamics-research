# Problem 4, Attempt 3 — Gap G2: does no-bluffing propagate?

**Date:** 2026-08-02. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or flagged regularity) / NUMERICAL / OPEN as in attempts 1–2. Code (all new
this round): `research/problem4_kyle_back/n3_pde_smalltau.py`, `n3_pde_smalltau_coarse.py`,
`c_formula_check.py`, `bestresponse_bluff.py`, `n2_pde_asym.py`, `n2_pde_asymH.py`,
`n2_boundary_refine.py`.

**Task.** Attempt 2 (adversarially verified) left the frozen linear theory complete and
sharp: all-horizon rigidity of the linearized two-solution system under the sign hypothesis
ᾱ ≥ 0 (Theorem A), explicit multiplicity without it (Theorem B). Gap **G2** is the fence
between them: *does every admissible equilibrium in the [QZ] class (arXiv:2506.12281,
Assumption 3.1; equivalently every bounded-X L² solution of their FBSDE (3.10)) satisfy
no-bluffing* — for N = 2, Ẑ¹ ≥ 0 ≥ Ẑ², in general sgn Ẑ^i = sgn(v_i − v·X) — *so that
ᾱ ≥ 0 holds for every pair of solutions*? Or is there a genuine bluffing equilibrium?

**Scope correction to the task framing, stated up front (PROVEN, §0.1).** Closing G2 would
NOT by itself resolve OP-A: Theorem A is a frozen-deterministic-coefficient theorem, and
Gap G1 (adapted random coefficients) stands independently of G2. The verified round-2
status line says exactly this ("precise residue: G1, G2, the §4.4 sliver, the asymmetric
freeze point"). What G2 governs is whether the *sign hypothesis* of the rigidity program is
a theorem or an assumption. This attempt treats G2 on that basis.

**Checked against the paper (2026-08-02, arXiv HTML v1):** [QZ] Assumption 3.1, FBSDE
system, and Theorem 4.1 are as used in attempts 1–2; [QZ] contains **no** sign or
monotonicity statement for Ẑ^i or θ^i anywhere — no-bluffing is this program's own
object, first observed numerically in attempt 1 §7.4. (An earlier task framing suggested
QZ's construction "establishes" it; it does not. Nothing below relies on that.)

---

## 0. Summary of results

1. **(Proposition 1 — best-response insufficiency; PROVEN + NUMERICAL, §2)** No-bluffing
   is *not* a property of the insider's best response against an arbitrary adapted price
   process with the correct range (v₁ − P ∈ [0, a]): an explicit decoupled HJB example
   (smoothed-step mispricing) has the high type's optimal Ẑ strictly negative on an open
   set — selling at strictly positive mispricing to steer the state toward the rent-rich
   region, by τ = 1 even at points with mispricing ≥ a/4. Consequence: any proof of G2
   must use the *filter-consistency fixed point* (which makes rents respond to the
   insider's own trading). Every attempt to get the sign from the BSDE alone,
   conditionally on the price path, is doomed. This localizes the difficulty exactly.

2. **(§3 — small-τ expansion of the Markov field; PROVEN modulo small-time field
   regularity; NUMERICAL to 2–8%)** For the Markov equilibrium at time-to-go τ:
   Ẑ^i = A_i − τ ∂zH(A_i)σ_P⁰ + O(τ²) with σ_P⁰ = Cov_x(v, ∂zH(A)) ≥ 0, so at first
   order the sign of Ẑ^i is that of A_i, *uniformly, for every N* (the correction is a
   factor 1 − τ·[∂zH(A_i)/A_i]σ_P⁰ with ∂zH(A_i)/A_i ∈ [0, L₁]). At second order, on an
   *interior* indifference surface S_i = {A_i = 0} (nonempty exactly for middle types,
   N ≥ 3):

     Ẑ^i|_{S_i} = τ²·c(x) + O(τ³),
     **c(x) = −¼H'''(0)(σ_P⁰)³ + ½L₀σ_P⁰(σ⁰·∇)σ_P⁰ − ½L₀X̄⁰(σ_P⁰)²**,  L₀ := ∂zzH(0),

   and c ≢ 0 generically (all three terms cancel identically on the mirror slice of the
   symmetric model — which is why symmetric examples hide this). **Corollary 3.3: for
   N ≥ 3, exact per-type no-bluffing is FALSE in general** — for generic (v, H) the
   middle type trades against the sign of its mispricing on a strip of width ∼ τ²|c|
   around S_i, at *every* small τ (hence at every horizon, near its terminal layer).
   Verified numerically: 2-d simplex solve of the N = 3 field, v = (1, ½, −1), reference
   H: measured Ẑ²/τ² on S₂ matches the analytic c(x) at three points to 4–8% raw at
   τ = 0.05–0.1 and to **0.25–0.8% after linear τ→0 extrapolation**, with the predicted
   (negative) sign; an independent algebra route reproduces c to machine precision; and
   the violating strip itself is grid-resolved at τ = 1 (transect: A₂ = +0.0167 with
   Ẑ₂ = −0.0016 — the under-priced middle type sells). **G2 as originally stated (exact signs, whole class)
   is therefore REFUTED for N ≥ 3** — by the equilibrium itself, not by an exotic branch.
   For N = 2 the indifference sets are the simplex vertices, where the diffusion vanishes
   linearly along with A_i; the expansion gives Ẑ¹ ≥ (1 − Cτ)A₁ ≥ 0 uniformly including
   the vertex collar — the N = 2 exact-sign property survives and is a vertex-degeneracy
   effect, not a symmetry effect (confirmed numerically with an asymmetric Hamiltonian,
   H'''(0) ≠ 0, §3.5).

3. **(Theorem 4.1 — terminal-layer no-bluffing for ALL admissible equilibria, N = 2;
   PROVEN modulo one cited-standard representation step, §4)** There is an explicit
   δ₀ = δ₀(Θ, L₁, a) > 0 such that *every* bounded-X L² solution of the [QZ] FBSDE on
   [0, T] (any T, Markov or not) satisfies Ẑ¹ ≥ 0 ≥ Ẑ² dt⊗dℙ-a.e. on [T − δ₀, T].
   Ingredients, each written out: (i) *conditional* small-time uniqueness on the layer
   (Thm 4.1′ of attempt 1 conditionalized on F_{T−δ}, so it applies with the solution's
   own random state at the layer start — this is what lets a statement about arbitrary
   solutions be extracted from a small-time theorem); (ii) Lipschitz bound on the layer
   decoupling field, Lip_x u(t,·) ≤ C_Y(T − t) with explicit C_Y; (iii) the
   representation |Z^i_t| ≤ Lip_x u·|σ_t| (standard for Lipschitz FBSDEs in the
   contraction regime — the one cited-standard step); (iv) the ratio bound
   |σ| ≤ 2Θ x(1−x) ≤ (2Θ/a)·min(A₁, −A₂), which converts the gradient bound into the
   sign. This is the first unconditional-in-the-solution statement about no-bluffing in
   the program: near maturity, *no admissible equilibrium bluffs* (N = 2).

4. **(Theorem 5.1 — layered identification up to a gradient-gain horizon; PROVEN
   conditional on field existence (M), §5)** If the Markov field exists on [0, T] with
   gradient bound L(τ), and 2NB·L(τ)² < 1 along the way (B = 4ΘL₁ + 8L₁², the attempt-1
   constant), then a finite chain of conditional-uniqueness layers identifies EVERY
   bounded-X solution with the Markov field on all of [0, T]; combined with the field's
   signs this gives no-bluffing for all equilibria on that range. The per-layer criterion
   Ψ_L(δ, Λ) = Be^{Aδ}[N²K_bā²δ + 2κ_δNΛ²] < 1 has the structural feature
   Ψ_L(0⁺, Λ) = 2NBΛ²: layer chaining is limited by the *field's gradient*, not by the
   horizon — the correct generalization of "small time". For the reference example the
   unoptimized constants give τ_chain ≈ 0.078 (≈ 15× the single-shot δ\* ≈ 0.0052 of
   Thm 4.1′, using the round-1 verifier's corrected value; the boundary-layer growth of
   |∂ₓu| is what stalls it — a weighted-norm refinement that discounts the
   vanishing-diffusion boundary is the natural next step and should approach the sharp
   gain horizon τ\* ≈ 3.09).

5. **(§6 — the all-horizon Markov maximum principle: new exact structure + the precise
   obstruction; PARTIAL)** For the N = 2 Markov system with the four-part invariant
   (F := Ẑ¹ ≥ 0, G := −Ẑ² ≥ 0, w₁ ≤ 0 ≤ w₂):
   - *Boundary is fully protected (PROVEN under interior regularity (R); NUMERICAL
     ×3):* new exact identities w₁(τ, 1) ≡ 0, w₂(τ, 0) ≡ 0 (the differentiated PDE at
     the degenerate vertex has every term vanish), closed boundary ODEs
     w₁(τ, 0) = (a/q)(1 − e^{q²τ}), q := ∂zH(a) (matched numerically to 1–5% until the
     boundary layer outruns the grid), and collar bounds F ≥ (1−x)[a − 2Θ|∂ₓw₁|(1−x)]
     showing violations cannot creep in from the vertices. Grid-refinement test: the
     one-sided FD value of w₁ at x = 1 halves with h and equals −½u₁ₓₓ(τ,1)h to 1–3% —
     w₁(τ,1) = 0 identically, u₁ exactly quadratic at the vertex.
   - *Three of the four touching cases close (PROVEN):* at an interior touching point of
     w₁ (or w₂), ∂τw₁ ≤ −a∂zH(Ẑ¹) ≤ aL₁·(F-violation) — a Grönwall-compatible bound; F
     and G cannot touch at the same point (it would force σ = 0, F = A₁ > 0).
   - *The F-touching case does NOT close; exact residual identified:* at an interior
     F-touching point (where necessarily σ > 0, θ² < 0, w₁ = −A₁/σ), two exact
     cancellations reduce the evolution to

       ∂τF = [(1 + xf h₂w₂)(½σ²F″ + ½A₁σσ″ + A₁σX̄′ − aσX̄) + |w₁|xf h₂σ·∂τw₂]/Φ_σ,

     with Φ_σ ≥ 1, 1 + xf h₂w₂ ≥ 1, ½σ²F″ ≥ 0, and −aσX̄ = −aσ(1−x)θ² > 0 all favorable;
     the obstruction is the *unsigned* residue ½A₁σσ″ + A₁σX̄′ + (…)·|w₁|xf h₂σ∂τw₂ —
     every term proportional to A₁ (not to F), so no Grönwall closure. The missing lemma
     is a bound on the *other type's* gradient dynamics ∂τw₂ (equivalently on σ″, X̄′) at
     F-touching points: second-order joint structure invisible to the first-order
     invariant system. This sharpens attempt 1 §8.5's "cross-terms through σ(w₂)" to an
     exact formula.

6. **(Proposition 7.1 — robust reformulation of G2; PROVEN, §7)** The rigidity
   architecture does not need exact signs. For the frozen system, if the negative part
   ᾱ⁻ of the coefficient satisfies ∫₀ᵀ ᾱ⁻ dt < e^{−K̄T}/L₁ (K̄ := sup|θ̄(θ̄−β)| ≤
   Θ(Θ+L₁)), then h ≥ 1 − L₁e^{K̄T}∫ᾱ⁻ > 0 and Theorem A's general-sign variant applies:
   **all-horizon rigidity survives sign violations of small mass.** In particular the
   O(τ²)-strip violations that N ≥ 3 equilibria genuinely have are far inside the
   tolerance near the terminal layer. The correct form of G2 is therefore not "signs
   propagate exactly" (false for N ≥ 3) but a **violation-mass bound**: show every pair
   of admissible equilibria generates difference-quotient coefficients with
   ∫(ᾱ)⁻dt below the explicit threshold. For N = 2 exact signs remain the natural
   conjecture (all evidence: Lemma/Theorem 4.1 layer, Theorem 5.1 range, numerics to
   τ = 20 symmetric, τ = 8 spread-3, τ = 6 asymmetric-H).

7. **(§8 — counterexample direction; assessment)** No bluffing equilibrium is
   constructed. What the new results changed: (i) at N ≥ 3 genuine (but O(τ²)-thin)
   bluffing exists *on the equilibrium branch itself* — the phenomenon is real, not
   exotic; (ii) however, converting thin bluffing into multiplicity needs the round-2
   resonance tuning (h ≡ 0 on positive measure), which needs violation mass ≳ e^{−K̄T}/L₁
   — an O(1) demand that thin strips do not meet; (iii) at N = 2, any bluffing
   equilibrium must be non-Markov or live beyond the Theorem 5.1 horizon, and must beat
   the terminal-layer theorem — so it cannot be constructed by local perturbation near
   maturity. Honest bottom line: no route to genuine multiplicity is visible from the
   bluffing side; the thin-violation phenomenon at N ≥ 3 weakens the *letter* of the
   sign hypothesis but (by Prop 7.1) not the *architecture*.

**Net G2 status after this attempt:** exact-sign G2 is **REFUTED for N ≥ 3** (Cor 3.3)
and **substantially supported but still open for N = 2** (proven near maturity for all
solutions; proven on the layered-identification range conditional on (M); open at large
horizon — obstruction isolated exactly in §6.3). The reformulated (violation-mass) G2 is
the correct remaining target and is open. OP-A remains open (G1 unaffected by anything
here). Nothing in attempts 1–2 is contradicted; attempt 1 §7.4's "no-bluffing … properties
of the actual equilibrium" survives verbatim at N = 2 and fails, in the precise O(τ²)
sense above, at N ≥ 3 — its N-state generalization in attempt 1 §9 ("the sign pattern
sgn α^i = sgn(v_i − v·X) is the natural N-state analog") is the part that dies.

---

## 1. What rigidity actually needs from the signs (PROVEN)

Recall attempt 1 §3: for two bounded-X solutions, α^i := ΔH^i/ΔẐ^i is the chord slope of
H between Ẑ^i and Ẑ̃^i, and β^i ∈ [0, L₁] automatically. Round 2's Theorem A needs
ᾱ = α¹ = −α² ≥ 0 at the symmetric freeze.

**Lemma 1.1.** If both solutions satisfy Ẑ¹ ≥ 0 (a.e., where they differ), then α¹ ≥ 0
a.e.; likewise Ẑ², Ẑ̃² ≤ 0 gives α² ≤ 0.

*Proof.* H is convex with H(0) = 0 and ∂zH(0) = 0, hence nondecreasing on [0, ∞) and
nonincreasing on (−∞, 0]. A chord of a function nondecreasing on an interval containing
both endpoints has nonnegative slope. ∎

**Remark 1.2 (the needed condition is strictly weaker).** α¹ ≥ 0 requires only
H(Ẑ¹) ≥ H(Ẑ̃¹) whenever Ẑ¹ ≥ Ẑ̃¹ — for even H, |Ẑ¹| ≥ |Ẑ̃¹|. Chords may straddle 0
harmlessly if the higher endpoint has the larger H-value. This is one reason the robust
formulation (§7) is the right target: exact per-solution signs are sufficient, not
necessary, and (Cor 3.3) they are genuinely false at N ≥ 3 while the rigidity
architecture survives.

**Remark 1.3 (rent accounting; the economics of the sign).** Summing the insider values
at t = 0 over the prior and using P = E^m[V|F^Q] under the market measure
ℙ^m = Σp_iℙ^{θ^i}:

  Σ_i p_i Y^i_0 = E^m ∫₀ᵀ [Cov_t(v, θ) − Σ_i X^i_t f_t(θ^i_t)] dt,

with Cov_t(v, θ) = Σ_i X^i(v_i − P)θ^i. Under no-bluffing every term of the covariance is
≥ 0: aggregate insider rent is generated pointwise by trading *with* one's mispricing.
Bluffing makes terms negative — it burns aggregate rent (plus costs) to move the filter.
This is why bluffing is structurally disfavored *in equilibrium*: the filter charges for
exactly the channel the bluffer wants to use. It is not yet a proof (the identity
constrains the total, not the pointwise sign), but it is the correct intuition, and §2
shows the intuition genuinely requires the fixed point.

---

## 2. Proposition 1: no-bluffing is NOT a best-response property (PROVEN + NUMERICAL)

**Setting.** Decouple the high type's problem from the filter: fix an adapted price
process P with the *correct equilibrium range* v₁ − P_t ∈ [0, a] (the market never
overprices the top type), and let the type play its best response:
dY = −H(q_t + Z)dt + ZdB, Y_T = 0, q_t := v₁ − P_t, optimal rate θ = ∂zH(Ẑ),
Ẑ = q + Z. If no-bluffing were a property of best responses against admissible-range
prices, Ẑ ≥ 0 would follow here. It does not:

**Proposition 2.1.** There exist Markov prices q_t = q(B_t), q: ℝ → [0, a] smooth
nonincreasing, such that the solution has Ẑ < 0 on an open set of (t, y) with q(y)
bounded away from 0.

*Demonstration (NUMERICAL, `bestresponse_bluff.py`; the mechanism is robust).* Take the
reference H, a = 2, q(y) = a/(1 + e^{y/w}), w = 0.1 (mispricing ≈ a for y < 0, ≈ 0 for
y > 0). Solving the 1-d HJB u_τ = ½u_yy + H(q + u_y):

| τ | min Ẑ on {q ≥ 0.05} | min Ẑ on {q ≥ 0.5} |
|------|------|------|
| 0.10 | +0.013 | +0.380 |
| 0.25 | −0.069 | +0.258 |
| 1.00 | −0.336 | **−0.023** |
| 2.00 | −0.518 | −0.181 |

By τ = 1 the best response sells at points with mispricing ≥ a/4. The mechanism: u is
much larger in the high-q region; u_y < −q at the transition; the agent pays a running
loss q|θ| + f(θ) to steer the state into the rent pool. In equilibrium this exact
strategy is what the filter *punishes* — the pool's rents are conditional expectations
that respond to his own flow. ∎

**Consequences.** (i) Any G2 proof must couple the forward (filter) and backward (value)
equations — all "comparison theorem on the BSDE given the price" routes are closed. (ii)
It explains *why* the problem is hard: pointwise sign information about Z is exactly what
Lipschitz BSDE theory does not provide; the sign is a fixed-point property. (iii) It
makes the results of §4–§5, which do use the fixed point (through uniqueness), the
correct minimal path.

---

## 3. The small-τ expansion, and the failure of exact no-bluffing for N ≥ 3

### 3.1 Setup

Markov field on the simplex, time-to-go τ: u_i(0, ·) = 0 and

  ∂τu_i = ½Σ_{k,l}σ_kσ_l∂²_{kl}u_i − X̄Σ_kσ_k∂_ku_i + H(Ẑ^i),
  Ẑ^i = A_i + Z^i,  Z^i = Σ_kσ_k∂_ku_i,  A_i = v_i − v·x,
  σ_k = x_k(∂zH(Ẑ^k) − X̄),  X̄ = Σ_jx_j∂zH(Ẑ^j).

Assume H ∈ C³ in z near 0 (a smooth member of the [QZ] class suffices for the
counterexample purpose) and that the field is C³ in x, C¹ in τ near τ = 0 with a valid
two-term Taylor expansion, uniformly on compacts of the open simplex (standard small-time
parabolic regularity; not re-proven here — flagged; the numerics below confirm the
expansion's coefficients directly).

### 3.2 First order (PROVEN at expansion level)

u_i = τH_i + O(τ²) with H_i := H(A_i(x)). Since A_i is *linear* in x, ∇H_i =
∂zH(A_i)∇A_i and (σ⁰·∇)A_i = −Σ_kv_kσ⁰_k = −σ_P⁰ for every i, where

  σ_P⁰ := Σ_kv_kx_k(θ_k⁰ − X̄⁰) = Cov_x(v, θ⁰),  θ_k⁰ := ∂zH(A_k),

which is ≥ 0 (v_k ↦ A_k is increasing, ∂zH nondecreasing; Chebyshev). Hence

  **Ẑ^i = A_i − τ∂zH(A_i)σ_P⁰ + O(τ²) = A_i·[1 − τρ_i(x)σ_P⁰] + O(τ²),**

with ρ_i := ∂zH(A_i)/A_i ∈ [0, L₁] (Lipschitz + ∂zH(0) = 0). At first order the sign of
Ẑ^i is the sign of A_i for τ < 1/(L₁ sup σ_P⁰), *uniformly on the simplex, every N*. The
leakage correction is proportional to the type's own trading intensity — it vanishes with
A_i. This is the structural reason no-bluffing looks exact in every small-τ numerical
experiment.

### 3.3 Second order on the indifference surface (PROVEN at expansion level)

Write u_i = τH_i + τ²r_i + O(τ³). Matching orders (the Hessian of H_i is
∂zzH(A_i)∇A_i∇A_iᵀ — again by linearity of A_i):

  2r_i = ½∂zzH(A_i)(σ_P⁰)² + (θ_i⁰ − X̄⁰)ζ_i,  ζ_i := (σ⁰·∇)H_i = −θ_i⁰σ_P⁰.

On S_i := {A_i = 0} (θ_i⁰ = 0, ∇H_i = 0 — the O(τ) term and the σ-correction term
(σ^{(1)}·∇)H_i both die):

  Z^i|_{S_i} = τ²(σ⁰·∇)r_i|_{S_i} + O(τ³) =: τ²c(x) + O(τ³),

and evaluating the gradient with θ_i⁰ = 0, ∇θ_i⁰ = L₀∇A_i, (σ⁰·∇)A_i = −σ_P⁰:

  **c(x) = −¼H'''(0)(σ_P⁰)³ + ½L₀σ_P⁰·(σ⁰·∇)σ_P⁰ − ½L₀X̄⁰(σ_P⁰)².**

Every quantity is explicit in (v, H, x). Note c is i-independent (all i-dependence
entered through θ_i⁰ and ∇A_i, which reduce to universal expressions on S_i).

### 3.4 Corollary 3.3 (exact no-bluffing fails for N ≥ 3; PROVEN modulo §3.1 regularity + NUMERICAL)

For N = 2, S_i ∩ (open simplex) = ∅ (extreme types are never fairly priced strictly
inside); the vertices carry σ⁰ = 0 and c = 0 — no violation channel. For N ≥ 3 every
middle type has an interior S_i, and c ≢ 0 on it for generic (v, H):

- *Symmetric cancellation (why this was invisible until now).* For v = (1, 0, −1), even
  H: S₂ is the mirror slice {x₁ = x₃}; there σ_P is mirror-even, σ⁰ mirror-odd ⟹
  (σ⁰·∇)σ_P = 0; X̄⁰ = 0; H''' = 0: all three terms vanish identically — for *any*
  prior p, since the field is p-independent. Symmetric examples structurally hide the
  effect.
- *Generic non-cancellation.* v = (1, ½, −1), reference H (even, L₀ = 1): c < 0 along
  S₂; three on-grid points give c = −0.039678, −0.062895, −0.019507
  (`n3_pde_smalltau.py`, analytic block). *Independent algebra check*
  (`c_formula_check.py`): evaluating (σ⁰·∇)r₂ directly from the explicit second-order
  field r₂ (Route B — shares the expansion but none of the on-slice gradient algebra)
  reproduces all three values to machine precision, and both routes give ≈ 0 (≤ 10⁻¹¹)
  on the symmetric model's mirror slice — the closed form and the cancellation law are
  independently confirmed.

Given c(x₀) ≠ 0, the expansion gives, in the strip {|A_i| < ½τ²|c|} around x₀ on the
side where sgn A_i = −sgn c: sgn Ẑ^i = sgn c ≠ sgn A_i. **The equilibrium's own middle
type trades against its mispricing there** — no-bluffing, in the exact per-type form, is
false for the Markov equilibrium of a generic N ≥ 3 model at every small τ (hence at
every horizon near its terminal layer, and numerically not only there). The violating
trade is O(τ²)-small on an O(τ²)-thin set — see §7 for why this does not break the
rigidity architecture.

*Numerical confirmation.* 2-d simplex FD solve, M = 121, dt = 2.5·10⁻⁵ (fixed point for
(Ẑ₁, Ẑ₂, Ẑ₃) solved by vectorized 3×3 Newton to residual ≤ 10⁻¹⁶ per step). Measured
Ẑ²/τ² at the three on-grid S₂ points vs the analytic c:

| τ | @(0.5, ⅓) | @(0.6, 0.2) | @(0.375, 0.5) |
|------|--------|--------|--------|
| 0.05 | −0.0374 | −0.0580 | −0.0188 |
| 0.10 | −0.0353 | −0.0537 | −0.0182 |
| 0.15 | −0.0333 | −0.0497 | −0.0175 |
| 0.20 | −0.0314 | −0.0461 | −0.0169 |
| 0.30 | −0.0280 | −0.0400 | −0.0156 |
| 0.40 | −0.0251 | −0.0350 | −0.0144 |
| 0.60 | −0.0204 | −0.0276 | −0.0124 |
| 1.00 | −0.0142 | −0.0184 | −0.0092 |
| **τ→0 extrapolation** | **−0.0395** | **−0.0624** | **−0.0195** |
| **c analytic** | **−0.0397** | **−0.0629** | **−0.0195** |

The drift in τ is linear (the O(τ³) term); linear τ→0 extrapolation from the two
smallest τ matches the analytic c to **0.4% / 0.8% / 0.25%** at the three points.
Middle-type on-slice Ẑ² is nonzero with the predicted sign and τ²-scaling; the extreme
types show no violation anywhere (min Ẑ¹ = 0, max Ẑ³ = 0, attained at vertices), as
predicted.

*Grid robustness* (`n3_pde_smalltau_coarse.py`, M = 91, dt = 5·10⁻⁵, i.e. coarser in
both x and t): reproduces every Ẑ²/τ² entry to 3 significant figures (e.g. −0.037321
vs −0.037400 at the first point, τ = 0.05), and adds a fourth on-slice point
(0.4, 7/15): c = −0.022834 analytic vs −0.02272 extrapolated (0.5%). The coarse run's
O(τ) ratios at a generic point are 0.98 / 1.01 for the extreme types (→ 1 as
predicted), with the type-2 ratio showing exactly the near-slice τ²c contamination.
Its τ = 0.2 transect already shows Ẑ² < 0 *at* the indifference point
(Ẑ₂(x*) = −0.00125 with A₂ = 0) with strictly correct signs elsewhere — the violating
strip at that τ is thinner than a grid cell, as the expansion says it must be.

*The grid-resolved violation (transect through x* = (0.5, ⅓) along x₁ at τ = 1.0):*

| x₁ | A₂ | Ẑ₂ | sign check |
|------|--------|--------|------|
| 0.4833 | +0.0333 | +0.0109 | ✓ |
| **0.4917** | **+0.0167** | **−0.0016** | **VIOLATION** |
| 0.5000 | 0 | −0.0142 | (on-slice, = τ²c-shifted) |
| 0.5083 | −0.0167 | −0.0270 | ✓ |

At x₁ = 0.4917 the middle type is strictly *under*-priced (A₂ = v₂ − P > 0) yet his
optimal effective signal Ẑ₂ is negative — he sells. This is the predicted strip: it sits
on the A₂ > 0 side (sgn A₂ = −sgn c), its width ≈ τ²|c|/(0.68·|∂ₓ₁A₂|) ≈ 0.010 in x₁
(one grid cell at τ = 1), and the crossing point of Ẑ₂ is displaced from the crossing of
A₂ by the on-slice offset τ²c. (The scan column "viol#" reads 0 throughout only because
its exclusion band around S₂ is wider than the strip at these τ — the transect is the
direct evidence; the fixed-point residual at every step is ≤ 2·10⁻¹⁶, so this is not a
solver artifact.)

*O(τ) validation:* at a generic point the measured (Ẑ_i − A_i)/(−τ∂zH(A_i)σ_P⁰) tends
to 1 for the extreme types; the (accidentally near-slice) type-2 ratio exceeds 1 by the
predicted near-slice contamination ≈ 1 + τ|c|/(∂zH(A₂)σ_P⁰) — right sign, right
magnitude within ~15% (higher-order terms) — both confirm §3.2.

| τ | type 1 ratio | type 2 ratio | type 3 ratio |
|------|--------|--------|--------|
| 0.05 | 0.982 | 1.254 | 1.004 |
| 0.10 | 0.964 | 1.468 | 1.006 |
| 0.15 | 0.946 | 1.647 | 1.006 |
| 0.20 | 0.929 | 1.796 | 1.006 |

(Types 1, 3: → 1 with O(τ) drift, as the expansion requires. Type 2's excess is the
near-slice contamination: the test point (0.55, 0.25) has A₂ = 0.025, so the τ²c term
is comparable to the O(τ) term there — its growth with τ has the right sign and
magnitude for c < 0.)

### 3.5 N = 2: vertex protection, not symmetry (NUMERICAL ×2 + expansion)

At N = 2, Z¹ = w₁σ with |σ| ≤ 2Θx(1−x) ≤ (2Θ/a)min(A₁, −A₂): every leakage term
carries the vanishing factor that protects the vertices. Two new numerical checks that
this — and not the mirror symmetry — is the mechanism:

- *Spread-3 model* (`n2_pde_asym.py`, v = (2, −1)): exact signs to τ = 8; the scaled
  margin min_x Ẑ¹/(1−x) decays slowly (2.19 at τ = ½ → 0.585 at τ = 8, ≈ τ^{−0.47})
  but stays strictly positive; boundary identity u₁(τ,0) = τH(a) to 10⁻¹¹. (Note
  discovered en route: with even H the N = 2 system has the mirror symmetry
  u₂(τ,x) = u₁(τ,1−x) for arbitrary v₁ > v₂ — only the spread enters the FBSDE — so
  value-asymmetry alone is not a symmetry-breaking test at N = 2.)
- *Asymmetric-Hamiltonian model* (`n2_pde_asymH.py`, ∂zH_ε = ∂zH₀·(1 + 0.3 tanh z),
  convexity verified numerically (min ∂zH_ε′ = 3.2·10⁻⁶ > 0 on |z| ≤ 60),
  H'''(0) = 2ε = 0.6 ≠ 0 — the same evenness-breaking channel that produces c ≠ 0 at
  N ≥ 3): the mirror symmetry is genuinely broken (max|u₂(τ,x) − u₁(τ,1−x)| grows to
  3.46 by τ = 6; u₁(6,0) = 9.147 ≠ u₂(6,1) = 5.685, each matching its boundary
  identity τH(±a) to 10⁻¹¹), and exact no-bluffing still holds at every checkpoint to
  τ = 6: min Ẑ¹ = 0 = max Ẑ² attained only at the pinned vertices, scaled margins
  min Ẑ¹/(1−x) = 1.556 → 0.590 and max Ẑ²/x = −1.663 → −0.742 (τ = ½ → 6), strictly
  positive/negative and decaying slowly. The two margins now differ (asymmetry is
  active) but neither closes. **The N = 2 exact-sign property is a vertex-degeneracy
  effect, as the expansion predicts — not a symmetry accident.**

### 3.6 What survives for general N

The ordering Ẑ¹ ≥ Ẑ² ≥ … ≥ Ẑ^N does survive at first order:
Ẑ^i − Ẑ^j = (v_i − v_j)(1 − τσ_P⁰·[chord of ∂zH]) + O(τ²) > 0 — single crossing is the
robust N-state structure, not per-type signs. A future N ≥ 3 rigidity theorem should be
built on single-crossing plus the §7 violation-mass bound, not on sgn Ẑ^i = sgn A_i.

---

## 4. Theorem 4.1: terminal-layer no-bluffing for every admissible equilibrium (N = 2)

**Theorem 4.1.** Let N = 2, H satisfying [QZ] Assumption 3.1 with H convex, H(0) = 0,
∂zH(0) = 0. There is an explicit δ₀ = δ₀(Θ, L₁, a) > 0 such that every bounded-X L²
solution (X, Y, Z) of the [QZ] FBSDE on [0, T], for any T ≥ δ₀, satisfies

  Ẑ¹_t ≥ 0 ≥ Ẑ²_t  for dt⊗dℙ-a.e. (t, ω) ∈ [T − δ₀, T] × Ω.

*Proof.* Fix δ ≤ δ_c where δ_c is chosen below; write t₀ := T − δ.

**Step 1 (conditional layer uniqueness — PROVEN).** Claim: with Ψ(δ) as in attempt 1
Thm 4.1′, if Ψ(δ) < 1 then any two bounded-X L² solutions of the FBSDE on [t₀, T] with
the same (F_{t₀}-measurable) initial value X_{t₀} coincide. Repeat the §4.1 estimates of
attempt 1 with E replaced by E_{t₀} := E[·|F_{t₀}]: the difference-quotient coefficients
are bounded by the same deterministic constants; conditional Itô isometry and the
vanishing of conditional expectations of stochastic-integral increments hold because all
processes are in L²; t ↦ E_{t₀}|ΔX_t|² has a continuous version (E sup_{[t₀,T]}|ΔX|² < ∞
by BDG + Lipschitz coefficients), so Grönwall applies ω-wise. The loop closes to
E_{t₀}[∫|ΔZ|²] ≤ Ψ(δ)E_{t₀}[∫|ΔZ|²] a.s., with the right side a.s. finite; Ψ(δ) < 1
forces E_{t₀}∫|ΔZ|² = 0 a.s., then ΔX ≡ 0 (linear SDE with zero source and zero initial
value), ΔY ≡ 0. ∎(Step 1)

**Step 2 (layer field and its gradient — PROVEN).** For a deterministic start x ∈ Δ₂ at
time t ∈ [t₀, T], [QZ] Thm 4.1's truncation-contraction constructs the (unique) layer
solution; define the field u_i(t, x) := Y^i_t. Comparing two starts x, x′ with the same
estimate chain, now with ΔX_t = x − x′ (and choosing δ_c so that Ψ(δ_c) ≤ ½):

  E∫_t^T|ΔZ|₂² ≤ C₁(T − t)|Δx|²,  C₁ := 2N²K_b(δ_c)ā²e^{Aδ_c},

and from the backward equation plus |ΔH| ≤ Θ(|ΔZ|₂ + |v·ΔX|),

  |u(t, x) − u(t, x′)| ≤ C_Y·(T − t)·|Δx|,
  **C_Y := Θ[√C₁ + ā√N e^{Aδ_c/2}(1 + BC₁δ_c)^{1/2}].** ∎(Step 2)

**Step 3 (representation — PROVEN modulo cited-standard).** In the contraction regime
the layer solution from any (random) start is Markov and Z^i_t = ∂ₓu_i(t, X_t)·σ_t
dt⊗dℙ-a.e., with σ_t = X¹_t(θ¹_t − X̄_t) the forward diffusion of x = X¹. Sketch: run the
Picard iteration defining the solution; each iterate is a *decoupled* Markovian FBSDE
with Lipschitz coefficients (σ built from the previous iterate's field), for which
Y = u^{(k)}(t, X) and the Z-representation are classical (Ma–Zhang 2002; J. Zhang,
*BSDE* book, Ch. 5 & 9); the Step-2 estimate applies uniformly along the iteration, so
Lip u^{(k)}(t,·) ≤ C_Y(T − t) uniformly; H²-convergence passes the a.e. bound
|Z_t| ≤ C_Y(T − t)|σ_t| to the limit. This is the only step not written out in full;
it is standard small-time FBSDE regularity and is flagged for the verification pass.
∎(Step 3)

**Step 4 (ratio bound — PROVEN).** |σ_t| = X¹X²|θ¹ − θ²| ≤ 2ΘX¹X², so
|Z¹_t| ≤ C_Y(T − t)·2ΘX¹X² ≤ (2Θ/a)C_Y(T − t)·A₁(X_t) (using A₁ = aX²; likewise
−A₂ = aX¹ for Z²). Hence for T − t ≤ δ₀ := min{δ_c, a/(2ΘC_Y)}:

  Ẑ¹ = A₁ + Z¹ ≥ A₁[1 − (2Θ/a)C_Y(T − t)] ≥ 0,  and symmetrically Ẑ² ≤ 0.

**Step 5 (arbitrary solutions).** An arbitrary bounded-X solution on [0, T], restricted
to [t₀, T], is a layer solution with initial value its own X_{t₀}; by Steps 1–3 it
coincides with the Markov layer solution from that start, hence inherits Step 4's bound. ∎

*Reference-example constants:* δ_c ≈ 3.4·10⁻³ (Ψ ≤ ½; attempt 1's Ψ with the verified
erratum Ψ = 1 at δ ≈ 0.0052), C₁ ≈ 25, C_Y ≈ 7.5, a/(2ΘC_Y) ≈ 0.13 ⟹
**δ₀ ≈ 3.4·10⁻³** (binding constraint is δ_c; unoptimized).

**Remark 4.2 (general N).** Steps 1–3 are N-free. Step 4's ratio bound fails precisely
for middle types (A_i vanishes on interior sets where σ does not) — consistently with
Corollary 3.3, which shows the conclusion itself is false there. The general-N terminal
layer statement that survives is |Ẑ^i − A_i| ≤ C(T − t)|σ_t| — a violation-mass input
for §7, not a sign.

---

## 5. Theorem 5.1: layered identification up to a gradient-gain horizon (N ≥ 2)

**Extended layer estimate (PROVEN).** On a layer [t₀, t₁], δ := t₁ − t₀, with terminal
condition Y_{t₁} = g(X_{t₁}), Lip g ≤ Λ (per component, ℓ₂ in x), the attempt-1 chain
with the extra terminal term gives, for two solutions with the same X_{t₀}:

  E∫|ΔZ|₂² ≤ Ψ_L(δ, Λ)·E∫|ΔZ|₂²,
  **Ψ_L(δ, Λ) := Be^{Aδ}[N²K_b(δ)ā²δ + 2κ_δNΛ²],  κ_δ := 1 + (2Θ²+1)δe^{(2Θ²+1)δ}.**

Note Ψ_L(0⁺, Λ) = 2NBΛ²: for Λ > 0 the criterion does not improve by shrinking the
layer — the binding quantity is the *terminal gradient*, i.e. the field's gradient. This
is the correct structural generalization of "small time" and matches attempt 1's gain
analysis: layer chaining is a gain condition, not a horizon condition.

**Hypothesis (M).** On [0, T] the Markov field exists, solves the FBSDE from any start,
and has L(τ) := sup_x Lip_x u(τ, ·) < ∞. (Numerically true for the reference example to
τ = 20; rigorous large-τ existence for the degenerate quasilinear system is open —
honest condition.)

**Theorem 5.1.** Assume (M) and 2NB·L(τ)² < 1 for all τ ≤ T. Then every bounded-X L²
solution of the FBSDE on [0, T] coincides with the Markov field solution.

*Proof.* Since L is bounded on [0, T] and Ψ_L is continuous with Ψ_L(0⁺, Λ) = 2NBΛ² < 1
uniformly, there is δ̲ > 0 with Ψ_L(δ, L(τ)) < 1 for all δ ≤ δ̲, τ ≤ T; partition [0, T]
backward into finitely many layers of width ≤ δ̲. Layer 1 (terminal): Λ = 0; Step 1 of
Theorem 4.1 identifies any solution with the field on it; in particular
Y_{T−δ₁} = u(δ₁, X_{T−δ₁}). Induction: on the next layer both the solution and the field
solution solve the layer FBSDE with the same F-measurable initial X and the same
Λ = L(τ_{k−1})-Lipschitz terminal function u(τ_{k−1}, ·); conditional uniqueness with
Ψ_L < 1 (the Step-1 argument verbatim, with the terminal difference bounded by
Λ|ΔX_{t₁}|) identifies them. ∎

**Corollary 5.2.** Under (M), every admissible equilibrium is Markov — and hence
satisfies whatever sign structure the field satisfies (numerically: exact no-bluffing at
N = 2) — on horizons up to τ_D := sup{τ : 2NB sup_{s≤τ}L(s)² < 1}.

*Reference example, honest numbers:* B = 12 (unoptimized), threshold L < 1/√(2NB) =
0.144; the field's *unweighted* Lipschitz constant is boundary-dominated,
L(τ) ≈ |w₁(τ, 0)| = (a/q)(e^{q²τ} − 1) (§6.1; q = ∂zH(a)), giving **τ_D ≈ 0.078 ≈ 15×**
the single-shot δ\* ≈ 0.0052. The obstruction to reaching the sharp gain horizon
τ\* ≈ 3.09 is that Ψ_L uses the global Lipschitz norm while the boundary gradients sit
where the diffusion vanishes: the natural refinement is a weighted norm
(|∂ₓu| weighted by x(1−x), the intrinsic metric of the degenerate diffusion), which
would replace L(τ) by an interior-gain quantity numerically ≈ x(1−x)|∂zzH||w| — the
attempt-1 gain — and should push τ_D to ≈ τ\*. Not carried out (OPEN; concrete and
well-posed).

**Remark 5.3.** Theorem 5.1 is, to this program's knowledge, the first statement
identifying *all* admissible [QZ] equilibria with the Markov one beyond a single
small-time application — the identification range is limited by the field's gradient
growth, not by T. It converts G2-for-N=2 on [0, τ_D] into a *checkable field property*
(and reduces "non-Markov wildness" to the post-τ_D region).

---

## 6. The all-horizon Markov maximum principle: exact structure and the precise obstruction

Standing assumptions in this section (R): N = 2; H ∈ C² in z, ∂zzH > 0; the field
u_i ∈ C^{1,2}((0, T̄] × [0,1]) with ∂ₓw_i continuous up to the boundary, uniformly on
compact τ-intervals; σ solves the consistency fixed point (C) (attempt 1 §6). Invariant
to propagate: **(I)**: F := Ẑ¹ ≥ 0, G := −Ẑ² ≥ 0, w₁ ≤ 0 ≤ w₂.

### 6.1 Boundary structure (PROVEN under (R); NUMERICAL ×3)

At the vertices the diffusion degenerates: σ(τ, 0) = σ(τ, 1) = 0. Consequently:

- **F(τ, 1) ≡ 0 and G(τ, 0) ≡ 0 identically** (Ẑ¹(τ,1) = A₁(1) = 0 etc.): the
  invariant is *pinned* at zero on one vertex each — first-touching arguments must
  handle a permanently-touching boundary.
- **X̄(τ, 1) = θ¹(τ, 1) = ∂zH(0) = 0** and symmetrically X̄(τ, 0) = 0.
- **w₁(τ, 1) ≡ 0** (and w₂(τ, 0) ≡ 0): differentiate the u₁-PDE in x at x = 1; every
  term carries σ, σσ′, X̄ or ∂zH(Ẑ¹) — all zero there — so ∂τw₁(τ, 1) = 0 with
  w₁(0, 1) = 0. *Numerical check* (`n2_boundary_refine.py`): the one-sided FD value of
  w₁ at x = 1 halves with h (−0.0304 → −0.0153 for h = 0.01 → 0.005 at τ = 1) and
  equals −½u₁ₓₓ(τ,1)h to 1–3%: w₁(τ,1) = 0, u₁ exactly quadratic at the vertex. (This
  also resolves the apparent conflict with attempt 1's table, whose "max w₁" column is
  the FD artifact −½u₁ₓₓh.)
- **Closed boundary ODEs**: ∂τw₁(τ, 0) = q[−a + q·w₁(τ, 0)], q := ∂zH(a), so
  w₁(τ, 0) = (a/q)(1 − e^{q²τ}) < 0 — matched numerically to 1–5% for τ ≤ 3–4
  (`n2_pde_asym.py`; later τ: the boundary layer outruns the grid, deviation as
  expected). Symmetrically for w₂(τ, 1).
- **Collar protection (PROVEN):** near x = 1, |w₁| ≤ ω(1 − x) with ω := sup|∂ₓw₁|, so
  F ≥ (1 − x)[a − 2Θω(1 − x)] > 0 on a collar of width a/(2Θω) — violations of F cannot
  enter from the pinned vertex; near x = 0, F(τ, 0) = a + w₁σ|₀ = a > 0. Same for G,
  w₁, w₂ (w₁'s other vertex value is strictly negative by the boundary ODE). All four
  invariant components are therefore protected at the boundary; any first violation is
  interior.

### 6.2 Three touching cases close (PROVEN)

The differentiated u₁-PDE is
∂τw₁ = ½σ²∂ₓₓw₁ + σσ′∂ₓw₁ − (σ′X̄ + σX̄′)w₁ − σX̄∂ₓw₁ + ∂zH(Ẑ¹)·∂ₓẐ¹. At an interior
first-touching point of w₁ (w₁ = 0, ∂ₓw₁ = 0, ∂ₓₓw₁ ≤ 0): every term proportional to
w₁ or ∂ₓw₁ vanishes, the elliptic term is ≤ 0, and ∂ₓẐ¹ = A₁′ + ∂ₓ(w₁σ) = −a there;
hence

  ∂τw₁ ≤ −a·∂zH(Ẑ¹) ≤ aL₁·F⁻,

nonpositive when F ≥ 0 and controlled linearly by the F-violation in general —
Grönwall-compatible. Symmetrically for w₂ against G. And F, G cannot touch at the same
point: it would force θ¹ = θ² = 0, σ = 0, hence F = A₁ > 0, contradiction.

### 6.3 The F-touching case: exact reduction (PROVEN) and the obstruction (OPEN)

At an interior F-touching point (τ₀, x₀): F = 0, ∂ₓF = 0, ∂ₓₓF ≥ 0, and — using the
other invariant components — σ > 0, θ² < 0, w₁ = −A₁/σ < 0, X̄ = (1−x)θ² < 0. Two exact
cancellations (both re-derived twice; uses (w₁σ)′ = a and A₁ linear) reduce the
differentiated PDE to:

  σ∂τw₁|_touch = ½σ²∂ₓₓF + ½A₁σσ″ + A₁σX̄′ − aσX̄,

and implicit differentiation of (C) dresses it into (h_i := ∂zzH(Ẑ^i), xf := x(1−x),
Φ_σ = 1 + xf(L₀|w₁| + h₂w₂) ≥ 1):

  **∂τF|_touch = [(1 + xf h₂w₂)(½σ²∂ₓₓF + ½A₁σσ″ + A₁σX̄′ − aσX̄) + |w₁|xf h₂σ·∂τw₂]/Φ_σ.**

Favorable: ½σ²∂ₓₓF ≥ 0; −aσX̄ > 0; both prefactors ≥ 1 > 0. **Unsigned residue:**
½A₁σσ″ + A₁σX̄′ + (1 + xf h₂w₂)^{-1}|w₁|xf h₂σ·∂τw₂ — every term proportional to
A₁(x₀) = a(1 − x₀) (using |w₁|σ = A₁), *not* to F. A hostile ∂τw₂ (the other type's
gradient dynamics) or σ″, X̄′ of the wrong sign at the touching moment can push F
negative, and nothing in the first-order invariant system (I) bounds them by the
violations. **Gap G2-M (precise formulation):** prove that at any interior F-touching
point of a Markov solution satisfying (I) up to time τ₀,

  ½A₁σσ″ + A₁σX̄′ + (1 + xf h₂w₂)^{-1}|w₁|xf h₂σ·∂τw₂ ≥ −C·(violation mass of (I)),

or exhibit a Markov solution where it fails. This is second-order joint information
about the two types' fields; candidate sources: (i) differentiating the w₂-PDE and
evaluating at the F-touching point (couples to ∂ₓG there — unsigned); (ii) an integral
identity of rent-accounting type (Remark 1.3) localized near the touching point; (iii) a
weighted vector maximum principle — but the coupling matrix is not cooperative-sign, so
no standard weakly-coupled-system theorem applies. This sharpens attempt 1 §8.5's flag
into an exact formula and is, in this attempt's assessment, the honest hard core of
N = 2 G2 at large horizon (together with non-Markov solutions beyond τ_D, which is
G1-flavored).

*Consistency with numerics:* on the computed branch the interior minimum of F stays
strictly positive at every tested horizon (τ ≤ 20 symmetric, τ ≤ 8 spread-3, τ ≤ 6
asymmetric-H) with the scaled margin min F/(1−x) decaying slowly (≈ τ^{−0.47}) —
suggesting the residue is in fact favorable along real solutions, i.e. G2-M is true but
needs the missing joint structure.

---

## 7. Proposition 7.1: rigidity is robust to small sign violations (PROVEN); G2 reformulated

**Proposition 7.1.** In the frozen setting of attempt 2 (bounded measurable deterministic
ᾱ, β, θ̄ on [0, T]; β ∈ [0, L₁]; κ := θ̄(θ̄ − β), K̄ := sup|κ| ≤ Θ(Θ + L₁)), decompose
ᾱ = ᾱ⁺ − ᾱ⁻. If

  **∫₀ᵀ ᾱ⁻(t)dt < e^{−K̄T}/L₁,**

then h(u) = 1 + β_uΓ(u) ≥ 1 − L₁e^{K̄T}∫₀ᵀᾱ⁻dt > 0 for all u, and the full frozen system
has only the zero L² solution at every horizon (Theorem A, general-sign variant: Leb{h=0}
= 0 and ᾱ/h bounded).

*Proof.* Γ(u) = ∫_u^T ᾱ_t e^{−∫_u^tκ}dt ≥ −∫_u^Tᾱ⁻_te^{K̄(t−u)}dt ≥ −e^{K̄T}∫₀ᵀᾱ⁻dt;
multiply by β ≤ L₁. ∎

**Consequences.**
- The rigidity architecture needs *h bounded away from 0*, not exact signs. Violations
  of no-bluffing are harmless as long as their **mass** (time-integral of the negative
  chord slope they induce) is below an explicit structural threshold. Theorem B's
  multiplicity needs mass ≥ e^{−K̄T}/L₁ — an O(1) demand.
- The genuine N ≥ 3 violations of Corollary 3.3 have, near the terminal layer, mass
  O(τ²)·(occupation time of an O(τ²)-thin strip) — far below threshold. At the frozen
  level, **the N ≥ 3 discovery does not break the program; it breaks the slogan.**
  (Caveat: the frozen reduction itself is currently N = 2-symmetric; the N ≥ 3 statement
  is heuristic until a general-N frozen theorem exists.)
- **G2, correctly reformulated (the remaining open problem):** *show that every pair of
  admissible equilibria generates difference-quotient coefficients whose negative-part
  mass ∫(ᾱ)⁻dt is below the Proposition 7.1 threshold* — with exact signs (zero mass) as
  the natural N = 2 conjecture. Everything proven in §§3–6 is evidence for and partial
  progress on this form: zero mass near maturity for all solutions (Thm 4.1), zero mass
  on [0, τ_D] under (M) (Thm 5.1 + field numerics), small mass at N ≥ 3 near maturity
  (Cor 3.3 + Rem 4.2).

---

## 8. The counterexample direction: assessment (honest; nothing constructed)

What would a genuine bluffing-driven multiplicity now require?

1. *N = 2:* an equilibrium with Ẑ¹ < 0 on a set of positive measure and mass above the
   §7 threshold. It must be non-Markov or live beyond τ_D (Thm 5.1), must agree with the
   Markov field on the terminal layer (Thm 4.1), and its bluffing must survive the
   §6 favorable structure (numerically the margin never closes). No construction
   principle is visible; the decoupled mechanism of §2 (steering into rent pools) is
   exactly what the filter fixed point neutralizes, and Remark 1.3 shows bluffing burns
   the aggregate rent that must fund it.
2. *N ≥ 3:* bluffing exists on the equilibrium branch (Cor 3.3) but is thin; amplifying
   it needs the field's own violation strip to widen to O(1) mass at large τ — a
   numerical question this attempt leaves open (the N = 3 solver is short-horizon;
   extending it to τ ≈ 5–10 with adaptive stability is the concrete next experiment).
   Even then, multiplicity additionally needs the round-2 resonance tuning βΓ ≡ −1 on
   positive measure — infinitely non-generic — plus a general-N analogue of the frozen
   theory that does not yet exist.

Assessment unchanged in direction from round 2, sharpened in content: the bluffing route
to multiplicity remains unpromising; the genuinely new fact is that *thin* bluffing is
real and structural at N ≥ 3.

---

## 9. Status and gap accounting after attempt 3

- **G2 (original form, "no-bluffing propagates to the whole admissible class"):**
  - N ≥ 3: **REFUTED** (Corollary 3.3; modulo §3.1 small-time field regularity;
    coefficient confirmed numerically to 0.25–0.8% after τ→0 extrapolation, plus a
    machine-precision independent algebra route). The refutation is by the canonical
    equilibrium itself.
  - N = 2: **OPEN, substantially narrowed.** Proven: terminal layer, all solutions
    (Thm 4.1, unconditional); [0, τ_D] under (M) (Thm 5.1); boundary + three of four
    touching cases of the Markov maximum principle (§6). Remaining hard core: G2-M
    (the F-touching residue, exact formula in §6.3) and non-Markov solutions beyond
    τ_D (shares its nature with G1).
- **G2 (reformulated, violation-mass form — §7):** the correct target going forward;
  OPEN; strictly weaker than exact signs and provably sufficient at the frozen level.
- **G1:** untouched, unchanged, still required for OP-A even if G2 closes fully.
- **OP-A:** still open. **OP-B:** untouched.
- *New unconditional deliverables of this round:* Prop 2.1 (best-response
  insufficiency — locates the difficulty in the fixed point), Thm 4.1 (terminal-layer
  signs for all equilibria), the c(x) formula with its symmetric-cancellation law,
  the w₁(τ,1) ≡ 0 / boundary-ODE identities, the exact F-touching reduction, Prop 7.1
  (robust rigidity), Ψ_L and the layered-identification scheme.

---

## 10. Verification checklist for the adversarial pass

1. §3 expansion: re-derive 2r_i and c(x) from the PDE (watch: the operator is
   ½Σσ_kσ_l∂²_{kl}, not ½(σ·∇)² — the first-derivative correction term must NOT appear;
   A_i linear kills ∇²A_i). Check the symmetric-model cancellation (mirror parities of
   σ_P, σ⁰, X̄⁰) and that c is i-independent on S_i.
2. Re-run `n3_pde_smalltau.py`; check the analytic block against an independent
   computation of c; vary the grid further (the attempt itself ran M = 121/dt = 2.5e−5
   and M = 91/dt = 5e−5 — try M = 181 and/or a different integrator); confirm the
   τ²-scaling and the transect; confirm extreme types never violate. Try a second
   asymmetric model (e.g. v = (1, −0.4, −1) or even-v with H''' ≠ 0) — c should follow
   the formula.
3. Prop 2.1: re-run `bestresponse_bluff.py`; verify the HJB is the correct best-response
   equation for the stated decoupled problem, and that q's range matches the equilibrium
   range constraint.
4. Thm 4.1: scrutinize the conditionalization (Step 1) — measurability/continuity of
   t ↦ E_{t₀}|ΔX_t|², conditional Grönwall; recompute C₁, C_Y and the reference-example
   δ₀; assess the Step-3 citation (is the uniform-in-k Lipschitz propagation of the
   Picard fields airtight in the cited sources for σ = σ(t, x, z)?) — this is the one
   step that could downgrade the theorem to conditional.
5. Thm 5.1: re-derive Ψ_L (the terminal-Λ term; check Ψ_L(0⁺, Λ) = 2NBΛ²); check the
   induction's use of the field as the comparison solution needs exactly (M); recompute
   τ_D ≈ 0.078 for the reference example from the boundary ODE for L(τ).
6. §6: re-derive the two cancellations in σ∂τw₁|_touch (variation: derive ∂τF directly
   in the variables (z₁, z₂) using σ = S(x, z₁, z₂) explicit — same result, no implicit
   function); verify the sign inventory at the touching point (σ > 0 from G-invariant;
   X̄ < 0); verify w₁(τ,1) ≡ 0 needs only (R) and ∂zH(0) = 0; re-run
   `n2_boundary_refine.py` with a third grid (M = 801).
7. Prop 7.1: two-line proof — check the exponential bound direction and that Theorem A's
   general-sign variant hypotheses are exactly met.
8. Challenge Cor 3.3's scope: is the §3.1 regularity hypothesis (two-term Taylor of the
   field uniform in a τ²-neighborhood of S_i) discharging correctly onto the strip
   argument? The numerics measure Ẑ² ON S_i (clean) and the flip at one-grid-cell
   distance (dirtier) — if the verifier distrusts the strip, the on-slice statement
   Ẑ²|_{S₂} = τ²c + O(τ³) ≠ 0 already refutes "sgn Ẑ^i = sgn A_i a.e." as stated? —
   note A_i = 0 ON S_i is measure-zero, so the literal a.e. statement needs the strip;
   make sure the note's claim quantifies over the strip, not the slice (it does).
9. Literature: search for any prior "no-bluffing"/trade-sign result in Kyle–Back-type
   equilibria with strictly convex costs (Back 1992's monotone bridge strategies are
   the classical-class analogue; Huddart–Hughes–Levine, *Public Disclosure and
   Dissimulation of Insider Trades*, Econometrica 69(3) 2001, 665–681, establish
   *deliberate* mixed-strategy bluffing in multiperiod Kyle with post-trade
   disclosure — different model, instructive contrast: there the bluffing channel is
   the mandatory disclosure, here the candidate channel is the filter's state-dependent
   impact, which §2 shows is exploitable off-equilibrium and §4–§6 show is
   self-neutralizing on-equilibrium at N = 2); and for maximum-principle results for
   weakly-coupled quasilinear systems with non-cooperative coupling that could attack
   G2-M (checked 2026-08-02: standard invariant-region theorems — Chueh–Conley–Smoller
   type — require quasi-monotone/cooperative coupling; ours is not, consistent with the
   obstruction being real).
