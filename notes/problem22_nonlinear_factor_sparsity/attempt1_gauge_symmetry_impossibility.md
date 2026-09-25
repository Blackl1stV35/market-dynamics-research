# Problem 22 — Does PCA's near-sparsity-preservation theorem for sparse weak factor
# models have a nonlinear/autoencoder analogue? A gauge-symmetry non-identification
# result for the RAW autoencoder readout (not an impossibility for gauge-fixed
# autoencoder estimators), a self-corrected rescue attempt, and a narrowed open question
# [title narrowed 2026-09-25, correction C1; was "...gauge-symmetry impossibility result,
# ... and an open residual question"]

*Branch `attempts/problem22-nonlinear-factor-sparsity` (from `main`, itself continuing
`survey/area11-financial-ml-theory`). Written 2026-09-24, attacking that survey's
candidate 3: Wei & Zhang, "Does Principal Component Analysis Preserve the
Sparsity in Sparse Weak Factor Models?" [REFEREE-2 2026-09-25, R2-5: that is the title in arXiv's own metadata (API and abs page, re-checked 2026-09-25, authors Jie Wei and Yonghui Zhang); the v2 PDF that this note's page and assumption numbers refer to is headed "Can Principal Component Analysis Preserve the Sparsity in Factor Loadings?" (dated 8 November 2024). Same authors, same arXiv id; cite both titles.] (arXiv:2305.05934v2, econ.EM, DOI
10.13140/RG.2.2.23601.04965 — author names independently confirmed against arXiv's own
structured API metadata, not just the abstract page; see the correction note below),
fetched and read in full — both the abstract-level summary and the full PDF text (54
pages of main text per the authors' own arXiv comment field, plus an Online Appendix for
proofs/additional simulations bundled into the same PDF file, which runs 76 pages total
as fetched — not paraphrase-only), vs. the nonlinear/deep-learning factor-model
literature (Gu, Kelly & Xiu, "Autoencoder Asset Pricing Models," J. Econometrics 2021;
and its direct theoretical successor, Shen & Xiu, "Deep Autoencoders for Nonlinear
Factor Models: Theory and Applications," Chicago Booth Research Paper No. 25-14 / SSRN
5074409, Dec 2024 — the SSRN full text and a ResearchGate mirror both returned HTTP 403
to automated fetch; this note instead reads a PDF hosted directly on co-author Dacheng
Xiu's own institutional server, `dachxiu.chicagobooth.edu/download/AE.pdf`, internally
titled "On the Theory of Deep Autoencoders," by Zhouyu Shen and Dacheng Xiu, Chicago
Booth, dated October 4, 2024 (36 slides) — re-confirmed live via a direct HTTP HEAD
request as this correction was written, correct domain, real PDF content-type, 548KB;
see the correction note below for exactly how confident this source should be treated).*

> [REFEREE-2 2026-09-25, R2-4a] **File name.** This file is still called
> `attempt1_gauge_symmetry_impossibility.md`, a first-draft name that the corrected content
> does not support (the result is non-identification of the raw read-out, not an
> impossibility). It is deliberately not renamed in this round: a rename changes a path other
> branches or the coordinator's index may point to, and it was outside the requested minimal
> edits. The title and the text govern; the file name does not.

## Independent referee round (2026-09-25)

**Read this section first: it changes what the rest of the note is allowed to claim.**

> [REFEREE-2 2026-09-25] **Verification status at the top, exact.** This note has now been
> independently refereed **twice**: round 1 returned MATERIAL_ISSUES (its findings F1-F7 and
> corrections C1-C12 below), round 2 (a second, independent referee, reviewing branch tip
> `b129399`) returned **MINOR_ISSUES** with no material finding. Round 2's five minor findings
> and how the note now treats each are in "Second referee pass" below, tagged
> `[REFEREE-2 2026-09-25, R2-n]` where the text changed. **The round-2 edits, and the new
> script/results they cite (`p22_exp5_referee2_checks.py`, `results/p22_exp5_*.json`), have
> not been re-refereed.** No theorem statement and no previously reported number was altered
> in round 2; the additions are hedges, clarifications and new, separately labelled numbers.

An independent referee reviewed this note and the branch (reading the code via `git show`,
with its own fresh numpy code) and returned verdict **MATERIAL_ISSUES**: one material
finding and six minor ones. The referee's own summary: the core algebra (Theorem 1, Corollary
1's shear, Lemma 4') is correct; the headline framing was overstated. This round (a) checked
every finding independently before accepting it, (b) re-ran Experiments 1-3 and added
Experiment 4 (`research/problem22_nonlinear_factor_sparsity/p22_exp4_referee_round.py`;
results in `results/p22_exp4_{algebra,A,B,D}.json`; logs `exp4_*_run.log`), (c) re-read the
cited Wei-Zhang statements from the PDF (arXiv v2 pp. 7, 10-15), (d) corrected the text.
Every correction is listed with a label C1..C12 in the dated corrections log below, and
marked inline where the text changed. Where this note now says something is not established,
it says so in place.

### Findings and how the note now treats each

| # | referee finding (severity) | my independent check | verdict | treatment |
|---|---|---|---|---|
| F1 | "Impossibility" / "no rescue survives" refuted for the linear part: post-hoc gauge fixing (SVD of the fitted product) gives exactly PCA's read-out (**material**) | Algebra: PCA's own rank-2 fit put through 25 random `GL(2)` reparametrisations (cond. 1.2-39); SVD-fix recovers PCA loadings to `1.4e-15` (product fix) / `3.9e-15` (projection fix). Trained nets: Exp 2's exact AE re-run on its exact datasets (5 seeds x N=200,500,1500): raw contamination reproduced bit-for-bit (medians 0.711 / 0.788 / 0.816) and the **gauge-fixed contamination is 0.213 / 0.119 / 0.086 against PCA's 0.213 / 0.120 / 0.088**; fixed loading matrix within `4e-4-1.3e-3` (N=200), `3e-4-1.8e-3` (N=500), `7.5e-3-1.5e-2` (N=1500) of PCA's in relative Frobenius distance; bottleneck-span principal-angle cosines `>= 0.998 / 0.999 / 0.962`. Linear-decoder variant (c=0, 3 seeds at each of N=200, 500): raw 0.761 / 0.797, fixed 0.2132 / 0.1175 vs PCA 0.2132 / 0.1182 | **CONFIRMED.** The whole of Exp 2's 0.71-0.82 contamination is a raw-read-out (gauge) effect; the AEs found PCA's subspace | Title, Status, §0 rows 1/2/5/7, new §0 row, new Proposition 5 + projection fix (§6), rewritten open question (§6), new §7.4, §8, §9 all changed. "Impossibility" retracted for AE-based estimators; what stands is non-identification of the raw read-out (C1, C2) |
| F2 | §0 row 2 / Theorem 3 credit PCA's triangularity to "orthonormality", contradicting Lemma 4'; Theorem 3 listed "Proven" but is a sketch (minor) | Re-read §0 row 2, §5, §6, §9 and Wei-Zhang §2.3 (p.10: "`F'F/T = I_r` and `Λ` being diagonal") | **CONFIRMED** | Theorem 3 demoted to "explanatory synthesis, not proved"; attribution corrected to the pair (`F'F/T=I`, `Λ'Λ` diagonal ordered); §1.1 gloss labelled as the note's own heuristic (C3) |
| F3 | Corollary 1 called a "direct, exact contradiction of PCA's guarantee" (minor) | Fresh code (N=500): sheared factor sample covariance `[[1.57,-0.72],[-0.72,0.98]]` (population value `[[1.49,-0.70],[-0.70,1.00]]`), `‖cov-I‖_F = 1.17`, loading-column correlation 0.90: the point is outside PCA's feasible set | **CONFIRMED** | Reworded: observationally equivalent, not an output of the PCA estimator, no contradiction of Prop. 3.2 (C4) |
| F4 | Theorem 1 exact only for an unregularised loss; standardisation layer outside the literal statement; Lemma 2 does not imply "no selection pressure" on the trajectory (minor) | Standardised variant proved (Prop. 1') and checked numerically: fitted values change `2e-15`, unit variances kept, contamination `= abs(s/c)·median λ_1` exactly, at `ρ_z = 0.41-0.72` | **CONFIRMED** in all three parts. GKX regularisation is recalled, NOT checked | §3 scope block added; Lemma 2 scope sharpened; "no selection pressure at every step of training" withdrawn (C5) |
| F5 | DGP called "exactly" Wei-Zhang but violates Assumption 3(viii) (minor) | Assumption text read from the PDF (p.11): "The eigenvalues of `Σ*_Λ Σ_F` are distinct." With `Σ_F=I` and Uniform[1,2] loadings, `Σ*_Λ → (7/3) I`. **Nuance:** at finite N the normalised Gram matrix is NOT tied: its eigenvalue gap is 1.44 (N=200), 1.03 (500), 0.94 (1000), 0.56 (2000), 0.66 (4000), 0.25 (`10^5`), 0.14 (`10^6`), driven by random support overlap `~2.25 N^{-1/4}`. Distinct-eigenvalue design (weak loadings x1.6), same seeds, T=2000, 8 seeds: `abs(Q_21)` exponent `-0.512` (vs `-0.434` equal design, reproduced bit-identically from Exp 1), contamination exponent `-0.511` vs `-0.440`; both decay, both steeper than the theoretical `-0.3` | **CONFIRMED** (violated in the limit, not at every finite N). **Further, found here, not by the referee:** Assumptions 5, 7, 8 are also not small on the grids used (T=2000: `N^{1-α2}/√T = 0.19-0.62`, increasing with N; `N^{3/2-α2}/T = 0.06-0.87`; `√T N^{α1-2α2} = 9.1 → 3.7`, needs `→0`) | Docstring of `p22_common.py` corrected; DGP no longer called "exact"; decay replication described as a finite-sample illustration outside the theorem's stated regime (C6) |
| F6 | Back-solved rotation angles in §6 are wrong (minor) | Measured median `abs(λ_1)` on strong-only stocks `= 1.498, 1.489, 1.503` (N=200, 500, 1500); `sinθ = contam/1.496 = 0.347-0.561`, so `θ = 20.3°-34.1°`; the note's `arcsin(0.52..0.84) = 31.3°-57.1°` divided by 1 instead of by 1.5 [REFEREE-2 2026-09-25, R2-4e: with unrounded raw values over all four `δ`, `20.5°-35.1°`, §7.5a] | **CONFIRMED** | Corrected, and further caveated: even the corrected back-solve assumes a pure rotation, which the measured mixing does not support (C7, C11) |
| F7 | No real-data section, "dramatic" rests on 5 seeds and an undertrained AE at N=1500, "a fortiori for nonlinear DGPs" unproved (minor) | No real data are used anywhere in this note, so the calendar-continuity / duplicate-row / partial-year / single-observation checks do not apply. Exp 2 at N=1500 has mean MSE 0.1756 vs floor 0.16, but its gauge-fixed read-out is still within `0.002` of PCA's median contamination (0.0861 vs 0.0881), so undertraining does not drive the reported gap; the *gap itself* is the gauge effect (F1) | **CONFIRMED** (wording) | "dramatic", "diverges", "monotonically diverging" removed; the "a fortiori" claim relabelled unproved; 5 seeds per N stated (C9) |

### Further problems found by this round (not in the referee's report)

* **Prior art (C8).** For a linear autoencoder Theorem 1 is known, and the `O(k)` residual
  symmetry under L2 regularisation (of which Lemma 4', the whitening-constraint version, is an
  elementary sibling not stated in their paper as far as read) is known too
  (Kunin-Bloom-Goeva-Seed 2019, arXiv:1901.08168; statements read, proofs not checked).
* **Exp 3 fit is at the rank-1 floor (C10).** Exp 3's mean MSE is `0.379-0.389` against a
  strong-factor-only (rank-1) floor of `0.363` (`= σ_e^2 + mean λ_2^2`): those AEs did not
  fit the weak factor (all 12 runs sit above their dataset's rank-1 floor, by 0.003-0.04), and
  their bottleneck span is only `0.85-0.93` in principal-angle
  cosine from PCA's. The reported "whitening residual 0.0012" is identical in all 12 runs
  because it is the `ddof=1` floor `sqrt(2)/T = 0.00118`, not a measure of penalty tightness.
* **The Exp 2 mixing is systematic, not random (C11).** In all 15 Exp 2 runs, both
  standardised bottleneck coordinates load on the strong factor with |correlation|
  `0.73-0.92` and on the weak factor with `0.37-0.70`, and the sign of (weak loading / strong
  loading) is opposite in the two coordinates in every run: each coordinate is
  `≈ cosφ·F_1 ± sinφ·F_2` with `φ` roughly 25°-40°, a symmetric mixture, not an arbitrary
  point of the orbit. §6's phrase "evidently seed-dependent" is withdrawn. Consistency check
  of Theorem 1's algebra on the trained nets (not a prediction, since it uses the ex-post
  correlation matrix with the true factors): reading `Λ_z = Λ_0 M^{-1}` off that observed
  mixing matrix `M` predicts the raw contamination of all 15 runs to within a factor
  `0.91-1.15` (it is `≈ median|λ_1| / (2cosφ) ≈ 0.7-0.9`, independent of N).
* **Bit-identical re-run (C2).** The re-run of Exp 2 reproduces the stored JSON exactly
  (max difference `0`), on a different torch build than the referee could run. That shows the
  stored results came from this code; it is a same-code replay, not an independent replication.

### Verification status, stated exactly (C12)

Self-verified by the author; one earlier independent adversarial pass (its documented
outcome: the two sourcing fixes in the box below; the extent to which it re-derived the
mathematics is not documented in this note); then **independently refereed once (this round's
referee, 2026-09-25)**; then this round's author-side re-checks of the referee's findings,
which have **not themselves been refereed**. The note should not be described as more
verified than that.

**[REFEREE-2 2026-09-25, R2 verification update — supersedes the paragraph above.]** What is
now true, and no more: *self-verified by the author; one earlier independent adversarial
sourcing pass; independently refereed twice (round 1: MATERIAL_ISSUES; round 2: MINOR_ISSUES at
tip `b129399`); the round-1 additions (Proposition 5, Proposition 1', Experiment 4) were
largely checked by the round-2 referee (it re-derived Proposition 5 and Proposition 1' by hand,
reproduced the gauge-fix result with its own numpy and torch code, and recomputed the
Experiment 4 tables and the C11 check from the stored JSON; the items it did NOT check are
listed in "Second referee pass"); **the round-2 edits themselves have not been
re-refereed**.* So "the round-1 author-side re-checks have not been refereed" is obsolete;
the unrefereed part is now the round-2 additions.

### Not independently checked (the referee's list, plus this round's)

* Referee, not checked: the tanh-decoder AE numbers of Experiments 2-3 (the referee's torch
  failed under NumPy 2.5; it substituted its own numpy *linear* autoencoder). *Status now:*
  re-run here with a working torch build (`D:\Python\Python312`: torch 2.13.0+cu130,
  NumPy 2.4.2) and reproduced bit-for-bit — a same-code replay; no third party has
  re-implemented the tanh AE. **[REFEREE-2 2026-09-25, R2 update]** The previous sentence is no
  longer true: the second referee independently re-implemented a tanh-branch AE (its own
  torch 2.13 code, hidden width 24, its own optimiser settings, seeds and DGP code) at `N = 200`
  and `500`, `T = 1500`, 3 seeds each (6 runs), and reports raw contamination `0.80-0.90` and
  projection-fixed read-outs within `0.0004-0.0062` relative Frobenius distance of PCA's. That is
  the referee's report; I did not re-run it. It covers 2 of the 3 `N` values of Experiment 2,
  a different hidden width, and no Experiment 3 (whitened) AE, and it did not replay Exp 2/3
  bit-for-bit.
* Referee, not checked: the Shen-Xiu source (orphan slide deck, SSRN 5074409 not fetched).
  *Status now: still not checked.* This round did not re-fetch it.
* Referee, not checked: Gu-Kelly-Xiu regularisation and architecture details (recalled from
  memory). *Status now: still not checked;* only the byline was verified here, via Crossref
  (Shihao Gu, Bryan Kelly, Dacheng Xiu, *J. Econometrics* 222(1), 429-450, 2021, DOI
  10.1016/j.jeconom.2020.07.009). Every statement in this note about GKX's architecture or
  training loss is therefore unverified.
* Referee, not checked: Wei-Zhang proofs beyond the statements read (Lemma 3.5, Lemma A.2,
  the eigenvector-perturbation mechanism). *Status now: still not re-derived.* This round
  re-read the statements of Assumptions 1-8, Props. 3.1, 3.2, 3.3, 3.4, Lemma 3.5, Thms. 3.7,
  3.8 and the identification paragraph on p.7 against the PDF (all consistent with the
  note's quotations; the note's `+o_p(1)` gloss on Thm. 3.8 needs Assumptions 6 and 8, see C6).
* Also not checked here: Baldi-Hornik (1989) and Bourlard-Kamp (1988) (credited by Kunin et
  al.; not read); the proofs in Kunin et al.; whether Wei-Zhang's near-triangularity theorem
  survives a tied-eigenvalue design (only simulation evidence, which says it does not obviously
  fail); anything about the nonlinear-DGP case.

**Parts of the branch that remain unrefereed:** all of this round's additions (Prop. 1',
Prop. 5, Experiment 4, the rewritten claims); Experiment 1's baseline beyond the referee's
independent reproduction; §1.2 (Shen-Xiu quotations); §8 item 1 (the "a fortiori" claim, which
nobody has checked).

**[REFEREE-2 2026-09-25, R2 update to the paragraph above.]** After the second referee, the
parts that remain unrefereed are: (i) **every round-2 edit** (everything tagged
`[REFEREE-2 2026-09-25, R2-n]`, `p22_exp5_referee2_checks.py` and `results/p22_exp5_*.json`);
(ii) everything in the second referee's not-checked list (in "Second referee pass" below), in
particular §1.2 (Shen-Xiu), all statements about Gu-Kelly-Xiu's architecture and loss, the
Wei-Zhang proofs, and the novelty of the nonlinear/shared-network extension of Theorem 1;
(iii) §8 item 1 (the "a fortiori" claim, still unproved, untested and withdrawn). Proposition
5, Proposition 1', Experiment 4 and the C11 check are no longer in the unrefereed set: the
second referee re-derived or recomputed them.

### Corrections log — 2026-09-25

Each entry says what the note used to say, why it was wrong or overstated, and what it says
now. Inline markers `[C#]` in the body point here.

* **C1 (F1, material) — headline narrowed.** *Was:* "genuine impossibility result",
  "Is there ANY way to rescue... **No**", "no rescue survives", title "impossibility result".
  *Why wrong:* true only of the raw, un-gauge-fixed decoder read-out. For a linear decoder at
  the global optimum, the SVD of the fitted product returns PCA's `(F̃, Λ̃)` exactly
  (Proposition 5, proved; checked to `1e-15`), so an autoencoder-*based* estimator with an
  ex-post normalisation inherits Wei-Zhang's guarantee. *Now:* the result is
  **non-identification of the raw read-out** (Theorem 1, Corollary 1: the reconstruction loss
  cannot distinguish a clean read-out from a contaminated one); it is not an impossibility
  theorem about autoencoder estimators. This **narrows the stated class of the result** from
  "any autoencoder-based approach" to "raw, un-gauge-fixed read-outs".
  **[REFEREE-2 2026-09-25, R2-2]** "Inherits Wei-Zhang's guarantee" above is exact only in a
  narrow sense. (a) It holds only when the fitted product IS the best rank-`r` approximation
  (the exact optimum); away from it the fixed read-out depends on how far the AE's subspace is
  from PCA's, and can degrade sharply where PCA's own contamination is tiny (§6, Proposition 5
  scope (vi), numbers in "Second referee pass"). (b) What Proposition 5 proves is equality
  with the PC estimator applied to the **row-centred** data (the AE has biases); Wei-Zhang's
  theorems are for the uncentred estimator, so their transfer to the centred read-out is **not
  proved here** (only numerical closeness, scope (iv)). The Wei-Zhang guarantee is therefore
  not shown to be "inherited"; the exact identity with the (centred) PC read-out is.
* **C2 (F1 consequence) — Exp 2/3 statistics reinterpreted.** *Was:* the contamination
  0.71-0.82 and "AE/PCA ratio diverges 3.3x -> 9.3x" presented as evidence that autoencoders
  destroy sparsity. *Now:* they measure the raw read-out only. After the gauge fix the AE's
  contamination is PCA's (0.213 / 0.119 / 0.086 vs 0.213 / 0.120 / 0.088), so the "ratio"
  is a ratio of a gauge-dependent quantity to a gauge-fixed one, and its increase with N
  (`3.33x, 6.57x, 9.26x`, three values) is PCA's contamination shrinking under a constant AE
  raw contamination — not the AE getting worse. The re-run is a bit-identical same-code
  replay (see above).
* **C3 (F2) — orthonormality attribution; Theorem 3 demoted.** §0 row 2, §1.1 "Mechanism",
  §5, §9. *Was:* PCA "forced by the eigendecomposition algorithm's orthonormality
  constraint"; Theorem 3 "Proven". *Now:* orthonormality alone leaves an exact `O(r)`
  symmetry (Lemma 4', already in §6); the pinning is by `F'F/T=I` AND diagonal ordered
  `Λ'Λ`; "Theorem 3" is an explanatory synthesis whose proof lives in Wei-Zhang and was not
  re-derived here.
* **C4 (F3) — Corollary 1 wording.** *Was:* "direct, exact contradiction of PCA's own
  guarantee". *Now:* a different, observationally equivalent point outside PCA's feasible set.
* **C5 (F4) — Theorem 1 scope.** Exact only for an unregularised reconstruction loss (an L2
  penalty leaves `O(r)`; an L1 penalty leaves signed permutations); Exp 2/3 carry a `1e-4`
  penalty on `(c,d)`; the standardisation layer is covered by the new Proposition 1'; Lemma 2
  is about the gradient field, not the trajectory; "no selection pressure at every step"
  withdrawn.
* **C6 (F5 + own finding) — DGP vs. Wei-Zhang's assumptions.** *Was:* "exactly the
  Wei-Zhang model" (code docstring; note §7). *Now:* Assumption 3(viii) fails in the limit
  (`Σ*_ΛΣ_F → (7/3) I`), and Assumptions 5, 7, 8 are not small on the grids used, so the
  Exp 1 replication of the decay of `Q_21` is a finite-sample illustration, not a test of the
  theorem in its stated regime. Both designs (equal and distinct) show decay; exponent
  `-0.43` (equal) / `-0.51` (distinct) against a theoretical `-0.3`, so the previously
  stated "consistent with `≍_p`" reading of the `-0.43` remains a reading, not a precision
  test. Also: the §1.1 paraphrase "Theorem 3.8 gives `λ̃_i = Qλ0_i + o_p(1)`" was loose. The
  theorem (p.15) is `√T(λ̃_i − Qλ0_i) →_d N(0, Q'^{-1}Φ_iQ^{-1})` under Assumptions 1-6 **and
  8** (`√T N^{α1-2αr} → 0`, which fails on the grids used: `9.1 → 3.7` at T=2000), and the
  paraphrase is now stated that way.
* **C7 (F6) — back-solved angles.** *Was:* `arcsin(0.52..0.84) ≈ 31°-57°`. *Now:*
  `arcsin(0.52/1.496 .. 0.84/1.496) = 20.3°-34.1°`, labelled illustrative only (see C11).
  **[REFEREE-2 2026-09-25, R2-4e]** Those two inputs were rounded and cover only the `δ = 0`
  column. Recomputed from the stored, unrounded raw contamination
  (`results/p22_exp5_angles.json`, `median λ_1 = 1.4965` as before): `δ = 0` column (raw
  `0.5246-0.8407`) gives `20.5°-34.2°`; **all four `δ` columns (raw `0.5246-0.8611`, the maximum
  being at `δ = 1.0`) give `20.5°-35.1°`**. (Using the `N = 500` median `λ_1 = 1.4886` instead:
  `20.6°-35.3°`.) `results/p22_exp4_algebra.json` still carries the rounded-input figures
  `20.33-34.15`; result files are not edited. The point stands as before: illustrative only, and
  a pure-rotation reading is not supported by the measured mixing.
* **C8 (own) — prior art.** Kunin et al. 2019 added to §2; Theorem 1 for linear decoders is a
  known result, as is the `O(k)` residual symmetry under L2 regularisation (Lemma 4' is its
  whitening-constraint sibling).
* **C9 (F7) — overreach.** "dramatic", "diverges", "monotonically diverging" removed;
  the abstract-level phrase "a fortiori for nonlinear DGPs" is labelled unproved and
  untested; the hand-built one-hidden-layer tanh AE on a linear DGP is stated to say nothing
  quantitative about deep nonlinear autoencoders.
* **C10 (own) — Exp 3.** *Was:* Exp 3's `δ=0` column "corroborates Lemma 4'" and the
  whitening penalty "holds tightly (0.0012)". *Now:* the AEs in Exp 3 are at the rank-1 fit
  level (MSE 0.379-0.389 vs floor 0.363), the raw contamination there is removed by the gauge
  fix (from 0.52-0.86 to 0.11-0.17, vs PCA's 0.13-0.19), which is consistent with Lemma 4'
  but not a test of the exactly-linear whitened optimum; and `0.0012` is the `ddof=1` floor.
* **C11 (own) — Exp 2 mixing.** *Was:* "the realized rotation angle is evidently
  seed-dependent". *Now:* in Exp 2 the mixing is a stable symmetric pattern; in Exp 3 the
  polar rotation angle relative to PCA's axes is fixed by the seed, not by `δ`
  (`-151°, -48°, 63°` for seeds 0, 1, 2 at `δ=0`; within `±3°` of that at every other `δ`).
* **C12 — verification wording.** See "Verification status" above (updated by round 2, R2
  verification update).

### Second referee pass (2026-09-25; referee 2, branch tip `b129399`) [REFEREE-2 2026-09-25]

**Verdict: MINOR_ISSUES.** The second referee "could not refute the corrected note's added
claims": it re-derived Proposition 5 and Proposition 1' by hand; reproduced the gauge-fix result
with its own numpy and torch code on its own seeds and RNG streams; re-read Wei-Zhang's
Assumptions 3(viii), 5, 7, 8, Proposition 3.2 and Theorem 3.8 from the PDF; re-read Kunin et
al. Theorem 4.2 and Eq. 1; and recomputed the Experiment 4 tables and the C11 check from the
stored JSON. Its five findings are all minor. I checked each one before accepting it, and
recomputed every disputed number with fresh code (`p22_exp5_referee2_checks.py`; numbers in §7.5)
rather than copying the referee's. No theorem statement and no previously reported number was
changed; all edits are tagged `[REFEREE-2 2026-09-25, R2-n]`.

| # | referee-2 finding (minor) | my check | verdict | how the note now treats it |
|---|---|---|---|---|
| R2-1 | Theorem 1 (linear decoder) is Kunin et al. Eq. 1; Corollary 1 is Wei-Zhang's own p.7 rotation indeterminacy; for nonlinear decoders Theorem 1 is a one-line composition identity; Proposition 5 is Eckart-Young plus an SVD of the fitted product, yet is "Proven (new)" and §0 row 1 says "a proof, not a literature gap by silence". Plaut (2018), arXiv:1804.10253, is likely prior art for the post-hoc fix and is uncited | Byline via the arXiv API (HTTP 200): Elad Plaut, v3, 2018-12-28. **Read the v3 PDF** (the referee read only the abstract): the recovery rule is the left SVD of the decoder weight matrix `W_2` (equivalently the right SVD of the encoder), stated as a "Hypothesis"; the text says an earlier version "attempted to prove this statement, but was found to be erroneous"; the experiments used Adam with weight decay ("found to be beneficial"); Kunin et al.'s footnote 2 (read) says "The theorem was retracted following our correspondance" and Kunin et al. attribute the empirical success to L2 regularisation. That rule is **not** the one in Proposition 5: fresh check (§7.5c) shows the decoder-SVD read-out is not invariant to the `GL(2)` gauge of the unregularised optimum (median relative distance to PCA `0.34`, max `1.02`), while the product-SVD matches PCA to `9e-16` | CONFIRMED (missing citation; wording) | Plaut added to the §2 prior-art box with exactly the above; "Proven (new)" is qualified in the Status bullet and in §9 (new to this note, elementary, related prior art); §0 row 1's phrase is qualified in place. Whether Plaut's rule is the same as the product-SVD fix: it is not. Baldi-Hornik and Bourlard-Kamp remain unread |
| R2-2 | Proposition 5's "inherits Wei-Zhang's guarantee" is exact only at the exact optimum and can be fragile away from it; the PC-estimator equality is for *centred* data, Wei-Zhang's estimator is uncentred | Fresh sweep (§7.5b): rotating the second singular pair of the fitted rank-2 product toward the third by `φ` (MSE excess `1.8%` of `σ_e²` at `φ = 0.1`, `N = 800`): with random-sign loadings the gauge-fixed contamination is `2.6x` PCA's (`0.0283` vs `0.0103`); with the note's positive-loading design it is `0.99x` (PCA's own contamination there is `0.12`, against which a term of the size seen with random signs, about `0.03`, is small; not separately isolated) | CONFIRMED for the low-contamination baseline the referee used (its PCA contamination `0.0124` is of the size of my random-sign design's `0.0103`, not of the note's positive-loading design's `0.12`; its `2.4x` at `φ = 0.1` versus my `2.6x`; I do not know which loading design the referee used); not a visible problem in the note's own design | Hedges added in C1, §0 row 7, Proposition 5 scope (vi)-(vii) and the open item (c) pointer; Proposition 5's statement is untouched. The centred/uncentred point is stated as *not proved*; only numerical closeness (scope (iv)) |
| R2-3 | Level (and, per the referee, decay) of PCA's contamination in Experiments 1 and 4D is driven by the positive-loading support-overlap term; the `-0.43` vs `-0.3` comparison is confounded by it | Fresh 24-seed runs (§7.5d): random-sign loadings give `4.2x-9.6x` smaller `abs(Q_21)` and `4.3x-9.1x` smaller contamination (the referee: `5-15x`); positive-design loading columns are correlated `0.26 -> 0.12` (median, fitted exponent `-0.26`) against `0.055 -> 0.011` for random signs. **Not reproduced:** the referee's "fitted exponent unchanged at `-0.46`" for random signs; mine is `-0.69` / `-0.65` with 95% bootstrap intervals `[-0.88, -0.47]` / `[-0.73, -0.44]`, i.e. unresolved at this seed count | PARTLY CONFIRMED (level yes; the exponent statement is not reproduced and not contradicted) | §7.5d added; §7.1 scope note and §9 row tagged: the PCA benchmark numbers `0.213 / 0.12 / 0.088` are specific to the positive-loading design; the `-0.43` vs `-0.3` comparison is confounded by the overlap term, whose separate decay rate is not isolated here; the exponent for random-sign loadings is unresolved |
| R2-4 | Stale wording after the retraction: (a) file name; (b) §5 heading "Lemma 2 (no selection pressure)"; (c) Exp 2/3 docstrings still say "Theorem A", "central empirical test", "restore near-sparsity preservation"; (d) §7.3 says the Exp 3 AEs "capture little of the weak factor's own signal (§7.4)" but §7.4 has no such measurement; (e) corrected rotation angles use raw range `0.52-0.84`, raw maximum is `0.861` (about `35°`) | (a)-(c) confirmed by reading; also found by me: the §7.2 heading still says "the central test". (d) confirmed: the only support is MSE above the rank-1 floor, while the second principal-angle cosines are `0.855-0.898`. (e) recomputed from the stored JSON: `20.5°-35.1°` over all four `δ` (§7.5a) | CONFIRMED (all five, plus the §7.2 heading) | (a) file name kept, reason stated at the top; (b) heading changed, old wording recorded under it; (c) correction banners added to both docstrings, no executable line changed (checked by comparing the parsed code with the docstring removed); §7.2 heading annotated; (d) clause marked withdrawn in place (old text kept, as elsewhere in this note), with what is measured stated beside it; (e) recomputed range added under C7, old figures kept and labelled |
| R2-5 | Wei-Zhang title: the note gives arXiv's metadata title; the v2 PDF (from which page and assumption numbers come) is titled differently | Confirmed three ways: arXiv API and abs page give "Does Principal Component Analysis Preserve the Sparsity in Sparse Weak Factor Models?"; the v2 PDF (dated 8 Nov 2024) is headed "Can Principal Component Analysis Preserve the Sparsity in Factor Loadings?"; authors Jie Wei and Yonghui Zhang in all | CONFIRMED | Both titles now stated in the header paragraph |

**What the second referee checked and could not refute (summary of its list).** Proposition 5
proof (by hand; fresh code matched PCA to about `1e-14` over 25 random `GL(2)` reparametrisations,
condition numbers up to about 40); Proposition 1' (by hand); Experiment 4 reproduced by an
independent tanh-branch AE (see the update in the not-checked list above); Experiment 4 JSON versus the
note's tables (medians, ranges, relative distances, linear-decoder rows, Exp 3 gauge-fixed
`0.1108-0.1717` vs PCA `0.1328-0.1888`, span-rotation angles, the `0.0012` whitening floor,
rank-1 excess `0.003-0.04`, back-solved angles); the C11 consistency check (`0.91-1.15` in all 15
runs); the assumption-ratio table (A5, A7, A8) at `N = 200` and `4000`; Kunin et al.'s Eq. 1, the
L2 reduction of `GL_k` to `O_k`, and Theorem 4.2; the absence of "impossibility", "no rescue
survives", "a fortiori", "dramatic", "diverge" as live claims in the note body and code (they occur
only inside dated correction records); the fact that no real data are used (so the calendar,
filler-row, duplicate-row and partial-year checks do not apply). Wei-Zhang's Assumptions 3(viii), 5,
7, 8, Proposition 3.2 and Theorem 3.8 and the authors' names were also confirmed; Gu-Kelly-Xiu
authorship and *J. Econometrics* 222(1) 429-450 were confirmed via Crossref.

**The second referee's not-checked list (still not checked unless said otherwise).**

* The Shen-Xiu identification statement (§1.2): the slide deck and SSRN 5074409 were not
  re-fetched or read. *Still not checked here.*
* Gu-Kelly-Xiu architecture, regularisation and loss: only the byline was checked (Crossref).
  Everything the note says about GKX's training loss remains unverified. *Still unverified.*
* Wei-Zhang proofs (Lemma 3.5, Lemma A.2, the eigenvector-perturbation mechanism) were not
  re-derived; only statements and assumptions were checked. *Still not re-derived.*
* Kunin et al. proofs; Baldi-Hornik (1989); Bourlard-Kamp (1988); Plaut (2018) beyond its
  abstract (the referee did not verify whether Plaut's recovery method equals the product-SVD
  fix). *Now: Plaut's v3 text was read here and its rule is the decoder-SVD, which is not the
  product-SVD fix (R2-1, §7.5c); Kunin et al.'s proofs, Baldi-Hornik and Bourlard-Kamp remain
  unread.*
* The arXiv API returned HTTP 503 at the referee's check time; it verified bylines from the
  arXiv abs-page meta tags and PDF title pages, and GKX via Crossref. *Now: the arXiv API
  returned HTTP 200 on 2026-09-25 and the Wei-Zhang, Plaut and Kunin bylines were confirmed
  through it (Wei and Zhang; Elad Plaut; Kunin, Bloom, Goeva, Seed).*
* Exp 2 and Exp 3 bit-for-bit replay was not re-run by the referee (it re-implemented the AE
  independently instead). *Unchanged: the bit-for-bit replay remains a same-code replay by the
  author; the independent re-implementation covers only what is stated in the not-checked list
  above.*
* Whether Wei-Zhang's near-triangularity survives a tied-eigenvalue design, or a gauge-fixed
  read-out from a non-optimal AE at scale: only the referee's small numpy sweep (`N = 300` and
  `800`, one seed each). *Partly addressed only by §7.5b (5 seeds, `N = 300, 800`, `T = 800`, an
  adversarial family of non-optimal fits, not a trained AE at scale); not addressed for tied
  eigenvalues.*
* The novelty of the nonlinear or shared-network extension of Theorem 1 relative to the wider
  deep-learning symmetry literature was not surveyed beyond Kunin et al. *Still not surveyed*
  (Plaut 2018 was added, and it is about the linear case).

> **Correction (sourcing, found by independent adversarial verification after this
> note's first draft — the mathematical content below is unaffected, only two
> citations needed fixing).**
> 1. **Wrong authors, right paper, first draft only.** This note originally attributed
>    arXiv:2305.05934 to "Uematsu & Yamagata." That is wrong: arXiv's own API confirms
>    the authors are **Jie Wei and Yonghui Zhang**. Yoshimasa Uematsu and Takashi
>    Yamagata are real, different econometricians whose own 2023 papers ("Estimation of
>    sparsity-induced weak factor models" and "Inference in sparsity-induced weak factor
>    models," cited throughout Wei & Zhang's own text as "UY (2023a,b)") propose a
>    *different*, Lasso/SOFAR-penalization-based estimator, discussed by Wei & Zhang as
>    comparison prior art, not as this paper's own authors — the mix-up most likely
>    originated from the acknowledgments ("...Yoshimasa Uematsu for sharing their
>    codes...") and the very frequent in-text "UY (2023a,b)" citations being misread as
>    the paper's own byline while drafting this note, never checked against the actual
>    title page or arXiv's structured author field. Every specific quote, equation, and
>    proposition attributed to "Uematsu-Yamagata" in this note's first draft (the page-7
>    rotation-indeterminacy sentence, Definition 2.1, Assumption 2, Propositions 3.1 and
>    3.2's exact near-triangular formula, eq. 2.1) was independently re-checked against
>    the actually-fetched PDF text and genuinely appears there, essentially verbatim —
>    so the mathematical substance was never in question, only the byline, which is now
>    corrected to "Wei & Zhang" throughout this note and the accompanying code.
> 2. **The Shen-Xiu slide source is genuine but not independently re-discoverable —
>    treated with appropriately downgraded confidence, not retracted.** Independent
>    verification could not find this specific presentation linked from either Dacheng
>    Xiu's or Zhouyu Shen's own academic homepage, nor via targeted web search, raising
>    a real concern that it might not be a legitimate, citable source. Re-checked here:
>    the URL (found originally by pattern-matching the naming convention of Xiu's other
>    hosted file, `ML.pdf`, not via search) is live, on the correct institutional domain,
>    serves an actual 548KB PDF whose extracted text names Shen and Xiu as authors and
>    Chicago Booth as the affiliation — this is a real document on the paper's own
>    co-author's server, not a fabricated stand-in. What is fair to say is that it is an
>    **unlisted/orphaned file**, not currently advertised as citable by either author, so
>    a reader cannot easily re-find it independently — this note's citation of it is
>    downgraded accordingly: quotes marked "verbatim" below are genuinely exact text
>    extracted directly from this PDF (via direct text extraction, not an intermediate
>    summarizing step), but readers should treat it as a primary-source *artifact found
>    at a direct URL*, not as a peer-reviewed or author-advertised citable document. The
>    specific identification claim this note leans on ("factors identifiable up to an
>    arbitrary injective function µ") is independently corroborated, not just by this
>    slide file, by a web-search-located paraphrase of the actual SSRN working paper's
>    own abstract: *"The extracted factors converge to the truth up to a functional
>    transformation"* (found via search of the SSRN listing's indexed summary, SSRN
>    5074409) — the same qualitative claim, independently sourced, without needing the
>    slide deck to be taken on faith alone.

**Status (rewritten 2026-09-25 after the independent referee round, correction C1; the
first-draft status paragraph claimed "a genuine impossibility result ... numerically
confirmed dramatically ... no rescue survives" and is superseded by this one).**

* **Proved (elementary):** the reconstruction loss of an autoencoder with an affine
  bottleneck interface is exactly invariant under a `GL(r)` family of reparametrisations
  (Theorem 1, unregularised loss; scope in §3), so the **raw decoder read-out is not
  identified** (Corollary 1: a contaminated point with the same loss and non-vanishing
  strong-into-weak read-out `c0·λ_{i1}`; it is not an output of the PCA estimator and does not
  contradict Wei-Zhang's Prop. 3.2). For a *linear* autoencoder this is known (Kunin et al.
  2019, §2 prior-art note).
* **Proved (new, this round):** a post-hoc normalisation of the SVD type recovers PCA's
  read-out exactly from any linear-decoder autoencoder at its global optimum (Proposition 5),
  so **the claim "no autoencoder-based estimator can preserve sparsity" is false, and the
  first draft's "impossibility" is retracted in that form.** Tested: for the tanh-branch AEs of
  Experiment 2 the decoder-free projection fix returns PCA's read-out to within a relative
  Frobenius distance of at most 0.015 in 15/15 runs (contamination 0.213 / 0.119 / 0.086 vs PCA 0.213 / 0.120 / 0.088 at N = 200 / 500 / 1500;
  §7.4). Experiment 2's raw contamination `0.71-0.82` is a raw-read-out (gauge) effect, not
  evidence that autoencoders lose the sparse structure. **[REFEREE-2 2026-09-25, R2-1, R2-2]**
  "New" here means new to this note, not new to the literature: Proposition 5 is Eckart-Young
  plus an SVD of the fitted product (a few lines), and the related decoder-SVD recovery of
  principal directions from a linear autoencoder is prior art (Plaut 2018, as a hypothesis with
  a retracted proof; Kunin et al. 2019, proved for the L2-regularised loss; §2). Proposition
  5's exactness is at the exact optimum and for the row-centred PC read-out (§6, scope
  (vi)-(vii)).
* **Correct (first draft, kept):** whitening alone does not restore PCA's read-out, because
  an exact `O(r)` symmetry survives (Lemma 4', proved; the L2-regularised analogue for
  linear AEs is known). The first draft's own Proposition 4 ("whitening + linear decoder = PCA") was wrong
  and is retracted (§6); it was caught by Experiment 3, whose AEs however sat at the rank-1
  fit level (C10).
* **Demoted:** "Theorem 3" (why PCA escapes) is an explanatory synthesis, not a proved
  theorem (C3).
* **Open (narrowed):** the corrected open question of §6 is now: *for genuinely nonlinear
  decoders and DGPs, does a gauge-fixed read-out retain near-sparsity, and what is the right
  read-out when the loading is a function of characteristics (GKX-type conditional
  autoencoders)?* Not attempted. The former open question (an in-training diagonalisation
  penalty) is superseded for the linear case by Proposition 5.
* **Verification:** self-verified, one earlier adversarial sourcing pass, then independently
  refereed once (MATERIAL_ISSUES, 2026-09-25); this round's corrections are the author's own
  re-checks and are unrefereed. See the referee-round section for what remains unchecked.
  **[REFEREE-2 2026-09-25, R2 verification update; supersedes the sentence above.]**
  Self-verified; one earlier adversarial sourcing pass; **refereed twice** (round 1
  MATERIAL_ISSUES; round 2 MINOR_ISSUES, no material finding); **the round-2 edits have not been
  re-refereed.** See "Second referee pass" for the not-checked list.

Code: `research/problem22_nonlinear_factor_sparsity/` (`p22_common.py`,
`p22_exp1_pca_baseline.py`, `p22_exp2_ae_gauge.py`, `p22_exp3_whitening_sweep.py`, and, added
2026-09-25, `p22_exp4_referee_round.py` with stages `algebra`, `A`, `B`, `D`; and, added in
round 2 [REFEREE-2 2026-09-25], `p22_exp5_referee2_checks.py` with stages `angles`, `plaut`,
`sweep`, `decay` (`decay 24`), `boot`; results `results/p22_exp5_*.json`, logs `exp5_*_run.log`;
numpy/scipy only, own DGP code, seeds disjoint from Exp 1-4; §7.5).
Every number quoted below is emitted into `research/problem22_nonlinear_factor_sparsity/
results/*.json` by those scripts. The §7.2-7.3 tables come from those JSON files via
`p22_make_tables.py` (re-checked against the JSON on 2026-09-25: all entries match); the
§7.1 table was typed from the Exp 1 JSON (re-checked: one rounding slip, `|Q_21|` at N=2000
read `0.051`, JSON value `0.0505`, now `0.050`; every other entry matches); the medians/ranges quoted from Experiment 4 (§7.4 and the
referee-round section) were computed from `results/p22_exp4_*.json` by ad-hoc PowerShell
summaries and typed into the note by hand (re-checkable from the JSON; not auto-generated).
The docstring of `p22_common.py` was corrected on 2026-09-25 (C6); no executable line of
Exp 1-3 was changed.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Does Wei-Zhang's PCA near-sparsity-preservation theorem have a nonlinear/autoencoder analogue for the SAME (linear) sparse-weak-factor DGP? | **For the raw (un-gauge-fixed) read-out: no — a proof, not a literature gap by silence. [Narrowed 2026-09-25, C1: this cell originally began "No, not unconditionally". It does NOT say that an autoencoder-based estimator with a post-hoc normalisation cannot preserve sparsity: Proposition 5 shows it can for a linear decoder, and Experiment 4 shows the same read-out for the tanh-branch AEs of Experiment 2.]** Theorem 1 (unregularised loss only; scope in §3): the reconstruction loss of any autoencoder with an affine bottleneck interface (the architecture class both Gu-Kelly-Xiu's conditional autoencoder and Shen-Xiu's disjoint-decoder class belong to) is *exactly* invariant under a whole `GL(2,R)` family of bottleneck reparametrizations, for *any* realized data, at *every* point in parameter space (not just at the optimum). Corollary 1 exhibits an explicit, N-independent, bounded-weight-norm member of this family whose weak-factor loading readout is contaminated by a *fixed, non-vanishing* multiple of the true strong-factor loading, at *exactly* (verified to machine precision, `~2e-15`) the same loss as the well-aligned solution — a point that is not an output of PCA's estimator (its factor covariance is not `I`) and so does not contradict Wei-Zhang's Prop. 3.2 (C4). **[REFEREE-2 2026-09-25, R2-1: read "a proof, not a literature gap by silence" plainly: the proof is a one-line composition identity (for a linear decoder it is Kunin et al.'s Eq. 1, known; for the wider disjoint-decoder/shared-network class it is the same identity), and its content is non-identification of the raw read-out. It is not a deep result, and what §2 claims as the note's own contribution is the bridge to Wei-Zhang's `GL(r)` indeterminacy and the sparse-weak-factor framing, not the identity itself (Corollary 1's shear is Wei-Zhang's own p.7 rotation indeterminacy applied to the AE read-out).]** |
| Is this a fair comparison, or does it exploit some contrived/unrealistic freedom PCA doesn't actually have? | **It targets exactly the freedom PCA's own estimator does NOT have, and this note traces precisely why.** Wei-Zhang's own Section 2 states the classical factor-rotation indeterminacy explicitly: for *any* bounded invertible `R`, `(F0 R, Λ0(R')^{-1})` is observationally equivalent to `(F0, Λ0)` (page 7, verbatim, quoted in §1 below) — i.e. the raw linear model already has this whole `GL(r)` ambiguity. PCA is not exposed to its worst case because PCA's own estimator is not a free choice within this orbit — it is *pinned* [corrected 2026-09-25, C3; the first draft said "forced by the eigendecomposition algorithm's orthonormality constraint", which Lemma 4' contradicts: orthonormality alone leaves an exact `O(r)` symmetry] by the pair `F'F/T = I_r` AND `Λ'Λ` diagonal with ordered entries, to a specific, data/DGP-dependent residual rotation `Q`, whose realized shape is controlled by the *different eigenvalue decay rates* of strong vs. weak factors (Wei-Zhang's own Propositions 3.1–3.2). A generically-trained autoencoder's bottleneck has no analogous external force pinning it down — Theorem 1/Lemma 2 show the loss is constant along the orbit and that its gradient has zero component along the orbit at every parameter value [C5: the first draft added "at every step of training"; nothing is claimed about the optimiser's trajectory]. A normalisation of the PCA kind can, however, be added to an autoencoder *ex post* (Proposition 5). |
| Does problem 20's or problem 11's machinery transfer? | **No — different mathematical genus, checked not assumed.** Problem 20's heavy-tailed-DRO impossibility used a two-point contamination/minimax argument on a statistical *radius*; problem 11's extremal-index work is about temporal clustering of exceedances. Neither object appears in this problem, which is an *identification/estimator-selection* question (a symmetry of a loss function), not a tail-statistics or point-process question. The relevant prior art is instead this note's own careful reading of Wei-Zhang's proof mechanism (Propositions 3.1–3.2) and Shen-Xiu's own stated identification-indeterminacy result (their "Feature (Factor) Learning" slide, quoted in §2). |
| Is there ANY way to rescue a sparsity-preservation-type guarantee for an autoencoder on this DGP? | **Inside training, by whitening alone: no. Ex post, by a gauge fix: YES for a linear decoder (Proposition 5, §6) and, empirically, for the Exp 2 tanh-branch AEs (§7.4). [Corrected 2026-09-25, C1: this cell originally answered an unqualified "No" and its last sentence claimed the only ingredient was an eigendecomposition inside the estimator.]** This note's own first attempt at a rescue was itself wrong, caught by the numerical check it ran to validate it (§6). Whitening the bottleneck (`(1/T)Z'Z -> I_r`) does narrow the residual gauge freedom from `GL(r)` down to `O(r)` — but `O(r)` itself is still an *exact*, unbroken residual symmetry of the whitening-constrained least-squares problem (Lemma 4', proved and independently verified numerically to machine precision, §6), so even an EXACTLY LINEAR decoder with whitening enforced does not reduce to PCA — it reduces only to "PCA up to an arbitrary, undetermined rotation," which is exactly as free to badly mix the two factors as the original problem. Experiment 3 confirms this empirically: at `δ=0` (linear decoder, whitening enforced), contamination is `0.52-0.84` — no better than the fully unconstrained case, and nowhere near PCA's `~0.1-0.2` at comparable N [C10: true of the RAW read-out; those AEs fit only at the rank-1 level (MSE 0.379-0.389 vs a floor of 0.363) and their read-out drops to 0.11-0.17 after the gauge fix]. What actually gives PCA its guarantee is an *additional* normalisation — diagonalising `Λ'Λ` with ordered eigenvalues (which further pins `O(r)` down to sign flips) — not merely constraining second moments; that normalisation can be applied to an autoencoder after training (Proposition 5). |
| Does this matter for the actually-used Gu-Kelly-Xiu conditional-autoencoder architecture (a SHARED characteristics-to-loading network, not per-stock free parameters like PCA)? | **Yes, the gauge argument survives parameter sharing.** §3's Remark explicitly checks this: because the `GL(r)` transform acts by post-composition with a single fixed linear map on the OUTPUT of the (shared) loading network, for every stock simultaneously, it can be absorbed into that network's own final affine layer — a standard feature of essentially every practical architecture (including GKX's own beta-network) — so the non-identification is not an artifact of assuming an unrealistically flexible "one free network per stock" architecture. [C5: the statement that GKX's architecture has this affine last layer, and that its training loss is unregularised on the transformed layers, is from memory of GKX, not a fresh read; GKX are recalled as using L1/elastic-net penalties, in which case Theorem 1 does not literally cover their loss.] |
| Numerically confirmed? | **Yes, for the baseline replication (Exp 1: a finite-sample illustration, outside the theorem's stated regime, C6) and for the raw-read-out contamination of Exp 2 (reproduced bit-for-bit in Exp 4, a same-code replay, C2) — but that contamination is entirely a gauge effect: after the gauge fix of §6 the same AEs give 0.213 / 0.119 / 0.086 vs PCA's 0.213 / 0.120 / 0.088.** [Wording corrected 2026-09-25: the first draft said "Yes, dramatically".] Experiment 3 (designed as a rescue-attempt sweep) instead caught a real error in this note's own first-drafted rescue claim — see §6's correction; its `δ=0` column is consistent with Lemma 4' but its AEs are at the rank-1 fit level, so it is weak evidence (C10). See §7. |
| Can an autoencoder-based estimator preserve near-sparsity if a normalisation is applied after training? [added 2026-09-25, C1] | **Linear decoder at the global optimum: yes, exactly (Proposition 5, proved; checked to `1e-15` over 25 random `GL(2)` reparametrisations).** Tanh-branch decoder of Exp 2 with a decoder-free projection fix: read-out within relative Frobenius distance `<= 0.015` of PCA's in 15/15 runs (§7.4). *Not established:* genuinely nonlinear DGPs; time-varying, characteristic-dependent loadings (GKX-type); Exp 3-type AEs that did not reach the rank-2 fit. **[REFEREE-2 2026-09-25, R2-2: "yes, exactly" means: identical to the PC read-out computed on the row-centred data, at the exact optimum. It is not proved that Wei-Zhang's guarantee (stated for the uncentred estimator) transfers to that centred read-out, and away from the exact optimum the read-out can degrade: in an adversarial family of non-optimal rank-2 fits (§7.5b) a rotation of `0.1` rad, costing `1.8%` of the noise variance in MSE, raised the gauge-fixed contamination to `2.6x` PCA's for random-sign loadings at `N = 800`, and left it unchanged (`0.99x`) for the positive-loading design of Experiments 1-4.]** |

---

## 1. The two primary sources, extracted directly

### 1.1 Wei & Zhang (arXiv:2305.05934v2), fetched and read in full (76 pages incl. appendix)

**The model (Section 2.1, eq. 2.1).** `X_it = λ0_i' F0_t + e_it`, matrix form
`X = Λ0 F0' + e`. For factor `k`, `||Λ0_{.,k}||_0 ≍ N^{αk}`, `αk ∈ [ᾱ,1]` with `ᾱ>1/2`,
factors ordered `α1 ≥ α2 ≥ ... ≥ αr`. Nonzero loadings bounded away from zero and
infinity (Assumption 2(i), `0<λ≤|λ0_ik|≤λ̄<∞`).

**The classical identification indeterminacy, stated by the authors themselves, verbatim
(page 7):** *"For any bounded and invertible rotation matrix `R ∈ R^{r×r}`, we denote
observationally equivalent factors and loadings as: `F = F0 R` and `Λ = Λ0(R')^{-1}`."*
This is exactly the folklore "rotation problem" of factor analysis (the paper itself cites
Bailey, Kapetanios & Pesaran 2021 and Freyaldenhoven 2023 for "the prevailing
understanding that the sparsity of loadings cannot be preserved due to a matrix
rotation," page 4) — i.e. the authors' own framing is that this is the *expected*, boring
outcome that their PCA result is surprising *against*.

**Definition 2.1 (sparsest representation).** Because of this indeterminacy, the paper
fixes `R*=I_r` WLOG by *defining* the "true" `(Λ0,F0)` to already be the representative
within the `GL(r)` orbit that minimizes each `αk` sequentially (the sparsest
representation). This is a real, economically-motivated normalization (assumed of the
DGP, not derived) — not a mathematical triviality, but also not something PCA's estimator
gets any special help resolving on its own; see §3 below for why this distinction matters.

**PC estimation (Section 2.3).** `min_{Λ,F} (NT)^{-1} Σ(X_it - λ_i'F_t)^2` subject to
`F'F/T = I_r`, `Λ'Λ` diagonal — the *orthonormality constraint* is imposed by the
estimator's own definition, not chosen freely by the researcher for each dataset.
`F̃ = √T ×` (top-`r` eigenvectors of `X'X/(NT)`, decreasing eigenvalue order),
`Λ̃ = XF̃/T`.

**Proposition 3.1.** `Ṽ_k ≍_p N^{αk-1}` (the `k`-th largest eigenvalue of `X'X/(NT)`) —
different factors' eigenvalues decay at *different*, strength-dependent rates.

**The rotation matrix and its near-triangularity (Section 3.2, `Q := T^{-1}F̃'F0`).**

**Proposition 3.2 (verbatim).** *Under Assumptions 1–5, the `r×r` matrix `Q` is full rank
w.p.a. 1 and*
```
Q_lk ≍_p N^{αl-αk}   for 1 ≤ k ≤ l ≤ r
     = O_p(1)         for 1 ≤ l < k ≤ r.
```
For `r=2` (`α1>α2`, gap `ζ:=α1-α2>0`): `Q_21 ≍_p N^{α2-α1} = N^{-ζ} → 0` (strong-into-weak
contamination vanishes) while `Q_12 = O_p(1)` (weak-into-strong contamination is *not*
required to vanish — the theorem only protects the weak factor's own readout). Theorem 3.8
[reworded 2026-09-25, correction C6; the first draft wrote "gives `λ̃_i = Qλ0_i + o_p(1)`"]
states, under Assumptions 1-6 **and 8**, `√T(λ̃_i − Qλ0_i) →_d N(0, Q'^{-1}Φ_iQ^{-1})`
(paper p.15), so `λ̃_i = Qλ0_i + O_p(T^{-1/2})` and `λ̃_{i2} = Q_21λ0_{i1} + Q_22λ0_{i2} +
O_p(T^{-1/2})`; for `i` off the weak support (`λ0_{i2}=0`) this is `Q_21λ0_{i1}` up to the
same error, with `Q_21 → 0` — the sparsity-preservation claim, stated precisely. Assumption
8 (`√T N^{α1-2αr} → 0`) is not satisfied on the grids of §7 (C6).

**Mechanism (why `Q` is near-triangular) — [reworded 2026-09-25, correction C3; the
first draft attributed this to "orthonormality"].** What the paper actually proves is
Proposition 3.1 (`Ṽ_k ≍_p N^{αk-1}`, Assumptions 1-4), Proposition 3.2 (Assumptions 1-5)
and Lemma 3.5 (`H_j = H + O_p(γ_NT)`, `j=1,...,4`, with `H_3 = Q^{-1}` and
`γ_NT = max(N^{α1/2-αr}T^{-1/2}, N^{1-αr}T^{-1}, N^{α1-2αr})`); this note re-checked
those three statements against the PDF (arXiv v2, pp. 12-14) but did NOT re-derive their
proofs. The one-sentence gloss this note previously gave ("a weaker eigenvector can only be
pulled toward a stronger one by an amount inversely related to their eigenvalue gap, which
scales like `N^{α2-α1}`") is the note's own **heuristic reading, not a statement from the
paper**. The estimator's defining normalisation is the PAIR `F̃'F̃/T = I_r` AND `Λ̃'Λ̃`
diagonal with eigenvalues ordered (paper §2.3, quoted above); orthonormality of `F̃` alone
leaves an exact `O(r)` symmetry (Lemma 4', §6), so it cannot by itself be what forces
triangularity.

### 1.2 Shen & Xiu, "Deep Autoencoders for Nonlinear Factor Models" (read via an Oct-2024
slide deck hosted on co-author Dacheng Xiu's own institutional server, 36 slides, full
text extracted — see the sourcing correction note above for exactly how this source
should be weighted: genuine and live, but not independently re-discoverable via search
or either author's own homepage)

**Model (their eq., "Nonlinear Factor Model" slide).** `X_it = ϕ*_i(F*_t) + U_it`, `ϕ*_i:
R^K→R` an unknown, individual-`i`-specific function (Yalcin & Amemiya 2001) — this
*nests* the linear model as the special case `ϕ*_i(F_t)=Λ_i'F_t`.

**Architecture ("disjoint output decoder", their eq. 1–2).** Encoder `ρ:R^N→R^{K1}` a
deep net, decoder a *separate* small net `ϕ_i:R^{K1}→R` per output `i` (a sparse-link
variant of a fully-connected decoder, explicitly built to reduce parameter count — this is
the class both this note's Theorem 1 and Shen-Xiu's own asymptotic theory use). Trained by
nonlinear least squares, `min Σ_t Σ_i (ϕ_i(ρ(X_t)) - X_it)^2`.

**Their own non-asymptotic guarantees.** Denoising-error and out-of-sample bounds
(their "AEs' Denoising Performance" / "Properly Parameterized Encoder" slides) achieving
minimax nonparametric-regression rates — genuine, real theory, but entirely about
*prediction error*, never about the *loadings'* structure or sparsity.

**The identification statement that is the crux of this note, extracted directly from the
slide PDF's text layer, word for word ("Feature (Factor) Learning" slide):** *"Factors are
identifiable up to invertible transformations. With any injective function `µ:R^K→R^K`,
the DGP can be rewritten as: `X_it = ϕ*_i∘µ^{-1}∘µ(F*_t) + U_it`, so that `µ(F*_t)` can,
equivalently, serve as factors."* Their own recovery guarantee (same slide) is only that
*some* function `µ` of the trained encoder's output tracks `F*_t` well —
`(1/T)Σ||µ(F̃_t)-F*_t||² ≤ C(...)·log⁴(T)` — with **no claim, and no attempted claim, about
the SHAPE of `µ`** (in particular, nothing ruling out `µ` being a badly-behaved
reparametrization from a sparsity standpoint). This is a direct textual extraction from a
real, live-re-confirmed file (not a summarizing model's paraphrase), and is independently
corroborated in substance — not merely taken on the slide deck's own authority — by a
web-search-located paraphrase of the actual SSRN working paper's own abstract ("the
extracted factors converge to the truth up to a functional transformation," found via
search, see the correction note above). Together these support the survey's
characterization of this gap ("no proven analogue... for nonlinear... estimators") as
accurate: the strongest identification result available for this estimator class is
explicitly agnostic to exactly the structural question Wei-Zhang answer for PCA.

---

## 2. What's actually novel here, stated to pre-empt the obvious objection

A fair reader will note: "rotation indeterminacy of factor models" (§1.1) and "arbitrary
reparametrization ambiguity of autoencoder bottlenecks" (§1.2, and folklore in the deep
learning literature — post-composing an invertible map onto a hidden layer and its
inverse onto the next layer leaves any network's computed function unchanged) are each,
*separately*, well-known facts, decades or years old respectively. Restating either alone
would not be a new result.

> **Prior art added 2026-09-25 (correction C8; missed in the first draft, found during the
> referee-round re-check).** For a *linear* autoencoder the whole gauge story of §3 and §6
> is already in the literature: Kunin, Bloom, Goeva & Seed, "Loss Landscapes of Regularized
> Linear Autoencoders," ICML 2019 (arXiv:1901.08168; byline confirmed via the arXiv API —
> Daniel Kunin, Jonathan M. Bloom, Aleksandrina Goeva, Cotton Seed). Their introduction
> states that the unregularised loss is invariant under `(W1,W2) -> (G W1, W2 G^{-1})`,
> `G in GL_k(R)` (their eq. 1), that "linear autoencoders learn the subspace spanned by the
> top principal directions but cannot learn the principal directions themselves," that L2
> regularisation of encoder and decoder "reduces the symmetry group from `GL_k(R)` to the
> orthogonal group `O_k(R)`," and (their Theorem 4.2, statement read; proof not checked here)
> that the critical set of the unregularised loss is `{(W2,W1) = (U_I G^+, G U_I')}` (a
> `GL`-orbit per principal subspace) while for the L2-sum loss it is an `O_k` orbit, with the
> principal directions recovered as the *left singular vectors of the decoder*. That last
> sentence is closely related to (for the regularised loss) the post-hoc gauge fix of
> Proposition 5 below. Bourlard-Kamp (1988) and
> Baldi-Hornik (1989) are credited by Kunin et al. with the earlier subspace/critical-point
> characterisations; those two were NOT read here. So Theorem 1 restricted to a linear
> decoder is a known fact, and so is the `O(r)` residual symmetry under L2 regularisation
> (Lemma 4' is the whitening-constraint sibling of that fact, elementary); the parts that are this note's
> own are the ones listed in the next paragraph (the sparse-weak-factor bridge and the
> nonlinear/shared-network extension of the argument).
>
> **[REFEREE-2 2026-09-25, R2-1] Further prior art: Plaut (2018).** Elad Plaut, "From Principal
> Subspaces to Principal Components with Linear Autoencoders," arXiv:1804.10253 (byline and
> version dates checked through the arXiv API on 2026-09-25: single author Elad Plaut, v3
> 2018-12-28, stat.ML). What I **read** (the v3 PDF, six pages; not only the abstract): the
> stated goal is to recover the PCA loading vectors from the weights of a trained linear
> autoencoder; the recovery rule is the left singular vectors of the decoder weight matrix `W_2`
> (equivalently the right singular vectors of the encoder), and it appears in the text as a
> "Hypothesis", with the note that "an earlier version of this work attempted to prove this
> statement, but was found to be erroneous"; the experiments (MNIST, CUB-200-2011) used Adam,
> with weight decay reported as beneficial. Kunin et al.'s footnote 2 (read) says "The theorem
> was retracted following our correspondance" [sic] and Kunin et al. explain the empirical
> success by the L2 regularisation in Plaut's training code. Consequence for this note: Plaut
> is prior art for the *goal* (post-hoc recovery of principal directions from a linear AE), but
> its rule is the decoder-SVD, **not** the product-SVD or projection fix of Proposition 5, and
> the decoder-SVD is not gauge-invariant for the unregularised loss (fresh check, §7.5c). I did
> not read Baldi-Hornik or Bourlard-Kamp, or Kunin et al.'s proofs.

**What is new is the specific bridge, made precise and then pushed to a clean
construction:** (i) showing that in this exact setting (bottleneck dimension `= r`, DGP
linear as in Wei-Zhang) the autoencoder's generic reparametrization symmetry
*specializes exactly* to Wei-Zhang's own named `GL(r)` indeterminacy (§1.1's
`(F0 R, Λ0(R')^{-1})` — not merely "a similar-flavored" ambiguity, but the identical
algebraic object, Corollary 1 below); (ii) rigorously explaining *why* PCA nonetheless
escapes the bad consequences of an ambiguity it is, in principle, just as exposed to
(§3: a data-determined, non-free normalization vs. a training objective with zero gradient
component along the orbit, Lemma 2 [wording changed 2026-09-25, C3/C5; the first draft said
"an eigen-perturbation-forced, non-free normalization" and "literally zero gradient signal"]);
and (iii) constructing an explicit, minimal, numerically-verified counterexample achieving
an EXACT loss tie with non-vanishing, N-independent contamination of the raw read-out
(Corollary 1) — closing the "is there possibly some hidden reason the extra flexibility
doesn't actually bite in this specific case" question the survey leaves open, for the raw
read-out (the hidden reason that does exist is ex-post normalisation, Proposition 5), rather
than re-deriving the general indeterminacy fact that motivated the question in the first
place.

---

## 3. Theorem 1 — exact gauge invariance of the disjoint-decoder autoencoder loss

**Setup.** Let the encoder's final layer and the decoder's first layer be affine (true of
literally every architecture in both source papers: Shen-Xiu's `F^{K1}_{K0}(d,w,C,B)` class
has `f(x) = W_d σ(...)`, an affine final layer by construction; Gu-Kelly-Xiu's conditional
autoencoder likewise has an affine map from the shared beta-network's last hidden layer to
the loading output). Write `ρ(x) = W_ρ h(x) + v_ρ` (`W_ρ ∈ R^{r×m}`, bottleneck width `r`)
and `ϕ_i(z) = g_i(W_{φ,i} z + v_{φ,i})`, or in the shared/conditional case,
`ϕ_i(z) = β(θ_i)'z` with `β:R^p→R^r` itself ending in an affine layer `β(θ) = W_β k(θ) +
v_β`.

**Theorem 1.** *For any invertible `R ∈ GL(r,R)`, define*
```
ρ_R(x) := R ρ(x)             [W_ρ ← R W_ρ,  v_ρ ← R v_ρ]
ϕ_{i,R}(z) := ϕ_i(R^{-1} z)  [W_{φ,i} ← W_{φ,i} R^{-1}   or, shared case,  W_β ← R^{-T} W_β]
```
*Then `ϕ_{i,R}(ρ_R(x)) = ϕ_i(ρ(x))` identically, for every `x`, every `i`. Consequently,
for the training loss `L(ρ,ϕ) = Σ_t Σ_i (ϕ_i(ρ(X_t)) - X_it)^2`, `L(ρ_R,ϕ_R) = L(ρ,ϕ)`
exactly, for any realized data `X`, any `N,T`, any noise realization, at every `(ρ,ϕ)` in
parameter space (not only at a minimizer). If `(ρ,ϕ)` lies in a weight-magnitude-bounded
class with bound `C`, then `(ρ_R,ϕ_R)` lies in the same architecture's class with bound
`C·max(||R||_op, ||R^{-1}||_op)` — a fixed, N-independent inflation for any fixed `R`.*

*Proof.* `ϕ_{i,R}(ρ_R(x)) = ϕ_i(R^{-1}·Rρ(x)) = ϕ_i(ρ(x))` by direct substitution
(associativity of matrix multiplication); in the shared-network case,
`ϕ_{i,R}(z) := β_R(θ_i)'z` with `β_R(θ):=R^{-T}β(θ) = R^{-T}W_β k(θ) + R^{-T}v_β`, an affine
map with the SAME architecture (append/absorb the fixed linear map `R^{-T}` into `β`'s own
last layer), giving `ϕ_{i,R}(ρ_R(x)) = (R^{-T}β(θ_i))'·Rρ(x) = β(θ_i)'R^{-1}Rρ(x) =
β(θ_i)'ρ(x) = ϕ_i(ρ(x))`, same identity. Since `L` depends on `(ρ,ϕ)` only through the
composed function's values at the realized data, `L(ρ_R,ϕ_R)=L(ρ,ϕ)` follows immediately. ∎*

**Remark (parameter sharing survives, per the verdict table above).** The shared-network
proof above is the explicit check that Gu-Kelly-Xiu's *actual* conditional-autoencoder
architecture (one beta-network shared across all `N` stocks, not `N` independent decoders)
is covered, not just Shen-Xiu's more abstractly-general disjoint-decoder class. (The
statement about GKX's architecture, and about "literally every architecture in both source
papers", is from memory of those papers' model definitions, not from a fresh read of
them: only their bylines were re-verified — GKX via Crossref, *J. Econometrics* 222(1),
429-450, 2021, DOI 10.1016/j.jeconom.2020.07.009; see the not-checked list in the
referee-round section.)

**Scope of Theorem 1, stated exactly [added 2026-09-25, correction C5, after the referee
noted these limits].**

1. *Unregularised loss only.* `L(ρ_R,ϕ_R) = L(ρ,ϕ)` is a statement about the
   reconstruction sum of squares. Any weight penalty on the transformed layers breaks it:
   an L2 penalty on `W_ρ` and `W_φ` reduces the orbit from `GL(r)` to `O(r)` (this is the
   Kunin et al. observation for linear AEs); an L1 penalty reduces it to signed
   permutations and explicitly favours sparse weights, which is the very property under
   discussion. GKX are recalled (NOT re-read) as using L1/elastic-net penalties and early
   stopping; if so, Theorem 1 does not literally cover their training loss and its
   relevance to GKX is an untested extrapolation. Experiment 2/3 losses carry a small
   `1e-4` L2 penalty on the nonlinear branch `(c,d)`, and `d` transforms under `R`, so the
   exact tie holds there for the reconstruction term and for the linear read-out `b`, up to
   that small penalty term.
2. *The per-coordinate standardisation layer of Experiments 2-3 is a nonlinear function
   of the parameters, outside the literal statement.* It does not destroy the orbit.
   **Proposition 1' (standardised variant, proved here; not in the first draft).** Let
   `z_std = D(z - μ)` with `D = diag(1/sd(z_k))` and `C` the sample correlation matrix of
   `z`. For any `G in GL(r)` with `diag(G C G') = 1`, replace the encoder's final affine map
   `z -> R z` by `z -> (G D) z`, and the decoder `ϕ_i` by `ϕ_i ∘ G^{-1}`. Then every fitted
   value is unchanged and the new bottleneck is again per-coordinate standardised.
   *Proof.* The new centred bottleneck is `G D (z - μ) = G z_std`, whose coordinate
   variances are `diag(G C G') = 1`, so its standardiser is the identity and the new
   `z_std'` equals `G z_std`; the new decoder returns `ϕ_i(G^{-1} G z_std) = ϕ_i(z_std)`. ∎
   The group `{G : diag(GCG')=1}` has
   dimension `r^2 - r` (for `r=2`: 2). It contains `G = [[c, s],[0, 1]]` with
   `c^2 + s^2 + 2csρ = 1`, whose inverse has `[G^{-1}]_{12} = -s/c`, so the weak-column
   read-out of a strong-only stock is `-(s/c) λ_{i1}`: a fixed multiple of the strong
   loading, for any fixed `s`. Verified numerically with fresh code (Exp 4 `algebra` stage,
   `results/p22_exp4_algebra.json`, `standardised_orbit`): fitted-value change `~2e-15`,
   unit coordinate variances kept to `1e-15`, contamination equal to `|s/c|·median λ_1` to
   all printed digits, at cross-correlation `ρ_z = 0.41-0.72`.
3. *Lemma 2 (§5) is about the loss's gradient field, not about the optimiser's path.* A
   zero gradient component along the orbit does not imply zero *drift* of the orbit
   coordinate under gradient flow or Adam (conserved quantities / imbalance dynamics of
   factorised models are a separate literature), and does not imply "no selection pressure
   at every step of training" in the sense the first draft used. The note claims only the
   loss-surface fact.

---

## 4. Corollary 1 — an explicit, exact, N-independent counterexample

**Corollary 1.** *Let `(ρ*,ϕ*)` be any autoencoder achieving `ρ*(X_t)=F0_t` and
`ϕ*_i(z)=λ0_i'z` (the best-case "correctly aligned" solution — exact recovery of the
true, sparsest-representation factors and loadings; Theorem 1's tie holds regardless of
whether this exact-recovery assumption holds, but this choice of baseline makes the
induced "loading readout" interpretable as a fixed matrix, not a function of `t`). For any
`c0 ∈ R`, let*
```
R = [[1, -c0], [0, 1]]   (so R^{-1} = [[1, c0], [0, 1]])
```
*Then `(ρ_R,ϕ_R)` of Theorem 1 achieves EXACTLY the same loss as `(ρ*,ϕ*)`, and its
induced loading matrix `Λ_R := Λ0 R^{-1}` satisfies, for every stock `i`:*
```
[Λ_R]_{i2} = c0 · λ0_{i1} + λ0_{i2}.
```
*In particular, for `i` on the strong support but off the weak support (`λ0_{i1}≠0,
λ0_{i2}=0`, a set of size `≍ N^{α1}` under Wei-Zhang's Assumption 2), the weak
-factor readout is `[Λ_R]_{i2} = c0·λ0_{i1}`, a FIXED (in `N`), non-vanishing multiple of
the true strong loading, for a fixed weight-bounded `c0`. [Reworded 2026-09-25, correction
C4: the first draft said "in direct, exact contradiction of PCA's own guarantee
(`Q_21 ≍_p N^{-ζ} → 0`)". That overstated it. The point `(ρ_R,ϕ_R)` is NOT an output of
the estimator Wei-Zhang analyse: its factor covariance is `R R' = [[1+c0^2, -c0],[-c0, 1]]`,
not `I`, and its loading columns are not orthogonal, so it violates both halves of PCA's
normalisation (`F'F/T = I_r`, `Λ'Λ` diagonal). It shows that the reconstruction loss takes
the same value at a different, observationally equivalent, contaminated point — i.e. that
the loss cannot tell the two points apart — and it does not contradict their Proposition
3.2. Fresh-code check, N=500 and 2000, T=1000, seeds 777500 and 779000, `c0=0.7`
(`results/p22_exp4_algebra.json`, `shear`): fitted-value difference `1.8e-15`; median
weak-column read-out on strong-only stocks `1.0751` (N=500) and `1.0491` (N=2000), equal to
`c0 × median|λ_1|` to all printed digits; `‖cov(F_R) - I‖_F = 1.17 / 1.08`; correlation
between the two loading columns `0.90 / 0.92`.]*

*Proof.* Direct algebra (verified to machine precision numerically, see below — this is
the SAME class of check this project's other threads run before trusting hand-derived
matrix algebra): `Λ_R = Λ0 R^{-1}`, row `i` is `λ0_i' R^{-1} = (λ0_{i1}, λ0_{i2})·[[1,c0],
[0,1]] = (λ0_{i1}, c0λ0_{i1}+λ0_{i2})`. ∎*

> **Self-caught arithmetic error, corrected before this was trusted (worth recording,
> per this project's own convention of flagging exactly this kind of slip).** The first
> attempt at this construction used `R=[[1,0],[c0,1]]` (a *lower*-triangular shear) and
> the transpose convention `Λ_R = Λ0(R^{-1})'`, and concluded (wrongly) that the weak
> -factor column stayed exactly zero on strong-only stocks — the OPPOSITE of the intended
> counterexample; direct numerical verification (`Λ0 @ Rinv.T` on a small hand-built
> `N=6` example) showed the *strong*-factor readout picking up contamination instead
> (the `Q_12`-type direction, already allowed to be `O(1)` by the theorem — not a
> counterexample at all). The bug was a transpose/orientation slip: the correct object is
> `ϕ_{i,R}(z) = λ0_i'R^{-1}z`, whose ROW-vector coefficient is `λ0_i'R^{-1}` (not
> `λ0_i'(R^{-1})'`), so `Λ_R = Λ0 R^{-1}` (no transpose on the second factor). Re-deriving
> with the correct convention and re-verifying numerically (exact reconstruction error
> `4×10⁻¹⁶`, i.e. machine precision) gives the `R=[[1,-c0],[0,1]]` construction above,
> which DOES contaminate the weak-factor column as claimed. This is exactly the kind of
> sign/transpose error this note's own §2 warns is easy to make when reasoning about
> rotation conventions by hand; it was caught by direct numerical double-check before
> being written up as a result, not after.

**Interpretation.** Corollary 1 is not merely "a large" value — it is architecturally
*exact* and *free*: the loss function places literally no constraint on `c0` beyond the
network's a priori weight-magnitude bound, which does not need to grow with `N` at all
(`c0=0.7`, say, works at every `N`). This is the precise sense in which "does the
*raw decoder read-out* of the autoencoder inherit an analogous near-triangular structure" has
a clean NO answer: not "the contamination is merely hard to bound," but "the training
objective is exactly indifferent to it." [Qualified 2026-09-25, C1: the first draft
said "does the autoencoder inherit ..." without "raw decoder read-out". An
autoencoder-based *estimator* that adds a PCA-type normalisation after training does inherit
PCA's read-out (Proposition 5, §6); the objective's indifference concerns the raw decoder
only.]

---

## 5. Why PCA is different: Theorem 3 (synthesis) and Lemma 2 (zero gradient component along the orbit)

> [REFEREE-2 2026-09-25, R2-4b] This heading used to read "... and Lemma 2 (no selection
> pressure)". That phrase was withdrawn in C5 (Lemma 2 is about the loss's gradient field, not the
> optimiser's trajectory) but survived in this heading; the lemma's statement is unchanged.

**"Theorem 3" — DEMOTED 2026-09-25 (correction C3) to an explanatory synthesis, not a
proved theorem.** *First-draft text, kept for the record and marked as corrected:* "PCA's
estimator `F̃` ... is subject only to the ALGORITHM's own orthonormality convention ...
standard eigenvector-perturbation theory forces the realized residual rotation `Q` ... into
the near-triangular shape of Proposition 3.2." Two problems, both found by the referee:
(i) it is an unproved sketch ("standard eigenvector-perturbation") of a result whose proof
lives in another paper (Wei-Zhang Prop. 3.2 / Lemma 3.5), which this note did not re-derive,
yet it was listed as "Proven" in §9; (ii) it credits *orthonormality* with forcing the
triangular shape, which §6's own Lemma 4' contradicts (orthonormality alone leaves an exact
`O(r)` symmetry). **What can be said** (explanatory, not proved here): the PC estimator is
`√T` times the top-`r` eigenvectors of a specific matrix, i.e. it is the unique (up to signs,
when the top-`r` eigenvalues are distinct) point of the `GL(r)` orbit satisfying BOTH
`F̃'F̃/T = I_r` AND `Λ̃'Λ̃` diagonal with ordered entries — a normalisation that is a
*deterministic function of the data*, not a free choice — and Wei-Zhang show that this
data-determined point has the near-triangular `Q` (Prop. 3.2), a fact that depends on the
different eigenvalue orders `Ṽ_k ≍_p N^{αk-1}` (Prop. 3.1). A raw autoencoder read-out has no
such data-determined normalisation, which is the precise sense in which the two differ;
Proposition 5 below shows that adding exactly that normalisation ex post recovers PCA's
read-out for a linear decoder.

**Lemma 2 (zero directional derivative along the orbit — fully rigorous, elementary).**
*Let `θ=(W_ρ,v_ρ,W_{φ,i},v_{φ,i},...)` be the full parameter vector and let `g(s)` be any
smooth curve in `GL(r)` with `g(0)=I`. By Theorem 1, `L(g(s)·θ) = L(θ)` for every `s`
(constant, not just at `s=0`). Differentiating at `s=0`: `0 = d/ds|_0 L(g(s)·θ) =
∇_θL(θ)·(d/ds|_0 g(s)·θ)`. I.e. `∇_θL(θ)` is exactly orthogonal (zero inner product) to
every infinitesimal-orbit direction, AT EVERY `θ`, not only at a minimizer.*

*Proof.* Immediate chain rule on the identity established by Theorem 1 (which holds for
every `θ`, so both sides can be differentiated as functions of `s` at fixed `θ`). ∎*

**What this does and does NOT establish (an explicit, deliberately hedged scope note;
sharpened 2026-09-25, correction C5).** *Lemma 2 says the loss is constant along the orbit;
it does not say the optimiser's trajectory has no preferred orbit coordinate.* Under
gradient flow on a factorised model the orbit coordinate can drift and factorised models have
conserved "imbalance" quantities; this note did not analyse either, so "no selection
pressure at every step of training" (first-draft wording of §0 row 2) is withdrawn and the
sentence below is the whole claim. Lemma 2 rigorously shows the reconstruction loss alone
supplies *zero* gradient signal, at every point in parameter space, to prefer any one
`GL(r)`-orbit representative over another — a strictly stronger and more mechanistic statement than "there merely exist bad
global minima" (Corollary 1 alone would leave open the possibility that some other,
loss-based force disfavors them in practice). It does **not** rigorously establish that a
discrete-time, adaptive-learning-rate optimizer (Adam, used in this note's own
experiments) exactly conserves the orbit-coordinate along its whole finite trajectory —
that would require additional care about whether the group action is compatible with
Adam's per-coordinate rescaling, which this note has not attempted and does not claim.
The practical consequence — that a plain reconstruction-trained autoencoder's realized
contamination should be driven mainly by initialization/optimizer idiosyncrasies rather
than by anything DGP- or `N`-dependent, and hence should NOT shrink with `N` the way
PCA's does — is treated here as a **numerically-tested empirical claim** (Experiment 2,
§7), not an extension of the proof.

---

## 6. Attempted rescue, self-corrected: Lemma 4' (whitening leaves an exact residual
## `O(r)` symmetry) — the natural fix does not work, and the note's own first attempt
## at proving otherwise was wrong

> **Correction, recorded here rather than silently fixed, per this project's own
> convention (see problem 20's note for the precedent).** This section originally
> claimed a "Proposition 4": that constraining the bottleneck to be exactly whitened
> (`(1/T)Z'Z → I_r`) *and* restricting the decoder to be exactly linear reduces the
> autoencoder, by the Eckart-Young-Mirsky theorem, verbatim to PCA — and hence inherits
> Wei-Zhang's Proposition 3.2 outright. **This is wrong.** It conflates two
> different facts: (i) the *best rank-r approximating subspace* of `X` is unique
> (Eckart-Young-Mirsky, true), with (ii) the specific *factorization* `(B,Z)` that a
> whitening-constrained least-squares optimization converges to is uniquely PCA's own
> eigenvector-based one (false). Minimizing `||X-BZ'||_F^2` subject only to `Z'Z/T=I_r`
> has an *exact*, unbroken residual `O(r)` gauge symmetry — proved below as Lemma 4' —
> and PCA's own further pinning-down (to sign flips only) comes from an *additional*
> ingredient, diagonalizing `Λ'Λ` via eigendecomposition with distinct, ordered
> eigenvalues, which a generic whitening-constrained gradient-based fit has no reason to
> reproduce. This was caught by Experiment 3 itself (run to numerically validate the
> original claim): at `δ=0` (exactly linear decoder, whitening penalty active,
> whitening residual measured at `0.0012`, i.e. holding tightly), contamination measured
> `0.52-0.84` across seeds — no better than the fully unconstrained case (§7.2's
> `0.66-0.85`), and nowhere close to PCA's `~0.12-0.18` at the same `N=500`. This
> directly falsified the original claim rather than merely leaving it untested, and is
> reported here as a genuine correction, independently re-derived and re-verified below
> (not just patched over).
>
> **[Qualification added 2026-09-25, C10.** The logical refutation of Proposition 4 is Lemma
> 4' below (a proof), not Experiment 3: Exp 3's AEs were at the rank-1 fit level (MSE
> `0.379-0.389` vs. a strong-factor-only floor of `0.363`), so it *illustrated* rather than
> "directly falsified" the claim; "holding tightly (`0.0012`)" means only that the two
> coordinates' cross-correlation is below the `ddof=1` floor `sqrt(2)/T`. The correction to
> Proposition 4 itself stands.]

**Lemma 4' (exact residual `O(r)` symmetry under whitening — fully proved).** *Let
`(ρ,ϕ)` be any autoencoder with bottleneck `z=ρ(x)∈R^r` and an exactly linear decoder
`ϕ_i(z)=a_i+b_i'z`, and suppose the realized bottleneck values `{z_t}_{t=1}^T` satisfy
`(1/T)Σ_t z_tz_t' = I_r` exactly (the whitening constraint). For any `O∈O(r)`
(`O'O=I_r`), define `z_{t,O}:=Oz_t` (equivalently, post-compose the encoder's final
affine layer with `O`) and `b_{i,O}:=Ob_i` (pre-compose the decoder's linear map with
`O'`, i.e. `a_i+b_{i,O}'z_{t,O} = a_i+b_i'O'Oz_t = a_i+b_i'z_t`). Then: (a) the
reconstruction is exactly unchanged, `a_i+b_{i,O}'z_{t,O}=a_i+b_i'z_t` for every `i,t`;
(b) the whitening constraint is exactly preserved, `(1/T)Σ_t z_{t,O}z_{t,O}' =
O(1/T)Σ_tz_tz_t'O' = OO'=I_r`. Hence the whitening-constrained least-squares loss is
*exactly* invariant under the entire `O(r)` orbit, not merely approximately, and not
only at a minimizer.*

*Proof.* Direct substitution as in Theorem 1's proof, restricted to `R=O∈O(r)` (for
which `R^{-1}=R'`, so the general `GL(r)` construction specializes cleanly and,
unlike the general case, preserves the second-moment constraint exactly by
orthogonality). ∎*

*Independently re-verified numerically* (outside the main experiment scripts, as a
direct sanity check before trusting this correction): for a random whitened `Z∈R^{50×2}`
and a random rotation angle `θ=0.9`, `(ZO)'(ZO)/T = I_2` to machine precision
(`~10⁻¹⁷` residual) and the reconstructed fit `B(Z')` vs `(BO)(ZO)'` agree to
`8.9×10⁻¹⁶` — both facts hold for *literally any* rotation angle, confirming the
symmetry is exact and the whole `O(r)` orbit (not merely a small neighborhood of the
identity) is available to gradient-based training with zero loss consequence.

**Proposition 5 (post-hoc gauge fixing recovers PCA's read-out exactly; NEW 2026-09-25,
correction C1 — this is what the referee's material finding amounts to, and it refutes the
first draft's "no rescue survives" for the linear-decoder case).** *Let `X in R^{N×T}` be
the (row-centred) data, and let `(Z, B)`, `Z in R^{T×r}`, `B in R^{N×r}`, be ANY pair with
`B Z'` equal to the best rank-`r` approximation of `X` (Eckart-Young-Mirsky; this is what
any linear-decoder autoencoder at a global minimum of the unregularised reconstruction loss
returns, at every point of its `GL(r)` orbit), and assume the `r`-th and `(r+1)`-th singular
values of `X` differ and the top-`r` singular values are distinct. Write `B Z' = U_r S_r V_r'`
(SVD) and set `F̂ := √T V_r`, `Λ̂ := U_r S_r/√T`. Then `(F̂, Λ̂)` equals Wei-Zhang's PC
estimator `(F̃, Λ̃)` up to column signs, for every `(Z,B)` in the orbit; consequently
`Q̂ = F̂'F^0/T = Q` and every property of PCA's read-out that Wei-Zhang prove (Prop. 3.2 and
Thm. 3.8 under their assumptions) holds for the gauge-fixed autoencoder read-out.*
*Proof.* Eckart-Young: the best rank-`r` approximation of `X` is `X_r = U_r S_r V_r'`,
where `U_r, S_r, V_r` come from the SVD of `X` itself, so `B Z' = X_r` has right singular
vectors `V_r`, the top-`r` eigenvectors of `X'X`, and `F̂ = √T V_r = F̃` (PC convention:
`F̃ = √T ×` top-`r` eigenvectors of `X'X/(NT)`). Then `Λ̃ = X F̃/T = X V_r/√T = U_r S_r/√T = Λ̂`
because `X V_r = U_r S_r`. The `GL(r)` action changes `(Z,B)` but not `B Z'`, hence not
`(F̂, Λ̂)`. ∎ *Scope, stated exactly:* (i) it is for a **linear decoder at the global
optimum**; for the tanh-branch decoder of Experiments 2-3 the fitted map is not a rank-`r`
product and the argument does not apply verbatim — see the "projection fix" below and the
Experiment 4 results in §7.4; (ii) it presupposes the autoencoder *reaches* the best rank-`r`
fit, which Experiment 2 shows at `N = 200, 500` and not (fully) at `N = 1500`; (iii) it uses
a rule (SVD of the fitted product) that is added *after* training — that is the point: the
note's original question asked for a rescue "inside" training, and the truthful answer is
that none is needed for identification of the read-out, only a normalisation applied ex post;
(iv) the AE has bias terms, so it corresponds to PCA on row-centred data, and Wei-Zhang's PC
estimator is uncentred; for the mean-zero DGP here the difference is small (Exp 4: the
gauge-fixed read-outs of centred fits are within relative Frobenius distance `3e-4-1.8e-3` of
the uncentred PCA loadings at N=200, 500); (v) this is closely
related to, but not the same statement as, what Kunin et al. prove for the L2-regularised linear
AE (principal directions as left singular vectors of the decoder; §2 prior-art note): theirs is
about the regularised loss's critical set, this one is an Eckart-Young consequence for the
unregularised optimum.
**[REFEREE-2 2026-09-25, R2-2, R2-1] Two further scope points, added to (i)-(v); the statement and
proof above are unchanged.** (vi) *Exact only at the exact optimum, and not robust in general
away from it.* The identity needs `B Z'` to equal `X_r`. If the fitted rank-`r` product is only
close to `X_r`, the read-out depends on how far the fitted subspace is from PCA's, and where
PCA's own contamination is tiny even a small subspace error can dominate it. In an adversarial
family of non-optimal fits (§7.5b: the second singular pair of `X_r` rotated toward the third by
`φ`), random-sign loadings at `N = 800` gave gauge-fixed contamination `0.0283` vs PCA's `0.0103`
(`2.6x`) at `φ = 0.1`, an MSE excess of only `1.8%` of the noise variance, and `17x` at
`φ = 0.8`; at `N = 300` the same rotations give `1.1x` (`φ = 0.1`) and `1.5x` (`φ = 0.2`); with
the positive-loading design of Experiments 1-4 the ratio stays within `0.96-1.00` up to
`φ = 0.2` at both `N` (`1.10` and `1.63` at `φ = 0.4` and `0.8` for `N = 800`). So "exact at the
optimum" does not mean "insensitive to training error": the Experiment 2 AEs of §7.4(A) happened
to be benign (relative Frobenius distance of their fixed read-out to PCA's `<= 0.015`, and PCA's
own contamination there is `0.09-0.21`), which is a property of that design, not a guarantee.
(vii) *Centred versus uncentred.* The proof gives equality with the PC estimator computed on the
**row-centred** `X` (the AE's biases absorb row means). Wei-Zhang's estimator, and hence their
Proposition 3.2 and Theorem 3.8, are for the uncentred `X`. "Every property Wei-Zhang prove holds
for the gauge-fixed read-out" is therefore **not proved** for the centred read-out; only the
numerical closeness in (iv) supports it for this mean-zero DGP. Separately, (viii) the words
"Proven (new)" attached to this proposition in §9 mean new to this note: the proof is
Eckart-Young plus an SVD, and the decoder-SVD analogue is prior art (Plaut 2018; §2).
*Fresh-code check* (`p22_exp4_referee_round.py algebra`, `results/p22_exp4_algebra.json`,
`posthoc_fix_exactness`): PCA's own rank-2 fit on a row-centred `N=500, T=1000` dataset was
put through 25 random `GL(2)` reparametrisations (condition numbers 1.2 to 39); the SVD of
the reparametrised product returned PCA's loadings to a maximum relative error `1.4e-15`, and
the *projection fix* (defined next) to `3.9e-15`.

**Projection fix (decoder-free variant used on the nonlinear-decoder AEs).** From the data
and the encoder's bottleneck span only (no decoder, no ground truth, no ex-post alignment
to the true factors): whiten the bottleneck, `Z_w`; take OLS loadings `L = X Z_w/T`; rotate
by the eigenvectors of `L'L` (decreasing order). If `span(Z_w) = span(F̃)` this equals PCA's
`(F̃, Λ̃)` exactly (same argument: `Z_w = F̃ O` for an orthogonal `O`, so `L = Λ̃ O` and the
rotation undoes `O`); if the spans differ the difference is a pure *subspace* error, which is
gauge-free — so comparing the fixed read-out with PCA's separates "gauge" from "the AE did not
find PCA's subspace", something Experiments 2-3 as first written could not do.

**What this means for the rescue attempt.** Whitening *is* the right first step — it
correctly excludes Corollary 1's specific shear construction (`R'R≠I` there) — but it
is not the *only* step PCA's estimator takes. PCA's normalization is `F̃'F̃/T=I_r`
**and** `Λ̃'Λ̃` diagonal (Section 2.3, quoted in §1.1) — the second condition, which an
eigendecomposition delivers "for free" as an intrinsic property of diagonalizing a
symmetric matrix with distinct eigenvalues, is precisely what breaks the residual
`O(r)` ambiguity down to a discrete set (sign flips per coordinate, generically). A
whitening-*penalized* (or even hard-constrained) gradient-based autoencoder fit has no
analogous force pinning it to a diagonal-covariance-of-loadings representative — Lemma
2's zero-gradient argument applies recursively to this smaller residual group exactly as
it did to the original `GL(r)\O(r)` directions (as a statement about the loss's gradient
field only; see the C5 scope note in §5). **[Sentence replaced 2026-09-25, corrections C7,
C10, C11.** The first draft continued: "Experiment 3's `δ=0` column is the direct empirical
confirmation that this recursion is not merely a theoretical nicety: the realized rotation
angle is evidently seed-dependent and large enough (`arcsin(0.52..0.84) ≈ 31°-57°`, back-
solving the contamination formula's `sinθ`-type dependence ...) to badly mix both factors,
at every tested `δ`." Three things in that were wrong or too strong. (i) *Arithmetic (C7):*
the contamination statistic is `median|sinθ·λ_1|` and the median strong loading is `1.496`
(measured), so `sinθ = 0.52/1.496 .. 0.84/1.496 = 0.347 .. 0.561`, i.e. `θ = 20.3° .. 34.1°`,
not `31°-57°` [REFEREE-2 2026-09-25, R2-4e: those inputs were rounded and cover only the `δ = 0`
column; unrounded, and over all four `δ`, the range is `20.5°-35.1°`, see C7 and §7.5a]. (ii) *Interpretation (C10):* Exp 3's AEs did not reach the rank-2 fit (MSE
`0.379-0.389` against a rank-1 floor of `0.363`; bottleneck-span principal-angle cosines
`0.85-0.93`), so "a pure rotation of PCA's axes" is not what was fitted and the back-solve is
illustrative at best; what Experiment 4 does show for these 12 runs is that a gauge fix
reduces the contamination from `0.52-0.86` to `0.11-0.17`, i.e. most of it was within-span
mixing, consistent with (not a test of) Lemma 4'. (iii) *"Seed-dependent" (C11):* in Exp 3 the
polar rotation angle relative to PCA's axes is set by the seed, not by `δ` (`-151°, -48°, 63°`
for seeds 0, 1, 2, within `±3°` across all four `δ`), which is consistent with an
initialisation-determined point on the orbit; in Exp 2 the mixing is a stable symmetric
pattern (§7.4), not a random draw.**

**Revised, corrected open question (replacing the original Conjecture 5) — SUPERSEDED IN
PART 2026-09-25 (correction C1).** *First-draft text:* the original question — "does whitening
plus a small nonlinear decoder correction retain approximate triangularity below some
`δ_N=o(N^{-ζ})` threshold" — presupposed a rescue that does not exist even at `δ=0`, so it was
replaced by: "does adding an EXPLICIT diagonalization-forcing mechanism — e.g. a penalty on
the off-diagonal entries of `(1/N)Σ_ib_ib_i'`, or initializing the encoder at PCA's own
eigenvectors and fine-tuning — restore near-sparsity preservation, and if so, up to how much
genuine decoder nonlinearity?", declared "not attempted".
*Status now.* For a **linear decoder** that question is **answered, and trivially**, by
Proposition 5: the diagonalising normalisation does not have to be forced inside training; the
SVD of the fitted product applied ex post gives PCA's read-out exactly, at any point of the
`GL(r)` orbit. (Whether an *in-training* diagonalisation penalty is a useful design is a
separate, untested engineering question, and Kunin et al. 2019 study the L2 analogue for
linear AEs.) For the tanh-branch decoders of Experiment 2 the decoder-free projection fix
gives PCA-like read-outs empirically (§7.4). **What remains genuinely open** (not attempted):
(a) genuinely *nonlinear* DGPs, where the "loading matrix" is not a fixed matrix, so the
right ex-post read-out is itself undefined; (b) conditional autoencoders in which the loading
is a network of time-varying characteristics (GKX-type), where an SVD-of-the-fitted-product
fix has no obvious analogue and where the training loss may be penalised (Theorem 1 scope,
C5); (c) whether the gauge-fixed read-out keeps Wei-Zhang's near-triangularity when the
autoencoder's subspace is only approximately PCA's (Exp 2 at N=1500: cosine 0.96-0.998; Exp 3:
0.85-0.93, with gauge-fixed contamination still 0.11-0.17) **[REFEREE-2 2026-09-25, R2-2: item (c)
is the fragility point; §7.5b gives only a partial, adversarial-family answer (`N = 300, 800`, 5
seeds, not a trained AE at scale): the fixed read-out can degrade sharply where PCA's own
contamination is small, so (c) stays open and matters]**; (d) the same questions under a
design that satisfies Wei-Zhang's Assumptions 3(viii), 5, 7, 8 (C6).

---

## 7. Numerical validation

All code in `research/problem22_nonlinear_factor_sparsity/`. DGP throughout: `r=2`,
`α1=0.9` (strong), `α2=0.6` (weak, gap `ζ=0.3`), loadings `Uniform[1,2]` in magnitude on
random (possibly overlapping) supports of size `N^{α1}, N^{α2}`, factors `F0_t ~iid
N(0,I_2)`, idiosyncratic noise `σ_e=0.4`. RAM-conscious throughout (this machine has
~7.3GB RAM, frequently <1.5GB free): all networks are single-hidden-layer, width ≤32,
trained one process at a time, no run exceeded a few hundred MB.

### 7.1 Experiment 1 — PCA baseline replication (`p22_exp1_pca_baseline.py`, `results/p22_exp1_pca_baseline.json`)

`N ∈ {200,500,1000,2000,4000}`, `T=2000`, 8 seeds per `N`. Confirms the qualitative shape
of Proposition 3.2 before trusting anything downstream:

| N | median &#124;Q21&#124; | median &#124;Q12&#124; | median &#124;λ̃_i2&#124; on strong-only stocks |
|---|---|---|---|
| 200 | 0.142 | 0.150 | 0.218 |
| 500 | 0.092 | 0.091 | 0.139 |
| 1000 | 0.069 | 0.076 | 0.105 |
| 2000 | 0.050 | 0.061 | 0.076 |
| 4000 | 0.039 | 0.032 | 0.058 |

Fitted decay exponent of `|Q21|` vs. `N` (log-log OLS across the grid): **-0.434**
(theory's own `≍_p` rate is `N^{α2-α1}=N^{-0.3}`; getting a somewhat faster empirical
decay at these finite, modest `N` is consistent with `≍_p` being a two-sided
order-of-magnitude statement, not an exact finite-sample exponent match, and with
additional `T^{-1/2}`-type terms still present at `T=2000` — this is a qualitative,
order-of-magnitude replication, not a precision test of the asymptotic constant). `Q12`
does not show a required lower bound (the theorem only bounds it `O_p(1)` from above) and
happens to also shrink somewhat in this configuration — uninformative either way, and not
treated as evidence for or against anything. The direct sparsity-preservation diagnostic
(`λ̃_i2` on strong-only stocks) shrinks monotonically and comparably (fitted exponent
-0.440). **Baseline replicates; downstream comparisons are trusted.**

> **Scope note added 2026-09-25 (C6).** This is a finite-sample illustration, not a test of
> Wei-Zhang's theorem in its stated regime: the DGP has `Σ_F = I`, `Σ*_Λ → (7/3) I`, so
> Assumption 3(viii) fails in the limit (the finite-`N` normalised Gram matrix has eigenvalue
> gaps 1.44 → 0.66 over the grid, from random support overlap); Assumptions 5, 7 and 8 are
> not small on the grid (`N^{1-α2}/√T = 0.19 → 0.62`, increasing with `N`; `√T N^{α1-2α2} =
> 9.1 → 3.7`). Re-running with a design that satisfies 3(viii) (weak loadings x1.6) gives
> the same qualitative decay with a steeper fitted exponent (`-0.512` vs `-0.434`; §7.4).
> The re-run of the equal design reproduced this section's table bit-for-bit.
>
> **[REFEREE-2 2026-09-25, R2-3] The level of this table, and of PCA's contamination benchmark
> used in §7.2 (`0.213 / 0.12 / 0.088`), is specific to the positive-loading design.** The DGP
> draws every nonzero loading positive (`Uniform[1,2]`) on randomly overlapping supports, so the
> two loading columns are positively correlated (median absolute sample correlation `0.26 -> 0.12`
> over this `N` grid, fitted exponent about `-0.26`, consistent with the `2.25 N^{-1/4}` overlap
> term quoted in the F5 row above). With independent random signs (same sizes, `T = 2000`, 24 seeds per `N`, fresh
> code and seeds; §7.5d) the `abs(Q_21)` medians are `4.2x-9.6x` smaller and the contamination
> medians `4.3x-9.1x` smaller. So the `-0.43` vs `-0.3` comparison above is confounded by the
> overlap term, whose separate decay rate this note has not isolated; and the fitted exponent for
> random-sign loadings is unresolved here (`-0.69 / -0.65`, 95% bootstrap intervals
> `[-0.88, -0.47]` / `[-0.73, -0.44]`; the second referee, with 8 seeds, reported `-0.46`,
> unchanged; I did not reproduce that, nor contradict it). Nothing in the gauge argument or in
> Proposition 5 depends on the loading design; the level of the PCA benchmark does.

### 7.2 Experiment 2 — the central test: unconstrained AE gauge/contamination (`p22_exp2_ae_gauge.py`, `results/p22_exp2_ae_gauge.json`)

> [REFEREE-2 2026-09-25, R2-4c] "The central test" is the first-draft heading, kept as history.
> Experiment 2 measures the *raw* decoder read-out `b_i`, which is gauge-dependent (Theorem 1);
> after the gauge fix (§7.4A) the same AEs give PCA's contamination. It is a raw-read-out
> experiment, not evidence that autoencoders lose the sparse structure.

`N ∈ {200,500,1500}`, `T=1500`, 5 seeds per `N`, paired against PCA on the IDENTICAL
simulated dataset per seed (not independent draws) for a controlled comparison.
Architecture: `Linear(N→32)→Tanh→Linear(32→2)` encoder, per-coordinate-standardized
bottleneck (marginal variance only — cross-correlation deliberately left free, since that
is exactly the gauge direction Corollary 1 exploits), disjoint per-stock decoder
`ϕ_i(z)=a_i+b_i'z+c_i·tanh(d_i'z)` (a lightweight instance of Shen-Xiu's disjoint-decoder
class), trained by Adam for 1500 full-batch epochs, small L2 penalty (`1e-4`) on the
nonlinear-branch parameters only.

| N | PCA mse (mean) | PCA contam median (across seeds) | AE mse (mean) | AE contam median (across seeds) | AE contam range (min-max) | AE / PCA contam ratio |
|---|---|---|---|---|---|---|
| 200 | 0.1580 | 0.2132 | 0.1596 | 0.7107 | 0.6641 - 0.7642 | 3.33x |
| 500 | 0.1589 | 0.1198 | 0.1593 | 0.7878 | 0.7396 - 0.8074 | 6.57x |
| 1500 | 0.1595 | 0.0881 | 0.1756 | 0.8161 | 0.7691 - 0.8454 | 9.26x |

**[Paragraph reworded 2026-09-25, corrections C2, C9; the first draft called this "a
dramatic, clean confirmation" and said the ratio "*diverges*" and that "sparsity is ... close
to destroyed".]** What the table shows: PCA's contamination shrinks with `N` as in Experiment
1 (0.213 → 0.120 → 0.088). The *raw* AE read-out contamination stays large across all three
`N` (0.71 → 0.79 → 0.82, five seeds per `N`, ranges above), so the AE/PCA ratio of the two
rises across these three points (3.3x → 6.6x → 9.3x). That rise is PCA's number shrinking
under a roughly constant raw AE number; three values do not establish a divergence. For
context: true weak-factor loadings are `Uniform[1,2]` in magnitude, so a raw contamination of
`~0.7-0.85` on stocks whose true weak loading is exactly zero is comparable in size to genuine
signal. **But this is a statement about the raw, arbitrarily-gauged read-out `b_i`, not about
what the autoencoder has learned:** §7.4 shows that after removing the within-span mixing the
same 15 trained AEs give 0.213 / 0.119 / 0.086, i.e. PCA's read-out, so "sparsity is close to
destroyed" is not supported for the autoencoders' fit — only for their raw decoder columns.

Two things are reported candidly rather than smoothed over:

- **Alignment correlation quality is only moderate, not high** (`|corr|` of each AE
  bottleneck coordinate with its best-matched true factor ranges roughly `0.5-0.9` across
  all 15 seeds×N combinations, e.g. `[0.62, 0.89]` at a representative `N=200` seed,
  `[0.57, 0.87]` at a representative `N=1500` seed — full list in
  `results/p22_exp2_ae_gauge.json`). This is itself informative, not just a nuisance: it
  shows the trained bottleneck is not "cleanly recovering factor 1 and factor 2 but with a
  contaminated readout" — it is a genuinely mixed 2-dimensional representation. [Corrected
  2026-09-25, C11: the first draft called it "scrambled ... exactly the qualitative picture
  Lemma 2 predicts (nothing in the loss favors landing near a clean, PCA-like alignment over
  any other point on the orbit)". The stored correlation matrices show the mixing is a
  *stable symmetric pattern*, not a random point of the orbit: in all 15 runs both coordinates
  load on the strong factor with |corr| 0.73-0.92 and on the weak factor with 0.37-0.70, with
  the sign of (weak/strong) opposite in the two coordinates. That is compatible with Lemma 2
  (which only says the loss is flat along the orbit) but it is initialisation/optimiser
  structure the note has not analysed; it also means "seed-dependent" is the wrong word.]
- **The AE's reconstruction fit is close to but not as tight as PCA's, and gets somewhat
  worse (not better) at larger N**: mean MSE 0.1596 (N=200) → 0.1593 (N=500) → 0.1756
  (N=1500), vs. the noise floor `σ_e²=0.16` and PCA's near-exact tracking of it
  (0.1580-0.1595 throughout). At `N=1500` individual AE seeds reach up to 0.187, i.e.
  roughly 15% above the noise floor — plausibly a fixed-epoch-budget undertraining effect
  at the largest, most expensive `N`, not re-tuned per `N` for compute-budget reasons
  (§8). This is flagged honestly: it means the AE comparison at `N=1500` is not perfectly
  apples-to-apples on fit quality. [Checked 2026-09-25, C2: at `N=1500` the AE bottleneck span
  is within principal-angle cosine `0.962-0.998` of PCA's and the gauge-fixed read-out within
  relative Frobenius distance `0.0075-0.0153` of PCA's; the undertraining costs a percent or
  two in the read-out, not the difference between 0.09 and 0.82. The raw `N=1500` number is
  large for the same gauge reason as at `N=200, 500`.]

### 7.3 Experiment 3 — whitening + nonlinearity-magnitude sweep (`p22_exp3_whitening_sweep.py`, `results/p22_exp3_whitening_sweep.json`)

Fixed `N=500, T=1200`, 3 seeds per `δ ∈ {0, 0.5, 1.0, 2.0}` (`δ` scales the decoder's
nonlinear branch, `ϕ_i(z)=a_i+b_i'z+δ·c_i·tanh(d_i'z)`), explicit whitening penalty
(`λ_wh=80`) added to the loss. This experiment was designed to test the *original*
Conjecture 5 (does small nonlinearity break an otherwise-working whitening-based
rescue); its actual result instead falsified the premise that a rescue was working in
the first place (§6's correction) — reported here in full, not redesigned after the
fact.

| δ | mse (mean) | whitening residual (mean) | nonlinear share of variance (mean) | contam median (across seeds) | contam range |
|---|---|---|---|---|---|
| 0.0 | 0.3794 | 0.0012 | 0.0000 | 0.7803 | 0.5246 - 0.8407 |
| 0.5 | 0.3804 | 0.0012 | 0.0012 | 0.8111 | 0.5319 - 0.8489 |
| 1.0 | 0.3827 | 0.0012 | 0.0282 | 0.7377 | 0.5326 - 0.8611 |
| 2.0 | 0.3885 | 0.0012 | 0.2002 | 0.5457 | 0.5358 - 0.7795 |

Three findings, reported exactly as measured:

- **The whitening penalty holds tightly and uniformly** (residual `0.0012` at every
  `δ`, essentially unchanged) — the constraint mechanism itself works as intended.
  [Clarified 2026-09-25, C10: `0.0012` is identical to four digits in all 12 runs because it
  is the `ddof=1` floor `sqrt(2)/T = 0.00118` of the standardiser (`diag = (T-1)/T`); it says
  the cross-correlation of the two coordinates is below that floor (`|zz_corr| < 5e-4` in all
  12 runs, Exp 4), not that the penalty "held to 0.0012".]
- **Contamination is large (`0.52-0.86`) and roughly flat across the entire `δ` sweep,
  including exactly `δ=0`** (pure linear decoder). [Reworded 2026-09-25, C10; the first draft
  called this "the direct empirical confirmation of Lemma 4'".] This is consistent with
  Lemma 4': whitening alone, independent of decoder nonlinearity, does not give a raw read-out
  like PCA's `~0.12-0.18` contamination at comparable `N` (Exp. 1-2). It is not a clean test of
  it, because these AEs did not reach the rank-2 optimum: mean MSE `0.379-0.389` against a
  strong-factor-only (rank-1) floor of `0.363`, every one of the 12 runs above its own
  dataset's floor, bottleneck-span principal-angle cosines `0.85-0.93`. After the gauge fix of
  §6 the same 12 read-outs have contamination `0.11-0.17` (PCA on the same datasets:
  `0.13-0.19`), so the raw `0.52-0.86` is dominated by within-span mixing (the read-out with
  the mixing removed is PCA-sized), even though these AEs also capture little of the weak
  factor's own signal (§7.4). **[REFEREE-2 2026-09-25, R2-4d]** The clause "even though these AEs
  also capture little of the weak factor's own signal (§7.4)" is withdrawn: §7.4 contains no
  such measurement. What is measured: these AEs did not reach the rank-2 fit (MSE `0.379-0.389`,
  above the rank-1 floor `0.363` in all 12 runs), while their bottleneck spans are at
  principal-angle cosines `0.908-0.934` (first) and `0.855-0.898` (second) from PCA's
  (`results/p22_exp5_angles.json`). How much of the weak factor's own signal they captured was
  not measured, and a second cosine of `0.86-0.90` sits uneasily with "little". The nonlinear-share diagnostic confirms `δ` is doing what it should
  (`0.000→0.001→0.028→0.200` realized nonlinear variance share as `δ` increases from 0
  to 2) — so the flatness of contamination across this range is a real finding about
  the *linear* (whitening-residual) part of the problem dominating throughout, not an
  artifact of `δ` failing to move anything.
- **Fit quality here is noticeably looser than in Experiments 1-2** (mean MSE
  `0.379-0.389` vs. the noise floor `σ_e²=0.16`, more than double) — the large soft
  whitening penalty (`λ_wh=80`) evidently trades off against reconstruction accuracy
  within this experiment's fixed epoch budget (1200, not re-tuned per configuration).
  This is flagged honestly as a real limitation of this specific run: it means Exp. 3's
  absolute numbers are less trustworthy in isolation than Exp. 1-2's. [Corrected 2026-09-25,
  C10: "looser" understates it — the MSE is at or above the rank-1 floor in every run (see
  above), i.e. these networks never fitted the weak factor. The first draft went on: "It does
  **not** undermine the qualitative finding that `δ=0` already fails to approach PCA's
  contamination level". That finding is true only of the raw read-out.] What can be said:
  (i) the comparison *within* Exp. 3 (across `δ`) is internally fair (fit quality is stable
  across `δ`, `0.379-0.389`); (ii) Lemma 4' independently and rigorously proves the exact
  `O(r)` symmetry outside of any specific training run; (iii) Exp. 3 is therefore
  consistent with, but not a test of, Lemma 4' at the exactly-linear whitened optimum, which
  no experiment in this note reached.

### 7.4 Experiment 4 — gauge-fixing the trained autoencoders; DGP-versus-assumptions checks (added 2026-09-25, referee round) (`p22_exp4_referee_round.py`; `results/p22_exp4_{algebra,A,B,D}.json`; logs `exp4_*_run.log`)

Run with the system Python (torch 2.13.0+cu130, NumPy 2.4.2; the project venv's torch fails
under its NumPy 2.5.2), one process at a time, single-threaded, BelowNormal priority. The
AEs and datasets are exactly Experiment 2's and Experiment 3's (imported, same seeds); what
is new is the read-out. **Projection fix** (§6): whiten the encoder's bottleneck, take OLS
loadings of `X` on it, rotate so the loading columns are orthogonal and ordered by norm; it
uses only `X` and the bottleneck span, no decoder and no ground truth (the true supports are
used only to score contamination, as in Exp 1-3). For the linear-decoder variant the
*product fix* (SVD of the fitted `N×T` product) is also reported.

**(A) Exp 2's AEs (tanh-branch decoder), 5 seeds per N, raw vs gauge-fixed.** The raw column
reproduces the Exp 2 table bit-for-bit (max difference over all 15 runs: `0` in MSE, raw
contamination and PCA contamination).

| N | AE mse (mean) | raw contam median [range] | **gauge-fixed contam median [range]** | PCA contam median [range] | fixed-vs-PCA rel. Frobenius dist | min principal-angle cosine | `abs(corr)` of the 2 standardised coordinates |
|---|---|---|---|---|---|---|---|
| 200 | 0.1596 | 0.7107 [0.6641-0.7642] | **0.2130 [0.1897-0.2529]** | 0.2132 [0.1900-0.2536] | 0.0004-0.0013 | 0.9982 | 0.39-0.43 |
| 500 | 0.1593 | 0.7878 [0.7396-0.8074] | **0.1193 [0.1068-0.1756]** | 0.1198 [0.1068-0.1756] | 0.0003-0.0018 | 0.9992 | 0.34-0.46 |
| 1500 | 0.1756 | 0.8161 [0.7691-0.8454] | **0.0861 [0.0818-0.0978]** | 0.0881 [0.0842-0.1002] | 0.0075-0.0153 | 0.9621 | 0.37-0.51 |

Reading: **the autoencoders found PCA's subspace and PCA's read-out; the raw decoder columns
were merely an arbitrary (here systematically symmetric) basis of it.** The whole of the raw
`0.71-0.82` is gauge. As a consistency check of Theorem 1's algebra on the trained nets, the
observed mixing matrix `M` (correlations of the two standardised coordinates with the true
factors, stored in the Exp 2 JSON) predicts the raw contamination via `Λ_z = Λ_0 M^{-1}`
to within a factor `0.91-1.15` in all 15 runs (uses ex-post truth; a check, not a prediction).

**(A-lin) Same AE with the nonlinear branch switched off (`c ≡ 0`: exactly linear decoder),
3 seeds at each of N = 200 and 500.**

| N | AE mse | raw contam median [range] | fixed (projection) | fixed (product SVD) | PCA | product-fix rel. dist to PCA |
|---|---|---|---|---|---|---|
| 200 | 0.1589 | 0.7607 [0.7126-0.8152] | 0.2132 | 0.2083 | 0.2132 | 0.0140-0.0276 |
| 500 | 0.1596 | 0.7966 [0.7759-0.8206] | 0.1175 | 0.1193 | 0.1182 | 0.0009-0.0100 |

The product fix is not exact to `1e-15` here because Adam has not converged exactly to the
best rank-2 fit (`0.1589` vs PCA's `0.1580` at N=200); Proposition 5 is exact only at the
optimum, and the residual `1-3%` is the training gap.

**(B) Exp 3's whitened AEs (`N=500, T=1200`, 3 seeds per `δ`).**

| δ | AE mse | rank-1 floor (mean) | raw contam median [range] | **gauge-fixed median [range]** | PCA median [range] | fixed-vs-PCA rel. dist | span cosines (1st / 2nd) |
|---|---|---|---|---|---|---|---|
| 0.0 | 0.3794 | 0.3630 | 0.7803 [0.5246-0.8407] | **0.1240 [0.1146-0.1717]** | 0.1451 [0.1328-0.1888] | 0.073-0.099 | 0.909-0.934 / 0.867-0.898 |
| 0.5 | 0.3804 | 0.3630 | 0.8111 [0.5319-0.8489] | **0.1238 [0.1145-0.1717]** | 0.1451 [0.1328-0.1888] | 0.074-0.099 | 0.909-0.933 / 0.865-0.897 |
| 1.0 | 0.3827 | 0.3630 | 0.7377 [0.5326-0.8611] | **0.1227 [0.1136-0.1713]** | 0.1451 [0.1328-0.1888] | 0.077-0.101 | 0.909-0.931 / 0.860-0.893 |
| 2.0 | 0.3885 | 0.3630 | 0.5457 [0.5358-0.7795] | **0.1214 [0.1108-0.1695]** | 0.1451 [0.1328-0.1888] | 0.084-0.103 | 0.908-0.931 / 0.855-0.884 |

(`rank-1 floor` `= σ_e² + mean λ_2²` of each dataset, the MSE of a perfect strong-factor-only
fit; every one of the 12 AEs is above its own floor.) These AEs did not reach the rank-2
optimum, which limits what Exp 3 can say (C10); the gauge fix nevertheless brings their
read-out from `0.52-0.86` to `0.11-0.17`. The two standardised coordinates are uncorrelated
(`|zz_corr| < 5e-4`), so unlike Exp 2 the residual gauge here is a rotation, as Lemma 4'
describes; the polar rotation angle relative to PCA's axes is `-151°, -48°, 63°` for seeds
0, 1, 2 at `δ=0` and within `±3°` of that at every other `δ`.

**(D) PCA decay under a design that satisfies Assumption 3(viii).** T=2000, 8 seeds per N,
Exp 1's seeds. "Equal": Exp 1's design. "Distinct": weak loadings multiplied by 1.6
(`Σ*_Λ → diag(7/3, 5.97)`).

| N | `abs(Q_21)` median, equal | contam median, equal | `abs(Q_21)` median, distinct | contam median, distinct |
|---|---|---|---|---|
| 200 | 0.142 | 0.218 | 0.335 | 0.505 |
| 500 | 0.092 | 0.139 | 0.199 | 0.297 |
| 1000 | 0.069 | 0.105 | 0.138 | 0.207 |
| 2000 | 0.050 | 0.076 | 0.099 | 0.149 |
| 4000 | 0.039 | 0.058 | 0.072 | 0.109 |
| fitted exponent | -0.434 | -0.440 | -0.512 | -0.511 |

The equal-design columns reproduce §7.1 bit-for-bit. Both designs decay, both faster than the
theoretical `-0.3` (finite-sample, outside Assumptions 5, 7, 8: see below); the design in
which the weak factor is louder (a smaller ratio between the two leading eigenvalues of
`X'X/(NT)`) has larger contamination at every N. So the qualitative
replication of the decay does not depend on the tie in `Σ*_ΛΣ_F`, but the quantitative
exponent does depend on the design.

**(algebra) fresh-code checks** (`results/p22_exp4_algebra.json`, seeds disjoint from Exp 1-3):
Corollary 1's shear: fitted-value difference `1.8e-15`, contamination `= c0·median|λ_1|`
(1.0751 / 1.0491 at N = 500 / 2000), factor covariance `≠ I`. Standardised orbit
(Proposition 1'): `2e-15`, unit variances, contamination `= |s/c|·median λ_1` (0.705 / 1.410
at N=500 for `u = (1, t)`, `t` = 0.5 / 1.0, cross-correlation 0.47 / 0.72). Post-hoc fix exactness: `1.4e-15` (product), `3.9e-15`
(projection) over 25 random `GL(2)` (cond. 1.2-39). `Σ*_{Λ,N}` eigenvalues of the DGP (both
limits 7/3):

| N | 200 | 500 | 1000 | 2000 | 4000 | 1e5 | 1e6 |
|---|---|---|---|---|---|---|---|
| larger eigenvalue | 3.104 | 2.905 | 2.868 | 2.586 | 2.648 | 2.442 | 2.418 |
| smaller eigenvalue | 1.665 | 1.876 | 1.930 | 2.030 | 1.985 | 2.196 | 2.274 |

| T, N | 2000, 200 | 2000, 500 | 2000, 1000 | 2000, 2000 | 2000, 4000 | 1500, 200 | 1500, 500 | 1500, 1500 |
|---|---|---|---|---|---|---|---|---|
| A5: `N^{1-α2}/√T` | 0.19 | 0.27 | 0.35 | 0.47 | 0.62 | 0.21 | 0.31 | 0.48 |
| A7: `N^{3/2-α2}/T` | 0.06 | 0.13 | 0.25 | 0.47 | 0.87 | 0.08 | 0.18 | 0.48 |
| A8: `√T N^{α1-2α2}` | 9.1 | 6.9 | 5.6 | 4.6 | 3.7 | 7.9 | 6.0 | 4.3 |

(A5, A7, A8 are Wei-Zhang's Assumptions 5, 7, 8 and each must tend to 0.) Median `|λ_1|` on
strong-only stocks `= 1.498, 1.489, 1.503` at N = 200, 500, 1500.

**What Experiment 4 does not establish.** One DGP, one `(α1, α2, σ_e)`, `r=2` known and used
in the fix; the decoder's nonlinear branch in Exp 2 is small (L2-penalised; its variance
share was not measured here), so the projection fix reads the linear part of an
almost-linear decoder — this says nothing quantitative about deep nonlinear autoencoders or
nonlinear DGPs; 5 seeds per N (3 in Exp 3 and A-lin); the AEs are the note's hand-built
one-hidden-layer networks; no third party has re-implemented them. **[REFEREE-2 2026-09-25, R2
update]** The last clause is superseded: the second referee independently re-implemented a
tanh-branch AE for 6 of these runs (see the update in the not-checked list above); no third
party has replayed Experiments 2-3 bit-for-bit or re-implemented the whitened Exp 3 AE.

### 7.5 Experiment 5 — second-referee recomputations (added 2026-09-25, round 2) (`p22_exp5_referee2_checks.py`; `results/p22_exp5_{angles,plaut,sweep,decay,decay24,boot}.json`; logs `exp5_*_run.log`)

[REFEREE-2 2026-09-25] Fresh numpy/scipy code with its own DGP simulator (it does not import
`p22_common`'s), seeds disjoint from Experiments 1-4, single-threaded, one process at a time.
"Positive" = the Exp 1-4 design (all nonzero loadings `Uniform[1,2]`); "random-sign" = the same
magnitudes with an independent random sign per nonzero loading. Everything below is emitted by
that script into the JSON files named.

**(a) Back-solved rotation angles from the stored, unrounded raw contamination** (stage
`angles`): raw contamination `0.5246-0.8407` (`δ = 0`) and `0.5246-0.8611` (all four `δ`), 12
runs; `median λ_1 = 1.4965`; `arcsin(raw/1.4965)` = `20.5°-34.2°` (`δ = 0`) and `20.5°-35.1°`
(all `δ`); with the `N = 500` median `1.4886`, `20.6°-35.3°`. Bottleneck-span principal-angle
cosines over the 12 runs: first `0.908-0.934`, second `0.855-0.898`. (The C7 figures `20.3°-34.1°`
used rounded `0.52 / 0.84`.)

**(b) Robustness of the product-SVD fix away from the exact optimum** (stage `sweep`; not a
trained AE). Fit `X_2 = U S V'` (SVD of the row-centred data, `T = 800`), then replace its second
singular pair `(u_2, v_2)` by `(cosφ u_2 + sinφ u_3, cosφ v_2 + sinφ v_3)`, keeping `(s_1, s_2)`;
this is a rank-2 fit that is not the best one. Read out with the product-SVD fix (SVD of the
fitted product; loadings `U_r S_r/√T`) and score the weak-column contamination on strong-only
stocks as in Exp 1-4. 5 seeds per cell, seeds 100-104. Entries: median over seeds of
(gauge-fixed contamination) / (PCA contamination on the same data).

| loadings | N | PCA contam (median) | φ = 0.05 | 0.1 | 0.2 | 0.4 | 0.8 |
|---|---|---|---|---|---|---|---|
| random-sign | 300 | 0.0516 | 1.03 | 1.10 | 1.51 | 2.59 | 4.52 |
| random-sign | 800 | 0.0103 | 1.57 | 2.60 | 4.78 | 9.25 | 17.09 |
| positive | 300 | 0.1734 | 1.00 | 1.00 | 0.96 | 1.02 | 1.50 |
| positive | 800 | 0.1223 | 1.00 | 0.99 | 0.96 | 1.10 | 1.63 |

MSE excess over PCA's own fit, as a percentage of the noise variance `σ_e² = 0.16` (median), at
`φ = 0.05 / 0.1 / 0.2 / 0.4 / 0.8`: `N = 800`: `0.5 / 1.8 / 7.2 / 27.7 / 93.9` (random-sign) and
`0.4 / 1.8 / 7.0 / 26.9 / 91.3` (positive); `N = 300`: `0.7 / 2.9 / 11.3 / 43.6 / 147.9` and
`0.8 / 3.0 / 11.9 / 45.5 / 154.5`. For random-sign loadings at `N = 800` the absolute
gauge-fixed contamination is `0.0164 / 0.0283 / 0.0517 / 0.0989 / 0.1873` against PCA's
`0.0103`. Reading: the fix is exact at `φ = 0` and its degradation is governed by how small
PCA's own contamination is; where it is small (random signs, `N = 800`) a `0.1` rad subspace
error costing under 2% of the noise variance in MSE already raises it 2.6-fold. Not established: how
large the subspace error of a *trained* AE is in such a design (the Exp 2 AEs were at PCA's
subspace to cosine `>= 0.96`, but in the positive design).

**(c) Decoder-SVD (Plaut 2018) versus product-SVD under the `GL(2)` gauge** (stage `plaut`).
`N = 500`, `T = 1000`, one dataset per design (seed 1), row-centred. Take the exact best rank-2
factorisation `B_0 Z_0'`, apply 25 random `G in GL(2)` (condition numbers 1.2-40) as
`B = B_0 G^{-1}`, `Z = Z_0 G'` (so `B Z'` is unchanged, max entrywise change `2.4e-14`). Product-SVD
fix: relative distance to PCA's loadings `<= 9.3e-16` in all 25 (positive) and `<= 8.0e-16`
(random-sign). Decoder-SVD read-out (left singular vectors of `B`, scaled by PCA's singular
values `/√T`; my reading of Plaut's rule, since Plaut recovers directions only): median relative
distance `0.337` (positive) / `0.310` (random-sign), max `1.018` / `0.917`; smallest
diagonal cosine with PCA's directions `0.31` / `0.35`; weak-column contamination median `0.296` /
`0.225` (max `0.595` / `0.529`) against PCA's `0.113` / `0.050`. So the decoder-SVD is not
invariant to the gauge of the unregularised optimum; the product-SVD is. This is consistent
with Kunin et al.'s point that regularisation (`GL_k -> O_k`) is what makes decoder-SVD work.

**(d) Loading-design dependence of the PCA level and decay** (stages `decay 24`, `boot`;
`T = 2000`, 24 seeds per `N`, seeds 200-223; `boot` = bootstrap over seeds within `N`, 2000
resamples, for the exponent intervals). Medians:

| | N = 200 | 500 | 1000 | 2000 | 4000 | fitted exponent [95% bootstrap] |
|---|---|---|---|---|---|---|
| positive: `abs(Q_21)` | 0.140 | 0.099 | 0.069 | 0.053 | 0.036 | -0.451 [-0.488, -0.410] |
| positive: contamination | 0.220 | 0.147 | 0.104 | 0.079 | 0.054 | -0.463 [-0.483, -0.406] |
| random-sign: `abs(Q_21)` | 0.0337 | 0.0175 | 0.0073 | 0.0056 | 0.0048 | -0.689 [-0.877, -0.471] |
| random-sign: contamination | 0.0511 | 0.0264 | 0.0114 | 0.0091 | 0.0082 | -0.647 [-0.730, -0.444] |
| ratio positive / random-sign (`abs(Q_21)`; contam.) | 4.2; 4.3 | 5.6; 5.6 | 9.4; 9.1 | 9.6; 8.7 | 7.5; 6.7 | |
| loading-column correlation, positive (median abs.) | 0.260 | 0.211 | 0.172 | 0.149 | 0.119 | -0.258 |
| loading-column correlation, random-sign (median abs.) | 0.055 | 0.027 | 0.020 | 0.015 | 0.011 | |

The positive design reproduces the note's own `-0.434 / -0.440` (8 seeds, Exp 1 seeds) within
its interval. The level difference (`4x-10x`) is reproduced, and it goes with the
loading-column correlation (the support-overlap term) being about `5x-10x` larger in the
positive design; that is *consistent with* the overlap term driving the level but the two
designs differ in other ways too, so it is not isolated. The random-sign exponent is
unresolved: point estimates steeper than the positive design's, intervals wide enough to
include `-0.47`. (An 8-seed run of the same code, `p22_exp5_decay.json`, gave `-0.652 / -0.625` for
random signs and `-0.423 / -0.415` for positive.)

**What §7.5 does not establish.** Nothing about trained AEs beyond what §7.4 reports; nothing
about loadings that are functions of characteristics; the sweep (b) is an adversarial family,
not a model of training error; (c) is one dataset per design; (d) is one `(α1, α2, σ_e)`.

---

## 8. Honest limitations and residue

1. **The DGP is linear; Gu-Kelly-Xiu's own motivating DGP is not.** This note deliberately
   tests the FAVORABLE case for the autoencoder (truth is exactly linear, so the AE class
   is "over-flexible" for the task, if anything) to isolate the estimator-side
   identification problem from any DGP-side nonlinearity. [Reworded 2026-09-25, C9: the
   first draft continued "The impossibility (Theorem 1 / Corollary 1) is a fortiori at least
   as severe once the true `ϕ*_i` is genuinely nonlinear". The a fortiori claim is **unproved
   and untested** (a bigger reparametrisation group of the model does not by itself make a
   gauge-fixed read-out worse, and for a nonlinear DGP the "loading matrix" that the
   contamination statistic reads is not even defined); Shen-Xiu's `µ`-diffeomorphism
   statement (§1.2, from an unlisted slide deck) is the only support, and nobody has checked
   it. The claim is withdrawn as a result and kept as a question.]
2. **The corrected open question (end of §6) is narrowed, not closed** [rewritten
   2026-09-25, C1]: for a linear decoder it is answered by Proposition 5 (the normalisation
   can be applied ex post); what stays open is genuinely nonlinear decoders/DGPs,
   characteristic-dependent (GKX-type) loadings, in-training penalties, gauge-fixed read-outs
   when the autoencoder's subspace is only approximately PCA's, and designs that satisfy
   Wei-Zhang's assumptions (§6 end). None of that was attempted.
3. **Lemma 2's scope is deliberately narrow** (a rigorous statement about the
   loss-function's gradient field, not an extension to Adam's discrete, adaptive-step
   trajectory) — flagged explicitly in §5 rather than silently assumed. The same caveat
   applies to Lemma 4' (§6): it is a fact about the loss surface, not a claim about which
   `O(r)` element any specific optimizer trajectory converges to (Experiment 3's `δ=0`
   column is consistent with, but did not test, this; C10).
4. **Experiment 3's AEs never reached the rank-2 fit** (mean MSE `0.379-0.389`, above the
   strong-factor-only floor of `0.363`, vs. the `σ_e²=0.16` noise floor; likely a
   soft-whitening-penalty / fixed-epoch-budget interaction) [strengthened 2026-09-25, C10; the
   first draft said "looser" and "the qualitative `δ=0` finding is corroborated by Lemma 4's
   independent proof, so this looseness does not change the conclusion"]. Lemma 4' is proved
   independently; Exp 3 does not test it at the optimum.
   4b. **The DGP is outside Wei-Zhang's stated assumptions** (3(viii) in the limit; 5, 7, 8 on
   the grids used) [C6]; the decay replications are finite-sample illustrations.
   4c. **Everything about Gu-Kelly-Xiu's architecture and loss, and the Shen-Xiu identification
   statement, is from memory / an unlisted slide deck and was not verified** (referee-round
   section).
5. **The factor-strength gap `ζ=0.3` and noise level `σ_e=0.4` are one configuration.**
   No claim is made that the exact numbers in §7 are robust across all `(α1,α2,σ_e)`
   configurations; only the qualitative pattern (PCA's contamination shrinks with `N`, the
   plain AE's *raw* read-out does not, and whitening alone does not fix the raw read-out —
   while a post-hoc gauge fix does, §7.4) is the load-bearing empirical claim, and it should
   be read as such.
6. **Per this round's standing instruction, no applied bridge was attempted** — this is
   the pure-math phase only. If this thread is revisited, the natural next step is either
   (a) attacking the narrowed open questions (end of §6), or (b) checking whether real
   conditional-autoencoder asset-pricing implementations (e.g. reproducing a small-scale
   version of Gu-Kelly-Xiu's own empirical procedure) show large instability in their OWN
   raw characteristic-loading readouts on real data (the applied-relevance analogue of
   Experiment 2's raw read-out, which Experiment 4 shows is a gauge effect in the linear DGP)
   — not attempted here. No real data are used anywhere in this note, so the calendar /
   duplicate-row / partial-year / single-observation checks required of real-data sections do
   not apply; they would, before any such step.

---

## 9. What's proven vs. conjectured vs. open — summary table

| Claim | Status |
|---|---|
*(Table revised 2026-09-25 after the referee round; changed rows carry their correction label. Status
words: "proven" = a proof is in this note and was checked by hand and numerically; "known" = also
in the literature; "not proved here" = relies on a proof in another paper that was not re-derived.)*

| Claim | Status |
|---|---|
| Theorem 1 (exact gauge invariance of disjoint-decoder / conditional-AE loss under `GL(r)`) | **Proven**, elementary; **scope: unregularised reconstruction loss, affine bottleneck interface** (C5); for a linear decoder this is **known** (Kunin et al. 2019, C8). Standardised-bottleneck variant: **Proposition 1', proven this round, numerically checked**. [REFEREE-2 2026-09-25, R2-1: for nonlinear decoders it is a one-line composition identity; the second referee re-derived Proposition 1' by hand] |
| Corollary 1 (explicit N-independent non-vanishing contamination construction) | **Proven**, verified to `~2e-15`. It is a point **outside PCA's feasible set**, not a contradiction of Wei-Zhang Prop. 3.2 (C4) |
| "Theorem 3" (why PCA's estimator escapes) | **Demoted (C3): explanatory synthesis, NOT proved here**; the proof is Wei-Zhang's (Prop. 3.1, 3.2, Lemma 3.5, statements re-read, proofs not re-derived). The first draft's "orthonormality forces it" is wrong (Lemma 4') |
| Lemma 2 (zero directional derivative of the loss along the `GL(r)` orbit, at every parameter value) | **Proven**, elementary; a statement about the gradient field only — **not** about optimiser drift (C5) |
| Proposition 5 (post-hoc SVD gauge fix recovers PCA's read-out exactly from any linear-decoder AE at its global optimum) | **Proven (new, C1)**; checked to `1.4e-15`/`3.9e-15` over 25 random `GL(2)`; related to Kunin et al.'s SVD-of-the-decoder statement for L2-regularised LAEs. [REFEREE-2 2026-09-25, R2-1, R2-2: "new" = new to this note; the proof is Eckart-Young plus an SVD (re-derived by the second referee); the decoder-SVD analogue is prior art (Plaut 2018, Kunin et al. 2019); exact at the exact optimum and for the row-centred PC read-out only, with sharp degradation possible away from the optimum where PCA's own contamination is small (§6 scope (vi)-(vii), §7.5b); transfer of Wei-Zhang's theorems to the centred read-out is not proved] |
| Practical claim that trained AEs show large non-shrinking contamination | **Reproduced bit-for-bit for the RAW read-out** (Exp 2, C2). **Not** evidence that AEs lose the sparse structure: after the gauge fix the same AEs match PCA (0.213/0.119/0.086 vs 0.213/0.120/0.088). "Dramatic", "diverges", "close to destroyed" withdrawn (C9). Mixing is a stable symmetric pattern, not seed-random (C11) |
| Empirical: a decoder-free projection fix recovers PCA-like read-out from tanh-branch AEs | **Tested, positive** (Exp 2 AEs, 15/15 runs, rel. dist `<= 0.015`); one linear DGP, `r` known; Exp 3-type AEs (rank-1 fit) still `0.11-0.17` vs PCA `0.13-0.19` but span only 0.85-0.93 |
| Original "Proposition 4" (whitening + linear decoder ⇒ exact PCA reduction) | **WRONG — retracted and corrected in §6.** Conflated subspace-uniqueness (Eckart-Young, true) with factorization-uniqueness (false) — *note that the factorization is recovered by the ex-post SVD of Proposition 5, not by whitening* |
| Lemma 4' (whitening leaves an exact, unbroken residual `O(r)` gauge symmetry) | **Proven**, elementary; the `O(k)` symmetry under L2 regularisation of linear AEs is **known** (Kunin et al., C8), this is its whitening-constraint sibling. Exp 3's `δ=0` column is consistent with it but is not a test at the optimum (C10) |
| Original Conjecture 5 (whitening + small nonlinear decoder ⇒ approximate rescue below a `δ_N=o(N^{-ζ})` threshold) | **Superseded — the presupposed rescue (whitening alone) does not hold even at `δ=0`** |
| Former corrected open question (does explicit diagonalization-forcing restore the property) | **Answered for linear decoders by Proposition 5 (C1)** — ex post, not in training |
| Remaining open (§6 end): nonlinear DGPs; characteristic-dependent (GKX-type) loadings; in-training penalties; approximate-subspace gauge fixes; designs satisfying Wei-Zhang's assumptions | **Open — not attempted** [REFEREE-2 2026-09-25, R2-2: the approximate-subspace item is only partly addressed, by an adversarial family and not a trained AE (§7.5b)] |
| "Impossibility is a fortiori worse for nonlinear DGPs" (§8 item 1, first draft) | **Unproved and untested; withdrawn as a claim (C9)** |
| Decay of `Q_21`/contamination with N for PCA (Exp 1) | **Finite-sample illustration outside Wei-Zhang's stated regime (C6)**: 3(viii) fails in the limit, 5/7/8 not small on the grid; decay also holds for a design satisfying 3(viii) (exponent -0.51 vs -0.43; theory -0.3). [REFEREE-2 2026-09-25, R2-3: the level (and the -0.43 vs -0.3 comparison) is specific to the positive-loading design and confounded by the support-overlap term; random-sign loadings give 4x-10x smaller levels and an unresolved exponent (§7.5d)] |
| Everything about GKX's architecture/loss and the Shen-Xiu identification statement | **Unverified** (memory / orphan slide deck); only bylines checked (Crossref, arXiv API) |
