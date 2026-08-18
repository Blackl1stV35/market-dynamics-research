# Problem 4, Attempt 21 — adversarial verification #1

**Verdict: CONFIRMED.** Attempt 21 does not resolve OP-A and does not claim to. Its
actual claims — (V.0) the exact general-position variational system at a single [QZ]
equilibrium, closed form; (V.1) its decoupling weight ρ_gen = 1 − ψ′ equals attempt 1
Lemma 6.1's consistency-map derivative, ≥ 1 under belief-monotonicity; (V.2) rigidity
against arbitrary path-dependent competitors given an admissible field, self-contained;
(V.3) the equilibrium's own gradient field solves the general-position Riccati system,
modulo a named regularity hypothesis (REG); (Corollary V.4) conditionally (REG + sign
propagation + branch existence), the realizable-slice kernel is trivial at every
horizon — all check out under independent hand re-derivation and independent, fresh
code execution. Nothing in attempts 1–20 is refuted; the note is explicit and correct
that Corollary V.4 is conditional, not a theorem, and OP-A remains open in both
directions.

I read, in the mandated order, from primary sources: attempt1.md (§1.3 the [QZ]
system, §3 the exact difference system, §6 Lemma 6.1, §7/§8.5), attempt2 (the frozen
system, Theorem A), attempt7_blowup.md and attempt8_nonmarkov.md (fetched via `git
show` from their branches, in full), attempt9_conjugate_point.md +
attempt9_verification.md (in full), the summaries of attempts 10–19 (enough to confirm
what machinery exists and what attempt 21 claims does/doesn't transfer), and
attempt20_realisation_obstruction.md **in full**, including both of its verification
reports, before touching attempt 21's own text — treating attempt 21's characterization
of attempt 20 as a claim to check, not ground truth.

## Branch / provenance

`git fetch --all && git branch -a --sort=-committerdate` shows
`attempts/problem4-realizable-slice` as the newest `problem4-*` branch, 2 commits ahead
of `attempts/problem4-realisation-gap`'s tip (`beed0d4`, attempt-20-verification-1).
`git diff --stat` confirms exactly 5 new files (the note, two scripts, two output
files), nothing else touched. This is a genuinely new branch and commit, not a
relabeling.

## What I independently re-derived by hand from primary sources

- **Task-scoping (attempt 20 §7, Definition 5.1, RG.1–RG.4), re-read directly, not
  attempt 21's paraphrase.** Confirmed attempt 21's opening characterization is
  accurate: a20 §7.1's four-step roadmap (base branch; linearized operator `𝐋_T` in
  class ℛ; Fredholm/transversality; Lyapunov–Schmidt), a20 §7.2's naming of the
  chaos/Hermite grading as "the plausible survivor" for the (then-hypothetical)
  random-coefficient spectral problem, and Definition 5.1's exact (C1)–(C4) — all match
  what attempt 21 says they say.
- **Theorem V.0's algebra**, re-derived independently from attempt 1 §3's *primary*
  difference-system formulas (not the coalescence already spelled out in attempt 20),
  substituting RG.1's `α^i → θ^i`, `X̃^i → X^i`, and `σ̃^i → σ` (the equilibrium's own
  posterior diffusion — the one substitution RG.1 doesn't spell out for σ̃ but which
  follows by the same continuity argument applied to `σ̃^i = X̃^i(1−X̃^i)(θ̃^1−θ̃^2)`).
  Independently derived `p₀ = ∂Δσ¹/∂ξ = (θ¹−X̄) + x(−2β¹−r₀)`, `p₁ = x(1−x)β¹`,
  `p₂ = −x(1−x)β²`, `r₁ = xβ¹`, `r₂ = (1−x)β²` by direct partial differentiation of the
  displayed `Δσ¹`, `ΔX̄` — all match the note's V.1 display exactly. Independently
  computed `det(I−U⊗p) = 1 − U¹p₁ − U²p₂ = 1 − x(1−x)(β¹U¹−β²U²)` and confirmed this
  equals `1 − ψ′` from attempt 1 §6's own `ψ(σ) = x(1−x)[∂H(A₁+w₁σ)−∂H(A₂+w₂σ)]` with
  `w_i → U^i` (differentiate in σ: `ψ′ = x(1−x)[w₁∂²H(z₁) − w₂∂²H(z₂)]`, exactly the
  claimed identification). The freeze specialization (x=½, θ¹=−θ²=θ̄, β¹=β²=β) was
  hand-checked against attempt 2 §1.1's own displayed `ΔX̄ = (θ̄−β)e+½βs`,
  `Δσ¹ = ¼βd`: both match term-for-term.
- **The sign fact** `ρ_gen − 1 = x(1−x)[β¹(−U¹)+β²U²] ≥ 0` under `U¹≤0≤U²`, `β^i≥0`:
  immediate from the displayed decomposition, checked by hand.
- **Theorem V.2's proof architecture**: re-derived the Itô/BDG/backward-Grönwall energy
  argument on `Λ = ΔY − Uξ` from scratch (the same pattern as attempt 5 Theorem 5.3 /
  attempt 8 Theorem 3.1/Lemma 2.1, both independently re-verified in prior rounds of
  this thread), confirming: `Λ_T = 0` uses only `U^i_T = 0` (part of field
  admissibility) times *any* `ξ_T`, not `ξ_T = 0`; boundedness of `S, D^i, R, M̃,
  (I−U⊗p)^{-1}` follows from the stated bounds (`|θ^i|≤Θ`, `β^i∈[0,L₁]`, `x∈[0,1]`
  automatic; `U,û∈L^∞`; `ess inf ρ_gen ≥ ρ₀>0`); the final forward closure (`dξ =
  ξ[S dB − (SX̄+σR)dt]`, `ξ₀=0 ⟹ ξ≡0`) is a standard homogeneous linear-SDE argument.
  No gap found.
- **RG.1–RG.4 and Definition 5.1**, re-confirmed directly against attempt 1 §3 (already
  independently re-derived by two prior verifiers of attempt 20; I re-checked the
  diagonal-collapse mean-value-theorem step and the `δ_Y`-drift expansion
  `−[(θ¹−θ²)/2·s + (θ¹+θ²)/2·d − (θ¹−θ²)e]` myself and it matches).
- **Citation check**: fetched arXiv:2601.09872 directly. Confirmed title ("A
  continuous-time Kyle model with price-responsive traders"), confirmed the abstract's
  own language — "For stronger feedback, the model generates rich dynamics, including
  potential multiplicity of equilibria and amplification effects" — matches attempt
  21's characterization exactly, and confirmed it is a different (momentum/Kalman)
  model class, correctly flagged as thematic-only, not load-bearing.

## Independent code execution (fresh, not trusting committed output files)

- `python a21_symbolic.py ALL`, fresh: **every** residual (S1(a)–(d), S2(a)–(d),
  S3(a)–(c), S4) printed **identically 0** (the one stochastic check, S4's 2×10⁵-draw
  grid, uses a fixed seed and reproduced `min ρ_gen = 1.000000951446106` bit-for-bit).
  `diff` against the committed `a21_symbolic_out.txt`: **empty** (exit 0).
- `python a21_quadratic_family.py CTRL`, fresh: reproduced gain(1/2/3) =
  0.3024/0.6425/0.9714 (committed attempt 1 §7.1: 0.302/0.643/0.971) and
  τ\* = 3.0907329991336017 (committed 3.0902) — matches the note's own CTRL claim
  exactly.
- `python a21_quadratic_family.py MAIN`, fresh (~3m45s, M=201→301 refinement + ID1/ID2
  at τ=2,5): reproduced, digit-for-digit against the committed output: no-bluffing
  exact at every τ (min Ẑ¹=0=max Ẑ²), belief-monotonicity exact, cap margin exactly
  1.0 (max|Ẑ^i|=2.0000<R=3) at every τ tested, ρ_gen∈[1.00000, 1+g] at every τ
  (e.g. τ=8: max ρ_gen=4.4961=1+3.4961=1+gain, exact), gain crossing
  τ\*_quad=1.7945005864046872 (M=201) refining to 1.7885341320633636 (M=301) — matches
  the note's "1.7945 coarse / 1.7885 refined" exactly. ID1 at τ=2/5: rel error
  1.5e-3/3.3e-3 — matches note exactly. ID2 deep-interior at τ=2/5: 5.60e-3/5.03e-3 and
  6.87e-3/6.14e-3 — matches note exactly. Content of both runs matches the committed
  `a21_quadratic_family_out.txt` line-for-line (the only `diff` discrepancies are
  cosmetic separator-line offsets from invoking CTRL/MAIN separately vs. together).
- Grepped the note and both new scripts for `TODO|PLACEHOLDER|FIXME|NotImplemented`:
  clean (the only hits are the Python dict variable name `todo` in the stage dispatcher,
  not a marker).

## Assessment against the task's five checks

1. **Task-scoping accuracy** (re-read attempt 20's own §7/Def. 5.1 directly): accurate,
   detailed above.
2. **Realizable-family construction claim** (V.0 against attempt 1 Def. 1.1 / a20 Def.
   5.1): checked — V.0 is Definition 5.1's (C1)–(C4) made concrete, term-for-term, with
   every coefficient bound automatic (not assumed); confirmed by independent hand
   derivation and machine re-execution above.
3. **Machinery-transfer claims** (a10–a19): attempt 21 claims *only* the pre-a9
   architecture transfers (a1 Lemma 6.1 → V.1; the a2/a5/a8 verification pattern → V.2)
   and that none of a9's staging, a10–a12's chaos grading, or a13–a19's spectral chain
   is needed on the Markov slice. I independently confirmed both positive transfer
   claims are correct (V.1 = ψ′ exactly; V.2 = the a5/a8 energy pattern exactly,
   re-derived by hand) and found no claim that any a9–a19-specific machinery
   transfers — so there is nothing further to check on that front; the honest-negative
   claim ("not needed") is consistent with what the note actually uses.
4. **Honest partial-progress reporting**: Corollary V.4 is labeled conditional
   throughout (§0, §5.2, §8.1 all say so explicitly); the three conditions (REG), (SGN),
   branch existence are named as exactly Gap G2, unchanged in status from attempt 1 §8.5
   twenty rounds ago; the note explicitly reconciles this with attempt 20 §6's D1 result
   (different operator — D1 is not in class ℛ, so V.2 does not apply to it, no
   contradiction). I traced this reconciliation and found it correct: D1's frozen/staged
   construction fails RG.3/RG.4 by design, so its forward equation is not (VF) and V.2's
   hypotheses are simply about a different object.
5. **Citation check**: done independently above (arXiv:2601.09872), matches.

## What I did not independently complete

I did not re-run the debug trail of the disclosed factor-2 ID2 stencil bug (the note
says it was found and fixed before commit; since I only re-ran the *committed* script
and it reproduced the committed output exactly, I have no way to independently
reproduce the *broken* version — this is inherent to verifying a bug-fix after the
fact, not a gap in the current code). I did not push the ID1/ID2 finite-difference
resolution higher than the committed M=201/301 (the note itself flags this as the
natural follow-up, checklist item 4); the current relative errors (1.5e-3–3.3e-3 for
ID1, ~5e-3–7e-3 deep-interior for ID2) are consistent with genuine finite-difference
truncation at this grid (increasing differentiation order — S3's ID2 needs a third
x-derivative by repeated central differences), not with a wrong identity.

## Verdict

**CONFIRMED.** Theorems V.0–V.2 are correct and independently re-derived from primary
sources and independently re-executed to bit-for-bit agreement (V.0–V.2's symbolic
checks) or exact digit agreement (V.3's numerical corroboration, the Q(1,3) branch).
Proposition V.3 and Corollary V.4 are correctly and consistently labeled conditional
(PROVEN-modulo (REG); conditional on (REG)+(SGN)+branch existence respectively), and
the note nowhere overclaims OP-A resolved, G2 proven, or attempts 17–20 refuted. The
"reversal" reading (realizability does not merely fail to repair the a17–a20 crossing,
it conditionally removes it) is logically consistent with, and does not contradict,
attempt 20 §6's D1 result, because V.2 and the D1 frozen construction are theorems
about two different, disjoint operators (class ℛ vs. the frozen/staged class RG.3/RG.4
already proved disjoint from ℛ). Nothing in attempts 1–20 or their verifications is
refuted. OP-A remains open in both directions, exactly as attempt 21 itself concludes.

**Residual open items, carried forward unchanged**: Gap G2 ((REG)+(SGN), now the
*only* gap on the Markov-realizable counterexample side); non-Markov equilibria
(existence unknown); finite-separation multiplicity (no tool); the positive
(uniqueness) direction's general-coefficient extension (attempt 1's Gap G1, still
untouched in general position); all of OP-B.
