# Problem 4, Attempt 1 — Kyle–Back global equilibrium uniqueness beyond small horizons

**Date:** 2026-08-02. **Status of this document:** attempt (pre-verification). Every claim
below is labeled PROVEN / PARTIAL / NUMERICAL / CONJECTURE. Numerical code:
`research/problem4_kyle_back/n2_pde.py`, `n2_check.py` (plus the sign-check snippet
reproduced in §7.4).

**Base paper (read in full, arXiv HTML, June 2025 v1):** B. Qiao & J. Zhang, *A New
Approach for the Continuous Time Kyle-Back Strategic Insider Equilibrium Problem*,
[arXiv:2506.12281](https://arxiv.org/abs/2506.12281) — hereafter **[QZ]**. Supporting:
Back (RFS 1992); Cho (F&S 2003); Back–Baruch (Econometrica 2004); Ma–Wu–Zhang–Zhang,
*On well-posedness of FBSDEs — a unified approach*, Ann. Appl. Probab. 25(4) 2015
(**[MWZZ]**, decoupling fields / characteristic BSDE); J. Zhang, *BSDEs: From Linear to
Fully Nonlinear Theory* (Springer 2017); Rochet–Vila (1994, static uniqueness when the
insider observes noise flow).

---

## 0. Summary of what this attempt achieves

The open problem (both project surveys, OP2): continuous-time Kyle–Back, one insider with
private terminal-value signal, noise traders, competitive risk-neutral market maker
setting price = conditional expectation of value given order flow. Existence of
equilibrium is classical (Back 1992, general non-Gaussian value); uniqueness was known
only within structural classes (Markovian pricing rules: Back; linear: Cho) until [QZ]
proved uniqueness with **no structural restriction** — but only for **small horizon** T.
Long horizons are open; multiplicity is a live possibility.

Results of this attempt:

1. **(Scope correction — PROVEN, §1)** [QZ]'s theorem does *not* apply to the classical
   costless Kyle–Back model: their standing Assumption 3.1 (∂zH bounded and Lipschitz)
   fails for f ≡ 0, where H(z) = m|z| (bounded rate) or H ≡ +∞ (unbounded rate). The
   surveys' framing "global uniqueness, small time" silently concerns a
   **cost-regularized class** (strictly convex trading cost, bounded rates). The
   classical bridge equilibria are excluded by [QZ]'s admissibility (not square
   integrable) and recovered only in "set value". So there are two distinct open
   problems: **OP-A** (long-horizon uniqueness in the [QZ] regularized class) and
   **OP-B** (any-horizon unrestricted uniqueness in the classical class). This attempt
   makes progress on OP-A and clarifies the mechanism relevant to both.

2. **(Quantitative small-time theorem — PROVEN, §4)** An explicit uniqueness horizon for
   the [QZ] FBSDE: uniqueness of bounded-simplex solutions holds whenever
   Ψ(T) := N²·(a/2)²·K_b(T)·B·T·e^{AT} < 1, with all constants explicit in
   (Θ, L₁, a, N) = (rate bound, filter gain = Lip(∂zH), value spread, #atoms). Leading
   order: **δ\* ≈ [8 N² (a/2)² Θ² L₁ (Θ + 2L₁)]^{-1}**. [QZ] only assert existence of
   some δ > 0. The formula exposes the structure: the radius shrinks like N^{-2}
   (consistent with the FBSDE becoming infinite-dimensional for continuous V), like
   (value spread)^{-2}, and like L₁^{-1}; it diverges as L₁ → 0 (degenerate
   constant-rate model: global uniqueness). A scaling argument (§4.3) shows the
   only relevant dimensionless horizon is κ ≈ a²T/c² for quadratic cost c, so
   "small time" ⇔ "large cost / weak information", and the classical limit c → 0 sits
   at κ = ∞ — maximally far from every known technique.

3. **(Where the argument breaks — PROVEN structure + NUMERICAL constants, §5–§7)** The
   forward diffusion of the [QZ] FBSDE depends on Z (the insider's optimal rate feeds
   the market maker's filter). This is precisely the pathological case of FBSDE theory:
   we exhibit the canonical resonance example (X = ∫Z dB, Y_T = X_T: a continuum of
   solutions at gain exactly 1, any horizon) and identify the system's **feedback gain**
   g(t) = |ψ′(σ\*)| (§6) as the quantity every sign-blind (Lipschitz/contraction/
   dominating-ODE) argument must keep < 1. Solving the N = 2 equilibrium PDE for [QZ]'s
   own Example 4.6 shows the actual equilibrium's gain **crosses 1 at τ\* = 3.0902**
   (grid-robust to 5 digits) and grows without saturation (≈ τ^0.7, reaching 4.41 by
   τ = 20). Hence: *no refinement of the constants in any argument that uses only the
   Lipschitz data can reach large horizons* — the obstruction is real at the level of
   technique, and its exact location is now known.

4. **(Why uniqueness plausibly survives anyway — PROVEN sign structure, §6–§8)** The
   equilibrium has an exact sign structure invisible to Lipschitz arguments:
   (i) convexity of the Hamiltonian gives nonnegative difference quotients β ≥ 0;
   (ii) the equilibrium is **belief-monotone** (u₁′ ≤ 0 ≤ u₂′: each type's value falls
   as the market's belief moves toward his type) and **no-bluffing**
   (Ẑ¹ ≥ 0 ≥ Ẑ²: high type never sells; verified to hold *exactly* along the computed
   equilibrium at all tested horizons); (iii) under belief-monotonicity the
   market-maker/insider consistency fixed point σ = ψ(σ) has ψ nonincreasing, hence a
   **unique root for arbitrary gain magnitude**, with implicit-function factor
   (1 + |ψ′|)^{-1} ≤ 1 — the resonance is one-sided. The feedback is self-stabilizing:
   gain > 1 is harmless in truth but fatal to sign-blind proofs.

5. **(Rigidity theorem for the linearized loop — PROVEN for deterministic coefficients,
   §8)** For the frozen-coefficient linearization of the two-solution difference system
   (N = 2, symmetric sector), uniqueness holds **for all horizons** whenever the
   resonance weight h(s) = 1 + G(s) stays positive — automatic under no-bluffing signs
   (h ≥ 1) — by a Girsanov + quadratic-variation argument that uses no smallness at
   all. Multiplicity in the linearized loop would require h ≡ 0 on a set of positive
   measure, which the zero-terminal/driver-coupled structure of the [QZ] BSDE makes
   impossible for nonconstant weights (unlike terminal-coupled FBSDEs, where the
   canonical counterexample lives). Conclusion: **linear resonance cannot produce
   multiplicity in this model class**; any counterexample must be fully nonlinear or
   exploit random-coefficient effects (the precise gap is isolated as Gap G1, §8.4).

6. **(Conjectures + the missing lemmas, §9)** Conjecture A: global (all-horizon)
   uniqueness holds in the [QZ] class. The two missing lemmas are stated precisely:
   (G1) adapted-coefficient extension of the weight-positivity argument (a comparison
   theorem for an adjoint linear BSDE); (G2) propagation of belief-monotonicity /
   a-priori gradient bound for the quasilinear PDE system (maximum-principle sketch
   given; numerically true up to τ = 20).

Honest bottom line: the open problem is **not resolved**. What is delivered is (a) an
explicit, structural characterization of exactly where and why the small-time argument
dies (a finite, computable horizon at which the true equilibrium's feedback gain crosses
the contraction threshold), and (b) a proven mechanism (sign rigidity of the
driver-coupled, zero-terminal loop) showing the failure is a limitation of technique,
not evidence of multiplicity — plus the two precisely-stated lemmas that separate the
current state from a full global uniqueness theorem in the regularized class.

---

## 1. Two open problems, not one

### 1.1 The [QZ] model (weak formulation)

Canonical space: Q ≡ B a ℙ-Brownian motion, 𝔽 = σ(V) ∨ 𝔽^B. Insider of type v trades at
bounded, 𝔽^B-progressive rate θ′; Girsanov density M^{θ′} = ℰ(∫θ′dB); ℙ^{θ′} = M^{θ′}_T·ℙ.
Insider's objective (with trading cost/legal risk f ≥ 0, f(·,0) = 0):

  J(P; v, θ′) = 𝔼^{ℙθ′}[ ∫₀ᵀ (v − P_t)θ′_t dt − ∫₀ᵀ f_t(θ′_t)dt ].

Market maker: P^θ_t = 𝔼^{ℙθ}[V | ℱ^Q_t] (Kallianpur–Striebel). Equilibrium: mutual best
response (QZ Def. 2.4). Hamiltonian H_t(z) := sup_{θ∈A}[zθ − f_t(θ)] — **convex in z**
(sup of affine maps), H ≥ 0, H(0) = 0 when f ≥ 0 = f(0).

**Standing assumption in [QZ] (their Assumption 3.1):** ∂z H bounded (:= Θ) and uniformly
Lipschitz (:= L₁), H(·,0) bounded.

### 1.2 The classical model is excluded (PROVEN)

For the classical costless model f ≡ 0:
- A = ℝ: H ≡ +∞. Assumption fails.
- A = [−m, m]: H(z) = m|z|, ∂zH = m·sgn(z) — bounded but **not Lipschitz** (not even
  continuous). Assumption fails; the optimal rate is bang-bang and (3.9) of [QZ]
  (θ = ∂zH(Ẑ)) is ill-defined at Ẑ = 0.

Moreover the classical bridge equilibria (Back) have 𝔼∫|θ\*|²dt = ∞ (QZ Remark 2.3),
violating [QZ] admissibility; [QZ] recover only their *value* as a limit of
ε-equilibria ("set value", their §5). So:

- **OP-A (this attempt):** in the [QZ] class (strictly convex smooth cost, bounded
  rates), does FBSDE (3.13) below have a unique bounded solution for **all** T?
- **OP-B (untouched here, flagged):** in the classical class (f ≡ 0, bridge-type
  admissibility), is the equilibrium unique among all admissible equilibria at any
  horizon? Nothing in [QZ] or here resolves OP-B; even a full OP-A theorem would not,
  because the classes are disjoint (bounded vs. non-square-integrable strategies).
  The surveys should be read with this distinction; both currently blur it.

### 1.3 The [QZ] FBSDE (independently re-derived — PROVEN)

Discrete value: V ∈ {v₁,…,v_N}, priors p_i > 0. Posterior X^i_t = ℙ^θ(V = v_i | ℱ_t)
= p_iM^{θ^i}_t / Σ_j p_jM^{θ^j}_t. Check (Itô, done from scratch): with D := Σp_jM^j,
dM^i = M^iθ^i dB, one gets dD = D X̄ dB (X̄ := Σ_j X^jθ^j), d(1/D) = (1/D)(−X̄dB + X̄²dt),
hence

  dX^i = X^i(θ^i − X̄)(dB − X̄ dt).   (F)

Insider's value BSDE, after taking sup over rates:

  Y^i_t = ∫ₜᵀ H_s(Ẑ^i_s) ds − ∫ₜᵀ Z^i_s dB_s,  Ẑ^i := v_i + Z^i − Σ_j v_j X^j.  (B)

Equilibrium ⇔ bounded-X solution of the coupled system (F)+(B) with
θ^i = ∂zH(Ẑ^i), P\* = Σv_iX^i (QZ Thm 3.2; proof verified — both directions use
uniqueness of the *decoupled* equations given the other component, which holds by
boundedness of ∂zH). Two structural facts used repeatedly below:

- **(S1) Conservation:** any bounded-X solution has X_t ∈ Δ_N (simplex), Σ_iX^i ≡ 1
  (QZ's Thm 4.1 proof: a bounded solution of (F) is the conditional-probability
  process).
- **(S2) Zero terminal + driver coupling:** the backward equation has terminal value
  **0**; the forward–backward coupling runs only through the driver H(Ẑ) and the
  diffusion coefficient — not through a terminal condition. §8 shows this is decisive.

**The structurally dangerous feature:** the forward diffusion coefficient
σ^i := X^i(∂zH(Ẑ^i) − X̄) **depends on Z**. Classical global well-posedness theory for
FBSDEs (Delarue 2002; four-step scheme; [MWZZ] dominating-ODE regimes) covers
σ = σ(t,x,y); σ depending on z is exactly where only small-time results and
counterexamples exist. [QZ]'s small-time proof is: truncate X to make coefficients
uniformly Lipschitz, invoke standard small-duration well-posedness, then remove the
truncation using (S1). Nothing in their argument sees any structure beyond Lipschitz
constants — which is why §5–§7 can show it is doomed at moderate horizons.

---

## 2. A priori bounds (PROVEN)

Let (X,Y,Z) be any bounded-X solution (hence X ∈ Δ_N by (S1)). Let a := max_iv_i −
min_iv_i (value spread), ā := a/2, Θ := ‖∂zH‖_∞, and assume f ≥ 0, f(·,0) = 0 so
H ≥ 0 = H(·,0).

**Proposition 2.1.** 0 ≤ Y^i_t ≤ Θ·a·(T − t) for all i, t.

*Proof.* |v_i − Σv_jX^j| ≤ a on Δ_N, so with the difference-quotient slope
α_s := [H(Ẑ^i_s) − H(v_i − v·X_s)] / Z^i_s (when Z^i_s ≠ 0, else 0), |α| ≤ Θ (mean
slope of a Θ-Lipschitz function), and H(Ẑ^i) = H(v_i − v·X) + αZ^i. Girsanov with
bounded kernel α (Novikov trivially satisfied) gives
Y^i_t = 𝔼^{Q,i}_t ∫ₜᵀ H(v_i − v·X_s)ds and 0 ≤ H(v_i − v·X) ≤ H(0) + Θa = Θa. ∎

Interpretation: the insider's remaining rent is at most (max rate) × (max mispricing) ×
(remaining time). Note the bound **grows linearly in T**: on long horizons the solution
itself is perfectly tame — no blow-up of values — even though (§5) every Lipschitz
argument fails. Standard BSDE estimates similarly give 𝔼∫₀ᵀ|Z^i|²dt ≤ C(Θ,a,T) < ∞;
solutions are taken in the usual L² class throughout.

---

## 3. Exact linearization of the two-solution difference system (PROVEN)

Let (X,Y,Z), (X̃,Ỹ,Z̃) be two bounded-X solutions; Δ· := · − ·̃. Because ∂zH is
monotone (H convex) and Lipschitz, define difference quotients (no smoothness of H
needed):

  α^i_t := ΔH^i / ΔẐ^i ∈ [−Θ, Θ],  β^i_t := Δ(∂zH(Ẑ^i)) / ΔẐ^i ∈ **[0, L₁]**,

(set to 0 when ΔẐ^i = 0), where ΔẐ^i = ΔZ^i − v·ΔX. Then *exactly* (no remainder):

  dΔY^i = −α^i(ΔZ^i − v·ΔX)dt + ΔZ^i dB,  ΔY^i_T = 0,   (ΔB)
  dΔX^i = Δσ^i dB − [Δσ^i X̄ + σ̃^i ΔX̄]dt,  ΔX_0 = 0,    (ΔF)
  Δσ^i = ΔX^i(θ^i − X̄) + X̃^i(β^iΔẐ^i − ΔX̄),
  ΔX̄  = Σ_j[ΔX^jθ^j + X̃^jβ^jΔẐ^j].

Key sign facts:
- **β^i ≥ 0 always** (convexity of H — pure structure, no assumption).
- **Σ_iΔX^i ≡ 0** (both solutions live on the simplex), hence
  v·ΔX = Σ(v_i − m)ΔX^i for the midrange m, so |v·ΔX| ≤ ā·|ΔX|₁.
- **No-bluffing ⇒ sign of α:** if both solutions satisfy sgn(Ẑ^i) = sgn(v_i − v·X)
  appropriately (for N = 2: Ẑ¹ ≥ 0 ≥ Ẑ² — "the high type never sells"), then since
  ∂zH is nondecreasing and ∂zH(0) = 0, the mean slope α^i of H over an interval on
  which the relevant sign is constant satisfies **α¹ ∈ [0,Θ], α² ∈ [−Θ,0]**.

Global uniqueness in the [QZ] class ⇔ this *linear* (random-coefficient) FBSDE has only
the zero solution for every admissible coefficient family. This reformulation is exact,
not approximate — the route to everything below.

---

## 4. Quantitative small-time uniqueness (PROVEN; sharpening of QZ Thm 4.1)

### 4.1 Estimates

Work in ℓ² norms over i; |·|₂ etc. All steps are elementary Itô + Young + Gronwall.

**Backward.** From (ΔB), Itô on (ΔY^i)², Young with the splitting
2ΔY α ΔZ ≤ ½ΔZ² + 2Θ²ΔY², 2ΔY α(v·ΔX) ≤ ΔY² + Θ²(v·ΔX)²:

  𝔼∫₀ᵀ(ΔZ^i)²dt ≤ K_b(T)·S,  S := 𝔼∫₀ᵀ(v·ΔX)²dt,
  **K_b(T) := 2Θ²[1 + (2Θ²+1)T e^{(2Θ²+1)T}]**.

**Forward.** Using X, X̃ ∈ Δ_N (so ‖X̃‖₂ ≤ 1, |θ^i − X̄| ≤ 2Θ, |σ̃^i| ≤ 2ΘX̃^i) and
|v·ΔX| ≤ ā√N|ΔX|₂:

  |ΔX̄| ≤ (Θ + L₁ā)√N|ΔX|₂ + L₁|ΔZ|₂,
  |Δσ|₂ ≤ P|ΔX|₂ + 2L₁|ΔZ|₂,  P := (3Θ + 2L₁ā)√N,
  |Δdrift|₂ ≤ ΘP′|ΔX|₂ + 4ΘL₁|ΔZ|₂,  P′ := (5Θ + 4L₁ā)√N.

Itô on |ΔX|₂², Young: with g(t) := 𝔼|ΔX_t|₂²,

  g′ ≤ A·g + B·𝔼|ΔZ_t|₂²,  **A := 2ΘP′ + 4ΘL₁ + 2P²,  B := 4ΘL₁ + 8L₁²**,

whence (g(0) = 0): S ≤ ā²N·B·T·e^{AT}·𝔼∫₀ᵀ|ΔZ|₂²dt.

**Loop closure.** Summing the backward bound over i: 𝔼∫|ΔZ|₂² ≤ N·K_b·S. Composing:

  𝔼∫₀ᵀ|ΔZ|₂²dt ≤ Ψ(T)·𝔼∫₀ᵀ|ΔZ|₂²dt,  **Ψ(T) := N²ā²K_b(T)·B·T·e^{AT}**.

**Theorem 4.1′.** If Ψ(T) < 1 then ΔZ ≡ 0, hence ΔX ≡ 0, ΔY ≡ 0: the bounded-X solution
of QZ-FBSDE (3.13) is unique on [0,T]. Leading order (T → 0):

  **δ\* ≈ [8 N² ā² Θ² L₁(Θ + 2L₁)]^{-1}.**

*Remarks.* (i) [QZ] Thm 4.1 asserts existence of some δ; this gives a formula and its
structural content: δ\* ∝ N^{-2} (each atom of V adds a coupled component; continuum V ⇒
δ\* → 0 through this route — an honest warning that even OP-A for general distributions
needs a dimension-free argument); δ\* ∝ ā^{-2} (information size); δ\* → ∞ as L₁ → 0
(if the rate does not respond to the signal, the filter decouples and uniqueness is
global — the degenerate anchor of the whole picture). (ii) Only uniqueness is claimed;
existence for T ≤ δ is [QZ]'s truncation argument. (iii) Constants are unoptimized;
what matters is finiteness and structure, since §7 shows *no* constant-chasing can
reach τ ≳ 3.1 in the reference example.

### 4.2 Numbers for the reference example

[QZ] Example 4.6: f(θ) = 1 − √(1−θ²), A = [−1,1] ⇒ H(z) = √(1+z²) − 1, Θ = L₁ = 1.
Take N = 2, v = ±1 (ā = 1, a = 2), p = (½,½). Then B = 12, A = 18√2 + 104 ≈ 129.5,
K_b(0) = 2, and solving Ψ(T) = 1 numerically: **δ\* ≈ 0.0036**. Compare: the true
technique frontier for this example is τ\* = 3.09 (§7), and true uniqueness is
conjectured for all T. The ~10³ gap between δ\* and τ\* is constants-slop; the gap
between τ\* and ∞ is *structural* and is the subject of §5–§8.

### 4.3 Scaling: what "small time" means economically (PROVEN, elementary)

For the quadratic-cost family f = cθ²/2 (H = z²/2c, capped to satisfy Assumption 3.1),
values ±v₀: rate θ ~ v₀/c, forward diffusion σ ~ x(1−x)·v₀/c, so the filter's
information-revelation time scale is c²/v₀². The only dimensionless horizon is

  **κ := v₀²T/c².**

Small-time uniqueness = small κ = strong costs / weak information. The classical model
is the limit c → 0 at fixed T: κ → ∞. Hence *no* small-time result, however optimized,
approaches OP-B; and for the reference example (effective c = v₀ = 1) the observed
threshold κ\* = τ\* ≈ 3.09 is an O(1) dimensionless constant, as it must be.

---

## 5. The resonance obstruction in FBSDE theory (PROVEN)

**Example 5.1 (canonical resonance; verified by direct computation).** Consider
X_t = ∫₀ᵗ λZ_s dB_s, Y_t = X_T − ∫ₜᵀ Z_s dB_s (forward diffusion = λz, zero driver,
terminal Y_T = X_T). Adaptedness of Y forces (λ−1)Z ≡ 0. For λ ≠ 1 the unique solution
is (0,0,0). For **λ = 1, every Z ∈ L² solves it**: X = Y = ∫ZdB. A continuum of
solutions at any horizon, at coupling gain exactly 1.

This is the disease all σ(z)-coupled FBSDE theory guards against: contraction arguments
(and [MWZZ]'s dominating Riccati ODE) enforce gain < 1. Two features to note for later:
the example's coupling runs through the **terminal condition** with a **constant**
weight; and its multiplicity requires the gain to sit **exactly at** +1 — persistently.
§8 shows the [QZ] system can do neither.

---

## 6. The feedback gain of the [QZ] system, and its one-sidedness (PROVEN)

Markov case (H = H(t,z)), N = 2, x := X¹ ∈ (0,1), values v₁ > v₂. Decoupling ansatz
Y^i = u_i(t, X_t), Z^i = w_i·σ with w_i := ∂ₓu_i and σ the forward diffusion of x.
Writing A₁(x) := v₁ − v·x ≥ 0 ≥ A₂(x) := v₂ − v·x, consistency of the insider's rate
with the market maker's filter is the **scalar fixed point**

  σ = ψ(σ) := x(1−x)[∂zH(A₁ + w₁σ) − ∂zH(A₂ + w₂σ)].   (C)

Define the **feedback gain** g := |ψ′(σ\*)| at the root. Every Lipschitz-based
uniqueness technique (small-time contraction; [MWZZ] regular decoupling field with the
implicit z-equation solved by contraction) requires g < 1 along the candidate solution.

**Lemma 6.1 (one-sided resonance — PROVEN, elementary, no smoothness of H needed).**
If **w₁ ≤ 0 ≤ w₂** (belief-monotonicity: the high type's value falls, and the low
type's value rises, in the market's belief x of the high state), then σ ↦ ψ(σ) is
*nonincreasing* — because ∂zH is nondecreasing (convexity) composed with affine maps of
slopes w₁ ≤ 0 and −w₂ ≤ 0. Hence:
(i) (C) has a **unique root for every gain magnitude** (σ − ψ(σ) is strictly increasing
    with derivative ≥ 1, and ψ is bounded);
(ii) the implicit-function factor is (1 − ψ′(σ\*))^{-1} = (1 + g)^{-1} **≤ 1**: the
    consistency map can never blow up on this side.
Multiplicity of the consistency root would require ψ *increasing* somewhere — i.e., a
violation of belief-monotonicity ("perverse" regime, cf. §8.3). ∎

Interpretation (the economics of the sign): if the market's belief in the high state is
perturbed upward, price rises, the high type's mispricing shrinks, he trades less, order
flow pushes belief back down. The filter loop is **negative feedback at the equilibrium
signs**. Nothing in Lipschitz data sees this sign.

---

## 7. Numerics: the gain crosses 1 at a finite, grid-robust horizon (NUMERICAL)

Setup: reference example of §4.2. Solve the coupled quasilinear PDE system backward
(τ := T − t forward), with (C) solved by vectorized Newton at every grid point
(G′ = 1 − ψ′ ≥ 1 by Lemma 6.1 — perfectly conditioned):

  ∂τu_i = ½σ²u_i″ − σX̄u_i′ + H(Ẑ_i),  u_i(0,·) = 0,
  Ẑ_i = A_i + w_iσ,  X̄ = x∂zH(Ẑ₁) + (1−x)∂zH(Ẑ₂).

Code: `research/problem4_kyle_back/n2_pde.py` (M = 201, dτ = 4·10⁻⁵),
`n2_check.py` (refinement M = 401, dτ = 10⁻⁵; long horizon to τ = 20). Validation:
symmetry u₂(τ,x) = u₁(τ,1−x) to 9·10⁻¹⁶; boundary identity u₁(τ,0) = τ·H(2) to 5·10⁻¹²
relative; fixed-point residual ≤ 10⁻¹⁶.

### 7.1 Results

| τ | gain max_x g | max w₁ | min w₂ | max|u| |
|------|------|--------|--------|--------|
| 0.25 | 0.067 | −0.003 | +0.003 | 0.309 |
| 1.0 | 0.302 | −0.015 | +0.015 | 1.236 |
| 2.0 | 0.643 | −0.047 | +0.047 | 2.472 |
| 3.0 | 0.971 | −0.105 | +0.105 | 3.708 |
| **3.09** | **1.000** | | | |
| 5.0 | 1.562 | −0.288 | +0.288 | 6.180 |
| 10.0 | 2.729 | −0.861 | +0.861 | 12.36 |
| 15.0 | 3.641 | −1.301 | +1.301 | 18.54 |
| 20.0 | 4.410 | −1.605 | +1.605 | 24.72 |

- **Crossing time τ\* = 3.0902**, identical at (M, dτ) = (201, 4·10⁻⁵) and
  (401, 10⁻⁵) — agreement to 5 digits. Gain max always at the symmetric point x = ½.
- Post-crossing growth ≈ τ^0.7 (local log-log slope drifting 0.93 → 0.67 by τ = 20):
  **no saturation below 1, no return below 1** — partial self-quenching (∂²H(Ẑ) falls
  as |Ẑ| grows) slows but does not stop the growth.
- **Belief-monotonicity holds at all horizons tested**: w₁ ≤ 0 ≤ w₂ everywhere
  (columns 3–4 never change sign).
- The PDE solve sails through τ\* with no loss of regularity — as Lemma 6.1 predicts:
  the crossing is invisible to the true dynamics, fatal only to sign-blind proofs.

### 7.2 What this establishes

(i) For this concrete [QZ]-admissible model the sufficient conditions of *all* existing
uniqueness arguments (including Theorem 4.1′) are violated by the actual equilibrium
beyond τ\* ≈ 3.09: the local feedback multiplier that these arguments bound by 1
genuinely exceeds 1. The failure of [QZ]'s Theorem 4.1 at longer horizons is therefore
**not** an artifact of loose constants. This answers, concretely, "identify exactly what
breaks as horizon length increases": the equilibrium's own filter-feedback gain crosses
the contraction threshold at an explicit dimensionless horizon (κ\* ≈ 3.09 in units of
§4.3), and grows without bound thereafter.

(ii) Simultaneously, the machinery that *would* fail at a genuine singularity (Newton on
(C); the implicit-function factor) remains uniformly benign — because of the sign
structure. The obstruction and its resolution mechanism are now cleanly separated.

### 7.3 Beliefs about generality (NUMERICAL + structure)

The crossing is not special to Example 4.6: by §4.3 scaling, any member of the family
has its own O(1) dimensionless threshold. The unbounded gain growth traces to
Proposition 2.1's linear-in-(T−t) value growth concentrating into value *gradients*
(e.g. u₁(τ,0) = τH(a) exactly, u₁(τ,1) = 0 ⇒ mean slope grows linearly in τ), which no
Lipschitz argument can tolerate but which is perfectly compatible with well-posedness.

### 7.4 No-bluffing holds exactly (NUMERICAL)

Along the computed equilibrium, min_x Ẑ¹ = 0 and max_x Ẑ² = 0 (attained only at the
degenerate boundaries x ∈ {0,1}) for all τ ≤ 12 tested: **Ẑ¹ ≥ 0 ≥ Ẑ² pointwise** —
the high type never sells, the low type never buys, at any horizon. (Snippet: rerun of
`n2_pde.py` loop printing min Ẑ¹, max Ẑ²; output all-zeros to 10⁻⁵ resolution.) So the
sign hypotheses of §3, Lemma 6.1 and Theorem 8.1 below are properties of the actual
equilibrium, not wishful assumptions — though *proving* their propagation is Gap G2.

---

## 8. Rigidity of the linearized loop (PROVEN, deterministic coefficients)

This section shows that in the [QZ] structure, *linear resonance cannot produce
multiplicity* — in sharp contrast to Example 5.1 — and isolates exactly what a full
proof still needs.

### 8.1 The frozen symmetric loop

N = 2 symmetric (v = ±1, p = (½,½)); the difference system of §3 evaluated at the
symmetric point with frozen coefficients: X̃¹ = X̃² = ½, θ¹ = −θ² = θ̄ ≥ 0,
β¹ = β² = β ∈ [0, L₁], α¹ = −α² = ᾱ (no-bluffing: ᾱ ≥ 0), X̄ = 0, in the antisymmetric
sector (ΔZ² = −ΔZ¹; note ΔX² = −ΔX¹ always, by conservation). Writing e := v·ΔX =
2ΔX¹, an exact computation (all θ̄-terms cancel; done twice, independently) gives the
**loop system**

  de = βΔZ¹dB − θ̄(θ̄−β)e dt,  e₀ = 0;
  dΔY¹ = −ᾱ(ΔZ¹ − e)dt + ΔZ¹dB,  ΔY¹_T = 0.   (L)

### 8.2 Theorem 8.1 (all-horizon uniqueness of the frozen loop — PROVEN)

Let ᾱ, β, θ̄ be bounded *deterministic* measurable functions of t with β ≥ 0 and
ᾱ ≥ 0. Then for **every** T, (L) has only the zero solution in L².

*Proof.* Since ΔY¹_T = 0 and ΔY¹₀ is deterministic (𝔽^B₀ trivial),

  R := ∫₀ᵀᾱ(ΔZ¹ − e)dt − ∫₀ᵀΔZ¹dB is a.s. constant.

Variation of constants (κ := θ̄(θ̄−β) deterministic): e_t = ∫₀ᵗe^{−∫ₛᵗκ}β_sΔZ¹_s dB_s.
Stochastic Fubini (bounded coefficients, L² integrand):
∫₀ᵀᾱ_te_t dt = ∫₀ᵀ G(s)ΔZ¹_s dB_s with

  **G(s) := β_s ∫ₛᵀ ᾱ_t e^{−∫ₛᵗκ}dt ≥ 0**  (signs: β ≥ 0, ᾱ ≥ 0; any sign of κ).

Hence R = ∫₀ᵀᾱΔZ¹dt − ∫₀ᵀ h(s)ΔZ¹_s dB_s with **h := 1 + G ≥ 1**. Let
ψ_t := 𝔼_t[∫ₜᵀᾱΔZ¹ds]; since R is constant, the martingale 𝔼_t[R] is constant, which
forces the martingale part of ψ to be h·ΔZ¹, i.e. dψ = −ᾱΔZ¹dt + hΔZ¹dB, ψ_T = 0.
Because h ≥ 1 > 0, Girsanov with the *bounded* kernel ᾱ/h (measure Q) turns this into
dψ = hΔZ¹dB^Q: ψ is a Q-martingale (standard integrability: bounded kernel on [0,T],
hΔZ¹ ∈ L²(ℙ)) vanishing at T, so ψ ≡ 0, so its quadratic variation ∫h²(ΔZ¹)²dt = 0,
so **ΔZ¹ ≡ 0** (h ≥ 1). Then e solves a homogeneous linear ODE-in-mean-square from
e₀ = 0: e ≡ 0; and ΔY¹ ≡ 0. ∎

**Remarks (all PROVEN within the frozen setting).**
1. *No smallness anywhere.* The result holds for all T, all magnitudes of ᾱ, β, θ̄ —
   the first "beyond-contraction" uniqueness statement for this loop.
2. *Where the signs enter.* Only through h ≥ 1. With **perverse** signs (ᾱ < 0:
   value-response inverted, the bluffing direction), h(s) = 1 + G(s) can reach 0; e.g.
   constants with κ = 0: h(s) = 1 − |ᾱ|β(T−s) hits 0 when **T ≥ 1/(|ᾱ|β)** — an
   explicit resonance horizon, the linear shadow of §7's τ\*. There the Girsanov kernel
   blows up and the argument (honestly) stops.
3. *Rigidity even when perverse.* Multiplicity needs more than h touching 0: repeating
   Example 5.1's construction requires h ≡ 0 on a set of *positive measure*, but
   h′ = −βᾱ e^{−κ(T−s)}-type expressions vanish only where the coefficients do — the
   zero-terminal, driver-coupled structure (S2) makes the resonance weight genuinely
   time-varying, unlike the constant terminal-coupling weight of Example 5.1. Within
   deterministic coefficients, kernel elements would have to be supported on the
   null set {h = 0}: there are none in L². So even the perverse frozen loop has no
   L² multiplicity — linear resonance is *not* a mechanism for non-uniqueness in the
   [QZ] class. A genuine counterexample, if it exists, must be built from fully
   nonlinear/random-coefficient effects.
4. *Consistency check.* Example 5.1 in this notation has coupling through the terminal
   condition with weight ≡ constant, and its multiplicity occurs exactly at
   "h ≡ 0 on positive measure" — the degenerate tuning that (S2) forbids. The two
   pictures agree.

### 8.3 What Theorem 8.1 suggests for the counterexample route (option (b) of the task)

A long-horizon counterexample would need: (i) an equilibrium violating no-bluffing /
belief-monotonicity over a time interval (so the local feedback becomes positive), and
(ii) a nonlinear mechanism sustaining the resonance identity over positive measure.
(i) contradicts the computed sign structure at every tested horizon in the symmetric
model (§7.4) and has no obvious asymmetric trigger (the signs come from convexity and
∂zH(0) = 0, both structural). My assessment: the counterexample direction is
**unpromising in the [QZ] class**; efforts should go to Conjecture A. (For OP-B the
question stays fully open — bang-bang ∂zH has no Lipschitz scale and the bridge class
admits wilder perturbations.)

### 8.4 Gap G1 (the precise missing step — honest statement)

Extending Theorem 8.1 to the true difference system requires *adapted random*
coefficients (ᾱ_t, β_t, κ_t). The proof breaks at exactly one point: stochastic Fubini
now produces an **anticipating** weight G(s) = β_s∫ₛᵀᾱ_t e^{−∫ₛᵗκ}dt (depends on future
coefficients), so the representation R = ∫ᾱΔZ¹dt − ∫hΔZ¹dB with adapted h fails. The
correct object is the adjoint linear BSDE for the "future-response weight": the ansatz
φ = Λe for φ_t := 𝔼_t[∫ₜᵀᾱe ds] fails to close (the martingale part of Λ couples to
ΔZ¹, not e), producing an extra unsigned martingale-correction term. **Gap G1:** prove
h_t ≥ h₀ > 0 for the adapted weight process — equivalently a comparison/positivity
theorem for that adjoint BSDE under β ≥ 0, ᾱ ≥ 0. This is a concrete, well-posed lemma;
I attempted two closures (weighted-energy on ψ²: reverts to smallness 2ᾱ²T < 1;
finite-Wiener-chaos induction: gives triviality of the kernel level-by-level using
h-positivity at top chaos level, but only for finite-chaos candidates). Neither closes
the general case. This is the sharpest point of the whole problem in my assessment.

### 8.5 Gap G2 (the second missing step)

Propagation of belief-monotonicity (w₁ ≤ 0 ≤ w₂) and an a-priori gradient bound
γ(t) := ‖∇u(t,·)‖ < ∞ for the quasilinear system of §7 for all T (NOT γ < 1/L₁, which
is false beyond τ\*). Sketch that appears to work at a touching point (say sup w₁ = 0
attained at interior (t₀,x₀)): all first-order and w₁-proportional terms vanish there,
and the source term reduces to ∂zH(A₁)A₁′ = −(v₁−v₂)∂zH(A₁) ≤ 0, the favorable sign;
what remains to control are the cross-terms through σ(w₂) entering the second-order
coefficient — a Krylov–Safonov / Bernstein-type argument for a 2-component weakly
coupled system. Not completed; numerically true to τ = 20. If G2 holds, Lemma 6.1 gives
a globally well-defined consistency map with factor ≤ 1, and uniqueness *within
belief-monotone Markovian equilibria with bounded ∇²u* follows for all T by a standard
energy comparison — a conditional theorem worth writing out in attempt 2.

---

## 9. Conjectures, and honest accounting

**Conjecture A (global uniqueness, [QZ] class).** For any H satisfying [QZ]
Assumption 3.1 with H convex, H(0) = 0, ∂zH(0) = 0, and any (v_i, p_i), the FBSDE has a
unique bounded-X solution for **every** T. Support: Lemma 6.1 + §7 numerics (the true
solution never sees a singularity); Theorem 8.1 (no linear-resonance mechanism);
absence of any economic source of multiplicity under negative feedback. Missing: G1
(adapted-weight positivity) and/or G2 (monotone-class PDE program) — either would give
at least a large conditional class; G1 in the general-coefficient form would give
Conjecture A outright for N = 2 symmetric, and the same argument architecture should
extend to general N (the loop becomes vector-valued; β-positivity survives; the
no-bluffing sign pattern becomes sgn α^i = sgn(v_i − v·X), which is the natural
N-state analog).

**Conjecture B (threshold universality).** For the family of §4.3, the gain-crossing
horizon is a decreasing O(1) function of the dimensionless information/cost ratio κ;
in particular every [QZ]-admissible model has finite τ\* — i.e., *no* Lipschitz-type
argument proves Conjecture A for any member of the class. (Numerically verified for one
model; the scaling argument makes it structural.)

**What this attempt does NOT do.**
- Does not resolve OP-A (global uniqueness in the regularized class): G1/G2 open.
- Does not touch OP-B (classical costless model): different admissibility class; all
  statements here about "the open problem from the surveys" must be read as OP-A plus
  the class-gap caveat of §1.2 — this caveat is itself a (minor but real) correction to
  both surveys.
- Theorem 8.1 is for the *frozen-coefficient symmetric* loop: it rules out one specific
  multiplicity mechanism; it is not a uniqueness theorem for the nonlinear system.
- Numerical statements (τ\* = 3.0902; sign preservation; gain growth) are for one model
  at two grid resolutions; they are robust but are evidence, not proof.

**Assessment of proximity.** The distance to a full OP-A theorem is exactly two lemmas
(G1, G2), both stated precisely, both plausibly within reach of existing BSDE-comparison
and weakly-coupled-parabolic-system technology; I could not close either in this pass.
The distance to OP-B remains large and is dominated by the unbounded/bang-bang
admissibility class, not by the feedback mechanism (which is cost-independent and
stabilizing).

## 10. Verification checklist for the adversarial pass

1. Re-derive (F) from the posterior formula (Itô; §1.3) — 5 lines.
2. Check Prop 2.1's Girsanov step (bounded kernel; H ≥ 0 needs f ≥ 0 = f(0)).
3. Recompute the constants of §4.1 (the claimed K_b, A, B, P, P′ — arithmetic only;
   errors here would change δ\* but nothing structural).
4. Verify Example 5.1 (direct substitution) and that λ ≠ 1 forces Z ≡ 0.
5. Verify Lemma 6.1 needs only monotone ∂zH (no C²) and the sign pattern.
6. Re-run `n2_pde.py` / `n2_check.py`; confirm τ\* stability, symmetry/boundary
   validations, and the §7.4 sign check; try a third grid (M = 801) and one asymmetric
   case (p ≠ ½ or v = (2,−1)) — the sign structure should persist, τ\* will move.
7. Scrutinize Theorem 8.1: (a) the exact cancellation Δσ¹ = ½βΔZ¹ at the symmetric
   point (recompute; two independent derivations gave it); (b) stochastic Fubini
   applicability; (c) the Q-martingale integrability footnote; (d) whether
   "deterministic coefficients" is used anywhere else than the Fubini step (it is also
   used for ΔY¹₀ deterministic — that part holds generally since 𝔽^B₀ is trivial).
8. Challenge §7.2(i)'s scope claim ("all existing arguments"): confirm that [QZ]'s
   proof, Theorem 4.1′, and the [MWZZ] dominating-ODE route each imply gain ≤ 1 along
   the solution when specialized to this system; the claim should be phrased exactly
   that way and no wider.
9. Look for prior art on cost-regularized Kyle–Back with strictly convex costs
   (Çetin's entropic/penalty line, arXiv:2311.12743) — if uniqueness for all T is
   already known in some entropic special case, Conjecture A gains support and this
   note gains a citation (checked 2026-08-02: no global uniqueness claim found beyond
   structural classes, but a deeper pass is warranted).
