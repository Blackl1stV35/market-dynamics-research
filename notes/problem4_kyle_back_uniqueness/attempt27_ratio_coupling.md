# Problem 4, Attempt 27 — the D-gradient program executed: the δ-jet's exact leak located, a closed ratio-jet system for (δ/D, s/D) with a genuine pointwise coupling estimate |∂_y log D| ≤ Γ(τ), exact corner geometry (the failure edge is g = ½⁻ as D → 0, the slice threshold D_sym(κ) is an explicit algebraic number), and the small-D/steep-δ corner of 𝔅(κ) proven empty on an explicit horizon window — with the honest finding that its all-τ closure reduces to a uniform ratio bound the functional cannot yet supply

**Date:** 2026-08-21. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–26. Code (all new this round, in `research/problem4_kyle_back/`):
`a27_ratio_identities.py` (R1–R6: the D-factorization of the source, the closed
(u,v) ratio-jet system, the q²-linearization identities, the exact slice-corner
geometry with algebraic thresholds and the g = ½ witness family, the ν-necessary
condition and its mirror — all residuals exact symbolic zeros, thresholds by exact
real-root isolation → `a27_ratio_identities_out.txt`); `a27_windows.py` (the two
exclusion-window routes assembled numerically → `a27_windows_out.txt`);
`a27_ratio_numerics.py` (the ratio fields u = δ/D, v = s/D measured along the real
branches, three models, two resolutions → `a27_ratio_ref.txt`, `a27_ratio_quad.txt`,
`a27_ratio_asym.txt`).

**Task, as set for this round.** Attempt 26 (twice CONFIRMED) reduced the sign program
for (SGN₂) to the strengthened invariant (SGN₂⁺_κ): ζ_i ≤ −κD², whose first failure
must land in the explicit semialgebraic set 𝔅(κ) — drastically shrunk by the
χD²-conjugate barrier but nonempty for every κ < ½, the surviving piece being a
small-D/steep-δ **corner** {D small, δ ≈ 1/(3κD) at the same point} (plus an
outer/imbalance channel). Its §7.1 recommended as the next move **a D-gradient (D–δ
coupling) estimate for the source-free D-equation** — e.g. |∂_y log D| ≤ Λ — aimed at
cutting the corner out of 𝔅(κ). This round executes that recommendation.

---

## 0. Summary of results

**Verdict in one paragraph.** The recommended D-gradient estimate **exists and is
proven** — but in a form whose growth in τ only closes the corner on an explicit
horizon window, and the round's exact corner geometry shows *why* nothing weaker than a
uniform-in-τ ratio bound below an explicit constant ≈ ½ can close it outright, so the
honest outcome is again a sharp split. Structurally: the δ-jet does **not** close over
(D, δ) — the exact leak is the drift-mismatch term ½q²∂_ys inherited from the ±½q²
drifts of (Ẑ_y), so *every* scalar functional of (D, δ) alone (including any
Hamilton/Li–Yau-type magnitude-coupled gradient functional) sees the uncontrolled
level-3 field ∂_ys; but the **ratio jet u := δ/D = ∂_y log D, v := s/D closes
exactly** (Lemma J.1, machine-checked): both components ride the *same* transport
2q²u∂_y, the mismatch pair (½q²∂_yv, ½q²∂_yu) is Young-absorbable against the
diffusion, every superlinear term carries q² = β²D² — so it linearizes under Theorem
Q.3's cap via q²u⁴ = β²δ²u² etc. — and the source obeys the new exact factorization
**F = −2β²χ[D·SP + Ds/2 + δ(Z̄ − χ′D/2)]** (every term of F carries D or δ, so F/D is
regular in the ratio variables). On this structure, **Theorem J.2 (PROVEN)**: for
Q(c,R) under (REG⁴) + (SGN₂) on [0,T] — hence unconditionally *at* any first
(SGN₂⁺_κ)-touch — the weighted pair functional P = ½(u² + wv²) obeys a linear
differential inequality with explicit coefficients, giving the pointwise coupling bound
**|∂_y log D| ≤ Γ_w(τ)** (and |s| ≤ Γ_w(τ)D/√w), branch-free, all τ; an unconditional
variant holds on Proposition Q.6's window. **Theorem J.3 (PROVEN)** pins the corner's
exact geometry: at the symmetric slice (x = ½, a = b) the touch functional reduces to
the exact quadratic G₁/D² = ½ − g − κD/2 − κD²/4 + 3κgD² + 3κg²D² + κ²D³/2 in
g := δ/D, whose failure edge has the exact expansion **g₋(D) = ½ − κD/2 + 2κD² +
O(D³)** — the corner's entry requirement tends to **½ from below** as D → 0 (witness:
g = ½, κ = 49/100, D = 1/5 lies in 𝔅(κ) — so *no* ratio bound with constant ≥ ½ can
ever empty the corner, while g_crit(κ) := min of the edge over the corner =
0.4961/0.4921/0.4842 at κ = 1/8, 1/4, 49/100 means any uniform ratio bound *below*
g_crit closes the slice-corner for all τ); slice failure is possible **iff D ≤
D_sym(κ)**, now an explicit algebraic number (0.884387/0.634477/0.462965 — upgrading
attempt 26's P6c scans to PROVEN thresholds); and at general x the failure inequality
forces the new dossier item **g ≥ ν := [SP − κχD² − κD³/6]₊/C** (mirror for component
2), which on the band is bounded below by an (a,b)-free function of (x, D).
**Corollary J.4 (PROVEN)**: combining ν with Γ_w (ratio route) and with Corollary
Q.7's floor against D_sym (floor route), the small-D corner is **empty on an explicit
window**: no (SGN₂⁺_κ)-first-failure at the symmetric slice can occur at
**τ ≤ 0.2757/0.3366/0.3878 per β²** at κ = 1/8, 1/4, 49/100 (floor-dominated; the
ratio route alone gives ≈ 0.019/β² — honest, tiny, but the only route that also
constrains *late* touches through the growing ν-margin). Numerics
(boundary-layer-resolved, two resolutions, three models): the measured global ratio
**max|u| = 0.238 (ref, peaking at τ = 6 then decreasing), 0.133 (quad, decelerating
at τ = 2.5), 0.259 (asym, still growing at τ = 4 — the honest thin spot)** — a factor
≥ 1.9 below g_crit on every branch at every computed τ; the near-touch point and the D-minimum are **never co-located**
(gap ≈ 0.20–0.39 in x, stable); D at the near-touch point stays ≥ 0.66 (ref τ = 8),
well above D_sym; and the measured ν at the near-touch config *grows past* the
measured g\* (0.385 vs 0.188 at τ = 8, ref) exactly as the branch descends toward the
corner's D-range — the corner's own exclusion mechanism visibly strengthening along
the flow. **What is NOT closed:** the corner for all τ (needs the uniform ratio bound
(RATIO): sup|∂_y log D| < g_crit(κ), numerically true with factor-2 margin but not
provable by this round's functional, whose linear rate has no decay mechanism — the
precise residual open sub-problem); and the SP-degenerate/outer-imbalance channel of
𝔅(κ) (attempt 26 §7.2's target), untouched by any ratio bound by construction.
**(SGN₂), (MON_Σ), (CAP), Gap G2, and OP-A all remain open, in both directions;
nothing in attempts 1–26 is refuted.**

Item by item:

1. **(Lemma J.0/J.1 — the leak and the closed ratio jet; PROVEN, machine checks
   R1–R3.)** The δ-equation's uncontrolled term is exactly ½q²∂_ys (level 3, no bound
   exists in the thread; Theorem Z.6 bounds ζ, not ∂ₓζ); the (u,v)-system closes with
   shared transport, absorbable mismatch, q²-weighted superlinears, and the
   D-factorized source.
2. **(Theorem J.2 — the coupling estimate; PROVEN.)** |∂_y log D| ≤ Γ_w(τ) explicit
   and branch-free under (REG⁴)+(SGN₂); available free at any first (SGN₂⁺_κ)-touch;
   unconditional on Prop Q.6's window. This is precisely attempt 26 §7.1's requested
   estimate, delivered with its honest growth.
3. **(Theorem J.3 — exact corner geometry; PROVEN, machine checks R4–R5; g_crit
   NUMERICAL by dense scan, R6.)** The slice identity, the edge series ½ − κD/2 +
   2κD², the g = ½ witness family (no ratio constant ≥ ½ can work), slice failure ⟺
   D ≤ D_sym(κ) with D_sym exact algebraic, the ν-condition and mirror.
4. **(Corollary J.4 — the windows and the refined dossier; PROVEN.)** Two new
   dossier items at any first (SGN₂⁺_κ)-failure (g\* ≤ Γ_w(τ\*), g\* ≥ ν); the
   slice-corner exclusion windows τ_flr(κ) = (1/(8β²))ln(1 + (64/5)(1/D_sym − ½));
   the conditional all-τ closure under (RATIO).
5. **(Conjecture (RATIO); NUMERICAL support, factor ≈ 2 margins.)** sup_branch
   |∂_y log D| < g_crit(κ) at all horizons; measured 0.238 (ref, turning down),
   0.133 (quad, decelerating), 0.259 (asym, still growing at its horizon — the
   thinnest margin, factor 1.9, honestly flagged).
6. **(Numerics; NUMERICAL.)** Ratio fields, co-location gap, ν-vs-g\* margins along
   all branches, two resolutions, converged to the printed digits.

**Nothing in attempts 1–26 or their verifications is refuted.** Attempt 26's
recommended move is executed in full; its corner is now *provably* empty early, its
late-τ closure is reduced to one uniform scalar bound with its own closed dynamics,
and the deep-corner constant ½ is identified exactly. **OP-A remains open in both
directions.**

---

## 1. Target and standing frame

### 1.1 Standing objects (read from attempts 22–26, used as proven)

All notation as in attempt 26 §1.1: N = 2, Q(c,R) with R > 2, β = 1/c, chart
y = logit(x), χ = x(1−x), χ′ = 1 − 2x, state (Ẑ¹, Ẑ²) with a := Ẑ¹, b := −Ẑ²,
D = a + b ∈ (0,2], Z̄ = xa − (1−x)b, q = βD; gradients η_i = ∂_yẐ_i = χζ_i,
δ = η₁ − η₂ = ∂_yD, s = η₁ + η₂ = ∂_yΣ; touch coefficients SP = x(2−3x)a +
(1−x)(3x−1)b, C = 2(1−x)D − a, C̃ = 2xD − b, C + C̃ = D. New this round, the **ratio
fields**

> **u := δ/D = ∂_y log D**, **v := s/D**, and **g** denotes the value of u at a
> point under discussion (so the corner's requirement is a statement about g).

Used as proven (all twice-CONFIRMED): Theorem Q.1 (the state system (Ẑ_y) and the
(D,Σ) form ∂τD = ½q²(∂_y²D + s) — the "source-free D-equation": the −2σX̄ sources
cancel in the difference, machine-checked in a25 P4 and re-derived from (Ẑ_y) in a26
P2), Lemma Q.2 (the (η)-equations and F), Theorem Q.3 ((SGN₂) ⟹ (CAP) with cap
c(τ) := ⅝e^{8β²τ}), Corollary Q.7 (min D ≥ D_Q7(τ) := [½ + (5/64)(e^{8β²τ} − 1)]^{−1}
under (SGN₂)), Proposition Q.6 (the unconditional cap Ȳ(τ) on τ < 0.22432/β²)
(attempt 25); Lemma B.1, Lemma Z.1, Lemma G.1 (attempts 22–24); and attempt 26's
Lemma N.1, Theorems T.2/T.5/T.6 with the failure functional (component 1; mirror 2)

> **G₁ = 2D·SP − 2Cδ − 2κχD³ + κ(1−x)(1−3x)D⁴ + 6κ(1−x)D³δ + 3κD²δ² + 2κ²χD⁵**,

whose nonpositivity at an interior first (SGN₂⁺_κ)-touch (with the full T.2/N.1
dossier and δ ≥ 0 for component 1) defines 𝔅(κ). Standing regularity: **(REG⁴)** as
in attempts 24–26. The naming discipline of a26 §1.2 (attempt 22's (SGN) vs (SGN₂) vs
(SGN₂⁺_κ) vs G2-M) is inherited unchanged; no statement below conflates them.

### 1.2 What exactly "the corner" is (read from attempt 26 §6.3)

Attempt 26 item 3 of §6.3: for every κ < ½ the set 𝔅(κ) retains (i) a
**small-D/steep-δ corner** — at the symmetric point x = ½, a = b = D/2 the δ-minimized
G₁ goes negative once D drops below a κ-dependent threshold (scanned there: 0.88/0.63/
0.46 at κ = 1/8, 1/4, 0.49), with the minimizing δ ≈ 1/(3κD) — and (ii) an
**outer/imbalance region** (|x − ½| > 1/6 with adverse (a,b)). This round's target is
(i); §6 states precisely how much of the small-D set is corner (steep) and how much
merges into (ii) (SP-degenerate), and only the former is attacked here — (ii) is
attempt 26 §7.2's separate target, untouched below.

### 1.3 Downstream bookkeeping, checked against Theorem Z.6's actual needs

(SGN₂⁺_κ) for *any* κ ∈ (0, ½) implies (SGN₂) (κ = 0), which by Theorem Q.3 gives
(CAP)_c with c = ⅝e^{8β²T} — exactly the scalar hypothesis Theorem Z.6 consumes (Z.6
needs only (CAP)_c and (REG⁴); its constants take c as given). So closing (SGN₂⁺_κ)
for any single κ > 0 closes (CAP), hence the quantitative half of Gap (REG‴), hence —
through Z.6 → G.6 → S.1 → V.4 — conditional rigidity on the realizable Markov branch,
with only the classicality half of (REG‴) left in that chain. The κ > 0 strengthening
buys nothing extra downstream; its entire role is to shrink the touch-failure set.
Nothing in this round closes it, and no such claim is made.

---

## 2. Lemma J.1 — the exact leak, the D-factorization of F, and the closed ratio-jet system (PROVEN, machine checks R1–R3)

### 2.1 Why (D, δ) alone cannot close (the leak, located exactly)

Lemma Q.2(iii) (twice-verified) gives the δ-equation

> ∂τδ = ½q²∂_y²δ + qβδ·∂_yδ + **½q²∂_ys** + qβδ·s,

equivalently ∂τδ = ∂_y(½q²(∂_yδ + s)) — Schwarz applied to the source-free
D-equation. The term ½q²∂_ys is a *drift mismatch*: it arises because the two
components of (Ẑ_y) carry opposite first-order coefficients ±½q², so the difference
field δ is forced by the *gradient* of the sum field s. Consequently:

**Lemma J.0 (the level-3 wall; PROVEN by inspection).** Any pointwise functional of
(D, δ) alone (in particular |δ|, δ/D, Hamilton/Li–Yau-type functionals
τ|∂_y log D|² − const·log(2/D), Bernstein pairs in (D, δ)) has an evolution
inequality containing ∂_ys linearly with coefficient ½q² ≠ 0, and **no bound on ∂_ys
exists in the thread**: Theorem Z.6 bounds ζ (= ∂ₓẐ, level 2 unweighted), not ∂ₓζ;
Theorem Q.3/Q.4 bound η (level 2 weighted). A direct third Bernstein estimate on
ξ_i := ∂_yη_i faces two independent obstructions: the ξ-system's commutator term
β²D(ξ₁ − ξ₂)ξ_i is genuinely quadratic in ξ (Riccati-supercritical: finite-time
bounds only), and no boundary trace theory for ξ exists (Lemma Z.1 stops at ζ).
∎ (Inspection of the displayed equations; the point of the lemma is to record *why*
the route below goes through ratios instead.)

### 2.2 The D-factorization of the source (machine check R1)

**Lemma J.1(i).** With SP, C, C̃ as above and Lemma Q.2's F:

> **F = −2β²χ·[ D·SP + D·s/2 + δ·(Z̄ − χ′D/2) ]** —

an exact identity (R1, residual 0): using C̃η₁ + Cη₂ = Ds/2 + δ(Z̄ − χ′D/2) (from
C + C̃ = D, C̃ − C = 2Z̄ − χ′D). **Every term of F carries a factor D or δ**, so F/D
is a regular expression in (x, state, u, s); with |Z̄| ≤ 2 (Lemma G.1: Z̄ is a convex
combination of the Ẑ_i ∈ [−2,2]), |χ′| ≤ 1, χD ≤ ½, 4χ ≤ 1:

> **|2F/D| ≤ 4β²χ·(|SP| + |s|/2 + 3|u|) ≤ β²·(5/2 + |s|/2 + 3|u|)**,
> using |SP| = |χ′Z̄ + χD| ≤ 5/2 and |Z̄ − χ′D/2| ≤ 3.

### 2.3 The closed ratio-jet system (machine check R2)

**Lemma J.1(ii).** For Q(c,R) under (REG⁴), on (0,T]×(0,1) (where D > 0 so u, v are
defined and interior-smooth):

> **(u)  ∂τu = q²·[ ½∂_y²u + 2u·∂_yu + u³ + ½∂_yv + uv ]**
> **(v)  ∂τv = q²·[ ½∂_y²v + 2u·∂_yv + ½∂_yu + u²v + (3/2)u² − ½v² ] + 2F/D**,

exact rational-function identities in the jet (R2, residuals 0), derived from the
(η)-equations and the D-equation by the quotient rule — no differentiation beyond the
jet depth (REG⁴) already supplies. Structural facts, each load-bearing in §3:

(a) **shared transport:** both equations carry the *same* first-order term 2q²u∂_y,
so at an extremum of any functional of the pair it dies against the functional's own
vanishing gradient — the mismatch of the η-level (±½q²) has been demoted to the pair
(½q²∂_yv, ½q²∂_yu), which is Young-absorbable against the diffusion (§3);

(b) **every superlinear term carries q² = β²D²**, and (machine check R3, exact):

> q²u⁴ = β²δ²·u², q²u²v² = β²δ²·v², q²u² = β²δ², q²v³ = β²s²·v —

so under any pointwise cap |δ|, |s| ≤ 2c (Theorem Q.3 under (SGN₂); Proposition Q.6
unconditionally on its window) the cubic/quartic terms are *linear* in (u², v², P)
with coefficient 4β²c² — the D-degeneracy of the diffusion cancels the D-denominators
of the ratios exactly;

(c) **data:** u(0,·) = 0 (D(0,·) ≡ 2), v(0,·) = −2χ ∈ [−½, 0]; on the lines u = v = 0
(η_i → 0 by Lemma Z.1, D → 2 by Lemma B.1); u, v extend continuously to the closed
rectangle (η_i, D continuous up to the boundary with D ≥ min > 0 on each compact slab
— positivity of the continuous D on the compact rectangle with boundary value 2; the
min is branch-dependent but enters no constant).

*Proof.* All of (a)–(c) are read off the displays; the displays themselves are R1–R3's
exact residual-0 identities, derived from (Ẑ_y) (a26 P2's re-derivation of Lemma Q.2
is re-executed inside R2 en route). ∎

**Remark J.1′ (what the ratio change of variables buys).** In (u), the corner's own
variable ∂_y log D is now the unknown; the leak ½q²∂_ys of §2.1 has become ½q²∂_yv
*plus* zeroth-order terms — still a mismatch, but now between two fields (u, v) whose
*pair* is closed. That is the structural discovery of the round: the δ-jet leaks at
level 3, the ratio jet closes at level 2½ — at the price of quasilinearity (q²-weights)
that the cap linearizes. The analogy to Bernstein–Concus–Finn ratio bounds and to
Hamilton-type "gradient over magnitude" estimates is exact in *target* (|∂ log D|
controlled by data) but those theories have no counterpart of the v-coupling; §11.

---

## 3. Theorem J.2 — the coupling estimate |∂_y log D| ≤ Γ_w(τ) (PROVEN)

### 3.1 Statement

For a weight w ∈ (0, ¼] define P := ½(u² + wv²) and, along a cap function c(·) ≥ 0,

> **A(c) := 16c² + 5 + 2/w,  B(c) := 4c²/√w + 8c² + c + 5/2,**
> **Γ_w(τ) := the solution of Γ′ = β²[½A(c(τ))Γ + B(c(τ))], Γ(0) = √w/2.**

**Theorem J.2.** Let a Q(c,R) branch satisfy (REG⁴) on [0,T]. Then:

(a) **(conditional, all τ.)** If (SGN₂) holds on [0,T], then with c(τ) = ⅝e^{8β²τ}
(Theorem Q.3's cap):

> **√(2P(τ,x)) = √(u² + wv²) ≤ Γ_w(τ) on [0,T]×[0,1]**, hence
> **|∂_y log D| = |u| ≤ Γ_w(τ)** and **|s| ≤ (Γ_w(τ)/√w)·D** pointwise —

branch-free, T-free constants (β and w only).

(b) **(unconditional, short horizon.)** With no sign hypothesis, the same display
holds on [0, min(T, τ_∞(β))), τ_∞ = 0.22432/β², with c(τ) = Ȳ(τ) (Proposition Q.6's
unconditional cap).

(c) **(free at a first touch.)** If τ\*_κ is a first (SGN₂⁺_κ)-failure time
(attempt 26 §6.2), then (SGN₂) holds on [0, τ\*_κ] (v_i ≤ 0 ⟹ η_i ≤ −κχD² ≤ 0,
closedness by Lemma Z.1's continuity), so (a) applies **up to and at the touch**: the
touch configuration satisfies the new dossier item **g\* = δ\*/D\* ≤ Γ_w(τ\*_κ)** for
every w ∈ (0, ¼], with no additional hypothesis.

### 3.2 Proof

Fix τ̄ ∈ (0,T] (clause (a); (b) is verbatim with Ȳ and its window). All quantities
are continuous on the compact rectangle Q̄ = [0,τ̄]×[0,1] (Lemma J.1(c)) and the
system (u)–(v) holds classically in the interior ((REG⁴); D > 0 interior by Lemma
G.1). For ε > 0 let Γ_ε solve Γ_ε′ = β²[½A(c(τ))Γ_ε + B(c(τ))] + ε, Γ_ε(0) = √w/2 + ε,
and set P_ε := ½Γ_ε². Suppose the claim fails for some ε: since P(0,·) ≤ ½w·(2χ)²·…
= ½w·max(4χ²) ≤ w/8 < P_ε(0) and P = 0 < P_ε on the lines, there is a first time
τ₀ ∈ (0, τ̄] and an interior point x₀ with P(τ₀,x₀) = P_ε(τ₀), P ≤ P_ε on [0,τ₀].
At (τ₀,x₀): P has an interior spatial maximum (P ≤ P_ε(τ₀) everywhere at τ₀), so
∂_yP = u∂_yu + wv∂_yv = 0, ∂_y²P ≤ 0, and ∂τP ≥ P_ε′(τ₀) (left derivative). Evaluate
u·(u) + wv·(v) at the point, writing c = c(τ₀), and note P_ε(τ₀) = P(τ₀,x₀) =: P̂ > 0:

- diffusion: ½q²(∂_y²P − |∂_yu|² − w|∂_yv|²) ≤ −½q²(|∂_yu|² + w|∂_yv|²) =: −𝒢;
- transport: 2q²u·∂_yP = 0 — *whatever the size of q²u* (never bounded);
- mismatch: ½q²(u∂_yv + wv∂_yu) ≤ ½q²[(w/2)|∂_yv|² + u²/(2w)] +
  ½q²[½|∂_yu|² + w²v²/2] ≤ 𝒢/2·… — the gradient parts total ≤ ¼q²(|∂_yu|² +
  w|∂_yv|²) = 𝒢/2, absorbed; leftovers q²u²/(4w) ≤ (2β²/w)P̂ (q ≤ 2β, u² ≤ 2P̂) and
  q²w²v²/4 ≤ β²w(wv²) ≤ 2β²P̂;
- u-zeroth: q²u⁴ = β²δ²u² ≤ 4β²c²u² ≤ 8β²c²P̂ (Theorem Q.3: |δ| ≤ |η₁| + |η₂| ≤ 2c);
  |q²u²·uv| →: u·q²uv = q²u²v with |q²u²v| = β²δ²|v| ≤ 4β²c²|v| ≤ (4c²/√w)β²√(2P̂);
- v-zeroth: wq²u²v² = β²δ²(wv²) ≤ 8β²c²P̂; (3/2)wq²u²|v| = (3/2)β²δ²·w|v| ≤
  6β²c²√w·√(2P̂/w)·√w·… = 6β²c²√w√(2P̂)·… ≤ 6β²c²√(2P̂); ½wq²|v|³ = ½β²s²·w|v|
  ≤ 2β²c²√(2P̂) (w|v| ≤ √w·√(2P̂) ≤ √(2P̂));
- source: |wv·2F/D| ≤ β²(5/2 + c)·w|v| + 3β²|u|·w|v| (Lemma J.1(i)'s bound with
  |s|/2 ≤ c), and w|v| = √w·(√w|v|) ≤ √w·√(2P̂) ≤ √(2P̂), while |u|·w|v| =
  √w·(|u|·√w|v|) ≤ √w·(u² + wv²)/2 = √w·P̂ ≤ ½P̂ (here w ≤ ¼ is used): the source
  contributes ≤ β²(5/2 + c)√(2P̂) + (3/2)β²P̂.

Summing (§3.3 tabulates the constants; each w-carrying leftover uses w ≤ ¼):
∂τP ≤ β²[A(c)P̂ + B(c)√(2P̂)]. Meanwhile
P_ε′ = Γ_εΓ_ε′ = Γ_ε(β²[½AΓ_ε + B] + ε) = β²[A·P_ε + B√(2P_ε)] + εΓ_ε
> β²[A·P̂ + B√(2P̂)] (Γ_ε > 0 for all τ since Γ_ε(0) > 0 and the field is positive).
So ∂τP(τ₀,x₀) < P_ε′(τ₀) — contradicting ∂τP ≥ P_ε′. Hence P < P_ε on Q̄ for every
ε; let ε ↓ 0 (Γ_ε ↓ Γ_w locally uniformly by continuous dependence). √(2P) ≤ Γ_w
gives both displays (u² ≤ 2P, wv² ≤ 2P). Clause (c) is the closedness remark plus
(a) with T = τ\*_κ. ∎

### 3.3 The constants, tabulated (for the verifier; w ≤ ¼ throughout)

P-linear (coefficient of β²P̂): 2/w (mismatch-u leftover) + 2w ≤ ½ (mismatch-v
leftover) + 8c² (u-quartic) + 8c² (v-quartic) + 3√w ≤ 3/2 (source) — total
≤ 16c² + 2/w + 2 ≤ **A := 16c² + 5 + 2/w** (the stated A, a strict upper bound with
slack 3 − …, kept for arithmetic simplicity). √(2P̂)-linear (coefficient of
β²√(2P̂)): 4c²/√w (u-zeroth q²u²v) + 6c²√w ≤ 6c²·… ≤ 6c² ((3/2)wq²u²v-term, using
√w ≤ 1) + 2c² (v-cubic) + (5/2 + c) (source) — total ≤ **B := 4c²/√w + 8c² + c +
5/2** (the stated B). Only upper bounds are claimed; `a27_windows.py` integrates the
stated (A, B) with w on a grid in (0, ¼], optimum at w ≈ 0.1.

**Remark J.2′ (honest growth).** Γ_w is driven by c(τ)² = (25/64)e^{16β²τ}: it is
double-exponential and crosses any fixed target quickly (§5's windows). The *form* is
what the corner program needs (branch-free, pointwise, available at touches); the
*rate* is inherited from Theorem Q.3's cap, which is itself enormously conservative
(measured caps decay, a25 §8). Even under a proven *constant* cap the linear rate
½A > 0 has no decay mechanism, so this functional cannot yield a uniform-in-τ ratio
bound; that residual statement is isolated as Conjecture (RATIO) in §6. No sharpness
is claimed anywhere.

---

## 4. Theorem J.3 — the exact geometry of the corner (PROVEN; machine checks R4–R5)

### 4.1 The symmetric slice, exactly

**Theorem J.3(i).** At x = ½, a = b = D/2 (so C = C̃ = D/2, SP = D/4, χ = ¼), with
δ = gD:

> **G₁/D² = ½ − g − κD/2 − κD²/4 + 3κgD² + 3κg²D² + κ²D³/2** (exact identity, R4).

Consequences (all exact):

(1) **(the failure edge.)** As a quadratic in g (positive leading coefficient
3κD²), G₁ ≤ 0 exactly on [g₋(D), g₊(D)] — nonempty iff D ≤ D_sym(κ), see (3) — with

> **g₋(D) = ½ − κD/2 + 2κD² + O(D³)** (exact series, R4) —

the corner's entry requirement approaches **½ from below** as D → 0.

(2) **(the ½-witness family.)** At g = ½ exactly: G₁/D² = −κD/2 + 2κD² + κ²D³/2 < 0
for small D (explicit rational witness: κ = 49/100, D = 1/5 gives −22099/2500000).
Hence configurations with g = ½ lie in 𝔅(κ) at small D: **no pointwise ratio bound
with constant ≥ ½ can empty the corner.** Together with (1): any *uniform* ratio bound
strictly below

> **g_crit(κ) := min_{D ∈ (0, D_sym]} g₋(D; κ) = 0.4961 / 0.4921 / 0.4842 at
> κ = 1/8, 1/4, 49/100** (dense scan, R6; the min sits at D ≈ 0.126–0.128; NUMERICAL
> constants over a PROVEN family)

**does** empty the entire slice corner, at every D and every τ. The pincer is tight:
the closable window in the constant is [g_crit, ½), width < 0.016.

(3) **(the slice threshold, now exact.)** Slice failure (some δ ≥ 0 with G₁ ≤ 0) holds
**iff D ≤ D_sym(κ)**, where D_sym is the smallest positive root of

> ψ(D) := 12κD² − 6κ²D³ − 12κ²D⁴ + 6κ³D⁵ = 1,

via the exact identity L² − 12κD²G₁(δ=0) = D²(1 − ψ) (R4, residual 0; L is the
δ-linear coefficient): for D < 1/√(3κ) the δ-vertex is admissible and failure ⟺
ψ ≤ 1, with exactly one root of ψ = 1 in (0, 1/√(3κ)) (exact root count) and
ψ(0) = 0 fixing the side; for D ≥ 1/√(3κ) failure would need G₁(δ=0) ≤ 0, excluded
by exact root isolation (G₁(δ=0)/D² has **zero** real roots in (0,2] and is positive
at D = 1, machine-verified at κ = 1/8, 1/4, 49/100). Values:

> **D_sym(1/8) = 0.884387…, D_sym(1/4) = 0.634477…, D_sym(49/100) = 0.462965…** —

exact algebraic numbers (CRootOf isolations printed in R4), upgrading attempt 26
P6c's scanned thresholds (0.88/0.63/0.46) from NUMERICAL to PROVEN.

*Proof.* R4's residual-0 identities and exact root counts; (2)'s witness is a
rational-arithmetic evaluation. ∎

### 4.2 General x: the ν-necessary condition (the new dossier item)

**Theorem J.3(ii).** At any component-1 configuration (x ∈ (0,1), a, b > 0,
a + b = D ≤ 2, δ ≥ 0) with G₁ ≤ 0:

> **2Cδ ≥ 2D·SP + 3κD²δ² − 2κχD³ − (κ/3)D⁴** —

(exact chain, R5: the dropped terms 6κ(1−x)D³δ and 2κ²χD⁵ are ≥ 0, and
κ(1−x)(1−3x)D⁴ ≥ −(κ/3)D⁴ since min_{[0,1]}(1−x)(1−3x) = −1/3, exact). Hence if
SP > κχD² + (κ/6)D³ then necessarily C > 0 and

> **g = δ/D ≥ ν := (SP − κχD² − (κ/6)D³)/C**;

on the band x ∈ [1/3, 2/3], with SP ≥ μ(x)D and C ≤ 2(1−x)D (Lemma N.1(iii)):

> **ν ≥ ν_band(x, D) := [μ(x) − κχD − (κ/6)D²]₊ / (2(1−x))**, (a,b)-free.

Mirror (component 2, δ ≤ 0): −g ≥ (SP − κχD² − (κ/6)D³)₊/C̃, using
min_{[0,1]} x(3x−2) = −1/3 (R5, exact, including the mirror chain identity).

**Remark J.3′ (what ν does and does not cover).** ν > 0 requires SP > κχD² + (κ/6)D³
— the **steep (corner) part** of the small-D failure set. Configurations with SP
small (possible only near the band edges or outside with (a,b)-imbalance, since
SP ≥ μ(x)D band-interior) evade every ratio bound *by construction*: that is the
SP-degenerate channel, continuous with attempt 26's outer/imbalance region, and is
§7.2's target there, not this round's. The honest decomposition: **𝔅(κ) ∩ {D small}
= {steep: ν > 0, killed by ratio bounds} ⊔ {SP-degenerate: needs the a-profile/mass
argument}.**

---

## 5. Corollary J.4 — the refined dossier and the exclusion windows (PROVEN)

**Corollary J.4.** Let τ\* be a first (SGN₂⁺_κ)-failure time of a Q(c,R)
(REG⁴)-branch, with touch configuration (x\*, a\*, b\*, D\*, δ\*), component i₀.
Then, on top of attempt 26's dossier (T.2/T.6):

(1) **g\* ≤ Γ_w(τ\*)** for every w ∈ (0, ¼] (Theorem J.2(c)) — |g\*| for i₀ = 2;

(2) **g\* ≥ ν(x\*, a\*, b\*, D\*)** whenever SP\* > κχ\*D\*² + (κ/6)D\*³ (Theorem
J.3(ii); mirror for i₀ = 2);

(3) **D\* ≥ D_Q7(τ\*)** (Corollary Q.7 — already part of T.2(3)'s dossier; restated
as the floor route's input, available at the touch by J.2(c)'s closedness remark);

and consequently:

(4) **(floor window.)** A slice-type failure (x\* = ½, a\* = b\*) requires
D\* ≤ D_sym(κ) (J.3(i)(3)), so it cannot occur while D_Q7(τ\*) > D_sym(κ):

> **τ\* > τ_flr(κ) := (1/(8β²))·ln(1 + (64/5)(1/D_sym(κ) − ½))
> = 0.2757 / 0.3366 / 0.3878 per β², at κ = 1/8, 1/4, 49/100** —

the symmetric-slice corner is **empty on an explicit initial horizon window**, longest
exactly where the corner is smallest (κ → ½). (Attempt 26 T.4(iv) already rules the
*center* out for mirror-symmetric branches; (4) covers all branches, and its
D-mechanism is what the numerics see at *every* x — §7.)

(5) **(ratio window.)** Failure with ν(config) > Γ_w(τ\*) is impossible; solving
Γ_w(τ) = g_crit(κ) with the Q.3 cap (w optimized ≈ 0.1) gives the unconditional-in-
config slice exclusion τ\* > 0.019/β² (and 0.023/β² with Prop Q.6's cap — valid with
*no* sign hypothesis; 0.026/β² under the measured-cap calibration c = ½, NUMERICAL).
Honest reading: the ratio window is an order below the floor window — route (4)
dominates early exclusion — but (2) is the only item that also constrains *late*
touches (the measured ν-margin at the near-touch configs grows precisely as D\*
descends, §7), and (1)–(2) are the round's genuinely new dossier entries.

(6) **(conditional all-τ closure of the slice corner.)** Under

> **Conjecture (RATIO_g₀): sup_{[0,T]×[0,1]} |∂_y log D| ≤ g₀ for all T, with
> g₀ < g_crit(κ)** (measured: 0.238 ref / 0.133 quad / 0.259 asym vs
> g_crit(49/100) = 0.4842 — factor ≥ 1.9 margins, §7),

the symmetric-slice corner of 𝔅(κ) is empty **for all τ**; combined with ν_band, all
band-interior small-D steep configurations with ν_band(x, D) > g₀ are excluded as
well. The corner program is thereby **reduced to one uniform scalar bound with its
own closed dynamics (Lemma J.1)** — the precise residual sub-problem, replacing the
diffuse "small-D/steep-δ corner survives" of attempt 26.

*Proof.* (1)–(3) are the cited theorems; (4) is monotonicity of D_Q7 and J.3(i)(3)
plus arithmetic (exact form displayed; τ_flr solves D_Q7 = D_sym); (5) is (1) + 
J.3(i)(2)'s g_crit and the ODE integrations of `a27_windows.py`; (6) is immediate
from J.3(i)(2) and (ii). ∎

---

## 6. What is genuinely not closed (OPEN, precisely located)

1. **(RATIO) itself.** The u-equation's growth terms (½q²∂_yv-coupling and the
   source through v) give Γ_w a strictly positive linear rate even under a constant
   cap: this round's functional proves finite-τ control, not uniform-in-τ. A uniform
   ratio bound needs a genuinely new mechanism — candidates, for the record: (a) a
   proof that the true cap *decays* (measured since a24; would need a new sign/decay
   argument at the η-level), which would still not suffice by itself under this
   functional; (b) exploiting s ≤ 0 (v ≤ 0) structurally in the pair (not done here:
   the −½q²v² term pushes v away from 0, not toward it); (c) the D-floor conjecture
   (min D bounded below uniformly — a25 §8 item 5, still open: measured min D 0.573
   at τ = 8 and decelerating, but *heading toward* the κ ≈ ½ threshold 0.463, so the
   floor route provably cannot be uniform unless min D stabilizes above D_sym — an
   honest warning recorded).
2. **The SP-degenerate/outer channel** (Remark J.3′): by construction invisible to
   any ratio bound; it needs attempt 26 §7.2's a-profile/mass argument
   (∫ζ₁ dx = −2). Nothing here touches it.
3. **The deep-corner tightness is real, not an artifact of this round's bounds:**
   J.3(i)(2)'s witness family shows the ½-constant is exact — the corner closes only
   through bounds *below* ½ − O(D), so magnitude-weakened estimates (Hamilton-type
   |∂ log D|² ≲ log(2/D)/τ, whose right side diverges as D → 0) are structurally
   insufficient in the deep corner even if proven; only a uniform ratio bound or a
   uniform D-floor can finish. This sharpens attempt 26 §7.1's hope into a precise
   dichotomy.
4. **(SGN₂), (MON_Σ), (CAP), G2-M (unconditionally), Gap G2, OP-A: all OPEN**, in
   both directions, exactly as before.

---

## 7. Numerics (NUMERICAL)

`a27_ratio_numerics.py` re-runs attempt 23 S4's logit-grid solver (update loop
verbatim, as in a24–a26) with the ratio diagnostics; three models (reference to
τ = 8; Q(1,3) to τ = 2.5 — the load-bearing model for the Q(c,R)-exact columns; the
a25 asymmetric H₃ ≠ 0 model to τ = 4), two resolutions each; every quoted figure
agrees across the resolution pair to the printed digits (the only visible difference
is the x-location of max|u| flipping between mirror-symmetric flanks at equal
values). Committed tables: `a27_ratio_ref.txt`, `a27_ratio_quad.txt`,
`a27_ratio_asym.txt`. Findings:

1. **The global ratio field is small; on the longest-run model it turns down.**
   max_x|∂_y log D|: reference 0.1406/0.1952/0.2326/**0.2379**/0.2335 at
   τ = 1/2/4/6/8 — a *peak at τ ≈ 6 and a turn downward*; quad 0.0859 → 0.1333
   (τ = 0.5 → 2.5), growing but decelerating; asym 0.1597 → 0.2589 (τ = 1 → 4),
   still growing at its horizon — the thinnest margin, factor 1.9 below
   g_crit(49/100) = 0.4842 (ref/quad: factors 2.0/3.6, and ≥ 1.9 below ½ on all
   three). max|v| ≈ 0.54–0.56 (ref/asym; = 0.5000 exactly on quad at every output,
   pinned by the initial-data shape) — the *pair* stays well inside anything the
   corner needs. This is Conjecture (RATIO)'s measured content, with its honest
   asym caveat.
2. **Touches and the D-dip do not co-locate.** The D-minimum sits at x = 0.500 on
   ref/quad at every τ; at x ≈ 0.37–0.40 on asym (mirror symmetry broken as
   designed); the near-touch point (argmax ζ₁) sits at x\* ≈ 0.70–0.83: gap
   0.27–0.30 (ref), 0.20–0.21 (quad), 0.31–0.39 (asym), stable in τ. D\* at the
   near-touch point: 1.53 → 0.66 (ref τ = 1 → 8), 1.49 → 0.92 (quad), 1.51 → 0.99
   (asym) — above D_sym(49/100) = 0.463 throughout, and above min D by 0.03–0.21.
   The corner's required co-location (touch AT a small-D point) is not approached on
   any computed branch.
3. **The ν-mechanism switches on exactly where the corner would open — fully
   crossed on the reference branch, opening on quad, not yet operative on asym.**
   At early τ (large D\*) the ν-bracket SP − κχD² − κD³/6 is negative at the
   near-touch point (the κ-cost dominates — ν vacuous, exclusion running through
   the large-D terms of G₁ instead); as D\* descends toward the corner's range the
   bracket turns positive and, on the reference branch, **ν grows past the measured
   g\***: ν = 0.110/0.285/**0.385** at τ = 4/6/8 vs g\* = 0.213/0.204/0.188 — the
   necessary condition for a touch (g\* ≥ ν) violated with a *widening* margin.
   Quad: ν = 0.086/0.156 at τ = 2/2.5 vs g\* = 0.079/0.082 — margin just opening
   (≈ 0.007 → 0.074). Asym (H₃ ≠ 0: ν indicative only, a26 §10.3's caveat):
   ν = 0.14 at τ = 4 vs g\* = 0.248 — the crossing has *not yet* happened in the
   computed window (D\* = 0.99 still high); reported without inflation. The
   slice-edge column (g₋(D\*)) stays undefined throughout on all models: D\* never
   enters (0, D_sym].
4. **Consistency with committed prior tables:** D\*, x\*, min D reproduce a25/a26's
   committed values where they overlap (min D: 1.382/1.091/0.805/0.661/0.573 on the
   reference at τ = 1–8, matching a25 §8 item 5 exactly; x\* matching a26's
   near-touch locations to the printed digits); g\* = δ\*/D\* recomputes a26's
   δ\*/D\* readings (0.14–0.21 ref) exactly.

What the numerics do NOT establish: anything beyond the resolved τ-ranges; whether
max|u| on quad/asym also turns down (only ref reaches its peak inside the computed
window); the H₃ ≠ 0 models' exact ν (Q(c,R)-scoped, a26 §10.3's caveat — the ref/asym
ν-columns are structural diagnostics); (RATIO) itself.

---

## 8. Consistency sweep against attempts 1–26

1. **Attempt 26 (the direct predecessor).** G₁, 𝔅(κ), the dossier, T.3's witness,
   T.4's band exclusions, T.5/T.6 are consumed unchanged; the κ → 0 and slice
   specializations of this round's identities recover a26's displays exactly (R4's
   identity at κ = 0 reproduces Ω₁ via a26 P4's G₁|_{κ=0} = 2Ω₁, re-verified inside
   R5's chain). P6c's scanned thresholds are *upgraded*, not contradicted: 0.88/0.63/
   0.46 → exact 0.884387/0.634477/0.462965. §6.3's "δ ≈ 1/(3κD)" corner description
   is refined: the full failure window at small D reaches down to the edge g₋(D) → ½,
   which is *why* the ½-constant is the operative one (a26 did not need this and
   nothing there conflicts).
2. **Attempt 25.** Theorem Q.3, Corollary Q.7, Proposition Q.6 are consumed exactly
   as stated (their consumption at a first touch is legitimate: (SGN₂) holds on the
   closed interval, J.2(c)); Lemma Q.2(iii)'s δ-equation is the leak diagnosis's
   input; Theorem Q.1(iii)'s source-free D-equation is re-derived from (Ẑ_y) inside
   R2 (the task's instruction to confirm it from prior definitions — confirmed,
   residual 0, not taken on faith).
3. **Attempt 24.** Theorem Z.6's actual statement (‖ζ‖_∞ ≤ 2√2e^{λ_ζτ/2} under
   (CAP); *not* a bound on ∂ₓζ) is what Lemma J.0 cites: the level-3 wall is real,
   and the ratio route was designed around it. (CAP)'s consumption map (§1.3) checked
   against Z.6's hypotheses directly.
4. **Attempts 22–23.** Lemma B.1 (D = 2 on the lines), Lemma G.1 (D ∈ (0,2],
   |Z̄| ≤ 2), Lemma Z.1 (continuity, η → 0 on the lines) power Lemma J.1(c) and the
   compactness in J.2's proof; the S4 solver is reused unmodified.
5. **Attempts 19–21 (multiplicity vs. rigidity).** Everything here quantifies over
   genuine Q(c,R) (REG⁴)-branches — class ℛ objects; attempt 19's proven kernel
   crossing lives in the frozen/staged class where (RG.1/RG.3/RG.4, each twice
   CONFIRMED) no equilibrium linearization lives. A future positive resolution of
   (SGN₂) via this program feeds Q.3 → (CAP) → Z.6 → G.6 → S.1 → V.4's conditional
   rigidity **on the realizable Markov branch only** — no contact with the off-branch
   multiplicity, hence no conflict; and this round resolves nothing by itself.
   Re-verified from the cited statements, not inherited.
6. **Attempt 3 / naming.** G2-M, (SGN), (SGN₂), (SGN₂⁺_κ) are kept distinct
   throughout (§1.1); no unconditional no-bluffing claim is made anywhere (Lemma
   N.1's conditional version is used only inside the T.2-dossier consumption).

---

## 9. Honest self-assessment

### 9.1 What is delivered, at what strength

- **Lemma J.0/J.1: PROVEN** (machine checks R1–R3, exact zeros). The leak location
  and the closed ratio system are the round's structural contribution; the
  F-factorization is a genuinely new exact identity.
- **Theorem J.2: PROVEN.** A real, new coupling estimate of exactly the requested
  type — with honestly reported double-exponential growth. Not sharp; no claim of
  sharpness.
- **Theorem J.3: PROVEN** (R4–R5 exact; g_crit NUMERICAL by dense scan over a proven
  family). The ½-pincer and the exact algebraic thresholds are the round's sharpest
  results.
- **Corollary J.4: PROVEN** given the above; the windows are floor-dominated and
  small (≈ 0.28–0.39/β²), reported without inflation.
- **Conjecture (RATIO): NUMERICAL** support only, factor ≥ 1.9 margins, one model
  past its peak (asym still growing at its horizon — §7 item 1's caveat).
- **(SGN₂), (CAP), Gap G2, OP-A: OPEN.** This round moves the corner from "surviving
  every κ" to "empty early, and reducible to one uniform scalar bound" — partial
  progress in the thread's established style, not a closure.

### 9.2 Where a verifier should push hardest

1. **The v-equation's coefficients** (Lemma J.1(ii)): the (3/2)u²-term was initially
   mis-derived by hand as u² and caught by the machine (§9.3) — re-derive by hand and
   re-run R2.
2. **Theorem J.2's constant table** (§3.3): the mismatch-Young splits and the
   conservative source bound; check every Young step and the ε-shift comparison
   (first-crossing interiority uses P = 0 on the lines and P(0,·) ≤ w/8 < P_ε(0)).
3. **J.3(i)(3)'s case split** at D = 1/√(3κ) (vertex admissibility) and the exact
   root counts (re-run R4; check ψ(0) = 0 fixes the failure side).
4. **The ν-chain's dropped-term signs** (R5) including the mirror.
5. **Numerics:** re-run all three models; cross-check g\*, D\*, min D columns against
   a25/a26's committed tables; confirm max|u|'s ref peak-and-turn is
   resolution-stable.
6. **Scope:** the note must nowhere claim (SGN₂), (CAP), Gap G2, or OP-A resolved —
   check §0, §5, §6, §10.

### 9.3 Honest process notes

- The v-equation's u²-coefficient was first written as 1 from a hand collection; R2
  returned residual β²δ²/2 = ½q²u², identifying the missing ½u² exactly; the display
  was corrected to (3/2)u² and re-verified to residual 0. Recorded as a caught error.
- The mirror ν-chain's 2κ²χD⁵ sign was likewise caught by R5 and fixed (the mirror
  drops −6κxD³δ ≥ 0 for δ ≤ 0 *and* +2κ²χD⁵ ≥ 0; the first draft double-counted the
  latter's sign).
- The ψ-identity was first stated with inverted sign (L² − 12κD²G₀ = D²(ψ − 1)
  instead of D²(1 − ψ)); the criterion "failure ⟺ ψ ≤ 1" was unaffected, the
  identity as printed is the corrected one.
- g_crit is a dense-scan minimum (20000 points) of an explicitly proven algebraic
  family — labeled NUMERICAL; a future round could isolate it exactly (resultant in
  (g, D)) if the constant ever becomes load-bearing at higher precision.

### 9.4 The one place I would bet against myself

Whether the "reduction to (RATIO)" is the right final framing of the corner. The
measured near-touch mechanism (§7 item 3: ν grows past g\* as D\* descends) suggests
the *dynamically reachable* corner is excluded by the ν-item alone well before any
uniform ratio bound is needed — i.e., a profile argument in the a26 §7.2 style
(bounding a at large x, hence SP and ν from below along the flow) might close the
whole small-D region without ever proving (RATIO). If so, this round's coupling
estimate would end up a tool of record rather than the closing lemma. The
deliverables are stated so that either continuation can consume them.

---

## 10. Verification checklist for the adversarial pass

1. Re-run `a27_ratio_identities.py` (~2 min): all residuals exact zeros, the exact
   root counts and CRootOf isolations as printed, the witness rational.
2. Re-derive by hand: the F-factorization (two lines from C + C̃ = D, C̃ − C =
   2Z̄ − χ′D); the (u)-equation from the (η)-equations by the quotient rule; the
   v-equation's (3/2)u²-coefficient (§9.3's caught error — the sensitive spot).
3. Re-derive Theorem J.2's §3.3 table (every Young step); check the ε-shift
   comparison argument's interiority and left-derivative discipline against Q.3/Q.6's
   (twice-verified) pattern.
4. Re-derive J.3(i): the slice identity, the edge series, the ½-witness, the ψ-case
   split; re-run R4's exact isolations.
5. Re-derive J.3(ii)'s chain and mirror (R5), checking the two coefficient minima
   (−1/3, exact).
6. Re-compute τ_flr from Q.7's formula and D_sym (one line); re-run
   `a27_windows.py`.
7. Re-run `a27_ratio_numerics.py` (ref ≈ 4 min, quad ≈ 14 min, asym ≈ 4 min);
   cross-check overlapping columns against a25/a26 committed tables.
8. Consistency sweep §8 against the primary texts, hardest at item 5 (attempts
   19–21, from RG-statements, not inherited) and item 3 (Z.6's actual statement —
   confirm Lemma J.0 quotes it correctly).
9. Scope discipline: no claim of (SGN₂)/(CAP)/G2/OP-A resolution anywhere.

---

## 11. Literature (fresh searches this round)

Searched (WebSearch, 2026-08-21): (i) Hamilton/Li–Yau/Souplet–Zhang log-gradient
estimates (|∇u|/u bounded via log(M/u)-corrections) for positive/bounded solutions
of heat-type and degenerate equations — the lineage exists and is active
(Hamilton-type estimates for ∂τu = ΔF(u)-type degenerate equations; "log gradient
estimates for heat type equations", arXiv:2407.20719; Souplet–Zhang's elliptic-type
bound with logarithmic correction); (ii) Bernstein-method gradient bounds of
magnitude-coupled form |∂ₓu| ≤ C·u^{1−1/γ} for degenerate diffusion with
absorption (arXiv:0708.1431 and the Alikakos–Rostamian line); (iii) gradient/ratio
estimates for *coupled* quasilinear or cross-diffusion parabolic systems — what
exists (well-posedness under ratio-admissibility of diffusion coefficients,
Hölder–Zygmund regularity for degenerate systems, weighted-heat-system Bernstein
bounds, arXiv:2601.12992) all requires either scalar self-contained structure or
cooperative/diagonal-dominant coupling. Findings, as calibration (none
load-bearing): every off-the-shelf magnitude-coupled gradient estimate is for an
equation whose right-hand side is a function of the unknown and its own gradient;
our D-equation is driven by s = ∂_yΣ, and §2.1's leak shows every functional of
(D, ∂_yD) inherits ∂_ys — so no scalar theory applies directly, which is exactly why
the (u,v)-*pair* construction was needed (and none of the system results found
covers a cross-*gradient* drive of the (½∂_yv, ½∂_yu)-mismatch type with
non-cooperative source). Hamilton-type magnitude-weighted bounds, even if extended
to the pair, weaken as log(2/D) in the deep corner and are structurally insufficient
there by J.3(i)(2)'s exact ½-pincer (§6 item 3). No external result is load-bearing
anywhere in this note.

## Citations

- Attempts 1–26 of this thread and their verifications, as cited inline.
  Load-bearing: attempt 26 (G₁/𝔅(κ), the dossier, P6c's scans upgraded here),
  attempt 25 (Theorem Q.1(ii)/(iii), Lemma Q.2 and (iii)'s δ-equation, Theorem Q.3,
  Proposition Q.6, Corollary Q.7), attempt 24 (Lemma Z.1; Theorem Z.6's statement,
  cited for what it does *not* provide), attempt 23 (Lemma G.1, the S4 solver),
  attempt 22 (Lemma B.1).
- B. Qiao & J. Zhang, arXiv:2506.12281 ([QZ]) — the model class.
- R. Hamilton, *A matrix Harnack estimate for the heat equation* (Comm. Anal. Geom.
  1 (1993)); P. Li & S.-T. Yau, *On the parabolic kernel of the Schrödinger
  operator* (Acta Math. 156 (1986)); P. Souplet & Q. S. Zhang (the log-corrected
  elliptic-type gradient bound); arXiv:2407.20719 (log gradient estimates, heat-type
  equations); arXiv:0708.1431 (Bernstein gradient bounds, degenerate diffusion with
  gradient absorption); arXiv:2601.12992 (Bernstein bounds for weighted heat
  *systems*); Concus–Finn (the ratio-bound tradition); Aronson–Bénilan (C. R. Acad.
  Sci. 288 (1979)) — §11 calibration only; **NOT load-bearing**.
