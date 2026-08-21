# Problem 4, Attempt 29 — the martingale collapse: Z̄ ≡ 0 on every Q(c,R) branch (a one-page parabolic rigidity that has been available, unexploited, since round 25), the two-component system collapses to a scalar law a = (1−x)D, b = xD, the (SGN₂⁺_κ) touch functional becomes κD⁴·P with P ≥ (1−x)² > 0 — (SGN₂⁺_κ) PROVEN for all κ ∈ (0,½) at every horizon, hence (SGN₂), (MON_Σ), (CAP), and the quantitative half of Gap G2 all close for the quadratic family, and the realizable-Markov-branch rigidity chain V.4 ← S.1 ← G.6 ← Z.6 ← Q.3 runs end-to-end conditional only on classicality + branch existence

**Date:** 2026-08-22. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–28. Code (all new this round, in `research/problem4_kyle_back/`):
`a29_collapse_identities.py` (R1–R8: the homogeneous Z̄-equation from (Ẑ_y), the
x-chart form, the invariant-manifold tangency and the closed scalar law, the full
dictionary, the touch closure G₁ = κD⁴P with the factorization/positivity certificates,
the mirror, the κ = 0 exact marginality, the slice cross-checks — all residuals exact
symbolic zeros → `a29_collapse_identities_out.txt`); `a29_collapse_numerics.py` (the
independent end-to-end test: max|Z̄| measured through the primitive w-system solver —
which never sees the (Ẑ_y) algebra — on quad at two resolutions to τ = 8, plus the
ref/asym contrast → `a29_collapse_all.txt`). Inherited guard: `a25_quad_chart.py`
re-run this round, all P1–P7 residuals 0 (the (Ẑ_y) display is the one load-bearing
inherited input).

**Task, as set for this round.** Attack Conjecture (RATIO) — prove it, sharpen it, or
refute it — as the flagged bottleneck of the corner program; or close the corner by the
dynamical a-profile route flagged by attempt 28 §7 item 2. The round does neither as
posed: it finds a third object that supersedes both.

---

## 0. Summary of results

**Verdict in one paragraph.** The round was tasked with Conjecture (RATIO) and with the
dynamical a-profile bound; preparing the attack (re-deriving what the v-field s/D does
at a touch) exposed something the thread has owned, unexploited, since round 25:
Theorem Q.1(iii)'s Σ-equation says the source *damps Σ toward χ′D* — and the deviation
**Z̄ = ½(Σ − χ′D) = xẐ¹ + (1−x)Ẑ², the belief-weighted average of the transformed
edges, satisfies a homogeneous linear parabolic equation with zero initial and zero
boundary data** (Lemma C.0, machine check R1: ∂τZ̄ = ½q²(∂_y² − χ′∂_y)Z̄ − 2β²χDZ̄;
in the x-chart the first-order term vanishes identically, R1b). A one-page weak
maximum principle then gives the round's structural result, **Theorem R.1 (the
martingale collapse; PROVEN): Z̄ ≡ 0 on every Q(c,R) (REG°)-branch — equivalently
a = (1−x)D and b = xD identically — and the whole two-component system collapses to
one scalar degenerate-parabolic law ∂τD = ½β²D²χ·∂ₓ²(χD)**, with the exact dictionary
η₁ = −χD + (1−x)δ, η₂ = −χD − xδ, s = −2χD + χ′δ, SP = χD, C = (1−x)D, C̃ = xD. The
collapse is *family-specific*: the same computation for general admissible H leaves a
nonzero source, and the committed numerics measure max|Z̄| ≈ 10⁻⁵ (discretization
level, resolution-converging) on quad against 2–6·10⁻² (genuine, O(1)-stable) on ref/asym
— the independent end-to-end confirmation, through the primitive w-solver that never
sees the (Ẑ_y) algebra. On the collapsed branch the touch program then closes
completely: at any interior first (SGN₂⁺_κ)-touch the collapse *pins* the gradient,
δ\* = x\*D\*(1 − κD\*), and attempt 26's touch functional evaluates exactly (R4) to

> **G₁ = κD\*⁴·P(x\*, ε), ε := κD\* < 1, P = 1 + 2x − 2x(2+x)ε + 3x²ε²,
> with P ≥ (1−x)² > 0 on ε ∈ [0,1]** (roots of P sit at ε = 1/x and (1+2x)/(3x),
> both > 1 interior; mirror component: G₂ = κD⁴P(1−x, ε) ≥ κD⁴x²) —

contradicting T.6's necessary G₁ ≤ 0. **Theorem R.2 (PROVEN): (SGN₂⁺_κ) holds on
[0,T] for every κ ∈ (0,½), every T, every Q(c,R) (REG⁴)-branch; letting κ ↑ ½,
ζ_i ≤ −D²/2 pointwise** (saturated on the lines, where ζ = −2 = −D²/2 — the measured
κ_eff = 0.5000 pin of a26 §8 was this equality). The κ = 0 functional is *exactly
marginal* on the collapsed branch (Ω_i = 0 identically at a collapsed touch, R6) —
the structural reason the κ = 0 sign program resisted every pointwise argument for
28 rounds, and why the κ > 0 conjugate barrier was the right lens: it converts exact
marginality into the strict margin κD⁴(1−x)². Downstream (Corollary R.3): **(SGN₂),
(MON_Σ), and (CAP) are PROVEN for the Q(c,R) family** ((CAP) via Theorem Q.3 with
c = ⅝e^{8β²T}); the quantitative half of Gap G2/(REG‴) closes; and the full rigidity
chain V.4 ← S.1 ← G.6 ← Z.6 ← Q.3 runs end-to-end: **for every Q(c,R) cost and every
horizon T, the realizable Markov branch has trivial variational kernel 𝒦₀(𝐋_T) = {0}
against arbitrary path-dependent perturbations — no bifurcation from the branch at
any horizon — conditional on exactly two hypotheses: (REG⁴)-classicality and branch
existence** (PROVEN-modulo, §5's twice-run hypothesis audit). The corner program
dissolves rather than resolves (Corollary R.4): Conjecture (RATIO), the dynamical
a-profile bound (which holds in the exact form θ = D\*/2 — reproducing attempt 28's
measured θ ∈ [0.30, 0.75] digit-for-digit), and the collar modulus are all *mooted*
— all three channels close at once through R.2, at every interior x. **What remains
open for OP-A (§6, stated plainly): (REG⁴)-classicality, branch existence beyond
[QZ]'s small time, non-Markov equilibria, and every admissible H outside the
quadratic family — where the collapse provably does not hold (measured Z̄ ≠ 0 on
ref/asym) and (CAP)/(SGN₂) remain open exactly as before.** Attempt 19's off-branch
multiplicity is untouched (re-checked from RG.1/RG.3/RG.4, §5 item 7). Nothing in
attempts 1–28 is refuted.

Item by item:

1. **(Lemma C.0 — the homogeneous Z̄-equation; PROVEN, machine checks R1/R1b.)**
   From Theorem Q.1(ii)'s (Ẑ_y) alone: ∂τZ̄ = ½q²∂_y²Z̄ − ½q²χ′∂_yZ̄ − 2β²χD·Z̄,
   the identity 1 − 4χ − χ′² = 0 killing every inhomogeneous term; x-chart form
   ∂τZ̄ = ½β²D²χ²∂ₓ²Z̄ − 2β²χD·Z̄ (drift-free). Z̄(0,·) = 0 (initial data),
   Z̄ → 0 on both lines (B.1's traces).
2. **(Theorem R.1 — Z̄ ≡ 0, the collapse and the dictionary; PROVEN, R2/R3.)**
   Weak maximum principle with the e^{−λτ}-shift on each compact slab (min D > 0
   there; zeroth-order coefficient has the good sign); the invariant-manifold
   tangency and the closed scalar law machine-verified (R2a–c); the dictionary
   (R3a–h) including the v-identity −v = 2χ − χ′u and the general-jet deficit
   identity s + D/2 = χ′²D/2 + χ′δ + 2∂_yZ̄.
3. **(Theorem R.2 — the touch closure; PROVEN, R4/R5.)** The forced touch gradient,
   the exact evaluation G₁ = κD⁴P, the certificate P ≥ (1−x)² on ε ∈ [0,1]
   (∂_εP = −2x(2 + x − 3xε) < 0 for ε ≤ 1, P(x,1) = (1−x)²), the mirror, and the
   first-failure contradiction. Consequences: (SGN₂⁺_κ) all κ ∈ (0,½), all τ;
   ζ_i ≤ −D²/2.
4. **(κ = 0 marginality — the 28-round resistance explained; PROVEN, R6.)**
   Ω₁ = Ω₂ = 0 identically at collapsed touches: the (SGN₂) touch inequality is
   degenerate-critical on the actual branch manifold; every pointwise argument had
   to fail (T.3), every static profile argument had to fail (M.5), and the working
   proof had to route through a strict-margin barrier plus a branch-manifold
   rigidity. Also R7: the partner sits strictly inside at a touch, with margin
   exactly δ\* — no simultaneous two-component touch.
5. **(Corollary R.3 — the cascade; PROVEN / PROVEN-modulo.)** (SGN₂), (MON_Σ),
   (CAP) for Q(c,R); Gap G2's quantitative half closed; V.4's kernel triviality at
   every horizon for the family, modulo (REG⁴)-classicality + branch existence.
6. **(Corollary R.4 — the corner program dissolved.)** (RATIO) mooted (still
   numerically true at the extended horizon — max|u| = 0.1416 at τ = 6 on quad,
   decelerating, vs g_crit ≈ 0.484 — recorded, no longer load-bearing); the
   a-profile bound exact with
   θ = D/2; the three a28 §7 channels all closed by one mechanism; J.3's pincer
   explained (the collapsed slice ratio sits exactly 2κD² + O(D³) below the
   failure edge, R8b).
7. **(Numerics; NUMERICAL.)** quad (τ to 8, two resolutions, the long-horizon
   extension the task asked for): max|Z̄| = 5.3·10⁻⁶ → 2.1·10⁻⁶ (primary) and
   9.7·10⁻⁶ → 2.9·10⁻⁶ (guard) — *decaying along the flow* and scaling ≈ linearly
   with Δτ (the guard doubles Δτ and shows ≈ 1.8× the value): pure discretization;
   colr := a\*/((1−x\*)D\*) = 1.0000 at every output; κ_eff ≥ 0.5000 at every
   output (0.5000 exactly through τ = 2.5); max(−v) = 0.5000 pinned (the
   dictionary's −v = 2χ − χ′u at x = ½); θ = D\*/2 to all printed digits while
   the envelope binds (τ ≤ 4) — attempt 28's measured θ-trend was the collapse in
   disguise; max|u| = 0.1416 at τ = 6, decelerating, factor 3.4 below
   g_crit(49/100). ref/asym: max|Z̄| = 2.1–5.9·10⁻², three-plus orders larger at
   comparable resolution, with colr 0.79–0.93 ≠ 1 — the collapse is measurably
   absent off the quadratic family. Fidelity: mass = −2.0000 on the primary
   through τ = 6; the τ = 8 primary row (mass −2.07) and the guard's τ ≥ 6 rows
   are boundary-layer-degraded (q₀²τ vs Y containment, the known mechanism) and
   quoted only with that flag.

**Nothing in attempts 1–28 or their verifications is refuted.** The two flagged
successor targets ((RATIO); the dynamical a-bound) are both answered by being
subsumed. **OP-A itself remains open** — through classicality, existence, non-Markov
equilibria, and general H — but the sign/cap/touch program that rounds 22–28 built
for the realizable quadratic family is, for that family, **finished**.

---

## 1. Target and standing frame

### 1.1 Standing objects (read from attempts 21–28, used as proven)

All notation as in attempt 28 §1.1: N = 2, Q(c,R) with R > 2, β = 1/c, chart
y = logit(x), χ = x(1−x), χ′ = 1 − 2x, state a := Ẑ¹, b := −Ẑ², D = a + b ∈ (0,2],
**Z̄ := xẐ¹ + (1−x)Ẑ² = xa − (1−x)b = ½(Σ − χ′D)** (Σ := Ẑ¹ + Ẑ² = a − b), q = βD;
η_i = ∂_yẐ_i = χζ_i, δ = η₁ − η₂ = ∂_yD, s = η₁ + η₂ = ∂_yΣ; u := δ/D, v := s/D
(attempt 27's ratio fields); SP = x(2−3x)a + (1−x)(3x−1)b, C = 2(1−x)D − a,
C̃ = 2xD − b. Used as proven (all twice-CONFIRMED): Theorem Q.1 (the (Ẑ_y) chart
collapse — the round's single load-bearing input, its machine check P1–P7 re-run
clean this round; the (D,Σ)-form and the β²-rescaling (iv)), Lemma Q.2 (the
(η)-equations, F, the mass identity), Theorem Q.3 ((SGN₂) ⟹ (CAP)_c, c = ⅝e^{8β²τ}),
Corollary Q.7, Lemma B.1 (traces a: 2→0, b: 0→2, D = 2 on the lines), Lemma Z.1
(ζ-continuity up to the boundary, the slope traces), Lemma G.1 (D ∈ (0,2], |Z̄| ≤ 2),
attempt 26's Lemma N.1 and Theorems T.2/T.5/T.6 (the touch dossier and the
conjugate-barrier reduction: a first (SGN₂⁺_κ)-failure forces an interior touch with
G₁ ≤ 0, G₁ as displayed in §3), attempt 27's J.2/J.3/J.4 and attempt 28's M.1–M.5
(consumed only for consistency cross-checks — none is load-bearing in the proofs
below). Standing regularity (REG°) for §2, (REG⁴) for §3 (T.6's needs); the
(SGN)/(SGN₂)/(SGN₂⁺_κ)/G2-M naming discipline of a26 §1.2 inherited unchanged.

### 1.2 How the round actually went (process, honestly)

The plan was task route (b): substitute attempt 28's τ-uniform floor into the
J.2 machinery, and in parallel set up the dynamical a-profile comparison argument.
Preparing the latter required the exact evolution of s + D/2 (the natural barrier
variable suggested by the touch dictionary −v\* = g\* + 2κχ\*D\*, itself a one-line
consequence of Theorem M.3), and the s + D/2 computation kept producing the
combination Σ − χ′D. Writing the evolution of that combination directly — i.e. of
Z̄ — produced Lemma C.0: every inhomogeneous term cancels, through the identity
1 − 4χ − χ′² ≡ 0. From there the round is one page of standard parabolic uniqueness
plus one exact polynomial evaluation. Neither (RATIO) nor the a-profile bound was
ever attacked head-on; both are subsumed (§4). The v-dictionary that started the
chain survives as machine check R3h and is recorded in §2.4 because it explains two
previously-mysterious measured pins (max(−v) = 0.5000 and κ_eff = 0.5000 on quad,
a26 §8 / a27 §7).

### 1.3 Why this was available since round 25, and missed (mandated archaeology)

Theorem Q.1(iii) (attempt 25) displays ∂τΣ = ½q²(∂_y²Σ + ∂_yD) − 2β²χD(Σ − χ′D)
and *names* the source "a damping of Σ toward the profile χ′D". Three facts were
never put next to each other: (i) the initial data sit exactly on the damping
target (Σ₀ = 2 − 4x = χ′D₀, i.e. Z̄₀ ≡ 0 — equivalently a25's own repeatedly-used
fact that Z̄ measures the deviation); (ii) the boundary traces pin Z̄ = 0 on both
lines for all τ (B.1); (iii) the *forcing* of the deviation field vanishes
identically — the ∂_yD-term of the Σ-equation and the χ′-transport of the target
cancel against the damping structure (machine check R1; the cancellation is the
scalar identity 1 − 4χ − χ′² = 0). Each of (i)–(iii) is elementary; their
conjunction is the theorem. The direct predecessors treated Z̄ as a free state
variable throughout — the T.3 and M.5 witnesses all carry Z̄ ≠ 0 essentially, and
a27's quad numerics printed max|v| = 0.5000 with the annotation "pinned by the
initial-data shape" where the true mechanism was Z̄ ≡ 0 (§2.4). This is the same
class of archaeology as attempt 28's Lemma M.4⁰ (S.1's envelope unexploited for
six rounds), one level deeper. Recorded per the discipline that found both.

---

## 2. Lemma C.0 and Theorem R.1 — the martingale collapse (PROVEN)

### 2.1 Lemma C.0 — the homogeneous Z̄-equation (machine checks R1, R1b)

**Lemma C.0.** For Q(c,R) (R > 2), along any (REG°)-branch, on (0,T)×(0,1):

> **∂τZ̄ = ½q²·∂_y²Z̄ − ½q²χ′·∂_yZ̄ − 2β²χD·Z̄**  (y-chart), equivalently
> **∂τZ̄ = ½β²D²χ²·∂ₓ²Z̄ − 2β²χD·Z̄**  (x-chart; the first-order terms cancel
> identically: ∂_y² − χ′∂_y = χ²∂ₓ²) —

a **linear parabolic equation in Z̄ with no source**. Moreover Z̄(0,·) = 0 (the
initial data A₁ = 2(1−x), A₂ = −2x give Z̄₀ = 2x(1−x) − 2x(1−x) = 0) and
Z̄(τ, 0⁺) = Z̄(τ, 1⁻) = 0 for all τ ∈ [0,T] (Lemma B.1's pinned traces with the
state confinement: xa → 0 and (1−x)b → 0 at both lines; Z̄ extends continuously to
the closed rectangle by (REG°)/Lemma G.1).

*Proof.* From Theorem Q.1(ii), ∂τẐ₁ = ½q²(∂_y² + ∂_y)Ẑ₁ − 2σX̄ and
∂τẐ₂ = ½q²(∂_y² − ∂_y)Ẑ₂ − 2σX̄ with σX̄ = β²χDZ̄. Since x is τ-independent,
∂τZ̄ = x∂τẐ₁ + (1−x)∂τẐ₂. The common source enters with total weight
x + (1−x) = 1, giving the damping term −2β²χDZ̄ at once. For the rest: with
∂_yx = χ, one computes x∂_y²Ẑ₁ + (1−x)∂_y²Ẑ₂ = ∂_y²Z̄ − χχ′D − 2χδ and
x∂_yẐ₁ − (1−x)∂_yẐ₂ = ½(δ − χ′s); substituting s = 2∂_yZ̄ − 2χD + χ′δ (the
definitional identity Σ = 2Z̄ + χ′D differentiated) and collecting, every term not
carrying Z̄ or its derivatives appears with the factor 1 − 4χ − χ′² ≡ 0. Machine
check R1 verifies the display as an exact identity in the (Ẑ¹, Ẑ²)-jet, on the
literal (Ẑ_y) right-hand sides; R1b verifies the chart conversion. The trace and
initial values are the cited lemmas. ∎

**Remark C.0′ (the name).** Z̄ = xẐ¹ + (1−x)Ẑ² is the belief-weighted average of
the transformed edges — the market's own expectation of Ẑ under the posterior x.
"Martingale collapse" is interpretive shorthand for its vanishing; nothing below
depends on the interpretation. Note the equation is *exactly* the Z̄-damping that
σX̄ = β²χDZ̄ already displays: the branch is damped toward the manifold {Z̄ = 0}
and — the new content — is never forced off it.

### 2.2 Theorem R.1 — Z̄ ≡ 0 and the scalar collapse (machine checks R2a–c, R3a–h)

**Theorem R.1 (the martingale collapse).** On any Q(c,R) (REG°)-branch on [0,T]:

(i) **Z̄ ≡ 0 on [0,T]×[0,1]**; equivalently **a(τ,x) = (1−x)·D(τ,x) and
b(τ,x) = x·D(τ,x) identically** (xa = (1−x)b);

(ii) the system collapses to the **closed scalar law**

> **∂τD = ½β²D²·(∂_y²D + χ′∂_yD − 2χD)**  (y-chart)
> **= ½β²D²·χ·∂ₓ²(χD)**  (x-chart),

with D = 2 on the entire parabolic boundary (τ = 0 and both lines), and each of
the two (Ẑ_y) equations is exactly the (1−x)- resp. (−x)-multiple of (ii) on the
manifold (tangency, R2a/R2b; the x-chart identity ∂_y²F + χ′∂_yF − 2χF = χ∂ₓ²(χF),
R2c);

(iii) **(dictionary)** on the branch: η₁ = −χD + (1−x)δ, η₂ = −χD − xδ,
s = −2χD + χ′δ, ζ₁ = −D + (1−x)∂ₓD, ζ₂ = −D − x∂ₓD, SP = χD, C = (1−x)D,
C̃ = xD (R3a–f), and in ratio variables **v = −2χ + χ′u**; in particular
−v(τ, ½) = ½ identically for all τ, and under (SGN₂) the dictionary reads
η₁ ≤ 0 ⟺ u ≤ x and η₂ ≤ 0 ⟺ u ≥ −(1−x): **(SGN₂) is itself a two-sided ratio
bound, u ∈ [x − 1, x], on the collapsed branch**;

(iv) **(deficit identity, general — no collapse assumed)** for any (REG°)-branch
of any admissible H: s + D/2 = ½χ′²D + χ′δ + 2∂_yZ̄ (R3h) — the term 2∂_yZ̄ is
the exact deviation of the v-field from its collapsed profile.

*Proof.* (i): Fix τ̄ ∈ (0,T]. On the compact slab Q̄ = [0,τ̄]×[0,1], D is
continuous and positive (interior positivity by Lemma G.1, boundary value 2 by
B.1), so m := min_{Q̄} D > 0 and the x-chart operator of Lemma C.0 has coefficients
½β²D²χ² (≥ 0, bounded, degenerate only at the lines) and 2β²χD ≥ 0. Let
w := e^{−τ}Z̄. Then ∂τw = ½β²D²χ²∂ₓ²w − (2β²χD + 1)w in the interior. Suppose
M := max_{Q̄} w > 0. The maximum is attained; it cannot sit at τ = 0 or on the
lines (w = 0 there); at an interior attaining point (τ₀, x₀) (with τ₀ ∈ (0, τ̄]):
∂τw ≥ 0 (left time-derivative at a running maximum), ∂ₓ²w ≤ 0, so
0 ≤ ∂τw ≤ −(2β²χD + 1)M ≤ −M < 0 — contradiction. Hence w ≤ 0; applying the same
to −w gives w ≡ 0, i.e. Z̄ ≡ 0 on every slab, hence on [0,T]. (The λ-shift makes
the zeroth-order strictly negative, so no strong maximum principle, Hopf lemma, or
non-degeneracy at the lines is needed — the argument is the thread's standard
ε/λ-shift pattern, as in Q.3/Q.6/J.2.) The equivalence with a = (1−x)D:
Z̄ = xa − (1−x)b = a − (1−x)D by a + b = D.

(ii)–(iii): substitution along the manifold; machine checks R2a–R2c and R3a–R3f
verify every display as an exact identity. For (iii)'s ratio form: v = s/D =
(−2χD + χ′δ)/D = −2χ + χ′u. (iv) is R3h, an identity in the free jet. ∎

**Remark R.1′ (independence of the verification).** The committed solver
(attempt 23 S4's loop, reused verbatim in a24–a28 and here) evolves the *primitive
w-system* with the implicit consistency solve for q — it never uses (Ẑ_y). The
measured max|Z̄| on quad (§7: ≈ 5·10⁻⁶ at the primary resolution, decreasing in τ,
scaling down with resolution; against 2–6·10⁻² on ref/asym) is therefore an
end-to-end test of Q.1(ii) + Lemma C.0 + Theorem R.1 through an independent
computational route, not a re-run of the same algebra.

**Remark R.1″ (scope: the collapse is family-specific).** For general admissible H
the two components of Theorem Z.0's B_i carry h ≠ 0 and N_i/ρ ≠ 1, the sources no
longer coincide, and the Z̄-equation acquires a genuine inhomogeneity; ref and
asym measure Z̄ ≠ 0 at O(10⁻²), O(1)-stable in τ (§7). Everything in §§3–5 is therefore
**Q(c,R)-scoped**; §6 states what this does and does not mean for OP-A.

### 2.3 What the collapse instantly explains (assessment)

Four measured facts of rounds 25–28, previously unexplained, are now identities:
(1) quad's max(−v) = 0.5000 at every output (a27 §7 item 1): −v = 2χ − χ′u has
value ½ at x = ½ identically; (2) quad's κ_eff = 0.5000 pin (a26 §8 item 4):
ζ₁ = −D + (1−x)∂ₓD equals −2 = −D²/2 at the right line — the κ ↑ ½ barrier of
Theorem R.2 is *saturated on the lines*; (3) attempt 28's measured θ ∈ [0.30, 0.75]
"decreasing along every flow": on the collapse a\* = (1−x\*)D\*, so against the
binding envelope 2(1−x\*) the ratio is **θ = D\*/2 exactly** — §7 reproduces
attempt 28's θ-column digit-for-digit from the D\*-column; (4) a27 §7 item 2's
"touches and the D-dip never co-locate": the near-touch point maximizes
ζ₁ = −D + (1−x)∂ₓD, which on a D-profile with an interior dip sits on the right
flank (∂ₓD > 0), never at the dip itself; (5) attempt 28 §10.3's observed
"∂ₓD(0) = −6 for every κ" at τ_w = ln(4)/4: the dictionary at x = 0 gives
ζ₁(τ,0) = −2 + ∂ₓD(τ,0), so Z.1's trace −2e^{4τ} forces
∂ₓD(τ,0) = 2 − 2e^{4τ} = −6 at e^{4τ_w} = 4 — the trace-pinned slope a28 found
by construction is the collapse evaluated at the corner.

### 2.4 The v-dictionary at a touch (the round's original route, recorded)

For completeness, the observation that started the round (one line from Theorem
M.3): at any component-1 first (SGN₂⁺_κ)-touch, η₁ = −κχD² and δ = η₁ − η₂ give
−s\* = δ\* + 2κχ\*D\*², i.e. **−v\* = g\* + 2κχ\*D\***; at the symmetric slice this
converts a27 J.3(i)'s failure edge into the requirement −v\* ≥ ½ + κD\*²(5/4 −
κD\*)/(1 − 3κD\*²) > ½ — a fixed-ceiling bound on the v-field with *positive*
closable width, in contrast to (RATIO)'s [g_crit, ½). This route is now moot
(Theorem R.2 closes every channel at once), but the dictionary is retained because
it is general-H (it consumes only M.3), while the collapse is not.

---

## 3. Theorem R.2 — the touch program closes: (SGN₂⁺_κ) for all κ, all τ (PROVEN)

### 3.1 The forced touch gradient

On the collapsed branch there is a single profile function D, so a touch condition
pins the gradient. At a component-1 first (SGN₂⁺_κ)-touch (T.6's dossier):
η₁(τ\*,x\*) = −κχ\*D\*², and the dictionary η₁ = −χD + (1−x)δ solves to

> **δ\* = x\*D\*(1 − κD\*) > 0** (R4a; consistent with the dossier's δ ≥ 0, strictly),

i.e. g\* = δ\*/D\* = x\*(1 − κD\*). Mirror (component 2): η₂ = −κχD² forces
δ\* = −(1−x\*)D\*(1 − κD\*) < 0 (R5a). The partner is strictly interior: at a
component-1 touch, η₂ + κχD² = −x\*D\*(1 − κD\*) = −δ\* < 0 exactly (R7) — so no
simultaneous two-component touch exists at any point, and T.6's single-component
reduction covers every case.

### 3.2 The exact evaluation of the touch functional

**Theorem R.2.** Let κ ∈ (0, ½) and let a Q(c,R) branch satisfy (REG⁴) on [0,T].
Then (SGN₂⁺_κ) holds on all of [0,T]×[0,1]. Consequently, letting κ ↑ ½:

> **ζ_i(τ,x) ≤ −D(τ,x)²/2 for all (τ,x), i = 1, 2** —

with equality on the lines (ζ = −2, D = 2 there): the sup-barrier is exactly
boundary-calibrated, which is the measured κ_eff = ½ pin of a26 §8.

*Proof.* Suppose not: τ\*_κ < T is a first failure. Theorem T.6 (twice CONFIRMED;
its hypotheses hold: (REG⁴), κ < ½ for the trace strictness −2 + 4κ < 0) produces
an interior touch point (τ\*, x\*), a component i₀, and — for i₀ = 1 — the
necessary inequality G₁ ≤ 0 with

> G₁ = 2D·SP − 2Cδ − 2κχD³ + κ(1−x)(1−3x)D⁴ + 6κ(1−x)D³δ + 3κD²δ² + 2κ²χD⁵,

evaluated at the touch configuration. Theorem R.1 (which applies at τ\* — (REG°)
is implied by (REG⁴), and Z̄ ≡ 0 needs no sign hypothesis whatsoever) supplies
a = (1−x)D, b = xD, hence SP = χD, C = (1−x)D, and §3.1's forced δ\* = xD(1−κD).
Substituting (machine check R4b, exact):

- the first three terms cancel identically:
  2D·SP − 2Cδ\* = 2χD²[1 − (1 − κD)] = 2κχD³, killing −2κχD³;
- the remainder collects to **G₁ = κD⁴·P(x, ε)**, ε := κD, with

> **P(x, ε) = 1 + 2x − 2x(2 + x)ε + 3x²ε² = 3x²(ε − 1/x)(ε − (1+2x)/(3x))** (R4c).

Both roots exceed 1 for x ∈ (0,1) (1/x > 1; (1+2x)/(3x) > 1 ⟺ x < 1), while
ε = κD ≤ 2κ < 1. On ε ∈ [0,1], ∂_εP = −2x(2 + x − 3xε) ≤ −2x(2 − 2x) < 0 (R4e),
so P is decreasing there and **P(x, ε) ≥ P(x, 1) = (1−x)² > 0** (R4d). Hence

> **G₁ = κD\*⁴·P(x\*, κD\*) ≥ κD\*⁴(1−x\*)² > 0** (D\* > 0 by Lemma G.1, x\*
> interior) — contradicting G₁ ≤ 0.

For i₀ = 2, the mirror substitution gives G₂ = κD⁴·P(1−x, ε) ≥ κD⁴x² > 0 (R5b,
R5c) — same contradiction. So no first failure exists and (SGN₂⁺_κ) holds on
[0,T]. The κ ↑ ½ statement: for fixed (τ,x), ζ_i(τ,x) ≤ −κD(τ,x)² for every
κ ∈ (0,½); take the supremum. Equality on the lines is Z.1's trace ζ₁(τ,1) = −2
against D = 2. ∎

**Remark R.2′ (why 28 rounds could not see this, exactly).** At κ = 0 the same
substitution gives Ω₁ = D·SP − Cδ = χD² − (1−x)D·xD = 0 **identically** (R6a;
mirror R6b): on the actual branch manifold, the (SGN₂) touch inequality
Ω₁ ≤ 0 is *satisfied with exact equality* at every hypothetical touch
configuration. The κ = 0 program was therefore degenerate-critical — no pointwise
argument could produce a strict contradiction (Theorem T.3's unsignability, and
Theorem M.5's static irreducibility, are two shadows of this equality), and no
refutation could be produced either (the flow sits *on* the critical manifold, not
on the failing side). The conjugate barrier κ > 0 tilts the criticality by exactly
κD⁴P, and the collapse evaluates that tilt in closed form. The margin κD⁴(1−x\*)²
also quantifies a26 §6.3's observation that the failure set 𝔅(κ) is nonempty for
every κ < ½: 𝔅(κ) is indeed nonempty as a semialgebraic set — but the collapse
manifold {a = (1−x)D} misses it entirely, at every κ, every D ∈ (0,2], every
interior x. The reachable-failure question of a28 §7 is thereby answered in the
strongest form: the reachable set is *empty*.

**Remark R.2″ (the deep corner, threaded).** At the symmetric slice the collapsed
touch ratio is g\* = ½(1 − κD\*) = ½ − κD\*/2, and a27 J.3(i)'s failure edge is
g₋(D) = ½ − κD/2 + 2κD² + O(D³): the branch sits **exactly 2κD² + O(D³) below the
edge** (R8b). The half-pincer of attempt 27 (edge → ½ from below as D → 0, no
ratio constant ≥ ½ admissible) was genuinely tight — the flow threads it with an
O(κD²) margin. A uniform ratio bound below g_crit (Conjecture (RATIO)) would
also have closed the slice corner, as J.4(6) proved — but the operative mechanism
at the touch turns out not to be the global sup of |u| at all: it is the exact
position of u on the collapse manifold, g\* = x\*(1 − κD\*), which no
Bernstein-type sup-estimate sees. The task's route (a) (a sharper Γ_w) was
attacking the right conjecture with a tool that could not express the answer.

---

## 4. Corollaries R.3–R.5 — the cascade (PROVEN / PROVEN-modulo)

**Corollary R.3 (the sign/cap program for Q(c,R); PROVEN).** On any Q(c,R)
(REG⁴)-branch on [0,T]:

(i) **(SGN₂)** holds: η_i ≤ 0 (κ → 0 in Theorem R.2, or directly ζ_i ≤ −D²/2 < 0);
in ratio form u ∈ [x−1, x] (§2.2(iii)); strictly, ζ_i ≤ −D²/2 with the barrier
saturated only on the lines.

(ii) **(MON_Σ)** holds: s = η₁ + η₂ ≤ 0, immediate from (i); the collapsed
profile is exact, s = −2χD + χ′δ.

(iii) **(CAP)** holds: Theorem Q.3 applies with (SGN₂) and gives (CAP)_c on [0,T]
with c = ⅝e^{8β²T} < ∞ — a finite constant for every horizon, which is all
Theorem Z.6 requires. Corollary Q.7's floor and Theorem J.2's Γ_w bound hold
unconditionally for the family; every (SGN₂)-conditional statement of rounds
25–28 is now unconditional on Q(c,R) (REG⁴)-branches.

*Proof.* As indicated; (iii) consumes Q.3's exact statement, whose hypothesis is
(SGN₂) on [0,T] — supplied by (i). ∎

**Corollary R.4 (the corner/outer/collar program dissolved; PROVEN).** For every
κ ∈ (0,½) the reachable failure set of (SGN₂⁺_κ) is empty (Theorem R.2), hence:
the slice/steep corner, the band-interior steep configurations, the
outer/SP-degenerate channel, and the collar channel of a28 §7's three-channel map
are all closed, at once, for all τ. In particular:

(i) **Conjecture (RATIO) is mooted** as a bottleneck. As a statement it remains
OPEN (no proof of sup|u| < g_crit is given here) and numerically supported at the
extended horizon (§7: max|u| = 0.1416 at τ = 6, decelerating, factor 3.4 under
g_crit(49/100) = 0.4842); nothing downstream consumes it any more.

(ii) **The dynamical a-profile bound of a28 §7 item 2 holds in exact form**: on
the branch, a = (1−x)D, so against the (SGN)-envelope 2(1−x) the ratio is
θ = D/2 ≤ 1, < 1 strictly wherever D < 2 — i.e. everywhere in the interior for
τ > 0 except in the collar limit, where θ → 1 (a ≡ envelope at the lines). The
a28-measured θ ∈ [0.30, 0.75], "decreasing along every computed flow", is
reproduced digit-for-digit as D\*/2 (§7) while the envelope binds. The
conjectured uniform θ < 1 is *false as stated* (θ → 1 at the lines) and
unnecessary — the outer channel closes through R.2, not through a θ-margin.

(iii) **The collar channel** (a28 §7 item 3, the flagged κ < ¼ lead) is closed
without a collar modulus: the touch functional is strictly positive at every
interior x, arbitrarily close to the lines included (the margin κD⁴(1−x)²
degenerates only *at* x = 1, which T.6's interiority already excludes).

**Corollary R.5 (realizable-branch rigidity for the quadratic family;
PROVEN-modulo (REG⁴)-classicality + branch existence).** Let H be any Q(c,R) cost
(R > 2), T any horizon, and suppose the Markov equilibrium branch exists on [0,T]
and is (REG⁴)-classical. Then the branch satisfies (SGN) (Theorem S.1), (SGN₂),
(CAP) (Corollary R.3), hence all hypotheses of attempt 21's Proposition V.3 +
Theorem V.2 via Corollary Z.8's re-conditioning, and therefore

> **𝒦₀(𝐋_T) = {0}: the variational kernel of the branch is trivial at every
> horizon, against arbitrary path-dependent (H4-gen) perturbations. No
> Lyapunov–Schmidt/bifurcation construction can produce a second equilibrium from
> the realizable Markov branch of any quadratic-family cost, at any horizon.**

*Proof.* §5 runs the hypothesis audit of the full chain twice, item by item. ∎

---

## 5. The composed chain, re-verified hypothesis by hypothesis

Per the standing instruction for any round claiming a closure: the chain
V.4 ← S.1 ← G.6 ← Z.6 ← Q.3 ← (this round) is audited here twice — first
downstream (what each link needs), then upstream (what each link delivers) — from
the cited primary texts, not from summaries.

**Pass 1 (needs, downstream → upstream).**

1. **Corollary V.4** (a21 §5.2, read from source this round): needs (a) branch
   existence on [0,T]; (b) (REG) (a21's C³-in-x with bounded ∂ₓu_i, ∂ₓ²u_i up to
   the boundary — later re-partitioned by rounds 23–24 into (REG⁴)-classicality +
   the quantitative caps); (c) (SGN) w₁ ≤ 0 ≤ w₂ (+ β^i ≥ 0 structural). Its
   conclusion: 𝒦₀(𝐋_T) = {0} against (H4-gen) perturbations.
2. **Theorem S.1** (a22): (SGN) holds under (REG°) alone — unconditional in signs,
   any admissible H, N = 2. Discharges V.4(c). ✓
3. **Theorem G.6 + Corollary Z.7/Z.8** (a23–a24): re-partition (REG) so that,
   under (REG⁴)-classicality + (CAP)_c, the bounded-gradient/bounded-second-
   derivative content of (REG) is *derived* (G.6's M-cap; Z.6's ζ-cap; Z.7
   assembling (REG″)(ii)); Corollary Z.8 (a24, re-read this round): V.4 holds
   conditional on (REG⁴)-classicality + (CAP) + branch existence. So the surviving
   quantitative need is exactly (CAP)_c, some finite c per T.
4. **Theorem Q.3** (a25): for Q(c,R) (REG⁴)-branches, (SGN₂) on [0,T] ⟹ (CAP)_c
   with c = ⅝e^{8β²T} < ∞. Surviving need: (SGN₂).
5. **This round's Theorem R.2 / Corollary R.3(i)**: (SGN₂) holds on every Q(c,R)
   (REG⁴)-branch, every T — via Theorem R.1 (needs (REG°), no sign hypothesis,
   machine check R1 + max principle) and Theorem T.6 (needs (REG⁴), κ ∈ (0,½)).
   Nothing else is consumed. ✓ Chain closes with residual hypotheses exactly
   {(REG⁴)-classicality, branch existence}, both Q(c,R)-scoped statements.

**Pass 2 (deliveries, upstream → downstream, checking scope tags).**

1. R.1/R.2 are proven for **Q(c,R) (REG⁴)-branches, every κ ∈ (0,½), every T** —
   the quantifier matches Q.3's consumption (a single family branch on [0,T]).
   No horizon restriction anywhere (the τ-windows of J.4 are not used).
2. Q.3's output (CAP)_c is a per-T finite constant — exactly Z.6's hypothesis
   form ((CAP)_c on [0,T], c constant); Z.6 additionally needs (UC)/(UC″), which
   the quadratic family satisfies on the sampled range (H″ = 1 on |z| ≤ R,
   |Ẑ| ≤ 2 < R — the consumption established and twice-verified in rounds 24–25;
   a27 §1.3 states this chain verbatim and was itself twice CONFIRMED).
3. Z.7/Z.8's output is V.4's (REG)-content minus classicality; S.1 supplies
   (SGN); V.4's proof (V.3 field admissibility with ρ_gen ≥ 1 by V.1(ii) under
   (SGN), then V.2) consumes nothing else — its kernel statement quantifies over
   path-dependent perturbations, not merely Markov ones. ✓
4. **Attempt 19 non-conflict, re-confirmed from source** (a21 §1.1–1.3 re-read
   this round): the proven kernel crossing of rounds 17–19 lives in the
   frozen/staged family — RG.1 (diagonal chords), RG.3 (deterministic
   coefficients), RG.4 (frozen weights) each violated by the realizable
   variational system, whose coefficients are the equilibrium's own random
   (θ^i, β^i, x). Theorem R.1–R.2 quantify over Q(c,R) (REG°/REG⁴)-branches —
   class-ℛ objects; no statement here touches the staged class; the off-branch
   crossing and this round's on-branch rigidity coexist exactly as a21 §5.2
   item 1 described. ✓
5. Scope tags: every use of R.1 in R.2 is at the touch time τ\* — legitimate
   since R.1 holds at *all* times with no sign hypothesis (unlike the closedness
   arguments J.2(c)/M.1′, no first-failure subtlety exists here). ✓

**What the chain does NOT contain, checked line by line (mandated).** No claim
that (SGN₂)/(CAP) hold for general admissible H (they are proven only on Q(c,R);
ref/asym measurably violate the collapse, §7, and a22–a24's general-H theorems
S.1/G.6/Z.6 remain conditional exactly as before on their own hypotheses). No
claim that OP-A is resolved (§6). No claim about non-Markov equilibria, N ≥ 3, or
existence. No claim that (REG⁴) holds — it is the surviving standing hypothesis,
exactly where 21 rounds have kept it.

---

## 6. What this does NOT close (honest scope; OPEN)

OP-A is global equilibrium uniqueness for the [QZ] class (attempt 2's framing:
all admissible H, all equilibria, all horizons). Against that target, this round
delivers the strongest statement of the thread and still leaves four gaps, each
stated plainly:

1. **(REG⁴)-classicality.** Every result here quantifies over classical branches.
   The classicality half of Gap (REG‴) — that the maximal branch *is*
   C⁴-classical up to each horizon — is untouched, and it is now the *only*
   PDE-analytic gap on the Q(c,R) counterexample side. (It is also where a
   failure would have to be dramatic: by a24's failure map, loss of classicality
   or of the chart gradient is the only remaining failure channel.)
2. **Branch existence beyond small time.** [QZ] give small-time existence;
   numerically robust to τ = 8+ (this round extends quad to τ = 6 clean); never
   proven. Unchanged.
3. **Non-Markov equilibria.** Corollary R.5 kills bifurcation *from the Markov
   branch* against arbitrary path-dependent perturbations. It does not rule out
   equilibria unreachable by perturbation from the branch — [QZ] themselves note
   the small-time-unique equilibrium need not be Markovian. Unchanged.
4. **General admissible H.** The martingale collapse is a rigidity of the
   quadratic family and provably not a general phenomenon (Remark R.1″; measured
   Z̄ ≠ 0 at O(10⁻²) on ref/asym, §7). For general H the sign/cap program stands
   exactly where attempt 24 left it: Gap G2 = (REG⁴)-classicality + (CAP), with
   S.1/G.6/Z.6 general and Q.3-onward family-specific. A successor aiming at
   general H now has a sharp question: **which admissible H admit an invariant
   graph a = φ(x, D) (a "collapse manifold") containing the initial data?** The
   quadratic family's φ = (1−x)D works because the two (Ẑ_y) sources coincide;
   the general-H obstruction is exactly the h ≠ 0 / N_i/ρ ≠ 1 terms of Theorem
   Z.0. Also open, and now interesting: whether a *perturbed* collapse
   (‖Z̄‖ small, with a source bounded by the H₃-size) can run a
   Gronwall-then-touch argument for near-quadratic H — the natural continuation,
   flagged, not attempted.

Also still open, for the record: (RATIO) as a statement (mooted, §4); the exact
large-τ behavior of the scalar law (min D → 0 or a positive floor — the a25 §8
item 5 question, now a question about one scalar degenerate PDE
∂τD = ½β²D²χ∂ₓ²(χD), D = 2 on the parabolic boundary — a cleaner object than the
thread has ever had for it); N ≥ 3; OP-B.

---

## 7. Numerics (NUMERICAL)

`a29_collapse_numerics.py` re-runs attempt 23 S4's logit-grid solver (update loop
verbatim, as in a24–a28) with the collapse diagnostics; committed table
`a29_collapse_all.txt`. Emphasis: the solver evolves the primitive w-system and
never touches (Ẑ_y) — see Remark R.1′. Models: quad = Q(1,3) (the exact family
member; by Q.1(iv) its τ-table is the Q(c,R) table at τ/c²) at Y = 36, N = 8401,
Δτ = 5·10⁻⁵ (primary; Y raised from a27's 26 so the left trace layer q₀²τ = 32
stays on the grid at τ = 8) and Y = 30, N = 7001, Δτ = 10⁻⁴ (guard), τ outputs
0.5–8; ref and asym at a26's guard resolutions to τ = 4 for the contrast columns.
Findings:

1. **The collapse, measured through the independent route.** quad max|Z̄|
   (interior mask): 5.33/5.08/4.58/4.14/3.77/3.01/2.43/2.08 ·10⁻⁶ at
   τ = 0.5…8 (primary) — *decaying along the flow* (the damping −2β²χD Z̄
   visibly at work on the discretization residue) — and 9.68 → 2.94 ·10⁻⁶ on the
   guard: doubling Δτ multiplies the residue by ≈ 1.8, i.e. the measured Z̄ is
   O(Δτ) solver error, not a field. Contrast: ref 2.05–2.51·10⁻², asym
   5.15–5.86·10⁻², both O(1)-stable in τ,
   three-plus orders above quad at comparable resolution, with the collapse ratio
   colr = a\*/((1−x\*)D\*) at 0.89–0.93 (ref) and 0.79–0.89 (asym) against
   **1.0000 at every quad output**. The collapse is real, exact on the family,
   and absent off it.
2. **The dictionary's pins.** quad κ_eff = 0.5000 at τ ≤ 2.5, then 0.5013/
   0.5152/0.5453 (the inf moves off the pinned line as the boundary layer
   steepens; theory: κ_eff ≥ ½ always, = ½ attained on the lines — both visible);
   max(−v) = 0.5000 at every output (the −v = 2χ − χ′u value at x = ½,
   §2.2(iii)); θ = D\*/2 to all printed digits at τ ≤ 4 (0.745/0.625/0.551/
   0.498/0.458/0.379), the envelope-binding regime; at τ = 6/8 the descent cap
   m₀ − κA₂ becomes the binding min and θ (0.349/0.343) detaches from D\*/2
   (0.319/0.280) exactly as the a28 machinery predicts. a28's committed θ and
   D\*-columns are reproduced where they overlap (0.75 → 0.46 through τ = 2.5).
3. **(RATIO) at the extended horizon (task item 3).** quad max|∂_y log D| =
   0.0859/0.1113/0.1230/0.1294/0.1333/0.1389/0.1416/0.1428 at τ = 0.5…8 —
   still monotone, decelerating (Δ per unit τ: 0.008 → 0.0006), factor 3.4 below
   g_crit(49/100) = 0.4842 at τ = 6. No sign of late-τ failure of (RATIO); the
   conjecture stays numerically comfortable at more than double attempt 27's
   tested horizon — recorded for the record, no longer load-bearing.
4. **Fidelity.** mass = −2.0000 (both components, 4 digits) on the primary
   through τ = 6 and on the guard through τ = 4; the primary's τ = 8 row
   (−2.0721/−2.0689) and the guard's τ = 6 (−2.0084) and τ = 8 (−35.9: the
   trace layer q₀²τ = 32 has left the Y = 30 grid entirely) are
   boundary-layer-degraded and are quoted above only where the flagged columns
   are boundary-insensitive (max|Z̄| interior; colr at x\* ≈ 0.71). Cross-checks
   against committed tables: quad min D 1.453/1.211/1.063/0.960/0.882 and ref
   min D 1.382/1.091/0.919/0.805, κ_eff 0.4497/0.4402/0.4421/0.4481, x\*, a\*
   columns reproduce a25/a26/a27/a28's committed values to the printed digits.

What the numerics do NOT establish: anything about non-(REG⁴) branches; the
τ → ∞ behavior of the scalar law (the τ = 8 rows are degraded; a clean long-run
of the *scalar* equation — one function, no w-system — is now cheap and is left
to a successor); general-H behavior beyond the two contrast models.

---

## 8. Consistency sweep against attempts 1–28

1. **Attempt 28.** M.1–M.4 hold on the collapse with everything computable in
   closed form (e.g. the excess fields: e₁ = −ζ₁ − κD² = D − (1−x)∂ₓD − κD² —
   nonnegativity is R.2 restated); Theorem M.5's witnesses carry Z̄ ≠ 0
   (checked: the κ = 49/100 witness has a\* = 12/25 = 0.48 against
   (1−x\*)D\* = 11/48 ≈ 0.229) — they satisfy the full *static* list and violate
   the new *dynamical* invariant, which is exactly the "closure must be
   dynamical" shape M.5 predicted. M.5's statement (scoped to the
   attempts-1–27 invariant list) is untouched. The §7-item-2 successor target is
   answered by R.4(ii): true in exact form, false in its uniform-θ form, moot
   either way. The measured-θ table is explained (§2.3). Nothing refuted.
2. **Attempt 27.** J.1/J.2/J.3/J.4 consumed unchanged and now unconditional on
   the family (R.3(iii)); the corner geometry is not just bounded but *threaded
   exactly* (Remark R.2″, machine check R8b agreeing with J.3(i)'s series);
   (RATIO) mooted, its numerical record extended (§7 item 3); a27 §9.4's bet
   ("a profile argument might close the whole small-D region without ever
   proving (RATIO)") is vindicated in a form stronger than it dared state.
3. **Attempt 26.** T.2/T.5/T.6 are the load-bearing touch machinery here,
   consumed exactly as stated; T.3's unsignability and T.4's band exclusions
   stand (T.3's configuration has Z̄ = −0.9: off-manifold, as it had to be);
   the T.6 failure set 𝔅(κ) remains nonempty as a static set — Theorem R.2
   proves the branch manifold misses it, which is the resolution T.3/M.5's
   caveats anticipated. κ_eff = ½'s pin explained (§2.3).
4. **Attempt 25.** Q.1(ii)/(iii) is the single load-bearing input of Lemma C.0 —
   its machine checks P1–P7 re-run clean this round (committed note in §-header);
   Q.2, Q.3, Q.6, Q.7 consumed as stated; Q.3's hypothesis discharge is the
   cascade's engine. The Σ-damping remark of Q.1(iii) is §1.3's archaeology.
5. **Attempts 22–24.** S.1 ((SGN), unconditional) and B.1/Z.1/G.1 power the
   boundary/initial data of Lemma C.0; G.6/Z.6/Z.7/Z.8's re-partition of (REG)
   is the chain's middle; their (UC)/(UC″)-consumption for the family is as
   established in rounds 24–25. Lemma M.4⁰'s envelope is saturated by the
   collapse exactly at D = 2 (a = 2(1−x) ⟺ D = 2) — consistent with equality at
   τ = 0 and on the lines.
6. **Attempts 17–21 (multiplicity vs rigidity).** Re-checked from a21 §1's
   RG-scope determination (§5 pass 2 item 4): the staged-class crossing is
   off-branch; R.5's kernel statement is on-branch; the dividing line (field
   existence/realizability) is exactly where a21 §5.2 drew it. A future reader
   should note the asymmetry is now sharp: off the realizable manifold,
   multiplicity (proven, a19); on it, rigidity (proven modulo classicality +
   existence, this round).
7. **Attempts 2–16.** The symmetric-sector, spectral, and frozen-family results
   are all upstream of a21's re-founding and enter only through the citations
   above; no statement here touches them. Attempt 3's G2-M naming discipline:
   this round proves (SGN₂) for Q(c,R), which is *not* attempt 3's unconditional
   no-bluffing claim for general H — the distinction is maintained (Lemma N.1's
   conditional package is consumed only inside T.2/T.6).
8. **The [QZ] paper.** Checked (abstract-level, this round): no collapse or
   proportional-structure result for a quadratic family is claimed there; their
   uniqueness is small-time, structure-free, and possibly non-Markov — no
   overlap with, and no anticipation of, Theorem R.1. (The Q(c,R) family itself
   is this thread's construction, a21 §6.)

---

## 9. Honest self-assessment

### 9.1 What is delivered, at what strength

- **Lemma C.0, Theorem R.1: PROVEN.** The proof is one machine-checked identity
  plus a textbook weak maximum principle in the thread's own standard ε/λ-shift
  pattern; the only load-bearing inherited input ((Ẑ_y)) is twice-CONFIRMED,
  machine-re-checked this round, and independently corroborated end-to-end by
  the primitive-solver numerics at 10⁻⁶ against 10⁻² off-family. This is the
  strongest-verified single statement the thread has produced.
- **Theorem R.2: PROVEN.** Consumes T.6 (twice CONFIRMED) + R.1 + one exact
  polynomial evaluation with a two-line positivity certificate (R4b–R4e).
- **Corollaries R.3–R.4: PROVEN** given the above (R.3(iii) via Q.3's exact
  statement).
- **Corollary R.5: PROVEN-modulo (REG⁴)-classicality + branch existence** — the
  same two hypotheses every V.4-descendant has carried; the audit is §5, run
  twice.
- **(RATIO): OPEN, mooted.** The κ ↑ ½ barrier ζ ≤ −D²/2: PROVEN. The scalar-law
  long-time question: OPEN, now cleanly posed.
- **OP-A: OPEN** — see §6's four gaps. No claim beyond Corollary R.5's exact
  statement is made anywhere in this note.

### 9.2 Where a verifier should push hardest

1. **The (Ẑ_y) dependency.** Everything rides on Q.1(ii)'s displays (both
   components carrying the *same* source −2σX̄ with σX̄ = β²χDZ̄). Re-derive by
   hand from Theorem Z.0's B_i with N_i/ρ ≡ 1, h ≡ 0; re-run `a25_quad_chart.py`
   AND `a29_collapse_identities.py`; then re-run the independent numerical test
   (`a29_collapse_numerics.py quad`, ~40 min) and confirm the O(Δτ)-scaling of
   max|Z̄| at a third resolution if in doubt. If (Ẑ_y) has a transcription error
   the entire round collapses — this is the single point of failure.
2. **The maximum principle's boundary discipline.** Z̄'s continuity up to the
   closed rectangle and the vanishing traces (B.1 + confinement — check the
   xa → 0 / (1−x)b → 0 reading at both corners); the left-time-derivative
   convention at a running maximum; the harmlessness of the degenerate
   χ²-coefficient at the lines (the argument never evaluates the operator
   there). Confirm no strong-maximum-principle or Hopf input is smuggled in.
3. **The touch-closure algebra.** Re-derive δ\* from the dictionary by hand;
   re-expand G₁ = κD⁴P by hand (the three-term cancellation first); check the
   root computation of P and the ε ≤ 1 monotonicity certificate; check the
   mirror's sign conventions (δ ≤ 0, the −6κxD³δ term). Then check the *logic*:
   T.6's G₁ ≤ 0 is necessary at a first failure; R.1 holds at τ\* with no
   closedness argument needed; strict positivity contradicts. Confirm κ ∈ (0,½)
   is used where needed (ε < 1; trace strictness) and that the κ ↑ ½ sup step is
   pointwise-legitimate.
4. **Scope tags.** Family-specificity (Remark R.1″) honored at every claim;
   §5's "does NOT contain" list against the actual text; §6's four gaps present
   and none silently discharged.
5. **The archaeology's honesty.** Confirm Z̄ ≡ 0 (or the collapse in any form)
   genuinely appears nowhere in attempts 1–28 as a stated result (the round's
   novelty claim): the closest passes are a25 Q.1(iii)'s damping remark, a26
   §8's κ_eff pin, a27 §7's max|v| = 0.5000 annotation — all consistent with,
   none stating, the collapse.

### 9.3 Honest process notes

- The round set out to do something else entirely (§1.2) and the collapse was
  found by writing the deviation variable's evolution while preparing a
  comparison argument. The order of operations, exactly: the Z̄-equation was
  derived by hand twice (once from the (D,Σ)-form, once from (Ẑ_y) directly),
  then a cheap scratch Z̄-measurement was run (quad 1.3·10⁻⁵ vs ref 2.4·10⁻² —
  the decisive split, before any exact check), then the sympy identities and
  the committed two-resolution run. The discovery was analysis-first,
  numerics-confirmed; no fitting to data occurred at any stage.
- The first draft of the §0 summary quoted three numerical values from memory
  before the committed run finished; all three were wrong by 1.5–2× and were
  corrected from the committed table before commit. Recorded because it is
  exactly the class of error the house discipline exists to catch.
- The τ = 8 quad rows were kept in the committed table with their degraded mass
  values visible, rather than trimmed to τ = 6, so the boundary-layer
  containment failure is documented not hidden (Y = 36 vs q₀²τ = 32 is
  marginal; a successor wanting clean τ ≫ 8 should evolve the scalar law
  directly).
- What I would bet against myself on (§9.2 item 1 aside): that some regularity
  subtlety in reading Z̄'s boundary continuity off (REG°)+G.1 needs a line more
  than Lemma C.0 gives it. Mitigation: (REG°) as defined in a22 §1 includes
  joint continuity of the Ẑ_i on the closed rectangle, which is literally all
  that is used.

### 9.4 On the anomaly of the result

A one-page argument closing a 28-round program should be treated as suspicious
by default. Three factors make it credible: (i) the mechanism is a *cancellation*
(1 − 4χ − χ′² = 0) — precisely the kind of structure that pointwise-inequality
campaigns walk past, and the thread's two previous archaeology events (S.1's
envelope, round 28; the Q.1(iii) damping remark, §1.3) show this blind spot
operating; (ii) the result explains, at once and quantitatively, four
previously-unexplained measured pins (§2.3) — retrodiction of that specificity
is hard to fake; (iii) the κ = 0 exact marginality (R6) explains why the
program was hard in exactly the way it was hard — the answer sits on the
critical manifold of the question. The adversarial pass should still assume it
is wrong and attack §9.2 item 1 first.

---

## 10. Verification checklist for the adversarial pass

1. Re-run `a29_collapse_identities.py` (~2 min): all 26 residuals exact zeros,
   the root list [4/3, 2] as printed.
2. Re-run `a25_quad_chart.py` (~6 min): P1–P7 residuals 0 (the inherited single
   point of failure, §9.2 item 1); re-derive (Ẑ_y)'s common source by hand from
   Z.0's closed forms.
3. Re-derive Lemma C.0 by hand (half a page: the weighted sum, the s-identity
   Σ = 2Z̄ + χ′D, the 1 − 4χ − χ′² cancellation) and the maximum principle
   (§9.2 item 2's checklist).
4. Re-derive §3's touch closure by hand (one page: forced δ\*, the three-term
   cancellation, P's roots and monotonicity, the mirror, the κ ↑ ½ sup).
5. Re-run `a29_collapse_numerics.py` (quad ~40 min, ref/asym ~6 min):
   max|Z̄| columns at both quad resolutions (O(Δτ)-scaling), colr = 1.0000,
   κ_eff ≥ 0.5000, max(−v) = 0.5000, θ vs D\*/2, mass fidelity flags; cross-check
   the overlap columns against a25–a28's committed tables.
6. Audit §5's chain twice, from the primary texts of V.4, S.1, G.6, Z.6/Z.7/Z.8,
   Q.3 — hypothesis by hypothesis, scope tag by scope tag — and §5's "does NOT
   contain" list against the whole note.
7. Audit §6: the four gaps present, none silently discharged anywhere; no
   OP-A-resolution claim anywhere in the note.
8. The novelty/archaeology claim (§9.2 item 5): grep attempts 1–28 for any
   statement of Z̄ ≡ 0 / the collapse.
9. Scope discipline: every theorem carries its family tag (Q(c,R)) and
   regularity tag ((REG°)/(REG⁴)); Remark R.1″'s negative claim is backed by the
   committed ref/asym numbers.

---

## 11. Literature (fresh searches this round)

The task's item 5 (time-uniform gradient bounds via entropy methods) was mooted
before any search was needed: no Bernstein-type estimate appears anywhere in the
final argument. One check was run instead (WebFetch, 2026-08-22): the [QZ]
primary text (arXiv:2506.12281) — confirming no quadratic-family collapse,
proportional-structure equilibrium, or belief-weighted-average identity appears
there, and that its uniqueness result is small-time and structure-free (§8
item 8). No external result is load-bearing anywhere in this note; the
invariant-manifold mechanism (linear damped equation for the deviation, zero
data, uniqueness) is textbook parabolic theory and is cited as such
(cited-standard: the weak maximum principle for classical solutions of linear
parabolic equations with bounded coefficients and favorably-signed zeroth order,
e.g. Protter–Weinberger / Friedman, any edition — used in the λ-shifted form,
which makes the zeroth order strictly favorable and needs no boundary-point
lemma).

## Citations

- Attempts 1–28 of this thread and their verifications, as cited inline.
  Load-bearing: attempt 25 (Theorem Q.1(ii)/(iii) — the (Ẑ_y) chart system, the
  single inherited input of Lemma C.0; Theorem Q.3 for the cascade), attempt 26
  (Theorems T.2/T.5/T.6 — the touch reduction consumed by Theorem R.2), attempt
  22 (Lemma B.1 for the traces; Theorem S.1 in the chain), attempt 24 (Lemma
  Z.1; Theorem Z.6/Corollaries Z.7–Z.8 in the chain), attempt 23 (Lemma G.1;
  Theorem G.6 in the chain; the S4 solver), attempt 21 (Theorem V.2, Proposition
  V.3, Corollary V.4 — the chain's terminus; §1's RG-scope determination for the
  a19 non-conflict), attempt 27 (J.3's corner geometry for the consistency
  cross-checks only), attempt 28 (M.3 for §2.4's dictionary; M.5's witnesses for
  the §8 cross-check).
- B. Qiao & J. Zhang, arXiv:2506.12281 ([QZ]) — the model class; checked this
  round for §8 item 8.
- Protter & Weinberger, *Maximum Principles in Differential Equations*;
  A. Friedman, *Partial Differential Equations of Parabolic Type* —
  cited-standard for the weak maximum principle used in Theorem R.1.
