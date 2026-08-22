# Verification 1 of Problem 19 Attempt 1 — SMOT full-marginals first duality

**Verifier:** independent adversarial verifier #1 of 2. Branch
`attempts/problem19-smot-full-marginals-duality`, verifying commit `5425050`
("Problem 19 attempt 1: SMOT full-marginals first duality -- note completed...").
Confirmed via `git fetch --all && git branch -a --sort=-committerdate` that this
branch is genuinely new (top of the list, distinct from all problem 1-18 branches).

**Overall verdict: CONFIRMED**, with the qualifications the note itself already
states (results are "PROVEN-modulo" two cited functional-analytic black boxes
from [GTT], and Remark 5.4's general-`T` gap is real but explicitly out of scope
for the note's own theorems). No fabrication, no unjustified step, no overclaiming
found. One genuine, non-trivial, correctly-identified gap in the *cited* prior
literature ([GTT]'s Prop. 3.15(i) proof) was independently reproduced and confirmed.

## 1. Numerics (E1, E2, E3) — independently reproduced, bit-exact

Reran the committed `p19_smot_lp.py` verbatim: output matches
`results/p19_lp_results.json` to the last printed digit (deterministic, no
seeds, confirmed by rerun).

Then wrote a **fully independent second implementation** from scratch (different
sparse-matrix type — `dok_matrix` vs `lil_matrix`; different path-enumeration
strategy — recursive tree extension vs `itertools.product`; different variable/row
indexing order; free-vs-fixed `X_0` handling checked explicitly) reproducing:
- **E1** (nested-grid monotone reduction): identical values to ~1e-15.
- **E2** (LP duality + dual sign structure): identical primal/dual values (gap
  1.4e-16) and identical certified sign `H = -y_ub ≥ 0` (94 active constraints
  of 5460).
- **E3** (escaping mass): identical supermartingale tail 1/3, martingale
  ceiling 0.1018675, excess 0.2315.

Also independently re-verified the PCOCD (`≤_cd`) property of the reference
chain with a battery of 2000 random convex-nonincreasing test functions
(nonnegative combinations of random puts, not just the 9 puts the script
checks) — 0/2000 failures — and independently confirmed the drift ≤ 0 at
every state. `grep`-checked both `notes/` and `research/` trees for
TODO/PLACEHOLDER/FIXME/NotImplemented/XXX: zero hits.

## 2. Primary-source citation checks

Fetched and read in full: BHLP 2013 (abs), BNT 2017 (full PDF, 42pp), **GTT
2017 (full PDF, 34pp)**, **BDN 2023 (full PDF, 41pp)**, and confirmed via
WebFetch the exact titles/authors/abstracts of the two 2026 papers.

**GTT** — every claim checked against the primary text and found accurate,
in several cases essentially word-for-word:
- Lemma 3.7 (S-tightness + `M(µ)`-closedness under `T0=T`), Example 3.8
  (the `T={0,1}` escaping-jump counterexample), Theorem A.1(i)/(ii)
  (Jakubowski's criterion — **confirmed it is stated natively for
  supermartingales**, exactly as the note leans on), Theorem 3.11/Assumptions
  3.9-3.10, Theorem 3.13/Assumption 3.12, Proposition 3.15/Theorem 3.16: all
  match the note's paraphrases exactly.
- **Independently confirmed the proof-gap the note flags in Remark 5.4**: GTT's
  Proposition 3.15(i) is stated *without* a `T0=T` hypothesis (only part (ii)
  has it), yet its proof text reads "It follows by **the same arguments in the
  proof of Lemma 3.7** that P ∈ M(µ)" — and Lemma 3.7's marginal-identification
  step (part (ii)) is exactly the part that requires `T0=T` (right-condensation)
  to find good times decreasing to a limit point. At a right-isolated `t*`, no
  such approach is available. A web search turned up no known erratum for this
  paper, consistent with this being a genuinely new observation. The note
  reports this correctly as a **located gap, not a claimed falsity** ("we do
  not claim their statement is false... a different argument appears to be
  needed"), and correctly scopes its own Theorem 5.3 to avoid needing it
  (works only for `T=[0,1]`, so `T0=T` always holds).

**BDN** — every load-bearing detail checked and confirmed accurate: Assumption
2.2's exact cost family (`c∈C³`, `c(x,x)=c_y(x,x)=0`, `c_xyy<0`, `c_xy>0`),
the `C(x)` continuous-time functional (quadratic-variation + jump-sum), the
`S∞(µ)≠∅` iff PCOCD+right-continuous criterion (cites Ewald–Yor), the dual
`D∞` with sign-constrained `H≥0` ("no short-selling"), and Nutz–Stebegg's
`c_xyy<0,c_xy>0 ⟹ decreasing coupling optimal` sign convention that the note
says drives BDN's construction — all confirmed verbatim in the source.
Assumption 3.1 (weak continuity, `F∈C⁴_b`, Dispersion Assumption) matches the
note's paraphrase exactly.

**BNT** — Theorem 7.4 (complete duality, Borel `f:R²→[0,∞]`, quasi-sure
formulation) and Examples 8.1/8.2 (pointwise duality gap for bounded lsc `f`;
non-existence of pointwise dual optimizers) both confirmed exactly as the note
states.

**2026 papers** — both real, both accurately characterized: arXiv:2603.10857
(Che–Lin–Yang–Hu–Fang) is confirmed purely computational (Fisher-information
perturbation of entropic MOT calibration, no structural theorem); arXiv:2603.27940
(Deng–Guo–Norgilas) is confirmed to be two-marginal stability in adapted
Wasserstein distance, not a continuum-marginals duality result. Neither
contradicts the note's "general-cost continuous-time SMOT duality slot is
open" claim.

## 3. Hand-verification of the note's own new mathematics

**Examples 3.1 and 3.2** (the two new counterexamples): both re-derived by
hand from scratch. Ex. 3.1's attainment-failure computation
(`E^{P^n}[ξ]=1-e^{-n/2}→1` yet `ξ<1` pointwise for every càdlàg path, so
`E^P[ξ]<1` for every feasible `P`) checks out exactly. Ex. 3.2's escaping-mass
computation (conditional jump mean `= c-c=0`, terminal law match, tail
`→c` as `K→∞`) checks out exactly, and matches the LP's independently-verified
numerical value (`1/3` for the specific parameters in E3).

**Theorem 4.3, Step 2** (flagged by the note itself as "the technical core"):
independently re-derived the pointwise bound
`G ≥ -‖f‖_∞((X_t∧R)⁻+(X_s∧R)⁺) ≥ -‖f‖_∞(X_t⁻+R)` from the definition of `∧`
and `(·)⁻/(·)⁺` — confirmed correct by direct algebra — and confirmed
`(x⁻-K)⁺` is convex nonincreasing (composition of convex-nondecreasing
`(·-K)⁺` with convex-nonincreasing `x⁻`), which is exactly what licenses the
Lemma 4.1(i) submartingale argument used for the uniform-integrability step.
This is the load-bearing step where the martingale-case UI argument (which the
note correctly shows fails for supermartingales in Ex. 3.2) is replaced; it is
mathematically sound as written.

The remaining theorems (Lemma 4.1/4.2, Theorem 5.1, Corollary 5.2, Theorem 5.3
put-sandwich, Theorem 6.4/6.5 Fenchel–Moreau argument) were read in full and
are internally consistent, each explicitly citing which GTT input is imported
as a black box (Fenchel–Moreau, `M*=Λ` — both pure functional analysis,
independently confirmed present and correctly stated in GTT's own Theorem
A.2/Lemma 4.2) versus which step is new supermartingale-specific content. I did
not re-derive every line of these at the same depth as Theorem 4.3 Step 2, but
found no red flags, no unjustified leaps, and a self-audit table (§7) that
accurately separates PROVEN / PROVEN-modulo / OPEN / NUMERICAL claims without
overclaiming — consistent with everything I *did* independently check.

## 4. What I could not fully re-verify

Jakubowski's own 1997 EJP paper (the ultimate source of the S-topology
compactness/tightness machinery) was not fetched directly; all uses of it were
cross-checked instead against GTT's own restatement (Theorem A.1, Remark 3.3),
which is the same secondary source the note itself uses. Nutz–Stebegg's
1-period paper was not read in full; its cited content was cross-checked
against BDN's independent citations of the same results (Theorem B.1) and
found consistent. Neither of these limits the verdict, since no claim in the
note turns out to hinge on a detail of these sources beyond what GTT/BDN
themselves already state and I directly confirmed.

## Verdict

**CONFIRMED.** All numerical claims reproduce bit-exact under an independently
written implementation. All primary-source citations (5 papers, including two
2026 preprints) check out accurately against the original texts, in most cases
essentially verbatim. The note's two new counterexamples and its flagged
"technical core" step were hand-re-derived and are correct. A genuine,
precisely-located, honestly-reported gap in prior literature ([GTT] Prop.
3.15(i)) was independently confirmed real, and the note's own results are
correctly scoped to avoid depending on it. Nothing here rises to a
"capstone-severity" concern, consistent with this being a well-executed first
attempt at a newly-opened grand-challenge problem.
