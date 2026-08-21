# Problem 4, Attempt 26 — the (SGN₂)-touch localized: no-bluffing is free at a first touch, Ω₁ acquires an exact (a,b)-normal form with pointwise unsignability proven by an explicit interior configuration, touches are excluded from the middle band at low D-gradient, and a χD²-conjugate barrier with exact second-order cancellation reduces the sign program to an explicit semialgebraic failure set

**Date:** 2026-08-21. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–25. Code (all new this round, in `research/problem4_kyle_back/`):
`a26_touch_identities.py` (P1–P6: the (a,b)-normal forms, an independent re-derivation of
Lemma Q.2's (η) from (Ẑ_y), the barrier evolution identity with the exact ∂_y²D-cancellation,
the touch reduction to G₁/G₂, the coefficient extrema, and the counter-configuration —
all residuals exact symbolic zeros → `a26_touch_identities_out.txt`);
`a26_touch_numerics.py` (the touch-dossier quantities measured along the real branches
at the near-touch points, two resolutions per model → `a26_touch_ref.txt`,
`a26_touch_quad.txt`, `a26_touch_asym.txt`); `a26_collar_probe.py` (6-digit sign probe
of the collar-underflow rows → `a26_collar_probe_out.txt`).

**Task, as set for this round.** Attempt 25 (twice CONFIRMED) reduced (CAP) for the
capped-quadratic family Q(c,R) to the level-2 sign invariant (SGN₂): ζ_i ≤ 0, located its
touching obstruction exactly (§7.1: at a first touch of η₁ = χζ₁ at 0 from below, the
quadratic terms vanish and the entire obstruction is the single unsigned linear source
functional Ω₁ = χ′DZ̄ + χD² + ((1−x)D − Z̄)η₂), and recommended as the next move a
**localization lemma** for the near-touch profile — characterize what the solution must
look like at a first (SGN₂)-touch and use that structure to sign Ω₁ there, or find that
Ω₁ is genuinely unsignable.

---

## 0. Summary of results

**Verdict in one paragraph.** (SGN₂) is **neither proven nor refuted**; the touch
analysis the task mandated is carried out in full, and its honest outcome is a sharp
split. On the negative side, the task's direct hope is **closed, negatively**: Ω₁
cannot be signed at the touch from the proven invariants — Theorem T.3 exhibits an
explicit rational configuration (x = 3/10, a = ½, b = 3/2, δ = ½) satisfying *every*
pointwise fact available at a first touch (including no-bluffing, which Lemma N.1
shows is **free** at a first touch: (SGN₂) up to the touch time plus Lemma B.1's
traces imply Ẑ¹ ∈ [0,2] and Ẑ² ∈ [−2,0], for any admissible H — so attempt 3's G2-M is now
conditionally *downstream* of (SGN₂)) with Ω₁ = −103/100 < 0. So no pointwise
maximum-principle touch argument on the current invariant list can prove (SGN₂); the
sign must come from profile information the invariants do not encode. On the positive
side, the touch is **localized much more tightly than attempt 25 left it** (Theorem
T.2, the "dossier"): a violation onset is necessarily interior (the collar is
excluded by ζ-continuity against the traces ≤ −2 — proven, not assumed), sits at a
spatial max of the touching component with δ = ∂_yD ≥ 0 there (component 1; the
right flank of any D-dip), carries the full no-bluffing package with a, b > 0 strict
and D ≥ the Q.7 floor, and must satisfy **Ω_{i₀} ≤ 0 in the new exact normal form
Ω₁ = D·SP − Cδ**, with SP = x(2−3x)a + (1−x)(3x−1)b, C = 2(1−x)D − a (machine-exact
identities; C + C̃ = D). Consequences proven from the normal form: touches with
δ = 0 — in particular simultaneous two-component touches — are **impossible in the
band x ∈ [1/3, 2/3]** (Corollary T.4; on the symmetric branch the first touch can
never be at x = ½), and in the band any touch needs δ ≥ μ(x)D/(2(1−x)) > 0
explicitly. The round's main structural discovery is the **χD²-conjugate barrier**
(Theorems T.5–T.6): for v_i = η_i + κχD² the ∂_y²D-terms cancel *exactly* (χD² is
conjugate to the source-free D-equation — machine-checked, the κ-source S_κ is
gradient-free), the touch inequality becomes an explicit quadratic-in-δ functional
G_i with G_i|_{κ=0} = 2Ω_i, and the strengthened invariant (SGN₂⁺_κ): ζ_i ≤ −κD²
(equality-shaped at τ = 0 for κ = ½) can first fail only inside an explicit
semialgebraic **failure set 𝔅(κ)** — which the barrier shrinks drastically (T.3's
counter-configuration gets G₁ = +69/200 > 0 already at κ = 1/8) but does **not**
empty: a corner {D small, δ ≈ 1/(3κD) simultaneously} survives every κ < ½
(exact thresholds: D < 0.88/0.63/0.46 at κ = 1/8, 1/4, 0.49). Numerics
(boundary-layer-resolved, two resolutions, three models incl. the H₃ ≠ 0 asymmetric
one): along every computed branch the near-touch trajectories have **Ω_i > 0 with a
scale-invariant margin Ω\*/D\*² ≈ 0.13–0.15 (ref) and 0.183–0.194 (quad), constant
while raw Ω decays six-fold**; the near-touch set sits at x\* ≈ 0.70–0.79 (outside
the band — sharpening a25 §7.1's "mid-interval" aside) with the dossier's flank
signs observed exactly; δ/D at near-touch points is an order below the 𝔅-corner's
requirement; and the effective barrier constant κ_eff = min(−ζ_i)/D² is stable-to-
increasing (ref 0.44→0.47; **quad exactly ½ at every τ, pinned by the x = 1 trace —
the κ → ½ barrier is sharp and boundary-attained for Q(1,3)**). The recommended
next target is a D-gradient ("D–δ coupling") estimate for the source-free D-equation
that would cut the surviving corner out of 𝔅(κ) (§7.1). **(SGN₂), (MON_Σ), (CAP),
Gap G2, and OP-A all remain open, in both directions; nothing in attempts 1–25 is
refuted.**

Item by item:

1. **(Lemma N.1; PROVEN, general admissible H.)** (SGN₂) on [0,τ] ⟹ no-bluffing on
   [0,τ] (via monotonicity + Lemma B.1's pinned traces), with a, b > 0 strictly in
   the interior (via Lemma Z.1's ζ-continuity); hence G2-M is conditionally
   downstream of (SGN₂), and the full sign package is *free at a first touch*.
2. **(Theorem T.2 — the touch dossier; PROVEN.)** Interiority of any violation
   onset; spatial-max and one-sided-time conditions; the flank sign δ ≥ 0 (comp 1);
   the D-floor and caps; and the touch inequality Ω_{i₀} ≤ 0 in the exact
   (a, b)-normal form (machine checks P1, P2).
3. **(Theorem T.3 — pointwise unsignability; PROVEN, the round's honest negative.)**
   An explicit rational interior configuration inside every proven invariant with
   Ω₁ = −103/100 < 0: the pointwise sign program for Ω₁ is closed, negatively.
   Not a refutation of (SGN₂) — no branch is shown to realize it (and §8's margins
   say the computed ones stay far away).
4. **(Corollary T.4 — band exclusions; PROVEN.)** SP > 0 on the closed band
   [1/3, 2/3]; low-gradient touches excluded there with an explicit δ-threshold;
   double touches impossible in the band; symmetric branches never first-touch at
   the center.
5. **(Theorems T.5–T.6 — the χD²-conjugate barrier; PROVEN, machine checks P3–P4.)**
   The exact ∂_y²D-cancellation; the touch reduction to G_i (= 2Ω_i at κ = 0); the
   failure-set localization of (SGN₂⁺_κ); the exact 𝔅(κ)-thresholds (P6b, P6c) —
   large-δ and band configurations excluded, the small-D corner surviving.
6. **(Conjecture (SGN₂⁺); NUMERICAL support.)** ζ_i ≤ −κ∞D² with κ∞ ≈ 0.38–0.5
   across models/components at all computed horizons; sharp (κ∞ = ½,
   boundary-attained) for Q(1,3).
7. **(Numerics; NUMERICAL.)** The dossier quantities measured along all branches:
   Ω > 0 scale-invariantly at near-touch points, flank signs exact, G-margins
   positive, κ_eff stable; collar 0.0000-entries probed and confirmed positive
   underflow.

**Nothing in attempts 1–25 or their verifications is refuted.** Attempt 25's
recommended move — attack the (SGN₂)-touch via a localization lemma — is executed;
its §7.1 obstruction reading ("one unsigned linear functional, not signed even by
no-bluffing") is confirmed and upgraded to a theorem (T.3), while its hypothetical
use of no-bluffing is made unconditional-at-the-touch (N.1). **OP-A remains open in
both directions.**

---

## 1. Target and standing frame

### 1.1 Standing objects (read from attempts 22–25, used as proven)

All notation as in attempt 25 §1.2: N = 2, v = (+1, −1), χ = x(1−x), χ′ = 1 − 2x,
A₁ = 2(1−x), A₂ = −2x, Ẑ_i = A_i + w_iσ, ζ_i = ∂ₓẐ_i, chart y = logit(x), ∂_y = χ∂ₓ,
η_i := ∂_yẐ_i = χζ_i, D := Ẑ¹ − Ẑ² ∈ (0,2], Σ := Ẑ¹ + Ẑ², Z̄ := xẐ¹ + (1−x)Ẑ²
= ½(Σ − χ′D), δ := η₁ − η₂ = ∂_yD, s := η₁ + η₂ = ∂_yΣ. **The family is Q(c,R)**
(R > 2, β := 1/c) throughout §§3–6 (the one place a statement is family-general — §2 —
says so explicitly). On the branch q = βD, σ = χq, σX̄ = β²χDZ̄.

New this round, the **state coordinates**

> **a := Ẑ¹, b := −Ẑ²**, so **D = a + b**, **Z̄ = xa − (1−x)b**,

and the three touch coefficients (all identities machine-checked, P1):

> **SP := χ′Z̄ + χD = x(2−3x)·a + (1−x)(3x−1)·b**  (so χ′DZ̄ + χD² = D·SP),
> **C := (1−x)D − Z̄ = χ′a + 2(1−x)b = 2(1−x)D − a**,
> **C̃ := Z̄ + xD = 2xa − χ′b = 2xD − b**,  with **C + C̃ = D** identically.

In these variables Lemma Q.2's source reads **F = −2β²χ[D·SP + C̃η₁ + Cη₂]**, and
attempt 25 §7.1's obstruction functional at an η₁-touch (η₁ = 0, η₂ = −δ) is

> **Ω₁ = D·SP − C·δ**  (mirror: **Ω₂ = D·SP + C̃·δ** at an η₂-touch, where δ ≤ 0).

Used as proven (all twice-CONFIRMED): Lemma B.1 (attempt 22: boundary traces
Ẑ¹: 2 → 0, Ẑ²: 0 → −2, the boundary ODEs), Lemma Z.1 (attempt 24: ζ_i continuous up to
the boundary, traces ζ₁(τ,0) = −2e^{q₀²τ}, ζ₁(τ,1) = −2, mirrors), Lemma G.1 (attempt
23: D ∈ (0,2]), Theorem Q.1 (attempt 25: the state system (Ẑ_y), the (D,Σ) form
∂τD = ½q²(∂_y²D + s)), Lemma Q.2 (the (η)-equations and F — independently re-derived
from (Ẑ_y) this round as a byproduct, P2, residuals 0), Theorem Q.3 ((SGN₂) ⟹ (CAP)
with cap ⅝e^{8β²τ}), Corollary Q.7 (the a priori parabolicity floor
min D ≥ D_Q7(τ) := [½ + (5/64)(e^{8β²τ} − 1)]^{−1} under (SGN₂)). Standing regularity:
**(REG⁴)** as in attempts 24–25.

### 1.2 The naming collision, flagged (mandated)

Attempt 22's **(SGN)** is the *level-1* belief-monotonicity condition w₁ ≤ 0 ≤ w₂
(on the gradient of u; proven there from (REG°), Theorem S.1). Attempt 25's **(SGN₂)**
is the *level-2* sign condition ζ_i ≤ 0 (on the gradient of the operating points; open).
They are different objects, one derivative apart; every use below says which is meant.
Similarly attempt 3's **G2-M** is the *no-bluffing* condition Ẑ¹ ≥ 0 ≥ Ẑ² (a level-0
statement about the operating points themselves), open unconditionally since round 3 —
§2 proves it is downstream of (SGN₂).

### 1.3 What "touch" means, precisely

Along a (REG⁴)-branch of Q(c,R), let

> **τ\* := sup{ τ̄ ∈ [0,T] : η_i ≤ 0 on [0,τ̄]×[0,1], i = 1,2 } **

(τ\* > 0: η_i(0,·) = −2χ < 0 interior, and Lemma Z.1's continuity plus the strictly
negative traces keep the sign for a short time). An **(SGN₂)-violation onset** is
τ\* < T. This round analyzes what must hold at τ\* — the "first touch".

---

## 2. Lemma N.1 — no-bluffing is downstream of (SGN₂) (PROVEN, general admissible H)

**Lemma N.1.** Let H be any admissible cost (as in attempt 22 §2) and let the branch
satisfy (REG°) on [0,T]. If (SGN₂) holds on [0,τ̄] (ζ_i ≤ 0), then on [0,τ̄]×[0,1]:

(i) **no-bluffing holds: Ẑ¹ ∈ [0,2] and Ẑ² ∈ [−2,0]** (i.e. a, b ∈ [0,2] — attempt 3's
G2-M invariant, conditionally);

(ii) **a > 0 and b > 0 at every interior point x ∈ (0,1)**;

(iii) hence |Z̄| ≤ max(xa, (1−x)b) ≤ D, and the touch coefficients satisfy the exact
deficits **C = 2(1−x)D − a < 2(1−x)D** and **C̃ = 2xD − b < 2xD** in the interior, and
**SP ≤ D/3** pointwise (the coefficients x(2−3x) and (1−x)(3x−1) each have maximum 1/3
on [0,1]; machine check P5), with SP ≥ −D.

*Proof.* (i) ζ₁ ≤ 0 makes x ↦ Ẑ¹(τ,x) nonincreasing; Lemma B.1 pins Ẑ¹(τ,0) = 2 and
Ẑ¹(τ,1) = 0; a monotone function with those endpoint values has range [0,2]. Mirror for
Ẑ² (0 at x = 0, −2 at x = 1, nonincreasing). (ii) If a(τ,x₀) = 0 at some x₀ ∈ (0,1),
monotonicity and a ≥ 0 with a(τ,1) = 0 force a ≡ 0 on [x₀,1], hence ζ₁ ≡ 0 on (x₀,1);
but ζ₁ is continuous up to the boundary with ζ₁(τ,1) = −2 (Lemma Z.1) — contradiction.
Mirror for b. (iii) Z̄ = xa − (1−x)b with both products in [0, D·max(x,1−x)] ⊆ [0,D]
(a ≤ D since b ≥ 0; b ≤ D since a ≥ 0); the C, C̃ displays are P1's exact identities
with the deficits a, b > 0 by (ii); the SP-extrema are P5. ∎

**Remark N.1′ (what this does and does not say about Gap G2-M).** G2-M — no-bluffing
propagation under (REG°) *alone* — remains open exactly as attempt 3 left it: Lemma N.1
is conditional on (SGN₂), which is open. What changes is the *touch analysis*: at a
first (SGN₂)-touch (τ\* as in §1.3), (SGN₂) holds on [0,τ\*] by continuity, so
**no-bluffing and all of (i)–(iii) are available AT the touch, free of hypothesis**.
Attempt 25 §7.1 invoked no-bluffing hypothetically ("itself open: Gap G2-M") to
conclude the η₂-term of Ω₁ is unfavorable on {x ≤ ½}; Lemma N.1 upgrades that from
hypothetical to unconditional-at-the-touch — the unfavorable reading is the true one.
A second consequence for the program's bookkeeping: **a proof of (SGN₂) would close
G2-M as a corollary** (for N = 2, along the branch, any admissible H) — the two
long-open sign statements are now ordered, not parallel. Consistency: this does not
contradict attempt 3's *refutation* of exact per-type no-bluffing at N ≥ 3
(Corollary 3.3 there) — everything here is N = 2.

---

## 3. Theorem T.2 — the touch dossier (PROVEN)

**Theorem T.2 (necessary conditions at a first (SGN₂)-touch).** Let a Q(c,R) branch
satisfy (REG⁴) on [0,T] and suppose τ\* < T (§1.3). Then there exist a component i₀ and
a point x\* with η_{i₀}(τ\*, x\*) = 0, and **every** such point satisfies:

(0) **interiority:** x\* ∈ (0,1) — a violation onset cannot collapse into the boundary
lines;

(1) **spatial-max conditions:** ∂_yη_{i₀} = 0 and ∂_y²η_{i₀} ≤ 0 at (τ\*,x\*), and
∂τη_{i₀}(τ\*,x\*) ≥ 0 (left derivative);

(2) **the other component:** η_{j}(τ\*,x\*) ≤ 0 for j ≠ i₀; hence for i₀ = 1:
**δ = −η₂ ≥ 0** (the touch lies where D is nondecreasing in y — the right flank of any
D-dip), and s = η₂ = −δ ≤ 0 (so (MON_Σ) survives an (SGN₂)-touch strictly unless
δ = 0); for i₀ = 2 the mirror δ ≤ 0;

(3) **the full sign package of Lemma N.1 at (τ\*,x\*):** a, b > 0, a + b = D ∈
[D_Q7(τ\*), 2] with the explicit floor D_Q7(τ\*) = [½ + (5/64)(e^{8β²τ\*} − 1)]^{−1} > 0,
and the caps |η_i| ≤ ⅝e^{8β²τ\*};

(4) **the sign condition:** F(τ\*,x\*) ≥ 0, equivalently

> **Ω_{i₀} ≤ 0**, i.e. **D·SP ≤ C·δ** (i₀ = 1) resp. **D·SP ≤ C̃·(−δ)** (i₀ = 2),

with SP, C, C̃ as in §1.1 evaluated at the touch. In particular a touch requires the
δ-term to *overcome* the state term D·SP whenever the latter is positive.

*Proof.* Existence of the touch point and (0): let m(τ) := max_{i,x} η_i(τ,·) —
continuous on [0,T] (η_i extends continuously to the closed rectangle: η_i = χζ_i with
ζ_i continuous by Lemma Z.1). m ≤ 0 on [0,τ\*] (definition of τ\*, closedness by
continuity) and by maximality there are τ_n ↓ τ\* and interior points x_n with
η_{i_n}(τ_n, x_n) > 0, i.e. ζ_{i_n}(τ_n,x_n) > 0 (χ > 0 interior; on the lines η ≡ 0
but ζ ≤ −2, so violating points are interior). Passing to a subsequence x_n → x̄,
i_n ≡ i₀: continuity of ζ gives ζ_{i₀}(τ\*, x̄) ≥ 0. If x̄ ∈ {0,1} this contradicts
the traces ζ_{i₀}(τ\*, ·)|_{x∈{0,1}} ≤ −2 < 0 (Lemma Z.1); so x̄ ∈ (0,1), and
η_{i₀}(τ\*,x̄) = χζ_{i₀} ≥ 0, hence = 0. Take x\* = x̄ (any zero of η_{i₀}(τ\*,·) in the
open interval satisfies the rest identically).

(1): η_{i₀}(τ\*,·) ≤ 0 with an interior zero at x\* is an interior global spatial max;
(REG⁴) supplies the interior C²-in-y regularity for the first/second-order conditions,
and η_{i₀}(τ, x\*) ≤ 0 = η_{i₀}(τ\*,x\*) for τ ≤ τ\* gives the left time-derivative
sign. (2): definition of τ\* plus continuity; δ = η₁ − η₂ = 0 − η₂ ≥ 0 at an i₀ = 1
touch; δ = ∂_yD is the flank statement. (3): (SGN₂) holds on [0,τ\*] (closedness), so
Lemma N.1 applies at τ\*; Theorem Q.3 applies on [0,τ\*] giving the cap, and Corollary
Q.7 the floor (both consume (SGN₂) on the closed interval, available by continuity).

(4): evaluate Lemma Q.2's (η) at (τ\*,x\*) for i₀ = 1: the transport term carries
∂_yη₁ = 0, the zeroth-order quadratic carries η₁ = 0, and ½q²∂_y²η₁ ≤ 0, so
0 ≤ ∂τη₁ ≤ F. Substituting η₁ = 0, η₂ = −δ into F = −2β²χ[D·SP + C̃η₁ + Cη₂] gives
F = −2β²χ[D·SP − Cδ] = −2β²χ·Ω₁, and F ≥ 0 with β²χ > 0 forces Ω₁ ≤ 0. Mirror for
i₀ = 2 (the η₂-equation has transport (qβδ − ½q²)∂_yη₂ and zeroth order −qβδη₂, both
vanishing at the touch; F with η₂ = 0, η₁ = δ gives Ω₂ = D·SP + C̃δ ≤ 0 with δ ≤ 0). ∎

**Remark T.2′ (what is genuinely new relative to attempt 25 §7.1).** Attempt 25 §7.1
stated the touch inequality with Ω₁ in the (D, Z̄, η₂)-variables and observed it
unsigned. The dossier adds: the interiority proof (0) (the collar case is *excluded*,
by ζ-continuity against the traces — the same mechanism that pins the boundary in
Theorem Q.3's case (b), one level sharper); the free sign package (3) (no-bluffing,
strict interior positivity of a and b, the D-floor, the caps — none of which §7.1
could use); the flank condition (2); and the (a,b)-normal form of (4), which §4–§5
exploit. Each item is elementary *given rounds 22–25*; the point of the dossier is
that they hold **simultaneously at the same point**, which is what a sign argument
must beat.

## 4. Theorem T.3 — pointwise unsignability of Ω₁ on the invariant set (PROVEN)

The natural hope — the task's positive branch — was that the dossier's sign package
forces Ω₁ ≥ 0 at every candidate touch. It does not, and this is provable by a single
explicit configuration.

**Theorem T.3.** There is a configuration satisfying **every** condition of Theorem
T.2's items (2)–(3) — interior x\*, a, b ∈ (0,2), a + b = D ∈ (0,2], δ ≥ 0,
|η₂| = δ ≤ ⅝ (well inside Theorem Q.3's cap at every τ ≥ 0, and at the scale the
branches actually measure) — at which Ω₁ < 0 strictly. Explicitly (machine check P6):

> **x = 3/10, a = 1/2, b = 3/2 (D = 2), δ = 1/2:**
> SP = 3/50, C = 23/10, D·SP = 3/25, C·δ = 23/20, **Ω₁ = −103/100 < 0.**

Consequently: **no pointwise maximum-principle touch argument for (SGN₂) can close
using only the invariants proven through attempt 25** (no-bluffing, the state
confinement, the D-floor and caps, the flank sign δ ≥ 0). Any proof of (SGN₂) must use
*profile* information — a relation between (x, a, b) and δ at near-touch points that
the pointwise invariant set does not encode — or a different functional whose touch
carries more structure (§6 constructs the natural candidate).

*Proof.* All constraints are checked by inspection/machine (P6); Ω₁ = D·SP − Cδ =
3/25 − 23/20 = −103/100. The "consequently": a touch argument of the T.2-type consumes
exactly the listed pointwise facts and needs Ω_{i₀} ≥ 0 (with equality handled by a
weight or ε-shift) at every configuration compatible with them; the configuration
witnesses incompatibility. ∎

**Remark T.3′ (the mechanism, and why it is not a refutation of (SGN₂)).** The
configuration has the other component steep (δ = −η₂ = ½) where the state term is
small (Z̄ = −0.9 < 0 makes χ′DZ̄ = −0.72 cancel most of χD² = 0.84). The mechanism is
exactly attempt 25 §7.1's "the other component's negativity pushes η₁ up through the
source", now quantified: the push wins pointwise once C·δ > D·SP. This does **not**
refute (SGN₂): the configuration is kinematically admissible but no computed branch
comes near realizing it *at a spatial maximum of η₁* — the numerics (§8) show that at
the actual near-touch points of every computed branch, δ is small and D·SP dominates
C·δ by a wide, stable margin (Ω₁ > 0 with margin along all branches). (SGN₂) looks
true; what T.3 proves is that its truth is a *dynamical* fact about which profiles the
flow visits, not an algebraic consequence of the proven invariants.

**Remark T.3″ (degree-2 homogeneity — why crude size bounds were never going to
work).** Under the dossier every term of Ω₁ is degree-2 in the "gap scale": D·SP ≤
D²/3, |χ′DZ̄| ≤ D², χD² ≤ D²/4, C ≤ 2(1−x)D ≤ 2D, C̃ ≤ 2xD ≤ 2D (Lemma N.1(iii)) —
so Ω₁ ≥ D²·[bounded] − 2D·δ·[bounded], and the balance is δ vs D. No bound with a
fixed margin can separate them: the invariant set contains configurations with δ of
order D and either sign of the balance. The right comparison variable is δ/D (equival-
ently ∂_y log D), and the barrier of §6 is the natural functional built on that scale.

## 5. Corollary T.4 — band exclusions (PROVEN)

Where the pointwise argument *does* bite: the middle band, where SP is signed.

**Corollary T.4.** In the setting of Theorem T.2, write μ(x) := min{x(2−3x),
(1−x)(3x−1)} (μ > 0 on (1/3, 2/3), μ(1/3) = μ(2/3) = 0). Then:

(i) **(SP is positive on the closed band.)** For x\* ∈ [1/3, 2/3]:
SP ≥ μ(x\*)·D + [a·(x(2−3x) − μ) + b·((1−x)(3x−1) − μ)] ≥ μ(x\*)·D, and at the
endpoints SP(1/3) = a/3 > 0, SP(2/3) = b/3 > 0 (Lemma N.1(ii)) — so **SP > 0 on the
closed band, strictly**.

(ii) **(low-gradient touches are excluded from the band.)** A first touch of component
1 at x\* ∈ [1/3, 2/3] forces C > 0 and

> **δ ≥ D·SP/C ≥ μ(x\*)·D/(2(1−x\*)) > 0 for x\* in the open band**, and
> δ ≥ (D·SP/C)|_{x\*} > 0 on the closed band (using (i)'s strict positivity);

with the floor D ≥ D_Q7(τ\*) this is an explicit positive lower bound on the chart
D-gradient at the touch. Mirror for component 2 with C̃, −δ, and μ(x\*)·D/(2x\*).

(iii) **(double touches are excluded from the band.)** A simultaneous touch of both
components at the same point (η₁ = η₂ = 0, i.e. δ = 0) is impossible for
x\* ∈ [1/3, 2/3].

(iv) **(the symmetric branch cannot first touch at the center.)** For mirror-symmetric
data (ref, Q(c,R)): η₂(τ,y) = η₁(τ,−y), so a first touch of η₁ at y\* = 0 (x\* = ½)
would be a double touch at x = ½ ∈ band — excluded by (iii). First touches on the
symmetric branch, if any, occur off-center and in mirror pairs.

*Proof.* (i) Both coefficients of SP are ≥ μ on the band and a + b = D; the endpoint
values are direct; strictness is Lemma N.1(ii). (ii) T.2(4) reads Cδ ≥ D·SP > 0; δ ≥ 0
forces C > 0 and the display, with C ≤ 2(1−x)D (Lemma N.1(iii)). (iii) δ = 0 in T.2(4)
gives D·SP ≤ 0, contradicting (i) (D > 0). (iv) The mirror symmetry of Q(c,R) and of
the reference model maps component 1 at y to component 2 at −y (attempt 25 §8's
computed max ζ₁ = max ζ₂ is this symmetry); a center touch is its own mirror. ∎

**Remark T.4′ (what survives outside the band).** For x\* < 1/3 the b-coefficient of
SP is negative and SP < 0 is admissible (T.3's configuration sits at x = 0.3, just
inside the outer region); for x\* > 2/3 mirror. There the pointwise dossier constrains
but does not exclude: a touch with δ = 0 at x\* < 1/3 still needs
(1−x)(1−3x)·b ≥ x(2−3x)·a, i.e. the *other* component's state must already be large at
a location where its own boundary pinning (b(τ,0) = 0, b increasing) makes it small
unless −ζ₂ is large on [0,x\*] — a collar statement that this round cannot control
(the same collar that defeated attempt 25's φ-route, §7.3 there). The numerics (§8)
find the argmax of ζ₁ *just outside* the band's right edge (x\* ≈ 0.70–0.79,
component 1; mirror for component 2), with the near-touch set straddling the band
boundary — so the operative constraint on the real branches is partly (ii)'s
threshold and partly the outer-region positivity of SP that §7.2 identifies as
dynamical (a is measured small at large x, killing the adverse term); T.3's
counter-configuration (which needs a sizable a at x = 0.3-type locations *with* a
steep other component) is far from both.

## 6. Theorem T.5 — the χD²-conjugate barrier and the failure set 𝔅(κ) (PROVEN)

### 6.1 The barrier and why χD² is the right shape

Remark T.3″'s homogeneity says the touch functional lives at the scale D². The initial
data say the same thing exactly: η_i(0,·) = −2χ = −½·χD²|_{τ=0} (D(0,·) ≡ 2), and on
the boundary lines both η_i and χD² vanish. So the natural strengthening of (SGN₂) is
the **profile-adapted invariant**

> **(SGN₂⁺_κ): η_i ≤ −κ·χD² on [0,T]×[0,1]** (equivalently ζ_i ≤ −κD²), κ ∈ (0, ½),

which holds with equality-shape at τ = 0 for κ = ½ and implies (SGN₂) with strict
interior margin. Two structural facts make this barrier — and not, say, −κχ or a fixed
profile — the right object.

**Theorem T.5 (the conjugate-barrier evolution identity; machine check P3, residual
0).** For Q(c,R) under (REG⁴), set W := χD² and v_i := η_i + κW (κ constant). Then on
(0,T]×(0,1):

> **∂τv₁ = ½q²∂_y²v₁ + (½q² + qβδ)∂_yv₁ + qβδ·v₁ + F + S_κ**,
> **S_κ = κβ²χ·[ D³s − (1−x)(1−3x)D⁴ − (3χ′+2)D³δ − 3D²δ² ]**,

and the mirror for v₂ (operator (qβδ − ½q²)∂_y, zeroth order −qβδ, source F + S̃_κ,
S̃_κ = κβ²χ[D³s − x(3x−2)D⁴ − (3χ′−2)D³δ − 3D²δ²]). **The ∂_y²D-terms cancel
exactly**: ∂τW carries q²χD·∂_y²D and ½q²∂_y²W carries the identical term, so S_κ
contains no derivative of η at all (machine-verified: S_κ, S̃_κ are free of η′, η″).
The cancellation is not an accident: it is Theorem Q.1(iii)'s source-free D-equation
∂τD = ½q²(∂_y²D + s) — χD² is, up to the first-order geometry of the chart, the
square of a quantity transported by the same diffusion, which is exactly what makes a
barrier "conjugate" to the system rather than external to it.

*Proof.* Direct computation from Lemma Q.2's (η) (itself re-derived from (Ẑ_y) this
round, P2) and ∂τW = 2χD·∂τD with Theorem Q.1(iii): ∂_yW = χχ′D² + 2χDδ,
∂_y²W = χ(χ′² − 2χ)D² + 4χχ′Dδ + 2χδ² + 2χD∂_yδ; substitute, expand with q = βD,
qβ = β²D, and collect using χ′² + χ′ − 2χ = 2(1−x)(1−3x) (resp. the mirror
χ′² − χ′ − 2χ = 2x(3x−2)). Every step is verified as an exact rational-function
identity in the full jet (P3), including that ∂_y²v and ∂_yv absorb all η″, η′
occurrences. ∎

### 6.2 The touch reduction: the failure set 𝔅(κ)

**Theorem T.6 (barrier touch reduction; machine check P4, residual 0).** Let κ ∈
(0, ½) and, mirroring §1.3, let τ\*_κ := sup{τ̄ ≤ T : v_i ≤ 0 on [0,τ̄]×[0,1],
i = 1, 2} (note v_i ≡ 0 on the lines and at τ = 0 v_i = (4κ−2)χ < 0 interior, so
τ\*_κ > 0 by the collar exclusion below plus continuity). If τ\*_κ < T (a
(SGN₂⁺_κ)-violation onset), there is an interior touch point (τ\*_κ, x\*) and a
component i₀ with (say i₀ = 1;
mirror for 2): v₁ = 0, ∂_yv₁ = 0, ∂_y²v₁ ≤ 0, ∂τv₁ ≥ 0, η₂ ≤ −κW so δ ≥ 0, the full
dossier of Theorem T.2(3) (Lemma N.1's package holds since (SGN₂⁺_κ) ⟹ (SGN₂) up to
τ\*_κ), and the touch inequality F + S_κ ≥ 0 evaluates *identically* (P4) to

> **G₁(x, a, b, δ; κ) ≤ 0**, where
> **G₁ := 2D·SP − 2Cδ − 2κχD³ + κ(1−x)(1−3x)D⁴ + 6κ(1−x)D³δ + 3κD²δ² + 2κ²χD⁵**

(mirror G₂ := 2D·SP + 2C̃δ − 2κχD³ + κx(3x−2)D⁴ − 6κxD³δ + 3κD²δ² + 2κ²χD⁵, δ ≤ 0
there), and **G_i|_{κ=0} = 2Ω_i** — attempt 25's obstruction is recovered exactly as
the κ → 0 limit. Defining the **failure set**

> **𝔅_i(κ) := { (x, a, b, δ) : x ∈ (0,1), a, b > 0, a + b ≤ 2, ±δ ≥ 0, G_i ≤ 0 }**,

the theorem reads: **(SGN₂⁺_κ) can first fail only at a point whose profile data lie
in 𝔅_{i₀}(κ)** — and hence (SGN₂⁺_κ), with it (SGN₂), holds on [0,T] for any branch
whose profile never realizes a 𝔅(κ)-configuration.

*Proof.* Interiority: at a violation point v₁ > 0, ζ₁ + κD² > 0; on the lines
ζ₁ + κD² ≤ −2 + 4κ < 0 for κ < ½ (traces of Lemma Z.1/B.1 with D = 2 there), so
violations are interior and the T.2(0) compactness/continuity argument applies
verbatim to ζ₁ + κD² in place of ζ₁. At the touch, v₁(τ\*,·) ≤ 0 with an interior
zero is an interior global max; the operator form of Theorem T.5 leaves
0 ≤ ∂τv₁ ≤ F + S_κ (transport and zeroth order vanish against ∂_yv₁ = 0, v₁ = 0;
½q²∂_y²v₁ ≤ 0). Substituting η₁ = −κW, η₂ = −κW − δ, s = −2κW − δ into F + S_κ and
dividing by β²χ > 0 gives −G₁ ≥ 0 (P4's identity, using C + C̃ = D for the
κχD³-collection). ∎

### 6.3 What 𝔅(κ) looks like — the good news and the honest bad news

The δ-structure of G₁ is a upward parabola: **3κD²δ² + (6κ(1−x)D³ − 2C)δ + G₁(δ=0)**.
Three consequences, each PROVEN by inspection:

1. **(Large-δ touches are gone.)** For δ ≥ δ₊(x,a,b;κ) explicit, G₁ > 0: the barrier
   converts T.3's large-δ counter-configurations into excluded ones. In particular
   T.3's configuration (x = 0.3, a = ½, b = 3/2, δ = ½, where 2Ω₁ = −2.06) has
   **G₁ = +0.345 at κ = 1/8, +3.17 at κ = 1/4, +10.08 at κ = 1/2**: the pointwise
   unsignability of Ω₁ is a κ = 0 disease — at every κ ≥ 1/8 that configuration is
   signable, the 6κ(1−x)D³δ term alone (+2.1 at κ = 1/8) overwhelming the −2Cδ
   term's −2.3.
2. **(The band exclusion strengthens.)** On x ∈ [1/3, 2/3] with δ ≥ 0 and the linear
   coefficient 6κ(1−x)D³ − 2C ≥ 0 (true whenever C ≤ 3κ(1−x)D³, e.g. wherever the
   deficit a ≥ 2(1−x)D − 3κ(1−x)D³), G₁ ≥ G₁(δ=0) = 2D·SP + κD³[(1−x)(1−3x)D − 2χ]
   + 2κ²χD⁵, positive whenever 2SP > κD·[2χ − (1−x)(1−3x)D] — a strict-inequality
   version of Corollary T.4 that survives δ of any size.
3. **(The honest bad news: 𝔅(κ) ≠ ∅ for every admissible κ.)** The barrier does not
   empty the failure set. At the symmetric point x = ½, a = b = D/2 (C = D/2), the
   leading small-D balance of min_{δ≥0} G₁ is 2D·SP − C²/(3κD²) ≈ D²/2 − 1/(12κ),
   negative once D ≲ (6κ)^{−1/2}; the exact thresholds (scanned with all terms):

   > 𝔅-entry at the symmetric point: **D < 0.88 (κ = 1/8, at δ\* ≈ 1.08); D < 0.63
   > (κ = 1/4, δ\* ≈ 0.74); D < 0.46 (κ = 0.49, δ\* ≈ 0.51)** —

   larger κ shrinks the failure region, and the corner survives every κ < ½. So a
   touch remains admissible-in-𝔅 where the diffusion has decayed (D small) *and* the
   D-profile is simultaneously steep (δ ≈ 1/(3κD)−D) *at the same point*. The
   failure set is now a thin, explicitly-described semialgebraic region — small-D-
   with-proportionally-large-δ, or outer-region (|x − ½| > 1/6) with adverse (a,b)-
   imbalance — instead of "one unsigned linear functional". (For calibration: the
   reference branch's measured min D is 0.573 at τ = 8 with effective κ ≈ 0.47 —
   *outside* the corresponding corner D < 0.46, but not by much; whether min D
   stabilizes above it as τ → ∞ is exactly the open D-floor question attempt 25 §8
   item 5 recorded.)

**Remark T.6′ (the measured margins, previewing §8).** The computed branches stay
away from 𝔅(κ): at every computed τ on all three models the near-touch points have δ
small (δ/D an order below the corner's requirement), Ω₁ > 0 with a stable D²-scale
margin (κ = 0 already — T.3's configurations are simply not visited), G₁ at
κ = 1/8, 1/4 is positive throughout (thinnest at early τ: 0.0094 at κ = ¼, τ = 1 on
the reference — the barrier margins are *not* uniformly wider than the κ = 0 ones,
they trade the large-δ risk for the −2κχD³ cost), and the **effective barrier
constant κ_eff(τ) := min_x(−ζ_i)/D² stays ≈ 0.44–0.47 and is increasing late-τ on
the reference branch** (exactly ½ at τ = 0; exactly ½ at *every* τ for Q(1,3),
boundary-pinned — §8 item 4). The numerics therefore support the sharpened
conjecture

> **(Conjecture SGN₂⁺): every Q(c,R) and reference branch satisfies ζ_i ≤ −κ∞·D²
> for some κ∞ ∈ (0, ½) at all horizons** —

a strictly stronger, scale-correct form of (SGN₂) that the barrier machinery is built
to attack, with the failure set already reduced to the small-D corner.

## 7. What would close (SGN₂) from here (assessment, OPEN)

The round's results pin the shape of any future proof. Three routes, in order of
assessed promise:

**7.1 A dynamical D–δ coupling estimate (the recommended target).** The failure set's
surviving corner is {D small, δ ≈ 1/(3κD) − D at the same point} (§6.3 item 3). But δ
= ∂_yD: the corner asks the D-profile to be *simultaneously* low and steep at one
point, while D is pinned at 2 on both lines and obeys the source-free equation
∂τD = ½q²(∂_y²D + s) with, under the barrier, s ≤ −2κχD² < 0 quantified. A gradient
bound for D *of Bernstein type relative to its own infimum* — e.g. |∂_yD| ≤
Λ·D·(2 − D)-type, or |∂_y log D| ≤ Λ — would cut the corner out of 𝔅(κ) for κ near ½
and close (SGN₂⁺) outright on the band; measured: δ/D at the near-touch points is
≈ 0.14–0.21 on the reference branch at all computed τ (§8), an order below the
corner's required δ/D = 1/(3κD²) − 1 ≈ 2.2 at its thresholds. The D-equation is the thread's
best-behaved object (source-free in the difference, damping in the sum) and has never
had its own gradient theory — this is a concrete, bounded next round.

**7.2 The outer region.** The measured near-touch set sits at x\* ≈ 0.78 (component 1;
mirror 0.22) — *outside* the band, where SP's sign is not free (Remark T.4′). The
measured D·SP there is nevertheless positive with the scale-invariant margin
D·SP ≈ 0.13·D² (§8): dynamically, a is small at large x (the state has already
descended), which kills the adverse x(2−3x)a-term. A profile statement of the form
"under (SGN₂), a(τ,x) ≤ (interpolation of the traces)" — i.e. a quantitative
monotonicity-plus-mass bound using ∫ζ₁dx = −2 (Lemma Q.2(v)) — would sign SP in the
observed outer region. This is a second bounded target, and it composes with 7.1.

**7.3 Integrated (nonlocal) touch functionals.** The unsigned term C·δ = C·∂_y(D)
at the touch is a *derivative* evaluated pointwise; testing the η₁-equation against a
neighborhood test function moves ∂_y off D onto the (smooth, signed-in-the-band)
coefficient C — at the price of leaving the pure touch-point frame. No off-the-shelf
machinery does this for degenerate quasilinear systems (§12), but nothing forbids it;
recorded as the fallback if 7.1–7.2 stall.

**What this round rules out:** any further attempt to sign Ω₁ pointwise from the
proven invariants (Theorem T.3 — that program is closed, negatively); and any barrier
of the form −κχ·(function of x alone) (the D²-scaling is forced: a κχ-barrier's
touch functional inherits the same unsigned C·δ term with no compensating δ²-term at
the right scale — the ∂_y²D-cancellation of Theorem T.5 is specific to the χD²
shape).

## 8. Numerics (NUMERICAL)

`a26_touch_numerics.py` re-runs attempt 23 S4's logit-grid solver (update loop
verbatim, as in a24/a25) with the touch-dossier diagnostics, per component, at each
output τ: the spatial argmax of ζ_i (the point nearest an (SGN₂)-violation; measured
in ζ-scale — see §10.3's process note), the dossier quantities (x\*, D\*, δ\*, D·SP,
C·δ, Ω_i) at that point, the minimum of Ω_i and of G_i (κ = 1/8, 1/4) over the
near-touch set N_i := {ζ_i ≥ 1.5·max ζ_i}, and the effective barrier constant
κ_eff := min_x(−ζ_i)/D². Three models (reference to τ = 8; Q(1,3) to τ = 2.5;
the a25 asymmetric H₃ ≠ 0 model to τ = 4), two resolutions each (primary +
guard; every quoted figure agrees across the pair to the printed digits except
where noted). Committed tables: `a26_touch_ref.txt`, `a26_touch_quad.txt`,
`a26_touch_asym.txt`, `a26_collar_probe_out.txt`. Findings:

1. **Ω_i > 0 along every computed near-touch trajectory — with a scale-invariant
   margin.** Reference, component 1, at the argmax of ζ₁ (τ = 1/2/4/6/8):
   Ω\* = 0.357/0.218/0.115/0.077/0.058, decaying six-fold — but
   **Ω\*/D\*² = 0.153/0.138/0.127/0.129/0.135, constant to ±10% over the whole
   range**; Q(1,3) (τ = 0.5→2.5): Ω\* = 0.430→0.154 with Ω\*/D\*² =
   0.194/0.188/0.185/0.184/0.183 — even flatter. The touch margin is exactly a
   D²-scale quantity, as Remark T.3″'s homogeneity predicts, and in the
   scale-correct units it is *not* decaying. The min over the full near-touch set
   is also positive at every output (Om_NT columns; the τ ≤ 0.5 quad rows print
   0.0000 because the early near-touch set reaches the near-line collar where all
   touch quantities vanish — the dedicated probe (`a26_collar_probe.py`) reads the
   minimum there as +3.4·10⁻⁶ at x = 0.999999, positive underflow exactly as the
   collar asymptotics Ω₁ ≈ 4(1−x) predict, not a sign crossing).
2. **The near-touch location is interior but OUTSIDE the band, and on the predicted
   flank.** x\* ≈ 0.767–0.797 (reference), 0.697–0.708 (quad), 0.709–0.758 (asym)
   for component 1, mirror ≈ 0.17–0.30 for component 2 — stable across τ and
   resolutions, in the outer region x > 2/3 (sharpening attempt 25 §7.1's
   "mid-interval" aside; §9 item 1).
   δ\* > 0 at every component-1 near-touch point (0.12–0.24 ref, 0.075–0.088 quad)
   and δ\* < 0 at every component-2 one — the dossier's flank condition (T.2(2)),
   observed exactly. δ\*/D\* ≈ 0.14–0.21 (ref) and 0.057–0.082 (quad): an order
   below the 𝔅-corner's required δ/D ≈ 2.2 (§6.3 item 3).
3. **The barrier functionals stay positive.** G₁(κ = 1/8) and G₁(κ = 1/4) minimized
   over the near-touch set are positive at every output on all three models (quad —
   the exact model for T.6 — : 0.038–0.056 at κ = 1/4 for τ ≥ 1, collar-underflow
   rows probed as in item 1). The thinnest margins: reference τ = 1 at κ = 1/4
   (0.0094) and the asymmetric model's component 2 at τ = 1 (0.0009 at κ = 1/4 —
   indicative only, H₃ ≠ 0 caveat §10.3); both grow afterwards.
4. **The effective barrier constant κ_eff is stable, and for Q(1,3) it is exactly
   the boundary value ½.** Reference: κ_eff = 0.4497/0.4402/0.4481/0.4628/0.4748
   at τ = 1/2/4/6/8 — dips at τ ≈ 2, then *increases*; the branch respects
   ζ_i ≤ −0.44·D² at every computed time. Q(1,3): κ_eff = 0.5000 at every output —
   the trace ζ₁(τ,1) = −2 with D(τ,1) = 2 pins (−ζ₁)/D² = ½ *identically on the
   line*, and the quad interior never dips below it: the χD²-barrier with κ → ½ is
   *sharp and boundary-attained* for Q(1,3). Asymmetric model: the two components
   separate (κ_eff¹ ≈ 0.385–0.414, κ_eff² ≈ 0.483–0.495), both stable in τ. This
   is the measured content of Conjecture (SGN₂⁺) (§6.3): κ∞ ≈ 0.38–0.5 depending
   on model and component, far from 0.
5. **Consistency with committed prior tables:** the max-ζ columns reproduce a25's
   committed values (reference −1.248/−0.959/−0.707/−0.590/−0.517 at τ = 1–8; quad
   −1.368/−1.125/−0.982/−0.884/−0.811 at τ = 0.5–2.5) to all printed digits — same
   solver, independent diagnostic path (η computed without the χ-division).

What the numerics do NOT establish: anything beyond the resolved τ-ranges; that
κ_eff or min D stabilizes as τ → ∞ (the two open quantities the 𝔅-corner cares
about); the H₃ ≠ 0 models' exact touch functionals (§10.3); anything about
non-Markov solutions, N ≥ 3, or OP-B.

## 9. Consistency sweep against attempts 1–25

1. **Attempt 25 (the direct predecessor).** Theorem Q.1, Lemma Q.2, Theorems Q.3/Q.4,
   Proposition Q.6, Corollary Q.7 are consumed as proven, never altered; Lemma Q.2's
   (η) and F are *independently re-derived* from (Ẑ_y) this round (P2, residuals 0 —
   a fresh cross-check of the twice-verified display). §7.1's obstruction statement is
   refined, not contradicted: Ω₁'s unsignability is now *proven* (T.3) rather than
   observed, its unfavorable no-bluffing reading is made unconditional at the touch
   (Lemma N.1/Remark N.1′), and the κ → 0 limit of T.6's G recovers 2Ω₁ exactly (P4).
   One measured reading is sharpened: §7.1's parenthetical "numerically the spatial
   max of ζ_i sits mid-interval" — the argmax of ζ₁ actually sits at x ≈ 0.77–0.80
   (mirror 0.20–0.23 for ζ₂) on the reference branch (§8), interior but *outside* the
   band [1/3, 2/3]; where it sits, χD² indeed dominates χ′DZ̄, which is the reading
   attempt 25 intended. Not an error in any labeled claim (the sentence was an
   unlabeled aside), recorded for the file.
2. **Attempt 24.** Lemma Z.1's ζ-continuity and traces are the load-bearing input to
   T.2(0)'s interiority and Lemma N.1(ii); Theorem Z.0/Lemma Z.5 untouched. (CAP) and
   Gap (REG‴) unchanged.
3. **Attempt 23.** Lemma G.1's D ∈ (0,2] used throughout; the S4 solver is reused
   unmodified as the numerics engine. Theorem G.6 untouched.
4. **Attempt 22.** Lemma B.1's traces power Lemma N.1; Theorem S.1's (SGN) — the
   level-1 condition — is distinct from (SGN₂) (§1.2, the mandated collision flag)
   and is not used in any new proof here (it is upstream, inside (REG°)-consequences
   consumed via rounds 23–25).
5. **Attempt 3 (G2-M).** Lemma N.1 makes no unconditional claim about G2-M: it proves
   (SGN₂) ⟹ no-bluffing at N = 2, so G2-M is *conditionally* downstream of the level-2
   sign conjecture. Attempt 3's F-touching obstruction (why G2-M is hard directly) is
   untouched; its N ≥ 3 refutation of exact no-bluffing does not conflict (everything
   here is N = 2). The ordering is new information *about the gap map*, not a change
   to any prior verdict.
6. **Attempts 19–21 (multiplicity vs. rigidity) — re-verified directly, not
   inherited.** Attempt 19's proven kernel crossing lives in the frozen/staged
   coefficient class; attempt 20's RG.1/RG.3/RG.4 (each twice CONFIRMED) state that
   class contains no equilibrium linearization; everything in this round quantifies
   only over genuine Q(c,R) (REG⁴)-branches (and §2 over admissible-H (REG°)-branches)
   — class ℛ objects, exactly where attempt 19's operator does not live. A positive
   resolution of (SGN₂) via this round's program would feed Theorem Q.3 → (CAP) →
   attempt 24 Z.6 → attempt 23 G.6 → attempt 22 S.1 → attempt 21 V.4's conditional
   rigidity *on the realizable Markov branch only* — no contact with the off-branch
   multiplicity, hence no conflict. Nothing in this round moves OP-A by itself.
7. **Numerics across the thread.** The new tables ride attempt 23's verified solver;
   overlapping diagnostics agree with a24/a25's committed tables (max ζ₁ at
   τ = 1..8 on the reference: −1.248/−0.959/−0.707/−0.590/−0.517, matching a25's
   committed values to all printed digits; min D at the τ-grid likewise via D\* at
   the argmax being consistent with, and above, a25's min-D column). The mirror
   symmetry of the components (component-2 rows exactly mirror component-1's) is the
   symmetry attempt 25 §10.4 flagged; the asymmetric model (§8) is where they
   separate.

## 10. Honest self-assessment

### 10.1 What is delivered, at what strength

- **Lemma N.1, Theorem T.2, Corollary T.4: PROVEN.** Elementary given rounds 22–25,
  but the assembly is new and each step is written out; the normal-form identities
  and coefficient facts are machine-checked (P1, P5). N.1 is general admissible H;
  T.2/T.4 are Q(c,R) (they consume Lemma Q.2/Theorem Q.1).
- **Theorem T.3: PROVEN** — a negative structural result with an explicit rational
  witness (P6). It closes the pointwise-sign program for Ω₁, which was this task's
  stated positive hope; reported without softening.
- **Theorems T.5, T.6: PROVEN**, machine-checked as exact identities in the full jet
  (P3, P4), including the exact ∂_y²D-cancellation. They are *reductions*: no sign
  invariant is proven by them, and 𝔅(κ) ≠ ∅ for every κ (§6.3 item 3) — the round
  does not close (SGN₂) and does not claim to.
- **The measured margins (Ω > 0 scale-invariantly, κ_eff ≈ 0.44–0.47, δ/D an order
  below the corner): NUMERICAL**, grid-converged in the stated ranges, nothing
  claimed beyond them.
- **(SGN₂), (MON_Σ), (CAP), Gap G2, OP-A: all remain OPEN, in both directions.**

### 10.2 Where a verifier should push hardest

1. **Theorem T.2(0)'s interiority argument** — the compactness/continuity chain
   (violating sequence, subsequence limit, trace contradiction) is where a
   topological slip would hide; re-derive it from Lemma Z.1's exact statement
   (continuity of ζ on the *closed* rectangle) and check the closedness of
   {η ≤ 0 up to τ} used to define τ\*.
2. **The touch inequality's one-sided time derivative** — same style as Q.3 case (c)
   and S.1 Step 2 (twice-verified there), but re-check that no step needs ∂τη
   two-sided at τ\* = T-boundary cases.
3. **Theorem T.5's algebra** — re-derive ∂_yW, ∂_y²W, ∂τW by hand and re-run P3;
   confirm S_κ, S̃_κ are η′-free (the exact-cancellation claim) and that the mirror
   signs ((3χ′±2), (1−x)(1−3x) vs x(3x−2)) are right.
4. **Theorem T.6's substitution** — η₂ = −κW − δ and s = −2κW − δ at the touch, the
   C + C̃ = D collection, and the κ < ½ collar exclusion (−2 + 4κ < 0 needs the
   traces AND D = 2 on the lines — check both are available at level ζ).
5. **T.3's "consequently" scope** — the theorem claims impossibility of a *pointwise*
   closure over the stated invariant list; check the list is honestly the full set of
   pointwise facts rounds 22–25 proved (if some proven pointwise invariant is missing
   from the list and excludes the witness, T.3's reading weakens).
6. **Numerics** — re-run `a26_touch_numerics.py` (rides the verified solver);
   cross-check the max-ζ columns against a25's committed tables; confirm the
   ζ-scale near-touch definition (the η-scale version is a tail artifact — the
   committed first run of this round showed exactly that and was replaced; the
   process note in §10.3).

### 10.3 Honest process notes

- The first committed run of the numerics measured the near-touch set in η-scale;
  since η vanishes on the lines, the argmax sat at the mask edge (x → 1) and every
  dossier quantity read 0 — a tail artifact, not a touch precursor. The fix (measure
  in ζ-scale, where the traces ≤ −2 keep the near-touch set interior) is exactly the
  interiority mechanism of Theorem T.2(0), surfacing in the diagnostics; both the
  artifact and the fix are recorded in the script's docstring.
- §6.3's thresholds were first estimated by the leading small-D balance
  (D ≲ (6κ)^{−1/2}); the committed P6c values are exact scans and are noticeably
  better (0.46 vs 0.577 at κ ≈ ½) because the higher-order barrier terms are
  favorable. The note quotes only the scanned values.
- **Model scope of the Ω/G columns.** The touch functionals Ω_i and G_i are derived
  from attempt 25's Q(c,R)-collapse (F = −2β²χ[D·SP + C̃η₁ + Cη₂] needs θ^i = βẐ_i);
  they are the *exact* touch obstructions only for the quad model. For the reference
  and asymmetric models (H₃ ≠ 0) the same algebraic formulas in (x, a, b, δ) are
  reported as structural profile diagnostics — the correct obstruction there carries
  H₃-corrections (Lemma Z.5's transport/cubic terms) not included. So **the quad
  table is the load-bearing one for §6's failure-set margins**; ref/asym columns are
  indicative of the shared geometry (and the max-ζ, x\*, D\*, δ\*, κ_eff columns are
  exact model-independent profile readings on all three).

### 10.4 The one place I would bet against myself

Theorem T.3's framing as "no pointwise argument can close". The witness kills
arguments consuming the *listed* invariants; a future round might prove a new
pointwise invariant (e.g. a D–δ coupling bound, §7.1) that excludes the witness —
then a pointwise closure would reopen *with the enlarged list*. The honest reading is
"the current invariant list is insufficient", not "pointwise methods are dead"; §7.1
is precisely the proposal to enlarge the list. Secondarily: the asymmetric model's
G/Ω columns are approximate (§10.3), and a verifier should treat any fine margin
there as indicative only.

## 11. Verification checklist for the adversarial pass

1. Re-derive the P1 normal forms by hand (two lines each); re-run
   `a26_touch_identities.py` (~1 min) and confirm all residuals are exact zeros and
   P6's witness values are the printed rationals.
2. Re-derive Lemma N.1 from Lemma B.1 + Lemma Z.1 (one paragraph); check the strict-
   positivity argument (ii) uses ζ-continuity correctly.
3. Re-derive Theorem T.2 in full, hardest at (0) (§10.2 item 1) and (4) (the
   substitution into F); check the mirror (i₀ = 2) case's signs.
4. Check Theorem T.3's witness against every pointwise invariant proven in rounds
   22–25 (§10.2 item 5) — try to find a proven pointwise fact that excludes it.
5. Re-derive Theorem T.5 by hand (∂_yW, ∂_y²W, ∂τW, the collection via
   χ′² ± χ′ − 2χ) and Theorem T.6's substitution; re-run P3/P4.
6. Check Corollary T.4's μ(x)-arithmetic and the endpoint cases (a/3, b/3 at
   x = 1/3, 2/3), and §6.3's threshold scan (P6c).
7. Re-run `a26_touch_numerics.py` (ref ≈ 4 min, quad ≈ 15 min, asym ≈ 3 min,
   sequential); cross-check max-ζ columns against a25's committed tables; confirm
   the Ω/G margins, the δ ≥ 0 flank readings, the κ_eff column, and the model-scope
   caveat (§10.3).
8. Consistency sweep §9 against the primary texts — especially item 6 (attempts
   19–21: confirm the no-contact argument from RG.1/RG.3/RG.4's statements, not
   inherited) and item 5 (attempt 3's G2-M status).
9. Literature guard: re-run §12's searches; confirm the cooperative-systems
   characterization is honest and nothing found signs a non-quasi-monotone linear
   source at a touch.
10. Scope discipline: the note must nowhere claim (SGN₂), (MON_Σ), (CAP), G2-M
    (unconditionally), Gap G2, or OP-A resolved; check §0, §§4–7, §10.

## 12. Literature (fresh searches this round)

Searched (WebSearch, 2026-08-21): (i) maximum-principle touching-point arguments for
coupled parabolic systems where the obstruction is an unsigned *linear* source at the
touch; (ii) monotonicity/sign preservation for two-component quasilinear parabolic
systems with non-cooperative coupling. Findings: the entire touching-point literature
for systems runs through **quasi-monotone (cooperative) coupling** — strong maximum
principles for weakly coupled cooperative systems (e.g. the viscosity-solutions line),
invariant-region theory (Chueh–Conley–Smoller; Weinberger), generalized principal
eigenvalues for cooperative systems (arXiv:2109.09578) — all requiring exactly the
off-diagonal sign our source violates: ∂F/∂η₂ = −2β²χC changes sign with C, and on
{x ≤ ½} (C > 0 under the dossier) the system is *competitive* — the other component's
negativity pushes η₁ up, which is the entire difficulty (already recorded in rounds
22 and 25; re-confirmed unchanged). Scalar strong-maximum-principle refinements
(Vázquez-type) and non-monotone maximum principles concern zeroth-order terms in the
*own* component, not cross-component linear sources. **Nothing found signs Ω₁ or
handles a non-quasi-monotone linear source at a touch off the shelf; no external
result is load-bearing anywhere in this note.** (Sources consulted: the searches'
result sets as listed in the verification transcript; representative anchors:
arXiv:2109.09578; the AMS/PAMS strong-maximum-principle-for-systems notes; the
Chueh–Conley–Smoller and Weinberger invariant-region classics as characterized in
attempt 22 §6.3 and attempt 25 §12.)

## Citations

- Attempts 1–25 of this thread and their verifications, as cited inline.
  Load-bearing: attempt 25 (Theorem Q.1, Lemma Q.2, Theorems Q.3/Q.4, Proposition
  Q.6, Corollary Q.7, §7.1's obstruction location, §8's tables), attempt 24 (Lemma
  Z.1's ζ-continuity and traces; Lemma Z.5's structure for the H₃-caveat), attempt
  23 (Lemma G.1, the S4 solver), attempt 22 (Lemma B.1; the (SGN)-naming, §1.2),
  attempt 3 (G2-M's statement and N ≥ 3 refutation, for §2/§9), attempts 19–21
  (for §9 item 6's no-contact re-verification).
- B. Qiao & J. Zhang, arXiv:2506.12281 ([QZ]) — the model class.
- arXiv:2109.09578 (generalized principal eigenvalues, cooperative parabolic
  systems) — §12 background only; NOT load-bearing.
- K. Chueh, C. Conley, J. Smoller, *Positively invariant regions for systems of
  nonlinear diffusion equations* (Indiana Univ. Math. J. 26 (1977)); H. Weinberger's
  invariant-set theory — §12 background only (as in attempts 22/25); NOT load-bearing.
