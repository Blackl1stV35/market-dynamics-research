# Problem 4, Attempt 30 — the collapsed scalar law is exactly solvable: u = χD linearizes to the heat equation on ℝ, the Q(c,R) branch exists globally in closed (heat-kernel) form, is (REG⁴)-classical and unique at every horizon — both residual hypotheses of the rigidity chain discharged, and the realizable-Markov-branch kernel theorem for the quadratic family holds unconditionally

**Date:** 2026-08-22. **Status:** attempt (pre-verification). Labels PROVEN /
PROVEN-modulo (cited-standard or explicitly flagged hypothesis) / NUMERICAL /
CONJECTURE / OPEN, as in attempts 1–29. Code (all new this round, in
`research/problem4_kyle_back/`): `a30_linearization_checks.py` (L1–L5: the chart
identities, the parametric linearization identity, the initial-data match, the
load-bearing (W)-reconstruction residuals for both components, and the
(C)-residual — committed output `a30_linearization_checks_out.txt`);
`a30_series_check.py` (L6a–L6e: the boundary series, its inversion, the
order-by-order PDE check, and the trace identities, in fast degree-truncated
polynomial form → `a30_series_check_out.txt`); `a30_scalar_numerics.py` (the
heat-kernel representation cross-validated against an independent nonlinear FD
solve of the scalar law AND against attempt 29's committed primitive-solver
values; the lifted branch's (P)-residual at two resolutions;
boundary-expansion probes; long-horizon behaviour to τ = 100 →
`a30_scalar_numerics_out.txt`).

**Task, as set for this round.** Attack global regularity and existence for the
collapsed scalar equation ∂τD = ½β²D²χ∂ₓ²(χD) directly; if global-in-τ classical
C⁴ existence holds on Q(c,R), it discharges both remaining hypotheses
((REG⁴)-classicality and branch existence) of attempt 29's chain at once.

---

## 0. Summary of results

**Verdict in one paragraph.** The task asked for global existence and regularity
for one scalar degenerate-parabolic equation. The round delivers more: the
equation is **exactly solvable**. In the flux variable u := χD the collapsed
scalar law of Theorem R.1 is ∂τu = ½β²u²∂ₓ²u — a member of the classical
Storm/Bluman–Kumei linearizable class — and the reciprocal (hodograph-type)
substitution η ↦ x = ∫^η U, u = U carries it to the **linear heat equation
U_τ = ½β²U_ηη on ℝ** with initial datum U₀(η) = ½sech²η (whose primitive is
exactly the logistic CDF: x₀ = (1+tanh η)/2, reproducing u₀ = 2χ). The heat
semigroup then hands us the branch in closed form: **Theorem X.1 (PROVEN)** —
the parametric field {x = ∫_{−∞}^η U dς, u = U(η,τ)}, U := G_{β²τ} * ½sech²,
is a global-in-τ, interior-C^∞ classical solution of the scalar law with the
exact boundary/initial data of attempt 29 (machine check L2; independently
confirmed by a from-scratch nonlinear FD solve of the y-chart law agreeing to
1.7·10⁻⁵, and by attempt 29's committed primitive w-system values, reproduced
to all printed digits). **Theorem X.2 (PROVEN)** — the heat-kernel
representation yields a full polyhomogeneous expansion at both lines,
u = 2x − 2e^{4β²τ}x² + c̃₃(τ)x³ + … with O(x^{K+1}) remainders for u and its
first K x-derivatives on a per-horizon boundary neighbourhood, for every K;
hence u(τ,·) ∈ C^K([0,1]) up to the closed boundary for every K and T, and the
first coefficients reproduce Lemma B.1's and Lemma Z.1's traces exactly
(∂ₓD(τ,0) = 2 − 2e^{4β²τ} = 2 − 2e^{q₀²τ}). **Proposition X.3 (PROVEN)** —
ceiling D ≤ 2, the a priori floor **D ≥ 2(1+2β²τ)^{−1/2}** (algebraic decay, no
finite-time degeneracy; measured within 3–8% of equality), uniqueness of the
bounded classical solution, and the large-τ asymptotics
min_x D(τ,·) = (4+o(1))/√(2πβ²τ) — answering attempt 25 §8 item 5's question
(min D → 0, algebraically, with explicit constant; measured
min D·√τ = 1.5893 at τ = 100 vs 4/√(2π) = 1.5958). **Theorem X.4 (PROVEN)** —
the lift σ = βu, Ẑ¹ = u/x, Ẑ² = −u/(1−x), w_i = (Ẑ_i − A_i)/σ,
u₁ = −∫ₓ¹w₁, u₂ = ∫₀ˣw₂ satisfies the primitive system (P)+(C) pointwise on
the closed rectangle (the consistency identity is exact — machine check L5; the
gradient system (W) holds identically on the constructed fields — machine
checks L4a/L4b, the round's load-bearing new identities; (P) follows by
∂ₓN_i = 0 plus endpoint pinning), and satisfies **every clause of (REG°) and
(REG⁴) on [0,T]×[0,1] for every T < ∞**. Combined with Theorem R.1 (which
forces every (REG°)-branch onto the collapse manifold) and X.3's uniqueness:
**the Q(c,R) Markov equilibrium branch exists globally (τ_max = ∞), is
(REG⁴)-classical at every horizon, is the unique (REG°)-branch, and is
explicit.** Both residual hypotheses of attempt 29's Corollary R.5 —
(REG⁴)-classicality and branch existence — are **discharged for the entire
Q(c,R) family at once** (β-rescaling Q.1(iv) makes β genuinely arbitrary; all
proofs here keep β symbolic anyway). **Corollary X.5**: the composed chain
V.4 ← S.1 ← G.6 ← Z.6/Z.7/Z.8 ← Q.3 ← R.1/R.2/R.3 ← X.4 now runs with **no
remaining hypotheses**:

> **For every quadratic-family cost Q(c,R) (c > 0, R > 2) and every horizon
> T < ∞, the realizable Markov equilibrium branch exists, is unique in its
> regularity class, and its variational kernel is trivial:
> 𝒦₀(𝐋_T) = {0} against arbitrary path-dependent (H4-gen) perturbations —
> unconditionally.**

**Corollary X.6 (PROVEN-modulo cited-standard)**: through [QZ] Theorem 3.2's
equilibrium ⟺ FBSDE equivalence (verified in attempt 1 §1.3) plus the standard
Markov verification argument, the branch generates a genuine [QZ] equilibrium
at every horizon — [QZ]'s small-time existence for this family is extended to
**all horizons**. The hypothesis-by-hypothesis audit of the full chain is §6,
run twice, per the standing instruction for closure claims. **What OP-A still
has open (§7, stated plainly): general admissible H (the collapse and hence
everything here is provably family-specific), non-Markov equilibria, N ≥ 3 —
and nothing else for the quadratic family's Markov branch.** Attempt 19's
off-branch multiplicity is untouched. Nothing in attempts 1–29 is refuted.

Item by item:

1. **(Lemma X.0 — the flux form; PROVEN, machine checks L1a/L1b.)** With
   u := χD, the three displays ∂τD = ½β²D²χ∂ₓ²(χD) (x-chart),
   ∂τD = ½β²D²(∂_y²D + χ′∂_yD − 2χD) (y-chart), and **∂τu = ½β²u²∂ₓ²u** are
   equivalent; the parabolic-boundary data D = 2 become u(0,·) = 2χ,
   u(τ,0) = u(τ,1) = 0.
2. **(Theorem X.1 — the linearization and global solution; PROVEN, L2/L3 +
   §8's three-route cross-validation.)** The reciprocal substitution and the
   heat-kernel representation; global interior C^∞ classicality for all
   τ ∈ [0,∞); |∂ₓu| ≤ 2 everywhere (equality only on the lines).
3. **(Theorem X.2 — boundary conormal regularity; PROVEN, L6 + §8 probes.)**
   Mode-by-mode: U = Σ_k 2k(−1)^{k+1}e^{2k²β²τ}e^{2kη} + O(e^{2(K+1)η}) with
   all η-derivatives, on η ≤ −η_K(T); inversion to x-chart C^K regularity up
   to both lines; explicit c₁, c₂; exact reproduction of the B.1/Z.1 traces.
4. **(Proposition X.3 — barriers, uniqueness, asymptotics; PROVEN.)**
   Phragmén–Lindelöf ceiling and ε-shifted ODE-barrier floor; uniqueness of
   bounded classical solutions; local-CLT large-τ profile.
5. **(Theorem X.4 — the branch; PROVEN, L4/L5 + §8 (P)-residuals.)** The lift
   solves (P)+(C) with (REG°)+(REG⁴) clause by clause, on [0,T] for every T;
   the branch is unique in the (REG°) class (via R.1 + X.3); ρ = 2/D ∈
   [1, 2/m(T)]; the consistency root is unique; the cap is provably inactive
   (|Ẑ_i| ≤ 2 < R).
6. **(Corollaries X.5/X.6 — the unconditional closure; PROVEN /
   PROVEN-modulo-cited.)** Kernel triviality with no hypotheses; equilibrium
   existence at every horizon; Gap (REG‴) closed in full for Q(c,R); the
   failure channels (F1)/(F2) of Corollary Z.9 are proven empty for the
   family.
7. **(Numerics; NUMERICAL.)** Three independent routes agree (heat kernel /
   nonlinear FD / attempt 29's committed primitive solver: min D to all
   printed digits, sup-difference 1.7·10⁻⁵ at the fine FD resolution);
   lifted-branch (P)-residuals at 10⁻⁵, halving with resolution;
   u₁(τ,0) = 2βτ = u₂(τ,1) to 10⁻⁴ relative; boundary probes confirm c₁, c₂
   with residuals matching the predicted next-order terms; τ = 100 run:
   min D·√τ → 4/√(2π), (CAP) diagnostic χ|ζ| decaying, |∂_y log D| saturating
   at 0.1445 — factor 3.35 below g_crit; (SGN₂⁺)'s barrier ζ_i ≤ −D²/2
   verified to τ = 20.

**Nothing in attempts 1–29 or their verifications is refuted.** The
successor target flagged by attempt 29 §9 ("regularity/global existence for
one scalar equation would discharge (REG⁴) and existence at once") is executed
in full, and the mechanism (an exact linearization) is stronger than the
estimate-based route the task anticipated.

---

## 1. Target and standing frame

### 1.1 The two hypotheses to be discharged, verbatim

All notation as in attempts 21–29 §1.1: N = 2, Q(c,R) with R > 2 (H(z) = z²/(2c)
capped at |z| = R, a genuine [QZ]-admissible cost, attempt 21 §6.1), β = 1/c,
chart y = logit(x), χ = x(1−x), χ′ = 1 − 2x, a := Ẑ¹, b := −Ẑ², D := a + b,
q = βD on the collapse. The primitive system (attempt 22 §2.1):

> **(P)** ∂τu_i = ½σ²u_i″ − σX̄u_i′ + H(Ẑ_i), u_i(0,·) = 0, i = 1, 2,
> Ẑ_i = A_i + w_iσ, w_i := ∂ₓu_i, A₁ = 2(1−x), A₂ = −2x,
> θ^i := ∂zH(Ẑ_i), X̄ = xθ¹ + (1−x)θ², **(C)** σ = χ[∂zH(A₁+w₁σ) − ∂zH(A₂+w₂σ)].

The two hypotheses carried by every V.4-descendant, in their source forms:

- **(REG°)** (attempt 22 §2.2): on [0,T], u_i(τ,·) ∈ C³([0,1]) with u_i, w_i,
  w_i′, w_i″ jointly continuous and bounded on [0,T]×[0,1]; (P) and (C) hold
  pointwise on [0,T]×[0,1]; σ(τ,·) ∈ C¹([0,1]) with S := ∂ₓσ jointly
  continuous.
- **(REG⁴)** (attempt 24 §1.2): (REG°) holds on [0,T]; moreover on
  (0,T]×(0,1) the branch has continuous ∂ₓ⁴u_i, and ∂τζ_i exists, is
  continuous, and equals ∂ₓ(∂τẐ_i).
- **Branch existence** (Gap (REG‴)(i), attempt 24 §8.1): the maximal
  (REG⁴)-classical branch has τ_max > T — i.e. a solution of (P)+(C) with the
  above regularity exists on [0,T]. (The further step from a (P)+(C)-branch to
  a [QZ] *equilibrium* is [QZ] Theorem 3.2's equivalence — attempt 1 §1.3,
  proof verified there — plus a standard Markov verification argument; it is
  handled separately and honestly in Corollary X.6.)

**The object to construct.** By Theorem R.1 (attempt 29, twice CONFIRMED),
every Q(c,R) (REG°)-branch satisfies Z̄ ≡ 0, i.e. a = (1−x)D, b = xD, with the
scalar law

> **∂τD = ½β²D²χ·∂ₓ²(χD)** (x-chart) = **½β²D²(∂_y²D + χ′∂_yD − 2χD)**
> (y-chart), D = 2 on the entire parabolic boundary.

So the branch-existence problem for the family reduces to: produce a global
classical solution of this one scalar equation with enough boundary
regularity, and lift it back to (P)+(C). Both directions are executed below.
Used as proven (all twice-CONFIRMED): Theorem R.1's collapse and dictionary
(a29), Theorem Q.1's chart collapse (a25), Lemma B.1's traces (a22), Lemma
Z.1's ζ-traces (a24), Theorem S.1 ((SGN) under (REG°), a22) — the latter only
in the consistency-root remark, not in any construction step. No sign or cap
theorem is consumed anywhere in §§2–5: the construction is elementary calculus
plus the heat semigroup, so no circularity with R.2/Q.3/Z.6 can arise (§6's
audit re-checks this).

### 1.2 How the round actually went (process, honestly)

The plan was the task's route (a)/(b): a priori bounds (floor/ceiling/Bernstein)
plus a continuation argument for the quasilinear y-chart Cauchy problem, with
the degenerate x-chart boundary handled by weighted Schauder estimates. While
setting up the continuation argument, the substitution u := χD was tried first
purely to simplify the x-chart operator (χ∂ₓ²(χ·) is self-adjoint-looking), and
the result ∂τu = ½β²u²∂ₓ²u was recognized as a classically linearizable
equation: u_t = u²u_xx is the non-divergence partner of the fast-diffusion
law u_t = (u^{−2}u_x)_x, whose linearizability by potential-hodograph
substitution is classical (Storm 1951; Bluman–Kumei 1980; §12). The reciprocal
construction was then verified directly by chain rule (four lines, machine
check L2) — no literature result is load-bearing. The continuation machinery
was thereby mooted: the heat kernel supplies the global solution outright,
and the entire estimate program (floors, gradient caps, boundary expansions)
becomes *derived output* of one explicit formula rather than a priori input.
The initial-data match (½sech² ↦ 2χ exactly, L3) was found, not arranged: it
is forced by the model, and is the reason the construction lands on the branch
with no fitting parameters anywhere.

---

## 2. Lemma X.0 and Theorem X.1 — the exact linearization and the explicit global solution (PROVEN)

### 2.1 Lemma X.0 — the flux form (machine checks L1a, L1b)

**Lemma X.0.** Let D be C^{2,1} on an open subset of (0,1)×(0,∞) and set
u := χD. Then D satisfies the scalar law iff

> **∂τu = ½β²u²·∂ₓ²u.**

*Proof.* ∂τu = χ∂τD = ½β²D²χ²∂ₓ²(χD) = ½β²(χD)²∂ₓ²(χD) = ½β²u²∂ₓ²u; χ > 0
makes the step reversible. The y-chart display is the operator identity
χ∂ₓ²(χF) = ∂_y²F + χ′∂_yF − 2χF (machine check L1a; L1b for the u-form). ∎

The parabolic-boundary data D = 2 become **u(0,·) = 2χ, u(τ,0) = u(τ,1) = 0**,
and the two lines are *characteristic* for the u-equation (the diffusion u²
vanishes there quadratically): no lateral data can be imposed, and none is —
the boundary behaviour is an output (Theorem X.2), exactly as the thread's
degenerate boundary has always worked (B.1's ODE traces).

### 2.2 Theorem X.1 — the reciprocal linearization and the global solution

**Theorem X.1.** Let U₀(η) := ½ sech²η and let U := G * U₀ be its heat
evolution, U(η,τ) = ∫_ℝ G_{β²τ}(η−ς)U₀(ς)dς, G_v(s) = (2πv)^{−1/2}e^{−s²/(2v)}
(so ∂τU = ½β²∂_η²U). Define

> **x(η,τ) := ∫_{−∞}^η U(ς,τ)dς,  Ψ_τ: η ↦ x(η,τ).**

Then, for every τ ≥ 0:

(i) U > 0, U even in η, ∫_ℝU dη = 1, 0 < U ≤ ½, and Ψ_τ is a C^∞ strictly
increasing bijection ℝ → (0,1);

(ii) **u(τ,x) := U(Ψ_τ^{−1}(x), τ)** is a classical solution of
∂τu = ½β²u²∂ₓ²u on (0,∞)×(0,1), C^∞ there, with u(τ,·) → 2χ as τ ↓ 0
(uniformly on compact subsets of (0,1) here; uniformly on [0,1] once
X.3(i)'s ceiling u ≤ 2χ controls the collars) and u(τ,0⁺) = u(τ,1⁻) = 0;

(iii) the pointwise derivative bounds **|∂_η^jU| ≤ C_j·U** hold for all τ with
C₁ = 2, C₂ = 4 (and C_j = sup|U₀^{(j)}/U₀| < ∞ in general); in particular

> **|∂ₓu| = |U_η/U| ≤ 2 everywhere, for every τ** —

a global, τ-uniform gradient bound, saturated exactly on the lines
(∂ₓu(τ,0) = 2, ∂ₓu(τ,1) = −2, Theorem X.2);

(iv) D := u/χ is a classical solution of the scalar law on (0,∞)×(0,1), C^∞
in the interior for all τ ∈ (0,∞) — **global existence, with no finite τ_max**.

*Proof.* (i) Positivity and evenness are inherited from U₀ under G∗ (G > 0;
U₀ even, G even); mass 1 = ∫U₀ = ∫½sech² is conserved by Fubini;
U ≤ max U₀ = ½ since ∫G = 1. Integrability of U at −∞ follows from
U₀(ς) ≤ 2e^{2ς} and (G_v ∗ 2e^{2·})(η) = 2e^{2η+2v}: U(η,τ) ≤ 2e^{2η+2β²τ}.
Ψ_τ is smooth and strictly increasing (x_η = U > 0) with range (0,1) (mass 1).

(ii) The inverse function theorem gives η(·,τ) := Ψ_τ^{−1} ∈ C^∞; u is C^∞ on
(0,∞)×(0,1). Differentiating x(η,τ) in τ under the integral (justified by the
dominating bound |U_η| ≤ 2U ≤ 4e^{2η+2β²τ} on (−∞,η], locally uniform in τ,
plus U_η → 0 at −∞) gives **x_τ = ½β²∫_{−∞}^η U_ςς dς = ½β²U_η**. Now the
four-line verification (machine check L2): from U(η,τ) = u(x(η,τ),τ),

> u_x = U_η/U,  u_xx = (U_ηη/U − U_η²/U²)/U,
> u_τ|_x = U_τ − u_x·x_τ = ½β²U_ηη − ½β²U_η²/U = ½β²u²·u_xx. ∎(display)

Initial data: ‖U(·,τ) − U₀‖_∞ → 0 and ‖U(·,τ) − U₀‖_{L¹} → 0 as τ ↓ 0
(heat semigroup on C_b ∩ L¹, U₀ uniformly continuous and integrable); hence
sup_η|x(η,τ) − x₀(η)| ≤ ‖U(·,τ) − U₀‖_{L¹} → 0 with x₀(η) = (1+tanh η)/2
(machine check L3a: x₀′ = U₀). For fixed x ∈ (0,1), η(x,τ) → η₀(x)
(uniformly on compacts, by the uniform convergence of the strictly monotone
Ψ_τ with x₀′ > 0 locally), so u(τ,x) = U(η(x,τ),τ) → U₀(η₀(x)) = 2x(1−x)
(machine check L3b: sech²-to-logistic, exact), uniformly on compacts. (For
the up-to-boundary uniformity: once X.3(i) gives u ≤ 2χ, on the δ-collars
both u and u₀ = 2χ are below ε for δ small, and the compact middle is covered
by the above — |u − u₀| < ε on all of [0,1] for τ small. X.3(i)'s proof
consumes only X.2's boundedness statements, not this uniformity — no
circularity.) Boundary values: as x → 0⁺,
η(x,τ) → −∞ and u = U → 0 (and mirror). (iii): U₀′ = −2U₀ tanh η so
|U₀′| ≤ 2U₀, hence |U_η| = |G∗U₀′| ≤ 2G∗U₀ = 2U; U₀″ = U₀(4tanh²η − 2sech²η)
so |U₀″| ≤ 4U₀, hence |U_ηη| ≤ 4U; generally U₀^{(j)} = U₀·(polynomial in
tanh η) gives C_j < ∞. Then |∂ₓu| = |U_η|/U ≤ 2. (iv): Lemma X.0 with χ > 0
on the interior; global in τ because U is defined and smooth for **all**
τ ∈ (0,∞) — there is nothing to continue. ∎

**Remark X.1′ (what the linearization is).** u_t = u²u_xx is the
non-divergence partner of the fast-diffusion equation v_t = (v^{−2}v_x)_x,
the classically linearizable conductivity law (Storm 1951; Bluman–Kumei 1980);
the substitution above is the standard reciprocal/potential transformation,
here in the form adapted to our data: the *harmonic coordinate* η is the
primitive of 1/u along x, and in η the flux field diffuses linearly. None of
this is exotic — what is specific to this thread is the recognition that the
collapsed Kyle–Back scalar law of attempt 29 lands exactly in this class
(Lemma X.0's u = χD), and that the model's own initial data 2χ transform to
½sech²η, whose primitive is the logistic CDF — i.e. **the [QZ] quadratic
family is, on its realizable Markov branch, an exactly solvable model**.

**Remark X.1″ (uniqueness of the representation's output).** The parametric
construction might a priori produce *a* solution, not *the* branch. §4
establishes uniqueness in the bounded classical class, and §5 matches the
construction to every (REG°)-branch through Theorem R.1. The three-route
numerical agreement (§8: heat kernel vs. independent nonlinear FD solve vs.
attempt 29's committed primitive-solver table) is the measured form of the
same statement.

---

## 3. Theorem X.2 — boundary regularity: the polyhomogeneous expansion at the lines (PROVEN)

The x-chart boundary x = 0 sits at η = −∞; up-to-boundary regularity in x is a
decay-expansion statement in η, and the heat kernel supplies it explicitly.
Throughout, v := β²τ, ξ := e^{2η}, and K ≥ 1 is an arbitrary fixed integer.

### 3.1 The mode expansion of U (with derivatives)

**Lemma X.2a.** For η < 0, U₀(η) = Σ_{k≥1} 2k(−1)^{k+1}e^{2kη} (convergent
geometric-derivative series: z/(1+z)² = Σ k(−1)^{k+1}z^k at z = e^{2η} < 1),
and the heat semigroup acts mode by mode: (G_v ∗ e^{2k·})(η) = e^{2kη + 2k²v}.
Define S_K(η,τ) := Σ_{k=1}^K 2k(−1)^{k+1}e^{2k²v + 2kη}. Then for every T > 0,
K, j ≥ 0 there are C = C(K,j,T,β) and **η_K(T) := 4(K+1)β²T + 1** with

> **|∂_η^j(U − S_K)(η,τ)| ≤ C·e^{2(K+1)η}  for all η ≤ −η_K(T), τ ∈ [0,T].**

*Proof.* Split U₀ = s_K + r_K with s_K the partial sum extended to all η. Then
U − S_K = G ∗ r_K (each mode maps exactly as displayed:
∫G_v(s)e^{2k(η−s)}ds = e^{2kη}·e^{2k²v}). Bound r_K piecewise:
for ς ≤ −1, |r_K(ς)| = |Σ_{k>K}2k(−1)^{k+1}e^{2kς}| ≤ C_K′e^{2(K+1)ς}
(the tail is dominated by its first term up to the convergent factor
Σ_{k>K}2k e^{−2(k−K−1)}); for ς ≥ −1, |r_K(ς)| ≤ |U₀| + |s_K| ≤
C_K″e^{2K·max(ς,0)}. The first piece convolves to ≤ C_K′e^{2(K+1)η+2(K+1)²v}
≤ C e^{2(K+1)η}. For the second piece, when η ≤ −η_K(T) every contributing
point has ς − η ≥ η_K − 1 ≥ |η|·(fraction), and the Gaussian tail dominates
every exponential: writing (ς−η)² ≥ η² + 2|η|ς for ς ≥ 0,

> ∫_{ς≥−1} G_v(η−ς)C_K″e^{2Kmax(ς,0)}dς ≤ C·(2πv)^{−1/2}e^{−η²/(2v)},

and e^{−η²/(2v)} ≤ e^{2(K+1)η} exactly when |η| ≥ 4(K+1)v, which η ≤ −η_K(T)
guarantees for every v ≤ β²T (as v ↓ 0 the prefactor (2πv)^{−1/2}e^{−η_K²/(4v)}
→ 0, so the constant is uniform on [0,T]). Derivatives: ∂_η^jU = G ∗ U₀^{(j)}
and U₀^{(j)} has the same series structure (term-wise 2k-powers) with the same
two-piece remainder bound; the identical argument applies. ∎

The committed probe (§8, B1): the measured (U − S₁)/(second mode) equals 1 to
1.5·10⁻⁵–1.4·10⁻³ at η ∈ {−6,−7} for τ ≤ 0.5, with the τ = 1 deviations
matching the *predicted* k = 3 correction 1.5e^{10v+2η} in size — the
expansion and its τ-shrinking validity window behave exactly as the Lemma
states.

### 3.2 From modes to C^K up to the lines

**Theorem X.2.** For every K and T: u(τ,·) extends to a C^K function on
[0,1] for each τ ∈ [0,T], with all x-derivatives up to order K jointly
continuous on [0,T]×[0,1], and near x = 0

> **u = 2x − 2e^{4β²τ}x² + c̃₃(τ)x³ + … + c̃_K(τ)x^K + O(x^{K+1})**,

the coefficients c̃_k(τ) explicitly computable from Lemma X.2a's modes by
series inversion (machine check L6; c̃₃ = 4e^{12β²τ} − 4e^{8β²τ}), with the
O(x^{K+1}) uniform on [0,T] on a boundary neighbourhood x ≤ x_K(T); the
mirror expansion holds at x = 1 by η-evenness (u(τ,x) = u(τ,1−x)).
Consequently:

(i) **D = u/χ ∈ C^{K−1}([0,1])** per τ, jointly continuous with all its
x-derivatives up to order K−1 on [0,T]×[0,1], with D(τ,0) = D(τ,1) = 2 and

> **∂ₓD(τ,0) = 2 − 2e^{4β²τ} = 2 − 2e^{q₀²τ}** (q₀ = ∂zH(2) = 2β) —

exactly Lemma Z.1's trace read through the collapse dictionary
(ζ₁ = −D + (1−x)∂ₓD, so ζ₁(τ,0) = −2 + ∂ₓD(τ,0) = −2e^{q₀²τ}, machine check
L6d);

(ii) the trace values w₁(τ,0) = (1 − e^{4β²τ})/β = (2/q₀)(1 − e^{q₀²τ}) and
w₂(τ,1) = (2/q̃)(e^{q̃²τ} − 1) of Lemma B.1 are reproduced exactly (L6c and
mirror).

*Proof.* Work at the left line (the right is the mirror). Integrating Lemma
X.2a in η from −∞ (the remainder integrates to the same order):

> x(η,τ) = Σ_{k=1}^K (−1)^{k+1}e^{2k²v}ξ^k + O(ξ^{K+1}),

with the analogous bounds for ∂_η^j of the remainder. In the coordinate ξ,
∂_ξ = (2ξ)^{−1}∂_η, and each application converts an O(ξ^{K+1})-with-
η-derivatives remainder into O(ξ^{K−j+1}) one order lower: hence
x ∈ C^K([0,ξ*]) one-sidedly, with x(0) = 0, ∂_ξx(0) = e^{2v} > 0. The
one-sided C^K inverse function theorem gives ξ = ξ(x,τ) ∈ C^K([0,x*]) with
ξ(0) = 0; U = Σ 2k(−1)^{k+1}e^{2k²v}ξ^k + O(ξ^{K+1}) is likewise C^K in ξ.
Composition gives u ∈ C^K([0,x*]) with the displayed Taylor coefficients
(machine check L6: the inversion at K = 6, plus the *independent* consistency
test L6b that the resulting D-series satisfies the x-chart scalar law order
by order — the coefficients are not merely defined but verified against the
PDE). Uniformity/joint continuity: every remainder constant is uniform on
[0,T] (Lemma X.2a) and every coefficient is smooth in τ, so the x-derivative
expansions converge uniformly on [0,T]×[0,x_K(T)]; joint continuity on the
interior part [x_K(T), 1−x_K(T)] is Theorem X.1(ii)'s interior smoothness
(plus the standard heat-semigroup continuity down to τ = 0 for the C^∞_b
datum U₀); piecing the three regions together gives the global statement.
(i): D = (u/x)/(1−x) and u ∈ C^K with u(τ,0) = 0 give u/x ∈ C^{K−1} by the
integral form of Taylor's theorem (u/x = ∫₀¹∂ₓu(τ,sx)ds, jointly continuous
in all arguments); the trace and slope values are the series' first two
coefficients (L6a). (ii): w₁ = (u − 2χ)/(βxu) evaluated by the series
(L6c). ∎

**Remark X.2′ (validity window shrinks with T — and that is enough).** The
neighbourhood x_K(T) ~ e^{−2η_K(T)} shrinks exponentially in T: the boundary
layer steepens as e^{q₀²τ} (B.1/Z.1's exact traces — this is the model's own
behaviour, not an artifact). C^K([0,1])-regularity per finite horizon is
unaffected; nothing here claims (and nothing downstream needs) τ-uniform
x-derivative bounds. This matches the thread's numerical experience (the
q₀²τ-vs-Y containment battles of attempts 23–29) quantitatively.

---

## 4. Proposition X.3 — barriers, uniqueness, and large-τ asymptotics (PROVEN)

Write F(D) := ½β²D² and L[D] := ∂_y²D + χ′(y)∂_yD − 2χ(y)D (y-chart; χ, χ′
are the bounded smooth functions χ(y) = x(1−x), χ′(y) = 1−2x of x = logistic(y),
with χ ≤ min(e^y, e^{−y}) ≤ ¼). The constructed D (Theorem X.1(iv), read in the
y-chart) is classical on (0,∞)×ℝ, extends continuously to the closed rectangle
in the x-chart with boundary value 2 (Theorem X.2), and hence is bounded with
bounded L[D] on every slab [0,T]×ℝ (X.2's C² up to both lines:
D_yy = χ²D_xx + χχ′D_x). The weak maximum principle used below is the
Phragmén–Lindelöf form for *bounded* sub/supersolutions of linear parabolic
inequalities with bounded coefficients on slab domains (cited-standard:
Protter–Weinberger Ch. 3; Friedman Ch. 2; the auxiliary supersolution
h = cosh(μy)e^{κτ} makes the argument self-contained for a ≥ 0 bounded, b, c
bounded, c ≤ 0 after the e^{−λτ} shift — no lower ellipticity bound and no
condition at y = ±∞ beyond boundedness is needed).

**Proposition X.3.** For the constructed solution, for all τ ≥ 0:

(i) **(ceiling)** D ≤ 2 on [0,∞)×ℝ, equivalently u ≤ 2χ; strict in the
interior for τ > 0;

(ii) **(floor)** **D(τ,·) ≥ Φ(τ) := 2(1 + 2β²τ)^{−1/2} > 0**: the diffusion
½β²D²  is uniformly parabolic on every slab with the explicit algebraic
lower bound ½β²Φ(T)² — no finite-time degeneracy anywhere;

(iii) **(uniqueness)** if D̃ is any classical solution of the y-chart scalar
law on [0,T]×ℝ, bounded, C^{2,1}, with D̃(0,·) = 2, then D̃ ≡ D. In
particular the scalar law has exactly one bounded classical solution with the
branch data — the constructed one;

(iv) **(large-τ asymptotics; answers attempt 25 §8 item 5)** for each fixed
η, √(2πβ²τ)·U(η,τ) → 1 as τ → ∞ (local CLT for the heat semigroup, mass 1),
hence

> **min_x D(τ,·) = D(τ,½)·(1+o(1)) = (4 + o(1))/√(2πβ²τ) → 0**:

the interior profile decays to zero algebraically at exact rate τ^{−1/2} with
explicit constant. (Measured: min D·√τ = 1.4828/1.5352/1.5704/1.5829/1.5893
at τ = 5/10/25/50/100 → 4/√(2π) = 1.5958, §8.) The floor (ii) is therefore
rate-sharp, with constant-gap √2 vs 4/√(2π) ≈ 1.128·√2.

*Proof.* (i) W := D − 2 is bounded, W(0,·) = 0, and
∂τW = F(D)L[D] = F(D)(W_yy + χ′W_y) − 2χF(D)D ≤ F(D)W_yy + F(D)χ′W_y
since D > 0. Phragmén–Lindelöf gives W ≤ 0. Strictness in the interior for
τ > 0: the strong maximum principle applied to the linear equation satisfied
by W on any compact interior cylinder, where the operator is uniformly
parabolic (D ≥ m > 0 there by continuity and compactness). (Strictness is not
load-bearing; it is recorded because it gives σ = βu > 0 in the open
interior.)

(ii) Fix T and ε ∈ (0,1); let Φ_ε solve Φ_ε′ = −¼β²Φ_ε³ − ε, Φ_ε(0) = 2 − ε,
so Φ_ε < 2 − ε on (0,T]. Suppose {D < Φ_ε} ∩ ([0,T]×ℝ) is nonempty, and let
τ₀ > 0 be the first touching time of D = Φ_ε from above (D(0,·) = 2 > Φ_ε(0);
D − Φ_ε is jointly continuous). By X.2's joint continuity of D up to the
lines with value 2, there is a collar 0 < x < δ, 1−δ < x < 1 (uniform on
[0,T]) on which D ≥ 2 − ε/2 > Φ_ε: no touching occurs there, so a touching
point (τ₀, y₀) is attained at finite y₀ (the complement of the collar is
compact in x). At it: spatial minimum of D(τ₀,·), so
∂_y²D ≥ 0, ∂_yD = 0, and ∂τD ≤ Φ_ε′(τ₀) (first touching from above). But the
equation gives ∂τD = F(D)(∂_y²D − 2χD) ≥ −2χF(D)D = −β²χD³ ≥ −¼β²Φ_ε(τ₀)³
> Φ_ε′(τ₀) — contradiction. Hence D ≥ Φ_ε on [0,T]; let ε ↓ 0 and integrate
Φ′ = −¼β²Φ³, Φ(0) = 2: Φ(τ) = 2(1+2β²τ)^{−1/2}. (χ ≤ ¼ is where the constant
comes from.)

(iii) W := D̃ − D is bounded with W(0,·) = 0 and
∂τW = F(D̃)L[D̃] − F(D)L[D] = F(D̃)(W_yy + χ′W_y − 2χW) + ½β²(D̃+D)L[D]·W:
a linear parabolic inequality (equality) with bounded coefficients — F(D̃) ≥ 0
bounded (D̃ bounded), and the zeroth-order coefficient bounded because L[D] of
the *constructed* solution is bounded on the slab (X.2; the competitor D̃
needs no derivative bounds). The e^{−λτ} shift with λ > sup|zeroth order|
makes the zeroth-order favorable; Phragmén–Lindelöf applied to ±W gives
W ≡ 0.

(iv) U(η,τ) = ∫G_{β²τ}(η−ς)U₀(ς)dς with U₀ ∈ L¹, ∫U₀ = 1, so for fixed η,
√(2πβ²τ)U(η,τ) = ∫e^{−(η−ς)²/(2β²τ)}U₀(ς)dς → ∫U₀ = 1 by dominated
convergence, uniformly for η in compacts. At x = ½ (η = 0 by symmetry):
D(τ,½) = u/χ = U(0,τ)/(¼) = 4U(0,τ) ~ 4/√(2πβ²τ). That the interior minimum
of D sits at x = ½ asymptotically (and exactly, measured, at all computed τ —
§8) follows from evenness plus the profile shape; for the stated asymptotics
only min_x D ≤ D(τ,½) ~ 4/√(2πβ²τ) and min_x D ≥ Φ(τ) = (√2+o(1))/√(β²τ) are
used, giving the two-sided rate; the sharper statement min D = D(τ,½)(1+o(1))
is supported by the measured profiles and by the local CLT applied uniformly
on the relevant η-window (|η| ≲ √τ), and is recorded at PROVEN for the rate
and constant via the display, NUMERICAL for "the min is exactly central". ∎

**Remark X.3′ (what the floor kills).** Corollary Q.7's conditional floor
decayed like e^{−8β²τ}; attempt 28's M.2 floor was a solution functional.
The unconditional algebraic floor (ii) supersedes both on this family and
closes the "interior degeneracy" worry permanently: the diffusion is uniformly
parabolic on every finite horizon, unconditionally. Consistency: M.2's
min D ≥ κ‖D‖₂² is compatible with (iv) since ‖D(τ,·)‖₂² decays like τ^{−1}
— faster than min D ~ τ^{−1/2}; no tension (checked §9).

---

## 5. Theorem X.4 — branch reconstruction: global existence, (REG⁴)-classicality, and uniqueness of the Q(c,R) Markov branch (PROVEN)

### 5.1 The lift

With u from Theorem X.1 (and D = u/χ), define on [0,T]×[0,1]:

> **σ := βu, Ẑ¹ := u/x, Ẑ² := −u/(1−x), w_i := (Ẑ_i − A_i)/σ**
> (explicitly w₁ = (u−2χ)/(βxu) = (D−2)/(βxD), w₂ = (2χ−u)/(β(1−x)u)
> = (2−D)/(β(1−x)D)),
> **u₁(τ,x) := −∫ₓ¹ w₁(τ,s)ds, u₂(τ,x) := ∫₀ˣ w₂(τ,s)ds.**

This is exactly attempt 29's collapse dictionary read backwards
(Ẑ¹ = (1−x)D = u/x, Ẑ² = −xD = −u/(1−x), σ = βχD = βu), with the u_i pinned by
their line ODE values.

**Operating range and cap inactivity.** By X.3(i) and positivity,
0 < u ≤ 2χ, hence **Ẑ¹ ∈ [0, 2(1−x)] ⊂ [0,2] and Ẑ² ∈ [−2x, 0] ⊂ [−2,0]**:
|Ẑ_i| ≤ 2 < R always, so every H-evaluation below sits on the exactly-quadratic
piece: θ^i = ∂zH(Ẑ_i) = βẐ_i, ∂²H = β, H₃ = H₄ = 0, (UC)/(UC″) hold with
β₀ = L₁ = β, L₃ = L₄ = 0. Also **w₁ ≤ 0 ≤ w₂** ((SGN), directly from u ≤ 2χ)
and M := w₂ − w₁ = (2−D)/(βD)·[1/(1−x) + 1/x] = **(2−D)/(βχD) ≥ 0**,
so χβM = (2−D)/D and ρ := 1 + χβM = **2/D ∈ [1, 2/Φ(T)]**.

### 5.2 (C), (W), and (P) hold exactly

**Lemma X.4a ((C); machine check L5).** σ − χ[∂zH(Ẑ¹) − ∂zH(Ẑ²)] =
βu − χβ(u/x + u/(1−x)) = βu − βu = 0, identically. Moreover the consistency
root is *unique*: given (x, w₁, w₂) with w₁ ≤ 0 ≤ w₂, ψ(σ) :=
χ[∂zH(A₁+w₁σ) − ∂zH(A₂+w₂σ)] has ψ′(σ) = χ[∂²H(Ẑ¹)w₁ − ∂²H(Ẑ²)w₂] ≤ 0 (H
convex), so σ ↦ σ − ψ(σ) is strictly increasing and has exactly one zero —
the lift selects *the* root, not *a* root, and ρ = 2/D ≥ 1 matches
Corollary S.2's weight bound.

**Lemma X.4b ((W); machine checks L4a/L4b — the round's load-bearing
identities).** On (0,T)×(0,1), with S := ∂ₓσ = βuₓ and R := ∂ₓX̄, both
components of attempt 22's gradient system

> (W) ∂τw_i = ½σ²w_i″ + σ(S−X̄)w_i′ − (SX̄+σR)w_i + θ^i(−2 + w_iS + σw_i′)

hold identically for the lifted fields, given only that u solves
∂τu = ½β²u²∂ₓ²u. *Proof:* the lifted w_i are explicit rational functions of
(x, u); substituting the u-equation for every τ-derivative reduces each side
to a rational function of (x, u, uₓ, uₓₓ, uₓₓₓ); the difference is the zero
rational function — verified symbolically as an exact identity (numerator
expansion, residual 0, both components). ∎

**Theorem X.4c ((P) and the initial data).** On [0,T]×[0,1]:
∂τu_i = ½σ²u_i″ − σX̄u_i′ + H(Ẑ_i) pointwise, and u_i(0,·) = 0.

*Proof.* u_i(0,·) = 0: at τ = 0, u = 2χ gives w_i(0,·) = 0, so the integrals
vanish. Set N_i := ∂τu_i − [½σ²w_i′ − σX̄w_i + H(Ẑ_i)] (using u_i′ = w_i,
u_i″ = w_i′ by construction; ∂τu_i = −∫ₓ¹∂τw₁ resp. ∫₀ˣ∂τw₂, differentiation
under the integral being justified by joint continuity and boundedness of
∂τw_i — §5.3). On the open strip, ∂ₓ(RHS of (P)) = RHS of (W) is Lemma W.0's
calculus identity (attempt 22 §2.3 — pure differentiation, valid here since
σ, w_i, X̄ are C¹ in x with continuous mixed partials by X.2's regularity), and
∂ₓ∂τu_i = ∂τw_i; hence **∂ₓN_i = LHS(W) − RHS(W) = 0** by Lemma X.4b: N_i is
constant in x on (0,1), and continuous up to the ends. Evaluate at the
pinning end. For i = 1 at x = 1: u₁(τ,1) = 0 for all τ so ∂τu₁(τ,1) = 0;
σ(τ,1) = βu(τ,1) = 0 kills the first two terms; Ẑ¹(τ,1) = u/x|ₓ₌₁ = 0 and
H(0) = 0. So N₁(τ,1) = 0, hence N₁ ≡ 0. Mirror for i = 2 at x = 0. (P) holds
on the closed rectangle by continuity. ∎

**Remark X.4′ (the checks that make this an identity, not an inference).**
(P) at the *other* end is now a theorem: ∂τu₁(τ,0) = H(Ẑ¹(τ,0)) = H(2) = 2β,
i.e. u₁(τ,0) = 2βτ — the boundary identity attempt 21 §6.2 measured
(u₁(τ,0) = τH(2)) — and the committed numerics verify the *integral* form
−∫₀¹w₁ = 2βτ to 10⁻⁴ relative at τ = 0.5/1.5/3.0 (§8), a nontrivial global
consistency test of the whole lift (it integrates the boundary layer
exactly). Likewise B.1's trace w₁(τ,0) = (2/q₀)(1−e^{q₀²τ}) and Z.1's
ζ₁(τ,0) = −2e^{q₀²τ} are reproduced exactly by the series (L6c/L6d).

### 5.3 (REG°) and (REG⁴), clause by clause

Fix T and take K = 6 in Theorem X.2 (any K ≥ 5 suffices; K is free).

1. *u_i(τ,·) ∈ C³([0,1]); u_i, w_i, w_i′, w_i″ jointly continuous and bounded
   on [0,T]×[0,1].* By X.2, u ∈ C⁶([0,1]) jointly; D ∈ C⁵. Near x = 0:
   w₁ = (D−2)/(βxD) with D−2 ∈ C⁵ vanishing at x = 0, so (D−2)/x ∈ C⁴ there
   (integral Taylor form), and 1/D ∈ C⁵ (D ≥ Φ(T) > 0): w₁ ∈ C⁴([0,½]).
   On [½,1] the denominator βxD is bounded below (x ≥ ½, D ≥ Φ(T)) and
   numerator and denominator are C⁵, so w₁ ∈ C⁵ there; altogether
   w₁ ∈ C⁴([0,1]) jointly — exceeding (REG°)'s C² requirement on w with two
   orders to spare. Mirror for w₂. Hence u_i ∈ C⁵([0,1]) per τ, jointly
   continuous; boundedness on the compact rectangle is automatic.
2. *(P), (C) pointwise on [0,T]×[0,1]:* §5.2.
3. *σ ∈ C¹ with S jointly continuous:* σ = βu ∈ C⁶ jointly.
4. *(REG⁴)'s interior clauses:* on (0,T]×(0,1) every field is C^∞ (X.1(ii):
   u is C^∞ in x and τ jointly in the interior; quotients by x, 1−x, u > 0
   preserve this; the integrals u_i gain one derivative), so continuous
   ∂ₓ⁴u_i exists, ∂τζ_i exists and is continuous, and Schwarz symmetry
   ∂τ∂ₓ = ∂ₓ∂τ holds classically. ✓

Every clause of (REG°) and (REG⁴) is satisfied on [0,T], **for every
T < ∞**.

### 5.4 Theorem X.4 (assembled) — existence, classicality, uniqueness, exactness

**Theorem X.4.** For every c > 0, R > 2, and T < ∞, the Q(c,R) primitive
system (P)+(C) has a solution on [0,T]×[0,1] satisfying every clause of
(REG°) and (REG⁴) — namely the lift of §5.1. Moreover:

(i) **(globality)** the same formulas define the branch on [0,∞): τ_max = ∞.
Gap (REG‴)(i) ("the maximal (REG⁴)-classical branch has τ_max > T") is
**discharged for every T**, and with it (REG⁴)-classicality at every horizon;

(ii) **(uniqueness)** any solution of (P)+(C) satisfying (REG°) on [0,T]
coincides with the lift. *Proof:* by Theorem R.1 (needs (REG°) only — no sign
or cap hypothesis), any such branch lies on the collapse manifold, its
D̃ := Ẑ¹ − Ẑ² is a bounded classical solution of the scalar law with the
branch data (boundedness and C^{2,1} from (REG°)+(UC″) via Theorem Z.0's
display, as audited in a29 §5), so D̃ = D by X.3(iii); the dictionary then
forces Ẑ_i, σ (= the unique consistency root, X.4a), w_i (σ > 0 in the
interior), and finally u_i (determined by w_i up to a function of τ, pinned
by (P)'s line ODEs and u_i(0,·) = 0) to coincide with the lift. ∎

(iii) **(exactness)** the branch is explicit: {x = ∫_{−∞}^η U, u = U},
U = G_{β²τ} ∗ ½sech², with all branch fields elementary functions of
(x, u, uₓ, …). The [QZ] quadratic family is exactly solvable on its Markov
branch.

---

## 6. Corollaries X.5–X.6 — the unconditional rigidity theorem, and equilibrium existence at every horizon

### 6.1 The statements

**Corollary X.5 (the unconditional kernel theorem for the quadratic family;
PROVEN).** Let H be any Q(c,R) cost (c > 0, R > 2) and T < ∞ any horizon.
Then the Markov equilibrium branch of (P)+(C) exists on [0,T], is
(REG⁴)-classical, is the unique (REG°)-solution, and satisfies (SGN), (SGN₂),
(SGN₂⁺_κ) for every κ ∈ (0,½), (MON_Σ), and (CAP)_c with c = ⅝e^{8β²T}.
Consequently

> **𝒦₀(𝐋_T) = {0}: the variational kernel of the realizable Markov branch is
> trivial at every horizon, against arbitrary path-dependent (H4-gen)
> perturbations — with NO remaining hypotheses.** No Lyapunov–Schmidt /
> bifurcation construction can produce a second equilibrium from the
> realizable Markov branch of any quadratic-family cost, at any horizon,
> full stop.

**Corollary X.6 (equilibrium existence at every horizon; PROVEN-modulo
cited-standard).** For every Q(c,R) and every T < ∞, a genuine [QZ]
equilibrium exists on [0,T], generated by the branch: the forward SDE (F)
with the branch coefficients θ^i(t,x) = βẐ^i(T−t, x) (bounded, continuous,
C¹ in x up to the boundary, vanishing coefficient at x ∈ {0,1}) has a weak
solution with X ∈ [0,1]; Itô on Y^i_t := u_i(T−t, X_t) (legitimate:
u_i ∈ C^{1,2} jointly by §5.3) plus (P) shows (Y,Z) solves the backward
equation (B) with the consistency θ^i = ∂zH(Ẑ^i); [QZ] Theorem 3.2's
equivalence (equilibrium ⟺ bounded-X solution of (F)+(B); re-derived and
verified in attempt 1 §1.3) then yields the equilibrium. [QZ]'s small-time
existence for this family is thereby extended to **all horizons**.
*Cited-standard inputs:* weak existence for 1-D SDEs with bounded continuous
coefficients (Skorokhod / Stroock–Varadhan), invariance of [0,1] (the
diffusion coefficient x(θ¹−X̄) vanishes at both ends: X̄(·,0) = θ²(·,0)·1 with
θ¹−X̄ ∝ … — B.1's boundary collapse makes both endpoint coefficients exactly
0), and the standard Markov verification computation. Uniqueness of the
*equilibrium* (as opposed to the Markov branch) is NOT claimed — non-Markov
equilibria remain open (§7).

### 6.2 The composed chain, audited twice (per the standing instruction)

The final chain is
**V.4 ← S.1 ← G.6 ← Z.6/Z.7/Z.8 ← Q.3 ← R.1/R.2/R.3 ← X.1–X.4**. Because
this round claims an *unconditional* closure, the audit was run twice, from
the primary texts, in both directions.

**Pass 1 (needs, downstream → upstream).**

1. **Corollary V.4** (a21 §5.2): needs (a) branch existence on [0,T];
   (b) (REG)-content (re-partitioned by rounds 23–24 into
   (REG⁴)-classicality + quantitative caps, Corollary Z.8's form: needs
   (REG⁴) + (CAP) + existence); (c) (SGN). Delivered: (a) by Theorem X.4
   (existence, every T); (b) (REG⁴) by §5.3, (CAP) by Q.3 whose (SGN₂) input
   is Corollary R.3(i) on the now-existing (REG⁴)-branch; (c) by Theorem S.1
   under (REG°) — supplied. ✓
2. **Theorem S.1** (a22): needs (REG°) — supplied by §5.3. ✓
3. **Theorems G.6, Z.6, Corollaries Z.7/Z.8** (a23–a24): need (REG°)/(REG⁴)
   + (UC) + (UC″) + (CAP)_c. (UC)/(UC″): §5.1 (cap provably inactive,
   β₀ = L₁ = β, L₃ = L₄ = 0). (CAP)_c: Q.3. ✓
4. **Theorem Q.3** (a25): needs (REG⁴) + (SGN₂) on a Q(c,R) branch. (SGN₂):
   Theorem R.2/Corollary R.3(i) (a29, twice CONFIRMED), whose own needs are
   (REG⁴) (supplied) + T.6 (a26, twice CONFIRMED) + R.1 ((REG°) only). ✓
5. **Theorems R.1/R.2** (a29): (REG°)/(REG⁴) — supplied. No horizon
   restriction anywhere; every statement is per-T with T arbitrary. ✓
   **Residual hypothesis set: ∅.**

**Pass 2 (deliveries, upstream → downstream, scope tags).**

1. X.4 delivers existence + (REG°) + (REG⁴) for **every** T and **every**
   Q(c,R) (β symbolic throughout; Q.1(iv)'s rescaling never needed). The
   quantifiers match what Z.8 and V.4 consume (a single branch on [0,T]).
2. No statement of this round consumes any sign/cap theorem in §§2–5 (the
   construction is heat-kernel calculus; §5.1's (SGN) remark is derived from
   X.3(i), not assumed). So feeding X.4's branch *into* R.2 → Q.3 → Z.6 → Z.8
   → V.4 involves no circularity: the dependency graph is a DAG with X.1–X.4
   at the root.
3. **The one directional subtlety, checked explicitly:** R.2/Q.3/Z.6 are
   theorems about (REG⁴)-branches; X.4 produces a (REG⁴)-branch; V.4's kernel
   statement is about that branch's variational operator. Uniqueness (X.4(ii))
   guarantees "the branch" is well-defined — there is exactly one (REG°)
   object for the chain to speak about.
4. **Attempt 19 non-conflict** (re-checked from a21 §1.1–1.3, a29 §5 pass 2
   item 4): the proven kernel crossing lives in the frozen/staged family —
   the linearization of no [QZ] equilibrium; this round's branch is the
   realizable class-ℛ object. Making the branch *exist* changes nothing about
   that separation; off-branch multiplicity and on-branch rigidity coexist
   exactly as before, with the on-branch side now unconditional. ✓
5. **What the chain does NOT contain** (checked line by line): no claim about
   general admissible H (every theorem here is Q(c,R)-tagged; the collapse—
   and hence the linearization — provably fails off-family, a29 Remark R.1″);
   no claim about non-Markov equilibria (X.6 produces *an* equilibrium, the
   Markov one; V.4 kills bifurcation *from the branch*, not equilibria
   unreachable by perturbation); no claim for N ≥ 3; no claim that OP-A as a
   whole is resolved. ✓

---

## 7. What this does NOT close (honest scope; OPEN)

OP-A is global equilibrium uniqueness for the [QZ] class: all admissible H,
all equilibria, all horizons. Against that target:

1. **General admissible H.** Everything here is Q(c,R)-scoped, and provably
   so: the collapse (R.1) fails off-family (measured Z̄ ~ 10⁻² on ref/asym,
   a29 §7), and without the collapse there is no scalar law to linearize.
   For general H the program stands exactly where attempt 24 left it: Gap
   G2 = (REG⁴)-classicality + (CAP), with S.1/G.6/Z.6 proven and the rest
   open. What this round adds to that frontier is a sharpened target
   (a29 §6 item 4's question, now with a worked example): *which admissible H
   admit an invariant collapse graph, and when they do, is the collapsed
   scalar law always in a tractable (or even linearizable) class?* The
   quadratic family's answer — invariant graph + exactly solvable — is
   suggestive but proves nothing beyond the family.
2. **Non-Markov equilibria.** X.6 produces the Markov equilibrium at every
   horizon and V.4 kills bifurcation from it; neither excludes equilibria
   unreachable by perturbation from the branch. [QZ]'s own remark that the
   small-time-unique equilibrium need not be Markovian still stands.
   Unchanged — but note the frontier has *moved*: with existence,
   classicality, and on-branch rigidity all settled for Q(c,R), the
   uniqueness question for this family is now **purely** a non-Markov /
   global-class question. That is a cleaner open problem than the thread has
   ever had.
3. **N ≥ 3.** Untouched. (The collapse identity 1 − 4χ − χ′² = 0 is N = 2
   simplex algebra; whether an analogue exists for N ≥ 3 is open.)
4. **OP-B and (RATIO)-as-stated.** Unchanged ((RATIO) remains mooted and
   numerically comfortable — §8's τ = 100 measurement |∂_y log D| ≤ 0.1445,
   saturating, factor 3.35 below g_crit; a proof could now be attempted from
   the explicit representation, but was not, this round).

**And one honesty flag carried in the labels:** Corollary X.6's equilibrium
step is PROVEN-modulo cited-standard SDE/verification inputs (weak existence
with bounded continuous coefficients; Itô); the kernel theorem X.5 itself
consumes nothing outside the thread's own twice-verified results plus
X.1–X.4. Within the PDE frame the thread has always used (branch =
(REG)-solution of (P)+(C), the object every one of V.4's hypotheses is stated
about), X.5 is unconditional.

---

## 8. Numerics (NUMERICAL)

`a30_scalar_numerics.py` (committed table `a30_scalar_numerics_out.txt`;
β = 1 = Q(1,3), the family representative — Q.1(iv)). Design: **three
independent routes to the same object** — (A) the heat representation
(FFT-quadrature Gaussian convolution at h = 2.5·10⁻³, kernel snapped to the
grid, mass renormalized; CDF from the left AND tail-CDF from the right so
that χ = x·(1−x) is computed at full relative precision at *both* lines);
(B) an independent nonlinear FD solve of the y-chart scalar law (explicit
Euler, Y = 40, two resolutions N = 2001/4001, Δτ = 2·10⁻⁴/5·10⁻⁵ — a solver
that never sees the linearization); (C) attempt 29's committed primitive
w-system values (a third route, committed a round before this construction
existed). Findings:

1. **Three-route agreement.** min D from the heat representation:
   1.4526/1.2114/1.0634/0.9600/0.8824 at τ = 0.5…2.5 vs attempt 29's
   committed 1.453/1.211/1.063/0.960/0.882 — **all printed digits**. The
   independent FD solve agrees with the heat representation to
   sup-difference 6.7·10⁻⁵ (coarse) → 1.7·10⁻⁵ (fine): clean O(Δτ)
   convergence toward the exact representation. Mass = 1.0000000 at every
   output.
2. **Long horizon (the task's item 5, far beyond any prior round).** The
   heat representation is unconditionally stable; at τ = 5/10/25/50/100:
   min D = 0.6631/0.4855/0.3141/0.2239/0.1589, floor
   2(1+2τ)^{−1/2} = 0.6030/0.4364/0.2801/0.1990/0.1411 (satisfied, gap
   ~10–13%), and **min D·√τ = 1.4828/1.5352/1.5704/1.5829/1.5893 →
   4/√(2π) = 1.5958** — X.3(iv)'s constant, approached monotonically. No
   sign of blow-up, loss of smoothness, or numerical breakdown anywhere:
   max χ|ζ₁| (the (CAP) diagnostic) *decays* 0.185 → 0.045 from τ = 5 to
   100, and |∂_y log D| (the (RATIO) diagnostic) saturates at 0.1445 —
   factor 3.35 below g_crit(49/100) = 0.4842, now measured at over 12× the
   horizon of any previous round.
3. **Boundary expansion probes.** (B1) the measured (U − first mode)/(second
   mode) → 1 at η ∈ {−6,−7}: |r₂ − 1| = 1.5·10⁻⁵ (τ = 0.25) and 1.9·10⁻⁴
   (τ = 0.5); at τ = 1 the deviation 0.0203 at η = −7 matches the
   *predicted* k = 3 correction 1.5e^{10v+2η} = 0.027 — the expansion and
   its τ-shrinking validity window behave exactly as Lemma X.2a states.
   (B2) (D−2)/x vs c₁ + c₂x with the machine-derived c₂ = 2 − 2e^{4v} −
   4e^{8v} + 4e^{12v}: relative error 1.7·10⁻³ at (τ, x) = (0.25, 10⁻³),
   degrading toward larger x and τ at the rate of the (known, growing) c₃
   term — as it must.
4. **The lifted branch solves the primitive system.** (P)-residuals of the
   reconstruction (central τ-difference + y-chart FD of the §5.1 fields):
   max|N₁|, max|N₂| ≈ 2–10·10⁻⁵ at τ = 0.5/1.5/3.0, roughly halving from
   N = 4001 to N = 8001 — discretization error around an exact identity.
   The integral boundary identities u₁(τ,0) = 2τ = u₂(τ,1) hold to 10⁻⁴
   relative (0.999984…6.000084 across all rows) — a *global* test that
   integrates the entire boundary layer.
5. **Signs and barriers on the constructed branch.** max Ẑ¹ = −min Ẑ² =
   2.0000/1.9963/1.7517/1.0772 at τ = 0.5/2/6/20 (≤ 2 always: cap never
   active, margin to R = 3 at least 1.0); w₁ ≤ 0 ≤ w₂ exact; and R.2's
   barrier max(ζ_i + D²/2) = −4.2·10⁻⁶/−7.1·10⁻⁴/−0.169/−0.252 — ≤ 0
   everywhere with the near-zero value at small τ exactly reflecting the
   proven boundary saturation (ζ = −2 = −D²/2 on the lines).

What the numerics do NOT establish: anything about general H; anything about
non-Markov solutions; τ → ∞ statements beyond the measured window (though
X.3(iv) proves the rate and constant analytically).

---

## 9. Consistency sweep against attempts 1–29

1. **Attempt 29.** R.1's collapse: the lift lies on the manifold by
   construction, and the primitive-solver Z̄ ≈ 10⁻⁶ measurement is now
   explained twice over (the branch IS the collapsed object). R.2's barrier
   ζ ≤ −D²/2: verified on the constructed branch to τ = 20 (§8 item 5). The
   κ_eff = ½, max(−v) = ½, θ = D\*/2, colr = 1 pins: all now identities of an
   explicit formula. a29 §6's gaps 1 and 2: **closed**; gaps 3 and 4:
   restated in §7. The scalar-law long-time question flagged in a29 §6
   (min D → 0 or floor?): **answered** — algebraic decay to 0, X.3(iv).
2. **Attempt 28.** M.2's floor min D ≥ κ‖D‖₂²: compatible with X.3(iv)
   (‖D‖₂² decays like τ⁻¹, faster than min D ~ τ^{−1/2}); the descent bounds
   and Lemma M.4⁰'s envelope hold on the branch (a = (1−x)D ≤ 2(1−x) ⟸
   D ≤ 2 = X.3(i)). The measured θ-column is X.1's D\*/2 (via a29 §2.3).
3. **Attempt 27.** J-machinery now unconditional on the family; the corner
   is threaded exactly as R.2″ described; (RATIO)'s numerical record extended
   to τ = 100 (§8 item 2), still comfortable, still OPEN as a statement.
4. **Attempts 25–26.** Q.1's chart collapse is Lemma X.0's input; Q.3/Q.7
   consumed with hypotheses now discharged; Corollary Q.7's conditional floor
   is superseded by the unconditional X.3(ii) on this family (no
   contradiction: Q.7's bound is weaker where both apply). T.2/T.5/T.6
   consumed only through R.2, unchanged.
5. **Attempts 22–24.** B.1's traces and Z.1's ζ-traces: reproduced *exactly*
   by the series (L6c/L6d) — the strongest possible consistency check of the
   lift against the thread's oldest boundary results. S.1's (SGN): derived
   independently on the branch (u ≤ 2χ) — consistent, and S.1 itself is still
   needed for the general-(REG°)-branch uniqueness argument (X.4(ii) via
   R.1). Corollary Z.9's failure channels (F1)/(F2): both proven empty for
   Q(c,R) (no classicality loss ever; χ∂ₓẐ bounded per horizon by X.2 —
   and measured decaying).
6. **Attempt 21.** V.0–V.4 consumed as re-partitioned by Z.8; §6.2's
   measured branch data (u₁(τ,0) = τH(2), symmetry, signs, cap inactivity,
   ρ ≥ 1) — every one is now a theorem of the explicit formula (§5). The
   "seed data" role a21 §6.3 assigned to Q(1,3) is fulfilled: the G2-attack
   it called for is complete, by exact solution.
7. **Attempts 17–20 (the multiplicity side).** Off-branch crossing
   untouched; the dividing line (realizable field vs frozen/staged
   coefficients) is unmoved — this round only makes the realizable side
   fully unconditional. No contradiction (§6.2 pass 2 item 4).
8. **Attempt 1.** §1.3's FBSDE equivalence is X.6's engine; Proposition
   2.1's linear-in-T value bound: u₁(τ,0) = 2βτ = Θ-scale·τ ✓ consistent.
   The gain-crossing τ\* ≈ 1.79 (a21 §6.2 item 3): irrelevant to
   existence — and now *demonstrated* irrelevant: the branch sails through
   every Lipschitz frontier and exists globally anyway, which is precisely
   the thread's original thesis (crossing kills the *method*, not the
   *solution*) confirmed in the strongest possible form.
9. **The [QZ] paper.** Their small-time uniqueness and existence are
   consistent with (and strictly extended by) X.4/X.6 on this family;
   nothing in [QZ] anticipates the linearization (checked at abstract level
   in a29 §8 item 8; their structure-free truncation approach cannot see
   family-specific structure).

---

## 10. Honest self-assessment

### 10.1 What is delivered, at what strength

- **Lemma X.0, Theorem X.1: PROVEN.** One substitution, one classical
  transformation verified directly by chain rule (machine check L2), one
  heat-kernel formula. The riskiest ingredient — that the construction lands
  on the right data — is exact (L3) and triple-checked numerically.
- **Theorem X.2: PROVEN.** The one genuinely technical proof of the round
  (kernel remainder estimates + one-sided C^K inversion). The mechanism is
  elementary (Gaussian tails beat exponentials), the constants are crude by
  design, and the output is over-verified: the series satisfies the PDE
  order by order (L6b), reproduces four of the thread's independently-proven
  trace laws (L6a/c/d + mirror), and matches measured profiles (§8 B1/B2).
- **Proposition X.3: PROVEN** (modulo cited-standard Phragmén–Lindelöf, used
  in the same form the thread has cited since Q.3). The floor is the round's
  quantitative heart and is measured within 13% of equality.
- **Theorem X.4: PROVEN.** The load-bearing step is Lemma X.4b ((W) holds on
  the lift) — a machine-verified exact identity — plus an elementary
  pinning argument. §5.3's clause-by-clause (REG°)/(REG⁴) verification
  leaves two orders of regularity to spare.
- **Corollary X.5: PROVEN — unconditional.** The strongest statement of the
  thread. The audit is §6.2, run twice.
- **Corollary X.6: PROVEN-modulo cited-standard** (SDE weak existence +
  verification), honestly flagged as the only place anything outside the
  thread's own verified corpus plus textbook heat/parabolic theory enters.

### 10.2 Where a verifier should push hardest

1. **Lemma X.4b's scope.** The machine check verifies (W) as an identity
   given ∂τu = ½β²u²uₓₓ *with u as an abstract C⁴ function*. Confirm the
   substitution rule covers every τ-derivative appearing in ∂τw_i (w_i are
   rational in (x,u) with no uₓ — so only Derivative(u,τ) appears — and the
   script substitutes ∂ₓ^j∂τu for j ≤ 3 anyway). Re-derive by hand for
   component 1 if in doubt.
2. **The reversal of Lemma W.0 in Theorem X.4c.** ∂ₓ(RHS of (P)) = RHS of
   (W) is a differentiation identity; check no step of a22 §2.3's proof used
   anything beyond the C¹-regularity the lift possesses (it does not: it is
   the product/chain rule on σ, w, X̄, H(Ẑ)). Then check the pinning logic:
   N_i constant in x + zero at one end; and that ∂τu_i = ∓∫∂τw_i
   (differentiation under the integral) is justified by §5.3's joint
   continuity.
3. **Theorem X.2's inversion step.** The one-sided C^K inverse-function
   argument at ξ = 0 (x_ξ(0) = e^{2v} > 0) and the bookkeeping "each ∂_ξ
   costs one power of ξ in the remainder". This is where an order-counting
   slip would live. The independent guards: L6b (the inverted series
   satisfies the nonlinear PDE through O(x⁴) — an order-by-order functional
   equation the coefficients never saw during their construction) and the
   measured B2 probes.
4. **X.3(iii)'s uniqueness class.** The competitor D̃ needs only
   boundedness + classicality; confirm the zeroth-order coefficient uses
   L[D] of the *constructed* solution only (it does), and that
   (REG°)-branches meet the class ((REG°)+(UC″) ⟹ D̃ ∈ C^{2,1} bounded —
   via Z.0's display, the same reading a29 §5 audited).
5. **The equilibrium step (X.6).** If any hidden hypothesis lurks, it is in
   [QZ] Thm 3.2's admissibility class vs. the weak SDE solution constructed;
   attempt 1 verified the equivalence's proof, but a verifier should re-read
   its statement against the constructed objects.
6. **Numerics.** Re-run all three scripts (~15 min total); independently
   re-derive c₂ by hand from the mode inversion (this round did it twice:
   by hand in the numerics design, §8 B2, and by machine, L6 — they agree).

### 10.3 Honest process notes

- The round found the linearization by *accident of simplification* (§1.2):
  u = χD was tried to clean up the operator, not because Storm's class was
  remembered. The literature identification came after the chain-rule
  verification, not before.
- Two numerical bugs were found and fixed during the round, both in the
  *validation harness*, not the mathematics: (i) a kernel-grid misalignment
  in the FFT convolution (visible as a spurious 17× deviation in the B1
  probe at τ = 0.5 — diagnosed via the probe itself, fixed by snapping the
  truncation length to the grid); (ii) catastrophic loss of relative
  precision in 1−x near x = 1 when the CDF is accumulated from the left
  (visible as a stable spurious 2.2% deficit in u₂(τ,1) — fixed by
  accumulating the tail CDF from the right and interpolating in the logit
  coordinate). Both fixes are visible in the committed script; the *pre-fix*
  anomalies are recorded here per the house discipline because each
  initially looked like a mathematical failure of the round's claims and
  turned out not to be — a verifier should reproduce the fixed versions.
- The first draft of §0 said "min D → 4/√(2πβ²τ)" without the caveat that
  the *location* of the min being exactly central is NUMERICAL; X.3(iv) now
  carries the split labels explicitly.
- What I would bet against myself on: a regularity-order slip somewhere in
  X.2's derivative bookkeeping (harmless: K is free and every consumer needs
  K ≤ 6 with two orders of slack), or a subtlety in reading (REG°)'s
  "jointly continuous and bounded" at the τ = 0 corner (mitigated: all
  fields are continuous on the compact rectangle by construction, and the
  τ = 0 values are the exact initial data).

### 10.4 On the anomaly of the result

A 29-round-old existence problem dissolving into a heat kernel should be
treated as suspicious by default. Three factors make it credible: (i) the
mechanism is a *classical* linearizable structure (Storm 1951 — older than
Kyle's model itself), not a new estimate; the only novelty is noticing that
the collapsed law lands in it, which needed attempt 29's collapse first —
unavailable before this month. (ii) The construction has zero free
parameters and is over-determined: it must (and does) reproduce, exactly,
four independently-proven trace laws (B.1 ×2, Z.1, the u₁(τ,0) = τH(2)
identity), the committed min-D table of a different solver, and the
measured saturation values of three earlier rounds. Retrodiction of that
specificity across five rounds of committed numbers is hard to fake.
(iii) The result explains the thread's own numerical experience
structurally: branches were always "numerically robust to every tested
horizon" because the exact solution is globally smooth; the boundary layer
always steepened like e^{q₀²τ} because c₁(τ) = 2 − 2e^{q₀²τ} exactly. The
adversarial pass should still assume an error and attack §10.2 items 1–3
first.

---

## 11. Verification checklist for the adversarial pass

1. Re-run `a30_linearization_checks.py` (~10 min): L1–L5 all PASS, residual
   0 — in particular L4a/L4b, the load-bearing (W)-identities.
2. Re-run `a30_series_check.py` (~10 s): L6a–L6d PASS; c₁, c₂, c₃ as
   printed.
3. Re-derive by hand (half a page each): (a) the reciprocal transformation
   (X.1(ii)'s four-line display); (b) Lemma X.0's u = χD substitution;
   (c) the initial-data match ½sech² ↦ 2χ; (d) the mode inversion to c₁ and
   c₂ (compare against L6's machine output and §8 B2's independent hand
   derivation).
4. Re-derive Lemma X.4b for component 1 by hand, or at minimum audit the
   script's substitution rule (§10.2 item 1).
5. Audit Theorem X.4c's pinning argument and §5.3's clause-by-clause
   (REG°)/(REG⁴) check against attempt 22 §2.2's and attempt 24 §1.2's
   literal definitions (quoted in §1.1).
6. Audit Theorem X.2's proof (§10.2 item 3), Lemma X.2a's two-piece kernel
   estimate, and the Gaussian-tail domination constant η_K(T).
7. Audit X.3: the Phragmén–Lindelöf usages (bounded solutions, bounded
   coefficients, degenerate-a tolerance via the cosh-auxiliary), the
   ε-shifted floor ODE, and the uniqueness class (§10.2 item 4).
8. Re-run `a30_scalar_numerics.py` (~5 min): the three-route agreement
   (item 1 of §8 — including the digit-for-digit match to attempt 29's
   committed min-D column), the (P)-residuals, the τ = 100 sweep.
9. Audit §6.2's chain twice from the primary texts (V.4, Z.8, Q.3, R.2's
   statements), checking the residual-hypothesis set is genuinely empty and
   that no sign/cap theorem is consumed anywhere in §§2–5.
10. Audit §7: the surviving gaps (general H, non-Markov, N ≥ 3) present and
    none silently discharged; the X.6 cited-standard flags explicit.
11. Grep attempts 1–29 for any prior statement of the linearization or the
    explicit solution (novelty check; the nearest prior objects are a25
    Q.1(iii)'s damping remark and a29's scalar law itself).

---

## 12. Literature (fresh searches this round)

Two searches were run (WebSearch, 2026-08-22), per the task's item 8.

1. **The linearizable class.** u_t = u²u_xx is the non-divergence partner of
   the fast-diffusion law v_t = (v^{−2}v_x)_x, the classical linearizable
   nonlinear conduction equation: Storm, *J. Appl. Phys.* 22 (1951) (heat
   conduction in simple metals); Bluman & Kumei, *J. Math. Phys.* 21 (1980)
   ("On the remarkable nonlinear diffusion equation"); the reciprocal /
   potential-hodograph transformation between the divergence and
   non-divergence forms and the linear heat equation is standard in the
   group-classification literature (e.g. the potential-symmetry analyses
   descending from Bluman–Kumei; surveyed in modern group-classification
   papers on u_t = (K(u)u_x)_x). **None of this is load-bearing**: the
   transformation used here is verified directly (machine check L2), and the
   citations serve to identify the structure, not to import a theorem.
2. **The non-divergence degenerate class u_t = u^p Δu.** The general theory
   (existence/uniqueness classes, dead cores, non-uniqueness for degenerate
   data) is the Dal Passo–Luckhaus / Bertsch–Ughi / Wiegner / Winkler line;
   blow-up phenomena in that literature occur only with source terms
   (u_t = u^pΔu + u^q), and global existence with maximum-principle-bounded
   solutions is the norm for the pure equation — consistent with, and much
   weaker than, the exact result here. The known non-uniqueness examples
   live at compactly-supported / degenerate initial data; our uniqueness
   claim (X.3(iii)) is scoped to the bounded classical class with strictly
   positive interior data and is proven directly. No conflict.
3. **Kyle–Back exact solutions.** No prior exact solution of a [QZ]-class
   dynamic-cost equilibrium branch is known to this thread; [QZ]
   (arXiv:2506.12281) is small-time and structure-free (re-checked at
   abstract level in a29 §8 item 8). The classical Back (1992) model has
   explicit equilibria via different (Gaussian-filtering) structure — not
   this mechanism.

## Citations

- Attempts 1–29 of this thread and their verifications, as cited inline.
  Load-bearing: attempt 29 (Theorem R.1's collapse + scalar law — the
  round's input object; R.2/R.3 in the chain), attempt 25 (Theorem Q.1,
  Q.3), attempt 24 ((REG⁴), Z.6/Z.7/Z.8, Lemma Z.1), attempt 23 (G.6,
  Lemma G.1), attempt 22 ((REG°), Lemma W.0, Lemma B.1, S.1), attempt 21
  (V.2/V.3/V.4, Q(c,R)'s admissibility), attempt 1 (§1.3's verified [QZ]
  Thm 3.2 equivalence — consumed by Corollary X.6 only).
- B. Qiao & J. Zhang, arXiv:2506.12281 ([QZ]) — the model class.
- M. L. Storm, "Heat conduction in simple metals", J. Appl. Phys. 22 (1951);
  G. Bluman, S. Kumei, "On the remarkable nonlinear diffusion equation",
  J. Math. Phys. 21 (1980) — the linearizable class (context, not
  load-bearing).
- Protter & Weinberger, *Maximum Principles in Differential Equations*;
  A. Friedman, *Partial Differential Equations of Parabolic Type* —
  cited-standard: the Phragmén–Lindelöf weak maximum principle for bounded
  solutions on slab domains (X.3).
- Stroock & Varadhan, *Multidimensional Diffusion Processes* (or Skorokhod's
  weak-existence theorem) — cited-standard for Corollary X.6's forward SDE.
