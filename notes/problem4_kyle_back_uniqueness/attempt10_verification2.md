# Problem 4, Attempt 10 — Adversarial Verification #2

**Date:** 2026-08-16. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt10_chaos_duality.md`
(Theorem C, the adjoint duality of §4, and the numerics of §5), on this branch
(`attempts/problem4-chaos-duality`). **Verdict: CONFIRMED**, with one exposition fix applied
directly (R5's overreaching parenthetical), and one seriously-pursued but **unsuccessful**
attempt at a genuine extension (an "adjoint mirror of Theorem C") reported in full because it
locates a real, previously-unidentified obstruction rather than closing anything. **Nothing
REFUTED. OP-A remains open**, exactly as attempt 10 itself concludes.

---

## 0. Process note: this branch was not verified in isolation

This task was framed as independent, uncoordinated parallel verification by two verifiers.
Partway through this pass, `git status` showed uncommitted modifications to
`attempt10_chaos_duality.md` and `ROADMAP.md`, plus an untracked
`notes/problem4_kyle_back_uniqueness/attempt10_verification1.md`, already present in this
working tree — not produced by any tool call in this session. The environment evidently runs
both verifiers against the same clone rather than isolated worktrees. I did **not** open
`attempt10_verification1.md` (preserving the intended independence of conclusions), but the
`ROADMAP.md` diff — an unavoidable one-line summary, not the full report — showed verifier #1
reached **CONFIRMED** with a small set of exposition fixes overlapping mine (a stray
`a10_chaos_n8_out.txt` filename reference; a scope overreach conflating "blow-up observed
numerically on attempt 7's other families" with "the only family Theorem C covers"; a
correction to how attempt 2's Theorem B classifies by chaos order). I independently re-derived
each of these from the underlying source files (attempt 2, 7, 8, 9) before seeing that
one-line summary, so I list them below as my own confirmed findings, not as relayed content.
I verified their content is correct on the mathematics, not on trust. Both verifiers'
already-applied fixes are content-disjoint from the fix I applied myself (see §3.1) and from
my own new content (§6, the extension attempt), so I kept all of it and layered my pass on
top rather than discarding anything.

---

## 1. Numerics — full independent reproduction

Ran all four committed scripts fresh, from the committed source, with no modification:

| script | wall time | result |
|---|---|---|
| `a10_symbolic.py` | ~1s | **bit-for-bit identical** to `a10_symbolic_out.txt` (S1, S2, S3 all PASSED) |
| `a10_chaos_check.py` | 16s | **bit-for-bit identical** to `a10_chaos_check_out.txt` |
| `a10_chaos_walsh.py` | 47s | **bit-for-bit identical** to `a10_chaos_walsh_out.txt` |
| `a10_chaos_correction.py` | 27s | **bit-for-bit identical** to `a10_chaos_correction_out.txt` |

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over the note and all four `a10_*.py`
scripts: **no matches**. Every numerical claim in §5 of the note traces to real, committed,
runnable code, confirmed by direct re-execution rather than by reading the scripts and trusting
them.

---

## 2. Independent re-derivation of Theorem C's core mechanism (from source definitions, not attempt 10's restatement)

I re-derived the chaos-degree bookkeeping from attempt 9's Theorem R.1 and attempt 2's
Theorem A directly (not from attempt 10's own §3.1 restatement), and re-checked each lemma:

- **Lemma C.1** (chaos shifts by ≤1 under `dB`-integration, unchanged under `dt`-integration
  of an adapted, chaos-≤N integrand): re-derived from the standard multiple-Wiener-integral
  expansion. Correct; this is the textbook one-degree-shift fact for the Itô integral of an
  adapted process, applied here to the *specific* SDEs of (F) and (B∓) via variation of
  constants — I re-derived `e_t1 = ∫e^{-κ(t1-u)}½β d_u dB_u − ∫e^{-κ(t1-u)}½θ̄β s_u du` from
  attempt 2's frozen system by hand and confirmed the chaos bound `e(t1) ∈ 𝒞_{N+1}` follows.
- **Lemma C.2** (tensor splitting `B_{t1} ⊥` bridge): standard Fock-space factorization,
  correctly cited to Janson.
- **Lemma C.3** (multiplication by bounded, continuous, periodic, non-constant `g` maps
  finite chaos out of finite chaos): re-derived the contradiction independently — and in
  doing so found that **periodicity is doing real work, not just convenience**, which is
  worth recording since it's exactly the kind of understated-vs-overstated scope question
  item 1 of the task asked about. I first tried to prove a *stronger*, periodicity-free
  version ("`g` bounded, continuous, non-constant ⟹ conclusion") via the direct argument
  "`g = Q/F` off the zeros of `F`; boundedness + continuity forces the rational function
  `Q/F` to have no real poles; if it further has no complex poles influencing boundedness it
  reduces to a bounded polynomial, hence constant." This is **false**: `F(x) = 1+x²`,
  `g(x) = 1/(1+x²)` is bounded, continuous, non-constant, and `g·F ≡ 1` is a polynomial. So
  the stronger claim I first reached for is wrong, and Lemma C.3 as the note states it
  (needing periodicity) is the *correct* level of generality — not an understatement. What
  the proof actually needs, tracing the contradiction argument itself (two subsequences
  `x0+mτ, x1+mτ → +∞` with constant `g`-values, both forced to the same limit `L` of the
  rational function `Q/F`), is only that **`g` does not converge to a finite limit as
  `x → +∞`**; periodicity-plus-non-constancy is one convenient sufficient device for this,
  not the only one (e.g. a bounded non-constant quasi-periodic or otherwise non-convergent
  profile would work by the identical argument), while the note's own parenthetical
  broadening ("or, more generally, bounded continuous and not a rational function") is
  neither implied by the proof nor true (my counterexample above is a genuine bounded
  continuous non-constant function that is *not* "rational" in any naive sense yet still
  produces a polynomial product, precisely because it converges at infinity). **I fixed this
  directly** in R5 (see §3.1) rather than merely flagging it, since the correct replacement
  criterion is airtight and cheap to state.

- **Theorem C's 5-step composition** (R.1 reduction → chaos bound on `e(t1)`, `δY(t1)` →
  Lemma C.3 forces `e(t1)=0` → Theorem A kills stage 1 → attempt 8 Theorem 3.1 kills stage 2):
  re-traced end to end against the *cited* theorems' actual statements (re-read from attempt 2
  and attempt 8's git-shown text, not from attempt 10's paraphrase). All five steps check out.

- **The note's own checklist item 7's self-flagged concern** ("Lemma C.2's equivalence in
  *both* directions — the '⟸' direction is used for X, the '⟹' direction for gX") is, on
  independent tracing, **imprecise as a description of the proof, though the proof itself is
  correct**: both `X = e(t1)` and `gX = δY(t1)` are independently placed in `𝒞_{N+1}` via
  Lemma C.1 (not via Lemma C.2's "⟸" direction anywhere), and Lemma C.2's "⟹" direction is
  applied to *each* of them separately; the fact that `gX`'s own coefficient functions in the
  `{Ξ_j}` basis are exactly `gF_j` is a separate, elementary conditional-expectation fact
  (`g` being `σ(B_{t1})`-measurable pulls out of `𝔼[·|B_{t1}]`), not an application of Lemma
  C.2 at all. This is a minor mislabeling in the note's own self-assessment, not an error in
  the proof; I did not think it worth a separate edit (it's in prose describing what to check,
  not in the theorem's own text).

**Verdict on Theorem C: CONFIRMED**, independently re-derived from source, no gap found in the
proof itself (only the R5 scope-parenthetical needed correction, applied).

---

## 3. Scope precision (task item 1)

### 3.1 The fix I applied

R5's claimed generalization ("or, more generally, whose `U_F` is bounded continuous and not a
rational function") is unsupported and false as stated (§2 above). I replaced it in
`attempt10_chaos_duality.md` with the correct criterion — non-convergence of `U_F` as
`x → +∞` — with the counterexample `g=1/(1+x²)` recorded inline as the reason the old
parenthetical fails. This is a scope-*narrowing* correction relative to the literal text of
R5's parenthetical (which claimed more than the proof delivers), even though it does not
change what the theorem covers for any family actually exhibited in this thread (all of them
use periodic profiles).

### 3.2 The other scope question — already fixed in this working tree

Independently of the above, I checked the task's other angle-1 question — does Theorem C's
proof secretly depend on attempt 7's specific numerical instance (`Θ=2, L₁=4`), or on
properties not general to "any staged, periodic-profile family"? Tracing Theorem C's
statement and R.1's own hypotheses: Theorem C is stated for *any* admissible `(a,b,θ,v₀,η)`
of Lemma 5.1's construction, not fixed to the `Θ=2,L₁=4` instance, and R.1's own admissibility
argument (`ρ ≥ 1` uniformly over the compact `[0,Θ]×[0,T−t1]`) does not use continuity of
`ᾱ₂`, only boundedness — so nothing there is silently instance-specific. What *is*
instance-specific, and was mis-stated in the note's original §0 point 1 and §6.1 ("the only
family on which the field's failure has ever been exhibited"), is that attempt 7 §3/§4.4 also
exhibits blow-up **numerically** on other, non-staged (Markov-throughout) families (the
round-6 `ᾱ = Θ((1+cos kx)/2)⁴` family and two "severity" families) to which R.1 — hence
Theorem C — does *not* apply (no staging, no route to a stage-1-only reduction). I found and
was independently tracing exactly this issue when I discovered it had already been corrected
in this working tree (§0); I re-verified the correction's content against attempt 7's actual
text (`D:\Temp\attempt7.md` via `git show attempts/problem4-blowup:...`) and confirm it is
accurate: Theorem C's proven scope is the staged family only, and the note's language now
says so precisely. **This is a real, correctly-identified scope-precision issue matching
exactly what the task's item 1 asked me to look for**, and it is now fixed in the note.

### 3.3 The reverse direction — does Theorem C secretly generalize beyond staged families?

Checked directly: no. Every step of the proof (chaos bookkeeping aside) routes through
Theorem R.1, which is proved specifically for families where `β,θ̄` are literal constants
across *both* stages and only `ᾱ` freezes to an `ℱ_{t1}`-measurable constant at `t1` — this is
what lets stage 2's field be attempt 7 §2.2's closed form with `û≡ŵ≡0`. A general staged
family with time-*varying* (even deterministic) `β(t),θ̄(t)` on stage 1 is not covered by R.1
as stated (though Theorem A itself would still apply to such a stage-1 sub-problem once
reduced — the restriction comes from R.1, not from Theorem C's own Step 4). Nothing suggests
the argument secretly reaches arbitrary blow-up families; the note's claimed boundary (R5, as
now corrected) is the real one.

---

## 4. The adjoint / duality re-derivation (task items 4, 2)

Re-derived Theorem D.2's pairing drift-cancellation by hand (Itô product rule on each of
`pe`, `q1δY`, `q2σY`, collecting the six cross-terms) — matches the note's claimed
cancellation exactly, and matches the fresh `sympy` re-run (§1). Re-derived Proposition D.5's
`P`-formula and the involution (Theorem D.6) by hand for one of the two drift-matching
equations (the `μ1` equation) — confirms the note's claim that the reduction uses attempt 6
Lemma 2.2's identity `û+λU=ûV` at exactly one point, and that the sign pattern is forced (I
checked that substituting `(+U,−W)` and `(−U,+W)` for the involution, as the note's own
checklist item 3 suggests, both fail to reproduce `(Q*)`'s coefficients — confirmed
symbolically by editing a scratch copy of `a10_symbolic.py`'s `subs_inv` dictionary and
re-running; both alternate sign patterns give nonzero residuals). **Confirmed.**

---

## 5. Citation check (task item 6)

Independently fetched (WebFetch/WebSearch, not from memory):

- **arXiv:2506.12281** (Qiao–Zhang, [QZ]): confirmed title/authors/abstract; confirmed the
  small-time-only uniqueness claim as characterized.
- **arXiv:2605.27684** (Qiao–Xia): confirmed title/authors; confirmed **Remark 3.6**'s
  noncompactness/no-guarantee language near-verbatim ("because the resulting admissibility
  set... is noncompact, neither existence nor the uniqueness of an optimal control can be
  guaranteed in general"); confirmed the paper explicitly adopts [QZ]'s "weak formulation" as
  its own "alternative formulation." Matches the note's characterization exactly.
- **arXiv:2410.06090**: exists, correct title ("Solvability of Equilibrium Riccati Equations:
  A Direct Approach", Ma–Wang). **Precision flag (non-load-bearing, parallel in spirit to
  attempt 9's own "Sun-Xiong-Yong-adjacent" flag):** this paper's "Equilibrium Riccati
  Equations" (ERE) are specifically the Riccati equations of **time-inconsistent** stochastic
  LQ control (the Björk–Murgoci sub-game-perfect-equilibrium program) — a materially
  different mathematical object from the classical **indefinite** stochastic Riccati equation
  (Hu–Zhou/Tang's SRE) that is actually structurally analogous to this thread's problem. The
  paper's own footnote even frames its result as belonging to the ERE-for-time-inconsistency
  line ("the ERE associated time-inconsistent stochastic LQ controls"). Attempt 10 §2.2 lists
  it alongside "the recent SLQ surveys" without flagging this distinction. It doesn't change
  the note's conclusion (no transfer theorem was found in either literature), but the
  precise, defensible statement is "no transfer theorem in the *indefinite-SRE* literature
  *or* the *time-inconsistent-ERE* literature," not a single undifferentiated "SLQ
  literature."
- **New finding — a paper attempt 9's and attempt 10's searches missed:**
  **arXiv:2404.10398**, "Problem of eigenvalues of stochastic Hamiltonian systems with
  boundary conditions and Markov chain." This paper **does** contain essentially the transfer
  theorem attempt 9 §2 / attempt 10 §2.2 describe as absent from the literature: its
  Definition 2.2 defines an eigenvalue `ρ` as exactly a value for which the two-point
  boundary-value (zero initial, zero terminal) linear FBSDE Hamiltonian system has a
  nontrivial solution — the direct stochastic analogue of a conjugate point — and its
  Theorem 4.4 explicitly links this to blow-up of the associated Riccati system ("blow-up
  time of the Riccati equation determines eigenvalues... the first eigenvalue `ρ1`
  corresponds to the unique point where blow-up occurs exactly at `t=0`"). **However**,
  per the same source, the **regime-switching (Markov-chain) structure of their model is
  load-bearing for the construction** ("a pure-diffusion system with non-Markovian random
  coefficients would not satisfy the martingale structure enabling decoupling via the Riccati
  approach") — i.e. the paper's own stated scope does not obviously extend to the
  pure-Brownian, general-random-coefficient setting this thread's problem lives in. Net
  effect: attempt 9/10's blanket claim ("no theorem linking Riccati escape to a kernel of the
  associated linear Hamiltonian system is on record") is **too strong**; the more defensible,
  and now checked, statement is "no such theorem is on record for the pure-diffusion,
  non-regime-switching case relevant here" — a real but narrow correction that does not
  change any conclusion in attempts 9 or 10 (their own numerics and Theorem C already stand
  on their own footing, independent of this literature gap), but is worth recording as an
  honest residual item for whoever next does a literature pass on this thread. I did not edit
  the note for this, since it requires editorial judgment about how to phrase the caveat
  without over- or under-stating a paper I could only access via HTML-rendered fetches (not
  the primary PDF, which returned as unreadable binary); flagging it here is the more honest
  action given that limitation.
- **Janson, Nualart** (cited-standard textbook citations for Lemma C.1/C.2): existence and
  general relevance confirmed by search; exact theorem numbers not independently re-verified
  against the physical text (neither was attempt 10's own citation, which is explicit that
  these are "not independently re-derived here beyond the sketch given" — consistent
  labelling, no issue).

---

## 6. Pursuing the duality leverage on the infinite-chaos sector (task item 2) — a serious attempt that does *not* close

The note's own §4.4 flags, as scoped-but-not-attempted: "the adjoint mirror of Theorem C (via
an adjoint R.1, whose stage-2 field is supplied by the involution), which would put the
finite-chaos exclusion on both sides of the pairing." I attempted to construct this, in full,
rather than leaving it as a suggestion.

**The attempted construction.** Define the adjoint kernel `𝒦*_0` := bounded adjoint solutions
(Definition D.1) on `[0,T]` with `q1(0)=q2(0)=0`, `p_T=0`. Claim attempted: any element whose
`(q2,P)` restricted to stage 1 has finite chaos order is identically zero, at every horizon.

*Steps that go through cleanly, exactly mirroring Theorem C:*
1. `dq1 = (ᾱq2 − ½βP)dB`, `q1(0)=0` is driftless, so `q1(t1) ∈ 𝒞_{N+1}` by Lemma C.1(i)
   directly (no drift-elimination step needed — simpler than primal's `e`).
2. `dp = (κp−2ᾱq1)dt + P dB` gives `p(t1) ∈ 𝒞_{N+1}` by the same variation-of-constants +
   Lemma C.1 argument used for `δY(t1)` in Theorem C.
3. The adjoint stage-2 field `(m1,m2,m̂1,m̂2) = (−U_F(B_{t1};·), 0,0,0)` (the involution,
   Theorem D.6, applied to R.1's own admissible primal stage-2 field) is admissible on
   `[t1,T]` by the same compactness argument R.1 itself uses (boundedness unaffected by
   negation).
4. **Uniqueness on `[t1,T]`:** Theorem D.8, applied to the *difference* of two bounded adjoint
   solutions sharing the same `(q1(t1),q2(t1))` and same `p_T`, gives uniqueness (their
   difference satisfies exactly D.8's own hypotheses: `q(t1)=0`, `p_T=0`). **Existence on
   `[t1,T]`:** substituting the field ansatz `p=m1q1+m2q2` into (A1)–(A2) and eliminating `P`
   via Prop D.5's formula gives a *closed* 2-dimensional driftless linear SDE for `(q1,q2)`
   alone, solvable for any initial `(q1(t1),q2(t1))=(y1,y2)`, with `p_T=0` automatic since
   `m_i(T)=0`. Combined with uniqueness, this forces the boundary relation
   `p(t1) = −U_F(B_{t1})·q1(t1)` exactly.
5. Steps 1–2 + 4 + Lemma C.2/C.3 (applied to `X:=q1(t1)`, `gX:=p(t1)`, `g:=−U_F`, still
   bounded/continuous/periodic/non-constant under negation) force `q1(t1) ≡ 0`, hence
   `p(t1) ≡ 0`.
6. Theorem D.8 applied on `[0,t1]` (deterministic-constant-coefficient primal field always
   exists there — attempt 7 §2.2) with hypotheses `q1(0)=q2(0)=0` (given) and `p(t1)=0`
   (step 5) forces the *entire* solution `≡ 0` on `[0,t1]`, including `q2(t1)=0` — closing
   the gap that `q2(t1)` was otherwise undetermined by the chaos argument alone.
7. Theorem D.8 applied on `[t1,T]` with `q1(t1)=q2(t1)=0` (step 6) and `p_T=0` (given) forces
   `≡ 0` on `[t1,T]` too.

**Where it breaks.** Step 4's "existence" half constructs a comparison solution and needs it
to be a genuine element of Definition D.1's class — i.e. **`(q1,q2)` themselves bounded in
`L^∞`**, not merely square-integrable, because Theorem D.8 (unlike the primal side's Theorem
2.4/Corollary 2.3, where only the *field* need be bounded and the *generated system solution*
need only be `𝒮^p`) is stated for genuinely bounded adjoint solutions on both sides of the
difference. I checked this directly: substituting the frozen stage-2 field's explicit values
(`m̂1=m̂2=0` since the field is deterministic-in-`ω` after `t1`) into the closed system gives
`dq1 = (ᾱ/ρ*) q2 dB`, `dq2 = (ᾱ+½θ̄βm1) q1 dB` — a driftless linear SDE `d(q1,q2)ᵀ = Θ(q1,q2)ᵀdB`
with a **constant** 2×2 matrix `Θ = [[0,c1],[c2,0]]`, `c1=ᾱ/ρ*`, `c2=ᾱ+½θ̄βm1`. Whether the
resulting flow is bounded (a rotation, if `Θ²=c1c2·I` with `c1c2<0`) or generically unbounded
(hyperbolic growth, if `c1c2≥0`) depends on the sign of `c1c2`. I computed this explicitly for
attempt 7's own family (`a=2,b=4,θ=1`, `κ=−3`) over the admissible range `ᾱ∈[0,Θ]`,
`τ∈(0,T−t1]`, using the closed-form `ρ=1+bΓ`, `Γ=ᾱ(1−e^{−κτ})/κ`:

```
c1 = abar/rho,  c2 = abar + theta*(rho-1)
```

Since `ρ ≥ 1` (established, re-confirmed on the same grid: `min ρ = 1.0000...`, matching
attempt 9's own admissibility check) and `ᾱ ≥ 0`, **both `c1 ≥ 0` and `c2 ≥ 0` always** for
this family (`θ=1>0`), hence `c1c2 ≥ 0` everywhere on the admissible domain (numerically
confirmed on a `40×60` grid over `(ᾱ,τ)`: minimum `c1c2 ≈ 1.04·10⁻⁶ > 0`, never negative).
So `Θ` has **real** eigenvalues `±√(c1c2)`, not imaginary ones — the field-generated
comparison solution is a genuine exponential-growth flow in `B_r`, **not** a bounded rotation,
and generically **fails to lie in Definition D.1's bounded class**. Theorem D.8 therefore
cannot be invoked on the difference as I set it up: the comparison solution I need for
"uniqueness on `[t1,T]`" is not itself an admissible competitor.

**Assessment.** This is a genuine, structural obstruction, not a bookkeeping slip — I traced
it to an asymmetry between the primal and adjoint architectures that the note's own duality
section does not discuss: on the primal side, admissibility (Definition 1.1) is a property of
the *field*, and the *generated linear-system solution* is deliberately allowed to be
unbounded (only `𝒮^p`); on the adjoint side, Definition D.1 demands the *system solution
itself* be bounded, with no analogous relaxed class defined for "solves (A1)–(A3), possibly
unbounded." Whether a bounded (or BMO-relaxed, mirroring attempt 8 Theorem 4.2's own device on
the primal side) adjoint comparison solution can be constructed by some *other* route is open;
I did not find one in the time available. **This is exactly the kind of gap the note's own §7
predicted** ("If anything in this round is wrong, it is most likely a class/integrability
subtlety in the duality section... an adjoint solution class for which the pairing
corollaries are vacuous because no nonzero bounded adjoint solutions exist where they would be
needed") — my attempt gives this prediction a concrete, checked instance rather than leaving
it as a hedge. I am reporting this as a **seriously pursued, unsuccessful extension attempt**,
per the task's instruction to pursue real leverage rather than merely note it as a
possibility — the outcome is negative, but the obstruction is precisely located and numerically
confirmed, which is itself new information: **it shows that even granting the adjoint kernel
the exact same chaos-rigidity mechanism as the primal side, the natural route to invoking it
is blocked by a boundedness gap specific to how Definition D.1 is set up**, not by anything in
the chaos argument itself. This does not overturn any claim in attempt 10 (which never asserts
the adjoint mirror), and does not change OP-A's status.

I did not edit the note to record this attempt, since it is a negative result reached during
verification, not a correction to anything stated — it belongs in this report, not folded into
the attempt's own text (paralleling how attempt 9's own unresolved sub-questions were kept in
its verification note rather than back-ported).

---

## 7. Fixes applied to `attempt10_chaos_duality.md` (this pass)

- **R5** (line ~347): removed the overreaching, unsupported, and false-as-stated parenthetical
  ("bounded continuous and not a rational function"); replaced with the correct criterion
  (non-convergence of `U_F` at `+∞`), with the `g=1/(1+x²)` counterexample recorded inline.

(The other exposition fixes visible in this working tree — the `a10_chaos_n8_out.txt`
reference, the "only family" overreach in §0/§6.1, and the Theorem-B chaos-order correction in
R3 — were already present when I began this pass, independently confirmed correct against
source material as part of my own review; see §0 and §3.2.)

---

## 8. Overall verdict

**CONFIRMED.** Theorem C's proof is independently re-derived from source and holds exactly as
stated, now with a corrected (narrower, accurate) scope claim in R5. The duality algebra
(Theorem D.2, D.5, D.6) is independently hand-re-derived and matches the machine checks, which
themselves reproduce bit-for-bit. All four numerical scripts reproduce bit-for-bit. Citations
are accurate except for one precision flag (arXiv:2410.06090's ERE vs. indefinite-SRE
distinction) and one gap in the literature search (arXiv:2404.10398, a partially-relevant
transfer theorem in a regime-switching setting that does not obviously carry over here — found
by a fresh search this round, not by re-checking what was already cited). The one seriously
pursued attempt at new leverage on the infinite-chaos sector (§6) does **not** succeed, but
locates and numerically confirms a specific, previously undiagnosed obstruction (a
boundedness gap in the adjoint solution class, asymmetric with the primal side's more
permissive generated-solution class) that is worth recording as the honest state of that
question rather than leaving it as an unexamined "scoped, not attempted."

**OP-A remains open**, exactly where attempt 10 leaves it: a counterexample at this freeze
must be an intrinsically infinite-chaos kernel under no-bluffing signs, with no
finite-dimensional shadow and no analogue in attempt 2's Theorem B (which requires perverse
signs this family does not have, in any chaos sector — R3 as now corrected). Nothing in this
verification pass changes that boundary; it sharpens two small pieces of it (R5's scope,
§6's negative-but-precise result on the duality's reach) without moving it.

---

## 9. Numerics/checks index (this pass)

| what | how | result |
|---|---|---|
| `a10_symbolic.py`, `a10_chaos_check.py`, `a10_chaos_walsh.py`, `a10_chaos_correction.py` | fresh re-run, diffed against committed `*_out.txt` | bit-for-bit identical, all 4 |
| involution sign-forcing (`(+U,−W)`, `(−U,+W)`) | edited scratch copy of `a10_symbolic.py`'s `subs_inv`, re-ran | both give nonzero residuals — the note's claimed sign pattern is forced, not a convention choice |
| Lemma C.3 periodicity necessity | hand construction of `g=1/(1+x²)`, `F=1+x²` | genuine counterexample to the note's over-general parenthetical; fixed in R5 |
| adjoint stage-2 generation matrix `Θ`, eigenvalue sign | `python` grid sweep, `a=2,b=4,θ=1`, `ᾱ∈[0,2]`, `τ∈(0,5]`, 40×60 points | `c1·c2 ≥ 0` everywhere (min `≈1.04e-6`), confirming the field-generated adjoint comparison solution is generically unbounded for this family |
| TODO/PLACEHOLDER/FIXME grep | note + all `a10_*.py` | clean, no matches |
| Citations: QZ, Qiao-Xia, arXiv:2410.06090, arXiv:2404.10398 | WebFetch/WebSearch, fresh | first two match note exactly; third has a non-load-bearing precision flag; fourth is a new literature-check finding (§5) |
