# Problem 4, Attempt 20 — adversarial verification #1

**Verdict: CONFIRMED.** Attempt 20 does not resolve OP-A and does not claim to. Its
actual claims — (a) the specific a19 kernel/staged family is *provably not* the
linearization of any [QZ] equilibrium (Theorems RG.1–RG.4), so the bifurcation route
cannot be run from it; (b) a characterization of the equilibrium-generated linearized
subclass ℛ; (c) a numerical (with proven tail control) finding that the spectral
crossing mechanism survives when the off-diagonal freedom is removed — all check out
under independent re-derivation and independent re-execution. Nothing in attempts
1–19 is refuted. No second equilibrium is constructed; none is claimed.

I worked from the primary sources as instructed (attempt1.md, attempt2, attempt7,
attempt8 §5.5 read in full before touching attempt 20) and treated attempt 20's own
restatements as claims to check, not as ground truth.

## Branch / provenance

`git fetch --all && git branch -a --sort=-committerdate` showed
`attempts/problem4-realisation-gap` as newest, diverging from
`attempts/problem4-connected-moments` at `3aa3977` (a18→19 verification #1) with
exactly 4 new commits culminating in `e8acd91` (the attempt-20 note+code). This is a
genuinely new branch, not a relabeling. **Note:** by the time I reached this point, a
commit `9f7592f` ("Attempt 20 adversarial verification #2: CONFIRMED") already existed
on the branch — a second verifier's report, produced independently. I did not read it
until after completing my own independent derivations below; its verdict and specific
findings (S0 exact reproduction, RG.1–RG.4 hand-rederivation, OMEGA-by-value subtlety,
no TODO/PLACEHOLDER) agree with mine, arrived at separately.

## What I independently re-derived by hand from primary sources

- **Attempt 1 §1.3/§3** (read first, in full, per the task): confirmed `θ^i = ∂_zH(Ẑ^i)`
  is defined as solution-1's *own* rate (not a chord slope), while `α^i = ΔH^i/ΔẐ^i`,
  `β^i = Δ(∂_zH(Ẑ^i))/ΔẐ^i` are genuine chord slopes between two distinct solutions.
  This is exactly the asymmetry **Theorem RG.1** exploits: in the coalescence limit
  `X̃→X`, `Ẑ̃^i→Ẑ^i`, the chord slope `α^i` converges (mean value theorem + continuity
  of the Lipschitz `∂_zH`) to `∂_zH(Ẑ^i) = θ^i` *by definition of the same symbol*. This
  is elementary, correctly cites attempt 1's actual definitions (not a paraphrase), and
  I confirm it — it is a genuine, previously-unasked question, not a trick.
- **Corollary RG.2's arithmetic**: attempt 7 Lemma 5.1's staged family has `β≡b,θ̄≡θ`
  constant on *both* stages, `ᾱ=a` on stage 1, `ᾱ=ᾱ₂(B_{t1})` on stage 2. For the
  reference family `a=2,θ=1`: stage 1 violates `α=θ` by exactly 1, confirmed against
  a7's Theorem 5.2 parameters directly. The claim that `θ̄≡θ` constant on stage 2 forces
  `(C1)` on stage 2 to collapse `ᾱ₂≡θ` (i.e. `η=0`), and that attempt 2's Theorem A
  (re-read directly: deterministic `β≥0,ᾱ≥0` ⟹ zero solution at *every* horizon,
  unconditionally) then kills the kernel, is correct — at `η=0`, `V₀` is spatially
  constant so `ᾱ₂` evaluated at the random `B_{t1}` is a.s. a fixed constant, making the
  whole two-stage family genuinely deterministic, which is exactly Theorem A's
  hypothesis class.
- **Proposition RG.4(a)'s `δ_Y`-drift expansion**: I independently re-derived
  `α¹ΔẐ¹−α²ΔẐ² = (α¹−α²)/2·s + (α¹+α²)/2·d − (α¹−α²)e` from attempt 2 §1.1's own
  `d:=ΔZ¹−ΔZ², s:=ΔZ¹+ΔZ², ΔẐ^i=ΔZ^i−e` by direct algebra (substituting
  `ΔZ¹=(s+d)/2, ΔZ²=(s−d)/2`) and it matches exactly. The frozen ansatz `α²≡−α¹`
  (attempt 2 §1.1) makes the `d`-coefficient `(α¹+α²)/2` identically zero — confirming
  the frozen class structurally cannot carry the coupling that a genuine (unfrozen)
  linearization has off `{X=½}`.
- **Attempt 9 Theorem R.1** (read directly, not attempt 20's paraphrase): confirmed
  `U_F(x) = −2(1/V₀(x)−1)/b` and that the theorem's proof (composition of attempt 7
  §2.2's frozen closed form with attempt 8 Theorem 3.1/Lemma 2.1) is generic in the
  stage-1 constant `a` — nothing in the proof uses `a≠θ` — so it transfers verbatim to
  the diagonal choice `a=θ` used in D1/D2, as attempt 20 §6.1 claims.
- **Attempt 18 Theorem F.4(ii)** (read directly): "every eigenvector... has nonzero mean
  and is a multiple of `X_λ` (geometric multiplicity 1...)" — confirmed this is a
  statement about the *frozen/staged tree operator*, not about any equilibrium's true
  variational operator. Attempt 20's characterization ("unused as intended... the
  bifurcation it was earmarked for has no base point at the a19 crossing") is an
  accurate, non-evasive description, not a misapplication.
- **Window/`r0` arithmetic for D1, D2** (attempt 7 Theorem 5.2's own inequality
  `max(|κ|/3, κ²/(4aθ)) < k_w² < |κ|`, and `r0=ab/k̄−1`): recomputed by hand for
  D1 `(1,4,1)`: `|κ|=3`, window `(2.25,3)`, `k_w=1.55⇒k_w²=2.4025` ✓ inside;
  `r0=4/3−1=1/3` ✓. D2 `(2,4,2)`: `|κ|=4`, window `(4/3,4)`, `k_w=1.70⇒k_w²=2.89` ✓;
  `r0=2−1=1` ✓. Both match the note exactly.

## Independent code audit and re-execution

- `git diff attempts/problem4-connected-moments..attempts/problem4-realisation-gap --
  a17_spectral.py a18_feshbach.py a19_moments.py` is **empty** — the committed,
  twice-verified engines are byte-identical; attempt 20 retargets them only by patching
  module-level globals (`set_family`), which I traced against every top-level constant
  actually defined in `a18_feshbach.py` and `a19_moments.py` (including the
  `a19.OMEGA = a18.OMEGA` re-assignment needed because `a19` imports `OMEGA` *by value*
  from `a18` at import time — a real subtlety the code handles correctly, not by
  accident).
- `grep -niE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` over the note and
  `a20_realisation.py`: **no matches**.
- I independently re-ran `python a20_realisation.py S0` in a fresh shell (numpy
  2.5.2/scipy 1.17.1) without reference to the committed output file. Result: bit-for-bit
  identical to the committed `a20_realisation_out.txt` — `lambda*(1.90)=1.2206436903`,
  Engine `c2=-0.0552946668, c3=+0.0301907685, c4=-0.0026260462` at reduced resolution
  `(M=10, nst=8000)` matching a19's own `M=14, nst=40000` committed headline to all 10
  displayed digits, `trunc_bound=2.633e-05`, `neumann_tail=0.069830`.
- I wrote a **fresh, independent** reimplementation of attempt 7 §2.3's `(V,P)` blow-up
  system (Heun/RK2 integrator instead of RK4, 4th-order central spatial derivatives
  instead of 2nd-order, a different CFL constant, no code shared with
  `a20_realisation.py`), after checking the RHS terms
  (`V_τ=½V_xx+½(θ̄−(θ̄−ᾱ)V)P_x+(κ+βᾱ)V(1−V)−βᾱV`,
  `P_τ=½P_xx+2ᾱV_x−cP`) against attempt 7 §2.3's displayed equations term-for-term —
  they match exactly. Results (`N=256`, and `N=512` for REF):
  - REF `(2,4,1,k_w=1.4)`: **`L*=1.57326` (N=256), `1.57333` (N=512)** — matches attempt
    20's own S4 solver's `1.5732/1.5733` (N=192/384) to 4 decimal digits and attempt 7's
    originally-committed `L*=1.5709` to 0.15%.
  - D1 `(1,4,1,k_w=1.55)`: **`L*=1.91753` (N=256)** — matches attempt 20's claimed
    `L*(D1)=1.9176` (its own S4: `1.9174/1.9176` at N=192/384) to 4 significant figures.
  This is a genuinely independent numerical corroboration (different integrator,
  different-order spatial derivative, different CFL, no shared code) of the S4
  mechanism, both at the control point and at D1 itself.

## Assessment against the task's five checks

1. **Realizability claim**: attempt 20 claims the *opposite* of realizability for the
   a19 kernel — a proof of non-realizability. Checked directly against attempt 1's
   Definition 1.1/§3 (not attempt 20's restatement): correct, as detailed above.
2. **Bifurcation-construction claim**: none is made. §7.1 explicitly states the
   Lyapunov–Schmidt framework as future work ("for the record, and for round 21+") with
   every hard hypothesis (base branch, kernel of the *true* operator, Fredholm/
   transversality/quadratic nondegeneracy) listed as open, not discharged. There is no
   tool-misapplication to check because no tool is actually invoked to produce a second
   equilibrium.
3. **Full-resolution claim**: none is made; §0 and §8.1 state "OP-A remains open, in
   both directions" without qualification, and this is consistent with the actual
   content (a closed *sub-route*, not a closed problem).
4. **Honesty/precision of the reported obstruction**: high. The note is explicit about
   what D1/D2 do *not* show (§6.4 item 2: "D1 is still not realizable... RG.3... RG.4");
   labels the diagonal-slice result "NUMERICAL-with-proven-tail" rather than PROVEN,
   and gives the specific reason (a18's F-chain proofs were adversarially verified only
   at REF, not re-derived symbolically for D1's constants); flags `(ND)` in RG.3 as
   proven only for small `τ`; flags the "freeze obstruction" perturbative loophole in
   §8.3 as an open bet-against-myself point rather than suppressing it. The self-
   consistency stress test against all 19 prior rounds (§8.2) is accurate everywhere I
   checked it (vs a9 R.1, vs a2 Thm A, vs a18 F.4(ii), vs a7 Thm 5.2/Lemma 5.1).
5. **Citations**: no new external literature is load-bearing (the note says so and I
   found nothing to contradict it); internal citations to attempts 1, 2, 7, 8, 9 that
   are load-bearing were checked against the primary notes directly, not attempt 20's
   paraphrase, and all matched.

## What I did not independently complete

The from-scratch `(V,P)` solver's D2 run did not finish before I needed to close this
report (D2 is the informational-only family in attempt 20's own labeling — its proven
tail control fails everywhere in its `λ*>1` lobe, so nothing in the note's verdict rests
on D2's exact numbers; REF and D1, the load-bearing points, both completed and
matched). I did not independently re-run S1–S3's full sweeps line-for-line myself
(verifier #2's committed report records having done exactly that, with exact
reproduction of the D1/D2 sweeps and the D1 `t1=2.00` criterion row); I instead
concentrated my own independent-code effort on S0 (bit-exact, fresh execution) and S4
(fresh, differently-discretized solver, both families that matter), plus the by-hand
re-derivations of RG.1–RG.4 above, which is where the note's genuinely new content —
as opposed to re-invocation of already-twice-verified `a17`–`a19` machinery — actually
is.

## Verdict

**CONFIRMED.** Theorems RG.1–RG.4 are correct and independently re-derived from the
primary sources. Corollary RG.2's consequence — the a19 kernel cannot seed a
bifurcation because it is provably not an equilibrium linearization — is sound. The
diagonal-slice probe is honestly labeled NUMERICAL-with-proven-tail (not PROVEN) and
its own committed numbers reproduce bit-for-bit under fresh, independent execution.
Nothing in attempts 1–19 is refuted. OP-A remains open in both directions.
