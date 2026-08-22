# Problem 19, Attempt 1 — Independent Adversarial Verification #2

**Verifier:** independent adversarial verifier #2 of 2, 2026-08-22, on branch
`attempts/problem19-smot-full-marginals-duality`. Target: `notes/problem19_mot_duality/
attempt1_smot_full_marginals_first_duality.md` (824 lines) + `research/problem19_mot_duality/
p19_smot_lp.py` and its results.

**Verdict: CONFIRMED**, with two minor cosmetic notes (below) and no substantive errors found.

## What I independently verified

**Primary-source cross-check (the highest-value activity for this round).** I fetched the
full PDFs of the two most load-bearing papers directly from arXiv and read them in full,
checking every claimed hypothesis/theorem statement against the note's restatement rather
than trusting the note's own summaries:

- **Guo–Tan–Touzi (arXiv:1507.01125, SPA 2017) — the paper this round extends.** Every claim
  checked exactly: Definition of `T₀` (condensation points), Lemma 3.7(i)/(ii) statement and
  proof, Example 3.8 (the `{0,1}` escaping-jump counterexample), Theorem A.1(i)/(ii)
  (Jakubowski's tightness/subsequence criteria), Assumptions 3.9/3.10, Theorem 3.11, Theorem
  3.13, Proposition 3.15, Theorem 3.16. Two points deserve special mention:
  - The note's central "free lunch" claim — that Theorem A.1(i) (Jakubowski's S-tightness
    criterion) is stated for **supermartingales**, not just martingales, and GTT merely uses it
    in its martingale special case — is **textually exact**: "Let `(Pn)` ⊆ P be a sequence...
    such that X is a `Pn`-supermartingale for all `n`... `sup_n sup_t E^{Pn}|Xt| < ∞ ⟹ (Pn)`
    is S-tight." This is the linchpin of the note's Theorem 5.1(i) and I confirm it is not an
    overclaim.
  - The note's Remark 5.4 (flagging a proof-level gap in GTT's Prop. 3.15(i) for general `T`
    with right-isolated points, since its proof reuses "the same arguments as Lemma 3.7" whose
    part (ii) needs `T₀ = T`) is **independently confirmed genuine**: I re-derived the
    identification step and confirm that at a right-isolated `t* ∈ T` that lands in the
    subsequence's countable exceptional set `𝒯`, there is no point of `T` strictly to the
    right of `t*` within any window to sandwich against, so Lemma 3.7(ii)'s right-continuity
    trick does not apply as written. The note is honest and correctly scoped here: it does not
    claim GTT's *value* conclusion is false (plausibly it survives via a different argument for
    S-usc `ξ`), only that the stated proof has an unaddressed step — and it correctly avoids
    depending on this by scoping its own Theorem 5.3 to `T = [0,1]` (where `T₀ = T` trivially).
    I found no published erratum or later paper closing this gap in my search.
  - I also verified the note's Definition 2.2 standing assumption `{0,1} ⊆ T` (vs. GTT's own
    `1 ∈ T` only) is a genuine, correctly-motivated departure: GTT's peacock definition requires
    only `1 ∈ T`, and the note's Example 3.1 (which I re-verified — `M0` unbounded, `X1 = 0`,
    `ξ` S-continuous bounded, value `= 1` unattained) is exactly why supermartingales need the
    extra `0 ∈ T` constraint that martingales don't.

- **Bayraktar–Deng–Norgilas (arXiv:2212.14174) — "Supermartingale Brenier".** Every claim
  checked exactly: the cost functional `C(x)` formula (quadratic-variation + jump-sum, via
  Lemma 2.3/Föllmer's pathwise Itô calculus), Assumption 2.2 (`c ∈ C³`, `c(x,x)=c_y(x,x)=0`,
  `c_xyy<0`, `c_xy>0`), Assumption 3.1 (weak continuity, `F ∈ C⁴_b` with positive densities,
  the Dispersion Assumption), the dual `D∞` with static calendar `λ(x,dt)=λ₀(t,x)γ(dt)` plus
  `H ≥ 0` predictable ("no short-selling", `H := {H ∈ H₀ : H≥0, H·X` supermartingale under
  every `P ∈ S∞}`), weak duality stated for general costs/marginals, and the Ewald–Yor
  nonemptiness citation (verbatim match). Nutz–Stebegg's decreasing-coupling optimality under
  `c_xyy<0, c_xy>0` (BDN's Theorem B.1) also matches the note's characterization of the
  "supermartingale Spence-Mirrlees" mechanism. **One minor imprecision**: the note states
  strong duality is proved "only under their Assumption 3.1"; BDN's actual strong-duality
  theorem (3.15) also requires Assumptions 3.3 and 3.7 (technical uniqueness/continuity of the
  phase-transition boundary) plus an integrability condition (3.12). This doesn't change the
  substance of the comparison (all are "heavy marginal-regularity" beyond what the note's own
  theorem needs) but the note's one-sentence summary understates the assumption stack slightly.

- **Fresh-literature sweep, both 2026 papers.** Fetched both directly: **arXiv:2603.10857**
  (Che–Lin–Yang–Hu–Fang) is confirmed to exist with the exact title/authors and is confirmed
  computational/perturbative (Fisher-information linearization of entropic MOT for fast risk
  scenarios), no structural duality theorem — matches the note exactly. **arXiv:2603.27940**
  (Deng–Guo–Norgilas) is confirmed to exist, confirmed to be weak SMOT stability for **two**
  marginals under `AW_r`-perturbation plus a monotonicity principle, no continuum-marginals or
  duality content — matches the note exactly.

- **Guyon papers.** Web search independently confirms: discrete-time dispersion-constrained
  martingale transport solved nonparametrically via Sinkhorn (2019/2020), with a 2024
  Newton-Sinkhorn acceleration — matches the note's characterization exactly.

- **BHLP and Nutz–Stebegg**: not independently fetched directly (time budget); corroborated
  indirectly via GTT's and BDN's own citations of both, which are consistent with the note's
  summaries. These are used only as background/historical citations in the note, not as targets
  of a claimed extension, so this is an acceptable shortcut at this effort level.

**Code and numerics.** `p19_smot_lp.py` (239 lines) has no TODO/PLACEHOLDER/FIXME/
NotImplemented (grepped both note and code directories, clean). I copied the script to a fresh
directory and reran it independently: **all values reproduce bit-for-bit** (E1 grid values
0.235444.../0.062943.../−0.016408.../−0.063571..., monotone-nonincreasing; E2 primal/dual gap
`1.4e-16`, all 5460 dual multipliers on the drift rows `≤ 0` i.e. `H ≥ 0`; E3 supermartingale
tail `1/3` vs. martingale ceiling `0.1018675`). I additionally hand-derived E3's headline `1/3`
value independently of the LP: with an up-jump to `1` (prob `p`) and down-jump to `−2` (prob
`q`) compensating for a supermartingale constraint `p·1 + q·(−2) ≤ 0` and `p+q ≤ 1`, maximizing
`p` gives `p ≤ 2/3`, tail `= (1−0.5)·p ≤ 1/3` — exact match to the LP output. The LP's
supermartingale-constraint construction (prefix-history drift rows, `5460 = Σ_{j=0}^{5} 4^{j+1}`
rows for 4 states × 6 steps) is correctly implemented per its own docstring.

**Proof reading.** I read Lemma 2.3, Lemma 4.1–4.2, Theorem 4.3 (the one-sided truncation
argument — the note's technical core), Theorem 5.1, Corollary 5.2, Theorem 5.3 (put-sandwich
identification), Proposition 6.2, Lemma 6.3, Theorem 6.4–6.5 in full. I found the argument
structure sound: Theorem 4.3's Step 2 correctly localizes exactly where Example 3.2's escaping
upward mass is dodged (truncation at `R` bounds `X_t ∧ R` above, and only the downward tail
`X_s⁻` needs UI, which Lemma 4.2(iii) supplies from the terminal marginal alone). I did not
find an error, though full independent line-by-line re-derivation of every displayed inequality
in Steps 2–4 (as opposed to careful reading) was not performed for every line, consistent with
this round's "rigorous but proportionate" (not capstone) calibration.

## Overall assessment

This is a genuinely careful, well-scoped first attempt. Every citation I checked against its
primary source was accurate, including subtle hypothesis details (the exact form of Assumption
3.1's Dispersion condition, the exact `Λ^T`/`D1` definitions, the precise wording of GTT's
Example 3.8). The one real "extra" finding in this note — the Prop. 3.15(i)/general-`T` proof
gap — is independently confirmed genuine and is reported with exactly the right honesty (flagged
as OPEN/located, not claimed as a refutation, and the note's own results are scoped to avoid
relying on it). No overclaiming was found. The numerics are genuine, deterministic, and
independently reproduced.

**Downgrades applied:** none to the verdict. Two cosmetic notes recorded above (BDN's full
assumption stack understated by one sentence; BHLP/Nutz–Stebegg not independently re-fetched).
Neither affects the note's own proven results, which are all self-contained modulo explicitly
and correctly cited external inputs (Jakubowski, Fenchel–Moreau, Doob backward supermartingale
convergence, Lévy's downward theorem, Ewald–Yor, Nutz–Stebegg's one-period existence).
