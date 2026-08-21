# Problem 4, Attempt 29 — Adversarial Verification #1 (the martingale collapse)

**Verdict: CONFIRMED.** Lemma C.0, Theorem R.1 (Z̄ ≡ 0 on every Q(c,R) branch),
Theorem R.2 ((SGN₂⁺_κ) for all κ ∈ (0,½), hence ζᵢ ≤ −D²/2), and Corollaries
R.3–R.4 (the (SGN₂)/(MON_Σ)/(CAP) cascade and the closure of the corner program
for the quadratic family) hold as stated. Corollary R.5 (V.4's kernel triviality
for Q(c,R), every horizon) is correctly composed and is exactly
PROVEN-modulo-{(REG⁴)-classicality, branch existence} — the same two residual
hypotheses every V.4-descendant in this thread has always carried, not a new or
hidden restriction. Nothing in attempts 1–28 is refuted. OP-A remains open, and
the note nowhere claims otherwise.

This is a capstone-tier result for the quadratic family exactly as the note
frames it — a real theorem, not a formal artifact — but it does not resolve
OP-A (global uniqueness over all admissible H, all equilibria, all horizons).
It resolves the sign/cap/touch sub-program that rounds 22–28 built, for Q(c,R).

## What I independently re-derived by hand (not just re-ran)

1. **Lemma C.0's Z̄-equation, from Theorem Q.1(ii)'s primary display alone.**
   Starting from ∂τẐ₁ = ½q²(∂_y²+∂_y)Ẑ₁ − 2σX̄, ∂τẐ₂ = ½q²(∂_y²−∂_y)Ẑ₂ − 2σX̄
   (re-read from `attempt25_cap_sign_reduction.md` L162–216, not from attempt
   29's summary), I computed ∂τZ̄ = x∂τẐ₁+(1−x)∂τẐ₂ term by term: derived
   x∂_y²Ẑ₁+(1−x)∂_y²Ẑ₂ = ∂_y²Z̄−χχ′D−2χδ and x∂_yẐ₁−(1−x)∂_yẐ₂ = ½(δ−χ′s) from
   first principles (∂_yx=χ, s:=η₁+η₂, δ:=η₁−η₂), substituted the definitional
   identity s = 2∂_yZ̄−2χD+χ′δ, and found every δ-term collects into the factor
   ¼q²δ(1−4χ−χ′²) — which is identically zero since 1−4x(1−x)−(1−2x)² ≡ 0 by
   direct expansion. The χχ′D-terms cancel exactly on their own. What survives
   is precisely ∂τZ̄ = ½q²∂_y²Z̄ − ½q²χ′∂_yZ̄ − 2β²χD·Z̄, matching Lemma C.0
   verbatim. I also independently confirmed the x-chart identity
   ∂_y²−χ′∂_y = χ²∂ₓ² from ∂_y=χ∂ₓ. This is the note's own flagged single
   point of failure (§9.2 item 1); it holds.

2. **Theorem R.2's polynomial closure, from Theorem T.6's actual cited G₁,
   re-read from `attempt26_touch_localization.md` L428–429** (not from attempt
   29's restatement): G₁ = 2D·SP−2Cδ−2κχD³+κ(1−x)(1−3x)D⁴+6κ(1−x)D³δ+3κD²δ²
   +2κ²χD⁵. Substituting the collapse (SP=χD, C=(1−x)D) and the forced touch
   gradient δ\*=xD(1−κD) by hand, I confirmed the first three terms cancel to
   exactly 2κχD³ (killing the −2κχD³ term), and expanded the remainder in
   ε:=κD to get exactly P = 1+2x−2x(2+x)ε+3x²ε² — matching every coefficient
   the note claims, including P(x,1)=(1−x)². This was the single most
   load-bearing new algebraic claim in the round and it is correct.

3. **The maximum-principle argument (Theorem R.1(i)).** Checked the λ-shift
   w:=e^{−τ}Z̄ reduction gives a strictly-favorable zeroth-order coefficient
   (c+1≥1), verified the "left-time-derivative at a running max" step is the
   standard technique (no strong-max-principle/Hopf input smuggled in), and
   confirmed via (REG°)'s definition (`attempt22_sgn_from_reg.md` L193–218)
   that Ẑᵢ/Z̄ genuinely has the C^{1,2}-joint-continuity needed for the
   argument to be classical, not merely formal.

4. **The V.4-chain's hypothesis/delivery matching**, read from primary texts:
   Corollary V.4 (a21 L428–438: needs (REG)+(SGN)+existence) ← Corollary Z.8
   (a24 L465–471: needs (REG⁴)-classicality+(CAP)+existence, discharges
   V.4's (REG) via G.6/Z.7) ← Theorem Q.3 (a25 L326: (SGN₂) on a Q(c,R)
   (REG⁴)-branch ⟹ (CAP)_c, c=⅝e^{8β²T}). Confirmed (SGN₂) was genuinely the
   *only* missing link before this round, and R.2/R.3(i) supply it
   unconditionally (mod REG⁴+existence) — the composition attempt 29 claims
   is exactly what the source texts require and deliver, hypothesis-for-hypothesis.

5. **Attempt 19 non-conflict, re-derived from a21 §1.1–1.2, §5.2** (not taken
   on the note's word): class ℛ (Theorem V.0) is the variational system of an
   *actual* admissible equilibrium, with coefficients derived from H at the
   equilibrium's own realized operating points; RG.1/RG.3/RG.4 establish that
   no such realized coefficient process is deterministic-constant except the
   trivial degenerate no-trade case (kernel trivially empty there too).
   Attempt 19's crossing lives on a frozen/staged family with *prescribed*
   deterministic coefficients that is not the linearization of any actual
   [QZ] equilibrium — a genuinely different object, not a restriction of the
   same one. No contradiction; confirmed independently.

6. **Q(c,R) realizability**, traced to a21 §6.1–6.2: an actual admissible
   [QZ] cost, an actual consistency-fixed-point-solved Markov branch (not an
   arbitrary PDE) — confirmed the numerics solver (`solve_q` in
   `a29_collapse_numerics.py`) performs the genuine Newton fixed-point solve
   of the equilibrium consistency condition every step, matching (P)+(C).

## What I ran

- `a29_collapse_identities.py`: fresh re-run, **all 26 residuals exact 0**,
  root list `[4/3, 2]` as claimed.
- `a25_quad_chart.py` (the inherited single load-bearing input): fresh re-run,
  **all P1–P7 residuals 0** (7 min).
- **Independent numerics at resolutions I chose myself** (not the committed
  table): quad/ref/asym at Y=20, N=1201, dτ=5e-4, τ∈{0.5,1,2}. Result:
  max|Z̄| = 4.8–5.8·10⁻⁵ (quad) vs 1.8–2.5·10⁻² (ref) vs 3.9–5.9·10⁻² (asym) —
  three orders of magnitude, matching the note's claim exactly at a
  resolution/output-set the note never ran. Confirmed colr≈0.9999 (quad) vs
  0.83–0.96 (ref/asym), κ_eff pinned at 0.5000 (quad only). Ran a dτ-refinement
  sweep (1e-3 → 5e-4 → 2.5e-4) confirming max|Z̄| on quad scales down
  ≈linearly with dτ (9.6e-5 → 5.7e-5 → 3.8e-5) — genuine discretization
  error, not a real deviation, exactly as claimed. This is a stronger check
  than reproducing the committed table since it used independently-chosen
  parameters.
- Archaeology check: grepped attempts 1–28 for "Z̄", the collapse, or the
  belief-weighted-average identity — first appears at attempt 25 (as an
  unexploited remark), never shown to vanish before attempt 29. Novelty claim
  confirmed.

## What I did not fully re-derive from scratch

Theorem S.1, Theorem G.6, Theorem Z.6/Lemma Z.1/Z.2, and Theorem T.2/T.3/N.1's
full proofs are each already twice-adversarially-verified in their own rounds;
I checked their *exact cited statements* against primary source (confirming
hypothesis/delivery match for the composed chain, item 4 above) rather than
re-proving them from definitions, consistent with the task's instruction to
weight maximal scrutiny toward this round's own novel content and the chain's
composition. I did not re-run the full committed 40-minute two-resolution
`a29_collapse_numerics.py quad` table verbatim; I ran an independent
reduced-resolution version instead (above), which exercises the same solver
and code path and is a genuine, self-chosen cross-check rather than a replay.

## Minor notes, not load-bearing

- §0's claim "θ = D\*/2 exactly" is correctly qualified in §7/§4(ii) as
  holding only while the (SGN)-envelope 2(1−x) is the binding minimum in the
  θ-denominator (τ ≤ 4 on the committed quad table); at τ=6,8 the note itself
  shows θ detaching from D\*/2 as the descent cap takes over. This is stated
  correctly in the body; a reader skimming only §0's one-line claim without
  the "(θ = D/2 ... < 1 strictly wherever D<2)" qualifier in §4(ii) could
  momentarily misread it as unconditional — it is not, and the note is
  internally consistent about this everywhere it matters.
- No placeholders, stubs, or TODOs found in either committed script.
- Committed `a29_collapse_all.txt` matches the note's quoted numbers exactly
  (spot-checked the full quad/ref block).

## Bottom line

Every piece of this round's own new mathematical content — Lemma C.0,
Theorem R.1, Theorem R.2, and the resulting Corollaries R.3–R.4 — was
independently re-derived by hand from the actual cited primary theorem
displays (not from attempt 29's restatement of them) and found exactly
correct, then independently corroborated by fresh code execution and by
numerics run at parameters this verifier chose. The composed chain to
Corollary R.5 was checked hypothesis-by-hypothesis against the primary texts
of V.4, S.1, Z.8, and Q.3, and the attempt-19 non-conflict and Q(c,R)
realizability points were traced to their sources rather than taken on trust.
I found no gap, no misattribution, and no scope overreach: the note's own
§6 (four open gaps) and §5 ("does NOT contain" list) accurately describe the
boundary of what is proven. CONFIRMED.
