# Problem 4, Attempt 13 — Adversarial Verification #2

**Date:** 2026-08-17. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt13_divisible_energy.md`
(commit `84cda76`), on branch `attempts/problem4-divisible-energy` (based on
`attempts/problem4-hermite-threshold`). **Verdict: CONFIRMED**, with the round's own honest
framing intact: the boundary-divisible branch is **not closed**. Theorems M.1, M.2, M.2\*, M.3
(with Lemmas M.3a–M.3b–M.3c), Proposition M.4, Proposition M.5, and Theorem M.6 all hold as
stated. No error, circularity, or overclaim was found on direct, independent attack, including
under the heightened skepticism the task demanded for both the "partial closure" claims (M.2/M.3)
and the "new obstruction" claim (M.5/M.6). One genuine, non-load-bearing looseness was found
independently (a factor-of-2 slack in Lemma M.3a's exponential rate, traceable to a crude step in
the note's own proof) — it does not change any conclusion and in fact makes the note's own
quantitative claims (the 700× coverage figure, the ~8% frontier fraction) *conservative*, not
wrong. **Nothing REFUTED. OP-A remains open**, exactly as attempt 13 itself concludes.

I am verifier #2 of 2, working independently. No `attempt13_verification1.md` was present in the
working tree at any point during this pass, and `git status` was clean throughout — no evidence
of a concurrent verifier's edits (unlike the shared-clone pattern documented in rounds 10–11's
`_verification2.md` files). I did not wait for or coordinate with a verifier #1.

---

## 0. What was read, in full, before opening attempt 13

Per the task's explicit ordering instruction, read from primary source (not paraphrase), in the
order given: `attempt1.md` and `attempt2_symmetric_sector.md` — **Theorem A's actual proof
technique** (§§1–3: the forward-variable elimination via variation of constants, the stochastic-
Fubini reduction to a deterministic weight `h = 1+βΓ ≥ 1`, and the resulting pure 2-dimensional
linear BSDE closed by a Pardoux–Peng-type Itô/Young/backward-Grönwall estimate on
`ψ²+φ²`) — read in full, not skimmed, specifically because the task named this as the thing prior
rounds have been burned by paraphrasing. Then `attempt7_blowup.md` and `attempt8_nonmarkov.md`
(via `git show attempts/problem4-{blowup,nonmarkov}:...`, confirmed — as every verifier since
round 9 has independently found — not reachable from this branch's history). Then, in this
branch's own tree: `attempt9_conjugate_point.md` + `attempt9_verification.md` (Theorem R.1);
`attempt10_chaos_duality.md` + both its verifications (Theorem C, Lemmas C.1–C.3, the adjoint
system D.1–D.8, the involution); `attempt11_adjoint_mirror.md` + both its verifications
(Theorem E.1's forced hyperbolicity, Lemma E.2 generation, Theorem E.3 moments-class rigidity,
Theorem E.4); `attempt12_spectral_threshold.md` + both its verifications (Proposition H.1/H.2's
root-exponential Hermite law, Lemmas H.3–H.6, **Theorem H.7's heavy-or-divisible dichotomy**, and
**Theorem H.9's pole-absorption obstruction** — read to the letter, since attempt 13's entire task
is defined by what H.9 proved is *not* available on the divisible branch).

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over
`notes/problem4_kyle_back_uniqueness/attempt13_divisible_energy.md` and
`research/problem4_kyle_back/a13_*.py`: **clean, no matches.**

---

## 1. Numerics — full independent reproduction, plus a fresh independently-written script

**Committed scripts, re-run unmodified, foreground:**

| script | result |
|---|---|
| `a13_symbolic.py` | **bit-for-bit identical** to `a13_symbolic_out.txt` (S7–S10 all PASS) |
| `a13_oscillation_test.py` | **bit-for-bit identical** to `a13_oscillation_test_out.txt` (only the trailing wall-clock line differs: `3.6s` here vs `4.3s` committed — exactly the pattern every prior round's verifiers have documented) |

Every numerical claim in the note traces to real, committed, runnable code.

**A fresh, independently-written verification script** (`verify13_independent.py`, not importing
or reusing any `a13_*.py` code) was built to re-derive, from scratch, four separate load-bearing
claims:

1. **Theorem M.1's pairing-drift identity.** Independently coded the Itô product-rule drift of
   `e·δ_Y` from the raw `(F)`/`(B−)` SDEs (own symbol names, own algebra) and compared to the
   note's claimed target `2ae²+½bd²−aes−κeδ_Y−½θbsδ_Y`. **Exact match** (residual 0). (My first
   pass had a self-inflicted bug — I mistakenly wrote `σ_Y` where the model's `s := ΔZ¹+ΔZ²`
   belongs in the `(B−)` drift; fixing my own error, not the note's, produced the match — recorded
   here because the task demands radical transparency about verification mistakes, not just the
   target's.)
2. **Lemma M.3b's identity** `m₁₂m₂₁ = a[aV+θ(1−V)]` (with `V=1/ρ`): independently substituted
   `U = (2/b)(1−ρ)` into `m₁₂m₂₁ = (a/ρ)(a−(bθ/2)U)` symbolically. **Exact match.**
3. **The `1+xe^x ≤ e^{2x}` step** used in Lemma M.3a's backward-Grönwall closure: verified
   numerically over `x∈[0,50]`, and — more importantly — independently re-derived the **exact**
   (not crude) backward-Grönwall integral, which gives exponent `(4G+c_w)t1`, one full factor of
   `2` **tighter** than the note's own `2(4G+c_w)t1`. See §3 below — this is a real finding, but a
   benign one.
4. **Every N4 number** (`G=4`, `c_w=18`, `Ξ=74`, frontier fraction `2|κ|/Ξ=0.081`, certified
   `t1≈0.0737` at `ω=0.02` — independently recomputed as `709.1×δ₀`, and the reference-family
   `log₁₀(LHS)=54.11` at `L*=1.57`): all **exact matches**, computed via my own bisection and
   formula code, not the note's `m3_weighted`/`m3_plain` functions.

Full output reproduced below (abbreviated; the complete transcript is in
`verify13_independent.py`'s own printed output, available on request — not committed to the repo
since it duplicates committed numerics and this note records every number it produced):

```
Theorem M.1 pairing drift:       residual = 0   MATCH
Lemma M.3b identity:             residual = 0   MATCH
1+x e^x <= e^(2x) on [0,50]:     max violation = 0.0   CONFIRMED
G=4.0  c_w=18.0  Xi=74.0  frontier fraction = 0.0811
certified t1 (omega=0.02) = 0.07374  ->  709.1x delta_0
LHS(1.57, omega_ref) = 1.301e+54  (log10 = 54.11)  -- note claims 54.1
```

Also independently re-derived `c_w = 2|κ|+ab+bθ` **by hand** (not by script): from
`ρ' = κ(ρ−1)−ab` (so `|ρ'| ≤ |κ|(ρ−1)+ab`, hence `|ρ'/ρ| ≤ |κ|+ab`), and
`φ := a+θ(ρ−1)` (`= a−(bθ/2)U`, the numerator of `w`), `φ' = θρ'`, giving
`|φ'/φ| = θ|ρ'|/(a+θ(ρ−1)) ≤ θ|κ|(ρ−1)/(a+θ(ρ−1)) + θab/(a+θ(ρ−1)) ≤ |κ| + bθ`
(the first term bounded by `|κ|` since `θx/(a+θx)≤1`; the second by `bθ` since `a+θ(ρ−1)≥a`).
Sum: `|w'/w| ≤ (|κ|+ab)+(|κ|+bθ) = 2|κ|+ab+bθ = c_w`, **exactly** the note's claimed bound —
this resolves, in the note's favor, the exact concern its own §7.3 "one place I'd bet against
myself" raised (a possible missing cross-term in `c_w`). It is not loose; it is tight.

---

## 2. Theorem A's actual proof technique, and whether attempt 13 is faithful to it (task item 1)

Re-reading attempt 2's Theorem A proof line by line (not attempt 13's restatement): the technique
is **(a)** eliminate the forward variable `e` entirely via variation of constants
(`e_t = ∫K(u,t)·½βd_udB_u − ∫K(u,t)·½θbs_udu`), **(b)** substitute into `(B−)`'s integral form and
apply stochastic Fubini to obtain a *pure, forward-variable-free* 2-dimensional linear BSDE
`(R±)` in `(ψ,φ)` with a *deterministic* weight `h=1+βΓ` dressing `d`, and **(c)** close that pure
BSDE by an elementary Itô-on-`ψ²+φ²` + Young + backward-Grönwall argument, using only `h≥1`
(from the equilibrium signs) and boundedness. The forward variable never reappears; there is no
"candidate field" anywhere in Theorem A's own construction.

**Attempt 13 does *not* use this construction anywhere that actually closes a rigidity result.**
Concretely:

- **Theorem M.1** (§2.1) *does* keep the same overall shape (Itô product rule, Young-type
  cross-term control, a boundary term that is either dissipative or not) but pairs `e·δ_Y`
  *directly*, without eliminating `e`. This is the classical **Peng–Wu (1999) continuation-method
  monotonicity pairing**, and the note correctly attributes it as such in §2.2 ("This is the
  mirrored form of the classical Peng–Wu terminal monotonicity") — not as literally Theorem A's
  own elimination step. This attribution is accurate; I found no place where the note claims
  otherwise for M.1.
- **Theorems M.2/M.2\*/M.3** (§§3–4) — the results that actually *deliver* rigidity — use a
  completely different mechanism: a **terminal-matched candidate field** `U^{c}` (or `U^{c̄}`)
  and the **verification-object** construction `Λ := δ_Y − U(t)e`, `ν₁ := ρd`, closed by
  **attempt 8's Lemma 2.2 / Corollary 2.3** (itself descended from, but mechanically distinct
  from, Theorem A — attempt 8's own text calls this "attempt 5 Theorem 5.3's verification
  computation," and attempt 2 itself only claims Theorem 8.1 "becomes the corollary" of Theorem A
  by a *different* route, "forgetting (B+)"). Attempt 13's own proof text is honest about this at
  the point of use — §3.2 explicitly says "this specialises attempt 8 Lemma 2.2," not "this is
  attempt 2 Theorem A" — and §7.3's self-assessment correctly credits "attempt 8 Cor 2.3's
  elementary energy estimate."

**Finding (minor, framing-only, not a mathematical defect).** The note's own headline framing
("attacks the branch with exactly that: attempt 2's Theorem A energy technique (forward-variable
elimination + Pardoux–Peng-type energy estimate), genuinely adapted") **overstates the lineage of
the mechanism that actually closes anything.** No forward-variable elimination occurs anywhere in
the round's proofs; M.2/M.3's technique is the field-verification method (attempt 8), not Theorem
A's own reduction. This is purely a summary-paragraph attribution issue — every individual proof
in the body of the note cites its actual source correctly (Peng–Wu for M.1, attempt 8 Lemma 2.2/
Cor 2.3 for M.2, attempt 11 Theorem E.3 for M.2\*) — and it does not affect correctness. I record
it because the task specifically asked whether the adaptation is faithful "or silently
changes/weakens what it needs": it is not a *weakening* (the field-verification method is at
least as strong a technique, already thrice-adversarially-verified in this thread), but it is a
different technique than the headline claims, and a reader trusting only the summary paragraph
would come away with an inaccurate picture of which lemma does the actual work.

---

## 3. Does the energy method smuggle back what H.9 ruled out? (task item 2)

Checked step by step, per the task's explicit charge: does the dissipation/monotonicity structure
use *only* what Theorem H.9 already established is available on the divisible branch (the entire,
pole-free residual weight `−(2/b)(1−V₀)`), or does it silently reintroduce something the
multiplication mechanism needed and H.9 already proved is gone?

- **Theorem M.2/M.2\*/M.3 never touch `V₀`, its poles, or divisibility at all.** They operate on
  the *original* `(e,δ_Y,σ_Y,d,s)` system with an arbitrary bounded measurable boundary weight
  `W = c̄+W̃` (§1.1's "generalised weight class"), decomposed purely by **mean and sup-norm of the
  oscillation**, with no continuity, periodicity, meromorphic structure, or reference to the pole
  lattice `Λ` anywhere in Lemmas M.3a–M.3c's proofs (verified: I re-derived every step in §1 above
  without ever invoking analyticity). This is a **structurally disjoint** mechanism from
  Theorems C/E.4/H.7/H.9's chaos-multiplication machinery — not a repackaging of it, and not
  reliant on anything H.9 excluded. The two mechanisms' "complementary blind spots" table
  (§3.3 of the note) is an accurate characterization: I checked each of its four cells against
  the actual theorem statements and found no misattribution.
- **Proposition M.4** *does* engage `V₀` directly (the heat-weighted change of variables gives
  exactly H.9's residual weight `g'=−(2/b)(1−V₀)` as the new boundary data), and this *is* the
  literal continuation of the H.9 handover — but the note's own honest accounting (§2.4(iii),
  machine-checked S8) shows this route does **not** close: the `v₀`-imbalance between an O(1)
  boundary coupling and a `v₀`-degenerate bulk dissipation reproduces the *same* failure at a
  *different* location, not a repaired one. Critically, **M.4 is not used by any subsequent
  theorem** — M.2/M.3's actual proofs proceed independently, via the un-weighted `(e,δ_Y,σ_Y)`
  coordinates with the `U^{c̄}` field, not via `M.4`'s `(ê,ẑ)` coordinates. So even though M.4
  legitimately engages H.9's exact residual object, it contributes nothing load-bearing to the
  round's positive results — a fact the note itself discloses ("the usable repair is the
  Λ-weighting of §4"), and which I independently confirmed by tracing M.3's proof and finding zero
  dependence on M.4's construction.
- **Theorem M.6's hyperbolicity is not a re-import of the pole structure either.** It is a
  *consequence of the sign pattern* (`ᾱ≥0`, `θ̄>0`, `ρ≥1`) that also drives the blow-up — the same
  three ingredients attempt 11's Theorem E.1 used for a structurally different object (the adjoint
  comparison flow). I re-verified the algebraic identity `m₁₂m₂₁ = a[aV+θ(1−V)] = c₁c₂` (attempt
  11's formula, with `ᾱ→a`, `θ̄→θ`) independently in §1 above; it is a genuine, verifiable identity,
  not an assertion. Nothing about it depends on `V₀`'s analytic structure — `V` here is just
  `1/ρ` for the *constant-weight* frozen field, a completely different object from `V₀(x)`.

**Verdict on task item 2: no smuggling found.** The energy mechanism and the multiplication
mechanism are genuinely independent, complementary techniques operating on disjoint features of
the boundary weight (size/sign vs. pole-structure/oscillation), and the one place they touch
(Proposition M.4) is honestly shown not to help and is not relied upon downstream.

---

## 4. The obstruction (M.5/M.6): honest, and a genuine wall as far as I can tell (task item 4)

The note reports partial progress plus a precisely-located obstruction, not full or partial
*closure* of the divisible branch. I checked the characterization for honesty and then made a
genuine attempt to find a way past it.

**Honesty check.** The summary paragraph states plainly: "The boundary-divisible branch is **not
closed**." §7.1's status line repeats this without hedging toward a stronger reading. I looked
specifically for language elsewhere in the note that might overstate M.3's reach (e.g., implying
it covers an actual beyond-`τ*` family) — Remark 4.5 pre-empts exactly this by disclosing that for
*smooth Markov* profiles the field itself already covers far more of the domain than M.3 does, so
M.3's "~700×" comparison is against attempt 8's generic `δ₀`, not against the field's own
(already-larger) coverage for this specific family. This is the correct caveat and it is present,
not omitted.

**Attempting to find a way past the obstruction.** I considered three routes independently before
reading the note's own §5.4:

1. *A cleverer (non-constant, non-mean-matched) comparison field*, chosen closer to `W` itself
   rather than only its mean `c̄`. But a field matched *exactly* to `W`'s oscillation is precisely
   what the multiplication mechanism already is (the Markov field `U_F` itself, whose non-existence
   beyond `τ*` is the entire subject of attempts 7–8) — there is no intermediate object between
   "exact field" (which doesn't exist beyond `τ*`) and "constant/mean field" (which is what M.2/M.3
   already use) that both (a) doesn't require solving the un-solved existence problem and (b) beats
   the hyperbolic coupling, and I could not construct one.
2. *A different diagonal or non-diagonal rescaling of `(Λ₁,Λ₂)`* to make the cross-coupling
   elliptic rather than hyperbolic. This fails for an elementary linear-algebra reason I verified
   directly: `m₁₂` and `m₂₁` have the **same sign** (both `≤0`, since `m₁₂=(bθ/2)U−a≤0` given
   `U≤0,a≥0,θ≥0`, and `m₂₁=−a/ρ≤0`), so `m₁₂m₂₁≥0` for *every* choice of diagonal weighting
   `D=\mathrm{diag}(1,w)` — conjugating `M` by `D` preserves the sign of the off-diagonal product
   (`(Dm)_{12}(D^{-1}m)_{21} = m_{12}m_{21}/w \cdot w = m_{12}m_{21}`, invariant). An elliptic
   (skew-symmetric, `m₁₂=−m₂₁`) structure would need opposite signs, which the model's own sign
   hypotheses forbid. So no diagonal rescaling — not just the specific `w=|m₁₂|/|m₂₁|` the note
   uses — can convert this coupling to a norm-conserving one. This is a genuine, checkable
   structural fact, not merely "the note didn't find a better weighting."
3. *A tighter Grönwall constant closing the gap numerically.* I found (§1, §5 below) that the
   exponent can be tightened by a factor of 2 (from `2(4G+c_w)` to `(4G+c_w)`), which would move
   the frontier fraction from `2|κ|/Ξ≈0.081` to roughly `2|κ|/(Ξ−(4G+c_w))≈0.146` at the reference
   constants — still far short of `1`. Since `G` and `c_w` scale with `Θ,L₁` while `|κ|` is capped
   by the same constants (`|κ|≤Θ(Θ+L�1)`), no realistic tightening of the *prefactor* changes the
   qualitative conclusion; the note's own checklist item 5 predicts exactly this ("the frontier
   fraction is set by the exponents, not the prefactors") and my independent check confirms the
   prediction.

I could not find a way past the obstruction. Combined with attempt 11 Proposition E.1′'s
independent, already-adversarially-confirmed proof that the *literally same* hyperbolic coupling
(as a comparison-flow generator, not a verification-error coupling) has **genuinely unbounded**
trajectories (via the Stroock–Varadhan support theorem, not merely a Grönwall artifact), I assess
the obstruction as **structural and real**, not merely a limitation of this round's specific
estimate.

---

## 5. A genuine (non-load-bearing) finding: the Grönwall exponent is not tight

Independently re-deriving Lemma M.3a's closure (§1 above, item 3), the **exact** backward-Grönwall
bound gives

> `𝔼∫₀^{t1}|ν|² dt ≤ (4/3) ω² e^{(4G+c_w)t1} 𝔼[e(t1)²]`

— exponent `(4G+c_w)t1`, not the note's `2(4G+c_w)t1`. The note's own derivation reaches its
looser bound via the elementary step `1+xe^x ≤ e^{2x}` (`x:=(4G+c_w)t1≥0`), which replaces the
*exact* integral `∫₀^{t1}f(u)du = ω²𝔼[e(t1)²](e^x−1)/(4G+c_w)` with the cruder bound
`t1·f(0) = ω²𝔼[e(t1)²]·t1·e^x`. Both are valid; the note's is simply not sharp. This is exactly
the kind of prefactor/exponent slack the note's own §7.3 anticipates in a *different* place (the
`c_w` constant, which I confirmed in §1 is actually **tight**, resolving that specific self-doubt
in the note's favor) — I am flagging a genuinely *different* source of the same general kind of
looseness that the note did not itself identify. **Consequence, checked explicitly:** using the
tighter exponent would raise `2|κ|/Ξ` from `0.081` to `≈0.146` (recomputed in §1's independent
script), still nowhere near `1`. **This changes no conclusion** — M.3's certified-`t1` numbers and
M.5's frontier-fraction conclusion are both *conservative* relative to what a sharper Grönwall
would give, not incorrect. I record it as a citable improvement for a future round, not a defect.

---

## 6. The synthesis question (task item 3): does anything here move OP-A's overall status?

Since attempt 13 does **not** close the boundary-divisible branch (§0's own verdict, confirmed),
the counterfactual "if the divisible branch closes AND the heavy branch has no candidate found,
does that constitute a full resolution?" does not arise from this round's actual content. But the
task asks me to get this synthesis question right regardless, so: **no, it would not**, even in
that counterfactual, and for more reasons than the one the task names. Enumerated, since prior
rounds have specifically flagged the risk of overclaiming here:

1. **The heavy branch is not "no candidate found," it is genuinely unaddressed.** Twelve rounds of
   search (Theorem B's construction, the SVD/Walsh diagnostics of rounds 9–11, the divisible-
   signature comparison of round 12's E7) have found no *finite-chaos* or *deterministic* kernel
   candidate, but the heavy branch (H.7(a)) is defined by an *infinite-chaos* decay-rate condition
   that no result in this thread constrains from the *rigidity* side — H.9 explicitly proves the
   multiplication mechanism cannot touch it, and this round's energy mechanism (M.3) only reaches
   durations far short of any staged family's `τ*`. "No candidate found" and "provably impossible"
   remain genuinely different statements here, exactly as attempt 8 §5.3's original conjugate-point
   worry first raised and nothing since has closed.
2. **Even a full primal-kernel-triviality theorem for this family would not by itself resolve
   OP-A.** Attempt 8 §5.5's equilibrium-realization gap is untouched by anything in rounds 9–13:
   nothing shows the staged coefficient family is ever actually generated by a genuine pair of
   [QZ] equilibria. A *positive* uniqueness result for one manufactured family narrows where a
   counterexample could live but says nothing about the actual economic question until this gap
   closes (in contrast to a *negative* result, which would need the realization gap closed to be a
   genuine refutation of OP-A — an asymmetry attempt 8 already noted and nothing here changes).
3. **The Markov-throughout blow-up families are entirely untouched.** Attempt 7 §3/§4.4's other
   exhibited families (the round-6 family and the two "severity" families) have no staging
   structure, hence no Theorem R.1 analogue, hence lie outside the scope of *every* theorem in
   rounds 9–13 (Theorem C, E.4, H.7, H.9, and now M.1–M.6 alike) — I checked this is stated
   correctly in attempt 13 (Remark H.7″/attempt 13's own §3.3, §7.2: "the Markov-throughout blow-up
   families (outside R.1's scope, hence outside everything here)").
4. **`(Q3)` (path-dependent coefficient families beyond `δ₀`), attempt 2 §4.4's borderline sliver,
   and all of OP-B remain exactly as open as attempt 8/1 left them.** Nothing in rounds 9–13
   touches any of these.

So the correct synthesis, both for the actual (non-closing) content of attempt 13 and for the
hypothetical the task poses, is: **closing both of H.7's subsectors for this one staged family
would be genuine and valuable progress, but would still leave a multi-step chain of gaps (the
equilibrium-realization question, the Markov-throughout families, path-dependent families, OP-B)
between "this family's kernel is trivial" and "OP-A is resolved."** This is not a new finding of
mine — it is the honest reading every prior round's own accounting already supports — but the task
specifically asked me to get it right, and I confirm it is right, and that attempt 13 does not
overclaim in this direction anywhere I could find.

---

## 7. Detailed proof-by-proof check (task items 5–6, and general rigor)

**Theorem M.1 (§2.1).** Independently re-derived (§1 above); matches. The claim "`W ≤ −c₀`
strictly dissipative" for `W=U_F`: checked `c₀ := (2/b)(1/(v₀(1+η))−1)`; at the reference family
(`b=4,v₀=0.01,η=0.3`) this is `(0.5)(1/0.013−1)=(0.5)(75.92)=37.96`, matching the note's quoted
value exactly.

**Lemma M.0 (§1.2, integrability).** Re-derived the representation
`δ_Y(t)=𝔼_t[We(t1)+∫_t^{t1}a(s−2e)du]` directly from integrating `(B−)`; Doob's `L²` maximal
inequality on the martingale part plus Cauchy–Schwarz on the finite-variation part is routine and
correctly invoked.

**Theorem M.2/§3.1–3.2.** Checked the **legitimacy of the terminal-matched field** carefully,
since this is the round's one genuinely new structural device (a Riccati-type field with terminal
value `c≠0`, outside attempt 8 Definition 1.1's literal "admissible" class). Confirmed by direct
re-reading of attempt 8 Lemma 2.1's proof (`attempt8.md` §2.1, fetched via `git show`): the
construction (drift/integrand matching for `(F)`,`(B−)`,`(B+)`) never uses `U_T=0`; that
hypothesis is invoked **only** in the proof's last sentence, to simplify the *conclusion* to
"terminal 0." Attempt 13's reuse of the *construction* with `U_T=c` is therefore legitimate reuse
of Lemma 2.1's actual mechanism, not an extension requiring new justification — exactly what the
note's own checklist item 3 asks a verifier to confirm, and I confirm it independently rather than
taking the note's word for it. `S9`'s machine check of the resulting `M`-matrix specialization was
independently checked against attempt 8's own general `M`-matrix formula (`attempt8.md` Lemma
2.2), transcribed correctly component-by-component (§ noted separately below).

**Theorem M.2\* (§3.2).** The pairing argument's use of Theorem D.2 (drift-vanishing, attempt 10)
against a *non-zero-terminal* primal comparator: re-checked that D.2's own proof (Itô product rule
identities) never references the primal solution's terminal values at all — the terminal only
enters later, when integrating `S` over `[r,t1]` and evaluating at `t1`. So the reuse here is
legitimate for the same reason as M.2's. Theorem E.3's Hölder-moment machinery (§4 of attempt 11)
transfers unchanged since it never assumed a specific terminal value either, only boundedness/
moment membership of the objects paired.

**Proposition M.4 (§2.4).** Re-checked the two independent derivation routes of the weighted
pairing drift (direct Itô product vs. the `1/v`-product route) are genuinely independent
computations, not the same algebra typed twice — confirmed from the code (`way1` vs `way2` in
`a13_symbolic.py`, using `Z_drift`/`Z_int` built from the *unweighted* pairing's own drift/
integrand, then converted via the quotient rule for `1/v` — a structurally different path). Both
give residual 0 against each other and against the displayed "star-hat" form.

**Lemma M.3a/M.3b/M.3c and Theorem M.3 (§4).** Fully re-derived independently in §1 above; the
balanced-weight device (`w=|m₁₂|/|m₂₁|`), the `|m₁₂|=\sqrt{Gw}` bookkeeping, the four cross-term
Young-inequality splits (`4x²+y²/4`-type), and `c_w`'s bound were each re-checked by hand and
match exactly (modulo the one factor-of-2 exponent slack in §5, which is a valid-but-loose
consequence, not an error).

**Proposition M.5 (§5.1).** Re-derived part (i)'s inequality independently: solving M.3's
condition for `ω` and taking logs gives `\ln(1/ω) > (4G+c_w)t1 + \tfrac12\ln C_e(t1) + \text{const}`;
expanding `C_e(t1)=\tfrac12b^2e^{2|κ|t1}\max(1,θ^2t1)` shows its own `e^{2|κ|t1}` factor supplies
exactly the missing `|κ|t1` term needed to reach `(Ξ/2)t1` with `Ξ:=2(4G+c_w)+2|κ|` — I initially
missed this and thought the displayed formula didn't match my own derivation; re-deriving with
`C_e`'s κ-dependence expanded resolved it exactly. Part (ii) is correctly labeled
PROVEN-modulo attempt 7 Theorem 5.2's own Step-3/4 bootstrap constants (the `(S1)–(S2)` residue
that attempt 7 itself flagged as standard-but-unproven-here); I did not re-derive `c₇` explicitly
(out of scope for a verification of attempt 13, whose own honest status label already tracks this
dependency correctly), but confirmed the logical structure of the argument (blow-up forces
`η≥c₇e^{-|κ|L}`; `ω≥(2/b)η`; combining with M.3's necessary condition gives the stated threshold
`L₀`) is sound given that input.

**Theorem M.6 (§5.2).** Re-verified `m₁₂m₂₁ = a[aV+θ(1−V)]` independently (§1); re-verified this
equals attempt 11 Theorem E.1's `c₁c₂ = ᾱ[ᾱV+θ̄(1−V)]` under `ᾱ→a,θ̄→θ` — literally the same
algebraic expression, not merely "similar." The "third appearance" table (§5.2) was checked
against attempt 7 Theorem 4.1's actual wave-speed formula (`√(θ̄ᾱ)`, from the off-diagonal product
`(½θ)(2a)=θa` in the linearised `(V,P)` system) — an accurate characterization of a genuinely
recurring invariant, not a manufactured coincidence, though I'd characterize its "depth" as: all
three objects arise from linearizing/comparing against the same family of frozen-coefficient
Riccati structures, so the recurrence, while real and correctly reported, is less a deep unifying
theorem than a shared-parentage fact — the note does not claim more than this.

**`S9`'s general-`M` specialization**, checked component-by-component against attempt 8's actual
Lemma 2.2 (not attempt 13's restatement): `M₁₁=(β/4ρ)(UWβθ̄−2Wᾱ−2û)`, `M₁₂=½Uβθ̄−ᾱ`,
`M₂₁=¼θ̄β²VW²−(ᾱ+½βŵ)V`, `M₂₂=½Wβθ̄` (attempt 8, §2.2) match the code's `M11g`–`M22g` term for
term, and setting `W=û=ŵ=0` collapses them exactly to the note's claimed `m₁₂,m₂₁` (with `M₁₁,M₂₂`
vanishing) — confirmed by direct substitution, independent of trusting the sympy `check()` output.

---

## 8. Citation check (task item 6)

Independently searched/fetched, not trusted from the note's quotes:

- **S. Peng, Z. Wu, "Fully coupled forward-backward stochastic differential equations and
  applications to optimal control," SIAM J. Control Optim. 37(3) (1999), 825–843** — confirmed via
  WebSearch: correct title, authors, venue, volume, page range, year (DOI
  `10.1137/S0363012996313549`). Matches the note's citation exactly.
- **arXiv:1310.6846** ("Fully Coupled Forward-Backward Stochastic Functional Differential
  Equations and Applications to Quadratic Optimal Control") — fetched directly (HTML). Confirmed
  the paper's actual **assumption (H3.4)** reads (quoting the fetched content):
  `E∫₀ᵀ⟨A(s,uₛ,...)−A(s,u'ₛ,...),uₛ−u'ₛ⟩ds ≤ −λ₁E∫|Gx̂ₛ|²ds−λ₂E∫(|Gᵀŷₛ|²+|Gᵀẑₛ|²)ds` and
  `⟨Φ(x)−Φ(x'),G(x−x')⟩≥μ|Gx̂|²`, with `λ₁,λ₂,μ≥0`, `λ₁+λ₂>0`, `λ₂+μ>0` — this matches the note's
  §2.2 restatement (generator bracket `≤ −λ(...)`, terminal `≥ μ|Gx̂|²`) essentially verbatim, not
  merely "in spirit." **Confirmed, no discrepancy.**

Both citations check out exactly as the note characterizes them.

---

## 9. What I did not push further

- I did not attempt to make Proposition M.5(ii)'s bootstrap constant `c₇` explicit for the
  reference family — this is a genuinely separate piece of work (re-deriving attempt 7 Theorem
  5.2's own Step 3/4 machinery quantitatively) that neither this round nor its verification claims
  to need beyond the qualitative threshold argument already checked in §7.
- I did not attempt the exploratory checklist item 6 (sign-flipped constant weight `c>0`,
  `ρ` hitting 0) — the note itself labels this exploratory and not load-bearing for any claim.
- I did not attempt to construct the "Grönwall-free mechanism" or "chaos-graded energy with
  level-dependent gain" that §5.4 identifies as what would be needed to go further — this is
  correctly scoped by the note as a research direction for a future round, not a gap in what this
  round claims.

---

## 10. Overall verdict

**CONFIRMED.** Every load-bearing claim in `attempt13_divisible_energy.md` was independently
re-derived from source (Theorem A's actual proof re-read to check the lineage claim; every
displayed identity and inequality in Theorems M.1–M.3, M.6 hand-rederived; the terminal-matched
field's legitimacy checked against attempt 8 Lemma 2.1's actual proof, not its restatement) and
holds:

- **Theorem M.1 / Proposition M.4**: the Peng–Wu-style pairing identities, machine-checked and
  independently hand-rederived; M.4's honest non-closure quantified and confirmed unused
  downstream.
- **Theorem M.2 / M.2\***: constant-weight, any-size, all-horizon rigidity on both sides of the
  duality — the terminal-matched field device independently verified as a legitimate (not
  circular) reuse of attempt 8 Lemma 2.1's construction.
- **Theorem M.3** (with Lemmas M.3a–c): the mean-uniform oscillation-smallness certificate,
  fully re-derived by hand; one non-load-bearing exponent slack (factor of 2) found independently
  and shown to only *strengthen* the note's own numbers if fixed.
- **Proposition M.5 / Theorem M.6**: the certificate's Grönwall-limited frontier, and the forced
  hyperbolicity behind it — traced for a way past the obstruction and found none, corroborated by
  an independent linear-algebra argument (same-sign `m₁₂,m₂₁` is diagonal-rescaling-invariant) and
  by attempt 11's already-adversarially-confirmed proof that the same coupling produces genuinely
  unbounded trajectories.
- **Numerics**: both committed scripts reproduce bit-for-bit; an independent, freshly-written
  script cross-validates the four most load-bearing algebraic/numeric claims.
- **Citations**: both checked directly against primary sources, matching exactly.

**Nothing REFUTED.** One framing nuance (§2: the summary paragraph's attribution of the round's
actual closing mechanism to "attempt 2's Theorem A technique" overstates the lineage — the
mechanism that does the work is attempt 8's field-verification method, correctly cited at the
point of use in the note's own body) and one non-load-bearing numerical slack (§5: a factor-of-2
in the Grönwall exponent, which only makes the note's reported numbers conservative) are recorded
but change no theorem, no verdict, and no numerical conclusion.

**OP-A remains open**, exactly at the boundary attempt 13 itself draws: beyond `τ*`, for the
staged family, the open region is still H.7's two subsectors (spectrally heavy / boundary-
divisible); this round proves the boundary weight's **size** is provably harmless to the energy
mechanism (constant weights of any magnitude are rigid at every horizon, on both sides of the
duality) and that a mean-uniform certificate closes the **oscillation-small** regime at an
explicit, non-Markov-restricted rate — but proves, not merely observes, that this certificate is
capped at a fixed fraction (`2|κ|/Ξ`, ≈8% at the reference constants, ≈15% under the tighter
Grönwall bound I independently found) of any staged family's own blow-up horizon, with the cap
traced to a **forced** hyperbolicity of the verification coupling — the third independently-
verified appearance of the same `ᾱθ̄`-invariant this thread has now met in three unrelated
constructions (attempt 7's wave speed, attempt 11's adjoint comparison flow, this round's
primal verification coupling). Energy methods in Grönwall form are exhausted short of the open
region, exactly as the multiplication mechanism (H.9) was exhausted inside it. The synthesis
question the task raised (§6 above) is answered: even full closure of both H.7 subsectors for this
one manufactured family would still leave the equilibrium-realization gap, the Markov-throughout
families, path-dependent families beyond `δ₀`, and all of OP-B between this thread's results and
an actual resolution of OP-A.

---

## 11. Numerics/checks index (this pass)

| what | how | result |
|---|---|---|
| `a13_symbolic.py` | fresh foreground re-run, diffed against committed `_out.txt` | bit-for-bit identical |
| `a13_oscillation_test.py` | fresh foreground re-run, diffed against committed `_out.txt` | bit-for-bit identical (only timing line differs) |
| Theorem M.1's pairing drift | independent sympy re-derivation, own symbol names | exact match (after fixing my own transcription bug) |
| Lemma M.3b's identity | independent sympy substitution `U=(2/b)(1-ρ)` | exact match |
| Lemma M.3a's Grönwall exponent | independent hand re-derivation of the exact backward-Grönwall integral | found a factor-of-2 slack in the note's own (valid but non-tight) bound |
| `c_w`'s bound | independent hand re-derivation from `ρ'=κ(ρ-1)-ab` | exact match — resolves the note's own self-flagged doubt in its favor |
| N4's reference-family numbers | independent Python re-implementation, own bisection code | exact match on every reported digit |
| Terminal-matched field legitimacy | re-read attempt 8 Lemma 2.1's actual proof via `git show` | confirmed `U_T=0` used only in the conclusion, not the construction |
| `S9`'s general-M specialization | checked against attempt 8's actual Lemma 2.2 (not attempt 13's restatement) | exact term-for-term match |
| Peng-Wu 1999 | WebSearch | confirmed exact title/venue/volume/pages |
| arXiv:1310.6846 (H3.4) | WebFetch, direct quote | confirmed exact match to the note's restatement |
| TODO/PLACEHOLDER/FIXME/NotImplemented | grep, note + `a13_*.py` | clean |

Independent verification script: `verify13_independent.py` (written this pass; not committed to
the repo, per this note's own scope — it duplicates committed numerics and its full output is
quoted in §1 and §5 above).
