# Problem 4, Attempt 23 — adversarial verification #1

**Verdict: CONFIRMED.** Theorem G.6 (the a priori exponential gradient bound
`Φ ≤ K e^{λτ}`, equivalently `‖∂ₓu(τ,·)‖_∞ ≤ √(2K)e^{λτ/2}`, for every (REG°)-branch of
any admissible H with `β₀ := inf_{[-2,2]}∂²H > 0`) is correct, with explicit constants
independent of T and of the branch. Corollaries G.7–G.9 follow correctly. The note does
**not** claim to resolve (REG), Gap G2, or OP-A, and does not claim the sharp-rate half
of Conjecture R (left open, honestly, as Conjecture R′) — I found no place where the
text or a labeled claim oversteps these stated boundaries. Nothing in attempts 1–22 or
their verifications is refuted.

## Provenance

`git fetch --all && git branch -a --sort=-committerdate`: newest `problem4-*` branch is
`attempts/problem4-bernstein-gradient` (tip `eb87515`), branched off
`attempts/problem4-sgn-from-reg` (tip `a609585`, attempt-22-verification-1). `git diff
--stat` against the parent shows exactly 5 new files (the note, two new scripts, two
output files) — genuinely new content, not a relabeling.

## What I read, in the mandated order, before touching attempt 23's own text

attempt1.md in full (§1.3, §3, §6 Lemma 6.1, §7 the PDE/gain table, §8.5 — the original
Gap G2); attempt2_symmetric_sector.md in full; attempt7_blowup.md and
attempt8_nonmarkov.md (`git show` from their branches, in full); attempt9 +
attempt9_verification.md in full; `git show attempts/problem4-gap-g2:...attempt3_gap_g2.md`
in full (769 lines — Lemma 1.1, the four-part invariant, §6.1–6.3, Gap G2-M); attempts
10–20's headers/summaries (enough to track the staged/spectral chain's vocabulary and its
eventual RG.1–RG.4 unrealizability verdict); attempt20_realisation_obstruction.md in full;
attempt21_realizable_slice_rigidity.md in full plus **both** of its verification reports;
attempt22_sgn_from_reg.md in full plus **both** of its verification reports; and finally
attempt23_bernstein_gradient.md itself, in full, plus its two code files.

## Independent hand re-derivation (before running or reading any code)

**Lemma G.1 (the self-limiting cap).** Re-derived (i)–(iv) from Corollary S.2(iii)
(`Ẑ¹ > Ẑ²` everywhere, already twice-CONFIRMED in attempt 22) independently: with
`M := w₂ − w₁` under (SGN), `Ẑ¹−Ẑ² = 2 − Mσ`, positivity forces `Mσ < 2`; the
confinement `Ẑ_i ∈ [−2,2]`, the `ρ_gen ≥ 1+β₀χM` bound, and all three service bounds of
(iv) (`χM/ρ_gen ≤ 1/β₀`; `χΦ/ρ_gen ≤ M/(2β₀)` via `Φ≤M²/2`; `q(ρ_gen−1) ≤ 2L₁` via
`σM<2/M·M=2` — recovered independently) all check out exactly as stated.

**Lemma G.4 (closed forms of S, R).** Re-derived by implicit differentiation of (C)
independently of the note's own route: `S·ρ_gen = χ'q − 2χ(β¹−β²) + χσ(β¹w₁'−β²w₂')`,
splitting into `S₀` (bounded by `2Θ+L₁/2` via `|χ'|≤1, q≤2Θ, χ≤¼`) and
`S₁ = χ(β¹p₁−β²p₂)/ρ_gen` (bounded by Cauchy–Schwarz, `|β¹p₁−β²p₂|≤√2L₁|p|`). Re-derived
`∂ₓX̄ = q + xβ¹Ẑ¹' + (1−x)β²Ẑ²'` from scratch (using `Ẑ_i' = −2+p_i+w_iS`) and confirmed
it collapses to the note's displayed `R = q−2b_x+(xβ¹p₁+(1−x)β²p₂)+b_w·S` term-for-term,
including the non-obvious bound `|b_w| ≤ (ρ_gen−1)/χ` (re-derived via
`b_w = −xβ¹|w₁|+(1−x)β²w₂`, hence `|b_w| ≤ β¹|w₁|+β²w₂ = (ρ_gen−1)/χ`).

**Lemma G.5 (the Φ-evolution identity).** Multiplied attempt 22's Lemma W.0 (already
twice-CONFIRMED) by `w_i` and summed by hand, using `Σw_iw_i'' = ∂ₓ²Φ − Σ(w_i')²` and
`σ²Σ(w_i')² = Σp_i²`: reproduced the note's displayed identity exactly, term for term,
independently of the note's own derivation.

**Theorem G.6, case (c) — the load-bearing computation, checked hardest.** Re-derived
every one of `T₁, T₂ (split S₀/S₁), T₃ (split via R's three sub-terms), T₄` independently
from the Φ-identity and Lemma G.1/G.4's bounds, including the one step the note itself
flags as the crux — `|2Φσ(xβ¹p₁+(1−x)β²p₂)| ≤ √2L₁·σM²·|p| ≤ 2√2L₁·M|p|`, where the cap
`σM² = (Mσ)M < 2M` (Lemma G.1(i)) converts what would otherwise be a σ-weighted
*quadratic-in-M* term (the classical failure mode for a gradient-dependent diffusion)
into one *linear* in M — and confirmed the resulting M|p|-coefficient sum equals `Σ_c`
exactly (four terms: `Θ`, `2√2ΘL₁/β₀`, `2√2L₁`, `2√2L₁²/β₀` — matched against the note's
display up to reordering) and the Φ-coefficient sum equals `4C_S(Θ+L₁)+2Θ(Θ+L₁)+4Θ`
exactly. Re-derived the Young step (`ab≤¼a²+b²`) and the closure
`(C₀+C₁)Φ ≤ C₀+C₁Φ ⟹ Φ≤1` independently. Re-derived the crude bound on `K`
(`(e^{u}−1)≤u e^u`, `λ−2Θ²≥6Θ²` from `C₁≥4ΘC_S≥8Θ²`, `sup_s s²e^{−as}=4/(a²e²)`) and
reproduced `K ≤ max{1, 2/(9e²Θ²)}` exactly. **No gap, sign error, or missing term found
anywhere in this chain.**

**Boundary case (b) and case (a).** Trivial given Lemma B.1 (already twice-CONFIRMED);
confirmed `Φ_∂` is a valid upper bound at both boundary lines by construction (it is
defined as the max of the two exact boundary values, and `w₂≡0` at `x=0` / `w₁≡0` at
`x=1` make the boundary `Φ` an exact equality, not merely a bound).

**Remark G.3 (no ellipticity used).** Confirmed by re-tracing every bound in case (c):
every Young pairing uses only an *upper* bound on `σ` or `q` (`σ≤2Θχ≤Θ/2`, the cap
`Mσ<2`) — no step anywhere requires a lower bound on `σ` or `q`.

## Independent, fresh code execution (not trusting committed output)

- `python a23_bernstein_check.py S1`, fresh: **residuals `0`, `0` — PASS**, matching the
  committed output exactly.
- `python a23_bernstein_check.py S2`, fresh: **residual `0` — PASS**, matching exactly.
- `python a23_bernstein_check.py S3`, fresh (30,000 draws × 2 models): worst margins
  **`3.208546e+00` (ref) / `3.127592e+00` (quad)**, cap `2−Mσ` approached to
  `4.9e-6`/`4.9e-6` but never crossed, `ρ_gen−1−β₀χM ≥ -1e-12` — **bit-for-bit identical**
  to the committed `a23_bernstein_check_out.txt`.
- `python a23_bernstein_check.py S4`, fresh (full 3-resolution ladder for the reference
  model through τ=4, 4-resolution ladder for Q(1,3) through τ=1.5, ~3 min runtime):
  **every displayed digit in every row matches the committed output exactly**, including
  the honestly-reported under-resolution artifacts on Q(1,3) at coarse `Y` (sign
  "violations" up to `3.5e3` at `Y=10` shrinking to `9e-6` at `Y=18` — a textbook
  discretization signature, not a finding, and correctly labeled as such).
- `python a23_adversarial_probe.py` (200,000 draws, independently authored — no import
  from `a23_bernstein_check.py`, adversarial gradient-derivative alignment, mismatched-β
  families, magnitudes to 1e9), fresh, run to completion in background: **worst relative
  margin `0.991861`**, matching the note's claimed `0.9919` — the assembled inequality is
  never even approached, let alone violated.
- `grep -niE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` over the note and both new
  scripts: **clean**.

## Citation check

Independently fetched/searched arXiv:1311.6828 (Hoang–Nguyen–Phan): confirmed the paper
exists; its arXiv preprint title ("Self-diffusion and cross-diffusion equations:
$W^{1,p}$-estimates...") differs from the SIAM-published title the note cites
("Gradient Estimates and Global Existence of Smooth Solutions to a Cross-Diffusion
System", *SIAM J. Math. Anal.* 47(3) 2015, pp. 2122–2177) — confirmed via a second search
that this is the same paper's published vs. preprint title (common; not a
misattribution), same authors, same claimed content (self-diffusion in one species only —
consistent with the note's characterization that this is a *different* structure,
diffusion depending on the other component's *value* not both components' *gradients*).
Crucially, as with attempt 22, **none of the cited literature (§8.2's four references) is
load-bearing anywhere in the proof** — Theorem G.6 is fully self-contained, elementary,
and uses no external theorem; the citations are correctly scoped as "searched, found
inapplicable, not used."

## Consistency sweep against attempts 1–22

Independently re-checked §9's eight contact points against the primary texts. All check
out: attempt 22's Theorem S.1/Corollary S.2 are consumed as proven inputs, nowhere
re-derived incorrectly; Conjecture R's two-layer structure (qualitative vs. sharp-rate) is
honestly split, with only the qualitative half claimed proven; attempts 7–8's
freed-family blow-up and attempts 9–19's staged/spectral crossing are correctly identified
as living on a disjoint, provably-unrealizable operator (attempt 20 RG.1/RG.3/RG.4) that
Theorem G.6 does not quantify over; attempt 21's V.3/V.4 chain is correctly identified as
the consumer, with Corollary G.8's narrowing of what it needs (`σ∂ₓ²u ∈ L^∞`, not the
unweighted `∂ₓ²u`) verified against attempt 21's own Definition 4.1 (`û^i = σ∂ₓw_i`).

## What I did not independently complete

I did not re-run `a23_bernstein_check.py S4`'s coarsest-resolution rows as a
from-scratch reimplementation (only re-ran the committed script) — the convergence
pattern (ratios stabilizing under refinement, honest non-convergence flagged beyond
τ≈1.5 for Q(1,3)) is corroboration of a claim that does not carry any PROVEN result
(S4 is explicitly NUMERICAL, feeding only Conjecture R′, which the note leaves open). I
did not independently push Amann-type continuation theory or attempt a from-scratch
attack on the surviving Gap (REG″) of §7 — outside this round's scope.

## Verdict

**CONFIRMED.** Lemma G.1, Lemma G.4, Lemma G.5, and Theorem G.6 are all correct —
independently re-derived by hand from primary definitions before consulting any
committed algebra, and independently re-executed (all four machine guards plus a
second, independently-authored adversarial probe) to exact/bit-for-bit agreement.
Corollaries G.7–G.9 follow correctly from G.6 plus attempts 21–22's twice-CONFIRMED
results. The note's own honest boundaries are accurate: the *qualitative* half of
Conjecture R (no finite-time first-derivative blow-up; growth at most exponential) is a
theorem; the *sharp-rate* half is not proven and is correctly restated as Conjecture R′
with strong but non-load-bearing numerical support; (REG) is *not* resolved (the
surviving gap is classical continuation + the intrinsic second-derivative bound,
Gap (REG″), §7.1); Gap G2 is *not* closed; **OP-A remains open in both directions**,
exactly as attempt 23 itself concludes. Nothing in attempts 1–22 or their verifications
is refuted.

**Residual open items, carried forward unchanged, one added**: Gap (REG″) (classical
continuation + `‖σ∂ₓ²u‖_∞` bound — narrower than before this round, since the
first-derivative clause is now discharged); the sharp-rate refinement Conjecture R′
(new, numerically supported, unproven); Gap G2-M (no-bluffing propagation — still open,
still off the critical path); non-Markov equilibria; finite-separation multiplicity; the
positive-direction general-position extension (Gap G1); N ≥ 3; all of OP-B.
