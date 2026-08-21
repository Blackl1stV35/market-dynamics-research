# Problem 4, Attempt 26 — Adversarial Verification #1

**Verdict: CONFIRMED.** Every theorem attempt 26 labels PROVEN is genuinely proven;
every numerical claim reproduces byte-for-byte from a fresh, independent run; the
naming collision between attempt 22's (SGN) and attempt 25/26's (SGN₂) is correctly
and repeatedly distinguished with no conflation found; and — critically — the note
does **not** claim to have closed (SGN₂), (MON_Σ), (CAP), Gap G2, or OP-A. It is
honest, well-scoped partial progress: a genuine negative pointwise result (Theorem
T.3) plus a real but incomplete localization/barrier program (Theorems T.2, T.5–T.6,
Corollary T.4). Nothing in attempts 1–25 is refuted, and the note's own self-assessment
is accurate.

## What was independently reproduced

**Branch identity.** `git fetch --all` confirmed `attempts/problem4-touch-localization`
(tip `3ef2faf`) is a genuinely new branch, two commits ahead of
`attempts/problem4-cap-sign-reduction`, touching only new attempt-26 files.

**All code re-run from scratch, byte-identical to committed output:**
- `a26_touch_identities.py` (P1–P6, all sympy asserts) — identical, exit 0.
- `a26_touch_numerics.py ref` (both resolutions, τ ≤ 8, ~3 min) — identical.
- `a26_touch_numerics.py quad` (both resolutions, τ ≤ 2.5, ~11 min) — identical.
- `a26_touch_numerics.py asym` (both resolutions, τ ≤ 4, ~4 min) — identical.
- `a26_collar_probe.py` — identical, including the +3.4×10⁻⁶ / +6.6×10⁻¹¹ positive-
  underflow readings at x = 0.999999 that the note uses to explain the table's
  "0.0000" collar entries as underflow, not sign crossings.

No TODO/PLACEHOLDER/FIXME/NotImplemented anywhere in the new code or note.

## What was independently hand-re-derived (not just re-run)

1. **P1 normal forms.** Re-derived SP, C, C̃, C+C̃=D from a=Ẑ¹, b=−Ẑ², D=a+b,
   Z̄=xa−(1−x)b by direct substitution; matches sympy exactly.
2. **T.3's witness.** Recomputed by hand at x=3/10, a=½, b=3/2, δ=½: D=2,
   Z̄=−0.9, χ′DZ̄=−0.72, χD²=0.84, SP=0.06, D·SP=0.12, C=2.3, C·δ=1.15,
   Ω₁=0.12−1.15=−1.03=−103/100 — matches exactly. Confirmed the witness satisfies
   every listed pointwise fact (interior, a,b∈(0,2), D=2∈(0,2], δ≥0, |η₂|=0.5≤⅝ —
   the τ=0 value of Theorem Q.3's cap, so genuinely compatible, not artificially
   forced).
3. **Corollary T.4's endpoint/band arithmetic.** SP(1/3)=a/3, SP(2/3)=b/3 verified
   directly; x(2−3x)≥0 and (1−x)(3x−1)≥0 on [1/3,2/3] confirmed by roots; the
   μ(x)-comparison SP≥μ(x)D and the δ-lower-bound chain (Cδ≥D·SP, C≤2(1−x)D ⟹
   δ≥D·SP/C≥μ(x)D/(2(1−x))) re-derived cleanly.
4. **Theorem T.2's proof mechanics.** Re-derived independently: at a first touch,
   ∂_yη₁=0, η₁=0, ∂_y²η₁≤0 give 0≤∂τη₁≤F (dropping the diffusion term with the
   right sign and the zeroth-order quadratic vanishing at η₁=0); substituting
   η₁=0, η₂=−δ into Lemma Q.2's F gives F=−2β²χΩ₁, so F≥0 ⟺ Ω₁≤0. Matches the
   note exactly.
5. **Lemma N.1.** Re-derived the "a>0 strictly interior" argument: if a(x₀)=0 with
   a nonincreasing and a(1)=0, then a≡0 on [x₀,1], forcing ζ₁≡0 there, contradicting
   Lemma Z.1's trace ζ₁(τ,1)=−2 by continuity. Sound.
6. **P2's cross-check logic.** Confirmed RHS1=∂τẐ₁ per Theorem Q.1(ii)'s (Ẑ_y);
   confirmed RHS1−RHS2 reduces to Theorem Q.1(iii)'s ∂τD=½q²(∂_y²D+s) by hand;
   the `dy()` total-derivative check that this equals Lemma Q.2's (η)-display is a
   genuine independent re-derivation route (via the state system, not the w-jet
   route attempt 24 used), and it passes.

## Scope and honesty checks

- §1.2's collision flag is correct and load-bearing: (SGN) [level-1, w-signs,
  proven attempt 22] vs (SGN₂) [level-2, ζ-signs, open] are never conflated anywhere
  I read, including in Lemma N.1's careful distinction from G2-M (no-bluffing).
- T.3's "consequently no pointwise closure" claim is correctly scoped: it is about
  the currently-*proven* invariant list, not a refutation of (SGN₂) itself (Remark
  T.3′, §10.4 both flag this explicitly, and correctly — no branch is shown to
  realize the witness at a spatial maximum).
- §6.3 honestly reports 𝔅(κ)≠∅ for every κ<½ (a real, unclosed failure set), and
  §7 states three concrete, unresolved next targets rather than claiming closure.
- Citation `arXiv:2109.09578` independently fetched: title/topic ("Generalized
  principal eigenvalues of space-time periodic, weakly coupled, cooperative,
  parabolic systems", Girardin–Mazari) matches the note's characterization exactly;
  correctly flagged not load-bearing.
- Consistency sweep (§9) against attempts 21–25 checked against the primary texts
  read this session; no contradiction found, and the RG.1/RG.3/RG.4 "no contact
  with attempt 19's multiplicity" argument is repeated correctly, not just asserted.

## Minor observations (non-blocking)

- `a26_collar_probe.py` imports `solve_touch` from `a26_touch_numerics` but never
  calls it (dead import) — cosmetic only, does not affect correctness.
- Theorem T.3's witness has D=2 exactly, the boundary of the allowed range; the
  note is appropriately careful (Remark T.3′) that this is a kinematic, not
  dynamical, admissibility claim.

## Bottom line

Gap G2, (SGN₂), (MON_Σ), (CAP), and OP-A remain open in both directions, exactly as
the note states. Nothing from attempts 1–25 is refuted. This round's genuine
contribution — the touch dossier, the proven pointwise-unsignability of Ω₁, the band
exclusions, and the χD²-conjugate barrier reducing the failure set to an explicit
small-D/large-δ corner — is real, correctly proven, and honestly reported.
