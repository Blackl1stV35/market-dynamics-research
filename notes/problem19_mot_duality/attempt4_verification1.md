# Problem 19, attempt 4 — independent adversarial verification 1

**Verifying:** `notes/problem19_mot_duality/attempt4_mixed_cone_identification_trichotomy.md`
(commits `2357d47`..`5e2ef6f` on `attempts/problem19-mixed-cone-identification`, branched off
`attempts/problem19-rd-worstof-put-reduction` at `56f887a`... — confirmed a genuinely new tip via
`git fetch --all && git branch -a --sort=-committerdate`), plus its code
`research/problem19_mot_duality/p19_mixedcone_lp.py`. This is verifier #1 of 2.

I re-read attempt 1 (full: Definitions 2.1–2.7, Examples 3.1–3.2, Lemma 4.1–4.2, Theorems 4.3,
5.1–5.3, 6.4/6.5) and attempt 3 (full: §§0–11, both patched by its own two verification rounds)
before attempt 4, then read attempt 4 in full and re-derived by hand every non-trivial step:
Lemma 2.3 (conjugate characterization `dom φ* ⊆ −K*`), Lemma 3.1 (`K*` = supermartingale
portfolios), Theorem 4.3 (worst-of puts identify for pointed `K`, via linear change of variables
reducing to attempt 3's own Theorem 4.2), Theorem 4.4 (directional puts identify iff
`dim K ≤ 1`, both directions including the Fourier counterexample and the closed-half-space
argument in (ii)⟺(iii)), Proposition 4.6 (non-pointed `K` degenerates), the full §5 audit
(5.1–5.6, including Proposition 5.3's Doob–Meyer compensator argument and Proposition 5.6's
explicit two-branch martingale counterexample showing the killing device breaks), Theorem 6.1
(collapse, including the "supermartingale with constant expectation is a martingale" step),
Theorem 6.3 (collapse ⟺ coordinate face, both the general construction and its "WLOG `J` = all
coordinates" reduction), and Lemma 7.1/7.4 (the two new repair devices). I found no error in any
of these; all proofs are correct as written, and the two-block (martingale/supermartingale)
bookkeeping is handled without cross-coordinate leakage anywhere I checked (Theorem 4.3's legs
`z_i ∈ K*` reduce to the standard basis for the product cone, exactly recovering attempt 3's own
worst-of puts as Theorem 7.7 claims; Lemma 7.1's normalization and Lemma 7.4's partial killing
touch only their own block, verified explicitly).

## Verdict: **CONFIRMED**

## Task items, in order

**1. General/product-cone identification.** Theorem 4.7's trichotomy is proved for an
*arbitrary* closed convex cone `K ⊆ R^d` (not merely the product case) and I verified both
injectivity (Theorem 4.3, 4.4(ii)⟹(i)) and the failure-mode sharpness (4.4's Fourier
counterexample, a direct and correct generalization of attempt 3's Proposition 3.1: the support
condition `supp θ̂ ⊂ U` where `U := R^d \ (K*∪−K*)` is exactly what's needed for
`θ̂(ta) = 0` on every tested direction `a`). No smuggling of `R^d_+`-specific structure: the
only place a specific cone enters is via `K*` itself, exactly as §3's structural diagnosis
claims.

**2. Attempt 3's other machinery, genuinely re-checked.** §5 is a real item-by-item audit, not a
rubber stamp — it explicitly *disproves* part of attempt 3's own closing claim: Proposition 5.6
gives an explicit two-atom martingale counterexample showing the killing device (attempt 3's
Lemma 7.7) preserves `𝒮_K` only when `K = R^d_+`. I re-derived the counterexample by hand
(§5.6 above) and it is correct — the killing jump has direction `−X_τ`, admissible only if
`X_τ ∈ K`. This is a real, falsifiable finding, and the note reports it as a correction to
attempt 3, not glossed over.

**3. Product-cone scoping.** Honest and explicit. The identification theorem is fully general;
the SMOT machinery (tightness/first-duality) is scoped to `{0} ⊆ K ⊆ R^d_+`; the *complete*
second (pathwise) duality is proved only for coordinate-face cones `K = R^p_+ × {0}^q`
(Theorem 6.1/Corollary 6.2, plus an independent from-scratch route in §7), and Theorem 6.3
proves this is *exactly* the collapse boundary — non-face cones (witness: `K = R_+(1,1)`) are
shown, both by proof (6.3(ii)) and by machine-exact LP gap (M3b, `2.04×10⁻²`, independently
reproduced below), to genuinely fail the collapse, and are left honestly OPEN for the second
duality layer despite LP evidence (M3b) pointing at a true statement.

**4/6. Scope discipline.** No drift into general-`T`, uniqueness, or unbounded/quasi-sure costs;
§0 and §10 explicitly fence these off as still queued.

**5. Citations.** Independently fetched: Pinelis (arXiv:1501.06599) — confirmed one-dimensional,
about dual cones of monotone-function cones, not determining subclasses, matching the note's
characterization exactly. Bayraktar–Norgilas (arXiv:2407.13002) — abstract confirms "We work on
the real line," matching the note's "confirmed R-only" claim. Cross-checked attempt 4's
description of verifier #1/#2's attempt-3 patches (Sion-topology fix, `Remark 7.3′` knife-edge
patch, FK citation-precision caveat, independent GTT Prop. 3.15(i) re-derivation) against the
actual `attempt3_verification{1,2}.md` files — all accurately represented.

**Numerics.** `grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX"` on the code and note:
no hits. I independently reran `p19_mixedcone_lp.py` fresh (fresh interpreter, not trusting the
committed JSON) — wall time 67–68s, fully deterministic — and every reported number reproduced
exactly: M1 (rank 125/125, both families identify on the bounded grid), M2 (gaps at N=256/512/1024
matching to all printed digits, including the `5306.7`× separation ratio and the
spread-put-limit agreement to 5 digits), M3 (`D3ˢ` gaps `2.8×10⁻¹⁷`/`−4.2×10⁻¹⁷`, unbounded LPs
for the wrong hedge classes), M3b (`P_K = 0.716354940292499`, `P_{R²_+} = 0.736753418572559`,
gap `0.020398...`), M4 (monotone `0.166097 ↓ 0.103557 ↓ 0.063518`), M5 (100/100 agreement, 50
feasible), M6 (killing breaks: coord-1 drift `0.500`; partial killing repairs it exactly), M7
(`d/R` attained exactly at `R=3,4`).

## What I did not independently re-verify

Sion's minimax theorem and Kantorovich duality themselves (inherited black boxes, as in all
three prior rounds); attempt 2 was read only through attempt 3's already-twice-confirmed
transcription rather than re-read from scratch this round (its devices enter attempt 4 only via
attempt 3's citations, which are the object of the §5 audit); [FK] and [GTT] primary-source text
was not re-fetched this round since both are already independently re-verified from source
twice, in attempt 3's two verification rounds, and attempt 4 does not add new claims against them
beyond the cube/half-space support-function specialization, which is elementary given the ball
case already verified.

## Fixes applied

None needed — no error found.

Commit and push status reported in the calling summary.
