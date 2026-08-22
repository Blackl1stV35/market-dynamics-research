# Verification 1 of Problem 19 Attempt 2 — SMOT pathwise semi-static superhedging duality

**Verifier:** independent adversarial verifier #1 of 2. Branch
`attempts/problem19-smot-pathwise-superhedging` (confirmed genuinely new via
`git fetch --all && git branch -a --sort=-committerdate`: top of the list, distinct from
all problem 1–18 branches and from attempt 1's own branch, which it is built off of).
Verifying the note `attempt2_smot_semistatic_superhedging_duality.md` (908 lines) and
`research/problem19_mot_duality/p19_pathwise_lp.py` (303 lines) + committed results.

**Overall verdict: CONFIRMED.** The round's headline result — `P(µ) = D1(µ) = D2ˢ(µ) =
D3ˢ(µ)` for SMOT, finitely many marginals and the full continuum (Theorems 7.3/7.4) — is
sound as proved, correctly scoped (PROVEN-modulo the same class of GTT/FK/DS black boxes
attempt 1 already used at this rigor level), and the note's own audit table is accurate.
No fabrication, no unjustified leap, no overclaiming. One genuine new finding of my own
(below, §4) refines but does not overturn the verdict.

## 1. Primary-source verification (the highest-value activity)

I did **not** trust the note's restatements. I downloaded GTT's actual arXiv e-print
source (`arxiv.org/e-print/1507.01125` → gunzip → `MT21.tex`, confirmed **2459 lines**,
matching the note's own citation exactly) and Föllmer–Kramkov's own hosted PDF
(`math.cmu.edu/~kramkov/publications/PTRF_97.pdf`, converted via `pdftotext -layout`) and
grepped/read the primary text directly. Findings:

- **GTT Def. 2.5 / eq. (2.7) / `D3`** (line 577–596 of `MT21.tex`): word-for-word match to
  the note's §1 restatement, including the exact integration-by-parts formula for `(H·X)`.
- **GTT Prop. 4.4 (`prop:dplip`), lines 1112–1201**: confirmed the exact mechanism the
  note's Theorem 4.1 diagnoses. GTT's proof states, for the normalized `λ^L`: *"for every
  martingale measure `P ∈ M_+`, we have `µ(λ)+E^P[ξ−λ(X)] = µ(λ^L)+E^P[ξ−λ^L(X)]`"* — an
  **identity**, not an inequality. I re-derived it: this identity holds only because
  `µ(λ)−µ(λ^L) = LΣ_i(1+m_i)` and `E^P[λ(X)]−E^P[λ^L(X)] = LΣ_i(1+E^P[X_{t_i}])` cancel
  exactly, which needs `E^P[X_{t_i}] = m_i` for **every** `P ∈ M_+` (not just those matching
  `µ`) — true for martingales only because `E^P[X_t]≡X_0=1` for every martingale measure,
  and `µ`'s own means are also forced to `1` (a martingale peacock). This is *exactly* what
  attempt 2's Theorem 4.1 identifies as the load-bearing identity and shows fails for
  supermartingales (`m_i<1` generically). Confirmed accurate, not an overclaim.
- **GTT Lemma 5.1 (BHR reduction), lines 1296–1360**: confirmed the exact pathwise
  inequality `1_{‖X_i‖≥R} ≤ (|X_{i,1}|−K)^+/(R−K) + 1_{‖X_i‖≥R}(R−X_{i,1})/(R−K)`. I
  independently hand-derived the strategy implicit in the second term: for
  `H_t:=−c·1_{(τ_R,1]}(t)`, `c=1/(R−K)`, integration by parts gives
  `(H·X)_1 = c·1_{τ_R≤1}(X_{τ_R}−X_1) ≥ c·1_{τ_R≤1}(R−X_1)` (since `X_{τ_R}≥R` by
  definition of the hitting time) — i.e. the second BHR term is exactly what this `H≤0`
  strategy dominates. **This independently confirms §4.2's claim that the implicit hedge is
  short**, hence inadmissible under Prop. 2.4(ii)'s long-only characterization.
- **GTT Assumption `ass:xi_shift` (their 3.10), lines 819–828**: both the forward-freeze
  (1) and backward-freeze (2) modulus conditions confirmed verbatim, matching attempt 1's
  and attempt 2's citations exactly (including that (2) is a pure cost-regularity condition
  with zero probabilistic content — confirmed, no measure appears in the display).
- **GTT Prop. 5.8 (`prop:approxp`), lines 1674–1800**: confirmed the exact discretized
  admissible set `Ĥ^{(n)} = {‖ĥ‖≤n}` (the **ball**, symmetric), confirmed the FK-derived
  identity `D̂^{(n)}(ζ) = sup_Q E^Q[ζ − nΣ_k|X_{t̂_{k−1}}−E^Q[X_{t̂_k}|F_{t̂_k−}]|]` verbatim
  — exactly the two-sided penalty attempt 2 contrasts against its own one-sided version.
  **I also independently confirmed the "wrinkle" claimed in Remark 6.4**: GTT define
  `P_n := Q_n∘(M^{Q_n})^{-1}` (line 1771) and immediately assert
  `limsup_n E^{P_n}[ζ(X)] ≤ P(ζ)`, where `P(ζ):=sup_{P∈M_+}E^P[ζ(X)]` is explicitly a sup
  restricted to **`M_+`** (measures supported on `Ω_+`, confirmed at line 540–542,
  `Ω_+:={ω:ω_0=1,ω_t∈R^d_+}`). Nothing in the quoted passage (lines 1771–1798) shows
  `M^{Q_n}=X+A^{Q_n}` is nonnegative. I filled the gap myself in three lines using only
  GTT's own already-established bound `E^{Q_n}|A_1^{Q_n}|≤1/n`: since `X≥0` and
  `M^{Q_n}=X+A^{Q_n}`, `(M_1^{Q_n})^- ≤ (A_1^{Q_n})^-`, so `E^{Q_n}[(M_1^{Q_n})^-]≤1/n→0`,
  i.e. `E^{P_n}[X_1^-]→0` — the nonnegativity of the *limit* (not the prelimit) is what's
  actually needed and available. This confirms attempt 2's Remark 6.4 is a **real,
  correctly-diagnosed, trivially-fillable presentational gap**, not a claim that GTT's
  theorem is false (it plainly is not — the gap closes in three lines with GTT's own
  estimate). The note's framing ("a proof-level observation... the repair applies verbatim
  to the martingale case") is exactly right.
- **FK Example 2.3, lines 269–307 of the extracted text**: confirmed the exact asymmetric
  constraint set `H={r:−q'≤r≤q}` and the upper variation process
  `Ã_S(t)=∫q_s dB_s^+ + ∫q'_s dB_s^-` (Radon–Nikodym split `r=hq−(1−h)q'`,
  `h=dβ^+/dβ`), confirming GTT use only the symmetric case `q=q'=n` while FK's own result
  already covers the asymmetric case — the single most load-bearing citation of the round,
  and it checks out exactly as claimed.
- **FK Prop. 4.1, lines 583–599**: confirmed the exact hypothesis
  `sup_{Q∈P_S}E^Q[(f−Ã_S)^+]<∞` (with `f≥0`) and conclusion
  `v_0 = sup_Q E^Q[f−Ã_S]`, matching Theorem 6.1's invocation exactly.

I did not independently re-fetch Dolinsky–Soner or re-derive GTT §5.4.2/§5.5 line-by-line
(purely pathwise machinery, correctly flagged PROVEN-modulo and imported at the same rigor
as attempt 1 did for the analogous parts of §6 there); this is an acceptable proportionate
shortcut given the two sources above (the ones the round's own crux depends on) were
checked in full.

## 2. Hand-verification of the note's own new mathematics

Independently re-derived, from the definitions, without trusting the note's own algebra:
**Theorem 4.1** (the failure computation, §4.1 above — checks out exactly, including part
(iii)'s Kellerer/Strassen equivalence, which is standard and correctly invoked); **Lemma
2.3** (the `𝒮=𝒮⁺` and `D1=D1⁺` argument — the minimax step uses only the always-true
inf-sup ≥ sup-inf direction, no minimax theorem needed, correctly used); **Lemma 3.1**
(deterministic monotone time changes preserve supermartingality — direct tower-property
computation, correct, and correctly refutes attempt 1's own §9 conjecture about `b_ε`);
**Proposition 2.4** (admissibility = long-only — both directions re-derived: (i) via
Doob–Meyer plus `H≥0,dA≥0⇒H·A` nondecreasing, (ii) via the Dirac-measure jump-sign argument
on nonincreasing paths — correct); **Lemma 5.1** (long-only Doob barrier hedge — re-derived
`(H^R·ω)_t=(ω_{t∧τ_R}−1)/R` from the stochastic-integral definition and checked both cases
of (5.1) by hand, exact match); **Lemma 5.6** (killing device — `Y_t=X_t·1_{t<τ}` verified
consistent with `X^τ−K`, standard optional-stopping fact, correct); **Lemma 6.2** (one-sided
Doob–Meyer split — direct algebra on `dA^+_k:=b_k^-,dA^-_k:=b_k^+`, correct, and part (ii)
`Y≤X` is the genuinely new one-sided fact with no martingale analogue, as claimed).
Theorem 7.3/7.4's assembly (cash-absorption into `λ̃_{t_0}`, the grid-limit sandwich) is
straightforward given the pieces and checks out.

## 3. Numerics — independently reproduced

Reran the committed `p19_pathwise_lp.py` verbatim (from a clean copy, correcting only its
relative-path assumption about being run from the repo root): **bit-exact** match to
`results/p19_pathwise_results.json` (only wall-clock time differs). Then wrote a **fully
independent second implementation** from scratch — recursive path generation instead of
`itertools.product` on a flat tuple, dict-of-dicts marginal construction instead of
matrix recursion, reversed variable ordering `[H,λ,z]` instead of `[z,λ,H]`, on-the-fly
drift lookup instead of a precomputed sparse `DRIFT` matrix — and reproduced:
- **E4**: primal `0.5999311388907219` = pathwise `D3ˢ` to machine precision (my run got
  the identical primal value and a hedge value differing only in the 16th digit); H≥0
  always, unconstrained-H genuinely unbounded (`HiGHS Status 10: Unbounded`, both runs).
  *Note:* my run found a different optimal `H` (max `1.758`, `53` active) vs. the committed
  `1.704`/`44` active — this is a **non-issue**: the optimal LP *value* is unique and
  matched bit-exact; the optimal *hedge* is on a degenerate face (many optimal bases), which
  is expected with 156 free `H`-variables and not evidence of any error.
- **E5**: one-sided penalty descends to `0.8824059939852105` (supermartingale value),
  two-sided to `0.6582731236014779` (martingale value), both bit-exact matches, at every
  tested `n`.
- **E6**: `sup_{P∈𝒮⁺}E^P[X_t]=1.0` at every `t` against `m_t=(1,.95,.90,.8505,.8027)`, total
  gap `0.4968` — bit-exact match.
- **E7**: cheapest long-only superhedge `= 1/R` exactly for `R∈{1.5,2.0}`, and the SMOT
  primal `sup P(‖X‖≥R)` also attains `1/R` exactly — bit-exact match, confirming Lemma 5.1's
  sharpness claim numerically as well as analytically.

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX"` over both
`notes/problem19_mot_duality/` and `research/problem19_mot_duality/`: zero hits in any
attempt-2 file.

## 4. Scope discipline

Confirmed the round stayed in bounds: `d=1` throughout (flagged, not silently assumed —
§9 residual soft spot #2); no uniqueness claim (§10 explicitly "untouched"); no
quasi-sure/measurable-cost claim (§10 explicitly flags the BNT program as still open, and
correctly notes attempt 1's own `Λ^T`/`D1` framework already avoids needing it); general-`T`
with right-isolated points explicitly deferred to attempt 1's still-open Remark 5.4, not
attempted. No drift outside the brief.

## 5. Assessment of honesty/completeness

Remark 5.5 (whether the affine-tail static class in Prop. 5.3 can be tightened to bounded
functions) is correctly flagged OPEN with an honest heuristic for and against, and nothing
downstream is claimed to depend on it. The refutation of attempt 1's own `b_ε` conjecture
(§3) is reported plainly as a wrong guess that a short lemma dissolves — this is exactly
the kind of self-correction the research program's discipline calls for, not buried or
spun. The "residual soft spots" list (§9) is accurate against everything I checked.

## Verdict

**CONFIRMED.** The round's main result (`P=D1=D2ˢ=D3ˢ`, Theorems 7.3/7.4) is correctly
proved at the claimed PROVEN-modulo level. All citations I checked against primary sources
— including the two most load-bearing ones, GTT's actual `Prop. 4.4`/`Lemma 5.1`/`Prop.
5.8` and FK's actual `Example 2.3`/`Prop. 4.1` — are accurate, in several places essentially
verbatim, and in one place (Remark 6.4) the note found and correctly repaired a real,
independently-confirmed presentational gap in GTT's own published proof without
overclaiming GTT's theorem is false. Every numerical claim reproduces under an
independently written implementation. The refutation of attempt 1's own conjectured
obstruction is honest and mathematically correct. No fabrication, no unjustified step found.
