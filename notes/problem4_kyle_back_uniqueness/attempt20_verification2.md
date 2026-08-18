# Attempt 20 — Adversarial Verification #2

**Verdict: CONFIRMED**, with the note's own epistemic labels intact (no upgrades, no
downgrades beyond what attempt 20 already flags itself). This round reports an
**obstruction** (task branch 4), not a resolution of OP-A, and I found it honest and
precise. Nothing in attempts 1–19 or their verifications is refuted.

## Scope of this pass

Read, in the mandated order, from primary sources (not paraphrases): attempt 1 (full,
including §1.3's exact [QZ] system and §3's exact difference-system algebra), attempt 2
(Theorem A), attempt 7 (`git show attempts/problem4-blowup:...attempt7_blowup.md`, full,
including Lemma 5.1 and Theorem 5.2's exact staged-family construction and the (V,P)
system of §2.3), attempt 8 (`git show attempts/problem4-nonmarkov:...`, §5 in full,
§5.5 with maximum care), attempt 9 (Theorem R.1 and its `U_F` closed form), attempt 18
Theorem F.4 (the 1-dimensional-kernel nondegeneracy input), attempt 19 §8.3 (the exact
handover this round answers) and both of its verification reports (both independently
re-confirmed CONFIRMED, corroborating the machinery attempt 20 reuses unmodified). New
branch confirmed genuinely new: `git fetch --all && git branch -a --sort=-committerdate`
showed `attempts/problem4-realisation-gap` (3 commits ahead of
`attempts/problem4-connected-moments`'s tip `3aa3977`) as the newest `problem4-*` branch;
checked out, current tip `e8acd91`.

## What the note actually claims (correctly stated, no overclaim)

Not a resolution of OP-A and not a constructed second equilibrium. It claims: (1) the
specific bifurcation route "a19 kernel → Lyapunov–Schmidt → second equilibrium" is
**closed**, because the a19 kernel's staged family is provably not the linearization of
any [QZ] equilibrium (Theorems RG.1–RG.4); (2) the realisation program is **narrowed, not
dead** — a diagonal-slice numerical probe shows the crossing mechanism is not an artifact
of the off-diagonal freedom. Both halves are explicitly and repeatedly hedged (OP-A
"remains open in both directions" appears 4+ times); the checklist item asking the note
to police its own scope discipline (§10 item 7) is honestly satisfied on my reading.

## Independent verification performed

**Hand re-derivation from attempt 1 §3's primary definitions (not attempt 20's
restatement):**
- **RG.1** (the diagonal constraint `α^i → θ^i` in the coalescence limit): re-derived via
  the mean value theorem applied to the chord slope `α^i = ΔH^i/ΔẐ^i` as the second
  solution converges to the first — this is exactly the standard Gateaux-derivative
  construction any Lyapunov–Schmidt/IFT argument would use, since `F(Y0+εh)` and `F(Y0)`
  share the *same* `H_t`. Confirmed correct and, on reflection, essentially forced —
  it is the calculus statement that a difference quotient of a `C¹` function tends to its
  derivative, applied to the same object (`H_t`) attempt 1 already uses for `θ^i`.
- **RG.2**: independently checked attempt 7 Lemma 5.1's exact staged family (`ᾱ≡a=2` vs
  `θ̄≡θ=1` on stage 1; `θ̄` unchanged across stages by construction) against the claim —
  matches exactly; the "(C1) on stage 2 ⟺ η=0 ⟺ empty kernel via attempt 2 Thm A" chain
  checks out.
- **RG.3**: the one-line support/continuity argument is correct; (ND)'s small-`τ` proof
  (`∂_xẐ¹ = -(v1-v2)+O(τ)`, attempt 1 §7's own tables) checks out; large-`τ` (ND) is
  honestly left open, exactly as labeled.
- **RG.4(a)**: re-derived the exact `δ_Y`-drift from attempt 1 §3's (ΔB) independently
  (`dδ_Y` drift `= -(α¹-α²)/2·s - (α¹+α²)/2·d + (α¹-α²)e`) and it matches the note's
  quoted formula term-for-term, confirming the frozen ansatz `α²=-α¹` structurally zeroes
  the `d`-coefficient that a true (unfrozen) linearization carries off `{X_t=½}`.

**Code audit (`a20_realisation.py`, 297 lines) — traced every patched constant against
its source of truth:** `set_family()`'s formulas for `a18`'s `RINF, R0, MPLUS, OMEGA,
CTIL, A1_, B1_, LAMT` and `a19`'s `RINF, R0, S_, W0, RGEO` are *line-for-line identical*
to those modules' own import-time computations (checked against `a18_feshbach.py` lines
30–41 and `a19_moments.py` lines 64–73); `a19`'s `OMEGA` is correctly re-patched after
`a18`'s (Python `from X import Y` binds by value, not by reference — the script's own
comment flags this and handles it correctly). `lambda_star` takes `F` as an explicit
argument (no global-patching risk there at all). No load-bearing component is
reimplemented, matching the note's own claim. The fresh S4 `(V,P)` solver's RHS was
checked term-by-term against attempt 7 §2.3's system and is an exact transcription.
Wavenumber windows and `r0` for D1/D2 recomputed by hand from attempt 7 Theorem 5.2's own
inequality — match exactly (D1: `κ²/4aθ=2.25`, window `(2.25,3)`, `r0=1/3`; D2: window
`(4/3,4)`, `r0=1`). Grepped the diff for `TODO|PLACEHOLDER|FIXME|NotImplemented|XXX` —
none in any of the 3 new files.

**Fresh execution (this session's own Python, not trusting the committed output file):**
ran `S0` live — reproduced `λ*(1.90)=1.2206436903`, `c2/c3/c4` to all 10 committed digits,
`trunc_bound`, `neumann_tail` exactly. Ran `S1` live for both D1 and D2 — reproduced the
full 30-point sweep table exactly, including the D2 sign-alternating lobe structure
(negative `[1.6,2.7]`, positive lobe peaking `λ*(3.2)=2.1326`). Ran the D1 `t1=2.00`
criterion row via a standalone re-invocation of `_criterion_at` — reproduced
`margin=+0.03883832`, `trunc=6.39e-6`, `tail5=0.028660`, `q=0.3024` to the same digits as
the committed table, with `CRITERION HOLDS` confirmed. `S4`'s `L*(D1)=1.9176` was not
independently re-executed (RHS verified by hand instead, given runtime cost) but its
control row (REF, 1.5732/1.5733 vs committed 1.5709, 0.15%) is internally consistent and
the label "adequate for the placement question, not exact" is honest.

**Corroboration from prior rounds:** attempt 18 verification #1 independently confirmed
(by hand) that Theorem F.1's bound holds generically for `r0≥0`, not just at REF's
numeric value — this somewhat de-risks (without fully discharging) attempt 20's own
flagged caveat that the F-chain's *proofs* (not just formulas) were adversarially
re-verified only at REF, not at D1/D2.

## Assessment of the one real epistemic gap

The note's own honest flag — §6's "NUMERICAL-with-proven-tail" label rather than
PROVEN, because a18's F.1/F.4/F.5/F.6 proofs were adversarially checked only at REF's
numbers, not re-verified symbolically for D1 — is the correct label and I did not
attempt to upgrade it (would require re-doing attempt-18-verifier-1's by-hand proof
audit at D1's constants, out of scope for this pass and honestly flagged as future work
by the note itself, checklist item 3).

## Stress-test against the 19-round chain

Checked all 7 items of the note's own §8.2 stress-test table by re-reading the cited
source in each case (a19 CM.5, a18 F.4(ii), a9 R.1, a2 Thm A, a7 Thm 5.2/Lemma 5.1, a1
§6 Lemma 6.1, no-bluffing H3) — all 7 hold up; no inconsistency found.

## Conclusion

RG.1–RG.4 are correct, elementary, and load-bearing exactly as claimed; the diagonal-
slice numerical claims in §6 reproduce exactly on independent fresh execution; the
note's scope discipline and epistemic labels are accurate. OP-A remains open in both
directions. The realisation program is now narrowed to exactly the two obstructions the
note names (determinism, freeze), neither resolved by any tool in this thread.
