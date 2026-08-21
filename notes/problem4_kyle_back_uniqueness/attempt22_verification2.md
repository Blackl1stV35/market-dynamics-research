# Problem 4, Attempt 22 — adversarial verification #2

**Verdict: CONFIRMED.** Attempt 22's headline claim — Theorem S.1, **(REG) ⟹ (SGN)**
for N = 2, hence Gap G2 = (REG) + (SGN) collapses to G2 = (REG) alone, and Corollary
V.4 (attempt 21) now conditions on (REG) + branch existence only — is correct as
stated and correctly, conservatively labeled. It does **not** resolve OP-A, does not
prove (REG), does not prove no-bluffing, and does not touch N ≥ 3; the note says so
explicitly and I found no place where the text oversteps these boundaries.

## Provenance

`git fetch --all && git branch -a --sort=-committerdate`: newest `problem4-*` branch is
`attempts/problem4-sgn-from-reg` (tip `f0e3f72`), branched off
`attempts/problem4-realizable-slice`. `git diff --stat` against the parent shows
exactly 3 new files (`attempt22_sgn_from_reg.md`, `a22_sgn_check.py`,
`a22_sgn_check_out.txt`), nothing else touched — genuinely new content, not a
relabeling. No `attempt22_verification1.md` exists yet on this branch at the time of
this review.

## (REG) and (SGN), traced to primary sources

Read attempt1.md and attempt2 in full; fetched and read attempt7_blowup.md and
attempt8_nonmarkov.md via `git show` from their branches; read attempt9 + its
verification in full; read attempt21_realizable_slice_rigidity.md and **both** of its
verification reports in full; fetched attempt3_gap_g2.md via
`git show attempts/problem4-gap-g2:...` in full (the direct predecessor on G2, not
otherwise present on this branch's ancestry).

- **(REG)**, verbatim from attempt21 Prop. V.3 (line 385): "u_i(τ,·) ∈ C³ in x with
  ∂ₓu_i, ∂ₓ²u_i bounded on [0,T]×[0,1], the PDE satisfied classically, and the
  consistency root nondegenerate (ρ_gen > 0)." **(SGN)**, verbatim from attempt21
  Corollary V.4 (line 430): "belief-monotone signs `w₁ ≤ 0 ≤ w₂`." Attempt 22 §1.1
  quotes both correctly and identifies that no-bluffing (Ẑ¹≥0≥Ẑ²) is *not* part of
  (SGN) — confirmed against V.1(ii)'s actual hypotheses (`U¹≤0≤U²`, `β^i≥0` only).
- Origin traced correctly to attempt1 §8.5 (2026-08-02, the original G2: "propagation
  of belief-monotonicity... and an a-priori gradient bound... for all T") and to
  attempt3 (the direct G2 round): I independently confirm attempt22's characterization
  of attempt3's Lemma 1.1, the four-part invariant, the boundary identities
  `w₁(τ,1)≡0`, `w₁(τ,0)=(a/q)(1−e^{q²τ})`, the three-of-four-cases-close result, and
  the exact unsigned F-touching residue named **Gap G2-M** — all match attempt3's own
  text verbatim (§6.1–6.3), not a paraphrase.

## Independent hand re-derivation of every load-bearing step

I re-derived, from scratch, without trusting the note's own algebra:
- **Lemma W.0** (the x-differentiated PDE), directly from (P) and independently from
  attempt3's own differentiated-PDE display — both routes match the note's (W)
  term-for-term.
- **Lemma B.1** (boundary collapse), including the w₂-mirror identity
  `w₂(τ,1)=(2/q̃)(e^{q̃²τ}−1)`, which attempt3 only asserted "symmetrically" without
  writing out — I solved the ODE independently and it matches exactly.
- **Lemma T.1** (threshold lemma): re-derived the case split (`W₁−W₂≤0` vs.
  `0<W₁−W₂≤2m`) and the bound `|σ₀|≤Θ/2` independently; both cases correctly force
  `Ẑ¹>Ẑ²`, hence `σ₀≥0` by monotonicity — contradiction confirmed exactly as claimed.
- **Theorem S.1, Step 2** (the load-bearing maximum principle) — the hardest part.
  Re-derived, term-by-term, both the w₁-max and w₂-min cases: verified the weighted-sup
  argument gives `∂τw₁≥λm̃` at the interior extremum; verified the PDE evaluated there
  (using `w₁'=0`, `w₁''≤0`, and — critically — `θ¹≥0` obtained *only* from Lemma T.1 +
  `A₁≥0`, with no use of no-bluffing, ρ_gen, or root selection) gives `∂τw₁≤(λ−1)m̃`;
  the two bounds contradict for `m̃>0`. Mirror case re-checked with matching signs.
  Confirmed the boundary exclusion of the extremal point uses only Lemma B.1. This is a
  genuinely different mechanism from attempt3's route (no dependence on `∂τw₂` or the
  F/G invariant at all) — the claimed decoupling from Gap G2-M is real, not asserted.
- **Corollaries S.2(i)–(iv), S.3, S.4** — each pointwise-algebra step re-derived and
  confirmed; no circularity (ρ_gen is never used inside S.1's proof, only produced by
  S.2 afterward).
- **Prop. R.1** and **Prop. R.2** — re-derived independently; both correct.

## Independent code execution (fresh, not trusting committed output)

Ran `a22_sgn_check.py` S1–S5 fresh end-to-end (sympy 1.14.0, numpy 2.5.2). **Every
stage's output matches the committed `a22_sgn_check_out.txt` exactly** — S1/S4 sympy
residuals identically 0; S2 Monte Carlo (30,000 draws × 2 models) min roots
`1.264e-05` / `1.351e-04`, witness roots `{−0.483850, −0.126052, +0.493040}` at
violation 10; S3 worst margin `8.683e-05`; S5 Q(1,3) branch (importing attempt 21's
`a21_quadratic_family.solve_branch` unmodified) reproduces the boundary-ODE ratios
`1.000/0.999/0.972` at τ=0.1/0.25/0.5 digit-for-digit. `grep -niE
"TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` over the note and script: clean.

## Citation check

Spot-checked the two most checkable background citations (non-load-bearing, per the
note's own labeling): Barles arXiv:1705.08673 (weak Bernstein gradient estimates,
confirmed title/topic) and Chueh–Conley–Smoller, Indiana Univ. Math. J. 26 (1977)
(invariant regions, confirmed existence/topic). Both accurately characterized as
inapplicable-as-is to this problem for the stated reasons. Did not independently
re-verify Amann's exact continuation-criterion norm or the Epstein–Mazzeo boundary
classification in depth — the note itself flags these as checked only at
statement/background level and explicitly not load-bearing (nothing in the note's
PROVEN claims depends on them).

## Consistency sweep

Cross-checked §7's claims against attempts 1, 2, 3, 19, 20, 21 directly (not the
note's paraphrase): no contradiction found anywhere. In particular, attempt 19's
kernel result concerns the staged/frozen operator RG.1/RG.3/RG.4 proved unrealizable
(attempt 20, twice CONFIRMED) — Theorem S.1 concerns the equilibrium's own PDE branch,
a disjoint object; no conflict, exactly as attempt 21 already established for the
V.0–V.2 layer and as attempt 22 correctly extends here.

## What I did not independently complete

Did not re-derive attempts 19–21's own machinery from scratch (relied on their own
twice-CONFIRMED verification rounds, as the task's dependency structure intends). Did
not push Amann/Epstein–Mazzeo citations beyond statement-level (non-load-bearing).

## Verdict

**CONFIRMED.** Theorem S.1, Lemma T.1, Lemma B.1, Lemma W.0, Corollaries S.2–S.4, and
Propositions R.1–R.2 are all correct, independently re-derived by hand from primary
definitions, and (where mechanical) independently re-executed to exact digit
agreement. Gap G2 = (REG)+(SGN) genuinely collapses to G2 = (REG) alone, conditional on
the (REG°) reading the note names and justifies as the one attempt 21's own Prop. V.3
already uses. Nothing in attempts 1–21 or their verifications is refuted. (REG) itself,
no-bluffing propagation (G2-M), N ≥ 3, and OP-B all remain exactly as open as before.
**OP-A remains open in both directions**, exactly as attempt 22 itself concludes.
