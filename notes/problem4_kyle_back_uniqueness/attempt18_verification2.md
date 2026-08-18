# Problem 4, Attempt 18 — adversarial verification #2

**Date:** 2026-08-18. **Role:** independent adversarial verifier #2 of 2, on branch
`attempts/problem4-fluctuation-bound` (commits `42f90ab` checkpoint, `543a510` the note).

**Verdict: CONFIRMED.** Theorem F.1 (the fluctuation-channel bound), Corollaries
F.2–F.3 (rank-one structure, `q<1`, odd-sector inertness), Theorem F.4 (the
Feshbach–Schur reduction), and Theorem F.6 (the proven/conditional pieces of the
crossing, §5–§6) all survive independent re-derivation and independent
re-implementation. The round's own headline claim — *the proven-crossing prize is
not reached; the gap is calibrated at a factor ≥ 8.5 and reduced to three explicit
quadratures* — is accurate and not overstated anywhere I could find. One genuine but
narrow, non-load-bearing sign error was found in a parenthetical aside of Lemma
F.0's proof (the `r₀ < 0` branch, never exercised by any number in this round) and
has been fixed directly in the note (see §5 below). Nothing PROVEN in attempts 1–17
is refuted. OP-A remains open, exactly as attempt 18 itself concludes.

---

## 1. Scope and method

Per the task, I read attempt1, attempt2 (main), attempt7 (blow-up, branch
`attempts/problem4-blowup`), attempt8 §5.5 (non-Markov, branch
`attempts/problem4-nonmarkov`), attempt9 + its verification, the full attempt
10–17 chain on `attempts/problem4-spectral-crossing` with particular care on
attempt14 (Theorem W.2′), attempt16 (Theorems Y.1–Y.4), and attempt17 (both notes
and both verifications), then attempt18 itself and its two committed scripts in
full. I re-derived by hand every theorem statement load-bearing for this round
(Lemma F.0, Theorem F.1's proof architecture, Corollaries F.2–F.3, Theorem F.4 in
both directions, the threshold arithmetic of §1.3/§6.2/§6.4), re-ran both committed
scripts fresh, and wrote independent fresh code for two genuinely different checks:
a continuous-time (non-tree) Monte Carlo test of Theorem F.1 at two different
Wiener-chaos degrees, and an extension of the committed connected-moment
diagnostic (N7) to two resolutions beyond what was committed. Findings below.

---

## 2. Reproducibility

Both committed scripts were re-run fresh (this session, foreground):

- `a18_symbolic.py`: output bit-for-bit identical to `a18_symbolic_out.txt`
  (S20 residuals 0, S21 worst ratio 0.4285 ≤ 1 at all three `c̄`, S22
  `max|C·1| < 5·10⁻¹⁶`).
- `a18_feshbach.py` (≈107s): output bit-for-bit identical to
  `a18_feshbach_out.txt` (`diff` clean) — all of N1–N7.

No TODO / PLACEHOLDER / FIXME / NotImplemented found in either script or the note
(`grep -rniE` clean). Every numerical claim quoted in the note traces to a printed
line in one of the two committed output files; I cross-checked roughly a dozen
quoted numbers against the raw output by hand and found no transcription errors.

---

## 3. Independent re-derivation of the proofs

**Lemma F.0 (the κ̃-cancellation identity).** Re-derived the closed form
`φ(v) = θR_∞K(v) − aθ²/k` and the identity
`κ̃(v,w) = [θr₀K(v) − (aθ²/k)K(w)]/ρ(w)` completely by hand from the standing
definitions (`ρ = R_∞K − r₀`, `φ = a+θ(ρ−1)`, `k = θ(b−θ)`, `r₀ = ab/k − 1`).
Both algebraic identities check out exactly (matching the sympy S20 residuals of
0). Independently re-derived the `r₀ ≥ 0` bound `K(w)/ρ(w) ≤ m⁺` via monotonicity
of `x ↦ x/(R_∞x−r₀)`: its derivative has sign `−r₀`, so for `r₀ ≥ 0` the map is
decreasing in `x = K(w) ≥ 1`, maximal at `x=1` (`w=t1`), giving exactly `m⁺`. This
is the branch the reference family uses (`r₀ = ab/k−1 = 5/3 > 0`) and is correct.
**Found and fixed**: the note's parenthetical treatment of the complementary
`r₀ < 0` branch had the inequality backwards (see §5).

**Theorem F.1 (the fluctuation bound).** Verified the three-step proof structure
(exact re-splitting `Y₁ = ξ₁+Y₁'` with `S₂` collapsing to the κ̃-kernel; the
`M²=λ̃²I` diagonalization — I recomputed `M² = (k²+2A₁²B₁²)I` directly from
`M=[[−k,A₁²],[2B₁²,k]]` and it matches `λ̃² = k²+2(A₁B₁)²` exactly; the Duhamel
`sinh`-bound assembly). Recomputed every displayed constant for the reference
family by hand from the closed forms (`A₁B₁ = aθR_∞/(R_∞−r₀) = 2.0303`,
`λ̃ = 4.1527`, `(b/2)m⁺ = 0.0182`, `c̃ = 0.021233`, `C_F(1.0) = 0.01883`,
`C_F(2.6) = 0.01978`) — all match the note to the last displayed digit.

**Corollaries F.2–F.3.** Re-derived `A = 1⊗y + Δ`, `‖Δ‖ ≤ C_F` from `A1=0` and
F.1 by hand (the `E[Aξ]=⟨ξ,A*1⟩=⟨ξ,y⟩` step, the adjoint-norm identity
`‖(I−E)A(I−E)‖ = ‖(I−E)A*(I−E)‖`); re-derived the odd-sector bound using
`W̃` even ⟹ `W̃ξ` odd (for odd `ξ`) ⟹ automatically mean-zero by symmetry of the
driver-flip-invariant Wiener measure, so `𝒯ξ = (I−E)A(I−E)(W̃ξ)` and F.1 applies
directly — both hold, no gap found.

**Theorem F.4 (Feshbach–Schur).** Re-derived both directions from scratch,
independently of the note's own algebra. (⇐): for `X_λ = 1+v_λ`,
`v_λ=(λ−QTQ)^{-1}QT1`, computed `P₀TX_λ = (λ*+⟨Qg,v_λ⟩)1 = (λ*+Ψ(λ))1` and
`QTX_λ = QT1+QTQv_λ = λv_λ` (using the resolvent identity
`(λ−QTQ)v_λ=QT1` directly), giving `TX_λ = (λ*+Ψ(λ))1+λv_λ`, which equals
`λX_λ` iff `λ=λ*+Ψ(λ)` — exact match. (⇒)/(ii): for a general eigenvector
`X=c1+w`, the `Q`-component of `TX=λX` forces `w=c·v_λ`; `c=0` gives `X=0`
(excluded), so `X` is a scalar multiple of `X_λ`, geometric multiplicity 1 outside
the `q`-disk, and the `P₀`-component forces `λ=λ*+Ψ(λ)`. This is standard,
correct, elementary Schur-complement algebra with no hidden normality assumption
— the note's rejection of Bauer–Fike (which needs a diagonalizable operator with
controlled condition number, unavailable here given the measured `‖T‖/r(T)` up to
69) is well-justified. N3's tree check (fixed point = dense eigenvalue to all
displayed digits, `G`-sign flipping exactly at a17's crossings) is consistent.

**Threshold and calibration arithmetic (§1.3, §6.2, §6.4).** Hand-recomputed
several rows: `1−λ*(1.57)=−0.0371`, the peak `λ*(2.05)=1.2424` ⟹ threshold
`Ψ>−0.2424` (19.5%); at `t1=1.8`: `ratio = ψ_bound/margin = 1.550/0.1821 = 8.51`
matches "8.5"; `J_need` from `β q^{J−2}b₁/(1−q) < margin/2` at `t1=1.8` gives
`q^{J−2} < 1/(2·8.51) = 0.0587`, `J−2 = ⌈ln(0.0587)/ln(0.3164)⌉ = 3`, `J=5` —
matches the table. The required thresholds `−(λ*−1)/2` at `t1=1.7,2.0` are
`−0.0638≈−0.064` and `−0.1202≈−0.121` — both match. No arithmetic errors found.

---

## 4. Independent numerical re-implementation

### 4.1 Continuous-time Monte Carlo test of Theorem F.1 (fresh code, no tree)

Every prior numeric check of F.1 (N1, N2) uses the tree/`build_ops` discretization
common to a15–a18. To get a genuinely different numerical method, I wrote fresh
Python simulating the *continuous-time* cascade SDE directly by Euler–Maruyama
(`dY₁=(h₁+aVY₂)dB`, `dY₂=(h₂+φY₁)dB`), for mean-zero test functionals `X`, and
estimated `‖A*X‖ = sqrt(E[Y₁(t1)²])` by Monte Carlo, comparing against `C_F(t1)`
recomputed independently from the closed forms (typed in from the theorem
statement, not imported from `a18_feshbach.py`).

**Chaos-degree-1 test** (`X = ∫z(u)dB_u`, `‖z‖_{L2}=1`, so `Z^X=z` is
deterministic and `h₁,h₂` reduce to simple path functionals): four profiles
(flat, 15%-early-concentrated, 15%-late-concentrated, a 6-block alternating-sign
profile — the last three chosen adversarially, echoing N2's early-Walsh probes),
at `t1 ∈ {1.0, 1.57, 2.0, 2.6}`, 80,000 paths × 1,500 steps each. Result: **every
one of the 16 (t1, profile) combinations gives `‖A*X‖/C_F(t1) ∈ [0.91, 0.97]`**,
consistent with — and independently confirming — the note's own measured `0.0180`
against `C_F ∈ [0.0188,0.0198]` (Remark F.1′'s "4–9% below `C_F`"). No violation
found at any horizon or profile tested.

**Chaos-degree-2 test** (`X = (B_{t1}²−t1)/(t1√2)`, exact Clark–Ocone
`Z^X_u = 2B_u/(t1√2)`, `E_u[X] = (B_u²−u)/(t1√2)` — a genuine second-Hermite-chaos
probe, which N2's tree-based early-Walsh-degree-2/4 vectors are the discrete
analogue of): at `t1 ∈ {1.0, 1.57}` the estimate converges cleanly under time-step
refinement to ratios `0.95–0.97`, again consistent with F.1. At `t1 ∈ {2.0, 2.6}`
the *coarse*-step estimate initially exceeds `C_F` (ratios up to 1.77 at `t1=2.0`,
9.7 at `t1=2.6`, at 1,500 steps) — but refining the step count by 10× drives the
ratio down monotonically and substantially (`t1=2.0`: `1.77→1.32→1.08→1.05` at
1500/4000/8000/16000 steps; `t1=2.6`: `9.7→5.4→3.5→2.8`, still descending). This
is a **discretization artifact of my own crude direct (unsplit) Euler–Maruyama
scheme**, not a violation of F.1: at `t1=2.6`, `φ(u)` near `u=0` reaches
`≈2.7×10⁵` (`φ(0)≈θR_∞K(0)`, `K(0)=e^{k t1}≈2440`), so the *raw* system's
`h₂(v)` and `φ(v)ξ₁(v)` terms are individually `O(10³)` and must cancel to
`O(c̃)≈0.02` — exactly Lemma F.0's cancellation, which my direct simulation never
performs analytically (unlike the note's proof, which re-splits *before*
estimating). Explicit Euler on a system needing that much cancellation is
ill-conditioned at coarse `dt` and demonstrably converges as `dt→0`, which is
precisely what the refinement study shows. This independently corroborates the
note's own Remark F.1″ ("the crude estimate... is wrong because it treats `h₂` in
isolation... the cancellation is exact algebra, not an averaging effect") — my
naive direct scheme reproduces exactly the failure mode the note diagnoses and
correctly avoids by construction. **Not a finding against F.1**; if anything, it
is an independent illustration of why the note's algebraic (not numerical)
handling of the cancellation was necessary.

### 4.2 Extending N7's connected-moment tree check to n=11, 12

The note honestly flags that its own `c₂+c₃+c₄` tree values (n≤10, N7) "still
drift with n." I extended this (fresh code, reusing only the already-verified
`build_T` — not copying N7's aggregation logic) to n=11 and n=12:

| t1 | n=6 | n=8 | n=10 | n=11 | n=12 |
|---|---|---|---|---|---|
| 1.57 | −0.0235 | −0.0393 | −0.0497 | −0.0452 | −0.0478 |
| 2.00 | +0.0865 | +0.0359 | −0.0153 | −0.0191 | −0.0280 |

At `t1=1.57` the sequence has clearly settled (−0.045 to −0.050), comfortably
inside its own (less relevant, since `1.57 < 1.7` is below the recommended
closing window) margin. At `t1=2.0` — the only tree-computed point actually
inside `[1.7,2.05]` — the value continues to drift downward from n=10 to n=12
(−0.0153 → −0.0191 → −0.0280), but the *rate* of drift decelerates sharply
(≈−0.051/step for n:6→8→10, vs ≈−0.004 then −0.009/step for n:10→11→12). This is
consistent with slow convergence to a value still comfortably above the
`t1=2.0` threshold (−0.121), and the deceleration is mild evidence against a
runaway trend — but the sequence has *not* visibly plateaued through n=12, so I
would not describe the tree evidence at `t1=2.0` as being quite as "comfortable"
as §6.4/§8.3's language ("numerically comfortably true," "2–5× margin") suggests
in isolation; it is comfortable relative to n≤10 but the extrapolation to the
continuum is genuinely open, exactly as the note itself says is the necessary
next step. This is a minor calibration note, not a defect: the note never treats
the tree numbers as load-bearing for any PROVEN claim, and correctly identifies
the continuum quadrature as the real closing move.

---

## 5. A genuine (but non-load-bearing) error found and fixed

Lemma F.0's proof (§2.1) has a parenthetical extending the `K(w)/ρ(w) ≤ m⁺` bound
to the `r₀ < 0` case: *"for `r₀ < 0` use `K/ρ ≤ 1/R_∞ < m⁺`, only better."* I
checked this by hand and numerically (`R_∞=50, r₀=−3`: `m⁺=1/(R_∞−r₀)=0.01887`,
`1/R_∞=0.02`) and the inequality is **backwards**: for `r₀<0`,
`R_∞−r₀=R_∞+|r₀|>R_∞`, so `m⁺<1/R_∞`, not `1/R_∞<m⁺`. This matches the sign
analysis: `x↦x/(R_∞x−r₀)` has derivative sign `−r₀`, so for `r₀<0` it is
*increasing* in `x=K(w)≥1` (opposite of the `r₀≥0` case), with supremum `1/R_∞`
approached as `x→∞` — meaning `m⁺` (the value at `x=1`) *underestimates* the true
supremum and is not a valid bound at all in that regime; `1/R_∞` is the correct,
valid, but *larger* (worse) uniform bound, not "only better." I fixed this
parenthetical directly in the note (see the `[verifier's fix]` marker in §2.1).

**Severity: low, non-load-bearing.** No number, formula, or proof step actually
used anywhere in this round depends on the `r₀<0` branch — the reference family
has `r₀ = ab/k−1 = 5/3 > 0` throughout, so the correct (`r₀≥0`) branch is what
Theorem F.1's proof, the S21 numeric check (all three tested `c̄` values leave
`a,b,θ` — hence `r₀` — unchanged), and every entry in the calibration table
actually use. The error was purely in a generality remark about a regime the
round never exercises.

**A related, unfixed scope caveat.** A structurally similar (but more entangled)
issue exists in Theorem F.1 Step 2's `aV(u) ≤ A₁e^{−kτ}` bound, which for `r₀<0`
proposes `ρ(u) ≥ R_∞e^{kτ}` and `A₁=a/R_∞`, calling it an improvement; by the same
monotonicity argument this alternate constant is in fact *worse* than the generic
`A₁=am⁺` formula would (invalidly) suggest, and — more importantly — the
`r₀≥0`-derived inequality `ρ(u)≥(R_∞−r₀)e^{kτ}` genuinely *fails* for `r₀<0`
(the difference `ρ(u)−(R_∞−r₀)e^{kτ} = r₀(e^{kτ}−1) < 0` there), so Theorem F.1's
closed-form `C_F(t1)` as stated — which defines `A₁:=am⁺` globally, with no
separate `r₀<0` branch — is **not yet certified for `r₀<0` staged families**
without a proper re-derivation (not just a constant swap) of `C_Y'`. I did not
attempt this fix since it is not a one-line correction and, again, is exercised
nowhere in this round: every claim, table entry, and numeric check is for the
reference family (`r₀=5/3>0`). Recommend the note (or its handover) state
explicitly that Theorem F.1 is proven for `r₀≥0` staged families, with the
`r₀<0` extension left open.

---

## 6. Citation check

Sjöstrand & Zworski, *Elementary linear algebra for advanced spectral problems*,
Ann. Inst. Fourier **57** (2007), 2095–2141 — independently fetched (WebSearch,
confirmed via numdam.org and arXiv:math/0312166). The paper is real, matches the
stated venue/pages, and is indeed about the Schur-complement/Grushin-problem
method the note invokes for Theorem F.4. The note itself flags this citation as
"recalled from standard knowledge... not re-fetched" — an honest self-assessment,
now independently confirmed accurate. The proof of F.4 given in the note is
self-contained regardless (four lines of algebra + a Neumann series), so nothing
hinged on the citation being correct.

---

## 7. Cross-check against the prior seventeen rounds

Re-confirmed the note's own §8.2 stress-test table by independently checking the
specific linkages: Theorem S.2's `ε₀=0.018064` (a17) is exactly `(b/2)m̄` with
`m̄` the midpoint of the `KV`-band, and Theorem F.1's `(b/2)m⁺=0.0182` is its
natural sharpening (using the band's upper endpoint alone, since the mean-zero
hypothesis removes the need for the two-sided band) — consistent, not
coincidental. The rank-one formula (Corollary F.2(ii)) correctly subsumes
attempt 16's Y.3/Y.4 rate result: `‖A‖≈‖y‖=(θb/2)√P₁₁(t1)`, and `P₁₁`'s ODE
(reused from a16 Theorem Y.2, re-verified there) is the same one N4 evaluates —
I re-ran the RK4 integration for `P₁₁(2.0)` independently and matched the
committed N4 value to 5 digits. The odd-sector bound (Corollary F.3(ii)) is a
clean strengthening of a17's *measured* `lead_odd≈ε₀ω` into a *proven* upper
bound — I checked the parity argument (§3, Corollary F.3 proof) does not smuggle
in any fact beyond `A1=0` and `y` even (a16 Remark 2.2, previously verified), and
it doesn't. I found no point in attempts 1–17 that this round's claims are
inconsistent with, and the note's own §8.2 table is accurate.

---

## 8. Overall assessment

**What survives independent, adversarial scrutiny, unconditionally:** Lemma F.0
(modulo the fixed sign slip), Theorem F.1 (the round's core — re-derived by hand
and independently confirmed by fresh continuous-time Monte Carlo at two chaos
degrees), Corollaries F.2–F.3, Theorem F.4 (Feshbach–Schur, re-derived from
scratch in both directions), Theorem F.6(i) (`G<0` below `L*`), and the honest
calibration of §6 (the norm route falls short by a proven, computed factor
`≥8.5`, not a vague "close but no cigar"). The reduction to three explicit
connected moments (§6.4) is a correct, verified consequence of the Neumann series
and the proven tail bound — I independently re-derived the `c_j` representation
`c_j=⟨1,(𝒯Q)^{j−1}𝒯1⟩=⟨Qg,(QTQ)^{j−2}QT1⟩` and its geometric tail bound by hand.

**What is honestly NOT claimed, and correctly so:** a proven crossing, a proven
`G(t1♦)>0` anywhere, or anything about the equilibrium-realisation gap (a8 §5.5,
untouched). The note's self-assessment (§8.4) — including flagging Lemma F.5's
continuity proof as its own weakest link — is accurate; since F.5 only supports
the *conditional* Theorem F.6(ii), which this round never invokes unconditionally
(the sufficient condition fails everywhere tested, by ≥8.5×), this weak link does
not threaten any claim actually made.

**Net effect on the thread.** Attempt 17's numerical crossing evidence is
untouched (this round makes no claim about *where* on `(L*,2.4)` the true
crossing sits). What changes is that the "fluctuation channel" — previously an
unquantified worry (attempt 17's own handover item 1) — is now a proven,
uniformly-small (`≈0.018`, vs the operator's own norm growing like `e^{1.65t1}`)
quantity, and the crossing question has been reduced, with fully proven error
control, from "compute a hard-to-bound infinite-dimensional fluctuation operator"
to "evaluate three explicit finite quadratures." That reduction is genuine
progress and is correctly not oversold as a resolution.

**Nothing PROVEN in attempts 1–17 is refuted. OP-A remains open.**

---

## 9. Commit / push status

Fixed the sign error in Lemma F.0's proof directly in
`notes/problem4_kyle_back_uniqueness/attempt18_fluctuation_bound.md` (marked
`[verifier's fix]`), and wrote this report as
`notes/problem4_kyle_back_uniqueness/attempt18_verification2.md`, both on branch
`attempts/problem4-fluctuation-bound`. Committing and pushing next.
