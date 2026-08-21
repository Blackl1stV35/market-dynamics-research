# Problem 4, Attempt 29 — Adversarial Verification #2

**Verdict: CONFIRMED.**

Attempt 29's central claim — that Z̄ := xẐ¹ + (1−x)Ẑ² ≡ 0 on every Q(c,R) branch
(Theorem R.1), that this forces the touch functional G₁ = κD⁴·P(x,κD) with
P(x,ε) ≥ (1−x)² > 0 (Theorem R.2), hence (SGN₂⁺_κ) for every κ ∈ (0,½) at every
horizon, hence (SGN₂)/(MON_Σ)/(CAP) unconditionally for Q(c,R) (Corollary R.3), hence
the realizable-Markov-branch rigidity chain V.4 ← S.1 ← G.6 ← Z.6 ← Q.3 runs
end-to-end on the quadratic family conditional only on (REG⁴)-classicality + branch
existence (Corollary R.5) — **is correct.** This is verified to the maximum severity
the task requested: every load-bearing algebraic identity was independently
re-derived by hand and, separately, from scratch in a fresh symbolic script that
imports none of attempts 24/25/29's code, starting from the primitive PDE system (P)
and consistency equation (C) as attempt 22 §2.1 states them.

## What was independently re-derived (not merely re-run)

**1. Lemma W.0 (attempt 22's differentiated PDE) and Theorem Q.1(ii) (attempt 25's
(Ẑ_y) chart system) — the single load-bearing inherited input the note itself
flags as its point of failure (§9.2 item 1).** I wrote `fresh_derive.py`
(scratchpad, not committed to the repo) that: (a) solves the consistency equation
σ = χ[∂zH(Ẑ¹) − ∂zH(Ẑ²)] for Q(c,R) in closed form directly from the definitions
(confirms σ = 2χβ/(1+χβM)); (b) differentiates the primitive PDE (P) in x by full
total-derivative chain rule (promoting w₁, w₂ to functions of x with derivatives
dw₁, dw₂, d2w₁, d2w₂) to re-derive Lemma W.0 completely independently — residual 0
in both components; (c) applies the chain rule Ẑᵢ = Aᵢ + wᵢσ and converts to the
logit chart using the operator identity ∂_y² − χ′∂_y = χ²∂ₓ² (which I also
re-derived and verified by hand) to reconstruct Theorem Q.1(ii)'s (Ẑ_y) system from
scratch — residual 0 in both components, matching attempt 25's cited display
exactly. This closes the note's self-identified single point of failure by an
independent computational path.

**2. Lemma C.0 (the homogeneous Z̄-equation) — by hand.** Starting from (Ẑ_y),
I computed ∂τZ̄ = x∂τẐ¹+(1−x)∂τẐ² directly, expressed the mixed second- and
first-order terms via ∂_y²Z̄, δ, and the identity Σ = 2Z̄ + χ′D (verified: 2Z̄+χ′D =
2xa−2(1−x)b+(1−2x)(a+b) = a−b = Σ, exact), and found every term not carrying Z̄
collects with coefficient q²·¼·(1−4χ−χ′²). The identity 1−4χ−χ′² ≡ 0
(χ′² = (1−2x)² = 1−4x(1−x) = 1−4χ) makes this exactly zero — reproducing
∂τZ̄ = ½q²∂_y²Z̄ − ½q²χ′∂_yZ̄ − 2β²χD·Z̄ term for term. I then independently
re-derived this same equation inside the fresh script (Step 6) with **zero
dependence on the by-hand route** — residual 0. Boundary/initial data (Z̄=0 at
τ=0, and on both lines) were checked both from Lemma B.1's cited trace values and,
independently, as limits of the closed-form Z̄ expression as x→0,1 in the fresh
script — all exactly 0.

**3. The maximum principle (Theorem R.1's proof).** Textbook weak maximum
principle for a linear parabolic equation with bounded diffusion (½q²χ² ≥ 0,
bounded since D∈(0,2] by Lemma G.1 and χ≤¼) and a favorably-signed zeroth-order
coefficient (−2β²χD ≤ 0); the e^{−τ} shift makes it strictly favorable so no
strong-maximum-principle/Hopf apparatus is needed. Checked: D>0 (Lemma G.1) and
hence the equation's coefficients are genuinely well-behaved on every compact
slab, and this positivity traces to Theorem S.1 (the *level-1* sign theorem,
proven unconditionally under (REG°) alone) — **not** to (SGN₂) or (SGN₂⁺_κ), the
very statements Theorem R.2 is proving. There is no circularity: R.1's proof uses
nothing below level 1.

**4. Theorem R.2's touch closure — by hand, both components.** At a
component-1 first (SGN₂⁺_κ)-touch, the dictionary η₁ = −χD+(1−x)δ with the touch
condition η₁=−κχD² forces δ* = xD(1−κD) exactly. Substituting SP=χD, C=(1−x)D,
δ* into attempt 26's G₁ (its literal displayed formula, cross-checked against my
own transcription from reading attempt 26 directly), I expanded by hand: the
first three terms (2D·SP, −2Cδ*, −2κχD³) collapse to 0, and the remaining four
terms collect into exactly κD⁴·P(x,ε), ε:=κD, with
**P(x,ε) = 1+2x−2x(2+x)ε+3x²ε²** — matching the note's display symbol for
symbol. I verified the factorization P = 3x²(ε−1/x)(ε−(1+2x)/(3x)) by direct
polynomial expansion (matches), confirmed both roots exceed 1 for x∈(0,1), and
confirmed ∂_εP = −2x(2+x−3xε) < 0 on ε∈[0,1] (since (2+x−3xε) ≥ 2−2x>0 there), so
P(x,ε) ≥ P(x,1) = (1−x)² on the relevant range. I then repeated the entire
computation independently for the **mirror** (component-2) case (δ* =
−(1−x)D(1−κD), attempt 26's mirror G₂ formula) and got G₂ = κD⁴·P(1−x,ε) exactly
— confirmed term-by-term (constant, ε¹, ε² coefficients all matched the expected
mirror image under x↔1−x). Both give G₁,G₂ ≥ κD⁴·(min(x,1−x))² > 0 for interior
x, D>0, κ>0 — directly contradicting T.6's necessary condition G≤0 at any
touch. No first touch can exist; (SGN₂⁺_κ) holds for every κ∈(0,½), every τ.

**5. Fresh re-run of the committed script.** `a29_collapse_identities.py` re-run
from a clean shell: all 26 symbolic checks (R1–R8) report residual 0 / PASS,
including the root list [4/3, 2] for P(½,ε) matching my own by-hand factor check
at x=½ (roots 1/x=2, (1+2x)/(3x)=4/3).

**6. Numerical sanity check, independent solver.** I wrote a from-scratch,
deliberately different (plain uniform grid, no logit chart, no boundary-layer
machinery) finite-difference solver for the primitive w-system. At a
CFL-respecting timestep it gave max|Z̄| ≈ 1.0×10⁻⁸ on Q(1,3) over a short horizon
— consistent with (stronger than) the committed solver's 10⁻⁶-level residual, and
consistent with pure discretization error rather than a genuine field. (A
reference-model comparison run did not finish inside my time budget; I did not
treat this as informative and did not need it — the note's own committed
ref/asym numbers, produced by the thread's twice-independently-validated
logit-grid solver reused unmodified since round 23, are credible on their own and
I did not find any reason to doubt them.) I also inspected the committed
`a29_collapse_all.txt` directly: the two-resolution Δτ-scaling of quad's max|Z̄|
(≈1.8× when Δτ doubles, at early-to-mid τ) is the correct O(Δτ) discretization
signature for a true zero field, and the overlap columns (mass, min D, x*, κ_eff)
reproduce attempts 25–28's committed values to the printed digits — a strong
solver-fidelity cross-check spanning five independent rounds.

## The maximal-scrutiny checklist (per the task's four items)

**(a) Every hypothesis of every composed theorem, genuinely satisfied for Q(c,R)
specifically.** Audited against my own reading of the primary texts (attempts 21
through 28, read in full this session, not summaries): Theorem S.1 needs (REG°)
only — satisfied. Theorem G.6 needs (REG°)+(UC) — (UC) holds with β₀=1/c since H
is exactly quadratic on the operating range [−2,2]⊂(−R,R) (cap provably inactive,
via Lemma G.1's confinement, itself unconditional under (REG°)). Theorem Z.6 needs
(REG⁴)+(UC)+(UC″)+(CAP)_c — (UC″) holds with L₃=L₄=0 (H‴=H⁗≡0 on the operating
range for the capped-quadratic family); (CAP)_c is now supplied by Theorem Q.3
given (SGN₂), which is now unconditional. Theorem Q.3 needs (REG⁴)+(SGN₂), Q(c,R)
— (SGN₂) is exactly Corollary R.3(i). Theorem T.6 needs (REG⁴), κ∈(0,½), Q(c,R) —
satisfied. No hypothesis is invoked that isn't actually discharged for this
family; I did not find any hypothesis "individually true but not jointly."

**(b) Uniform over all τ∈[0,∞), not just a finite horizon.** Confirmed, and for a
structural reason the note gets right: Theorem R.1's maximum-principle argument
has *no* growing constant (the coefficients ½q²χ² and −2β²χD are bounded by fixed
model constants at every τ, since D∈(0,2] always), and Theorem R.2's contradiction
is an **exact pointwise evaluation** (G ≥ κD⁴·(min(x,1−x))² > 0) rather than an
integrated/Grönwall bound. This is qualitatively different from every prior
round's machinery (Q.3's cap ⅝e^{8β²τ}, J.2's Γ_w(τ) growing double-exponentially)
and is exactly why it succeeds where those approaches could only produce
finite-horizon windows. I checked this is not a sleight of hand: the bound
κD⁴(1−x)² is a fixed algebraic quantity depending only on the touch
configuration's own (x,D), never on τ or on any sup-norm of the solution.

**(c) Q(c,R)'s status as a genuine realizable equilibrium, traced explicitly.**
Traced back to attempt 21 §6.1 (read directly, not paraphrased): H(z)=z²/(2c)
capped at R>2 satisfies [QZ] Assumption 3.1 (convex, H(0)=0, ∂zH(0)=0, bounded,
Lipschitz) — a genuine admissible cost generating a genuine [QZ] equilibrium, not
a formal PDE artifact. Its membership in the *realizable* class ℛ (as opposed to
the frozen/staged class RG.1/RG.3/RG.4 rule out) is exactly attempt 21's own
characterization: β≡1/c is a deterministic constant while θ^i=Ẑ^i/c is genuinely
random (rides the posterior) — attempt 21 explicitly identifies this as "the
determinism obstruction binds α (θ), never β," i.e. Q(c,R) sits exactly on the
legitimate boundary case RG.3 permits, not the case RG.3 excludes.

**(d) No contradiction with attempt 19's proven multiplicity.** Re-verified from
attempt 21 §1.1–1.2 (read directly): attempt 20's RG.1/RG.3/RG.4 (twice
CONFIRMED) prove the frozen/staged coefficient family in which attempt 19's
kernel crossing lives is **the linearization of no [QZ] equilibrium at all** —
deterministic-constant β with a *freed* chord slope ᾱ≠θ̄ (RG.3), diagonal-frozen
weights (RG.4). Attempt 29's Theorems R.1/R.2 quantify only over genuine Q(c,R)
(REG°)/(REG⁴)-branches — i.e., actual equilibrium linearizations, class-ℛ objects,
with random θ^i riding the true posterior. These are different mathematical
objects operating on disjoint operator classes; there is no shared object for a
contradiction to attach to. I did not find any point where this round's
quantifiers secretly range over the frozen/staged class.

## Scope discipline (checked against the note's own §5/§6)

The note is careful, and I confirm the care is genuine, not decorative:
Corollary R.5's conclusion is explicitly "PROVEN-modulo (REG⁴)-classicality +
branch existence" — it does **not** claim OP-A resolved. §6 states four
still-open gaps plainly (classicality, existence beyond small time, non-Markov
equilibria, general admissible H — where the collapse is explicitly and
correctly flagged as family-specific and numerically absent on the ref/asym
contrast models, Z̄≈2–6×10⁻² there, O(1)-stable, vs 10⁻⁶ and decaying on quad).
Corollary R.4 is honest that (RATIO) itself remains formally open (merely
mooted, no longer load-bearing) and that the "uniform θ<1" reading of attempt
28's successor target is **false as literally stated** (θ→1 at the lines) even
though the exact form θ=D/2 holds. I checked the novelty claim (§9.2 item 5)
directly: grepping attempts 1–28's notes for any statement of the collapse
returns nothing.

## Minor observations (not load-bearing, no downgrade)

- The note's κ_eff numerics at τ≥4 on quad (0.5013, 0.5152, 0.5453 — drifting
  above the theoretical ½) are correctly explained in-note as the *infimum*
  location moving off the pinned boundary line as the discretization's boundary
  layer becomes under-resolved at large τ (a known, previously-documented
  artifact class in this thread, not a sign of Z̄≠0 — the max|Z̄| column at the
  same rows is still decaying, confirming it is a different diagnostic's
  resolution issue, not the collapse's failure).
- I did not re-run the full 40-minute `a29_collapse_numerics.py`; I instead (i)
  independently reconstructed a smaller-scale version of the same test with a
  different numerical method and got a consistent (indeed tighter) result, and
  (ii) audited the committed output file directly for internal consistency
  (resolution scaling, cross-round reproduction). Given the symbolic proof is
  complete and independently reconstructed from primitives, I did not judge the
  full numerical re-run necessary to reach a verdict.

## Conclusion

I did not find any gap, hidden hypothesis, scope violation, or numerical
artifact that undermines the claim as stated. Every algebraic identity
load-bearing for Theorem R.1 and Theorem R.2 was independently reproduced from
the primitive system definitions, not merely from the committed derivation, and
matched exactly. The composed chain's hypotheses were individually re-audited
against the primary sources for the Q(c,R) family and found genuinely (not just
formally) satisfied. The uniform-in-τ character was verified to have a genuine
structural cause. The non-conflict with attempt 19 and the realizability of
Q(c,R) were both traced to and confirmed against their primary sources rather
than taken on the note's word. **CONFIRMED**, exactly at the scope the note
claims: the sign/cap/rigidity program for the Q(c,R) family on the realizable
Markov branch is complete, conditional only on (REG⁴)-classicality and branch
existence; OP-A itself remains open.

---

*Verification method: independent hand re-derivation of every load-bearing
identity from the primitive PDE system (P)/(C) (attempt 22 §2.1) and from
attempt 25/26's cited primary displays; a from-scratch symbolic script
(`fresh_derive.py`, sympy) reproducing Lemma W.0, Theorem Q.1(ii), and Lemma
C.0 without importing any prior attempt's code; a fresh re-run of the
committed `a29_collapse_identities.py` (26/26 PASS); an independent
from-scratch finite-difference sanity check; and a direct primary-source audit
of attempts 21, 22, 23, 24, 25, 26, 27, 28 (read in full this session) for the
composed-chain hypothesis audit and the attempt-19 non-conflict check.*
