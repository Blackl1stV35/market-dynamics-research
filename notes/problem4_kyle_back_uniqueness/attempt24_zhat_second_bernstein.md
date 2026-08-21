# Problem 4, Attempt 24 — the Ẑ-chart: (REG″)'s second-derivative half becomes a *gradient* bound for a bounded-state diagonal system, and a second Bernstein estimate closes it modulo a single chart-gradient cap

**Date:** 2026-08-21. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–23. Code (all new this round, in `research/problem4_kyle_back/`):
`a24_zhat_system.py` (A2 the affine dictionary for S and R; A3 first-order closure of the
Ẑ-system; A4 degree/σ-pairing/denominator structure of B_i → `a24_zhat_system_out.txt`);
`a24_zeta_evolution.py` (E1 on-shell closed forms of B₁, B₂, residuals 0; E2/E2b the
ζ-evolution structure: χ^(d−1)-divisibility of all deg-≥2 coefficients, ρ²-denominators,
H₃-only off-diagonal transport, the x = 0 corner collapse to the boundary ODE →
`a24_zeta_evolution_out.txt`); `a24_mc_guard.py` (G1 identity guard for the note's hand
decomposition of C0_i against the machine total derivative; G2 the coefficient bounds; G3
the assembled max-point inequality — all PASS at c = 0.5 and c = 2, 2·10⁴ draws × 2
models → `a24_mc_guard_out.txt`); `a24_zeta_numerics.py` (the ζ-diagnostics along both
benchmark branches on attempt 23's boundary-layer-resolving logit grids →
`a24_zeta_numerics_out.txt`).

**Task, as set for this round.** Attempt 23 (twice CONFIRMED) proved Theorem G.6 — the a
priori exponential first-derivative bound — and left Gap (REG″) (its §7.1): (i) classical
continuation, plus (ii) the intrinsic second-derivative bound
`sup_[0,T] ‖σ∂ₓ²u(τ,·)‖_∞ < ∞` (= the field integrand û ∈ L^∞ that attempt 21's
Proposition V.3 consumes). Its §7.2 flagged the structural lead this round executes:
S and R are algebraic in (x, w, σw′), so the once-more-differentiated system closes in
the same jet; the named risk was a Riccati term (quadratic-in-second-derivatives with
O(1) coefficients) unless "a cap analogous to Mσ < 2 exists at the v-level".

---

## 0. Summary of results

**Verdict in one paragraph.** The right variables for the second-derivative problem are
not (w, σw′) but the *operating points themselves*: the pair **Ẑ = (Ẑ¹, Ẑ²)**, which
Lemma G.1(ii) confines to the compact square [−2, 2]², and its space derivative
**ζ_i := ∂ₓẐ_i**. Three exact structural facts, all machine-checked, reshape the problem.
(1) **Theorem Z.0:** (Ẑ¹, Ẑ²) satisfies a closed diagonal quasilinear parabolic system
`∂τẐ_i = ½σ²Ẑ_i″ + B_i(x, w, ζ)` whose first-order part B_i is *degree ≤ 2 in ζ* with
every ζ-carrying coefficient vanishing at σ = 0, with only ρ_gen-powers as denominators,
and with the compact on-shell closed form
`B₁ = σq(1−x)ζ₁ − χw₁h − 2σX̄(1+χβ²M)/ρ_gen` (mirror for B₂), where
`h := σ²(H₃¹ζ₁² − H₃²ζ₂²)/(2ρ_gen)` is a *common* scalar carrying all quadratic terms
and H₃ := ∂³H. Because σ = χ[∂zH(Ẑ¹) − ∂zH(Ẑ²)] is a function of (x, Ẑ) alone, the
diffusion in these variables depends on the *solution*, not on its gradient: the
22-round structural obstruction ("shared diffusion depending on both components'
gradients", attempt 22 §6.3, attempt 23 §8.2) is revealed to be a coordinate artifact of
the (u, w)-description. (2) **Lemma Z.2 (the dictionary):** in the ζ-variables the
implicit-function objects lose their denominators — `S = χ′q + χ(β¹ζ₁ − β²ζ₂)`,
`R = q + xβ¹ζ₁ + (1−x)β²ζ₂`, `σ∂ₓw_i = p_i = ζ_i + 2 − w_iS` — all *affine* in ζ; hence
(given Theorem G.6) a bound on ζ is equivalent to Gap (REG″)(ii)'s bound on σ∂ₓ²u, and
(REG″)(ii) is exactly a **first-derivative (gradient) bound for a bounded-state system**
— one full derivative lower than where attempt 23 left it. (3) **Lemma Z.1:** ζ is
explicit on the parabolic boundary: ζ_i(0, ·) ≡ −2, `ζ₁(τ,0) = −2e^{q₀²τ}`,
`ζ₂(τ,0) ≡ −2` (mirrors at x = 1); and the interior ζ-equation collapses at x = 0 to
exactly `∂τζ₁ = q₀²ζ₁` — the τ-derivative of the trace (machine-checked corner
consistency). On this structure the round's analytic core runs: **Theorem Z.6 (the
second Bernstein estimate, PROVEN)** — under interior C⁴-classicality ((REG⁴), a
strengthening of (REG°) in the interior only), (UC), H ∈ C⁴ near [−2,2], and the single
quantitative hypothesis

> **(CAP)_c: χ(x)·|ζ_i(τ,x)| ≤ c on [0,T]** (the gradient of the bounded state Ẑ in
> attempt 22's logit chart, |∂_yẐ_i| ≤ c),

the pair functional Ψ := ½(ζ₁² + ζ₂²) obeys `Ψ ≤ 4e^{λ_ζτ}` with λ_ζ explicit in
(Θ, L₁, L₃, L₄, β₀, c) — **independent of T, of the branch, and of the gradient size M**
(the ρ²-denominators of the ζ-system absorb every occurrence of the exponentially
growing M through the same cap χM ≤ (ρ−1)/β₀ that powered Theorem G.6; this is the
"cap at the v-level" attempt 23 asked for, and it was already in the system). Hence
**Corollary Z.7: ‖σ∂ₓ²u(τ,·)‖_∞ ≤ explicit exponential — Gap (REG″)(ii) is discharged,
conditional on (REG⁴) + (CAP)**; Corollary Z.8: attempt 21's Corollary V.4 (trivial
kernel at every horizon) now conditions on (REG⁴)-classicality + (CAP) + branch
existence; Corollary Z.9: the failure ordering extends one more level — σ∂ₓ²u can never
blow up while χ|∂ₓẐ| stays bounded, so the only surviving G2-failure channels are
interior C⁴-classicality loss or blow-up of the chart gradient of Ẑ itself. **What is
NOT proven:** (CAP) — the surviving quantitative gap, now a single scalar, boundary-
vanishing, scale-normalized quantity, measured ≤ 0.47 (reference branch, τ ≤ 4) and
≤ 0.42 (Q(1,3), τ ≤ 1.5) and *decreasing in τ* on both benchmark families (first
boundary-layer-resolved ζ-numerics, §7); and classical continuation ((REG″)(i)),
untouched except that it is now shorter by one more controlled derivative. Numerics also
establish (grid-converged): ζ_i ≤ 0 everywhere (monotone rates — a conjectured level-2
sign invariant), and sup|ζ| tracks the boundary trace 2e^{q₀²τ} at ratio 1.000–1.025 —
the boundary ODEs govern the second-derivative level exactly as they govern the first.
**G2 is not resolved; OP-A remains open in both directions.**

Item by item:

1. **(Theorem Z.0 — the Ẑ-system; PROVEN, machine-checked A3/A4/E1.)** Closed diagonal
   quasilinear form with B_i explicit; deg ≤ 2 in ζ; all ζ-coefficients σ-paired;
   denominators = powers of ρ_gen; the quadratic part is the rank-one common term
   −χw_i·h.
2. **(Lemma Z.1 — parabolic-boundary data of ζ; PROVEN under (REG°).)** Explicit traces,
   forced by Lemma B.1 + boundedness of w′; machine-checked corner collapse
   C0₁(x=0) = q₀²ζ₁.
3. **(Lemma Z.2 — the affine dictionary; PROVEN, machine-checked A2.)** S, R, p affine
   in ζ, denominator-free; the two-sided ‖p‖ ⟷ ‖ζ‖ equivalence given Theorem G.6.
4. **(Lemma Z.5 — the ζ-evolution; PROVEN, machine-checked E2b/G1.)**
   `∂τζ_i = ½σ²ζ_i″ + σSζ_i′ + Σ_j Θ_ij ζ_j′ + C0_i` with the transport matrix Θ
   explicit (off-diagonal iff H₃ ≠ 0) and C0_i of degree ≤ 3 in ζ, denominator 2ρ_gen²,
   no 1/σ (machine-checked), every deg-d ≥ 2 coefficient divisible by χ^(d−1)
   (machine-checked) — the exact structure that makes (CAP) sufficient.
5. **(Theorem Z.6 — the second Bernstein estimate; PROVEN.)** Ψ ≤ 4e^{λ_ζτ} under
   (REG⁴) + (UC) + (UC″) + (CAP)_c; constants explicit, T- and M-free; same
   architecture as Theorem G.6 (pair functional, transport killed/Young'd at the
   extremum, boundary by Lemma Z.1); MC-guarded (G1–G3).
6. **(Corollaries Z.7–Z.9; PROVEN given the above.)** (REG″)(ii) discharged conditional
   on (REG⁴) + (CAP); Corollary V.4 re-conditioned; failure map narrowed again.
7. **(Numerics; NUMERICAL.)** ζ ≤ 0; boundary-trace tracking at 0.0–2.4%; the cap
   quantities σ|ζ| ≤ 0.70 and χ|ζ| ≤ 0.47, both decaying in τ; dictionary residuals at
   FD level.

**Nothing in attempts 1–23 or their verifications is refuted.** Attempt 23 §7.2's
assessment is executed and sharpened, not contradicted: the jet does close, the risk it
named (a Riccati term) is real in the (w, p)-variables and dissolves in the Ẑ-variables
— partly into the favorable structure above, with exactly one residue, (CAP), honestly
left open. **OP-A remains open in both directions.**

---

## 1. Target and standing frame

### 1.1 What is to be proven, read from source

Attempt 23 Corollary G.8: attempt 21's Corollary V.4 holds conditional on branch
classicality (C³ per (REG°)) + `sup_[0,T] ‖σ∂ₓ²u‖_∞ < ∞`. Attempt 23 §7.1 (Gap (REG″)):
(i) classical continuation, (ii) the displayed intrinsic second-derivative bound. This
round attacks (ii) and does not resolve (i).

### 1.2 Standing objects and hypotheses

The system (P), (C) and all notation as in attempts 22–23 §1: N = 2, v = (+1, −1),
χ = x(1−x), A₁ = 2(1−x), A₂ = −2x, Ẑ_i = A_i + w_iσ, θ^i = ∂zH(Ẑ_i), β^i = ∂²H(Ẑ_i),
q = θ¹ − θ², σ = χq (Corollary S.2 signs), X̄ = xθ¹ + (1−x)θ²,
ρ := ρ_gen = 1 − χ(β¹w₁ − β²w₂) ≥ 1, M := w₂ − w₁ ≥ 0, p_i := σ∂ₓw_i.
New this round: **H₃^i := ∂³H(Ẑ_i)**, **H₄^i := ∂⁴H(Ẑ_i)**, and

> **ζ_i := ∂ₓẐ_i = −2 + w_iS + p_i.**

Standing hypotheses: (REG°) (attempt 22 §2.2) on [0,T]; **(UC)** β₀ :=
inf_{[−2,2]}∂²H > 0; **(UC″)** H ∈ C⁴ on a neighbourhood of [−2,2], with
L₃ := sup_{[−2,2]}|∂³H|, L₄ := sup_{[−2,2]}|∂⁴H| (reference model: L₃ ≈ 0.859, L₄ = 3;
Q(c,R): L₃ = L₄ = 0 on the operating range, which Lemma G.1(ii) confines to
[−2,2] ⊂ (−R,R)). Used as proven: Theorem S.1 ((SGN)), Corollary S.2, Lemma B.1,
Lemma G.1 (Mσ < 2, Ẑ_i ∈ [−2,2], β^i ∈ [β₀,L₁], ρ ≥ 1 + β₀χM), Theorem G.6
(Φ ≤ Ke^{λτ}), all twice-CONFIRMED.

The interior regularity strengthening this round consumes:

> **(REG⁴):** (REG°) holds on [0,T]; moreover on (0,T]×(0,1) the branch has continuous
> ∂ₓ⁴u_i, ∂τζ_i exists, is continuous, and equals ∂ₓ(∂τẐ_i) (Schwarz at one more
> derivative).

No up-to-boundary regularity is added: under (REG°) alone, ζ_i extends continuously to
the closed rectangle (Lemma Z.1), which is all the boundary case of the maximum
principle needs. For H smooth this is the standard interior parabolic-smoothing
regularity; it is nevertheless an honest strengthening of the hypothesis (§8.3).

---

## 2. Theorem Z.0 — the closed Ẑ-system (PROVEN, machine-checked)

**Theorem Z.0.** Under (REG°) + (UC″), on (0,T)×(0,1):

> **(Ẑ)  ∂τẐ_i = ½σ²·∂ₓ²Ẑ_i + B_i(x, w₁, w₂, ζ₁, ζ₂)**, i = 1, 2,

with, on the branch (σ = χq),

> **B₁ = σq(1−x)·ζ₁ − χw₁·h − 2σX̄(1 + χβ²M)/ρ,**
> **B₂ = −σqx·ζ₂ − χw₂·h − 2σX̄(1 + χβ¹M)/ρ,**
> **h := σ²(H₃¹ζ₁² − H₃²ζ₂²)/(2ρ)**  (one common scalar for both components).

Structural facts (each machine-checked): (i) B_i contains no second or third
x-derivatives of w — the system is genuinely first-order coupled (`a24_zhat_system.py`
A3, PASS); (ii) B_i is a polynomial of degree ≤ 2 in (ζ₁, ζ₂) whose every ζ-carrying
coefficient vanishes at σ = 0, with denominator 2ρ (A4, PASS both components); (iii) the
displayed closed forms agree with the machine derivation identically after substituting
σ = χ(θ¹ − θ²) (`a24_zeta_evolution.py` E1, residuals 0).

*Proof.* ∂τẐ_i = w_i∂τσ + σ∂τw_i. The τ-derivative of the consistency identity (C)
gives the linear solve ∂τσ·ρ = χσ(β¹∂τw₁ − β²∂τw₂); substituting Lemma W.0 for ∂τw_i
and the implicit-function solves for ∂ₓσ, ∂ₓ²σ (from the first and second x-derivatives
of (C)) expresses ∂τẐ_i in the w-jet. The map (w₁,w₂) ↦ (Ẑ¹,Ẑ²) at fixed x is pointwise
with Jacobian δ_ijσ + w_i∂σ/∂w_j, so the second-order parts of ∂τẐ_i recombine into
exactly ½σ²∂ₓ²Ẑ_i (the two components share the *scalar* diffusion ½σ² — a diagonal
system with common diffusion stays diagonal with common diffusion under any pointwise
change of dependent variables); the remainder B_i := ∂τẐ_i − ½σ²∂ₓ²Ẑ_i is checked by
machine to contain no derivative of w beyond first order (A3), and eliminating
(∂ₓw₁, ∂ₓw₂) in favour of (ζ₁, ζ₂) (an affine solve) yields a rational function whose
on-shell reduction is the displayed closed form (E1, residual 0). All steps are exact
polynomial algebra performed and verified symbolically; the displayed form is the
statement. ∎

**Remark Z.0′ (the type change).** By (C), σ = χ[∂zH(Ẑ¹) − ∂zH(Ẑ²)] is an explicit
smooth function of (x, Ẑ¹, Ẑ²). In the Ẑ-variables the system (Ẑ) therefore has
**solution-dependent (not gradient-dependent) diffusion**, values confined to the
compact square [−2,2]² (Lemma G.1(ii)), and a first-order term of natural (quadratic)
growth in the gradient ζ. The structural feature that made every off-the-shelf theory
inapplicable in rounds 22–23 — "shared diffusion depending on both components'
*gradients* through an implicit scalar equation" — is a coordinate artifact of the
(u, w)-description. What remains genuinely nonstandard: the diffusion degenerates (at
the boundary, σ ~ χ; and wherever q → 0), and the quadratic-growth coefficients violate
the smallness-vs-oscillation conditions of the classical diagonal-systems literature
for general H (§8.4); the closure below instead uses the model's own caps. (The
coefficients of B_i involve w_i = (Ẑ_i − A_i)/σ, which is a function of (x, Ẑ) only
where σ > 0; no estimate below uses that singular autonomous reading — everything is
bounded along the branch through the (x, w, ζ)-representation.)

**Remark Z.0″ (where the quadratic terms live).** All of B_i's ζ-quadratic content is
the single common scalar h, entering both components as −χw_i·h, and h carries the
factor σ²·H₃. For the capped-quadratic family Q(c,R) (where H₃ ≡ 0 on the operating
range) **B_i is affine in ζ** and the transport matrix of Lemma Z.5 is diagonal — the
structural simplifications §8.2 records as a lead.

---

## 3. Lemma Z.1 (boundary data) and Lemma Z.2 (the dictionary)

**Lemma Z.1 (PROVEN under (REG°)).** ζ_i extends continuously to [0,T]×[0,1], with

> ζ_i(0, ·) ≡ −2;  ζ₁(τ,0) = −2e^{q₀²τ}, ζ₂(τ,0) ≡ −2;
> ζ₁(τ,1) ≡ −2, ζ₂(τ,1) = −2e^{q̃²τ}   (q₀ := ∂zH(2), q̃ := −∂zH(−2)).

Moreover the ζ-equation's interior right-hand side collapses at x = 0 to q₀²ζ₁ for
i = 1 (machine-checked: `a24_zeta_evolution.py` E2b prints C0₁|_(x=0, θ²=∂zH(0)=0)
= θ₁²ζ₁), i.e. the equation itself reproduces ∂τ of the trace — the corner-consistency
guard.

*Proof.* ζ_i = −2 + w_iS + σ∂ₓw_i. Under (REG°), w_i, S are continuous up to the
boundary and ∂ₓw_i is bounded, so σ∂ₓw_i → 0 as x → {0,1} (σ ≤ 2Θχ): ζ_i extends
continuously with ζ_i = −2 + w_iS on the boundary lines. Insert Lemma B.1's values:
at x = 0, S = q₀ and w₁ = (2/q₀)(1 − e^{q₀²τ}), w₂ = 0, giving ζ₁ = −2 + 2(1−e^{q₀²τ})
= −2e^{q₀²τ} and ζ₂ = −2; mirrors at x = 1. At τ = 0, u ≡ 0 gives Ẑ_i = A_i and
ζ_i = A_i′ = −2. (If q₀ = 0 the trace reads −2, the ODE limit; under (UC), q₀ ≥ 2β₀ > 0
anyway.) ∎

**Lemma Z.2 (the affine dictionary; PROVEN, machine-checked A2).** On (0,1), with
χ′ = 1 − 2x:

> **S = χ′q + χ(β¹ζ₁ − β²ζ₂)**,  **R = q + xβ¹ζ₁ + (1−x)β²ζ₂**,
> **p_i = σ∂ₓw_i = ζ_i + 2 − w_iS** — all affine in ζ, with polynomial
> (denominator-free) coefficients.

Consequently, for every τ (using Theorem G.6's bound M(τ) ≤ 2√(2K)e^(λτ/2)):

> ‖σ∂ₓ²u(τ,·)‖_∞ = ‖p(τ,·)‖_∞ ≤ ‖ζ(τ,·)‖_∞ + 2 + M(τ)·(2Θ + L₁(‖χζ₁‖_∞ + ‖χζ₂‖_∞)),

and conversely ‖ζ‖ ≤ ‖p‖ + 2 + M·‖S‖ with the same right-hand structure: **given
Theorem G.6, a bound on ζ is equivalent to Gap (REG″)(ii)'s bound on σ∂ₓ²u** — the
second-derivative half of (REG″) is exactly a first-derivative bound for the
bounded-state system (Ẑ).

*Proof.* S = ∂ₓσ = ∂ₓ(χq) = χ′q + χ∂ₓq and ∂ₓq = ∂ₓθ¹ − ∂ₓθ² = β¹ζ₁ − β²ζ₂ (chain
rule through Ẑ_i); R = ∂ₓX̄ = q + x∂ₓθ¹ + (1−x)∂ₓθ² likewise; the p-display is the
definition of ζ_i rearranged. (A2 verifies the first two against the implicit-function
solves of (C): residuals identically 0 — these are the same objects as attempt 21
Theorem V.1's S, R and attempt 23 Lemma G.4's, now written in the variables that
remove the 1/ρ.) The norm displays follow from |S| ≤ 2Θ + L₁(χ|ζ₁| + χ|ζ₂|) and
|w_i| ≤ M. ∎

---

## 4. Lemma Z.5 — the ζ-evolution (PROVEN, machine-checked)

**Lemma Z.5.** Under (REG⁴) + (UC″), on (0,T]×(0,1) (wherever q > 0, which under (UC)
+ (SGN) is all of the open interval):

> **(Z′)  ∂τζ_i = ½σ²ζ_i″ + σS·ζ_i′ + Σ_j Θ_ij ζ_j′ + C0_i(x, w, ζ),**

where:

(i) **transport:** Θ_ij := ∂B_i/∂ζ_j, explicitly
> Θ₁₁ = σq(1−x) − χw₁σ²H₃¹ζ₁/ρ, Θ₁₂ = +χw₁σ²H₃²ζ₂/ρ,
> Θ₂₁ = −χw₂σ²H₃¹ζ₁/ρ,        Θ₂₂ = −σqx + χw₂σ²H₃²ζ₂/ρ;
the off-diagonal entries carry H₃ and vanish identically for the quadratic family
(machine-checked, E2b PASS);

(ii) **zeroth order:** C0_i is the ζ′-free part of the total x-derivative of B_i, a
rational function with denominator 2ρ² and **no 1/σ or 1/χ** (machine-checked: the
1/σ introduced by ∂ₓw_j = P_j/σ cancels identically; E2b prints the denominators),
polynomial of degree ≤ 3 in (ζ₁, ζ₂), whose every degree-d ≥ 2 coefficient is divisible
by **χ^(d−1)** (machine-checked, E2b PASS both components) and vanishes at q = 0;

(iii) **closed decomposition (the form the estimates use):** with q_x := β¹ζ₁ − β²ζ₂,
P_i := ζ_i + 2 − w_iS, G := H₃¹ζ₁² − H₃²ζ₂², G₄ := H₄¹ζ₁³ − H₄²ζ₂³, N₂ := 1 + χβ²M,
ρ_x⁰ := −χ′(β¹w₁ − β²w₂) − χ(H₃¹ζ₁w₁ − H₃²ζ₂w₂) − (β¹P₁ − β²P₂)/q,
N₂ₓ⁰ := χ′β²M + χH₃²ζ₂M + β²(P₂ − P₁)/q:

> C0₁ = **(a)** [Sq(1−x) + σq_x(1−x) − σq]·ζ₁
>  **(b)** − (χ′w₁ + P₁/q)·h
>  **(c)** − χw₁·[ (2σS·G + σ²G₄)/(2ρ) − σ²G·ρ_x⁰/(2ρ²) ]
>  **(d)** − 2[SX̄N₂ + σRN₂ + σX̄N₂ₓ⁰]/ρ + 2σX̄N₂ρ_x⁰/ρ²,

mirror for C0₂ (indices 1 ↔ 2, x ↔ 1−x, N₂ → N₁ := 1 + χβ¹M, affine term
−[Sqx + σq_x·x + σq]ζ₂). This decomposition agrees with the machine total derivative to
relative 10⁻⁵–10⁻⁶ (float conditioning) on 2·10⁴ random draws per model over wide
magnitude ranges (`a24_mc_guard.py` G1, PASS).

*Proof.* By (REG⁴)'s Schwarz clause, ∂τζ_i = ∂ₓ(∂τẐ_i) = ∂ₓ(½σ²Ẑ_i″ + B_i) (Theorem
Z.0) = ½σ²ζ_i″ + σSζ_i′ + [total ∂ₓ of B_i], and the total x-derivative of the
algebraic composite B_i(x, σ, w, ζ) along the branch expands by the chain rule with
∂ₓσ = S, ∂ₓw_j = P_j/σ, ∂ₓθ^i = β^iζ_i, ∂ₓβ^i = H₃^iζ_i, ∂ₓH₃^i = H₄^iζ_i, giving the
transport part (the ∂B/∂ζ_j·ζ_j′ terms) and (iii) by the product rule on the three
terms of B₁'s closed form. (i) is direct differentiation of the closed form; (ii)'s
facts are the E2b machine checks. ∎

**Remark Z.5′ (why (CAP) is the right residue).** The χ^(d−1)-divisibility in (ii) is
the exact structural reason a bound on **χζ** linearizes the system: each superlinear
monomial ζ^d (d = 2, 3) enters with enough χ-factors to be read as (χζ)^(d−1)·ζ — under
(CAP)_c a bounded multiple of the *linear* ζ. Simultaneously every appearance of the
(exponentially large) gradient magnitude M comes χ-paired and ρ-normalized:
χM ≤ (ρ−1)/β₀ against the 2ρ²-denominator — so no coefficient grows with M. These two
mechanisms are the level-2 counterparts of Theorem G.6's cap Mσ < 2, and answer attempt
23 §7.2's question ("whether a cap analogous to Mσ < 2 exists at the v-level"): the cap
exists and is *already in the system's own denominators*; what it costs is exactly the
hypothesis (CAP).

---

## 5. Theorem Z.6 — the second Bernstein estimate (PROVEN)

### 5.1 The hypothesis and the constants

> **(CAP)_c:** χ(x)·|ζ_i(τ,x)| ≤ c on [0,T]×[0,1], i = 1, 2, for some constant c < ∞.

(Equivalently |∂_yẐ_i| ≤ c in attempt 22's logit chart. Unconditionally, χ|ζ_i| = 2χ
≤ ½ at τ = 0 and χ|ζ_i| → 0 on the boundary lines; measured values §7.)

Define, for (Θ, L₁, β₀, L₃, L₄, c):

> S_c := 2Θ + 2L₁c;  R_c := Θ² + 4ΘL₁c;  P_c := c + ½ + S_c/β₀;
> n̂ := max(1, L₁/β₀);  ρ̂_c := 2L₁(1 + P_c) + 4cL₃;
> A_c := 5Θ² + 8ΘL₁c;
> B_c := √2·ΘcL₃·(2Θ/β₀ + P_c);
> C_c := (√2·ΘcL₃/β₀)(2S_c + ρ̂_c) + 2√2·Θ²L₄c²/β₀;
> **Z₀ := 2n̂(ΘS_c + R_c) + 2Θρ̂_c(1 + n̂);  Z₁ := A_c + B_c + C_c;**
> **T_c := 2Θ(1 + cL₃/β₀);  C₀^ζ := Z₀/√2;  C₁^ζ := 4T_c² + 2√2Z₁ + √2Z₀;
> λ_ζ := C₀^ζ + C₁^ζ.**

### 5.2 The service bounds (PROVEN, pointwise, interior)

Under (REG⁴) + (SGN) + Lemma G.1 + (UC) + (UC″) + (CAP)_c, at every interior point:

> (s1) σ ≤ 2Θχ ≤ Θ/2, q ≤ 2Θ, χ ≤ ¼, |χ′| ≤ 1, ρ ≥ 1, β^i ∈ [β₀, L₁], |X̄| ≤ Θ;
> (s2) χM ≤ (ρ−1)/β₀ (hence χM/ρ ≤ 1/β₀), Mσ < 2, N_i/ρ ≤ n̂;
> (s3) σ|ζ_i| = q·χ|ζ_i| ≤ 2Θc; with |ζ| := (ζ₁²+ζ₂²)^(1/2): χ|ζ| ≤ √2c;
> (s4) |S| ≤ S_c; |σq_x| ≤ 4ΘL₁c; χ|q_x| ≤ 2L₁c; |σR| ≤ R_c;
> (s5) χ|G| ≤ √2·cL₃|ζ|; σ|G| ≤ 2√2·ΘcL₃|ζ|; σ²|G| ≤ 8Θ²L₃c²; |h| ≤ 4Θ²L₃c²/ρ;
> (s6) χ|P_i| ≤ ρ·P_c;
> (s7) σ|ρ_x⁰| ≤ ρ·ρ̂_c and σ|N₂ₓ⁰| ≤ ρ·ρ̂_c (same for N₁ₓ⁰).

*Proof.* (s1)–(s2) are Lemma G.1 and Corollary S.2 (N_i ≤ 1 + (L₁/β₀)(ρ−1) ≤ n̂ρ).
(s3): σ = χq. (s4): from Lemma Z.2, |S| ≤ 2Θ + L₁(χ|ζ₁| + χ|ζ₂|) ≤ 2Θ + 2L₁c;
σ|q_x| = q·χ|q_x| ≤ 2Θ·2L₁c; |σR| ≤ σq + L₁(σ|ζ₁| + σ|ζ₂|) ≤ Θ² + 4ΘL₁c. (s5):
|G| ≤ L₃(ζ₁² + ζ₂²), so χ|G| ≤ L₃((χ|ζ₁|)|ζ₁| + (χ|ζ₂|)|ζ₂|) ≤ cL₃(|ζ₁|+|ζ₂|)
≤ √2cL₃|ζ|; multiply by q ≤ 2Θ for σ|G|; σ²|G| ≤ L₃((σ|ζ₁|)² + (σ|ζ₂|)²) ≤ 8Θ²L₃c²;
h = σ²G/(2ρ). (s6): χ|P_i| ≤ χ|ζ_i| + 2χ + (χM)S_c ≤ c + ½ + (ρ−1)S_c/β₀ ≤ ρP_c.
(s7): σ|ρ_x⁰| ≤ σL₁M + (σM)L₃(χ|ζ₁| + χ|ζ₂|) + χ(β¹|P₁| + β²|P₂|)
≤ 2L₁ + 4cL₃ + 2L₁ρP_c ≤ ρ·ρ̂_c, using σ|β¹P₁ − β²P₂|/q = χ|β¹P₁ − β²P₂| and (s6);
σ|N₂ₓ⁰| ≤ L₁(σM) + (σM)L₃χ|ζ₂| + χL₁(|P₁| + |P₂|) ≤ 2L₁ + 2cL₃ + 2L₁ρP_c ≤ ρρ̂_c. ∎

### 5.3 The coefficient bounds (PROVEN)

**Lemma Z.6a.** Under the same hypotheses, pointwise on the interior:

> **|Θ_ij| ≤ σ·T_c** (all four entries), and **|C0_i| ≤ Z₀ + Z₁·|ζ|** (both components).

*Proof.* Transport: |Θ₁₁| ≤ σq + σ·(χM/ρ)·(σ|ζ₁|)·L₃ ≤ σ(2Θ + 2ΘcL₃/β₀) = σT_c by
(s2)–(s3); the other three entries are bounded by the same two terms. C0₁, term by term
in Lemma Z.5(iii):

(a) |Sq(1−x)| ≤ 2ΘS_c, |σq_x(1−x)| ≤ 4ΘL₁c, |σq| ≤ Θ² (s1, s4): |(a)| ≤ A_c|ζ₁|.

(b) |χ′w₁·h| = (χM/ρ)·χq²|G|/2 ≤ (1/β₀)·(4Θ²)·(√2cL₃|ζ|)/2 = (2√2Θ²cL₃/β₀)|ζ|
(σ² = χ²q², one χ to M, one to G; (s2), (s5));
|P₁h/q| = (χ|P₁|)(χ|G|)q/(2ρ) ≤ (ρP_c)(√2cL₃|ζ|)(2Θ)/(2ρ) = √2ΘcL₃P_c·|ζ|:
|(b)| ≤ B_c|ζ|.

(c) |χw₁·2σSG/(2ρ)| ≤ (χM/ρ)S_c·σ|G| ≤ (2√2ΘS_cL₃c/β₀)|ζ|;
|χw₁·σ²G₄/(2ρ)| ≤ (χM/ρ)·L₄(σ²|ζ₁|³ + σ²|ζ₂|³)/2 ≤ (1/β₀)L₄·4Θ²c²(|ζ₁|+|ζ₂|)/2
≤ (2√2Θ²L₄c²/β₀)|ζ| (σ²|ζ_i|³ = q²(χ|ζ_i|)²|ζ_i| ≤ 4Θ²c²|ζ_i|);
|χw₁·σ²Gρ_x⁰/(2ρ²)| = (χM/ρ)·(σ|G|)·(σ|ρ_x⁰|)/(2ρ) ≤ (1/β₀)(2√2ΘcL₃|ζ|)(ρ̂_c)/2
= (√2ΘcL₃ρ̂_c/β₀)|ζ|: |(c)| ≤ C_c|ζ|.

(d) |2SX̄N₂/ρ| ≤ 2ΘS_c·n̂; |2σRN₂/ρ| ≤ 2R_c·n̂; |2σX̄N₂ₓ⁰/ρ| ≤ 2Θ·ρ̂_c (s7, ρ ≥ 1);
|2σX̄N₂ρ_x⁰/ρ²| ≤ 2Θ·n̂·ρ̂_c: |(d)| ≤ Z₀.

Sum: |C0₁| ≤ Z₀ + (A_c + B_c + C_c)|ζ| = Z₀ + Z₁|ζ|. C0₂ is bounded by the same
constants by the mirror symmetry (its terms are the images of (a)–(d) under 1 ↔ 2,
x ↔ 1−x; every service bound used is symmetric under that exchange, with N₁ in place
of N₂ — both ≤ n̂ρ). Machine guard: G2 tests both displays directly against the exact
machine C0_i and Θ_ij on 2·10⁴ (CAP)-respecting draws per model (magnitudes to 10⁶ in
w, to c/χ in ζ): minimal margins strictly positive (committed output). ∎

### 5.4 The theorem

**Theorem Z.6.** Let H be admissible with (UC) and (UC″), and let the branch satisfy
(REG⁴) and (CAP)_c on [0,T]. Then, with Ψ := ½(ζ₁² + ζ₂²) and λ_ζ as in §5.1:

> **Ψ(τ,x) ≤ 4·e^(λ_ζ τ)** on [0,T]×[0,1], hence **‖ζ(τ,·)‖_∞ ≤ 2√2·e^(λ_ζ τ/2)** —

with constants explicit in (Θ, L₁, L₃, L₄, β₀, c) only: independent of T, of the
branch, and of the gradient magnitude M.

*Proof.* Fix τ̄ ∈ (0,T] and let φ := e^(−λ_ζτ)Ψ on Q̄ := [0,τ̄]×[0,1]. By Lemma Z.1, φ
is continuous on the compact Q̄ (ζ extends continuously) and attains its maximum at
some (τ₀, x₀). Three cases.

**(a) τ₀ = 0.** Ψ(0,·) = ½(4+4) = 4: max φ ≤ 4.

**(b) x₀ ∈ {0,1}.** By Lemma Z.1 the boundary values give Ψ ≤ Ψ_∂(τ) := 2 +
2e^(2q_∂²τ), q_∂ := max(q₀, q̃) ≤ Θ. Since λ_ζ ≥ C₁^ζ ≥ 4T_c² ≥ 16Θ² > 2Θ² ≥ 2q_∂²,
e^(−λ_ζτ)Ψ_∂(τ) = 2e^(−λ_ζτ) + 2e^((2q_∂²−λ_ζ)τ) ≤ 4: max φ ≤ 4.

**(c) τ₀ > 0, x₀ ∈ (0,1).** Interior first/second-order conditions ((REG⁴) supplies the
needed interior smoothness of ζ): ∂ₓΨ(τ₀,x₀) = 0, ∂ₓ²Ψ(τ₀,x₀) ≤ 0, and ∂τΨ ≥ λ_ζΨ at
the point (left τ-derivative if τ₀ = τ̄). From (Z′),

> ∂τΨ = ½σ²∂ₓ²Ψ − ½|σζ′|² + σS·∂ₓΨ + Σ_ij ζ_iΘ_ijζ_j′ + Σ_i ζ_iC0_i,

(Σζ_i·½σ²ζ_i″ = ½σ²(∂ₓ²Ψ − |ζ′|²), Σζ_iσSζ_i′ = σS∂ₓΨ). At (τ₀,x₀), dropping
½σ²∂ₓ²Ψ ≤ 0 and σS∂ₓΨ = 0, and writing X := |σζ′| = (σ²(ζ₁′² + ζ₂′²))^(1/2):

> λ_ζΨ ≤ −½X² + |Σζ_iΘ_ijζ_j′| + |Σζ_iC0_i|
> ≤ −½X² + (σT_c)(√2|ζ|)(√2|ζ′|) + (|ζ₁|+|ζ₂|)(Z₀ + Z₁|ζ|)
> ≤ −½X² + 2T_c|ζ|X + √2Z₀|ζ| + √2Z₁|ζ|²   (Lemma Z.6a; Cauchy–Schwarz)
> ≤ [−½X² + ½X² + 2T_c²|ζ|²] + √2Z₀(½ + ½|ζ|²) + √2Z₁|ζ|²   (Young twice)
> = Z₀/√2 + [4T_c² + √2Z₀ + 2√2Z₁]·Ψ = C₀^ζ + C₁^ζΨ.

With λ_ζ = C₀^ζ + C₁^ζ this forces C₀^ζΨ(τ₀,x₀) ≤ C₀^ζ, i.e. Ψ(τ₀,x₀) ≤ 1, so
max φ ≤ e^(−λ_ζτ₀) ≤ 1 ≤ 4.

In all cases sup_Q̄ e^(−λ_ζτ)Ψ ≤ 4; τ̄ was arbitrary. ∎

**Remark Z.6′ (q > 0).** The decomposition (iii) divides by q; under (UC) + (SGN),
q ≥ β₀·D > 0 at every interior point (Corollary S.2(iii) + Lemma G.1), so (Z′) holds
classically at (τ₀,x₀), and no lower bound on q is used anywhere in the estimates —
every division by q in Lemma Z.5(iii) is repaired by a factor σ = χq or χ before any
bound is taken (the machine fact "no 1/σ, 1/χ in the collected C0" is the global form
of this).

**Remark Z.6″ (machine guard).** The assembled case-(c) inequality — EX_ζ :=
−½X² + Σζ_iΘ_ijζ_j′ + Σζ_iC0_i ≤ C₀^ζ + C₁^ζΨ, with Θ and C0 the *exact machine*
expressions, free ζ′-draws to 10⁸, (CAP)-respecting ζ-draws — holds with strictly
positive minimal margin on 2·10⁴ draws per model, at both c = 0.5 and c = 2 (G3,
committed output). Sampling corroboration of a proven display, not evidence for it.
Constants: for the reference model at c = ½, λ_ζ ≈ 6.3·10³ (vs measured sup-growth
rate ≈ q₀² = 0.8, §7) — far from sharp, exactly as Theorem G.6's λ was; no sharpness
is claimed.

---

## 6. Corollaries: (REG″)(ii) discharged conditionally; the failure map narrows again

**Corollary Z.7 ((REG″)(ii) under (REG⁴) + (CAP)).** Under Theorem Z.6's hypotheses,
for every τ ∈ [0,T]:

> ‖σ∂ₓ²u(τ,·)‖_∞ = ‖p(τ,·)‖_∞ ≤ 2√2·e^(λ_ζτ/2) + 2 + 2√(2K)·e^(λτ/2)·(2Θ + 2L₁c),

with (K, λ) Theorem G.6's constants — an explicit, T-independent-constant exponential
bound. In particular the quantitative half of Gap (REG″) — the intrinsic
second-derivative bound û = σ∂ₓ²u ∈ L^∞([0,T]) — holds, conditional on
(REG⁴)-classicality and (CAP).

*Proof.* Lemma Z.2's dictionary: |p_i| ≤ |ζ_i| + 2 + M·|S|, with |ζ_i| ≤
2√2e^(λ_ζτ/2) (Theorem Z.6), M ≤ 2√(2K)e^(λτ/2) (Theorem G.6), |S| ≤ 2Θ + 2L₁c
((CAP), Lemma Z.2). ∎

**Corollary Z.8 (Corollary V.4, re-conditioned).** Let H be admissible with (UC),
(UC″), and suppose the Markov equilibrium branch exists on [0,T] with (REG⁴) and
(CAP)_c. Then all hypotheses of attempt 21's Propositions V.3 + Theorem V.2 are
supplied ((SGN) and ρ_gen ≥ 1 by Theorem S.1/Corollary S.2; the field (U, û) ∈ L^∞ by
Theorem G.6 + Corollary Z.7), hence

> **𝒦₀(𝐋_T) = {0}: the realizable variational operator has trivial kernel at horizon
> T, conditional on (REG⁴)-classicality + (CAP) + branch existence.**

The quantitative second-derivative clause of attempt 23's Corollary G.8 is replaced by
the strictly-narrower (CAP) (a χ-weighted, boundary-vanishing scalar), at the price of
interior classicality one derivative higher.

**Corollary Z.9 (failure ordering, extended once more).** Along any branch classical in
the (REG⁴)-sense on [0, τ_max) with τ_max < ∞: (SGN), ρ_gen ≥ 1, and the G.6 gradient
bound hold up to τ_max (attempts 22–23), and by Theorem Z.6 + Corollary Z.7, if
sup_{[0,τ_max)} χ|ζ| < ∞ then ζ, σ∂ₓ²u, S, R all remain bounded up to τ_max with
explicit bounds. Consequently **the intrinsic second derivative can never be the first
failure while the chart gradient of Ẑ stays bounded**: the surviving G2-failure
channels on the Markov realizable slice are exactly

> (F1) loss of interior C⁴-classicality (with signs, gradients, and — while (CAP)
> holds — second derivatives all provably tame up to it), or
> (F2) blow-up of the single scalar sup_x χ|∂ₓẐ| at finite horizon —

strictly narrower than attempt 23 Corollary G.9's "second-derivative/classicality
blow-up". (F2) is a quantity that vanishes on the parabolic boundary, equals 2χ ≤ ½ at
τ = 0, and is *measured decreasing* in τ on both benchmark families (§7).

---

## 7. Numerics: ζ along both branches, boundary-layer-resolved (NUMERICAL)

`a24_zeta_numerics.py` re-runs attempt 23's S4 logit-grid solver (imported update loop,
unmodified) and adds the ζ-diagnostics: ζ_i = −2 + (1/χ)∂_y(qg_i) on the chart grid,
the dictionary residual (p from the dictionary vs p by direct finite differences), and
the cap quantities. Reference model: three resolutions to (Y, N) = (14, 3201), τ ≤ 4;
Q(1,3): three resolutions to (Y, N) = (18, 4501), τ ≤ 1.5 (the same resolved ranges as
attempt 23's committed tables; nothing is claimed beyond them). Findings, on the finest
grids (all rows in the committed output, interior points, 3-point margin from the
Taylor-anchored ends):

1. **Sign: ζ_i ≤ 0 everywhere** — max_x ζ_i ≈ −0.71 (reference, τ = 4) and −0.98
   (Q(1,3), τ = 1.5), grid-stable to 4 digits across resolutions. Monotone rates
   (∂ₓθ^i = β^iζ_i ≤ 0) appear to be a genuine level-2 sign invariant — conjectural,
   recorded in §8.2.
2. **The boundary ODE governs the second-derivative level too:** sup_x|ζ₁| tracks the
   exact trace 2e^(q₀²τ) at ratio 1.020–1.024 for τ ≤ 1 decaying to 1.006 by τ = 4
   (reference) and 1.0000–1.0082 (Q(1,3), Y = 18 — the coarser grids'
   larger ratios at τ = 1.5 are the same under-resolution signature attempt 23
   documented, shrinking monotonically with Y). The exact analogue of attempt 23's
   first-derivative finding, one level up.
3. **The cap quantities are small and decaying:** max σ|ζ| = 0.58 → 0.28 (reference,
   τ = 0.5 → 4) and 0.70 → 0.33 (Q(1,3), τ = 0.25 → 1.5); **max χ|ζ| = 0.46 → 0.33
   and 0.42 → 0.29** — (CAP) holds on every computed branch with c ≤ 0.5 and margin
   *growing* in τ. (For comparison: bare sup|ζ| grows to 49 and 813 respectively —
   the χ-weighting is what removes the exponential.)
4. **Dictionary guard:** max|p_dict − p_FD| at 10⁻⁵–10⁻³ (finite-difference scale,
   improving under refinement) — Lemma Z.2 confirmed along real branches.

What the numerics do NOT establish: anything beyond the resolved τ-ranges; (CAP) as
τ → ∞; anything about non-Markov solutions, N ≥ 3, or OP-B.

---

## 8. What remains, and the honest accounting

### 8.1 The surviving gap, restated

> **Gap (REG‴) (the post-round form of (REG″)).** For admissible H ((UC), (UC″)) and
> each T < ∞: show (i) the maximal (REG⁴)-classical branch has τ_max > T, and (ii)
> **(CAP):** sup_{[0,T]} ‖χ·∂ₓẐ(τ,·)‖_∞ < ∞.

Both halves are qualitative (any finite value suffices; all quantitative content is now
supplied by Theorems G.6 + Z.6). (ii) replaces attempt 23's "‖σ∂ₓ²u‖_∞ bounded": the
two are equivalent *given* the theorems of rounds 23–24 (Lemma Z.2), but (CAP) is the
form with structure — a chart gradient of a [−2,2]-valued state, vanishing on the
parabolic boundary, measured ≤ ½ and decaying.

### 8.2 Leads for (CAP), recorded precisely (assessment, not results)

1. **The quadratic family first.** For H₃ ≡ 0 on [−2,2] (the Q(c,R) family): B_i is
   affine in ζ (Remark Z.0″), the transport matrix is diagonal (Lemma Z.5(i)), so
   single-component extremal principles apply to ζ directly; and the machine-collected
   quadratic part of C0₁ collapses to `2βq·x(1−x)²·ζ₁(ζ₁ − ζ₂)` (coefficient read off
   the committed E2 output at β¹ = β² = β, H₃ = 0; mirror for C0₂), which at a
   *negative interior minimum of the smaller component* (ζ₁ ≤ ζ₂, ζ₁ < 0) is
   **nonnegative — self-limiting, not Riccati**. A one-sided lower bound for ζ by an
   extremal-component minimum principle therefore looks closable for Q(c,R) with no
   (CAP) input; the missing half is the upper bound (the same term is unfavorable at a
   positive maximum, where a T.1-style mechanism — numerically ζ stays ≤ −0.7, far from
   0 — is plausible but not found this round). This is the concrete next target.
2. **The sign conjecture.** ζ_i ≤ 0 (monotone rates) is exact on every computed branch
   and pinned on the whole parabolic boundary (Lemma Z.1: traces ≤ −2 < 0). If proven
   (a level-2 analogue of Theorem S.1), |ζ| = −ζ and the L¹ identities
   ∫₀¹ζ_i dx = Ẑ_i(τ,1) − Ẑ_i(τ,0) = −2 give mass control; more importantly the
   quadratic terms acquire fixed signs.
3. **What (CAP) is structurally.** χ(ζ₁ − ζ₂) = ∂_yD with D = Ẑ¹ − Ẑ² ∈ (0,2] the
   order-preservation gap: the difference half of (CAP) is a chart-gradient bound on
   the *same bounded quantity whose positivity powered Lemma G.1*. A Bernstein argument
   for ∂_yẐ with an e^(κD)-type multiplier (the classical bounded-solution device)
   generates a good quartic −¼κ²q²(∂_yD)²|∂_yẐ|², but the round's attempt to close it
   met bare-ζ coefficients in the (∂_y(χw_i))·h chain; not resolved, honestly OPEN.

### 8.3 The (REG⁴) strengthening, honestly

Theorem Z.6 consumes interior C⁴-classicality where Corollary V.4 needed C³. This is
the standard shape of an a priori estimate (it assumes more smoothness than it
concludes, to be closed later by continuation/regularization); for smooth H every
classical branch is interior-smooth by parabolic bootstrap on any interval where it is
classical at all, so the real content of (REG⁴) beyond (REG°) is thin — but it is a
hypothesis, it is flagged, and nothing in this round proves continuation ((REG‴)(i)).
The trade recorded in Corollary Z.8 is: *quantitative second-derivative clause deleted;
qualitative interior-regularity clause strengthened by one derivative; (CAP) added.*

### 8.4 Literature (fresh searches this round)

Searched (WebSearch, 2026-08-21): gradient estimates / Bernstein bounds for diagonal
quasilinear parabolic *systems* with solution-dependent diffusion and natural
(quadratic) gradient growth, and the FBSDE side of that class. Nearest prior art:
(i) the classical diagonal-systems theory under smallness-of-quadratic-growth vs
oscillation conditions (Hildebrandt–Widman-type; the Bonn school; invariant-region and
one-sided conditions) — our quadratic-growth-to-ellipticity ratio is of order L₃/β₀
with oscillation 4, ≈ 38 for the reference model, far outside the smallness regime, and
our diffusion is degenerate at the boundary; (ii) J. Jackson, *On quasilinear parabolic
systems and FBSDEs of quadratic growth* (arXiv:2206.08334): a priori estimates and
classical existence for quasilinear systems with quadratic gradient growth arising from
FBSDEs — structurally the closest line, but under nondegeneracy and structure
conditions that do not cover the present degenerate, consistency-pinned system;
(iii) Barles' weak Bernstein method (arXiv:1705.08673) — scalar. None is load-bearing;
the closure here rests on the model's own caps (Mσ < 2, χM ≤ (ρ−1)/β₀,
χ^(d−1)-divisibility), which have no off-the-shelf analogue — consistent with the
inventories of attempts 22 §6.3 and 23 §8.2.

---

## 9. Consistency sweep against attempts 1–23

1. **Attempt 23 (the direct predecessor).** Its §7.2 lead is executed: the jet closes
   (Theorem Z.0), the S4 observation "sup|σ∂ₓw| grows at the same exponential rate as
   sup|w|" is consistent with §7's finding that sup|ζ| is boundary-governed (p and ζ
   differ by 2 − w_iS, Lemma Z.2); the feared Riccati term is real in the (w,p)-jet and
   is defused in the ζ-jet by the χ^(d−1)/ρ² structure — under (CAP). Theorem G.6 is
   consumed as proven; Corollaries G.8/G.9 are refined, not contradicted.
2. **Attempt 22.** Theorem S.1, Corollary S.2, Lemma B.1, Prop R.2 (the chart) all
   consumed as proven; the corner-consistency check (Lemma Z.1) re-derives the
   x = 0 boundary ODE of its Lemma B.1 at the ζ-level from the *interior* equation —
   a new cross-validation of that twice-verified structure. Observation 6.4's
   exponential calibration extends to the second-derivative level (§7 item 2).
3. **Attempt 21.** Corollary V.4's consumer chain is exactly what Corollary Z.8
   re-conditions; Definition 4.1's û = σ∂ₓw is the object Corollary Z.7 bounds. The
   dictionary S, R (Lemma Z.2) agrees with Theorem V.1's (p₀,p₁,p₂,r₀,r₁,r₂)-display
   after the ζ-substitution (machine A2 = the same identities re-derived a third way).
4. **Attempts 9–20 (staged/spectral, the proven crossing, the realisation
   obstructions).** Untouched: nothing here quantifies over staged families; attempt
   19's kernel and attempt 20's RG-obstructions stand. Attempt 19's multiplicity sits
   off the Markov-realizable branch (attempts 20–21, twice-CONFIRMED each) and is
   therefore not in conflict with a conditional rigidity statement restricted to that
   branch — re-verified directly against RG.1's statement, not assumed.
5. **Attempts 1–8.** Attempt 1 §8.5's original G2 ("belief-monotonicity + a-priori
   gradient bound") is now discharged-at-first-order (rounds 22–23) with the second
   order reduced to (CAP) + classicality; attempt 3's G2-M (no-bluffing propagation)
   remains open and off the critical path; the freed-family blow-ups of attempts 7–8
   concern unrealizable coefficient families (attempt 20) — no contact.
6. **Numerics across the thread.** The new ζ-tables are consistent with every committed
   gradient table: the exponential second-derivative growth lives in the same boundary
   layer, and interior slices stay small — same geometry attempt 3 §6.1 first
   identified and attempt 23 S4 resolved.

---

## 10. Honest self-assessment

### 10.1 What is delivered, at what strength

- **Theorem Z.0, Lemmas Z.1/Z.2/Z.5: PROVEN**, with every algebraic identity
  machine-checked (residuals identically 0; the two independent derivation routes for
  S, R; the corner collapse; the χ^(d−1)-divisibility and denominator structure) and
  the hand decomposition of C0 verified against the machine total derivative on 4·10⁴
  draws (G1).
- **Theorem Z.6: PROVEN** under (REG⁴) + (UC) + (UC″) + (CAP)_c — a conditional a
  priori estimate with explicit, T- and M-independent constants, MC-guarded (G2, G3 at
  two values of c). It is *conditional on (CAP)* and says nothing without it.
- **Corollaries Z.7–Z.9: PROVEN** given the above plus rounds 21–23's twice-CONFIRMED
  results.
- **ζ ≤ 0, boundary-rate tracking, cap decay: NUMERICAL** (grid-converged in the
  stated ranges, honestly bounded).
- **(CAP), classical continuation, the quadratic-family one-sided closure: OPEN**,
  stated precisely (§8.1–8.2).

### 10.2 Where a verifier should push hardest

1. **Theorem Z.0's derivation chain**: re-derive ∂τẐ_i = w_i∂τσ + σ∂τw_i and the
   ∂τσ-solve by hand; confirm the diagonal-principal-part argument (pointwise change of
   dependent variables with shared scalar diffusion); re-run A3/A4/E1 and check the
   on-shell substitution logic (σ → χ(θ¹−θ²) with function values as independent
   symbols eliminates σ — verify this proves on-shell identity).
2. **Lemma Z.5(iii)'s decomposition** — re-derive the product rule on B₁'s three terms
   by hand, in particular ρ_x⁰ and N₂ₓ⁰ (the 1/σ-cancellations via χ/σ = 1/q), and
   re-run G1 (it caught exactly such an error during this round's development: an
   abbreviation-before-differentiation slip in the guard's own machine reference,
   §10.3).
3. **The service bounds (s1)–(s7) and Lemma Z.6a's term-by-term chain** — the
   χ-assignment bookkeeping ((χM/ρ) vs (χ|ζ|) vs (χ|P|/ρ)) is where a slip would hide;
   re-derive (b) and (c) independently; check the mirror argument for C0₂.
4. **Theorem Z.6's case analysis** — the boundary case needs only Lemma Z.1 and
   λ_ζ > 2q_∂²; check K = 4 arithmetic and the Young steps; confirm no step uses a
   lower bound on σ, q, or χ beyond Remark Z.6′'s q > 0 at the evaluation point.
5. **Scope discipline** — the note must nowhere claim (CAP) proven, (REG″) resolved
   unconditionally, G2 closed, or OP-A moved; check §0, §6, §8, §10.
6. **Numerics** — re-run `a24_zeta_numerics.py` (the ζ-diagnostics ride attempt 23's
   verified solver); check the dictionary-residual scaling under refinement; confirm
   the cap-decay reading and that no claim exceeds the resolved τ-ranges.

### 10.3 Honest process notes

- The MC guard's first version abbreviated (θ, β, H₃) to independent symbols *before*
  differentiating, severing the chain rule through the operating points; G1 flagged it
  immediately (O(1) relative error), and the fix (differentiate first, abbreviate
  after) brought agreement to float precision. Recorded because it is exactly the kind
  of slip the guard exists to catch — and because the same wrong move done silently in
  the *analysis* would have produced a wrong C0.
- G1's pass threshold is 10⁻⁴ with observed 10⁻⁵–10⁻⁶: float64 evaluation of large
  rational functions over eight orders of magnitude; not a symbolic zero. The symbolic
  (exact) content is carried by A2/A3/A4/E1/E2b instead.
- The (CAP)-respecting ζ-draws in G2/G3 sample |ζ_i| ≤ c/χ log-uniformly; draws with
  q ≤ 10⁻¹⁰ are skipped (the decomposition divides by q; Remark Z.6′). The estimates
  themselves never evaluate at such points (interior maxima have q > 0).

### 10.4 The one place I would bet against myself

The mirror claim for C0₂ in Lemma Z.6a (same constants by 1 ↔ 2 symmetry): the E2b
machine checks cover C0₂'s structure and G2 tests its bound directly on both models, so
an asymmetry slip would have surfaced — but the *written* term-by-term chain is done for
C0₁ only, and a verifier should write out the C0₂ chain once rather than trust the
symmetry sentence. Secondarily: (REG⁴)'s Schwarz clause at one more derivative is
stated, not derived from (REG°) — deliberately a hypothesis, but its exact minimal form
(what joint continuity of which fourth-order quantities) is the kind of fine print an
adversarial pass should tighten.

---

## 11. Verification checklist for the adversarial pass

1. Re-derive Theorem Z.0 by hand (τ-derivative of (C); the pointwise-Jacobian argument
   for the diagonal principal part; the affine elimination of ∂ₓw). Re-run
   `a24_zhat_system.py` and `a24_zeta_evolution.py`; confirm all residuals/PASSes.
2. Re-derive Lemma Z.1's traces and check the corner collapse against attempt 22
   Lemma B.1's ODEs (∂τζ₁(τ,0) = q₀²ζ₁(τ,0) from the trace formula directly).
3. Re-derive Lemma Z.2 and cross-check S, R against attempt 21 Theorem V.1's display
   (third derivation route).
4. Re-derive Lemma Z.5(iii) (§10.2 item 2) and re-run G1 with a fresh seed.
5. Re-derive the service bounds and Lemma Z.6a (§10.2 item 3); re-run G2/G3, ideally
   with an independent implementation of EX_ζ; push c beyond 2 if desired.
6. Re-derive Theorem Z.6's assembly (§10.2 item 4); check the constants table at both
   benchmark models.
7. Re-run `a24_zeta_numerics.py`; confirm ζ ≤ 0, the trace-tracking ratios, the cap
   decay, and the dictionary residuals; check honesty about unresolved ranges.
8. Consistency sweep §9 against the primary texts (especially: attempt 19/20 —
   confirm the multiplicity-vs-rigidity reconciliation is re-verified here, not
   inherited; attempt 23 §7.2 — confirm "executed and sharpened, not contradicted" is
   accurate).
9. Literature guard: re-run §8.4's searches; check Jackson arXiv:2206.08334 is honestly
   characterized (nearest line, not applicable off-the-shelf, not load-bearing).
10. Scope discipline (§10.2 item 5).

## Citations

- Attempts 1–23 of this thread and their verifications, as cited inline. Load-bearing:
  attempt 23 (Theorem G.6, Lemma G.1, Corollaries G.8/G.9, §7 (REG″), the S4 solver),
  attempt 22 (Theorem S.1, Corollary S.2, Lemma B.1, Prop R.2, (REG°)), attempt 21
  (Theorem V.1, Prop V.3, Definition 4.1, Corollary V.4), attempt 1 (the system; §8.5).
- B. Qiao & J. Zhang, arXiv:2506.12281 ([QZ]) — the model class.
- J. Jackson, *On quasilinear parabolic systems and FBSDEs of quadratic growth*,
  arXiv:2206.08334 — nearest prior art for the type the Ẑ-chart reveals (§8.4; checked
  at abstract level; NOT load-bearing anywhere).
- G. Barles, *Local gradient estimates … by the weak Bernstein's method*,
  arXiv:1705.08673 — scalar Bernstein background (§8.4; not used).
- O.A. Ladyzhenskaya, V.A. Solonnikov, N.N. Uraltseva, *Linear and Quasi-linear
  Equations of Parabolic Type* (AMS 1968) — the classical natural-growth theory the
  type-change connects to (§8.4; background only, no statement used).
