# Problem 4, Attempt 25 — (CAP) for the quadratic family reduces to a level-2 sign invariant: the Q(c,R) chart system collapses to state-only coefficients with drift ±½q², the self-limiting quadratic closes the one-sided bound, and χ|ζ| ≤ c follows from ζ ≤ 0 (or from the weaker ∂_y(Ẑ¹+Ẑ²) ≤ 0) with explicit constants

**Date:** 2026-08-21. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–24. Code (all new this round, in `research/problem4_kyle_back/`):
`a25_quad_chart.py` (P1–P7: the full structural collapse for Q(c,R), verified as exact
rational-function identities with the consistency root eliminated by its closed form —
no abbreviated symbols anywhere → `a25_quad_chart_out.txt`); `a25_cap_numerics.py`
(extended-horizon, extra-model stress test of (CAP), the sign conjecture, the s ≤ 0
invariant, and min D → `a25_cap_ref.txt`, `a25_cap_quad.txt`, `a25_cap_quadB05.txt`,
`a25_cap_asym.txt`).

**Task, as set for this round.** Attempt 24 (twice CONFIRMED) reduced Gap (REG″)'s
quantitative half to Gap (REG‴) = interior C⁴-classicality + the single scalar
hypothesis **(CAP)_c: χ|ζ_i| ≤ c** (ζ_i := ∂ₓẐ_i the operating-point gradient), and its
§8.2 recorded three leads: (1) the quadratic family Q(c,R) first — B_i affine in ζ,
diagonal transport, and the machine-collected quadratic part of C0₁,
2βq·x(1−x)²·ζ₁(ζ₁−ζ₂), *self-limiting at negative minima of the smaller component*;
(2) the sign conjecture ζ_i ≤ 0 (exact on every computed branch); (3) the structural
reading of (CAP) as a chart-gradient bound on the bounded state. The brief: work lead
(1) out rigorously — does the self-limiting structure plus the boundary traces plus a
maximum principle give an honest T-independent a priori bound, i.e. prove (CAP), at
least for Q(c,R)? Assess whether a third Bernstein pair functional or a direct
sign-structure argument is the right tool; stress-test the numerics at longer horizons;
report any outcome honestly.

---

## 0. Summary of results

**Verdict in one paragraph.** (CAP) is **not proven and not refuted**; for attempt 24's
own reference family Q(c,R) it is **reduced, with full proofs and explicit constants,
to a level-2 sign invariant** — and the reduction comes with an exact structural
collapse that removes every obstruction catalogued in rounds 22–24 except one. The
collapse (Theorem Q.1, machine-checked as literal rational-function identities with the
consistency root eliminated by its closed form σ = 2χβ/(1+χβM)): for Q(c,R) the three
a24 weights coincide (ρ = N₁ = N₂), B_i loses its denominators, and in the logit chart
the state system is exactly **∂τẐ_i = ½q²(∂_y² ± ∂_y)Ẑ_i − 2σX̄** with *state-only*
coefficients q = βD, σX̄ = ½β²χD(Σ − χ′D) — no w, no ρ, no gradient in any coefficient;
moreover β enters only as an overall β², so **the entire capped-quadratic family is one
system up to time rescaling** (numerically confirmed: the Q(2,4) branch at τ ∈ {2,4,6}
reproduces Q(1,3) at τ ∈ {0.5,1,1.5} to all printed digits). At the gradient level
(Lemma Q.2) the only surviving nonlinearity is the rank-one quadratic ±qβδ·η_i
(η_i = χζ_i = ∂_yẐ_i, δ = η₁−η₂), favorable at negative minima of the smaller
component — attempt 24 §8.2's self-limiting observation, now an exact sign fact — and
the source F = −2∂_y(σX̄) is *linear* in η with coefficients bounded by model constants
alone. On this structure: **Theorem Q.3 (PROVEN): if ζ_i ≤ 0 on [0,T] ((SGN₂), the
level-2 sign conjecture, exact on every branch ever computed), then χ|ζ_i| ≤
⅝e^{8β²τ}** — (CAP) with explicit, T- and branch-independent constants; **Theorem Q.4
(PROVEN): the strictly weaker single-scalar hypothesis s = ∂_y(Ẑ¹+Ẑ²) ≤ 0 ((MON_Σ))
already suffices**, via a third Bernstein pair functional Ψ = ½(η₁²+η₂²) whose cubic
term is exactly qβδ²s (χ|ζ_i| ≤ √2e^{8.5β²τ}). Unconditionally (no sign input):
**Proposition Q.6** — χ|ζ| ≤ Ȳ(τ) with Ȳ explicit (tan-form), giving (CAP) on the
explicit window τ < 0.2243/β², which calibrates precisely what the sign invariant is
worth; and **Corollary Q.7** — under either sign hypothesis the chart diffusion is
uniformly parabolic a priori (min D ≥ [½ + (5/64)(e^{8β²τ}−1)]^{−1}), so interior
degeneracy provably cannot precede sign loss. The failure map narrows again (Corollary
Q.5): for Q(c,R) an OP-A counterexample through G2 must lose interior C⁴-classicality
with all level-0/1/2 quantities tame, or must first make the single scalar field
s = ∂_yΣ positive somewhere — (F2‴), strictly narrower than Z.9's chart-gradient
blow-up. **What is NOT proven:** (SGN₂) and (MON_Σ) themselves — the touching
obstructions are located exactly (§7): for (SGN₂) the quadratic *vanishes* at a touch
and the obstruction is one unsigned linear source functional Ω₁ (even no-bluffing does
not sign it); for (MON_Σ) the obstruction is quadratic (4qβη₁² at the touch) — so the
weaker hypothesis is the harder invariant, and (SGN₂) is the recommended target.
General H remains open at every step where H₃ ≠ 0 enters (§7.4). Numerics
(boundary-layer-resolved, three resolutions, honest convergence): horizons *doubled*
(reference to τ = 8, Q(1,3) to τ = 2.5 ≙ Q(c,R) to 2.5c²) and a new asymmetric
H₃ ≠ 0 model added; on every branch ζ_i < 0 strictly, s < 0, max χ|ζ| decays
(0.442 → 0.248 over τ = 1 → 8 reference; 0.378 → 0.243 over τ = 0.5 → 2.5 quad),
trace-tracking ratios → 1, min D decays but decelerates (0.573 at τ = 8 reference; one
deep-tail float artifact in the naive ζ-sign probe diagnosed and neutralized with a
dedicated probe script). **(CAP), Gap G2, and OP-A
remain open; nothing in attempts 1–24 is refuted.**

Item by item:

1. **(Theorem Q.1 — the Q(c,R) collapse; PROVEN, machine-checked P1/P2/P4/P7.)**
   ρ = N₁ = N₂; B₁ = σq(1−x)ζ₁ − 2σX̄ (mirror B₂); the chart system with drift exactly
   ±½q²; state-only coefficients; the (D,Σ) form with damping −2β²χD(Σ−χ′D); the
   β²-time-rescaling.
2. **(Lemma Q.2 — the η-evolution; PROVEN, machine-checked P3/P5/P6.)** The exact
   η-, δ-, s-, and φ-equations; the quadratic's sign structure; |F| ≤
   ½β²(5 + 4|η₁| + 4|η₂|); the invariant L¹ mass ∫ζ_i dx = −2.
3. **(Theorem Q.3 — (SGN₂) ⟹ (CAP); PROVEN, the round's first headline.)**
   χ|ζ| ≤ ⅝e^{8β²τ}, T- and branch-free constants.
4. **(Theorem Q.4 — (MON_Σ) ⟹ (CAP); PROVEN, the round's second headline.)** The
   third Bernstein functional; cubic = qβδ²s ≤ 0; χ|ζ| ≤ √2e^{8.5β²τ}.
5. **(Corollary Q.5, Proposition Q.6, Corollary Q.7; PROVEN.)** Failure ordering
   (F2‴); the unconditional tan-barrier window τ < 0.2243/β²; the a priori
   uniform-parabolicity bound.
6. **(The obstructions; OPEN, precisely located.)** Ω₁ at an (SGN₂)-touch (linear,
   unsigned, not closed by no-bluffing); 4qβη₁² at a (MON_Σ)-touch (quadratic); the
   φ-route's single unbounded collar coefficient.
7. **(Numerics; NUMERICAL.)** All invariants hold at doubled horizons and on an
   asymmetric model; caps decay; the rescaling guard passes to 5 digits.

**Nothing in attempts 1–24 or their verifications is refuted.** Attempt 24's leads are
executed: lead 1 (self-limiting closure) is now a theorem *conditional on the sign*,
with the unconditional residue quantified (Proposition Q.6); lead 2 (the sign
conjecture) is confirmed as the true load-bearing open statement and split into a
weaker sufficient form; lead 3's Bernstein-with-multiplier idea is realized as the
φ-conjugation (Lemma Q.2(iv)), and its failure point is now a diagnosis, not a
mystery. **OP-A remains open in both directions.**

---

## 1. Target and standing frame

### 1.1 What is to be proven, read from source

Attempt 24 §8.1, Gap (REG‴): for admissible H ((UC), (UC″)) and each T < ∞, show
(i) the maximal (REG⁴)-classical branch has τ_max > T, and (ii) **(CAP)**:
sup_{[0,T]} ‖χ·∂ₓẐ(τ,·)‖_∞ < ∞ — with the qualification, made explicit there, that
the honest content of (ii) is an **a priori** bound with branch-independent constants
(under (REG°) on a *closed* [0,T], continuity of ζ up to the boundary — Lemma Z.1 —
makes sup χ|ζ| < ∞ trivial by compactness; what a continuation argument needs, and what
Theorem Z.6 consumes as the constant c in its λ_ζ, is a bound that does not degenerate
as τ approaches a putative τ_max). This round attacks (ii) in that a priori sense and
does not resolve (i).

### 1.2 Standing objects and hypotheses

All notation as in attempts 22–24 §1: N = 2, v = (+1, −1), χ = x(1−x), χ′ = 1 − 2x,
A₁ = 2(1−x), A₂ = −2x, Ẑ_i = A_i + w_iσ, θ^i = ∂zH(Ẑ_i), β^i = ∂²H(Ẑ_i), q = θ¹ − θ²,
σ = χq, X̄ = xθ¹ + (1−x)θ², ρ = 1 − χ(β¹w₁ − β²w₂), M = w₂ − w₁ ≥ 0, ζ_i = ∂ₓẐ_i.
New this round (chart variables; y = logit(x), ∂_y = χ∂ₓ):

> **η_i := ∂_yẐ_i = χζ_i** (the (CAP) integrand), **δ := η₁ − η₂ = ∂_yD**,
> **s := η₁ + η₂ = ∂_yΣ**, with **D := Ẑ¹ − Ẑ² ∈ (0,2]**, **Σ := Ẑ¹ + Ẑ²**,
> **Z̄ := xẐ¹ + (1−x)Ẑ² = ½(Σ − χ′D)**.

Used as proven (all twice-CONFIRMED): Theorem S.1/(SGN), Corollary S.2, Lemma B.1
(attempt 22); Lemma G.1 (Mσ = 2 − D < 2, Ẑ_i ∈ [−2,2], ρ ≥ 1 + β₀χM), Theorem G.6
(attempt 23); Theorem Z.0 (the Ẑ-system with B_i explicit), Lemma Z.1 (traces of ζ),
Lemma Z.2 (dictionary), Lemma Z.5 (ζ-evolution), Theorem Z.6 (second Bernstein under
(REG⁴) + (CAP)) (attempt 24). Standing regularity: **(REG⁴)** as attempt 24 §1.2
defines it, with the same Schwarz clause one level up in the chart (∂τη_i = ∂_y∂τẐ_i
interior — supplied by the same hypothesis, since ∂_y = χ∂ₓ with χ τ-independent).

**The family.** Q(c,R): H(z) = z²/(2c) for |z| ≤ R, extended linearly (capped), with
**R > 2** and **β := 1/c = ∂²H on [−R,R]**. By Lemma G.1(ii) the operating points stay
in [−2,2] ⊂ (−R,R), so along any (REG°) branch the cap is *provably inactive*:
θ^i = βẐ_i, β¹ = β² = β, H₃ = H₄ = 0 at every point the equations ever evaluate.
Reference instance Q(1,3) (attempt 21's seed family; β = 1, q₀ = ∂zH(2) = 2β = 2).
(UC) holds with β₀ = L₁ = β; (UC″) with L₃ = L₄ = 0.

### 1.3 Initial and boundary data at the η-level (from Lemma Z.1)

η_i = χζ_i extends continuously to [0,T]×[0,1] with

> η_i(0,·) = −2χ ∈ [−½, 0];  η_i(τ,0) = η_i(τ,1) = 0 (χ = 0, ζ_i bounded on the
> lines);  hence δ(0,·) = 0, s(0,·) = −4χ ∈ [−1, 0], and δ = s = 0 on the lines.

Also D(0,·) ≡ 2, D(τ,0) = D(τ,1) = 2 (Lemma B.1 values), Σ(0,·) = 2χ′,
Σ(τ,0) = 2, Σ(τ,1) = −2.

---

## 2. Theorem Q.1 — the quadratic-family collapse (PROVEN, machine-checked P1–P2, P4, P7)

**Theorem Q.1.** For Q(c,R) (R > 2), along any (REG°) branch, on (0,T)×(0,1):

(i) **ρ = N₁ = N₂ = 1 + χβM** (the three a24 weights coincide), and Theorem Z.0's
B_i collapse to the denominator-free closed forms

> **B₁ = σq(1−x)ζ₁ − 2σX̄,  B₂ = −σqxζ₂ − 2σX̄**  (h ≡ 0);

(ii) **(the chart collapse)** in the logit chart the Ẑ-system is *exactly*

> **(Ẑ_y)  ∂τẐ₁ = ½q²(∂_y² + ∂_y)Ẑ₁ − 2σX̄,  ∂τẐ₂ = ½q²(∂_y² − ∂_y)Ẑ₂ − 2σX̄**,

i.e. the first-order coefficients are ±½q² *with no remainder*: the x-form coefficient
q²(1−x) of ζ₁ recombines with the chart's χ′-correction via (1−x) − ½χ′ = ½ (mirror:
x + ½χ′ = ½). Moreover **every coefficient is an explicit smooth function of (x, Ẑ¹, Ẑ²)
alone**: q = βD, σX̄ = ½β²χD(Σ − χ′D). The system (Ẑ_y) is a diagonal quasilinear
parabolic system with *state-only* (solution-dependent, gradient-independent,
w-independent) coefficients and state confined to the compact square [−2,2]²;

(iii) **(the (D,Σ) form)** equivalently

> **∂τD = ½q²(∂_y²D + ∂_yΣ)** (the source cancels identically), and
> **∂τΣ = ½q²(∂_y²Σ + ∂_yD) − 2β²χD(Σ − χ′D)** — the source is a *damping* of Σ
> toward the profile χ′D, with rate 2β²χD ≥ 0;

(iv) **(time-rescaling)** β enters the right-hand side of (Ẑ_y) only as an overall
factor β²: the map τ ↦ β²τ carries the Q(c,R) branch to the Q(1,R) branch. **The
capped-quadratic family is a single system up to time rescaling**; in particular any
per-family statement about (CAP)/signs needs to be proven only at β = 1, and any
numerical table for Q(1,3) at horizon τ is a table for Q(c,R) at horizon c²τ.

*Proof.* (i): β¹ = β² = β makes ρ = 1 − χβ(w₁ − w₂) = 1 + χβM = N₁ = N₂ (definitions,
attempt 24 §4(iii)); substituting N_i/ρ = 1 and H₃ = 0 into Theorem Z.0's closed forms
gives the display. Machine check (P1): the full jet derivation of B_i (the a24 route:
B_i = w_i∂τσ + σ∂τw_i − ½σ²∂ₓ²Ẑ_i with the implicit solves for ∂ₓσ, ∂ₓ²σ, ∂τσ
substituted), evaluated fully on-shell using the *closed-form* consistency root of the
quadratic family, σ = 2χβ/(1 + χβM) (solve σ = χβ(Ẑ¹−Ẑ²) = χβ(2 − Mσ)) — residuals
identically 0 for both components. Note the check is stronger than a24's E1: no
abbreviation of (θ, β) into independent symbols anywhere; every identity in this round
is a literal rational-function identity in (x, β, w-jet).

(ii): ∂ₓ = (1/χ)∂_y gives ∂ₓ² = (1/χ²)(∂_y² − χ′∂_y); hence
½σ²∂ₓ²Ẑ₁ = ½q²∂_y²Ẑ₁ − ½q²χ′η₁, and B₁'s affine term is σq(1−x)ζ₁ = q²(1−x)η₁, so the
total ∂_y-coefficient is q²[(1−x) − ½χ′] = ½q² (and −q²[x + ½χ′]·(−1)-mirror = −½q²).
State-onlyness: q = θ¹ − θ² = β(Ẑ¹−Ẑ²) = βD and X̄ = βZ̄ with Z̄ = xẐ¹ + (1−x)Ẑ² =
½(Σ − χ′D); the w-dependence of Theorem Z.0's general B_i enters only through h (≡ 0
here) and N_i/ρ (≡ 1 here) — it cancels *identically* for this family. Machine check
(P2): both chart identities, residuals 0.

(iii): sum and difference of (Ẑ_y); the −2σX̄ sources cancel in the difference and add
in the sum; σX̄ = χq·X̄ = β²χD·Z̄ = ½β²χD(Σ − χ′D). Machine check (P4): both residuals 0.

(iv): by (ii)–(iii) every term of the right-hand side is β² times an expression in
(x, Ẑ-jet) free of β. Machine check (P7): residual 0. The numerical guard: the Q(2,4)
branch (β = ½) at τ ∈ {2,4,6} reproduces the Q(1,3) branch at τ ∈ {0.5,1,1.5} to all
printed digits (§8, `a25_cap_quadB05.txt` vs. attempt 24's committed Q(1,3) table). ∎

**Remark Q.1′ (what (ii) upgrades).** Attempt 24 Remark Z.0′ noted that in general the
autonomous reading w_i = (Ẑ_i − A_i)/σ is singular at σ = 0 and was avoided by keeping
the (x, w, ζ)-representation. For Q(c,R) the singular reading is unnecessary: the
w-dependence cancels *before* any substitution, and (Ẑ_y) is an honest quasilinear
system in the state alone. Every obstruction catalogued in attempts 22 §6.3 / 23 §8.2 /
24 §8.4 ("shared diffusion depending on both components' gradients through an implicit
scalar equation") is *absent* for this family; what remains nonstandard is exactly two
features: the diffusion ½q² = ½β²D² degenerates where D → 0 (numerically D stays well
away from 0 — §8 — and Corollary Q.7 gives a conditional a priori lower bound), and the
first-order coefficients ±½q² differ between the components (which is what produces the
quadratic self-interaction at the η-level, §3).

---

## 3. Lemma Q.2 — the η-evolution and its conjugates (PROVEN, machine-checked P3, P5–P6)

**Lemma Q.2.** For Q(c,R) under (REG⁴), on (0,T]×(0,1), with all derivatives in y
(∂_y = χ∂ₓ) and F defined below:

> **(η)  ∂τη₁ = ½q²∂_y²η₁ + (½q² + qβδ)∂_yη₁ + qβδ·η₁ + F,**
> **∂τη₂ = ½q²∂_y²η₂ + (qβδ − ½q²)∂_yη₂ − qβδ·η₂ + F,**
>
> **F := −2∂_y(σX̄) = −2β²χ·[ χ′DZ̄ + χD² + (Z̄ + xD)·η₁ + ((1−x)D − Z̄)·η₂ ].**

Structural facts, each load-bearing below:

(i) **(the quadratic terms)** the only superlinear-in-gradient terms are ±qβδ·η_i,
with δ = η₁ − η₂; at a point where η_i is the *smaller* component and is negative,
±qβδη_i ≥ 0 for the respective i — the self-limiting sign attempt 24 §8.2 recorded,
now exact at the η-level (this is the same term as the machine-collected quadratic part
of C0₁, 2βq·x(1−x)²ζ₁(ζ₁−ζ₂), re-checked this round: P6 — cubic part identically 0,
quadratic part exactly as recorded);

(ii) **(the source is linear in η with state-only bounded coefficients)** using only
Lemma G.1's confinement (D ∈ (0,2], |Z̄| ≤ 2, since Z̄ ∈ conv{Ẑ¹,Ẑ²} ⊂ [−2,2]) and
χ ≤ ¼, |χ′| ≤ 1:

> **|F| ≤ 2β²χ·[5 + 4|η₁| + 4|η₂|] ≤ ½β²·[5 + 4|η₁| + 4|η₂|];**

no occurrence of w, M, or ρ survives in (η) — the exponentially growing quantities are
gone from the equation, not merely capped;

(iii) **(difference and sum)** subtracting and adding:

> **∂τδ = ½q²∂_y²δ + qβδ·∂_yδ + ½q²∂_ys + qβδ·s** (source-free: F cancels;
> Burgers-type in δ, driven only by s), and
> **∂τs = ½q²∂_y²s + qβδ·∂_ys + ½q²∂_yδ + qβδ² + 2F**;
> with δ(0,·) = 0: δ is generated by s alone;

(iv) **(the conjugate variables kill the zeroth order)** with **φ₁ := e^yη₁ = x²ζ₁**
and **φ₂ := e^{−y}η₂ = (1−x)²ζ₂** (bounded: φ₁ → 0 at y → −∞, φ₁ → ζ₁(τ,1) = −2 at
y → +∞; mirror for φ₂):

> ∂τφ₁ = ½q²∂_y²φ₁ + (qβδ − ½q²)∂_yφ₁ + e^yF,
> ∂τφ₂ = ½q²∂_y²φ₂ + (qβδ + ½q²)∂_yφ₂ + e^{−y}F,

with **no zeroth-order term** (the operators ∂_y² ± ∂_y are conjugate to divergence
form: ∂_y² + ∂_y = e^{−y}∂_y(e^y∂_y)), and e^{±y}F again linear in η with bounded
coefficients except for a single entry (the ((1−x)D − Z̄)-term against φ₂ in e^yF)
whose coefficient is unbounded near x = 1 — recorded because §7 uses this to locate
where the unconditional argument fails;

(v) **(mass)** ∫₀¹ ζ_i dx = Ẑ_i(τ,1) − Ẑ_i(τ,0) = −2 for all τ (Lemma B.1 values):
the second-derivative level carries a τ-invariant L¹ charge; under ζ_i ≤ 0 this reads
‖ζ_i(τ,·)‖_{L¹} = 2 — all growth of ζ is concentration, not mass creation (the
structural reading of §8's trace-tracking).

*Proof.* (η): differentiate (Ẑ_y) in y ((REG⁴)'s Schwarz clause), using
∂_y(½q²) = qβδ (q = βD, ∂_yD = δ) and ∂_y²Ẑ_i = ∂_yη_i:
∂τη₁ = ½q²(∂_y²η₁ + ∂_yη₁) + qβδ(∂_yη₁ + η₁) − 2∂_y(σX̄), and regroup (mirror for η₂).
The F-display: ∂_y(σX̄) = ∂_y(β²χDZ̄) by the product/chain rule with ∂_yχ = χχ′,
∂_yx = χ, ∂_yD = δ, ∂_yZ̄|_{expl} = χD (from Z̄ = xẐ¹ + (1−x)Ẑ² at frozen state), and
the state chain ∂_{Ẑ¹}, ∂_{Ẑ²} contributing (Z̄ + xD)η₁-type terms after collecting
via D, Z̄. Machine check (P3): the claimed right-hand sides, converted to x-form
(∂_yη = χ∂ₓη, ∂_y²η = χ(χ′∂ₓη + χ∂ₓ²η)) and expressed in the w-jet, equal χ·Dₓ(∂τẐ_i)
identically on-shell (the full total-derivative route, third implicit solve σ‴
included) — residuals 0, both components. (i): sign inspection; q ≥ 0 (Corollary S.2),
β > 0; if η₁ ≤ η₂ and η₁ < 0 then δ ≤ 0 and qβδη₁ ≥ 0; mirror. P6 re-derives the
collected C0₁ for this family from the closed B₁: cubic ≡ 0, quadratic
= 2βq·x(1−x)²·ζ₁(ζ₁ − ζ₂); multiplying by the η-conversion χ and rewriting
χ²ζ₁(ζ₁−ζ₂) = η₁(η₁−η₂) exhibits (i) as the same fact. (ii): triangle inequality on
the bracket with |χ′DZ̄| ≤ 4, χD² ≤ 1, |Z̄ + xD| ≤ 4, |(1−x)D − Z̄| ≤ 4. (iii):
add/subtract; δ(0,·) = ∂_y(D(0,·)) = ∂_y2 = 0. (iv): φ₁ = e^yη₁, ∂_yη₁ + η₁ =
e^{−y}∂_yφ₁, so ∂τφ₁ = e^y∂_y[½q²e^{−y}∂_yφ₁] + e^yF = the display; boundedness of φ₁
from Lemma Z.1 (φ₁ = x²ζ₁ with ζ₁ continuous up to the boundary); e^yχ = x² ≤ 1 keeps
e^yF's constant and η₁-coefficients bounded (x²·xη₁ = χ·(xφ₁·…) — the collected forms
are printed in §7). Machine check (P5): both φ-identities, residuals 0. (v):
fundamental theorem of calculus in x plus Lemma B.1's pinned corner values
(Ẑ₁: 2 → 0, Ẑ₂: 0 → −2). ∎

**Remark Q.2′ (where the 24-round difficulty now sits, in one sentence).** In (η) the
*entire* remaining nonlinearity is the rank-one quadratic ±qβδη_i with bounded
coefficient qβ ≤ 2β², favorable at negative minima of the smaller component and
unfavorable at positive maxima of the larger one — so everything turns on whether the
solution can develop a *positive* η-region of macroscopic size, which is precisely the
level-2 sign question, and §§4–5 make that reduction exact.

---

## 4. Theorem Q.3 — (SGN₂) ⟹ (CAP) for Q(c,R), with explicit constants (PROVEN)

The level-2 sign conjecture, stated as a hypothesis (attempt 24 §7 item 1 and §8.2
item 2; numerically exact on every branch ever computed, §8):

> **(SGN₂):  ζ_i(τ,x) ≤ 0 on [0,T]×[0,1], i = 1, 2** (equivalently η_i ≤ 0:
> both operating points are spatially nonincreasing; equivalently monotone rates,
> ∂ₓθ^i = β^iζ_i ≤ 0).

**Theorem Q.3.** Let the Q(c,R) branch (R > 2) satisfy (REG⁴) and (SGN₂) on [0,T].
Then, pointwise,

> **χ|ζ_i(τ,x)| = |η_i(τ,x)| ≤ ⅝·e^{8β²τ}** on [0,T]×[0,1] —

i.e. **(CAP)_c holds with c = c(T) = ⅝e^{8β²T}**, a priori (constants depend on β
only — not on T through anything but the exponential, not on the branch, not on any
gradient norm). In particular Theorem Z.6 and Corollaries Z.7–Z.9 apply on [0,T] with
this c, and the quantitative half of Gap (REG‴) is discharged for this family
conditional on (REG⁴) + (SGN₂).

*Proof.* Set λ := 8β² and, on Q̄ := [0,τ̄]×[0,1] for fixed τ̄ ∈ (0,T], define
φ := e^{−λτ}·max(−η₁, −η₂) — continuous on the compact Q̄ (Lemma Z.1 gives continuity
of η_i up to the boundary; the max of two continuous functions is continuous). Let
N̄ := max_{Q̄} φ, attained at (τ₀, x₀), and let i₀ achieve the max of (−η_i) there. If
N̄ ≤ ½ there is nothing to prove beyond the display (⅝ ≥ ½). Assume N̄ > ½ > 0.
Three cases.

**(a) τ₀ = 0.** φ = max(2χ, 2χ) ≤ ½ — excluded by N̄ > ½.

**(b) x₀ ∈ {0,1}.** η_i = 0 there (§1.3): φ = 0 — excluded.

**(c) τ₀ > 0, x₀ ∈ (0,1).** At (τ₀,x₀): −η_{i₀} = e^{λτ₀}N̄ > 0, and
−η_{i₀} ≥ −η_j at the same point, i.e. **η_{i₀} ≤ η_j ≤ 0**: i₀ is the smaller
component. Take i₀ = 1 (the case i₀ = 2 is the mirror). Since x ↦ −η₁(τ₀,x) has an
interior maximum at x₀: ∂ₓη₁ = 0 (hence ∂_yη₁ = χ∂ₓη₁ = 0) and ∂ₓ²η₁ ≥ 0 (hence
∂_y²η₁ = χ²∂ₓ²η₁ + χχ′∂ₓη₁ = χ²∂ₓ²η₁ ≥ 0); and the max of τ ↦ φ(τ, x₀) at τ₀ > 0
gives ∂τ(−η₁) ≥ λ(−η₁) at the point (left derivative if τ₀ = τ̄; (REG⁴) supplies the
interior differentiability). Evaluate Lemma Q.2's (η) at the point:

> ∂τ(−η₁) = −½q²∂_y²η₁ − (½q² + qβδ)·∂_yη₁ − qβδη₁ − F
> ≤ 0 − 0 − qβδη₁ + |F|.

Since i₀ = 1 is the smaller component and η₁ < 0: δ = η₁ − η₂ ≤ 0, so
qβδη₁ ≥ 0 and −qβδη₁ ≤ 0 — the quadratic term is *dropped with the favorable sign*
(Lemma Q.2(i); this is the self-limiting closure). By Lemma Q.2(ii) and
|η_j| ≤ |η₁| = −η₁ at the point (both are in [η₁, 0]):

> λ(−η₁) ≤ |F| ≤ ½β²[5 + 8(−η₁)] = (5/2)β² + 4β²·(−η₁),

so (λ − 4β²)(−η₁) ≤ (5/2)β², i.e. −η₁(τ₀,x₀) ≤ (5/2)/4 = ⅝ (λ = 8β²). Hence
N̄ = e^{−λτ₀}(−η₁) ≤ ⅝.

In all cases N̄ ≤ ⅝; τ̄ was arbitrary, and −η_i ≤ e^{λτ}·N̄ gives the display (the
lower bound η_i ≤ 0 is (SGN₂) itself). ∎

**Remark Q.3′ (sharpness of the form, not the constants).** The measured branch values
are far better — χ|ζ| ≤ ½ with the max *decaying* in τ (§8) — so the exponential is
not sharp; but the *form* is exactly what Gap (REG‴)(ii) requires ("any finite value"),
and no step used a norm of the branch. With λ = 12β² the same proof yields the
alternative bound ½·e^{12β²τ} (interior case then gives 5/16 ≤ ½, so the initial data
dominate): the cap constant can be traded against the rate. Nothing in the proof uses
ellipticity, a lower bound on q or D, or the transport size — the drift coefficients
are never bounded, only evaluated against ∂ₓη = 0 at the extremum (this matters: qβδ
contains η itself, and bounding it would be circular).

**Remark Q.3″ (why this is the honest execution of attempt 24's lead 1).** Attempt 24
§8.2 asked whether the self-limiting quadratic "combined with the boundary traces and a
maximum principle directly on ζ (or χζ) gives an honest T-independent a priori bound".
Answer, precisely: on the *negative* side, yes — and with (SGN₂) the negative side is
the whole problem, so (CAP) follows. Without (SGN₂) the same machinery gives only the
short-horizon unconditional bound of §6 (Proposition Q.6), and the obstruction is
located exactly at the positive maxima (§7). The "missing half" attempt 24 flagged
("the upper bound … a T.1-style mechanism … is plausible but not found") is thus
confirmed to be exactly the sign conjecture, not a smaller technicality.

---

## 5. Theorem Q.4 — the weaker hypothesis: s ≤ 0 ⟹ (CAP) (PROVEN)

The pair functional route (the task's "third Bernstein" question) needs strictly less
than (SGN₂): only the *sum* invariant

> **(MON_Σ):  s(τ,x) = ∂_y(Ẑ¹ + Ẑ²)(τ,x) ≤ 0 on [0,T]×[0,1]**

(the aggregate operating point Σ = Ẑ¹ + Ẑ² is spatially nonincreasing in the chart).
(SGN₂) ⟹ (MON_Σ) trivially (s = η₁ + η₂); the converse fails pointwise (one η_i may be
positive where the other is more negative), so (MON_Σ) is a genuinely weaker, *single
scalar* hypothesis.

**Theorem Q.4.** Let the Q(c,R) branch (R > 2) satisfy (REG⁴) and (MON_Σ) on [0,T].
Then, with Ψ := ½(η₁² + η₂²):

> **Ψ ≤ e^{17β²τ}**, hence **χ|ζ_i| ≤ √2·e^{8.5·β²τ}** on [0,T]×[0,1] —

again explicit, T- and branch-independent constants: **(CAP) holds under (MON_Σ)**.

*Proof.* From Lemma Q.2's (η), multiplying by η_i and summing:

> ∂τΨ = ½q²(∂_y²Ψ − |∂_yη|²) + qβδ·∂_yΨ + ½q²(η₁∂_yη₁ − η₂∂_yη₂)
> + qβδ²·s + F·s,

using η₁²−η₂² = δ·s for the quadratic terms and collecting the drifts into the common
qβδ∂_yΨ plus the mismatch ½q²(η₁∂_yη₁ − η₂∂_yη₂) (the two components' drifts differ by
the sign of ½q²). Fix τ̄, weight φ := e^{−λτ}Ψ with λ := 17β², maximize over
[0,τ̄]×[0,1]. Case τ₀ = 0: Ψ(0,·) = 4χ² ≤ ¼. Case x₀ ∈ {0,1}: Ψ = 0. Interior case:
∂ₓΨ = 0 (so ∂_yΨ = 0 and η₁∂_yη₁ = −η₂∂_yη₂), ∂ₓ²Ψ ≤ 0 (so ∂_y²Ψ = χ²∂ₓ²Ψ ≤ 0),
∂τΨ ≥ λΨ. Then, writing X := |∂_yη| and |η| := √(2Ψ):

- diffusion: ½q²∂_y²Ψ ≤ 0, and the good term −½q²X² is kept;
- transport: qβδ·∂_yΨ = 0 (whatever the size of qβδ — never bounded);
- drift mismatch: |½q²(η₁∂_yη₁ − η₂∂_yη₂)| = |q²η₁∂_yη₁| ≤ q²|η|X
  ≤ ½q²X² + ½q²·|η|² = ½q²X² + q²·2Ψ·(½)·… precisely: Young ab ≤ ½a² + ½b² with
  a = X, b = |η| gives q²|η|X ≤ ½q²X² + ½q²·2Ψ; the first summand cancels the good
  term *exactly*, the second is ≤ 4β²·Ψ (q = βD ≤ 2β);
- cubic: qβδ²·s ≤ 0 by **(MON_Σ)** — dropped (this is the only place the hypothesis
  enters);
- source: |F·s| ≤ ½β²(5 + 8√Ψ)·2√Ψ ≤ β²(5√Ψ + 8Ψ) ≤ (5/2)β² + (21/2)β²Ψ
  (Lemma Q.2(ii) with 4(|η₁|+|η₂|) ≤ 8√Ψ, |s| ≤ 2√Ψ, and 5√Ψ ≤ 5/2 + (5/2)Ψ).

Total: λΨ ≤ (5/2)β² + (29/2)β²Ψ, and λ = 17β² forces Ψ(τ₀,x₀) ≤ 1. Hence
e^{−λτ}Ψ ≤ max(¼, 1, 0) = 1 throughout. ∎

**Remark Q.4′ (the reduction landscape after this round).** For Q(c,R):

> **(CAP) ⟸ (MON_Σ) ⟸ (SGN₂)**, all three exact on every computed branch (§8);
> (CAP) unconditionally on an explicit short horizon (Proposition Q.6);
> the first-failure ordering of Corollary Z.9 refines to: on the maximal
> (REG⁴)-branch of Q(c,R), σ∂ₓ²u can blow up only *after* the single scalar
> s = ∂_yΣ first becomes positive somewhere (Corollary Q.5).

The 25-round-old quantitative gap is now, for this family, a question about the *sign
of one scalar field* with source-free-at-touching structure (§7) — not about any norm.

---

## 6. Unconditional results: failure ordering, the short-horizon cap, and the a priori D-lower bound

**Corollary Q.5 (failure ordering for Q(c,R); PROVEN given §§4–5 and rounds 22–24).**
Let a Q(c,R) branch be maximal (REG⁴)-classical on [0, τ_max), τ_max < ∞, and let
τ_s := sup{ τ̄ ≤ τ_max : s ≤ 0 on [0, τ̄]×[0,1] } (τ_s > 0 by continuity and
s(0,·) = −4χ; τ_s = τ_max on every computed branch). Then on [0, τ_s): (CAP) holds
with Theorem Q.4's constants, hence ‖σ∂ₓ²u‖_∞, ‖ζ‖-weighted, S, R are all bounded by
explicit exponentials (Corollary Z.7 with c = √2e^{8.5β²τ_s}), gradients are bounded
(Theorem G.6), signs hold (Theorem S.1), and the diffusion is uniformly parabolic in
the chart (Corollary Q.7 below). Consequently the surviving first-failure channels for
this family are exactly:

> (F1) loss of interior C⁴-classicality with *every* level-0/1/2 quantity provably
> tame up to it, or
> (F2‴) **the single scalar field s = ∂_y(Ẑ¹+Ẑ²) becomes positive somewhere before
> τ_max** —

strictly narrower than Corollary Z.9's (F2) (chart-gradient blow-up): a chart-gradient
blow-up without prior sign loss of s is impossible for Q(c,R).

**Proposition Q.6 (unconditional short-horizon (CAP); PROVEN).** For any Q(c,R) branch
with (REG⁴) on [0,T] — *no sign hypothesis* — let a := √(3/2), φ₀ := arctan(2/a)
≈ 1.02133, and

> **Ȳ(τ) := (a/2)·tan(2aβ²τ + φ₀) − ½**, defined while 2aβ²τ + φ₀ < π/2, i.e. for
> **τ < τ_∞(β) := (π/2 − φ₀)/(2aβ²) ≈ 0.22432/β²**.

Then χ|ζ_i(τ,x)| ≤ Ȳ(τ) for all τ ∈ [0, min(T, τ_∞(β))). (Ȳ(0) = ½; Ȳ ≤ 1 up to
τ ≈ 0.06608/β².) In particular (CAP)_c holds unconditionally with c = Ȳ(T) on any
horizon T < τ_∞(β), and — by Corollary Z.8 — the kernel-triviality conclusion for the
Q(c,R) branch needs only (REG⁴) + branch existence on such horizons.

*Proof.* Ȳ solves Ȳ′ = β²(4Ȳ² + 4Ȳ + 5/2), Ȳ(0) = ½ (complete the square:
4Ȳ² + 4Ȳ + 5/2 = 4(Ȳ+½)² + a²; u := Ȳ + ½ gives u′ = β²(4u² + a²), u(0) = 1). Fix
ε > 0 and let Ȳ_ε solve the same ODE with right-hand side +ε and Ȳ_ε(0) = ½ + ε; then
Ȳ_ε > Ȳ and Ȳ_ε ↓ Ȳ pointwise as ε ↓ 0 on compacts of [0, τ_∞). Claim:
max_i |η_i| < Ȳ_ε on [0, τ̄] for every τ̄ < the blow-up time of Ȳ_ε. If not, let
τ₀ := inf{τ : max_{x,i}|η_i(τ,x)| ≥ Ȳ_ε(τ)}; τ₀ > 0 (at τ = 0: ½ < ½ + ε) and the
infimum is attained at some interior x₀ (boundary: |η| = 0), component i₀, with either
η_{i₀} = +Ȳ_ε(τ₀) or η_{i₀} = −Ȳ_ε(τ₀). Positive case: x₀ is an interior spatial max
of η_{i₀} (η_{i₀} ≤ Ȳ_ε(τ₀) everywhere at τ₀), so ∂ₓη_{i₀} = 0, ∂ₓ²η_{i₀} ≤ 0,
∂_y²η_{i₀} = χ²∂ₓ²η_{i₀} ≤ 0; and η_{i₀}(τ, x₀) − Ȳ_ε(τ) < 0 for τ < τ₀, = 0 at τ₀
gives ∂τη_{i₀} ≥ Ȳ_ε′ at (τ₀,x₀). But Lemma Q.2's (η) there gives (transport = 0,
diffusion ≤ 0)

> ∂τη_{i₀} ≤ |qβδη_{i₀}| + |F| ≤ 2β²·(2Ȳ_ε)·Ȳ_ε + ½β²(5 + 8Ȳ_ε)
> = β²(4Ȳ_ε² + 4Ȳ_ε + 5/2) = Ȳ_ε′ − ε < Ȳ_ε′,

(q ≤ 2β, |δ| ≤ |η₁| + |η₂| ≤ 2Ȳ_ε) — contradiction. Negative case: mirror (interior
spatial min, ∂_y²η ≥ 0 kept with its favorable sign, ∂τη_{i₀} ≤ −Ȳ_ε′ at the
touching versus ≥ −Ȳ_ε′ + ε from the equation). Let ε ↓ 0. τ_∞: u(τ) =
(a/2)·tan(2aβ²τ + φ₀) reaches ∞ at 2aβ²τ + φ₀ = π/2; numerically
(π/2 − 1.021329)/(2·1.224745) = 0.224319. ∎

**Corollary Q.7 (a priori uniform parabolicity under (MON_Σ) or (SGN₂); PROVEN).**
Under the hypotheses of Theorem Q.3 (resp. Q.4), with c(τ) the corresponding cap
bound:

> **min_x D(τ, ·) ≥ [ ½ + β²∫₀^τ c(u)du ]^{−1} > 0** for all τ ∈ [0,T];

with Theorem Q.3's c: min D ≥ [½ + (5/64)(e^{8β²τ} − 1)]^{−1}. Hence
q = βD ≥ β·min D > 0: **along a sign-respecting branch the chart diffusion ½q² is
uniformly parabolic on all of ℝ with an a priori, branch-independent lower bound** —
interior degeneracy cannot occur before sign loss, quantitatively.

*Proof.* From Theorem Q.1(iii), ∂τD = ½q²(∂_y²D + s) with |s| ≤ |η₁| + |η₂| ≤ 2c(τ).
Let m̄_ε(τ) solve m̄′ = −β²c(τ)m̄² − ε, m̄_ε(0) = 2 − ε. First-touching of
D = m̄_ε from above: excluded at τ = 0 and on the lines (D = 2 there, and m̄_ε < 2);
at an interior touching point x₀, D has a spatial min (D ≥ m̄_ε(τ₀) everywhere at τ₀,
equality at x₀), so ∂_y²D ≥ 0, and ∂τD ≥ ½q²·s ≥ −½(βD)²·2c(τ₀) = −β²c(τ₀)m̄_ε(τ₀)²
> m̄_ε′(τ₀) — contradicting the touching condition ∂τD ≤ m̄_ε′. Let ε ↓ 0; the ODE
m̄′ = −β²c·m̄², m̄(0) = 2 integrates to 1/m̄(τ) = ½ + β²∫₀^τc. ∎

**Remark Q.6′ (what the unconditional window is and is not).** Proposition Q.6 is the
honest content of the naive two-sided envelope: without a sign, the quadratic ±qβδη_i
is Riccati-critical and gives a finite window ~ 0.22/β² — for Q(1,3), τ < 0.224,
roughly an eighth of the computed horizon; nothing here suggests the bound is sharp
(the measured cap *decays*). Its value is (a) it is unconditional, (b) it quantifies
exactly how far pointwise methods reach with *no* structural sign input, calibrating
what the sign invariant is worth: the gap between 0.22/β² and every-computed-horizon
is precisely the value of s ≤ 0.

---

## 7. The surviving obstruction, located precisely (OPEN)

Neither (SGN₂) nor (MON_Σ) is proven this round. The failure points of the natural
arguments are pinned exactly; this is the round's honest residue.

### 7.1 The (SGN₂) touching obstruction is the *source*, not the quadratic

Suppose η₁ first touches 0 from below at an interior (τ₀,x₀) (with η₂ ≤ 0 everywhere
up to τ₀). At the touching: ∂ₓη₁ = 0, ∂ₓ²η₁ ≤ 0, η₁ = 0 — so the quadratic qβδη₁
*vanishes* and Lemma Q.2's (η) gives

> ∂τη₁ ≤ F|_{η₁=0} = −2β²χ·**Ω₁**, **Ω₁ := χ′DZ̄ + χD² + ((1−x)D − Z̄)·η₂.**

A maximum-principle closure needs Ω₁ ≥ 0 at such points. Ω₁ is **not signed** by the
available invariants: χD² > 0 helps; χ′DZ̄ is unsigned (χ′ and Z̄ both change sign);
and the η₂-coefficient (1−x)D − Z̄ = (1−2x)Ẑ¹ − 2(1−x)Ẑ² is unsigned in general —
under *no-bluffing* (Ẑ¹ ≥ 0 ≥ Ẑ², itself open: Gap G2-M) it is ≥ 0 on {x ≤ ½}, making
the η₂-term ≤ 0 there (η₂ ≤ 0): *unfavorable*. So even no-bluffing does not close the
touching, and the mechanism is honest: the other component's negativity pushes η₁ *up*
through the source — the numerics confirm the push is real (max ζ rises from −2 toward
0 on every branch: to −0.52 by τ = 8 on the reference, §8) and that it decelerates and
never crosses; whether it asymptotes strictly below 0 is exactly the open question.
What a proof needs is a *profile* statement — Ω₁ ≥ 0 wherever η₁ is near its spatial
maximum — i.e. information about where the near-touch can occur, not about sizes.
(Numerically the spatial max of ζ_i sits mid-interval, where χ′DZ̄ is small and χD²
dominates; a localization lemma of that kind is the concrete next target.)

### 7.2 The (MON_Σ) touching obstruction is quadratic (harder), despite the weaker statement

At a first interior touching s = 0 (max of s): ∂_ys = 0, ∂_y²s ≤ 0, η₂ = −η₁ at the
point, δ = 2η₁, and Lemma Q.2(iii) gives

> ∂τs ≤ ½q²∂_yδ + 4qβη₁² + 2F|_{s=0},
> F|_{s=0} = −2β²χ[χ′DZ̄ + χD² + (Σ − 2χ′D)η₁].

Two genuinely obstructive features: the quadratic 4qβη₁² ≥ 0 does **not** vanish at an
s-touch (δ ≠ 0 there generically) and pushes s up; and ½q²∂_yδ is unsigned and
uncontrolled at the point. So although (MON_Σ) is the *weaker hypothesis* (Theorem Q.4
needs only it), it is the *harder invariant to propagate* — its favorable use in Q.4
(killing the cubic qβδ²s) has no counterpart at its own touching. Assessment: attack
(SGN₂), consume (MON_Σ) as its corollary.

### 7.3 The φ-route's failure, for the record

The conjugate variables (Lemma Q.2(iv)) have *no* zeroth-order term, so
d/dτ (sup φ_i) is driven by the source alone — but one source coefficient is unbounded:
in e^yF, the entry against η₂ rewrites as −2β²[x³D − x³Z̄/(1−x)]φ₂-terms plus
−2β²(1−2x)·(Ẑ¹/(1−x))·x³φ₂-content, and |Ẑ¹/(1−x)| ≤ (1/x)·sup_{[x,1]}|φ₁| — linear
in the unknown sup: the envelope closes only as a Riccati inequality
d‖φ‖/dτ ≲ C(1 + ‖φ‖²), finite-time again (this is Proposition Q.6 in different
clothes). The x³Ẑ²-piece is bounded; the failure is *only* the Ẑ¹/(1−x)-piece near
x = 1 (mirror: Ẑ²/x near 0) — a boundary-collar phenomenon. A collar barrier matching
the exact traces (ζ₁(τ,1) = −2, ζ₂(τ,1) = −2e^{q̃²τ}) plus an interior argument is a
plausible assembly, not attempted this round beyond this diagnosis.

### 7.4 Scope of the general (non-quadratic) case

For general admissible H the η-system gains: (a) H₃-carrying off-diagonal transport
(Lemma Z.5(i)) — harmless at extrema of a single component only if treated as in
Theorem Z.6's pair functional; (b) genuinely cubic η-terms with bounded coefficients
(the χ²-divisible degree-3 part of C0) — under a sign hypothesis these are *not*
obviously favorable (their sign rides sgn H₃ at the two operating points); (c) the
state-onlyness of Theorem Q.1(ii) fails (w re-enters through h and N_i/ρ). So the
theorems of §§4–6 are honestly Q(c,R)-scoped. The numerics (§8) nevertheless find
(SGN₂), s ≤ 0, cap decay, and trace tracking on the reference model *and* on an
asymmetric H₃ ≠ 0 model — the conjectures look family-general even though this round's
proofs are not.

---

## 8. Numerics (NUMERICAL)

`a25_cap_numerics.py` re-runs attempt 23 S4's logit-grid solver (update loop verbatim,
as in a24) with the diagnostics this round needs: max_x ζ_i (the (SGN₂) probe),
sup|ζ₁| against the exact trace 2e^{q₀²τ}, max χ|ζ| and σ|ζ| (the cap quantities),
**max_x s** (the (MON_Σ) probe), and **min_x D** (the Corollary Q.7 quantity). Four
models, three-resolution convergence for the two mains, horizons roughly *double*
attempt 24's: reference to τ = 8 (Y ≤ 24, N ≤ 5601), Q(1,3) to τ = 2.5 (Y ≤ 30,
N ≤ 7001), Q(2,4) (the rescaling guard), and the new asymmetric model
∂zH(z) = tanh z + ¼tanh²z (smooth, convex, H₃ ≠ 0, *no mirror symmetry*; q₀² ≈ 1.432,
q̃² ≈ 0.535). Findings (finest grids; committed tables):

1. **(SGN₂) holds strictly everywhere computed, and the margin shrinks with τ but
   decelerates:** reference max ζ_i: −1.248 (τ=1) → −0.707 (τ=4) → −0.590 (τ=6) →
   **−0.517 (τ=8)**; Q(1,3): −1.368 (τ=0.5) → −0.884 (τ=2.0) → **−0.811 (τ=2.5)**;
   asymmetric: max ζ₁ = −0.607, max ζ₂ = −0.796 at τ=4 (the two components now differ
   — mirror symmetry broken as designed — and both stay strictly negative). The rise
   toward 0 is real (the §7.1 source push) and decelerating on every branch.
2. **(MON_Σ) holds everywhere computed:** max_x s < 0 at every output, with |max s|
   at the 10⁻⁵–10⁻¹² scale (s ≡ 0 on the lines, §1.3, so its interior max hugs 0 from
   below near the ends; the finer the grid, the closer to the 0⁻ envelope — consistent
   across all resolutions and models, never positive beyond float noise).
3. **The cap decays at doubled horizons:** reference max χ|ζ|: 0.442 (τ=1) → 0.334
   (τ=4) → **0.248 (τ=8)**; Q(1,3): 0.378 (τ=0.5) → **0.243 (τ=2.5)**; asymmetric:
   0.467 (τ=1) → 0.377 (τ=4). (CAP) with c = ½ (the exact τ = 0 value) holds with
   growing margin on every branch — Theorems Q.3/Q.4's exponential is enormously
   conservative, as expected.
4. **Trace tracking continues one level up at doubled horizons:** sup|ζ₁|/2e^{q₀²τ} =
   1.0244 (τ=1) → 1.0059 (τ=4) → 1.0024 (τ=6) → **1.0012 (τ=8)** (reference, converged
   across Y = 16/20/24); Q(1,3): 1.0007 (τ=0.5, Y=22) through 1.0052/1.0055 (τ=2.5,
   Y=30/26 agreeing). Honest caveat on the quad sup-reading at τ=2: the three grids
   report 1.0069/1.0004/1.0345 (Y=22/26/30) — the sup sits at each grid's mask edge
   (|ζ₁| increases monotonically toward the boundary for this model), so deeper grids
   read closer to the exact trace and are least plateaued; the spread is a
   depth-of-reading effect of the same kind a23/a24 documented, and the χ-weighted
   diagnostics are immune to it (5-digit cross-Y agreement). With item 1 this extends
   attempt 24's finding: the boundary ODEs govern the second-derivative level at every
   computed horizon.
5. **min D decays, decelerating; no interior degeneracy:** reference 1.382 (τ=1) →
   0.805 (τ=4) → 0.661 (τ=6) → **0.573 (τ=8)** (per-unit-τ decay rate falling from
   ≈0.29 to ≈0.04); Q(1,3): 1.453 (τ=0.5) → **0.882 (τ=2.5)**; asymmetric 1.329 (τ=1)
   → 0.775 (τ=4). Whether min D is bounded away from 0 as τ → ∞ is not resolved by
   these ranges (honestly open); for (CAP)/per-T purposes only positivity at each T
   matters, and Corollary Q.7's conditional bound is consistent with (far below) the
   measured values.
6. **The rescaling guard (Theorem Q.1(iv)):** the Q(2,4) branch (β = ½) at
   τ ∈ {2,4,6} reproduces the committed Q(1,3) values at τ ∈ {0.5,1,1.5} to all five
   printed digits in every state diagnostic (max ζ, χ|ζ|, min D), and σ|ζ| at exactly
   half (σ carries one factor of β) — a numerical confirmation of the exact rescaling,
   and a cross-validation of a24's committed table by a different model instance.
7. **One float artifact, diagnosed and documented (`a25_sign_probe.py`):** the quad
   Y=30 config's *naive* max ζ column shows spurious positive values (+69, +7.4) at
   τ ≤ 1, located at y ≈ −29.7 where χ ≈ 2.5·10⁻¹³: ζ = −2 + (1/χ)∂_y(qg) divides
   float noise (~10⁻¹²) by χ. The probe recomputes the sign diagnostics at the correct
   float scale: max η_i = max[−2χ + ∂_y(qg_i)] (no division) sits at its 10⁻¹² noise
   floor, and max ζ restricted to {χ ≥ 10⁻⁸} is strictly negative and equals the
   converged clean values (−1.582/−1.368/−1.125 at τ = 0.25/0.5/1) — the artifact is
   confined to the ultra-tail and does not touch any χ-weighted diagnostic (those
   agree across Y = 22/26/30 to 5 digits). Recorded because this thread's discipline
   requires artifacts to be named, not silently masked.

What the numerics do NOT establish: anything beyond the resolved τ-ranges; (SGN₂) or
(MON_Σ) as τ → ∞; a positive lower limit for min D; anything about non-Markov
solutions, N ≥ 3, or OP-B.

---

## 9. Consistency sweep against attempts 1–24

1. **Attempt 24 (the direct predecessor).** Theorems Z.0/Z.6, Lemmas Z.1/Z.2/Z.5 are
   consumed as proven and *specialized*, never altered: Theorem Q.1(i) is Z.0's B_i at
   β¹ = β² = β, H₃ = 0, N_i/ρ = 1 — re-derived by an independent route (closed-form
   root, no abbreviated symbols) and matching Z.0's display exactly; Lemma Q.2's (η)
   is Lemma Z.5 conjugated by χ (machine-checked against the full total-derivative
   route, P3, which is the same object a24's E-stage verified in the (ζ, C0, Θ)-split);
   P6 re-derives the recorded quadratic coefficient 2βq·x(1−x)²ζ₁(ζ₁−ζ₂) and confirms
   the cubic part vanishes. Theorems Q.3/Q.4 *supply* Z.6's hypothesis (CAP) for this
   family conditional on the sign invariants; nothing contradicts Z.6 — the two
   estimates run on the same equation at different functionals, and their conclusions
   are compatible (Q.3/Q.4's caps are far below Z.6's 2√2e^{λ_ζτ/2}). The presentational
   ½-vs-0.47 point flagged by a24's verifiers is respected: this round's statements
   use the exact τ = 0 value ½ as the initial-data case.
2. **Attempt 23.** Theorem G.6 and Lemma G.1 consumed as proven (G.1(i)/(ii) supply
   D ∈ (0,2], |Z̄| ≤ 2 — the only state bounds Lemma Q.2(ii) uses). Corollary Q.5
   refines G.9/Z.9's failure ordering for Q(c,R) without touching their general-H
   forms. The S4 solver is reused unmodified as the numerics engine.
3. **Attempt 22.** Theorem S.1/(SGN) and Corollary S.2 supply q ≥ 0, D > 0, w-signs;
   Lemma B.1 supplies every boundary value used in §1.3; Prop R.2's logit chart is the
   coordinate frame — Theorem Q.1(ii) sharpens its "uniformly parabolic with bounded
   coefficients" for Q(c,R) to "state-only coefficients", and Corollary Q.7 supplies,
   conditionally, the uniform lower diffusion bound that R.2(iii) obtained from a
   gradient bound. Conjecture R's boundary-governed growth is untouched.
4. **Attempt 21.** Corollary V.4's consumer chain is what Theorems Q.3/Q.4 feed
   (via Z.7/Z.8); Q(c,R) is attempt 21's own seed family Q(c,R) with the same cap-
   inactivity argument (its §6.2), here strengthened from "measured with margin" to
   "provable from Lemma G.1(ii)".
5. **Attempts 19–20 (multiplicity vs. rigidity) — re-verified directly, not
   inherited.** Attempt 19's proven kernel crossing lives in the frozen/staged
   coefficient class; attempt 20's RG.1 (twice CONFIRMED) states that operator is the
   linearization of *no* [QZ] equilibrium, and RG.3/RG.4 exclude the whole
   deterministic-coefficient class. Everything in this round quantifies only over
   genuine Q(c,R) equilibrium branches (class ℛ) — the conditional rigidity
   consequences (via Corollary Z.8) apply on the realizable branch only, exactly where
   attempt 19's object does not live. No contact, hence no conflict.
6. **Attempts 1–18.** No statement here touches the staged/spectral chain, the
   κ-roundtrip, or the chaos grading. Attempt 3's G2-M (no-bluffing) is *used nowhere*
   — §7.1 shows even assuming it would not close the (SGN₂) touching, which sharpens
   (and is consistent with) the thread's long-standing finding that G2-M is off the
   critical path. Attempt 1 §8.5's original G2 wording ("belief-monotonicity + a
   priori gradient bound") acquires a level-2 echo: the surviving gap for Q(c,R) is
   again "a sign invariant + regularity", one derivative up — the pattern attempt 22
   found at level 1 (there the sign followed from regularity; here (CAP) follows from
   the sign, and the sign is open).
7. **Numerics across the thread.** The new tables extend a23 S4/a24's committed tables
   and agree with them on the overlapping (τ, model) entries to all printed digits
   (same solver, same masks); the rescaling guard ties Q(2,4) to a24's Q(1,3) table —
   a cross-validation of both. The boundary-layer geometry (growth confined to the
   layer, interior tame) is the same one attempt 3 §6.1 first identified.

---

## 10. Honest self-assessment

### 10.1 What is delivered, at what strength

- **Theorem Q.1, Lemma Q.2: PROVEN**, every identity machine-checked as an exact
  rational-function identity fully on-shell (P1–P7, residuals identically 0; the
  closed-form root eliminates the implicit equation, so — unlike a24's E-checks —
  *nothing* is abbreviated into independent symbols).
- **Theorems Q.3, Q.4; Corollaries Q.5, Q.7; Proposition Q.6: PROVEN** — conditional
  reductions and unconditional partial bounds, all constants explicit in β alone,
  T- and branch-independent. Q.3/Q.4 are conditional on open sign invariants and say
  nothing without them; Q.6's window is short and not claimed sharp.
- **The (SGN₂)/(MON_Σ) invariants themselves: OPEN**, with the touching obstructions
  isolated exactly (§7) — this round neither proves nor disproves them.
- **(SGN₂), (MON_Σ), cap decay, trace tracking at doubled horizons and on an
  asymmetric model: NUMERICAL** (grid-converged in the stated ranges; nothing claimed
  beyond them).
- **Scope caveat, stated plainly:** all PROVEN items are for the capped-quadratic
  family Q(c,R), R > 2 (one system up to rescaling, by Q.1(iv)). This is attempt 24's
  own designated first target and attempt 21's seed family, but it is one family; §7.4
  lists exactly which steps break for general H.

### 10.2 Where a verifier should push hardest

1. **Lemma Q.2's F-display and bound (ii)** — re-derive ∂_y(σX̄) by hand through the
   state chain (the (Z̄ + xD) / ((1−x)D − Z̄) coefficients are the places a sign slip
   would hide), and re-check |Z̄| ≤ 2 (it uses only convexity of the interval, but
   confirm Z̄ ∈ conv{Ẑ¹, Ẑ²}), then re-run P3.
2. **Theorem Q.3's case (c)** — the "smaller component" logic (η_{i₀} ≤ η_j at the
   *same point* because both e^{−λτ}-weighted values are compared at (τ₀,x₀)), the
   sign of the dropped quadratic for i₀ = 2 (mirror), and the |η_j| ≤ −η_{i₀} step
   (uses (SGN₂), i.e. η_j ≤ 0 — check it is not used anywhere in Q.4, which has no
   componentwise sign).
3. **Theorem Q.4's algebra** — η₁² − η₂² = δs; the drift-mismatch identity
   ½q²(η₁∂_yη₁ − η₂∂_yη₂) = q²η₁∂_yη₁ at ∂_yΨ = 0; the exact cancellation of the good
   term in the Young step (the margin is zero there — any slip surfaces immediately);
   and the constant chain 5√Ψ ≤ 5/2 + (5/2)Ψ, λ = 17β².
4. **Proposition Q.6 / Corollary Q.7's barrier arguments** — first-touching logic
   (infimum attained, boundary/initial exclusion, the ε-shift), and the tan-form
   solution/blow-up arithmetic (φ₀ = arctan(2/a), a = √(3/2), τ_∞ ≈ 0.22432/β²).
5. **Scope discipline** — the note must nowhere claim (CAP) proven unconditionally,
   (SGN₂)/(MON_Σ) proven, (REG‴) resolved, G2 closed, OP-A moved, or anything beyond
   Q(c,R) for the PROVEN items; check §0, §§4–7, §10.
6. **Numerics** — re-run `a25_cap_numerics.py` (rides attempt 23's verified solver);
   check the rescaling guard against a24's committed Q(1,3) table; confirm the s- and
   D-diagnostics and that no claim exceeds the resolved ranges (the Y = 26 quad rows
   at τ ≤ 1 show the same under-resolution signature in *ratio* as a23/a24 documented,
   converging with Y — flag if the reading differs).

### 10.3 Honest process notes

- P3 initially failed with a residual proportional to σ‴ and w‴: the first version of
  the on-shell substitution included only the first two implicit solves (S, ∂ₓS); the
  identity needs the third (the η-equation's right-hand side, written through
  ∂ₓ²η, reaches one jet level deeper than the τ-derivative route). Adding the σ‴-solve
  produced residual 0. Recorded because the same omission made silently in an
  *analysis* step would have fabricated a spurious source term.
- The λ-values in Q.3 (8β²) and Q.4 (17β²) are the first constants the proofs close
  at, not optimized; Remark Q.3′ records the ½e^{12β²τ} trade. No sharpness anywhere.
- Proposition Q.6's window was checked against the numerics: at τ = 0.22/β² the
  measured cap is ≈ 0.44 (still ≤ ½ and decaying) while Ȳ blows up — the barrier is
  extremely lossy, as expected for a pure Riccati envelope; it is included for its
  calibration value (Remark Q.6′), not as evidence about the true dynamics.

### 10.4 The one place I would bet against myself

The claim that (MON_Σ) is *strictly* weaker than (SGN₂) as a working hypothesis: as
statements about a single branch, (SGN₂) ⟹ (MON_Σ) is trivial, and I exhibit no branch
satisfying (MON_Σ) but not (SGN₂) — on all computed branches both hold. If the two are
actually equivalent along Q(c,R) branches (e.g. if a first sign loss provably occurs
in the interior where the mirror symmetry forces η₁ = η₂ at the extremum for symmetric
data — note the computed max ζ₁ = max ζ₂ exactly on ref/quad, by the mirror symmetry),
then Theorem Q.4's "weaker hypothesis" framing overstates the gain even though the
theorem itself stands. A verifier should also probe whether the asymmetric model (where
max ζ₁ ≠ max ζ₂, §8) separates the two invariants' margins.

---

## 11. Verification checklist for the adversarial pass

1. Re-derive Theorem Q.1 by hand: the ρ = N collapse; B_i from Theorem Z.0's display
   at H₃ = 0, N_i/ρ = 1; the (1−x) − ½χ′ = ½ chart collapse; σX̄ = ½β²χD(Σ − χ′D);
   the β²-factoring. Re-run `a25_quad_chart.py` (≈ 4 min); confirm all seven residual
   blocks are identically 0.
2. Re-derive Lemma Q.2's (η) from (Ẑ_y) by ∂_y (one page), the F-display through the
   state chain, and bound (ii); check (iii)–(v). (§10.2 items 1.)
3. Re-derive Theorems Q.3 and Q.4 in full (§10.2 items 2–3) — both are two pages;
   check every constant.
4. Re-derive Proposition Q.6 and Corollary Q.7's barrier arguments and arithmetic
   (§10.2 item 4).
5. Check the scope discipline (§10.2 item 5) and the honest-strength table (§10.1).
6. Re-run `a25_cap_numerics.py` per model (sequential; ref ≈ 8 min, quad ≈ 25 min,
   others ≈ 2 min); cross-check the rescaling guard against a24's committed Q(1,3)
   table and the overlap rows against a24's `a24_zeta_numerics_out.txt`.
7. Consistency sweep §9 against the primary texts — especially item 5 (attempts
   19/20: confirm the no-contact argument is re-verified from RG.1/RG.3/RG.4's
   statements, not inherited).
8. Literature guard: re-run §12's searches; confirm nothing found is load-bearing and
   that the characterization of the nearest lines is honest.

## 12. Literature (fresh searches this round)

Searched (WebSearch, 2026-08-21): (i) preservation of spatial monotonicity /
sign-invariance of gradients under quasilinear parabolic *systems* via maximum
principles; (ii) a priori gradient estimates for diagonal quasilinear systems with
solution-dependent diffusion and compact invariant state regions. Nearest lines found:
quasiconvexity/monotonicity-preservation results for *scalar* (including nonlocal)
fully nonlinear parabolic equations (e.g. arXiv:2205.00863) — scalar comparison
techniques, no analogue for two components coupled through a shared state-dependent
diffusion with *opposite-sign* drifts (the ±½q² of Theorem Q.1(ii) is exactly what
their frameworks exclude); J. Jackson, arXiv:2206.08334 (quasilinear systems/FBSDEs of
quadratic growth — nondegeneracy and structure conditions that do not cover the
χ-degenerate, consistency-pinned system; unchanged assessment from a24 §8.4); Barles'
weak Bernstein method (arXiv:1705.08673) — scalar; classical invariant-region theory
(Chueh–Conley–Smoller) — requires gradient-independent diffusion *and*
quasi-monotone reaction, and our reaction F is not quasi-monotone in (η₁,η₂) (the
η₂-coefficient in F changes sign). **None is load-bearing; nothing found that closes
(SGN₂) off the shelf.** The state-only collapse (Theorem Q.1(ii)) does move the
Q(c,R) case into the *qualitative* reach of classical quasilinear theory (LSU-type)
for interior estimates, but the degenerate boundary weight and the two-component drift
mismatch keep every quantitative step bespoke, as in rounds 22–24.

## Citations

- Attempts 1–24 of this thread and their verifications, as cited inline. Load-bearing:
  attempt 24 (Theorem Z.0, Lemmas Z.1/Z.2/Z.5, Theorem Z.6, Corollaries Z.7–Z.9, Gap
  (REG‴), §8.2 leads), attempt 23 (Lemma G.1, Theorem G.6, the S4 solver), attempt 22
  (Theorem S.1, Corollary S.2, Lemma B.1, Prop R.2), attempt 21 (Corollary V.4, the
  Q(c,R) family, §6.2 cap-inactivity), attempt 20 (RG.1/RG.3/RG.4, for §9 item 5),
  attempt 1 (the system; §8.5).
- B. Qiao & J. Zhang, arXiv:2506.12281 ([QZ]) — the model class.
- J. Jackson, arXiv:2206.08334; G. Barles, arXiv:1705.08673; arXiv:2205.00863
  (quasiconvexity preservation) — §12 background only; NOT load-bearing anywhere.
- O.A. Ladyzhenskaya, V.A. Solonnikov, N.N. Uraltseva, *Linear and Quasi-linear
  Equations of Parabolic Type* (AMS 1968) — classical background (§12; no statement
  used).
