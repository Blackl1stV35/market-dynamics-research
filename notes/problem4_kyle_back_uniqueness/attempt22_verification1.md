# Problem 4, Attempt 22 — adversarial verification #1

**Verdict: CONFIRMED.** Attempt 22's headline claim — Theorem S.1, **(REG) ⟹ (SGN)**
for N = 2 and any admissible H ∈ C², hence Gap G2 = (REG) + (SGN) collapses to
G2 = (REG) alone and attempt 21's Corollary V.4 now conditions on (REG) + branch
existence only — is correct, and is honestly, conservatively labeled throughout. It
does **not** resolve OP-A, does not prove (REG), does not prove no-bluffing, and does
not touch N ≥ 3 or OP-B; I found no place where the note's text or corollaries overstep
these stated boundaries.

## Provenance

`git fetch --all && git branch -a --sort=-committerdate`: the newest `problem4-*`
branch is `attempts/problem4-sgn-from-reg` (tip `a609585` at the time of this review,
2 commits ahead of `f0e3f72`/`bad9406` over the two-verification round), branched off
`attempts/problem4-realizable-slice`. Diff against the parent shows exactly the new
note, its two verification reports (verifier #2's `attempt22_verification2.md` was
already committed when I started — a genuinely concurrent independent pass, read only
*after* I completed my own derivations below, for cross-check), the new script, and
its output — nothing else touched. Genuinely new content.

## What I read, in the mandated order, before touching attempt 22's own text

attempt1.md in full (§1.3, §3, §6 Lemma 6.1, §7 the PDE and gain table, §8.5 — the
*original* statement of Gap G2: "propagation of belief-monotonicity (w₁≤0≤w₂) and an
a-priori gradient bound... for all T"); attempt2 in full; attempt7_blowup.md and
attempt8_nonmarkov.md via `git show` from their branches; attempt9 + its verification;
attempt21_realizable_slice_rigidity.md **in full**, plus **both** of its verification
reports (both CONFIRMED); and — since attempt 22 leans on it heavily and it is not on
this branch's ancestry — attempt3_gap_g2.md via
`git show attempts/problem4-gap-g2:notes/problem4_kyle_back_uniqueness/attempt3_gap_g2.md`,
**in full** (769 lines).

## (REG) and (SGN), traced to primary sources, not attempt 22's paraphrase

- **(REG)**, attempt21 Proposition V.3: "u_i(τ,·) ∈ C³ in x with ∂ₓu_i, ∂ₓ²u_i bounded
  on [0,T]×[0,1], the PDE satisfied classically, and the consistency root nondegenerate
  (ρ_gen > 0 — automatic ≥ 1 under belief-monotonicity)." **(SGN)**, attempt21
  Corollary V.4: "belief-monotone signs: w₁ ≤ 0 ≤ w₂ (plus the structural β^i ≥ 0)."
  Confirmed attempt 22 §1.1 quotes both verbatim and correctly observes that
  no-bluffing (Ẑ¹≥0≥Ẑ²) is *not* part of (SGN) — checked directly against attempt 21
  Theorem V.1(ii), whose only hypotheses are `U¹≤0≤U²` and `β^i≥0` (the latter free
  from convexity).
- Origin: attempt 1 §8.5 (2026-08-02) states G2 exactly as belief-monotonicity
  propagation + a gradient bound — matches attempt 22's characterization. Attempt 3
  (§6, read in full from the `attempts/problem4-gap-g2` branch) is the direct
  predecessor: its four-part invariant (I) = {F:=Ẑ¹≥0, G:=−Ẑ²≥0, w₁≤0≤w₂}, its §6.1
  boundary identities (`w₁(τ,1)≡0`, `w₁(τ,0)=(2/q)(1−e^{q²τ})`, q=∂zH(2)), its §6.2
  "three of four touching cases close" (bound `∂τw₁ ≤ −a∂zH(Ẑ¹) ≤ aL₁F⁻`), and its
  §6.3 exact unsigned F-touching residue named **Gap G2-M** — all match attempt 22's
  quotations and characterization exactly, verbatim, not a paraphrase.

## Independent hand re-derivation of every load-bearing step (before reading any
verification, including verifier #2's)

- **Lemma W.0.** Differentiated (P) in x from scratch: `∂ₓ(½σ²u_i″) = σS w_i′ + ½σ²w_i″`,
  `∂ₓ(−σX̄u_i′) = −(SX̄+σR)w_i − σX̄w_i′`, `∂ₓH(Ẑ_i) = θ^i(−2+w_i′σ+w_iS)` (using
  A_i′=−2 for both i, re-derived: A₁=2(1−x)⟹A₁′=−2, A₂=−2x⟹A₂′=−2). Summing and
  collecting the `w_i′` terms into `σ(S−X̄+θ^i)w_i′` reproduces (W) exactly, term for
  term. Matches sympy S1(a)'s zero residual, obtained independently.
- **Lemma B.1.** Verified all boundary values by direct substitution: `σ(τ,0)=σ(τ,1)=0`
  (χ=0), `Ẑ^i` at the corners = `A_i(0)` / `A_i(1)`, `X̄=0` at both ends (single
  surviving term is `∂zH(0)=0`). Re-derived `S(τ,0)=χ'(0)(θ¹−θ²)(τ,0)=1·q=q` and
  `S(τ,1)=χ'(1)(θ¹−θ²)(τ,1)=(−1)·q̃=−q̃` from `χ'=1−2x`. Substituted into (W) at both
  corners for both `w₁,w₂` and solved all four resulting linear ODEs independently —
  including the `w₂(τ,1)=(2/q̃)(e^{q̃²τ}−1)` mirror, which attempt 3 only asserted "by
  symmetry" without writing out. All four match the note exactly.
- **Lemma T.1.** Re-derived the case split (`W₁−W₂≤0` vs. `0<W₁−W₂≤2m`) and the bound
  `|σ₀|≤2Θχ≤Θ/2` from the consistency identity alone; both cases force `Ẑ¹−Ẑ²>0`,
  hence `∂zH(Ẑ¹)≥∂zH(Ẑ²)` by monotonicity, hence `σ₀≥0` — contradicting the assumed
  `σ₀<0`. Confirmed the lemma is root-agnostic (constrains *any* root, no selection)
  and uses only convexity + `∂zH(0)=0`, nothing else.
- **Theorem S.1, Step 2 — the load-bearing novelty, attacked hardest.** Re-derived the
  full weighted-maximum-principle argument term by term for both the `w₁`-max and
  `w₂`-min cases. Confirmed: (a) the boundary exclusion of the extremal point uses only
  Lemma B.1 (w₁≤0, w₂≥0 there, unconditionally, before any interior argument); (b) at
  the interior extremum only `w₁=m̃, w₁′=0, w₁″≤0, w₂≥−m₀` are used — I checked line by
  line that no step invokes no-bluffing, ρ_gen, or a choice of root; (c) the sign
  `θ¹≥0` comes *only* from `Lemma T.1 ⟹ σ≥0` combined with the structural
  `A₁(x₀)≥0` (true for every x₀∈[0,1], no invariant needed) — this is the exact
  mechanism the note claims, and it is genuinely different from attempt 3's route,
  which needed `∂τw₂` and the F/G invariant at the analogous point; I confirmed `∂τw₂`
  does not appear anywhere in Theorem S.1's derivation; (d) the two resulting bounds
  `∂τw₁ ≥ λm̃` (from the weight) and `∂τw₁ ≤ (λ−1)m̃` (from evaluating (W) with the
  derived sign) are strictly incompatible for `m̃>0`, closing the contradiction. Mirror
  case (`w₂`-min) re-derived independently with matching sign bookkeeping (`A₂≤0`,
  `θ²≤0`). The bootstrap-set argument (𝒯 nonempty since `v(0)=0<m₀`; the continuity
  extension forcing `τ̄\*=T`) is a standard, correctly executed device for handling the
  fact that `w_i≡0` at `τ=0` and on the pinned boundary lines (no strict pre-touch
  inequality is available for a naive first-touching argument — exactly the difficulty
  attempt 1 §8.5's sketch could not get past).
- **Corollaries S.2(i)–(iv), S.3, S.4** — reproduced each pointwise-algebra step;
  confirmed no circularity (`ρ_gen` never enters Theorem S.1's own proof; it is
  produced only afterward, by Corollary S.2, applying attempt 21's Theorem V.1(ii) to
  the now-proven signs). S.4's "first failure" logic is Theorem S.1 applied on
  sub-horizons `[0,τ]⊂[0,τ_max)`, correctly.
- **Propositions R.1, R.2.** Re-derived R.1's algebra (`Ẑ¹−Ẑ²≥2−2Kσ`, local uniform
  convexity `θ¹−θ²≥β₀(Ẑ¹−Ẑ²)`, solving the resulting inequality for σ) and R.2's
  logit-chart substitution (`dx/dy=χ`, `1−2x=−tanh(y/2)`, the second-derivative
  transformation) independently; both correct.

## Independent, fresh code execution (not trusting committed output)

Ran `a22_sgn_check.py` fresh (Python 3.12.8, sympy 1.14.0, numpy 2.5.2), stage by
stage and then end-to-end, and `diff`'d the full fresh run against the committed
`a22_sgn_check_out.txt`: **exit 0, byte-for-byte identical.** Specifically reproduced
independently: S1(a)–(d) and S4(a)–(c) sympy residuals all `0`; S2's 30,000-draw
Monte Carlo on both benchmark H's, min roots `1.264e-05` (reference) / `1.351e-04`
(Q(1,3)), and the above-threshold witness roots
`{−0.483850, −0.126052, +0.493040}` at violation 10; S3's worst margin `8.683e-05`;
S5's Q(1,3) boundary-ODE ratios `1.000/0.999/0.972` at τ=0.1/0.25/0.5 (importing
attempt 21's `solve_branch` unmodified). `grep -niE
"TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` over the note and the script:
clean.

## Citation check

Independently fetched arXiv:1705.08673 (Barles): confirmed title "Local Gradient
Estimates for Second-Order Nonlinear Elliptic and Parabolic Equations by the Weak
Bernstein's Method" and that its abstract matches attempt 22's characterization
(local Lipschitz/gradient bounds via an extension of the weak Bernstein method) —
accurate, and correctly labeled background-only. Crucially: **none of Theorem S.1's
proof, nor any of Lemmas W.0/B.1/T.1, actually invokes any cited external PDE
regularity theorem** — the maximum-principle argument is fully self-contained and
elementary. The five cited theories in §6.3 (LSU/Kruzhkov, Amann, KS/DGNM,
Kimura/Epstein–Mazzeo, invariant-region theory) are cited only to be checked as
*inapplicable as-is* to the surviving (REG) gap, not applied anywhere — this
substantially defuses the task's flagged risk ("a linear result misapplied to a
nonlinear equation") since no borrowed regularity theorem is actually used in any
PROVEN claim. I did not independently re-verify Amann's continuation-criterion norm
or the Epstein–Mazzeo classification beyond title/topic level; the note itself flags
these as checked only at statement level and explicitly non-load-bearing.

## Consistency sweep against attempts 1–21

Checked §7's seven contact points directly against the primary texts (not attempt 22's
paraphrase): attempt 1 §8.5 (dissolved obstruction — confirmed, ½σ²w₁″≤0 for *any* σ
sign, so σ's dependence on w₂ never needed controlling); attempt 2 Theorem B (chord
signs, disjoint object — no contact); attempt 3 (G2-M stands, obstructs no-bluffing
specifically, which Theorem S.1 does not claim — confirmed by re-reading attempt 3
§6.3's residue, which is proportional to `A₁`, not to `w₁`); attempts 4–8 (freed-field
blow-up, disjoint per attempt 21's own reconciliation); attempts 9–19 (staged operator,
proven unrealizable by attempt 20 — no contact); attempt 20 §6/D1 (already reconciled
by attempt 21, sharpened not contradicted here); attempt 21 (V.0–V.2 used as proven,
V.3's (REG) is exactly the hypothesis consumed, V.4's three conditions become two).
No contradiction found anywhere. The one "soft recalibration" the note flags (attempt
21 §8.3's discussion-level "roughly linear" gradient impression vs. Observation 6.4's
exponential boundary calibration) is accurate and correctly scoped as a discussion-only
correction, not a refutation of any labeled claim — I confirmed Observation 6.4's
derivation directly from Lemma B.1's own closed-form ODE (`|w₁(τ,0)|=(2/q)(e^{q²τ}−1)`
is manifestly exponential in τ).

## What I did not independently complete

I did not re-derive attempts 9–21's own machinery from scratch beyond what was needed
to check attempt 22's specific claims about them (relied on their own multiply-CONFIRMED
verification rounds, as the task's dependency structure intends). I did not push the
Amann/Epstein–Mazzeo citations past statement/title level (both explicitly flagged
non-load-bearing by the note itself). I read verifier #2's report only *after*
completing my own independent derivations above, as a cross-check, not as a substitute.

## Assessment of the central logical move

The genuinely new content is narrow but real: attempt 21 (independently, twice
CONFIRMED, prior round) had already shown that Corollary V.4's rigidity only needs
belief-monotonicity of the *gradient field* (ρ_gen ≥ 1 from `U¹≤0≤U²`), not the
no-bluffing (`Ẑ`-sign) invariant that attempt 3's G2-M obstructed. Attempt 22's
contribution is to notice this and *exploit* it: since (SGN) never needed the F/G
invariant, a maximum principle closed on `(w₁,w₂)` alone — without ever needing `∂τw₂`
or `Ẑ`-sign history — was available all along, and Lemma T.1 is exactly the missing
elementary fact (extracting `σ`'s sign from a *bounded violation* rather than from
exact no-bluffing) that makes it close. I verified this decoupling is real, not
asserted: nowhere in Theorem S.1's proof does any quantity from attempt 3's G2-M
residue (`∂τw₂`, `σ″`, `X̄′` at an F-touching point) appear. This is a correct,
non-trivial, and honestly-scoped reduction of a named sub-gap, not a resolution of G2
or of OP-A.

## Verdict

**CONFIRMED.** Lemma W.0, Lemma B.1 (including the previously-unwritten w₂ mirror),
Lemma T.1, Theorem S.1, Corollaries S.2–S.4, and Propositions R.1–R.2 are all correct
— independently re-derived by hand from primary definitions before consulting any
prior verification, and independently re-executed to byte-for-byte agreement wherever
mechanical. Gap G2 = (REG)+(SGN) genuinely collapses to G2 = (REG) alone, conditional
on the (REG°) reading the note names, justifies, and correctly identifies as the
reading attempt 21's own Proposition V.3 already uses. Nothing in attempts 1–21 or
their verifications is refuted. (REG) itself, no-bluffing propagation (Gap G2-M),
N ≥ 3, and OP-B all remain exactly as open as before. **OP-A remains open in both
directions**, exactly as attempt 22 itself concludes.

**Residual open items, carried forward unchanged**: Gap (REG) (post-reduction, stated
precisely in attempt 22 §6.3 as Conjecture R — now the *only* gap on the Markov-
realizable counterexample side, per Corollary S.4); Gap G2-M (no-bluffing propagation
— open, no longer load-bearing for Corollary V.4 but still relevant to the frozen/chord
architecture); non-Markov equilibria; finite-separation multiplicity; the positive
(uniqueness) direction's general-position extension (Gap G1); all of OP-B.
