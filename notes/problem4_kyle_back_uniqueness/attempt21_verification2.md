# Problem 4, Attempt 21 — adversarial verification #2

**Verdict: CONFIRMED.** Attempt 21's claims check out under independent re-derivation
(by hand and via a fresh, independently-written sympy script that shares no code with
`a21_symbolic.py`) and independent re-execution (fresh runs of both committed scripts,
reproducing the committed output files bit-for-bit). Nothing in attempts 1–20 is
refuted. The round's central conclusion — conditional triviality of the realizable
variational kernel — is exactly as conditional as the note says, and no step of the
argument is overclaimed relative to its own labels.

## Provenance

`git fetch --all && git branch -a --sort=-committerdate` showed
`attempts/problem4-realizable-slice` as newest, 2 commits ahead of
`attempts/problem4-realisation-gap` (`a52e697` checkpoint, `1aea591` the final note),
a genuinely new branch. Working tree clean throughout.

## What I read from primary sources, in the mandated order

attempt1.md in full (§1.3 the [QZ] system, §3 the exact difference system, §6 Lemma
6.1, §7 the reference branch/gain table, §8.5 Gap G2); attempt2 in full (the frozen
system, Theorem A); attempt7_blowup.md (via `git show attempts/problem4-blowup:...`,
read through §6, the normalised system and blow-up mechanism — background only,
attempt 21 correctly treats it as moot for this round); attempt8_nonmarkov.md (via
`git show attempts/problem4-nonmarkov:...`, read in full — Definition 1.1, Lemma
2.1/2.2, Theorem 2.4, Corollary 2.6, Theorem 3.1, Theorem 5.1's dichotomy); attempt20
in full, plus its verification #1 (CONFIRMED, independently corroborating RG.1–RG.4
and the S0/S4 reproductions — I did not re-run verification #2's contents but its
summary is consistent). I re-read attempt 20's own text directly for RG.1/RG.3/RG.4
and Definition 5.1 rather than trusting attempt 21's paraphrase (task item 1); attempt
21's characterization of the mandate (§0–§1) matches attempt 20's §7 and Definition 5.1
verbatim in substance.

## Independent re-derivation (task items 1–3)

**Theorem V.0.** Re-derived `ΔX̄`, `Δσ¹`, the forward drift, and both backward drifts
directly from attempt 1 §3's *exact* difference-system formulas
(`ΔX̄=Σ[ΔX^jθ^j+X̃^jβ^jΔẐ^j]`, `Δσ^i=ΔX^i(θ^i−X̄)+X̃^i(β^iΔẐ^i−ΔX̄)`,
`dΔY^i=−α^i(ΔZ^i−v·ΔX)dt+ΔZ^idB`) by hand, substituting the coalescence limit
`X̃^i→X^i`, `α^i→θ^i` (RG.1) at N=2, v=(1,−1). Every term matches the code's
`var_quantities` and backward-drift definitions exactly, including the freeze
specialization (`Δσ¹→(β/4)d`, the `ξ`-drift `−(κe+½θ̄βs)/2`) and the general-position
`(θ¹+θ²)/2·d` coupling RG.4 identified as lost. **Confirmed independently, by hand.**

**Theorem V.1.** Derived `p1=x(1−x)β¹`, `p2=−x(1−x)β²` from `∂Δσ¹/∂ΔZ^i` by hand
(product-rule differentiation of the `Δσ¹`/`ΔX̄` pair), giving
`ρ_gen=1−p1U¹−p2U²=1−x(1−x)(β¹U¹−β²U²)`, matched term-for-term against attempt 1 §6's
`ψ′(σ)=x(1−x)[∂²H(A₁+w₁σ)w₁−∂²H(A₂+w₂σ)w₂]` under `w_i→U^i`. Sign rigidity
`ρ_gen−1=x(1−x)[β¹(−U¹)+β²U²]≥0` under `U¹≤0≤U²`, `β^i≥0` confirmed by direct
algebra. **Confirmed independently, by hand.**

**Theorem V.2 — the load-bearing step, checked the hardest way available.** I wrote a
completely independent sympy script
(`research/problem4_kyle_back/verify21_indep_v2.py`, output
`verify21_indep_v2_out.txt`, not derived from or sharing code with `a21_symbolic.py`)
that does **not** trust the note's displayed `(Q_ℛ)` formula: it instead *solves* for the
unique `(u¹,u²)` that makes the `ξ`-coefficient of `drift(Λ^i)` vanish identically
(the actual defining property, worked from scratch), then checks the result against
the note's `(Q_ℛ)`. Residual: **0**, both components. It then reads off the resulting
`M̃` matrix by differentiating the `ξ=0` remainder in `(ν¹,ν²)` — independently, not by
copying the note's formula — and finds `M̃` is an exact **polynomial** (denominator
identically 1: no `ρ_gen` anywhere, confirming the note's "no `ρ_gen` in `M̃`" claim)
that matches the note's displayed `M̃[1,1]…M̃[2,2]` **term-for-term** after expansion.
This is a strong, from-first-principles confirmation of exactly the step the task asked
me to attack hardest. **Confirmed independently**, by a genuinely different route than
the note's own derivation.

**Proposition V.3 / Corollary V.4.** The chain-rule identities (`S=∂ₓσ`, `R=∂ₓX̄`, the
`(Q_ℛ)`-residual from the Itô drift of `w_i(t,x_t)`) were not re-derived symbolically
by me from scratch (time-bounded); I instead independently re-ran the finite-difference
checks (below) and confirm the note's own label — **PROVEN-modulo (REG), numerically
locked** — is accurate and not inflated to PROVEN anywhere in the note.

## Independent re-execution (numerics)

Fresh `python a21_symbolic.py ALL`: **bit-for-bit identical** to the committed
`a21_symbolic_out.txt` (`diff` clean), all listed residuals 0.

Fresh `python a21_quadratic_family.py CTRL MAIN` (full run to τ=8 plus the M=301
refinement, ~4 min): **bit-for-bit identical** to the committed
`a21_quadratic_family_out.txt`. Specifically reproduced independently: CTRL gain table
0.3024/0.6425/0.9714, τ*=3.0907 (matches attempt 1's committed 0.302/0.643/0.971,
3.0902); MAIN's exact cap-inactivity (`max|Ẑ^i|=2.0000<R=3` at every τ), exact
no-bluffing (`minZh1=maxZh2=0.0000` at every τ), gain crossing τ*_quad=1.7945 (coarse)
/ 1.7885 (refined), ρ_gen range `[1.00000, 1+g]` growing to 4.4961 at τ=8, and the
ID1/ID2 finite-difference residuals at τ=2,5 to the displayed digit (e.g. ID2
deep-interior 5.60e-3/5.03e-3 at τ=2, scale 3.452 — exact match).

`grep -niE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` over the note and both
scripts: no matches (one incidental `todo` dict-name in the stage dispatcher, not a
marker).

## Citation check

Independently fetched arXiv:2601.09872: confirmed title "A continuous-time Kyle model
with price-responsive traders" (Eunjung Noh), and confirmed its abstract states
"potential multiplicity of equilibria and amplification effects" under strong feedback
in a momentum/contrarian-trader model. Attempt 21's characterization ("thematic
context only... not load-bearing... different model class, no [QZ]-style
admissibility") is accurate.

## Assessment against the task's specific checks

1. **Scoping of attempt 20's mandate**: accurate, checked against attempt 20's own §7
   and Definition 5.1 directly, not attempt 21's paraphrase.
2. **Realizable-family construction (task step 2)**: Q(1,3)'s admissibility is PROVEN
   (H convex, H(0)=0, ∂H(0)=0, cap inactive with measured margin 1 — verified
   independently above); the RG.3 point ("determinism binds α, never β") is correct —
   the family's β≡1 is deterministic-but-realizable precisely because RG.3's
   obstruction is about `∂_zH` being constant on an interval of `Ẑ¹`'s support, which a
   *linear* `∂_zH` with a spatially-constant second derivative does not violate.
3. **Machinery-transfer claims**: verified structurally — Theorem V.2's Λ/ν/M̃
   construction is the direct general-position generalization of attempt 8 Lemma
   2.1/2.2/Corollary 2.3's pattern (bounded weight matrix, `Λ∈𝒮²`, BDG, backward
   Grönwall), confirmed by re-reading attempt 8 directly. The claim that a9's R.1
   reduction and a10–a19's staging/spectral machinery are unused this round is
   consistent with the note containing no invocation of any of it.
4. **Honesty**: Corollary V.4 is stated and re-stated as conditional on (REG)+(SGN)+
   branch existence throughout (§0, §5.2, §8.1); the note never claims OP-A resolved,
   G2 proven, or attempts 1–20 refuted, matching my reading of the full text.

## What I did not independently complete

A from-scratch symbolic re-derivation of Proposition V.3's PDE-chain-rule identities
(the note's own numerics, independently reproduced, are the corroboration available at
this pass); a full symbolic re-verification of attempt 20's RG.1–RG.4 beyond what its
own two (already-CONFIRMED) verifiers did — I re-read the primary statements directly
but leaned on the prior verification rounds for that layer, as the task's dependency
structure intends.

## Verdict

**CONFIRMED.** Theorems V.0–V.2 are correct, re-derived independently from primary
sources by hand and by fresh, independently-authored code (not the note's own),
including the load-bearing `(Q_ℛ)`/`M̃` cancellation, checked the hardest way available
in the time budget. Proposition V.3 / Corollary V.4 stand at exactly the label the note
gives them — PROVEN-modulo (REG), numerically locked, conditional — no more and no
less. The explicit family Q(1,3) and all its numerical claims reproduce bit-for-bit
under fresh, independent execution. No TODO/PLACEHOLDER/unimplemented code found. The
one new external citation is accurate and honestly scoped. Nothing in attempts 1–20 is
refuted. **OP-A remains open in both directions.**
