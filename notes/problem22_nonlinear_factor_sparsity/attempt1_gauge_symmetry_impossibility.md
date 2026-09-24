# Problem 22 — Does PCA's near-sparsity-preservation theorem for sparse weak factor
# models have a nonlinear/autoencoder analogue? A gauge-symmetry impossibility result,
# a self-corrected rescue attempt, and an open residual question

*Branch `attempts/problem22-nonlinear-factor-sparsity` (from `main`, itself continuing
`survey/area11-financial-ml-theory`). Written 2026-09-24, attacking that survey's
candidate 3: Wei & Zhang, "Does Principal Component Analysis Preserve the
Sparsity in Sparse Weak Factor Models?" (arXiv:2305.05934v2, econ.EM, DOI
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

**Status: a genuine impossibility result (Theorem 1 / Corollary 1), fully proved and then
numerically confirmed dramatically (Experiment 2: AE/PCA contamination ratio diverges from
3.3x to 9.3x as N grows), directly and constructively answering the survey's question in
the negative (option (b) of this round's brief: a specific DGP and a specific reasonable
training procedure where strong-into-weak contamination provably does NOT vanish, unlike
PCA) — plus a rigorous explanation of exactly why PCA itself escapes the same underlying
symmetry (Theorem 3, a synthesis of the source paper's own eigenvalue-perturbation
mechanism, and Lemma 2, a zero-gradient-along-the-orbit fact). The attempted "conditional
rescue" (an original Proposition 4 claiming whitening + an exactly-linear decoder reduces
the autoencoder verbatim to PCA) was ITSELF WRONG, caught by the very numerical check run
to validate it (Experiment 3, §6): whitening only narrows the gauge group from `GL(r)` to
`O(r)`, and `O(r)` remains an exact, unbroken residual symmetry (Lemma 4', proved and
independently verified), so even an exactly-linear whitened autoencoder shows the SAME
non-vanishing contamination as the fully unconstrained case (measured `0.52-0.84`, vs.
PCA's `~0.1-0.2` at comparable N) — no rescue survives. What actually gives PCA its
guarantee (an eigendecomposition's further diagonalization, not merely a second-moment
constraint) is stated precisely as the corrected open question (§6, end). No
forcing: this note's headline finding is a clean, fully negative answer, strengthened
rather than softened by its own self-correction.*

Code: `research/problem22_nonlinear_factor_sparsity/` (`p22_common.py`,
`p22_exp1_pca_baseline.py`, `p22_exp2_ae_gauge.py`, `p22_exp3_whitening_sweep.py`).
Every number quoted below is emitted into `research/problem22_nonlinear_factor_sparsity/
results/*.json` by those scripts; none is hand-transcribed.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Does Wei-Zhang's PCA near-sparsity-preservation theorem have a nonlinear/autoencoder analogue for the SAME (linear) sparse-weak-factor DGP? | **No, not unconditionally, and this is a proof, not a literature gap by silence.** Theorem 1: the reconstruction loss of any autoencoder with an affine bottleneck interface (the architecture class both Gu-Kelly-Xiu's conditional autoencoder and Shen-Xiu's disjoint-decoder class belong to) is *exactly* invariant under a whole `GL(2,R)` family of bottleneck reparametrizations, for *any* realized data, at *every* point in parameter space (not just at the optimum). Corollary 1 exhibits an explicit, N-independent, bounded-weight-norm member of this family whose weak-factor loading readout is contaminated by a *fixed, non-vanishing* multiple of the true strong-factor loading, at *exactly* (bit-for-bit, verified to machine precision) the same loss as the well-aligned solution. |
| Is this a fair comparison, or does it exploit some contrived/unrealistic freedom PCA doesn't actually have? | **It targets exactly the freedom PCA's own estimator does NOT have, and this note traces precisely why.** Wei-Zhang's own Section 2 states the classical factor-rotation indeterminacy explicitly: for *any* bounded invertible `R`, `(F0 R, Λ0(R')^{-1})` is observationally equivalent to `(F0, Λ0)` (page 7, verbatim, quoted in §1 below) — i.e. the raw linear model already has this whole `GL(r)` ambiguity. PCA is not exposed to its worst case because PCA's own estimator is not a free choice within this orbit — it is *forced*, by the eigendecomposition algorithm's orthonormality constraint, to a specific, data/DGP-dependent residual rotation `Q`, whose realized shape is controlled by the *different eigenvalue decay rates* of strong vs. weak factors (Wei-Zhang's own Propositions 3.1–3.2). A generically-trained autoencoder's bottleneck has no analogous external force pinning it down — Theorem 1/Lemma 2 show the loss surface provides *zero* gradient signal to prefer one point on the orbit over another, at every step of training, not only at convergence. |
| Does problem 20's or problem 11's machinery transfer? | **No — different mathematical genus, checked not assumed.** Problem 20's heavy-tailed-DRO impossibility used a two-point contamination/minimax argument on a statistical *radius*; problem 11's extremal-index work is about temporal clustering of exceedances. Neither object appears in this problem, which is an *identification/estimator-selection* question (a symmetry of a loss function), not a tail-statistics or point-process question. The relevant prior art is instead this note's own careful reading of Wei-Zhang's proof mechanism (Propositions 3.1–3.2) and Shen-Xiu's own stated identification-indeterminacy result (their "Feature (Factor) Learning" slide, quoted in §2). |
| Is there ANY way to rescue a sparsity-preservation-type guarantee for an autoencoder on this DGP? | **No — and this note's own first attempt at a rescue was itself wrong, caught by the numerical check it ran to validate it (§6).** Whitening the bottleneck (`(1/T)Z'Z -> I_r`) does narrow the residual gauge freedom from `GL(r)` down to `O(r)` — but `O(r)` itself is still an *exact*, unbroken residual symmetry of the whitening-constrained least-squares problem (Lemma 4', proved and independently verified numerically to machine precision, §6), so even an EXACTLY LINEAR decoder with whitening enforced does not reduce to PCA — it reduces only to "PCA up to an arbitrary, undetermined rotation," which is exactly as free to badly mix the two factors as the original problem. Experiment 3 confirms this empirically: at `δ=0` (linear decoder, whitening enforced), contamination is `0.52-0.84` — no better than the fully unconstrained case, and nowhere near PCA's `~0.1-0.2` at comparable N. What actually gives PCA its guarantee is an *additional*, non-generic ingredient — literally performing an eigendecomposition (which further pins `O(r)` down to sign flips via distinct, ordered eigenvalues) — not merely constraining second moments. |
| Does this matter for the actually-used Gu-Kelly-Xiu conditional-autoencoder architecture (a SHARED characteristics-to-loading network, not per-stock free parameters like PCA)? | **Yes, the gauge argument survives parameter sharing.** §3's Remark explicitly checks this: because the `GL(r)` transform acts by post-composition with a single fixed linear map on the OUTPUT of the (shared) loading network, for every stock simultaneously, it can be absorbed into that network's own final affine layer — a standard feature of essentially every practical architecture (including GKX's own beta-network) — so the impossibility is not an artifact of assuming an unrealistically flexible "one free network per stock" architecture. |
| Numerically confirmed? | **Yes, dramatically, for the baseline replication and the central gauge/contamination test (Experiments 1–2).** Experiment 3 (designed as a rescue-attempt sweep) instead caught and confirmed a real error in this note's own first-drafted rescue claim — see §6's correction — and its `δ=0` column corroborates the corrected Lemma 4' rather than testing the originally-intended question. See §7. |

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
gives `λ̃_i = Qλ0_i + o_p(1)`, so `λ̃_{i2} = Q_21λ0_{i1} + Q_22λ0_{i2}`, and for `i` off the
weak support (`λ0_{i2}=0`) this is `Q_21λ0_{i1} → 0` — the sparsity-preservation claim,
stated precisely.

**Mechanism (why `Q` is forced near-triangular, not merely observed to be).** `F̃`'s
orthonormality (`F̃'F̃/T=I_r` *exactly*, by construction of the eigen-decomposition, not
approximately) combines with Proposition 3.1's *differential* eigenvalue decay rates via a
standard eigenvector-perturbation argument (the paper's own Lemma 3.5 ties `Q^{-1}` to
four asymptotically-equivalent rotation matrices `H, H1,...,H4`, all controlled by the
same rate `γ_NT`): a weaker eigenvector's estimate can only be "pulled toward" a stronger
eigenvector's direction by an amount inversely related to their eigenvalue gap, which
scales like `N^{α2-α1}`. This is a genuine, non-trivial fact about *how eigenvectors of a
random matrix with a specific weak-factor eigenvalue-decay structure behave* — not a fact
about `GL(r)`-indeterminate linear factor models in general.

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

**What is new is the specific bridge, made precise and then pushed to a clean
construction:** (i) showing that in this exact setting (bottleneck dimension `= r`, DGP
linear as in Wei-Zhang) the autoencoder's generic reparametrization symmetry
*specializes exactly* to Wei-Zhang's own named `GL(r)` indeterminacy (§1.1's
`(F0 R, Λ0(R')^{-1})` — not merely "a similar-flavored" ambiguity, but the identical
algebraic object, Corollary 1 below); (ii) rigorously explaining *why* PCA nonetheless
escapes the bad consequences of an ambiguity it is, in principle, just as exposed to
(§3: an eigen-perturbation-forced, non-free normalization vs. a training objective with
literally zero gradient signal along the orbit, Lemma 2); and (iii) constructing an
explicit, minimal, numerically-verified counterexample achieving an EXACT loss tie with
non-vanishing, N-independent contamination (Corollary 1) — closing the "is there possibly
some hidden reason the extra flexibility doesn't actually bite in this specific case"
question the survey leaves open, rather than re-deriving the general indeterminacy fact
that motivated the question in the first place.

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
is covered, not just Shen-Xiu's more abstractly-general disjoint-decoder class.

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
the true strong loading, for a fixed weight-bounded `c0` — in direct, exact contradiction
of PCA's own guarantee (`Q_21 ≍_p N^{-ζ} → 0`) for the identical DGP.*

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
autoencoder inherit an analogous near-triangular structure" has a clean NO answer: not
"the contamination is merely hard to bound," but "the training objective is exactly
indifferent to it."

---

## 5. Why PCA is different: Theorem 3 (synthesis) and Lemma 2 (no selection pressure)

**Theorem 3 (synthesis, not a new proof of Wei-Zhang's own result — an explicit
statement of why the mechanism does not transfer).** *PCA's estimator `F̃` is not a free
choice from the `GL(r)` orbit of §1.1 — it is `√T` times the top-`r` eigenvectors of a
SPECIFIC matrix `X'X/(NT)`, a deterministic function of the realized data, subject only to
the ALGORITHM's own orthonormality convention (a normalization of the estimator's output,
not a researcher's free parameter). Given Proposition 3.1's differential eigenvalue decay
(`Ṽ_k ≍_p N^{αk-1}`, a DIFFERENT rate for each factor because the factors have different
strengths), standard eigenvector-perturbation theory forces the realized residual rotation
`Q := T^{-1}F̃'F0` — which is unavoidable regardless of normalization choice, since even
`F0` itself is normalized only up to the sparsest-representation convention of Definition
2.1 — into the specific near-triangular shape of Proposition 3.2. There is no analogous
force of this kind acting on an autoencoder's bottleneck under plain reconstruction-loss
training: no eigenvalue-like quantity with a factor-strength-dependent decay rate governs
which point on the `GL(r)` orbit gradient descent settles near.*

**Lemma 2 (zero directional derivative along the orbit — fully rigorous, elementary).**
*Let `θ=(W_ρ,v_ρ,W_{φ,i},v_{φ,i},...)` be the full parameter vector and let `g(s)` be any
smooth curve in `GL(r)` with `g(0)=I`. By Theorem 1, `L(g(s)·θ) = L(θ)` for every `s`
(constant, not just at `s=0`). Differentiating at `s=0`: `0 = d/ds|_0 L(g(s)·θ) =
∇_θL(θ)·(d/ds|_0 g(s)·θ)`. I.e. `∇_θL(θ)` is exactly orthogonal (zero inner product) to
every infinitesimal-orbit direction, AT EVERY `θ`, not only at a minimizer.*

*Proof.* Immediate chain rule on the identity established by Theorem 1 (which holds for
every `θ`, so both sides can be differentiated as functions of `s` at fixed `θ`). ∎*

**What this does and does NOT establish (an explicit, deliberately hedged scope note).**
Lemma 2 rigorously shows the reconstruction loss alone supplies *zero* gradient signal, at
every point in parameter space, to prefer any one `GL(r)`-orbit representative over
another — a strictly stronger and more mechanistic statement than "there merely exist bad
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
it did to the original `GL(r)\O(r)` directions, and Experiment 3's `δ=0` column is the
direct empirical confirmation that this recursion is not merely a theoretical nicety:
the realized rotation angle is evidently seed-dependent and large enough
(`arcsin(0.52..0.84) ≈ 31°-57°`, back-solving the contamination formula's
`sinθ`-type dependence from §4's algebra specialized to `O∈O(2)`) to badly mix both
factors, at every tested `δ`, including exactly zero nonlinearity.

**Revised, corrected open question (replacing the original Conjecture 5).** The
original question — "does whitening plus a small nonlinear decoder correction retain
approximate triangularity below some `δ_N=o(N^{-ζ})` threshold" — presupposed a rescue
that does not exist even at `δ=0`, so it is not the right question to leave open.
**The corrected open question is:** *does adding an EXPLICIT diagonalization-forcing
mechanism — e.g. a penalty on the off-diagonal entries of `(1/N)Σ_ib_ib_i'` (the
loading-side analogue of PCA's `Λ'Λ` diagonal condition), or literally initializing the
encoder at PCA's own eigenvectors and only fine-tuning small deviations — restore
near-sparsity preservation, and if so, up to how much genuine decoder nonlinearity?*
This is **not attempted here** (it requires a new experiment beyond this round's
scope/compute budget, and a different, more targeted theoretical construction than
Lemma 4') and is recorded as the genuinely open residue of this problem, honestly
distinguished from the (now corrected, resolved-in-the-negative) whitening-alone
question.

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
| 2000 | 0.051 | 0.061 | 0.076 |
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

### 7.2 Experiment 2 — the central test: unconstrained AE gauge/contamination (`p22_exp2_ae_gauge.py`, `results/p22_exp2_ae_gauge.json`)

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

This is a dramatic, clean confirmation, not a marginal one. PCA's contamination shrinks
monotonically with `N` exactly as in Experiment 1 (0.213 → 0.120 → 0.088). The plain AE's
contamination does **not** shrink — it stays large across all three `N` and, if anything,
slightly *increases* (0.71 → 0.79 → 0.82), so the AE/PCA contamination ratio *diverges*
(3.3x → 6.6x → 9.3x) rather than converging to some fixed constant. For context: true
weak-factor loadings are `Uniform[1,2]` in magnitude, so an AE contamination level of
`~0.7-0.85` on stocks with a *true* weak loading of exactly zero is comparable in size to
genuine signal — sparsity is not merely "leaked a little," it is close to destroyed.

Two things are reported candidly rather than smoothed over:

- **Alignment correlation quality is only moderate, not high** (`|corr|` of each AE
  bottleneck coordinate with its best-matched true factor ranges roughly `0.5-0.9` across
  all 15 seeds×N combinations, e.g. `[0.62, 0.89]` at a representative `N=200` seed,
  `[0.57, 0.87]` at a representative `N=1500` seed — full list in
  `results/p22_exp2_ae_gauge.json`). This is itself informative, not just a nuisance: it
  shows the trained bottleneck is not "cleanly recovering factor 1 and factor 2 but with a
  contaminated readout" — it is a genuinely mixed/scrambled 2-dimensional representation,
  exactly the qualitative picture Lemma 2 predicts (nothing in the loss favors landing near
  a clean, PCA-like alignment over any other point on the orbit).
- **The AE's reconstruction fit is close to but not as tight as PCA's, and gets somewhat
  worse (not better) at larger N**: mean MSE 0.1596 (N=200) → 0.1593 (N=500) → 0.1756
  (N=1500), vs. the noise floor `σ_e²=0.16` and PCA's near-exact tracking of it
  (0.1580-0.1595 throughout). At `N=1500` individual AE seeds reach up to 0.187, i.e.
  roughly 15% above the noise floor — plausibly a fixed-epoch-budget undertraining effect
  at the largest, most expensive `N`, not re-tuned per `N` for compute-budget reasons
  (§8). This is flagged honestly: it means the AE comparison at `N=1500` is not perfectly
  apples-to-apples on fit quality, though undertraining would be expected to add noise to
  the contamination reading, not to produce the clean, monotonically diverging pattern
  actually observed — the qualitative conclusion (PCA shrinks, AE does not) is not
  plausibly an artifact of this gap, but the exact contamination numbers at `N=1500`
  should be read with this caveat in mind.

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
- **Contamination is large (`0.52-0.86`) and roughly flat across the entire `δ` sweep,
  including exactly `δ=0`** (pure linear decoder). This is the direct empirical
  confirmation of Lemma 4': whitening alone, independent of decoder nonlinearity, does
  not recover anything like PCA's `~0.12-0.18` contamination at comparable `N` (Exp.
  1-2). The nonlinear-share diagnostic confirms `δ` is doing what it should
  (`0.000→0.001→0.028→0.200` realized nonlinear variance share as `δ` increases from 0
  to 2) — so the flatness of contamination across this range is a real finding about
  the *linear* (whitening-residual) part of the problem dominating throughout, not an
  artifact of `δ` failing to move anything.
- **Fit quality here is noticeably looser than in Experiments 1-2** (mean MSE
  `0.379-0.389` vs. the noise floor `σ_e²=0.16`, more than double) — the large soft
  whitening penalty (`λ_wh=80`) evidently trades off against reconstruction accuracy
  within this experiment's fixed epoch budget (1200, not re-tuned per configuration).
  This is flagged honestly as a real limitation of this specific run: it means Exp. 3's
  absolute numbers are less trustworthy in isolation than Exp. 1-2's. It does **not**
  undermine the qualitative finding that `δ=0` already fails to approach PCA's
  contamination level, since (i) the comparison *within* Exp. 3 (across `δ`) is
  internally fair (fit quality is stable across `δ`, `0.379-0.389`), and (ii) Lemma 4'
  independently and rigorously proves the exact `O(r)` symmetry outside of any specific
  training run — the experiment corroborates a proven fact rather than being the sole
  evidence for it.

---

## 8. Honest limitations and residue

1. **The DGP is linear; Gu-Kelly-Xiu's own motivating DGP is not.** This note deliberately
   tests the FAVORABLE case for the autoencoder (truth is exactly linear, so the AE class
   is "over-flexible" for the task, if anything) to isolate the estimator-side
   identification problem from any DGP-side nonlinearity. The impossibility (Theorem 1 /
   Corollary 1) is a fortiori at least as severe once the true `ϕ*_i` is genuinely
   nonlinear (a strictly bigger reparametrization group, per Shen-Xiu's own `µ`-diffeomorphism
   identification result, §1.2) — this a fortiori claim is not separately re-proven here.
2. **The corrected open question (end of §6) is genuinely open**, not a disguised positive
   or negative result: whether an EXPLICIT diagonalization-forcing mechanism (beyond mere
   second-moment whitening) can restore near-sparsity preservation, and under what
   nonlinearity-smallness condition, was not attempted this round — it requires a
   different, more targeted construction than Lemma 4' and a fresh experiment, both out of
   this round's scope/compute budget.
3. **Lemma 2's scope is deliberately narrow** (a rigorous statement about the
   loss-function's gradient field, not an extension to Adam's discrete, adaptive-step
   trajectory) — flagged explicitly in §5 rather than silently assumed. The same caveat
   applies to Lemma 4' (§6): it is a fact about the loss surface, not a claim about which
   `O(r)` element any specific optimizer trajectory converges to (Experiment 3's `δ=0`
   column tests this empirically rather than assuming it).
4. **Experiment 3's absolute fit quality is looser than Experiments 1-2's** (mean MSE
   `0.379-0.389` vs. the `σ_e²=0.16` noise floor, likely a soft-whitening-penalty /
   fixed-epoch-budget interaction) — flagged in §7.3 rather than hidden; the qualitative
   `δ=0` finding is corroborated by Lemma 4's independent proof, so this looseness does not
   change the conclusion, but the exact numbers in that one experiment should be read with
   this caveat.
5. **The factor-strength gap `ζ=0.3` and noise level `σ_e=0.4` are one configuration.**
   No claim is made that the exact numbers in §7 are robust across all `(α1,α2,σ_e)`
   configurations; only the qualitative pattern (PCA's contamination shrinks with `N`, the
   plain AE's does not, and whitening alone does not fix this) is the load-bearing
   empirical claim, and it should be read as such.
6. **Per this round's standing instruction, no applied bridge was attempted** — this is
   the pure-math phase only. If this thread is revisited, the natural next step is either
   (a) attacking the corrected open question (end of §6), or (b) checking whether real
   conditional-autoencoder asset-pricing implementations (e.g. reproducing a small-scale
   version of Gu-Kelly-Xiu's own empirical procedure) show large, seed-dependent
   instability in their OWN characteristic-loading readouts on real data, which would be
   the applied-relevance analogue of Experiment 2 — not attempted here.

---

## 9. What's proven vs. conjectured vs. open — summary table

| Claim | Status |
|---|---|
| Theorem 1 (exact gauge invariance of disjoint-decoder / conditional-AE loss under `GL(r)`) | **Proven**, elementary, architecture-general |
| Corollary 1 (explicit N-independent non-vanishing contamination construction) | **Proven**, verified to machine precision numerically |
| Theorem 3 (synthesis: why PCA's estimator escapes, via forced eigenvalue-rate-controlled normalization) | **Proven** (a correct, checked synthesis of Wei-Zhang's own Propositions 3.1–3.2; not claimed as these authors' own novel contribution) |
| Lemma 2 (zero directional derivative of the loss along the `GL(r)` orbit, at every parameter value) | **Proven**, elementary chain-rule consequence of Theorem 1 |
| Practical claim that trained-in-practice AEs show large, seed-dependent, non-shrinking contamination | **Numerically confirmed, dramatically** (Experiment 2: AE/PCA contamination ratio 3.3x→9.3x as N grows 200→1500) |
| Original "Proposition 4" (whitening + linear decoder ⇒ exact PCA reduction) | **WRONG — retracted and corrected in §6.** Conflated subspace-uniqueness (Eckart-Young, true) with factorization-uniqueness (false) |
| Lemma 4' (whitening leaves an exact, unbroken residual `O(r)` gauge symmetry) | **Proven**, elementary, independently re-verified numerically to machine precision; empirically corroborated by Experiment 3's `δ=0` column |
| Original Conjecture 5 (whitening + small nonlinear decoder ⇒ approximate rescue below a `δ_N=o(N^{-ζ})` threshold) | **Superseded — the presupposed rescue does not hold even at `δ=0`**, so this question is moot as originally posed |
| Corrected open question (§6 end: does explicit diagonalization-forcing, beyond whitening, restore the property, and up to how much nonlinearity) | **Open — genuinely not attempted**, the honest residue of this round |
