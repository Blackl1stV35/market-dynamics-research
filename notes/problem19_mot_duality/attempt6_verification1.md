# Problem 19, attempt 6 — independent adversarial verification #1

**Verdict: CONFIRMED.** Attempt 6's package — Theorems N1/N2 (blindness), Lemma 4.1 (the
continuum/discrete freeze dictionary), Theorem R (the explicit refutation of uniqueness on
`T=[0,1]`, every `d`, every pointed `K`), Lemma 6.1 (the exact `K`-splitting-rigidity criterion),
Lemma 6.2/Theorem 6.3/Theorem D6 (the gluing-set dichotomy for chain costs), Proposition 8.1, and
Proposition H (assumption-free hedge determinacy on the optimal support) — is mathematically
sound, honestly scoped and labeled, and numerically reproducible bit-for-bit. One internal
inconsistency was found in Proposition H's proof and fixed directly (see below); nothing else
required correction.

## Scope confirmation (task 5)

The round adopts attempt 5's own §11.2(c) scoping verbatim (quoted in the note's §1.1, and I
independently re-checked this quotation against attempt5's file — exact match): primarily restrict
to `T^ra=T` (§§2–8, with `T=[0,1]` as the flagship case), secondarily the `ε`-optimizer
reformulation for general `T` (§9). It does not assume an optimizer exists where attempt 5 proved
none does. Confirmed correctly scoped.

## What I independently re-derived by hand

**Theorem R, in full.** Recomputed the forced `(Z_0,Z_1)` coupling from the boundary-saturation
argument (`s=0` is forced), the forced `(Z_1,Z_2)` coupling (the `−2`/`+2` atoms of `m_2` fully
consume the corresponding `m_1` atoms, leaving a residual `⅓(δ_{-1}+δ_0+δ_{+1})` at `Z_1=0`), and
the one free parameter `a∈[⅙,½]` from `a+a′=⅔` plus nonnegativity — all match the note exactly.
Independently recomputed `E^{P^a}[Z_0·1_{\{Z_2=1\}}] = a/2 − 1/6`, matching the note's `¼(2a−⅔)`
term-for-term, with range `[−1/12,1/12]`, spread `1/6` — matching the LP-measured
`0.166666667` to full precision. Independently recomputed `E^{P^a}[\sup_t X_t] = (2+a′)/4 =
¼(8/3−a)`, giving optimum at `a=½` with value `−13/24`, matching the note and the log's
`−0.541667` exactly. This is a complete, from-scratch reconstruction of Theorem R's proof, not a
plausibility check, and every number matches.

**Lemma 6.1 (the splitting-rigidity criterion), in full.** Reconstructed the parametrization of
splittings by `g∈L^∞(ν)`, the identity `v(g)=θ(bar ν_1−x)`, both order-membership reductions to
`v(g)∈−[0,y]_K`, the face fact `[0,y]_K⊆F⊆L` (from the defining property of a face of a convex
cone: `a+b∈F`, `a,b∈K ⟹ a,b∈F`), and the relative-interior fact `θy∈relint([0,y]_K)` (via
`y∈relint F` for the minimal face and `relint(A∩B)=relint A∩relint B`, Rockafellar Thm 6.5, when
the relative interiors meet — verified they do, at `θy`/`(1−θ)y`). Both directions of the
injective-iff-rigid equivalence check out independently. Verified the four cases of Corollary 6.1b
by direct computation of `L`, `L^⊥`, `Q_L` in each: `K={0}` gives the classical affine-independence
/ binomial count; `K=R_+` with strict drift collapses `Λ` to a 1-dimensional map, forcing a Dirac;
`K=R_+` mean-saturating reduces to the same binomial count as the martingale case. All four match
the note exactly.

## Numerics — independently rerun, bit-for-bit

Copied `p19_uniqueness_lp.py` to an isolated directory, deleted any cached results, and reran fresh
(scipy 1.17.1 / numpy 2.5.2 / HiGHS, same versions as the committed run). Console output matched
the committed `p19_uniqueness_run_log.txt` line-for-line, including the `0.166666667` segment
width, all eight cost spreads in U1, the `200/200 × 3` = `600/600` rigidity agreement in U3, all
PASS lines in U4/U5, and the `0/60` on-support / `5/60` off-support split in U7. Programmatic diff
of the JSON results (excluding `wall_seconds`) against the committed file: **EQUAL**. Grepped the
note and code for TODO/PLACEHOLDER/FIXME/NotImplemented: none found.

## Citation check — fetched and verified against primary sources

- **Pass–Hiew (arXiv:2506.05505):** fetched via ar5iv. Remark 2.2 verbatim: *"The set of such
  couplings is always non-empty, since we can take κ²¹³=κ²¹κ²³ to be product measure. This is in
  fact the only glueing which is also Markovian."* Lemma 4.1 verbatim: *"If μ_X⪯_c μ_Y and
  |supp(μ_Y)|=2, the set of martingale couplings Π_M(μ_X,μ_Y) is a singleton."* Both exact matches
  to the note's citations.
- **Nutz–Stebegg–Tan (arXiv:1703.10588):** fetched via ar5iv. Confirmed verbatim: *"the bivariate
  projections P_{0t}...are uniquely determined"*; *"if μ_0 is a Dirac mass, the typical case is
  that there are infinitely many left-monotone couplings"*; and that Example 7.17 shows
  left-monotone transports are not Markovian in general even when uniqueness holds. All three
  match the note exactly.
- **[BDN] (arXiv:2212.14174):** abstract fetched and re-read; confirmed it makes existence/
  construction claims only (Markovian iteration), no uniqueness claim, matching the note.
- **Beiglböck–Juillet 2016:** independently searched; confirmed left-curtain coupling is the
  unique minimizer under the martingale twist condition, with atomless marginals mapping to at
  most two points (binomial fibers) — consistent with the note's §7.1 use as a black box.

## One issue found and fixed

Proposition H's proof (§8.3) stated `E^{P*}[h_n] = p_n`, but its own parenthetical justification
("the dynamic part is a P*-supermartingale integral with **nonpositive** expectation") only
supports `≤`, not `=` — a genuine internal inconsistency. It does not affect the theorem: the rest
of the proof only ever uses the `≤` direction (`0 ≤ E^{P*}[h_n−ξ] ≤ p_n−P(µ) → 0`), and the
attained-case corollary (`h*=ξ` a.s.) still follows once `p_n=P(µ)` exactly at the attained
minimum. Fixed directly in the note (line ~747), replacing the equality with the correct
inequality and flagging the correction inline in the house `[verifier-1 correction: ...]` style,
consistent with how attempt 5's own verifier handled an analogous issue.

## Soft spots checked, not found to be errors

Reran the argument for Remark 5.3 (the `d≥2` lift of Theorem R): the note's own stated
justification ("right-continuity plus a countable dense set of times") is terse, but the claim is
in fact more directly obtainable from the note's own Lemma 4.1 (freeze lemma), applied coordinate-
wise to the piecewise-constant `µ̃`: not a bug, just a compressed cross-reference. Confirmed
Theorem 6.3 (and hence Theorem D6(c), the positive "unique-and-Markov" direction) does **not**
actually need the flagged measurable-selection gap — it only uses Lemma 6.2's `⟸` direction, which
is unconditionally proven; the blanket "PROVEN-modulo" label on Theorem D6 is therefore
conservative rather than misleading (it correctly covers the `(b)` "only if" direction at
non-finite `m_1`).

## Scope discipline

Confirmed no drift into unbounded/quasi-sure costs, the K-shaving side quest, or attempt 5's
residual P19.5-a — each mentioned only as an explicit forward pointer, matching the brief.

Commit: pending (this file plus the Proposition H fix), on branch
`attempts/problem19-uniqueness-gauge-rigidity`.
