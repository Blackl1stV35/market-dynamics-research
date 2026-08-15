# Problem 4, Attempt 10 — Adversarial Verification #1

**Date:** 2026-08-16. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt10_chaos_duality.md`
(commit `8219e3f`), on branch `attempts/problem4-chaos-duality` (based on
`attempts/problem4-conjugate-point`). **Verdict: CONFIRMED, with four exposition-level
corrections applied directly to the note** (no theorem statement or proof changed; all four
are prose/scope overreach or a stray citation, none load-bearing). **Nothing REFUTED. OP-A
remains open**, exactly as attempt 10 itself concludes.

This is verifier #1 of 2. I worked independently: every proof step below was re-derived by
hand from the definitions in attempts 1, 2, 7, 8, 9 (read in full, not from attempt 10's own
paraphrase), every numerical claim was re-run from the committed scripts and, for the
Walsh-chaos diagnostic, cross-checked against a freshly written, differently-implemented
version, and the literature claims were re-fetched from the primary arXiv sources rather
than trusted from the note's quotes.

---

## 0. Scope of this pass, and what I read first

Read in full before touching attempt 10: `attempt1.md`, `attempt2_symmetric_sector.md`
(Theorem A, Theorem B — the thread's only genuine multiplicity construction), `attempt7_blowup.md`
and `attempt8_nonmarkov.md` (via `git show attempts/problem4-blowup:...` /
`attempts/problem4-nonmarkov:...`, per the task's own instruction — confirmed these files are
not reachable from this branch's history, matching attempt 9's own branch-topology note in
§0 of `attempt9_verification.md`), `attempt9_conjugate_point.md` and
`attempt9_verification.md` (Theorem R.1, and its own prior CONFIRMED verdict). This gave the
full chain: attempt 2 Theorem A/B (frozen deterministic-coefficient rigidity / sharp
multiplicity) → attempt 7 Theorem 2.1/4.1/5.2 (the normalised blow-up mechanism and the
staged counterexample family, τ\*≈3.07) → attempt 8 Theorem 2.4/3.1/Corollary 2.6/Theorem 5.1
(Riccati-solution uniqueness, rigidity given a field, no-solution-in-any-class beyond τ\*,
the three-way dichotomy) → attempt 9 Theorem R.1 (the dimension-reducing bijection) and its
own numerical "leans toward case (ii)" finding, independently reproduced and extended by its
own verifier. Attempt 10 builds directly on top of this chain; I did not re-litigate anything
already CONFIRMED in rounds 1–9 except where attempt 10's own new claims depend on a specific
step of it.

Grep for `TODO|PLACEHOLDER|FIXME|NotImplemented` across `notes/problem4_kyle_back_uniqueness/`
and `research/problem4_kyle_back/a10_*.py` (plus `a9_kernel_test.py`, reused unchanged):
**clean, no matches** (the one grep hit is `attempt9_verification.md`'s own sentence
describing this exact check).

---

## 1. Theorem C (finite-chaos rigidity beyond τ\*) — CONFIRMED

This is the round's load-bearing new result, so it was attacked directly and independently,
per the task's checklist items 1–2.

**Re-derivation of Lemma C.1.** (i) is the standard fact that an adapted process with chaos
order ≤ N has an Itô integral in chaos order ≤ N+1 (kernel-support argument: an adapted
`ℱ_u`-measurable chaos-N variable has multiple-integral kernels supported on the ordered
simplex below `u`, and `∫f(u,t)h_u dB_u` appends one more, symmetrised, integration variable
— the standard one-degree shift, correctly cited to Nualart §1.1.2). (ii) is immediate
(Bochner integral of a curve valued in a fixed closed subspace stays in that subspace). Both
hold as stated; no gap.

**Re-derivation of Lemma C.2 (tensor splitting).** Independence of `B_{t1}` and the bridge
directions, the Fock-space factorisation `Γ(A⊕A^⊥)=Γ(A)⊗Γ(A^⊥)` (Janson, correctly cited),
and the resulting "coefficient function of `B_{t1}` has bounded polynomial degree" grading —
all standard and correctly stated. **CONFIRMED.**

**Re-derivation of Lemma C.3, from scratch, independently of the note's own proof.** Claim:
`g` bounded, continuous, periodic, non-constant; if `gF` agrees a.e. with a polynomial `Q`
then `F ≡ 0`. My own proof (before reading the note's, then compared): assume `F ≢ 0`. `gF`
and `Q` are both continuous and agree a.e., hence agree **everywhere** (two continuous
functions equal Lebesgue-a.e. agree on a dense set, hence everywhere). Off `F`'s finite zero
set, `g = Q/F`, a rational function of one real variable, which therefore has a genuine limit
`L ∈ ℝ∪{±∞}` as `x → +∞` (elementary degree-comparison fact); boundedness of `g` forces
`L ∈ ℝ`. Pick `x₀, x₁` with `g(x₀) ≠ g(x₁)` and a period `τ`; along `x₀+mτ`, `x₁+mτ`
(avoiding the finitely many zeros of `F`, for all but finitely many `m`), `g` is the literal
**constant** `g(x₀)`, resp. `g(x₁)` (periodicity — not merely "converges", an even cleaner
fact than the note's own phrasing), while `Q/F → L` along both as `m → ∞`; so `g(x₀) = L =
g(x₁)`, contradiction. **Matches the note's proof exactly**, up to this slightly sharper
"exactly constant, not merely converging" observation, which does not change the conclusion.
**CONFIRMED**, and I could not find a gap in either version.

**The specific multiplier `U_F(x) = −2(1/V₀(x)−1)/b`, checked against Lemma C.3's
hypotheses.** `V₀(x) = v₀(1+η cos kx)` with `0<η<1` gives `V₀ ≥ v₀(1−η) > 0` everywhere, so
`U_F` is well-defined, **bounded** (continuous on a compact period, hence bounded), manifestly
**continuous** and `2π/k`-**periodic**, and **non-constant** for `η ≠ 0` (`U_F` is a
nonconstant smooth function of `cos kx`). All four hypotheses hold exactly as needed; nothing
hidden. **CONFIRMED.**

**Re-derivation of the main proof, step by step, against the actual cited results (not the
note's paraphrase of them).**
- **Step 2** (`e(t1), δ_Y(t1) ∈ 𝒞_{N+1}`): re-derived the variation-of-constants formula for
  `e_t` directly from `(F)` at constant `(a,b,θ)` — matches attempt 2 §2 Step 1 exactly, and
  Lemma C.1(i) applied to the `d`-integral (chaos ≤N) gives chaos ≤N+1 for `e(t1)`; the
  `δ_Y(t1)` formula (integrating `(B−)` over `[0,t1]`) uses Lemma C.1 on the `s`- and
  `d`-driven pieces and Lemma C.1(ii) on the drift piece (which itself contains `e`, already
  bounded in chaos by the previous line) — chaos stays ≤N+1 throughout, no term escapes this
  bound. **Confirmed by hand.**
- **Step 3** (the multiplicative-boundary argument): re-derived independently that
  `gX = Σ_j (gF_j)(B_{t1})Ξ_j` is exactly the `Ξ_j`-decomposition of `gX` (immediate, since
  `g` depends only on `B_{t1}` and commutes with the `L²`-convergent sum), so that
  `gX = δ_Y(t1) ∈ 𝒞_{N+1}` forces, via Lemma C.2's "⟹" direction applied to `gX`, each
  `gF_j` to equal (a.e., hence — by Lemma C.3's own continuity upgrade — everywhere) a
  polynomial; Lemma C.3 then kills every `F_j`, giving `e(t1) = 0`. This uses Lemma C.2's
  "⟹" direction for **both** `X` (to get `F_j` a polynomial) and `gX` (to get `gF_j` a
  polynomial) — the task's checklist worried this might be conflated in "both directions";
  on inspection **both uses are the same direction** (characterise, don't construct), so
  there is no direction-mismatch to find. **Confirmed by hand, no gap.**
- **Step 4** (stage 1 dies): with `e(t1)=0` forced, `δ_Y(t1)=g·0=0`, `σ_Y(t1)=0` (given), the
  restriction to `[0,t1]` is *exactly* attempt 2 Theorem A's hypothesis class (deterministic
  bounded `β≥0, ᾱ≥0`, zero boundary data at both ends) — re-checked against Theorem A's
  actual statement (attempt 2 §3, re-read in full for this pass, not from attempt 10's
  restatement): matches verbatim. **Confirmed.**
- **Step 5** (stage 2 dies): this is exactly `𝒦_{t1}=\{0\}$, which is what attempt 9's
  Theorem R.1 proof itself establishes as its own internal step (via attempt 8 Theorem 3.1
  applied on `[t1,T]` against the constructed field) — re-read attempt 9's proof of R.1
  again for this pass and confirmed the citation is exact, not a stretched reading.
  **Confirmed.**

**Overall verdict on Theorem C: CONFIRMED.** I found no gap in Steps 2–5, in Lemmas C.1–C.3,
or in the hypothesis-checking for the specific `U_F`. The mechanism (a bounded-coefficient
linear FBSDE is chaos-bounded by construction; multiplying by a bounded non-polynomial
periodic function is not) is genuinely new to this thread (checked, per the task's item 4/the
note's own checklist item 7, against the FBSDE-Malliavin literature I know of — Malliavin
differentiability results for FBSDEs (El Karoui–Peng–Quenez-adjacent) address smoothness of
the solution map, not chaos-degree obstruction arguments for *uniqueness*; I found nothing in
the literature that pre-empts this specific argument, consistent with the note's own honest
"I have not seen it used" flag) and is, as claimed, the first proven no-multiplicity result
at any horizon beyond τ\* in this thread.

**What Theorem C does not do, confirmed as accurately scoped.** It is silent on the
infinite-chaos sector (genuinely open — nothing here or elsewhere in the thread excludes it),
and — after my correction in §4 below — it is now *correctly* scoped in the note's own prose
to the one staged family (Lemma 5.1/Theorem 5.2's construction), not to "all of attempt 7's
exhibited blow-up families" (see §4).

---

## 2. The adjoint linear system and the duality pairing — CONFIRMED

**Independent hand re-derivation of Theorem D.2 (drift of `S = pe + q₁δ_Y + q₂σ_Y`
vanishes).** I derived the drift of each of the three product terms from Itô's product rule
independently, before looking at the note's own six-term cancellation list:

```
d(pe):   drift = -(1/2)θ̄βps - 2ᾱq₁e + (1/2)βPd
d(q₁δ_Y): drift = -ᾱq₁s + 2ᾱq₁e + ᾱq₂d - (1/2)βPd
d(q₂σ_Y): drift = -ᾱq₂d + (1/2)θ̄βps + ᾱq₁s
```

Summing: the `(1/2)θ̄βps` terms cancel across the first and third lines, the `2ᾱq₁e` terms
cancel across the first and second, the `(1/2)βPd` terms cancel across the first and second,
the `ᾱq₁s` terms cancel across the second and third, and the `ᾱq₂d` terms cancel across the
second and third — **total exactly 0**, matching the note's claimed "six pair-cancellations"
term for term. **CONFIRMED independently, not merely by re-running sympy.**

**Independent hand re-derivation of the `P` formula in Theorem D.8's proof.** Starting from
`p = -(Uq₁+Wq₂)` (forced by pairing a field-generated primal solution against the adjoint
solution) and equating the Itô diffusion coefficients of both sides via the product rule on
`Uq₁` and `Wq₂`, then substituting `p = -(Uq₁+Wq₂)` into the resulting `-(1/2)θ̄βWp` term and
collecting `q₁,q₂` coefficients, I obtain

```
P = -V[(û + ᾱW - (1/2)θ̄βUW) q₁ + (ŵ + ᾱU - (1/2)θ̄βW²) q₂]     (V = 1/ρ)
```

— **exact, term-for-term match** with the note's displayed formula. This is the key
algebraic step of Theorem D.8's proof (the closed homogeneous linear SDE for `q` follows
immediately once `P` and `p` are both linear in `q` with bounded coefficients, and `q(t)=0`
then gives `q≡0` by the standard Itô/Grönwall argument, which I also re-checked and is
routine). **CONFIRMED.**

**Machine checks (`a10_symbolic.py`), reproduced and cross-checked against the actual cited
system.** Re-ran the script unmodified: **bit-for-bit match** with the committed
`a10_symbolic_out.txt` (all of S1, S2, S3 report residual `0` and `PASSED`). I additionally
checked, line by line, that the primal Riccati system `(Q)` hard-coded in the script (lines
143–155) matches attempt 8's actual Definition/`(Q)` **exactly**, symbol for symbol — this
matters because a symbolic "check" against a mis-transcribed target system would pass
vacuously; it does not mis-transcribe. **CONFIRMED**, and my two independent hand
re-derivations above (S1's cancellation, D.8's `P`-formula) rule out the possibility that the
sympy check is passing due to a code bug rather than a true identity.

**The involution `(Q\*) = -(Q)`, `ρ\* = ρ`.** Re-derived by direct substitution
`(m₁,m₂,m̂₁,m̂₂) = (-U,-W,-û,-ŵ)` into the note's own `(Q\*)` and confirmed it collapses to
`-u_Q, -w_Q` using exactly attempt 6 Lemma 2.2's identity `û+λU = ûV` — re-checked this
identity independently against attempt 6's own statement (via the citation in attempt 7 §1.2
(F2), which quotes it verbatim) and confirmed it is being applied correctly, not just cited.
**CONFIRMED.**

### The integrability bookkeeping (task item 5 — the note's own self-flagged weakest point)

Definition D.1's "bounded adjoint solution" and Theorem D.2's proof require the *additional*
hypothesis `δ_Y, σ_Y ∈ 𝒮²` on top of attempt 8's bare `(H4)` (which only requires
`e ∈ 𝒮²`, and leaves `δ_Y, σ_Y` merely continuous adapted) — this is a real, if narrow,
strengthening of the ambient class, and the note's own §7 correctly identifies it as the
single place a bug would most plausibly hide. I checked both places this strengthening is
actually invoked:

1. **Kernel elements** (`y ∈ 𝒦_t`, used in Corollary D.4): `δ_Y(t) = 𝔼_t[∫_t^T ᾱ(s-2e)du]`
   (zero-terminal BSDE representation) with `ᾱ` bounded, `e ∈ 𝒮²`, `s ∈ ℍ²`, `d ∈ ℍ²` — this
   is exactly the hypothesis class of the standard Pardoux–Peng a priori `𝒮²`-estimate for a
   linear BSDE with affine driver and bounded coefficients (the same estimate machinery
   attempt 2 Theorem A and attempt 8 Corollary 2.3 already use elsewhere in this thread), so
   `δ_Y, σ_Y ∈ 𝒮²` does hold for kernel elements — routine, not a new estimate, and I did not
   find a case where it could fail within `(H4)`.
2. **Field-generated solutions** (attempt 8 Lemma 2.1's output, used in Theorem D.8's own
   proof): `δ_Y = Ue`, `σ_Y = We` with `U, W` bounded (admissibility) and `e ∈ 𝒮^p` for every
   `p` (Lemma 2.1's own exponential-formula conclusion) — trivially gives `δ_Y, σ_Y ∈ 𝒮^p`
   for every `p`, in particular `𝒮²`.

Both applications in this note are covered. **My assessment: this is a genuinely minor
technicality, correctly disclosed by the note, not a gap that undermines Theorem D.8** — the
task's item 5 asked me to decide between these two readings, and after checking both concrete
use-cases by hand, the "minor technicality" reading is the correct one. A verifier should
still watch this hypothesis if the duality pairing is ever applied to a *third* class of
primal solution not covered by the two cases above (e.g. a hypothetical adjoint-side kernel
element beyond τ\*, per Corollary D.3 — the note is explicit that no such object has actually
been exhibited, so this remains a live but currently inert caveat, not a defect in what is
claimed).

---

## 3. Numerics — reproduced bit-for-bit, and independently cross-implemented

Ran all three committed scripts (`a10_chaos_walsh.py`, `a10_chaos_check.py`,
`a10_chaos_correction.py`) unmodified: **all three reproduce their committed output files
bit-for-bit** (diffed to zero). Every table entry in the note's §5 traces to real, committed,
runnable code — no "interactively run, not committed" numbers were found (see §4 for the one
dangling *filename reference*, which is a documentation slip, not a missing-backing-data
problem: the actual n=8 numbers are present, verbatim, in the two files that do exist).

**Independent, differently-implemented cross-check of the Walsh-chaos decomposition**
(per the task's explicit instruction to write independent code, not just re-run theirs).
I wrote a fresh script (`verify10_walsh_cross.py`, scratchpad) that computes the same
degree-energy profile via a **completely different code path**: instead of the committed
in-place butterfly FWHT (`a10_chaos_walsh.fwht`), I build the explicit `(2^k × 2^k)`
orthonormal Walsh matrix by recursive Kronecker product (`np.kron`) and apply it by direct
matrix multiplication. Run against the same minimal singular vectors (main and control,
`n∈{8,10}`, `L∈{1.0, L\*}`):

```
max |my_profile - their_profile| = 1.11e-16   (machine epsilon), in EVERY one of 8 cases tested
sigma_min values match to all reported digits in every case
```

This independently confirms both the bit/degree convention and the numerical finding itself
(the minimal singular direction is Walsh-degree-0 to relative energy `~3.5e-6` for the main
family, `~1.9e-9` for the control) — not merely that the committed script runs without
crashing, but that its output is correct under an unrelated implementation of the same
transform. **CONFIRMED.**

I did not additionally rebuild `a9_kernel_test.py`'s `build_M`/`PathTree` discretisation from
scratch in this pass: that machinery is unchanged from attempt 9 and was already
independently re-derived, bit-for-bit reproduced, and stress-tested (control run, `n=12`
push, near-kernel vector inspection, three-way parameter sweep) by attempt 9's own verifier —
re-litigating it here would not add information. What *is* new in attempt 10 (the Walsh-degree
decomposition layered on top of that operator) has now received its own independent
cross-implementation, above.

---

## 4. Corrections applied directly to the note

Following this project's convention (problems 16/17/18) of fixing clean, obvious issues
directly rather than only flagging them, I made four edits to
`attempt10_chaos_duality.md`, none of which touch a theorem statement, a proof, or a
numerical claim:

1. **Dangling file reference.** The header (old line 10) listed `a10_chaos_n8_out.txt` as a
   script output file; it was never created (confirmed: not in the working tree, not in the
   commit, `git log --all` finds no trace). The actual n=8 numbers referenced in §5 are
   present, verbatim, in `a10_chaos_walsh_out.txt` and `a10_chaos_correction_out.txt`
   alongside n=10 — so this was a stray filename in a list, not evidence of an uncommitted
   number. Fixed the sentence to say so instead of naming a nonexistent file.

2–3. **Scope overreach: "the only family on which the field's failure has ever been
   exhibited."** This phrase (in the round's own summary, item 1, and again in §6.1) is
   inaccurate as literally stated: attempt 7 §3/§4.4 **numerically** exhibits Markov-field
   blow-up on two *other* families (the round-6 `ᾱ = Θ((1+cos kx)/2)⁴` family and two
   "severity" families) that are Markov *throughout* — not staged — and are therefore
   **outside the scope of Theorem R.1** (which specifically needs the staged
   frozen-after-`t1` structure) and hence outside Theorem C's reach entirely. What is
   actually true, and is all Theorem C needs, is narrower: the staged family is the only one
   for which the field's failure has been **proven** (not merely observed numerically) to be
   a failure in *every* solution class (attempt 8 Corollary 2.6) — which is the specific fact
   Theorem C's proof chain uses. Reworded both occurrences to say this precisely, and added a
   corresponding correction to **R5** ("which families"), which had claimed "All of attempt
   7's exhibited blow-up families are of this type [staged]" — false as stated for the
   §3/§4.4 families. This does not change Theorem C's content (its own formal statement in
   §3.2, "Fix the staged family of §1", was already correctly scoped) — only the summary
   prose overstated the theorem's reach.

4. **Incomplete characterisation of attempt 2's Theorem B.** §0 item 2 and remark R3 both
   described Theorem B's kernel as built from "**deterministic** `d̄` (chaos ≤ 1 for every
   solution component)" and used this to draw a clean "finite-chaos resonance vs. no-kernel"
   dichotomy between Theorem B and Theorem C. This is incomplete: Theorem B **as actually
   proved** (attempt 2 §4.1's statement, "If moreover `ᾱ ≡ 0` on `I`, `d̄` may be any
   **adapted** process in `ℍ²` supported on `I`") and **as actually numerically exercised**
   (attempt 2 §4.5, "Family A with random adapted `d̄` = sgn(B_t)·1_{t≤t1}" — `sgn(B_t)` has
   an infinite Hermite/Wiener-chaos expansion, not a finite one) already contains a
   non-deterministic, plausibly infinite-chaos instance, in the special case `ᾱ ≡ 0` on the
   resonance plateau. So chaos order is *not* the invariant that separates the two
   phenomena. What genuinely does separate them, and is the substantive content the note was
   reaching for, is the **sign hypothesis**: every version of Theorem B's construction
   (deterministic or adapted) needs a sign violation (`ᾱ < 0` on positive measure) that the
   blow-up family's no-bluffing coefficients never produce, whereas Theorem C excludes the
   finite-chaos sector **under no-bluffing signs**. Reworded both passages to state the
   correct invariant; Theorem C's own statement and proof were never affected by this (they
   do not cite or depend on Theorem B's chaos order at all), only the "connecting narrative"
   in the summary and R3.

None of these four corrections change a PROVEN/NUMERICAL label, a theorem statement, or a
verdict; they are exposition-accuracy fixes of the kind this thread has made before (e.g.
attempt 2's own correction of attempt 1's Remark 8.2.3, or the branch-topology note attempt 9
added). I record them here rather than silently, per the task's instruction.

---

## 5. Literature checks (directions (d), (e)) — CONFIRMED

Independently fetched (WebFetch, HTML rendering, not the note's own quotes) rather than
trusted:

- **arXiv:2605.27684 (Qiao–Xia).** Fetched `arxiv.org/html/2605.27684`. Confirmed **Remark
  3.6** exists and reads, verbatim: *"because the resulting admissibility set (or control
  space)…is noncompact, neither existence nor the uniqueness of an optimal control can be
  guaranteed in general."* Confirmed **Theorem 3.4(i)** frames its BSDE system as *"a
  collection of convoluted fixed-point systems…for which neither existence nor uniqueness can
  be guaranteed in general."* Confirmed **no discussion anywhere in the paper of blow-up
  behaviour, small-time horizons, or well-posedness horizons** beyond the fixed terminal `T`.
  This matches the note's characterisation of §2(e) **exactly**, including the quoted
  fragments. **CONFIRMED.**
- **arXiv:2410.06090** ("Solvability of Equilibrium Riccati Equations: A Direct Approach").
  Fetched the abstract page. Confirmed the paper's own method is a Picard-iteration
  construction (sufficient-condition, not iff), confirmed no mention of a
  Riccati-blow-up/kernel transfer theorem, and — a detail the note did not mention but which
  strengthens its point — confirmed the paper's own abstract discloses that its main result
  duplicates an unpublished result by Yong, and the authors "will not publish it officially."
  This is fully consistent with, and if anything reinforces, attempt 10 §2(d)'s reading that
  the 2024–2026 literature in this specific corner offers nothing beyond sufficient
  conditions. **CONFIRMED.**
- **Kohlmann–Tang (2002), Tang (2003), Hu–Zhou (2003), Du (arXiv:1402.1483).** Not re-fetched
  this round, exactly as attempt 10 itself discloses ("as verified in round 9's literature
  check…not re-fetched") — these were independently fetched/checked in
  `attempt9_verification.md` §3 (Du fetched directly and quoted; Kohlmann–Tang, Tang, Hu–Zhou
  confirmed to exist with correct title/venue/year via secondary sources), and I re-read that
  verification's findings rather than duplicate the fetch. No red flags there either.
- **The "ScienceDirect SLQ survey"** mentioned in this task's own brief is not a specific,
  named citation in either attempt 9 or attempt 10 (grepped both notes for
  "ScienceDirect"/"survey" — no specific URL is given beyond the general phrase "recent SLQ
  surveys" in attempt 10 §2), so there was no single additional source to independently
  verify beyond what is listed above; flagging this rather than fabricating a citation to
  check.

**Verdict on the literature section: CONFIRMED**, no inaccuracy found in either newly-checked
citation.

---

## 6. What I did not (fully) verify, and why

- **The "adjoint" label's canonicity.** Definition D.1's system (A1)–(A3) is *posited*, then
  *verified* (Theorem D.2) to pair correctly with the primal system — the note does not
  derive it from a general adjoint-FBSDE construction (e.g. via Peng's stochastic maximum
  principle for FBSDEs), so in a strict sense it is a discovered conserved bilinear form
  rather than a canonically-constructed adjoint. This does not affect the correctness of any
  claim (Theorems D.2–D.8 are self-contained given Definition D.1), only whether "the
  adjoint" (definite article) is the most careful name for it; I checked that the
  forward/backward role-swap the note describes is structurally the shape a genuine FBSDE
  adjoint should have (terminal-conditioned primal components ↔ initial-conditioned adjoint
  martingales, and vice versa), which is a plausibility check, not a derivation from first
  principles. Not pursued further given the theorems themselves are unaffected either way.
- **The literature guard on Theorem C's own novelty** (checklist item 7) — I checked this
  against what I know of the Malliavin-FBSDE and polynomial-chaos-rigidity literature and
  found nothing pre-empting it, but this is a negative result from a search I could not make
  exhaustive within this pass; the note's own honest "I have not seen it used" framing is the
  correct level of confidence here and I did not find grounds to either strengthen or weaken
  it.
- **A from-scratch reconstruction of `a9_kernel_test.py`'s discretisation** — deliberately not
  repeated (see §3); it has its own, separate, already-CONFIRMED adversarial pedigree from
  attempt 9's verification, and attempt 10 does not modify it.

---

## 7. Overall verdict

**CONFIRMED**, in this project's standing vocabulary: nothing REFUTED, no proof gap found in
Theorem C or in the duality section (D.2, D.5/(Q\*), D.6/the involution, D.8) after
independent hand re-derivation of every load-bearing algebraic step (not just re-running the
committed sympy), all committed numerics reproduce bit-for-bit and the round's central new
numerical diagnostic (the Walsh-degree profile) was independently cross-implemented from a
different transform construction and matches to machine precision, and the two newly-cited
sources ([QZ] follow-up Qiao–Xia, and the 2024–2026 arXiv:2410.06090) were independently
fetched and match the note's characterisation exactly, including verbatim quotes. Four
exposition-level corrections were found and fixed directly (a stray filename reference, and
three instances of the same underlying overreach — conflating "numerically observed
elsewhere" with "the only family this theorem covers," and mischaracterising the chaos order
of attempt 2's own Theorem B) — none of which touch a theorem, a proof, a numerical result, or
the round's actual verdict.

**What this does NOT do**, exactly as attempt 10 itself says: it does not resolve OP-A, it
does not decide attempt 8 Theorem 5.1's dichotomy in general (only excludes the finite-chaos
sector for one family), it does not extend to the infinite-chaos sector (genuinely open, and
now — after my R3 correction — known to be exactly where any surviving instance of attempt
2's own Theorem B mechanism would also have to live, *if* it could ever occur under
no-bluffing signs, which nothing in this thread has ever produced), and it does not touch
`(Q3)` (path-dependent families beyond `δ₀`), the equilibrium-realisation gap (attempt 8
§5.5), attempt 2 §4.4's borderline sliver, or OP-B. **OP-A remains open**, with the region
where a counterexample could hide narrowed by a proven structural exclusion (Theorem C) on
top of round 9's numerical disfavour, exactly as attempt 10 concludes.

---

## 8. Numerics index (this verification)

| script | what it does | where |
|---|---|---|
| `verify10_walsh_cross.py` | independent re-implementation of the Walsh-degree decomposition (explicit Kronecker-product orthonormal matrix + direct matmul, vs. the committed in-place butterfly FWHT); cross-checks all 8 `(n,L,η)` combinations in the note's §5 table | scratchpad this session; logic summarised in §3 above (not committed to the repo — a verification-only cross-check script, not part of the note's own evidentiary chain) |

All other verification in this pass was hand derivation (see §1–§2) or bit-for-bit re-runs of
the note's own committed scripts (`a10_symbolic.py`, `a10_chaos_walsh.py`,
`a10_chaos_check.py`, `a10_chaos_correction.py` — all reproduce their committed `_out.txt`
files exactly, diffed to zero).
