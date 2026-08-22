# Problem 19, attempt 3 — independent adversarial verification #2

**Verifier.** Independent adversarial verifier #2 of 2. Branch
`attempts/problem19-rd-worstof-put-reduction` (confirmed via `git fetch --all && git branch -a
--sort=-committerdate`: the branch is genuinely new, three commits ahead of its parent
`attempts/problem19-smot-pathwise-superhedging`, touching only new files). Partway through this
review, verifier #1's report and two direct in-note fixes (commit `1e3a3ea`, already pushed)
appeared on the same branch — a concurrent, not sequential, second pass. I read that report in
full and independently spot-checked both of its patches against the note's own surrounding logic
(Prop. 5.2's Sion-topology fix at lines 382–390; Remark 7.3′'s knife-edge fix to Lemma 7.3 at
lines 638–656): both are sound, both are genuinely zero-cost to every downstream theorem, and I
found nothing to add to or dispute in either. What follows is my own independent pass — done from
the primary sources directly, largely before I discovered verifier #1's report — with the
overlap noted where it occurs and the incremental primary-source findings kept in full. Verdict:
**CONFIRMED**, with one citation-precision note and one borderline-scope note (both new relative
to verifier #1's report), neither of which changes the mathematical content.

## What was independently re-derived by hand, from the note's own definitions

- **Prop. 3.1** (basket puts fail to identify, `d≥2`): re-checked the Fourier construction —
  `θ̂` supported in a mixed-sign cone `O∪(−O)`, so `θ̂(ta)=0` for all `t∈R`, `a∈R^d_+`, since
  `ta` lies in the closed orthant `R^d_+∪(−R^d_+)` which meets neither `O` nor `−O`. Correct.
- **Prop. 3.2** (exponential-moment ⟹ basket puts identify): the convexity/right-derivative step
  (put function determines the c.d.f. of `a·X`) plus holomorphic extension + real-analyticity on
  a connected set vanishing on a set with nonempty interior ⟹ identically zero. Correct, standard.
- **Theorem 4.2** (worst-of puts identify a law on `R^d`): re-derived the key algebraic identity
  `(h_u−t)^+ = h_{u−t·1}` (Lemma 4.1(iv), checked both cases `M≤0`/`M>0`), the convex-function
  right-derivative argument recovering `P(X≥u)` for `u∈Q^d`, and the monotone-class/π-system
  closure to upper orthants `∏(v^j,∞)`. No gap.
- **Prop. 5.2** (`R^d` supermartingale Strassen via Sion minimax + a Kantorovich-duality argument
  for each fixed `h∈H`): this is the round's most delicate new proof and was checked step by
  step, including the `g(x):=inf_{p∈R^d_+,|p|≤1}[ψ°(p)+p·x]` concave-envelope construction, the
  finiteness bookkeeping (`g≤−φ+h(x)·x∈L¹(µ)` for the upper bound; the `≤_cd`-closure argument
  applied to `−g`, which is genuinely in the test cone since `g` is concave nondecreasing, for the
  lower bound), and the final chain `µ(φ)+ν(ψ) ≤ µ(h·x)−µ(g)+ν(g) ≤ µ(h·x)`. No gap found; this
  is legitimate new mathematics, not a transcription.
- **Lemma 7.3** (`d`-barrier long-only Doob hedge, sharpness `min(d/R,1)`): re-verified the
  pathwise inequality case-by-case and the extremal model (disjoint probability-`1/R` jump events
  per coordinate). Correct.

## Primary-source cross-checks (fetched fresh this round, not trusted from the note's paraphrase)

- **GTT's own LaTeX** (`arxiv.org/e-print/1507.01125`, `MT21.tex`, 2459 lines — downloaded and
  grepped directly): confirmed `Ω:=D([0,1],R^d)` throughout, confirmed the exact remark the note
  quotes at "line 932" (`\begin{Remark}... marginal constraint... joint distributions... R^{l×d}
  ...`) verbatim, and confirmed Hirsch–Roynette `[HR2]` is cited by GTT itself exactly as *"On
  `R^d`-valued peacocks, ESAIM P&S 17, 2013, 444–454"* for their own `T=[0,1]` Kellerer input.
- **GTT's proof of Prop. 5.8** (§5.4.1, "From Example 2.3 and Proposition 4.1 in Föllmer &
  Kramkov, it follows that…", read at the exact line): confirmed GTT themselves already apply
  FK's result to a **vector** integrand `ĥ:[0,1]×Ω⁺→R^d` constrained to a **ball** `‖ĥ‖≤n`, with
  penalty `nΣ|b_k|` — i.e., GTT's own paper already makes the identical type of generalization
  (order interval → convex-body support function) that attempt 3 makes when it swaps the ball for
  a cube. This substantially de-risks Theorem 7.8.
- **FK's actual paper** (Föllmer–Kramkov, *PTRF* 109, 1997 — located via `WebSearch` at
  Kramkov's own hosted PDF, `math.cmu.edu/~kramkov/publications/PTRF_97.pdf`, `pdftotext`-extracted
  in full, 1584 lines): confirmed Example 2.3 is stated **literally for a scalar semimartingale
  `Z` and scalar integrand `r`** (`H={r:−q'≤r≤q}`, `q,q'` real-valued processes) — grepped the
  whole extracted text for "R^d"/"R^n"/"vector"/"d-dimensional" and found zero occurrences; §1's
  standing convention is explicit: "all processes considered in the sequel are assumed to be
  real-valued". **Citation-precision note, sharper than verifier #1's characterization**:
  verifier #1's report describes FK Ex. 2.3 as "stated for a general order interval" and treats
  that as settling Theorem 7.8's cube case; that is true of the *interval* (`q,q'` need not be
  constant) but not of the *dimension* — FK's Example 2.3 itself never leaves `d=1`. What actually
  licenses the `R^d` cube move is not Example 2.3 directly but (a) FK's own more general §2
  machinery (Definition 2.1/Lemma 2.1, an essential-sup argument stated for an *arbitrary* family
  of scalar semimartingales, of which `{h·X : h∈K}` for fixed `R^d`-valued `X` and convex `K` is
  an instance not spelled out in the paper) and (b) the fact — confirmed by reading GTT's own
  §5.4.1 proof of their Prop. 5.8 directly in the LaTeX source (`\proof \rmi From Example 2.3 and
  Proposition 4.1 in Föllmer & Kramkov...`, applied by GTT to a **vector** `ĥ:[0,1]×Ω⁺→R^d`
  bounded by a **ball** `‖ĥ‖≤n`) — that GTT's own paper *already* makes exactly this same
  citation leap, for the ball. Attempt 3's cube is then a second instantiation of a move GTT's
  own already-accepted paper pioneered, not a fresh risk. Net effect: the underlying claim is
  correct (the support-function computation `δ_{[0,n]^d}(y)=nΣ(y^j)^+` is elementary and right,
  and the essential-sup proof technique transfers with no dimension-dependent step), but "[FK,
  Ex. 2.3] is already stated... in the vector case a box, read componentwise" (attempt 3's own
  phrasing) overstates what is literally in FK; it is more accurate to say the cube case is
  licensed by the same silent generalization GTT's paper already relies on for the ball.
- **Nutz–Stebegg's arXiv source** (`1609.02867`, downloaded, `supermartTransport_arxiv.tex`):
  confirmed **line 583 exactly** — "Let `µ,ν` be finite measures on `R` with finite first moment
  and `µ(R)=ν(R)`" — matching the note's quote verbatim including the line number.
- **Remark 6.5(i)** (claims to close, for `T=[0,1]` in `R^d`, the proof-gap attempt 1 located in
  GTT's Prop. 3.15(i)/Lemma 3.7) — **verifier #1's report accepts this claim's scoping on its
  face ("correctly scoped… legitimate in-scope fallout"); this round instead independently
  re-derived the gap itself from GTT's proof text**, which the brief specifically asked for. Read
  GTT's actual proof of "`th:approximation`" (their Prop.
  3.15) and of `lemm:S_tight` (their Lemma 3.7) in full. Confirmed the gap is real as stated: the
  grid marginal families `µ^n:=(µ_t)_{t∈T_n}` used in Prop. 3.15(i) are *exact restrictions* of
  the target `µ` to a finite `T_n`, not a `W1^T`-convergent approximating sequence on the full
  `T`; Lemma 3.7's own marginal-identification step (its part (ii)) needs points that are already
  members of `T`, which need not include `t` when `t∉∪T_n`. Confirmed the fix (squeezing via
  `a,b∈∪G_m` rather than via points of the target `T` itself) genuinely repairs this for `T=[0,1]`
  (where mesh-vanishing/Sorgenfrey-density gives two-sided accumulation at every point) and
  genuinely does **not** repair it for general `T` with right-isolated points (nothing to squeeze
  against on the right) — consistent with the note's own scope claim. **Borderline-scope note**:
  this result is adjacent to the explicitly-queued "general-`T`" item; I judge it in-scope because
  it falls directly out of Theorem 6.2's construction (attempt 3's actual R^d deliverable) applied
  with the classical test class, is precisely and honestly scoped to `T=[0,1]` only, and the note
  itself flags general-`T` as still open — this is accurate reporting of a byproduct, not drift.

## Numerics

Reran `research/problem19_mot_duality/p19_rd_lp.py` fresh end-to-end (`python`, scipy 1.17.1,
93.1s; against the current branch tip, i.e. after verifier #1's two note patches — the patches
touch only prose, not the code or its committed results). Diffed the regenerated
`results/p19_rd_results.json` against the committed version:
**identical in every field except `wall_time_seconds`** — R1/R2 ranks (49/49, both families
identify on the finite grid), R3's basket/worst-of gap sequence and aliasing ratios, R4's
monotone grid values, R5's primal/dual gap (`2.8e-17`) and the `H`-unconstrained unboundedness,
R6's exact `d/R` attainment, R7's `100/100` LP-vs-order agreement, all reproduced bit-for-bit.
Restored the working tree afterward (`git checkout --`). No TODO/PLACEHOLDER/FIXME/NotImplemented
anywhere in the new note or code (`grep` clean). `git diff --stat` between the parent branch tip
and this one touches only four new files — attempts 1–2's already-twice-verified notes and code
are untouched.

## Verdict

**CONFIRMED** — independently, and in agreement with verifier #1's separately-reached CONFIRMED
verdict on the same round. The `R^d` extension is genuine, correctly diagnoses and repairs the
one real one-dimensional obstruction (worst-of puts, not basket puts, replace attempt 1's
put-sandwich), correctly identifies which of attempt 2's three repair devices needed real new
construction (the Strassen input, the barrier hedge) versus which were already dimension-free, is
honest about residual open items (Remark 5.5, general-`T`, uniqueness, mixed cones), and its
numerics are genuinely reproducible. Verifier #1's two in-note fixes (Sion topology in Prop. 5.2;
the knife-edge Remark 7.3′ patch to Lemma 7.3) are independently spot-checked here and sound. Two
further notes recorded above and not in verifier #1's report (FK citation precision; an
independent primary-source re-derivation of the Remark 6.5(i) gap) are worth a reader's awareness
but do not downgrade the verdict.
