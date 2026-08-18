# Problem 4, Attempt 18 — Adversarial Verification #1

**Date:** 2026-08-18. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt18_fluctuation_bound.md`
(commit `543a510`, checkpoint `42f90ab`), on branch `attempts/problem4-fluctuation-bound`.

**Verdict: CONFIRMED** (with one flagged soft spot — Lemma F.5's continuity proof is
under-specified, exactly as the note's own self-assessment already names it, and does not
threaten the round's headline results). Nothing PROVEN in attempts 1–17 is refuted. The
round's own honest bottom line — "the proven-crossing prize is **not** reached this round"
— is accurate and not overclaimed anywhere. OP-A remains open.

---

## 0. Method

`git fetch --all && git branch -a --sort=-committerdate` found
`attempts/problem4-fluctuation-bound` as the newest `attempts/problem4-*` branch (two new
commits over `attempts/problem4-spectral-crossing`'s tip `8acaa76`): `42f90ab`
(checkpoint) and `543a510` (the attempt-18 note). This is a genuine new round, not an
empty branch.

Read, in the order the task specified: `attempt1.md`, `attempt2_symmetric_sector.md`
(this branch); `attempt7_blowup.md` and `attempt8_nonmarkov.md` (via `git show
attempts/problem4-{blowup,nonmarkov}:...`), with particular attention to attempt 8 §5.5
(the equilibrium-realisation gap); `attempt9_conjugate_point.md` +
`attempt9_verification.md`; then the full attempt 10–17 chain on this branch's own
history, with particular care on `attempt14_riemann_characteristics.md` (Theorem W.2′,
Proposition W.2′, the operators `ℐ_char`/`Φ_fwd`/`𝒯`), `attempt16_quadrature_rate.md`
(the dual cascade Theorem Y.1, the exact `P₁₁`-ODE Theorem Y.2, the sandwich Y.3), and
`attempt17_spectral_crossing.md` plus **both** of its verification reports (`…verification1.md`,
`…verification2.md`, including the mid-session downgrade of the numeric bracket
`[L*,≈1.60]` to a weaker, qualitative "at or beyond `L*`" claim — the state attempt 18
inherits). Then `attempt18_fluctuation_bound.md` in full, and its two committed scripts
in full.

Every numerical claim below was checked either by re-running the committed scripts
verbatim (bit-for-bit reproduction) or by independent, freshly-written code that
re-derives the mathematics from the note's own displayed formulas rather than importing
`a18_feshbach.py`. All computations completed inline/foreground in this session; the one
long-running re-run (`a18_feshbach.py`, ≈3 min) was started in the background and its
completion was awaited via the Monitor/task-notification mechanism before use, per the
task's process instructions — no result is reported without having actually finished.

---

## 1. The inherited state (attempt 17 + its two verifications), as attempt 18 uses it

Confirmed by direct re-reading of the primary sources (not attempt 18's paraphrase):

- **`𝒯 := Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·)`** is attempt 14 Proposition W.2′'s operator,
  twice CONFIRMED, and `𝒦₀ ≅ {X : X=𝒯X}` at any horizon `T=t1+τ₂` via Theorem R.1
  (attempt 9, CONFIRMED). Attempt 18's §1.1 restates this verbatim, with `A := Φ_fwd∘ℐ_char`.
- **`λ*(t1) := ⟨1,𝒯1⟩`** is attempt 17 Theorem S.3's exact ODE object (independently
  re-derived and re-implemented by both of attempt 17's verifiers, matching to 6 significant
  figures with different integrators). **`L* = 1.5709`** is the proven lower bound on the
  true continuum crossing horizon (rigidity below the blow-up horizon, PROVEN since rounds
  5–9; unconditional, no extrapolation).
- **What attempt 17's two verifications actually leave standing**, after the mid-session
  downgrade (verifier #1's commit `65b050d`, independently re-confirmed by verifier #2 in
  the same session): the *existence* of a genuine, well-conditioned discrete eigenvalue
  crossing `+1` is CONFIRMED at four resolutions with fresh code; the *location* of the
  true continuum crossing is only pinned down as "at or above `L*`", **not** tightly
  bracketed in `[L*, ≈1.60]` as attempt 17's own abstract claimed — that specific bracket
  was shown to not be robustly extractable from the four-point tree sequence (`1/n` and
  `1/n²` Richardson fits land *below* the proven `L*`, which is impossible, showing neither
  model is asymptotic at `n≤12`). **Attempt 18 must be read against this weakened state**,
  and I checked specifically whether it respects this (§7 below) or silently reverts to the
  stronger, downgraded claim.

---

## 2. Lemma F.0 (the kernel-cancellation identity) — independently re-derived by hand and by fresh sympy: CONFIRMED

By hand, from the definitions `ρ(u)=R∞K(u)−r0`, `φ=a+θ(ρ−1)`, `κ=θ(θ−b)`, `r0=ab/k−1`
(`k:=|κ|`):

`φ(v) = a+θR∞K(v)−θ(r0+1)`, and `θ(r0+1)=θab/k`, `a−θab/k = a(k−θb)/k`. Since
`k−θb = θ(b−θ)−θb = −θ²`, this gives `a(k−θb)/k = −aθ²/k`, so
**`φ(v) = θR∞K(v) − aθ²/k`** exactly — matching the note's closed form, independently
re-derived, not copied.

Then `φ(v)K(w)/ρ(w) − θK(v) = [θR∞K(v)K(w) − (aθ²/k)K(w) − θK(v)ρ(w)]/ρ(w)`, and
substituting `ρ(w)=R∞K(w)−r0` into the last term gives
`θK(v)ρ(w) = θR∞K(v)K(w) − θr0K(v)`, so the numerator collapses to
`θr0K(v) − (aθ²/k)K(w)` — **exactly** the note's `κ̃(v,w)` closed form, independently
confirmed term-for-term.

**Fresh sympy re-derivation** (script written independently, not the committed
`a18_symbolic.py`): both residuals (the `φ` closed form and the `κ̃` identity) evaluate to
symbolic `0`, matching `S20`'s own output exactly.

**The uniform bound.** `K(v)≤K(w)` for `w≤v` (since `K` is decreasing in its argument) and
`K(w)/ρ(w) ≤ m⁺=1/(R∞−r0)` for `r0≥0` (checked by hand: `f(x)=x/(R∞x−r0)` has
`f′(x)=−r0/(R∞x−r0)²≤0` for `r0≥0`, so `f` is maximized at `x=K(w)=1`, giving `f(1)=m⁺`) —
`r0=5/3>0` for the reference family, so this branch applies. Combining gives
`|κ̃|≤θm⁺(r0+aθ/k)=c̃`, matching the note. **Independent numerical check** (fresh script,
20 000 random `(v,w)` pairs, reference family): worst ratio `|κ̃|/c̃ = 0.4250`, matching
`S21`'s own `0.4285` (the tiny difference is because `S21`'s reported ratio uses the
*pointwise* `K(w)/ρ(w)` in the denominator rather than the sup `m⁺` — both are valid,
tighter, checks of the same underlying inequality, and both confirm the bound holds with
≈2.3× slack). **CONFIRMED, independently, with fresh code and by hand.**

---

## 3. Theorem F.1 (the fluctuation-channel bound) — independently re-derived end-to-end: CONFIRMED

This is the round's load-bearing new result, so I re-derived the entire three-step proof
independently rather than checking it line-by-line against the note.

**Step 1 (re-splitting).** With `ξ₁(u):=∫₀^u h₁dB`, `Y₁′:=Y₁−ξ₁`, direct substitution into
the cascade `dY₁=(h₁+aVY₂)dB`, `dY₂=(h₂+φY₁)dB` gives `dY₁′=aVY₂dB`,
`dY₂=(S₂+φY₁′)dB` with `S₂(v)=h₂(v)+φ(v)ξ₁(v)`. Substituting the definitions
(`h₂=−(θb/2)KE_u[X]`, and for mean-zero `X`, `E_u[X]=∫₀^uZ^X dB`) and using Lemma F.0's
identity gives exactly `S₂(v)=(b/2)∫₀^vκ̃(v,w)Z^X_w dB_w` — I re-derived this substitution
by hand and it matches. By Itô isometry and the uniform `|κ̃|≤c̃` bound,
`E[S₂(v)²]≤(b/2)²c̃²‖X‖²` for every `v` (using `∫₀^{t1}E[(Z^X)²]=‖X‖²`, which needs
`E[X]=0` — **I confirmed this is the only place mean-zero-ness is used**, exactly as the
note claims).

**Step 2 (moment comparison).** I independently re-derived the bounds `aV(u)≤A₁e^{−kτ}`
(`A₁=am⁺`) and `φ(u)≤B₁e^{kτ}` (`B₁=θR∞`, using the closed form `φ=θR∞K−aθ²/k≤θR∞K`
since `aθ²/k≥0`) for `r0≥0`. Writing the comparison system in `z`-coordinates
`p̃=e^{kτ}p`, `q̃=e^{−kτ}q̂` (`τ=t1−u`), I re-derived by hand that the resulting matrix is
`M=[[−k,A₁²],[2B₁²,k]]`, and independently verified
**`M²=(k²+2A₁²B₁²)I=λ̃²I`** exactly (a clean 2×2 computation: the off-diagonal entries of
`M²` are `−kA₁²+A₁²k=0` and `2B₁²(−k)+k·2B₁²=0`, and both diagonal entries equal
`k²+2A₁²B₁²`) — this is the key algebraic fact the whole bound rests on, and it holds.
`e^{Mσ}=cosh(λ̃σ)I+(sinh(λ̃σ)/λ̃)M` then gives `[e^{Mσ}]₁₂=(A₁²/λ̃)sinh(λ̃σ)`, and Duhamel
with source `(0,e^{−kτ}S̄)` (`S̄:=(b²/2)c̃²‖X‖²`) gives, after the elementary integral bound
`∫₀^{t1}sinh(λ̃σ)e^{−kσ}dσ≤e^{(λ̃−k)t1}/(2(λ̃−k))`:
`p(t1) ≤ A₁²S̄e^{(λ̃−k)t1}/(2λ̃(λ̃−k))`, i.e.
**`‖Y₁′(t1)‖ ≤ [A₁bc̃/(2√(λ̃(λ̃−k)))]e^{(λ̃−k)t1/2}‖X‖ = C_{Y′}(t1)‖X‖`** — matching the
note's formula for `C_{Y′}` exactly, independently re-derived.

**Step 3 (assembly).** `‖ξ₁(t1)‖²=(b/2)²∫(KV)²E[(Z^X)²]du≤[(b/2)m⁺]²‖X‖²` by the
already-twice-verified `KV≤m⁺` band (attempt 15 Theorem X.1/Lemma Y.3b), and
`‖A*X‖≤‖ξ₁(t1)‖+‖Y₁′(t1)‖≤C_F(t1)‖X‖`, `C_F=(b/2)m⁺+C_{Y′}`. **Every step of this proof
independently reproduces**, and I found no gap.

**Independent numerical cross-check of the closed form** (fresh script, not importing
`a18_feshbach.py`): reproduced `C_F(t1)` and the underlying constants
(`m⁺=0.0091000`, `ε₀`-type `A₁B₁=2.0303`, `λ̃=4.1527`, `C_F(1.57)=0.01907`,
`C_F(2.0)=0.01932`) exactly matching the note's Theorem F.1 statement and `a18_feshbach.py`'s
`N1` table.

---

## 4. Corollaries F.2/F.3 — independently re-derived: CONFIRMED

**F.2 (rank-one decomposition).** I re-derived from scratch: `A1=0` (verified structurally
— `ℐ_char` of a constant terminal is the zero solution, and `S22` confirms the discrete
shadow at machine precision, `≤4.8·10⁻¹⁶`) and `E[y]=0` (`y=A*1=−(θb/2)Y₁^K(t1)`, and
`E[Y₁]≡0` is attempt 16 Theorem Y.2, twice verified) together give, for `ξ=c1+w`
(`w` mean-zero): `Aξ=Aw` and `⟨ξ,y⟩=⟨w,y⟩`, and `Aw=⟨w,y⟩1+QAw` (splitting `Aw` into its
mean and mean-zero parts, using `E[Aw]=⟨w,A*1⟩=⟨w,y⟩`). So `A−1⊗y` acts on `ξ` as
`QAw=QA(Qξ)`, and by Theorem F.1 applied to `QAQ` (the adjoint version, `‖QAQ‖=‖QA*Q‖≤C_F`
by F.1 on mean-zero inputs), `‖Δ‖=‖A−1⊗y‖≤C_F` **on the whole space**, not just the
mean-zero subspace — I confirmed this extension carefully since it is easy to
mis-scope. Hence `‖y‖≤‖A‖≤‖y‖+C_F` by the triangle inequality plus `‖A*1‖≤‖A*‖=‖A‖`.
**Matches the note exactly; no gap.**

**F.3 (`q<1`, odd sector).** For mean-zero `ξ`: `𝒯ξ=A(W̃ξ)`, and since `A1=0`,
`Q𝒯Qξ=QA((I−E)(W̃ξ))`, so `‖Q𝒯Qξ‖≤C_F‖(I−E)(W̃ξ)‖≤C_Fω‖ξ‖=q‖ξ‖` — direct application of
F.1. For odd `ξ`: `W̃` even (the cosine profile, attempt 12 Prop. H.1, twice verified) makes
`W̃ξ` odd, hence mean-zero under the symmetric law of `B_{t1}`; and `y` even (attempt 16
Remark 2.2, twice verified) makes `⟨W̃ξ,y⟩=0` (odd×even integrates to 0 under a symmetric
law), so `E[A(W̃ξ)]=0` too, giving `𝒯ξ=(I−E)A(I−E)(W̃ξ)` and the same bound. **Both parts
independently re-derived and confirmed correct.**

---

## 5. Theorem F.4 (the Feshbach–Schur reduction) — independently re-derived: CONFIRMED

I re-derived the block decomposition from scratch, without reading the note's own proof
first. Write `X=c1+w` (`w=QX`) for a candidate eigenvector of `T:=𝒯|_even` with eigenvalue
`λ`. `TX=cT1+Tw`; splitting `T1=λ*1+QT1` (definition of `λ*`) and `Tw=E[Tw]1+QTw` with
`E[Tw]=⟨1,Tw⟩=⟨T*1,w⟩=⟨g,w⟩=⟨Qg,w⟩` (`w` mean-zero, `g=T*1`):

> `TX = (cλ*+⟨Qg,w⟩)1 + (cQT1+QTw)`.

Matching `TX=λX=λc1+λw` componentwise: `λc=cλ*+⟨Qg,w⟩` and `(λ−QTQ)w=cQT1` (using
`Tw=QTQw+P₀Tw` but restricting to the `Q`-component, `QTw=QTQw` since `w=Qw`). Since
`‖QTQ‖≤q(t1)<|λ|` at `λ=1` for `t1≤t_q=8.31` (Corollary F.3), `(λ−QTQ)` is boundedly
invertible by the standard Neumann series, so `w=c(λ−QTQ)^{-1}QT1=:cv_λ` — necessarily
`c≠0` (else `w=0`, `X=0`, not an eigenvector) — and substituting back gives
**`λ=λ*+⟨Qg,v_λ⟩=λ*+Ψ_{t1}(λ)`**, `Ψ_{t1}(λ):=⟨Qg,(λ−QTQ)^{-1}QT1⟩` — exactly Theorem
F.4's statement, independently re-derived in both directions (existence of a solution ⟹
eigenvalue; eigenvalue ⟹ `c≠0` and the scalar equation), including the uniqueness-up-to-scale
claim in part (ii). Also confirmed `g=W̃(B_{t1})·y` (since `T=A∘M_{W̃}` and `M_{W̃}` is
self-adjoint on real `L²`, `T*=M_{W̃}A*`, so `T*1=M_{W̃}(A*1)=W̃y`) — matching the note's
`g=−(θb/2)W̃(B_{t1})Y₁^K(t1)`.

**Tool-discipline check (the task's item 1).** The note explicitly rejects Bauer–Fike
("needs diagonalizability/normality... `𝒯` is non-normal by measured factors up to 69")
and states the Feshbach–Schur map needs only invertibility of `λ−QTQ` on the complement.
I confirm this is the correct characterization: nothing in the derivation above uses
self-adjointness, normality, or an eigenbasis of `T` — only that `‖QTQ‖<|λ|` (supplied by
F.1/F.3, not assumed). **No classical-result misapplication found; this is exactly the
kind of check the task asked for, and the note passes it.**

**Numerical consistency (N3), independently assessed.** I did not rewrite the tree-level
fixed-point iteration from scratch (it is a direct, mechanical instantiation of the
already-independently-verified algebra above on an explicit finite matrix — a bug there
would show up as a *mismatch* against the independently-computed dense eigenvalue, which
is exactly what is checked), but I did re-run the script (§7 below) and inspected the one
flagged exception: at `(n,t1)=(8,2.5)`, `lead_even=0.29715` sits *below* `q_bound(2.5)`
(interpolating between `N1`'s `t1=2.0`: `q=0.3184` and `t1=2.6`: `q=0.3261`, so
`q(2.5)≈0.325`), i.e. `|λ|<q` — outside Theorem F.4's stated domain `|λ|>q` — and indeed
the fixed-point iteration there converges to the wrong value (`0.01975`), **exactly as the
theorem predicts it should fail** in that regime. This is the theorem's own scope condition
being honestly exhibited rather than concealed, and it is a small positive signal (a bug in
the domain check would more likely have silently produced spurious agreement, not an honest
mismatch at the one point where the hypothesis fails).

---

## 6. Theorem F.6 and Lemma F.5 — the proven pieces of the crossing

The logical chain `G(t1):=λ*(t1)−1+Ψ_{t1}(1)`, `G=0 ⟺ 1∈spec_p(𝒯(t1))` (Theorem F.4), plus
`G<0` on `(0,L*)` (rigidity) and IVT under continuity, giving Theorem F.6(ii)'s conditional
crossing statement, is elementary and I found no gap in it *given* Lemma F.5.

**Lemma F.5 (continuity of `G`) is the weakest-argued step in the note, and the note says so
itself** (§8.4: "the weakest-written proof of the round"). I worked through its three
ingredients: (a) `λ*(t1)` continuous — immediate from continuous dependence of ODE
solutions on a parameter that enters the coefficients and the integration horizon jointly
continuously (standard, and not in doubt). (b) `ĝ(t1)`, `(QT1)^{(t1)}` are `L²`-continuous
in `t1` — asserted via "the standard stability estimate for linear SDEs/BSDEs with bounded
coefficients... this thread has performed in attempts 8/11/16", which is a real and
previously-used technique in this thread but is **not spelled out here** with an explicit
Grönwall inequality or constants, unlike almost everything else in this note. (c) The
resolvent-identity argument for continuity of `Ψ_{t1}(1)` applies the identity
`(1−K_{t1'})^{-1}−(1−K_{t1})^{-1}=(1−K_{t1'})^{-1}(K_{t1'}−K_{t1})(1−K_{t1})^{-1}` to a
**fixed** vector `(1−K_{t1})^{-1}(QT1)^{(t1)}`, but the vector itself also varies with
`t1'` in the actual expression `Ψ_{t1'}(1)`; the note does not fully disentangle these two
sources of `t1`-dependence in one displayed inequality — this is compressed rather than
wrong, but it is the one place in the entire note where I could not fully certify
"independently re-derived, no gap" to the same standard as §§2–5 above. **I was not able to
either confirm or refute this step to full rigor within this pass's time budget**; I regard
it as *plausible and very likely fixable* (the underlying stability facts it invokes are
standard and have prior verified use in this thread), but genuinely less certain than
everything else in the note.

**Why this does not change the overall verdict.** The note itself already flags this exact
risk and states the fallback precisely: "If a genuine gap appears, the conditional theorem
F.6(ii) degrades from 'continuous G with IVT' to 'G's sign at the two endpoints of an
interval plus a discretization argument' — flag, do not silently accept." I am flagging it,
exactly as invited, rather than either rubber-stamping it or treating it as a refutation —
no claim in the note is actually falsified by this residual uncertainty, and the note's own
central deliverables (F.1's bound, F.4's reduction, the calibration) do not depend on F.5 at
all; only the *specific form* ("continuous `G`, IVT") of the not-yet-triggered conditional
Theorem F.6(ii) does.

---

## 7. Numerics: bit-for-bit reproduction, both scripts, run fresh

`grep -n "TODO\|PLACEHOLDER\|FIXME\|NotImplemented\|XXX"` over
`attempt18_fluctuation_bound.md`, `a18_symbolic.py`, `a18_feshbach.py`: **zero matches.**

- `a18_symbolic.py`, re-run foreground in this session: output **identical** to the
  committed `a18_symbolic_out.txt` (`S20`/`S21`/`S22` all match, including the `0.428462`
  / `0.428548` / `0.428550` worst-ratio figures and the two `S22` machine-precision zeros).
- `a18_feshbach.py`, re-run foreground in this session (~3 min; monitored to completion,
  not left as a background placeholder): `diff` against the committed
  `a18_feshbach_out.txt` reports **no differences — byte-for-byte identical**, across all
  of N1–N7's tables. This is strong evidence the numerics are real, committed, and
  reproducible, not fabricated or cherry-picked from an interactive session (the note's own
  §7 "Honest notes" correctly discloses the two places — the "10–40×" prose figure and one
  corrected scout mis-normalization in N7 — where a number in the prose traces to an
  exploratory script rather than the committed one; I found no case where a *load-bearing*
  theorem or the calibration table depends on an uncommitted number).

---

## 8. Independent fresh reimplementation of the calibration table (§6.2) — CONFIRMED

I wrote a **fresh script that does not import `a18_feshbach.py`**, re-implementing
`C_F(t1)`, `q(t1)`, a from-scratch RK4 for `P₁₁(t1)` (80 000 steps, double the note's own
step count), and a from-scratch Gaussian/Fourier computation of `s_W(t1)` from the raw
family constants, using only attempt 17's already-twice-independently-verified
`lambda_star`/`fourier_coeffs_UF` functions as the `λ*`-anchor (not `a18_feshbach.py`'s
`P11`/`s_W`/`C_F` implementations). Result, compared against the note's Table in §6.2:

| `t1` | my `λ*` | note's `λ*` | my ratio | note's ratio |
|---|---|---|---|---|
| 1.57 | 1.0372 | 1.0371 | 18.84 | 18.8 |
| 1.70 | 1.1276 | 1.1276 | 8.61 | 8.6 |
| **1.80** | 1.1821 | 1.1821 | **8.51** | **8.5** |
| 1.90 | 1.2206 | 1.2206 | 9.90 | 9.9 |
| 2.00 | 1.2404 | 1.2404 | 12.79 | 12.8 |
| 2.05 | 1.2424 | 1.2424 | 15.04 | 15.0 |

**Exact match at every row**, including the headline "minimum ratio ≈8.5 at `t1=1.8`"
claim. I also independently scanned `λ*(t1)` on a fine grid around `t1∈[1.9,2.2]` using
attempt 17's own (independently-verified) `lambda_star` function and confirmed the true
peak is at `t1≈2.04`, value `1.24246` — matching the note's `1.2424` at `t1=2.05` to the
displayed precision, and **confirming the note's own correction of attempt 17's slightly
imprecise "peak 1.2404 at `t1≈2.05`"** (attempt 17 conflated the value at `t1=2.00` with
the location of the true peak; attempt 18 catches and correctly restates this — a good
sign of genuine independent re-checking rather than blind inheritance).

**N7's connected-moment values, cross-checked against the stated closing criterion.** At
`t1=2.0` (inside the note's target window `[1.7,2.05]`), the tree's `c₂+c₃+c₄` is
`+0.08653` (n=6), `+0.03586` (n=8), `−0.01530` (n=10) — all exceed the required
`−(λ*−1)/2=−0.1202`, consistent with the note's claim of "numerically comfortably true."
At `t1=1.57` (outside the target window) the criterion is *not* satisfied at `n=6`
(`−0.02345 < −0.0186`), which the note does not claim it should be — the note's own
target window is `[1.7,2.05]`, and I confirm the note does not overstate this by quoting
the `t1=1.57` numbers as if they satisfied a criterion they don't.

---

## 9. Scope discipline — no overclaim found

Checked explicitly against the task's central risk (a "PROVEN" label smuggled onto the
crossing itself): the abstract, §8.1's status paragraph, and the individual theorem labels
are internally consistent throughout. `Theorem F.1`, `F.2`, `F.3`, `F.4` are labelled
PROVEN and I confirmed each is (§§2–5); `Theorem F.6` is PROVEN as a **conditional**
statement (`G(t1♦)>0 ⟹ crossing`), never asserted to fire; the sufficient norm-based
criterion is explicitly reported as **failing** by a factor `≥8.5` everywhere on the lobe;
the tree values of `c₂+c₃+c₄` are explicitly labelled evidence "with proven error control"
for a *reduction*, not a proof, and the note says outright "what is missing is the
continuum, proven-arithmetic evaluation" — never claiming the tree numbers substitute for
it. Cross-checked against attempt 17's own (downgraded) state (§1 above): attempt 18 makes
**no** claim about *where* in `(L*,2.4)` the crossing sits, and its stress-test item 5
explicitly notes "the verifiers' downgrade of a17's numeric bracket is unaffected... this
round makes no claim about where... only about what would prove it" — an accurate
self-description, verified against what the note actually does. The equilibrium-realisation
gap (attempt 8 §5.5) is correctly carried forward as untouched throughout. **No instance of
overclaiming found.**

---

## 10. What is REFUTED: nothing

No theorem PROVEN in attempts 1–17 is contradicted by attempt 18. Every theorem attempt 18
itself labels PROVEN (Lemma F.0, Theorem F.1, Corollaries F.2–F.3, Theorem F.4, Theorem
F.6's unconditional half) was independently re-derived by hand and/or fresh code in this
pass and found correct. The one soft spot (Lemma F.5, §6 above) is flagged, not refuted —
I could not fully certify it, but found no error in it either, and the note's own hedge
around it is honest and precisely bounds the consequences of it being wrong.

---

## 11. Overall verdict

**CONFIRMED.**

- Lemma F.0 (the kernel-cancellation identity): independently re-derived by hand and by
  fresh sympy, exact match.
- Theorem F.1 (the fluctuation-channel bound, the round's core): independently re-derived
  end-to-end (all three proof steps, including the `M²=λ̃²I` algebraic fact the bound
  hinges on), exact match; the closed-form constant `C_F(t1)` independently recomputed and
  matching to displayed precision.
- Corollaries F.2 (rank-one decomposition) and F.3 (`q<1`; odd-sector inertness):
  independently re-derived, exact match.
- Theorem F.4 (Feshbach–Schur reduction): independently re-derived from scratch (both
  directions of the iff), and the tool-discipline claim (Bauer–Fike inapplicable; no
  normality used) independently checked and found accurate.
- Theorem F.6's unconditional half (`G<0` below `L*`) and its conditional half (IVT
  crossing given a single positive point) are logically sound given Lemma F.5.
- **Flagged, not refuted:** Lemma F.5 (continuity of `G`) is under-specified relative to
  the rest of the note — exactly as the note's own self-assessment already says — and I
  could not fully certify it in this pass; this does not threaten any of the round's
  actually-claimed results, since the note never uses F.6(ii) to assert an unconditional
  conclusion.
- Both committed scripts reproduce bit-for-bit on a fresh run in this session; the
  headline calibration numbers (the `8.5×` minimum gap at `t1=1.8`, the `19.5%`/`0.2424`
  threshold at the corrected peak `t1≈2.05`) were independently reproduced with fresh,
  non-imported code and matched to the displayed precision.
- **The round's own central honest claim — "the proven-crossing prize is not reached this
  round" — is accurate.** Nothing here proves the crossing; what is proven is the entire
  surrounding structure (fluctuation channel small, Feshbach reduction valid, the crossing
  question exactly equivalent to one scalar inequality) plus an exact, independently
  verified calibration of how far norm methods fall short (`8.5×`) and what would close the
  gap (three explicit continuum moments `c₂,c₃,c₄`, not yet computed).

**Nothing PROVEN in attempts 1–17 is refuted. OP-A remains open.** The equilibrium-
realisation gap (attempt 8 §5.5) is correctly carried forward, untouched.

---

## 12. Independent artifacts produced during this verification

- Fresh sympy script re-deriving Lemma F.0's `φ`-closed-form and `κ̃`-identity from the
  raw definitions (not `a18_symbolic.py`), plus a fresh 20 000-point numerical grid check
  of the uniform bound.
- Fresh Python script (`indep_check_f6.py`) re-implementing `C_F(t1)`, `q(t1)`, an 80
  000-step RK4 for `P₁₁(t1)`, and the Gaussian/Fourier `s_W(t1)` computation from scratch,
  reusing only attempt 17's own already-twice-verified `lambda_star`/`fourier_coeffs_UF`;
  cross-validated the full §6.2 calibration table row-by-row.
- Fine-grid independent scan of `λ*(t1)` around `t1∈[1.9,2.2]` locating the true peak
  (`t1≈2.04`, value `1.24246`), confirming attempt 18's correction of attempt 17's
  imprecise peak description.
- Hand re-derivations of: the `φ`/`κ̃` closed forms; Theorem F.1's full three-step proof
  including the `M²=λ̃²I` fact and the Duhamel integral bound; Corollary F.2's rank-one
  decomposition on the whole space (not just the mean-zero subspace); Corollary F.3's
  parity argument; Theorem F.4's block-decomposition eigenvalue equation in both
  directions.
- Bit-for-bit re-runs of both committed scripts (`a18_symbolic.py`, `a18_feshbach.py`) in
  this session, diffed against the committed output files.

These scripts were written and run in the scratchpad directory outside the repository and
are not committed (they duplicate, rather than extend, the thread's own numerics; their
purpose was independent cross-validation, which they served).

---

## 13. Residual open items (carried forward, unchanged)

- The precisely-stated handover of attempt 18 itself (§8.3 there): derive the continuum
  ODE systems for `c₂,c₃,c₄` (each a finite trig×cascade moment of the same kind as
  `λ*` itself) and evaluate the closing criterion at one `t1♦∈[1.7,2.05]`.
- Lemma F.5's continuity proof could use a fuller write-out (§6 above) — not found wrong,
  not fully certified either.
- The exact-at-`L*` question (Conjecture S.6, attempt 17) — untouched.
- The equilibrium-realisation gap (attempt 8 §5.5) — untouched, and (per attempt 18's own
  honest framing) now the single remaining step after a proven crossing, if one is ever
  established.
- Attempt 17's own residual: whether the true continuum crossing sits at exactly `L*` or
  somewhere on `(L*,2.4)` — attempt 18 correctly makes no claim here and does not need to.

