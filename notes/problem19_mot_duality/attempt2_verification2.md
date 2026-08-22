# Problem 19, Attempt 2 — Independent Adversarial Verification #2

**Verifier:** independent adversarial verifier #2 of 2, 2026-08-22. Branch
`attempts/problem19-smot-pathwise-superhedging` (confirmed genuinely new via `git fetch --all &&
git branch -a --sort=-committerdate`: top of the list, 11 commits ahead of
`attempts/problem19-smot-full-marginals-duality`, working tree clean). Target:
`notes/problem19_mot_duality/attempt2_smot_semistatic_superhedging_duality.md` (908 lines) +
`research/problem19_mot_duality/p19_pathwise_lp.py` and its committed results.

**Overall verdict: CONFIRMED.** No fabrication, no unjustified step, no scope creep. Every
citation I checked against the *actual primary-source text* (not the note's paraphrase, not
GTT's/FK's abstracts) is accurate, in most cases essentially verbatim, down to the theorem
numbering. All four numerical experiments reproduce bit-for-bit under a fresh independent run.
One genuine, subtle, correctly-identified and correctly-repaired technical gap in GTT's own
published proof (Remark 6.4) was independently re-derived from scratch and confirmed real.

## 1. Primary-source verification (the highest-value activity this round)

Unlike relying on WebFetch summaries (which failed to extract full text from ar5iv/arXiv-HTML),
I downloaded GTT's actual arXiv e-print source (`arxiv.org/e-print/1507.01125`, unpacks to the
single file `MT21.tex`, 2459 lines — exactly the file and line count attempt 2 itself cites) and
Föllmer–Kramkov's own hosted PDF (`math.cmu.edu/~kramkov/publications/PTRF_97.pdf`), and read
both directly.

- **Definition 2.5 / D2 / D3 / weak-duality chain** (`MT21.tex` lines 516–604): word-for-word
  match to the note's §1 restatement, including the exact stochastic-integral-by-parts formula
  (2.7)/`eq:stoch_integral` and GTT's own Remark on the `D2` aggregation issue (their Rmk 2.4),
  which the note correctly flags as still open and not needed for its own `D2ˢ` (Lemma 2.3(iii)).
- **[GTT, Prop. 4.4]** (`prop:dplip`, line 1122 — I counted theorem-environments in Section 4 to
  confirm this really is numbered 4.4 in GTT's own scheme, since `\newtheorem` shares one counter
  across Theorem/Definition/Proposition/Lemma per section): the normalization
  `λ^L_{t_i}(x) := λ_{t_i}(x) − L(1+1·x) ≤ 0` and the cutoff/mollification argument match exactly.
  I independently re-derived *why* this is free for martingales (GTT's own text: "for every
  martingale measure P ∈ M_+, bm(λ)+E^P[ξ−λ] = bm(λ^L)+E^P[ξ−λ^L]") — the constant terms cancel
  because `E^P[X_{t_i}] = X_0 = m_i` holds identically for a martingale peacock. Attempt 2's
  Theorem 4.1 correctly identifies that this identity is exactly what a strict supermartingale
  destroys (`E^P[X_{t_i}] ≤ X_0`, `m_i < X_0` possible), and its "iff constant means" sharpness
  claim (part (iii)) is a genuine, correctly-proved converse, not an overclaim.
- **[GTT, Lemma 5.1]** (`lemm:xi_to_xiR`, GTT's own Section 5, first Lemma — confirmed 5.1 by the
  same counting): the exact Brown–Hobson–Rogers inequality
  `1_{‖X_i‖≥R} ≤ (|X_{i,1}|−K)^+/(R−K) + 1_{‖X_i‖≥R}(R−X_{i,1})/(R−K)` is quoted correctly,
  citing BHR Lemma 2.3 exactly as GTT do.
- **[GTT, Prop. 5.8]** (`prop:approxp`, confirmed 5.8 by the same counting): the formula
  `D̂^{(n)}(ζ) = sup_{Q∈P̂} E^Q[ζ − nΣ_k|X_{τ̂_{k−1}} − E^Q[X_{τ̂_k}|F_{τ̂_k−}]|]` is an exact
  transcription, cited from "Example 2.3 and Proposition 4.1 in Föllmer & Kramkov" verbatim as in
  GTT's own text.
- **[FK, Example 2.3] and [FK, Prop. 4.1]**, read from Föllmer–Kramkov's own PDF (pages 5, 10):
  Example 2.3 computes, for `H = {H : G̲ ≤ H ≤ Ḡ}`, the upper variation process
  `A^S(Q)_t = ∫Ḡ dA^+ − ∫G̲ dA^-`. Attempt 2's Theorem 6.1 sets `Ḡ = q = n`, `G̲ = −q' = 0` (the
  no-short-selling cone) to get `Ã_S(1) = n·Σ b_k^+`, which is an exact, correct specialization
  of FK's own general formula (not a paraphrase — I substituted directly). Proposition 4.1's
  hypothesis (`sup_Q E_Q[f_T − A^S(Q)_T] < ∞`) matches the note's use up to a cosmetic `(·)^+`
  that is vacuous once `ζ` is bounded (as required) — not a substantive discrepancy.
- **GTT's own `P(ζ) := sup_{P∈M_+} E^P[ζ]`** (line 1412–1414, `M_+` = martingale measures carried
  by `Ω_+`): confirmed. This is exactly what makes **Remark 6.4's flagged wrinkle real**: GTT set
  `P_n := Q_n∘(M^{Q_n})^{-1}` and invoke `limsup E^{P_n}[ζ] ≤ P(ζ)`, but `M^{Q_n} = X + A^{Q_n}`
  with `A^{Q_n}` sign-unconstrained (two-sided penalty case) need not keep `M^{Q_n} ≥ 0`, so
  `P_n ∈ M_+` is not obviously justified. I independently re-derived the fix's bound from GTT's
  own construction: since `X ≥ 0`, `M_t = X_t + A_t ≥ A_t ≥ −‖A‖_∞`, so `M_t^- ≤ ‖A‖_∞` pointwise,
  and `‖A^{Q_n}‖_∞ ≤ Σ_k|b_k(Q_n)|` gives `E^{Q_n}[‖A^{Q_n}‖] ≤ 1/n` directly from GTT's own
  displayed bound — confirming attempt 2's claimed repair (`E^{P_n}[X_t^-] ≤ 1/n`) is correct and
  applies verbatim to the martingale case too. This is a genuine, non-trivial, honestly-labeled
  ("a proof-level observation, not a claim that their theorem is false") finding, in the same
  spirit as — and independently confirming the pattern of — attempt 1's already-verified Remark
  5.4 finding in GTT's Prop. 3.15(i).

## 2. Hand-verification of the note's new mathematics

- **Lemma 3.1** (nondecreasing time changes preserve supermartingality in *either* direction):
  re-derived from the tower property directly; correct, and it is what refutes attempt 1's own
  §9 conjecture about `b_ε`. The refutation is honestly reported as a removed *false* obstruction,
  not spun as if it were the round's main contribution.
- **Lemma 2.3(i)** (`S(µ) = S⁺(µ)`): re-derived — for a supermartingale, `X_t ≥ E^P[X_1|F_t] ≥ 0`
  a.s. using `X_1 ≥ 0` a.s. and conditional-expectation monotonicity. Correct.
- **Proposition 2.4** (admissibility class is exactly long-only): part (i) is the standard
  Doob–Meyer sign argument; part (ii)'s Dirac-measure argument against nonincreasing deterministic
  paths is correct and elegant.
- **Lemma 5.1 / Corollary 5.2** (long-only Doob barrier hedge): the pathwise inequality and the
  sharpness claim (Doob's maximal inequality for nonnegative supermartingales) check out; E7's
  numerics (`1/R` exactly, `R∈{1.5,2}`) match the analytic bound to machine precision.
- **Proposition 5.3** (affine-tail static class) and **Proposition 7.2**'s killing-bound step (b):
  I re-derived the pointwise bound `ζ(Y) − ζ^{(R)}(X) ≥ −2c_1 − c_2` on `{τ_R ≤ 1}` term-by-term
  (splitting on `t_i < τ_R` vs `t_i ≥ τ_R`); correct as stated.
- **Theorem 7.3's** cash-absorption step (`µ(λ̃) = µ(λ) + z` since `µ_0 = δ_1`): trivial but
  correctly used.

## 3. Numerics — independently rerun, bit-for-bit

Copied `p19_pathwise_lp.py` to a fresh directory (`scipy 1.17.1`, `numpy 2.5.2`) and reran it
independently. **E4** (`P^s = 0.5999311388907219`, `D3^s = 0.5999311388907218`, gap `1.1e-16`,
`H ∈ [0, 1.7036928554793707]`, 44/156 active, unconstrained-`H` LP correctly unbounded), **E5**
(one-sided penalty descending to `0.8824059939852105` = supermartingale value, two-sided to
`0.6582731236014779` = martingale value, at every tested `n`), **E6** (`Σ(1−m_t) = 0.4968`), and
**E7** (`1/R` exact for `R∈{1.5,2}`) all reproduce every printed digit against the committed
`results/p19_pathwise_results.json`. I also independently traced the LP construction
(`primal_smot`'s `DRIFT`-row prefix constraints correctly encode the discrete supermartingale
property at every node of the finite tree; `hedge_lp`'s constraint matrix correctly encodes the
semi-static domination `z + λ(ω) + (H·ω)_1 ≥ ξ(ω)` on every one of the 625 paths) rather than
just re-running it as a black box. The note's own caveat — that E4's exact LP-duality gap is a
formulation sanity check, not evidence for the continuous-time theorem — is honest and accurate.
`grep` for TODO/PLACEHOLDER/FIXME/NotImplemented/XXX across `notes/` and `research/` for this
problem: zero hits.

## 4. Scope discipline

Confirmed the round stayed exactly in scope: §0 explicitly excludes general-`T` with
right-isolated points, `R^d`, uniqueness, and quasi-sure/measurable costs, and §10's "next-round
targets" correctly defers all of these rather than attempting them. No drift found.

## 5. What I did not re-derive at full depth

Propositions 6.5/6.6 (the pathwise lifting `π̂` and the `δ`-extension layer) transcribe
[GTT §5.4.2, §5.5]/[DS, Lemmas 3.5–3.6] essentially unchanged (verified this by reading GTT's own
§5.5 source, which — as the note claims — contains zero occurrences of "martingale"); I did not
re-derive the Dolinsky–Soner lifting estimates from their own paper, consistent with the note's
own "PROVEN-modulo" labeling and this round's declared rigor level. This does not affect the
verdict since the note is explicit that these are imported, not claimed as new.

## Verdict

**CONFIRMED.** Theorems 7.3/7.4 (`P = D1 = D2ˢ = D3ˢ`, finite `T` and the full continuum) hold as
proved. The round's own headline claims — refutation of attempt 1's `b_ε` conjecture, the sharp
location of the two real obstructions (GTT Prop. 4.4's normalization, GTT Lemma 5.1's short BHR
hedge), and their one-sided repairs (long-only Doob hedge, affine-tail static class, killing
device, one-sided FK penalty) — are all independently verified against primary sources and by
hand. Citation accuracy against GTT's actual LaTeX source and FK's actual PDF was verified at the
level of exact theorem numbers and exact formulas, not paraphrase-checking. Remark 5.5 (whether
affine tails can be dropped) is honestly left open. Nothing rises to a capstone-severity concern.

**Commit:** committed on this branch as `notes/problem19_mot_duality/attempt2_verification2.md`.
