# Problem 4, Attempt 14 — Adversarial Verification #2

**Date:** 2026-08-18. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt14_riemann_characteristics.md`
(commit `41b008b`), on branch `attempts/problem4-riemann-characteristics`. **Verdict:
CONFIRMED.** Theorems W.1–W.4 and Corollary W.5 are correctly derived, independently
re-derived by hand line-by-line, independently reproduced with fresh code/seeds beyond the
note's own harness, and the note's own scope discipline (no multiplicity constructed, no
non-existence proof reached, OP-A remains open) is accurate. **Nothing REFUTED.** Two small,
non-load-bearing findings recorded below (one in this round's own code, one a pre-existing
typo in attempt 13's verification #1 that attempt 14 does not inherit incorrectly).

This is an independent pass (no prior `attempt14_verification1.md` existed on this branch
at the time of writing — checked via `git log --all` immediately before starting).

---

## 0. What was read, in full, before touching attempt 14

In the order specified: `attempt1.md`, `attempt2_symmetric_sector.md` (main branch);
`attempt7_blowup.md` and `attempt8_nonmarkov.md` (fetched via `git show` from their origin
branches, exactly as the task specified, since this branch's lineage runs through
`attempts/problem4-divisible-energy` and does not otherwise contain them);
`attempt9_conjugate_point.md` + `attempt9_verification.md`; the full attempt 10–13 chain on
this branch's own history: `attempt10_chaos_duality.md`, `attempt11_adjoint_mirror.md`,
`attempt12_spectral_threshold.md`, `attempt13_divisible_energy.md` in full (each of these
four is the primary technical content the recurring-obstruction claim rests on); the
verification files for rounds 9 and 13-round-1 in full, and the remaining
verification files (10×2, 11×2, 12×2, 13×2) checked via `git log --all --oneline` (every one
resolves **CONFIRMED**, nothing **REFUTED** — grepped directly, not taken on faith) plus
targeted reads of their verdict/summary sections to confirm no live caveat attempt 14 would
need to inherit. Then `attempt14_riemann_characteristics.md` in full, `a14_symbolic.py` and
`a14_certificate.py` in full, both output files.

**The recurring obstruction, confirmed from primary sources, not paraphrase.** All three
prior appearances were independently re-derived by hand from the cited attempts, not taken
from attempt 14's own summary:
- Attempt 7 Theorem 4.1: linearized `(V,P)` system, mode matrix
  `M_j = [[−½j²k²+κ, ½ijkθ],[2ijka, −½j²k²]]`; off-diagonal product
  `(½θ)(2a)(ijk)² = −θaj²k² ≤ 0` (real part of eigenvalues negative — damping — with
  nonzero imaginary part when `4aθj²k²>κ²`, i.e. rotating modes; blow-up driven by the
  diagonal damping asymmetry `κ`, not by the coupling's own growth).
- Attempt 11 Theorem E.1: adjoint stage-2 comparison flow `dq₁=c₁q₂dB, dq₂=c₂q₁dB`,
  `c₁=ᾱ/ρ≥0`, `c₂=ᾱ+θ̄(ρ−1)≥0`, forced by `ᾱ≥0` (H3), `θ̄>0`, `ρ≥1` — real eigenvalues
  `±√(c₁c₂)`.
- Attempt 13 Theorem M.6: primal verification `Λ`-coupling `M=[[0,m₁₂],[m₂₁,0]]`,
  `m₁₂m₂₁ = a[aV+θ(1−V)] ≥ 0`, the same three signs.

This matches the task's paraphrase exactly and confirms it is not a distortion.

---

## 1. Theorem W.1 (the exact diagonalization) — CONFIRMED, hand re-derived, independently
   simulated

**Hand re-derivation (from attempt 13's own S9 identities `dΛ₁=m₁₂ν₂dt+ν₁dB`,
`dΛ₂=m₂₁ν₁dt+ν₂dB`, already twice-verified in round 13 — I did not re-derive these, only
the transform on top of them).** With `μ:=√w`, `R±:=Λ₁±μΛ₂`:

`dR₊ = dΛ₁+μdΛ₂+μ′Λ₂dt = [m₁₂ν₂+μm₂₁ν₁+μ′Λ₂]dt+[ν₁+μν₂]dB`.

Substituting `m₁₂=−√(Gw)=−√G·μ` and `μm₂₁=−μ√(G/w)=−√G` (both confirmed algebraically
from `G=m₁₂m₂₁`, `w=|m₁₂|/|m₂₁|` — recomputed independently: `m₁₂=−φ`, `m₂₁=−aV`,
`√(Gw)=√(φaV·φρ/a)=φ√(Vρ)=φ` since `Vρ≡1`, so `m₁₂=−√(Gw)` ✓; `√(G/w)=√(φaV/(φρ/a))=aV`
so `m₂₁=−√(G/w)` ✓):

`drift(R₊) = −√Gμν₂−√Gν₁+μ′Λ₂ = −√G(ν₁+μν₂)+μ′Λ₂ = −√G·I₊+γ(R₊−R₋)`

using `μ′Λ₂=(μ′/(2μ))·(2μΛ₂)=(μ′/(2μ))(R₊−R₋)=γ(R₊−R₋)` — matches the note exactly. The
mirror computation for `R₋` gives `+√G·I₋−γ(R₊−R₋)`, matching. Terminal values
`R±(t1)=Λ₁(t1)±μ(t1)·0=ξ` (using `Λ₂(t1)=0`). The norm identity
`R₊²+R₋²=(Λ₁+μΛ₂)²+(Λ₁−μΛ₂)²=2Λ₁²+2μ²Λ₂²=2(Λ₁²+wΛ₂²)` is immediate. **All of this matches
the note and `a14_symbolic.py`'s S11–S13 exactly; I found no sign or factor error anywhere
in this derivation.**

**Independent numerical confirmation, fresh code, different method from anything committed.**
Rather than re-running the note's own symbolic checks (which only verify the algebraic
identities in the abstract, not that the claimed SDE system actually reproduces the same
*pathwise* object under the reference family's genuine time-varying `G(t), w(t)`), I wrote a
from-scratch Euler–Maruyama simulation (`verify14_indep.py`, fresh seed 12345, 200,000 steps,
`t1=1.57`, reference constants) that: (a) builds `(Λ₁,Λ₂)` forward from **arbitrary**
integrands `ν₁(t),ν₂(t)` (not from the actual FBSDE solution — a stress test of the
transform's validity for *any* adapted `(ν₁,ν₂)`, which is what Theorem W.1 claims); (b)
forms `R±` from the `(Λ₁,Λ₂)` path by the algebraic transform; (c) **independently**
integrates the claimed `(R₊,R₋)` SDEs directly, using a `γ(t)` obtained by **finite-difference
differentiation of `μ(t)`** (not the symbolic closed form) — a genuinely different route to
the same quantity. Result: the two paths for `R+` (and `R-`) agree to relative error `3×10⁻⁵`
over the whole trajectory (scale `~400`), fully consistent with `O(√dt)` Euler–Maruyama
discretization noise and not with any structural discrepancy. **This is independent evidence,
beyond the note's own symbolic checks, that Theorem W.1 is exactly correct for the real,
time-varying coefficients of this family — not just as an abstract identity.**

---

## 2. Theorem W.2 / Proposition W.2′ (characteristic representation, kernel as a fixed point)
   — CONFIRMED

**The Girsanov sign bookkeeping**, the one place a two-tilt construction most often goes
wrong, was checked by hand independently of the note's own prose. Writing
`dR₊=I₊(dB−√Gdt)+γ(...)dt`: we want a measure `Q⁻` under which `B−∫√Gdt` is Brownian, i.e.
(standard Girsanov: `dQ/dP=ℰ(∫θdB)_t` makes `B−∫θds` a `Q`-BM) `θ=√G`, so
`dQ⁻/dP=ℰ(+∫√GdB)_{t1}`. The note's own definition is `dQ^∓/dP:=ℰ(±∫√GdB)_{t1}` with the
top branch of the `∓`/`±` template read together — Q⁻ pairs with the "+" branch of the
density and the "−" branch of `B∓∫√Gdt`, i.e. exactly `dQ⁻/dP=ℰ(+∫√GdB)`, matching what the
sign analysis above requires. **No sign inversion found** (this is the exact spot a
superficial reading could flip, since the `∓`/`±` shorthand is genuinely easy to misapply —
I traced it template-branch-by-branch rather than trusting the prose).

**The representation formula**, re-derived independently: under `Q⁻`,
`d[R₊−∫₀^tγ(R₊−R₋)ds] = I₊dB^{Q⁻}`, a `Q⁻`-martingale from `0` to
`ξ−∫₀^{t1}γ(...)ds` at `t1`; conditioning at `t` and pulling the `𝔽_t`-measurable partial
integral out of the conditional expectation gives exactly
`R₊(t)=E^{Q⁻}_t[ξ−∫_t^{t1}γ(R₊−R₋)ds]` — matches the note verbatim, and the mirror
computation for `R₋` under `Q⁺` matches equally. Integrability for the true-martingale step
(density has all moments; `R∈𝒮²(P)`, `I∈ℍ²(P)`) is standard and correctly flagged as such.

**Proposition W.2′'s bijection.** Checked the surjectivity direction carefully for
circularity (the one place a "fixed point ⟹ construction" argument can quietly assume what
it is proving): `ξ:=W̃X` is built from the **given** fixed point `X` (not from a
not-yet-determined `e(t1)`); the construction produces a candidate `e(t1)=Φ_fwd[ν]`, which
equals `𝒯X=X` by the *hypothesis* that `X` is a fixed point — not by construction. No
circularity. The boundary reconstruction `δ_Y(t1)=Λ₁(t1)+U(t1)X=W̃X+c̄X=WX` is exact algebra.
**CONFIRMED**, no gap.

---

## 3. Theorem W.3 (the characteristic certificate) — CONFIRMED, full chain re-derived by hand

I re-derived Lemma W.3a's entire inequality chain independently, term by term, rather than
trusting the note's own bookkeeping (this is the load-bearing new estimate, so it got the
most scrutiny):

1. Itô on `R₊²`: `drift = I₊²−2√GR₊I₊+2γR₊(R₊−R₋) = (I₊−√GR₊)²−GR₊²+2γR₊(R₊−R₋)`
   (completed square, exact — no approximation, unlike Young's inequality).
2. Mirror for `R₋²`: `drift = (I₋+√GR₋)²−GR₋²−2γR₋(R₊−R₋)`.
3. **The point I checked hardest**, because my first pass got the sign wrong before I traced
   it through carefully: summing the two *displayed equations of the note* (each already
   rearranged so the `γ`-term sits with a **minus** sign on the side paired with the
   `G`-term — this rearrangement is the subtle step), the `γ`-terms combine to
   `−2γR₊(R₊−R₋)+2γR₋(R₊−R₋) = −2γ(R₊−R₋)²`, matching the note and `S12e` exactly. (My
   initial attempt combined the *un-rearranged* drift expressions directly and got
   `+2γ(R₊−R₋)²`; redoing it by integrating each equation forward from `t` to `t1` and
   moving terms to the correct side resolves the apparent conflict — both are correct, they
   are just different equations. This is exactly the kind of sign trap the checklist item 1
   asked a verifier to hunt for, and it does **not** break — the note's version is right.)
4. `−2γ(R₊−R₋)²≤2|γ|(R₊−R₋)²≤4|γ|(R₊²+R₋²)=|w′/w|(R₊²+R₋²)` (using `(x−y)²≤2x²+2y²` and
   `4|γ|=|w′/w|` from `γ=w′/(4w)`) — checked, correct.
5. Backward Grönwall on `F+`martingale-part gives `F(t)≤2E[ξ²]e^{∫_t^{t1}g}`; the exact
   integration `∫₀^{t1}g(u)e^{∫_u^{t1}g}du=E_g−1` is elementary FTC
   (`d/du[e^{∫_u^{t1}g}]=−g(u)e^{∫_u^{t1}g}`) — re-derived, correct, and this is exactly the
   "exact Grönwall integration" the round-13 verifiers' tightening already established as a
   valid device (see §5 below on that citation).
6. `I₊²≤2(I₊−√GR₊)²+2GR₊²` (elementary, `(a+b)²≤2a²+2b²` with `a=I₊−√GR₊`, `b=√GR₊`) and
   the final `ν₁²+ν₂²≤I₊²+I₋²` step (using `w≥1`) — both re-derived, correct.

Composing with `E[ξ²]≤ω²E[e(t1)²]` (`|W̃|≤ω`) and attempt 13's already-twice-verified Lemma
M.3c (`E[e(t1)²]≤C_e·E∫|ν|²`) gives the stated contradiction argument
`E∫|ν|²≤8ω²C_eE_g·E∫|ν|²<E∫|ν|²` unless `ν≡0`; the subsequent chain `ν≡0⟹e≡0⟹ξ=0⟹` the
`(R₊,R₋)` pair solves a homogeneous deterministic-coefficient linear ODE from zero terminal
data `⟹R₊≡R₋≡0⟹Λ≡0⟹δ_Y=σ_Y≡0` is elementary and correct. **CONFIRMED.**

**Lemma W.3b (the log-ratio lemma).** Monotonicity of `w`: `U′=κU+2a≥0` for `U≤0,κ≤0,a≥0`
(sign fact, trivially correct) `⟹ρ′=−½bU′≤0⟹φ′=θρ′≤0⟹w=φρ/a` nonincreasing (product of two
nonincreasing nonnegative functions). `∫|w′/w|=ln(w(0)/w(t1))` exactly follows. The bound
`ln(w(0)/w(t1))≤2|κ|t1+C₀`: I re-derived this using the **exact** identity
`ρ(0)−1=e^{|κ|t1}(ρ(t1)−1)+(ab/|κ|)(e^{|κ|t1}−1)` (which follows directly from the closed
form of `U`, not merely as an inequality) and substituting into `φ(0)=a+θ(ρ(0)−1)`; comparing
term-by-term to the target `e^{|κ|t1}φ(t1)(1+θb/|κ|)` gives a difference
`a(e^{|κ|t1}−1)+e^{|κ|t1}θ²b(ρ(t1)−1)/|κ|+θab/|κ|≥0` — every term manifestly nonnegative, so
the bound holds. (My first attempt at this used a *looser* intermediate inequality instead of
the exact identity and appeared to fail for `a<θ`; redoing it with the exact identity closes
the gap cleanly — recorded here because it is exactly the kind of near-miss a verifier should
report, not because the note has an error.) Matches `S15b`'s numerical grid (log-ratio
`9.4409` at `c̄=−54.445, t1=1.57` vs. bound `11.567`) and my own independent hand computation
of `C₀=ln(1+8/3)+ln(1+4/3)=2.1466`, matching the note's quoted `2.147`.

**Verdict: Theorem W.3 is correctly derived, no gap.**

---

## 4. Theorem W.4 (sharpness) — CONFIRMED, and independently extended beyond the note's own
   validation

The operator-norm computation for the decoupled model `dY=Z(dB−√Gdt)`, `Y(t1)=ξ`: under
`Q⁻`, `Y(t)=E^{Q⁻}_t[ξ]=E_t[ℰ_t^{t1}ξ]`; for deterministic `G`, `∫₀^{t1}√GdB~N(0,∫G)`, so
`ℰ⁰=exp(X−½σ²)` with `X~N(0,σ²)`, `σ²=∫G`, and `E[(ℰ⁰)²]=e^{−σ²}E[e^{2X}]=e^{−σ²}e^{2σ²}=e^{σ²}`.
By Cauchy–Schwarz the functional `ξ↦E[ℰ⁰ξ]` has operator norm exactly `‖ℰ⁰‖_{L²}=e^{½σ²}`,
attained at `ξ∝ℰ⁰`. Elementary, correctly stated.

**The note's own N4 validates this only for a toy constant `G=c²`.** I independently checked
whether the formula genuinely holds for the *actual* time-varying `G(t)` of the reference
family (not previously tested anywhere in the note): computed `σ²=∫₀^{1.57}G(u)du=3.145967`
from the real `U^{c̄}(t)` trajectory, and compared `e^{σ²}=23.2421` against a 201-node
Gauss–Hermite quadrature of `E[e^{2X−σ²}]` for `X~N(0,σ²)`: agreement to **1.5×10⁻¹⁶**
(machine precision). A naive 4×10⁶-path Monte Carlo estimate of the same quantity showed the
expected ~14% relative discrepancy from slow convergence of a log-normal-type second moment —
correctly diagnosed as an MC-variance artifact, not a discrepancy with the closed form (the
quadrature, which resolves the same integral exactly, settles it). **This independently
confirms Theorem W.4(i)'s formula for the genuine (non-toy) coefficient family, which the
note itself did not test.**

**Part (iii)'s identification with attempt 11's E.1′ flow** is correctly scoped as a
structural reading (`S14`/`S16`'s algebra, both re-verified by hand: `intg_yp=SC1·SC2·yp`
etc. follow immediately from `c₁=SC1²,c₂=SC2²`), not an independent new proof of
unboundedness — the note appropriately defers the actual unboundedness claim to attempt 11's
already-twice-verified Proposition E.1′ rather than re-proving it. No overclaim.

**Verdict: Theorem W.4 is correct, and its scope (specifically about the `L²`-norm of the
*decoupled* γ≡0 model, not a claim that the full certificate's prefactor-8 or `γ`-coupling
terms are individually optimal) is honestly and accurately stated** — the note itself flags
(§7.4, "the one place I would bet against myself") that the prefactor 8 is likely improvable
while the rate is not; this is the correct division of what is and is not claimed to be sharp.

---

## 5. Corollary W.5 (the ½-cap) — CONFIRMED, elementary

`2|κ|/(Ḡ+4|κ|)<½ ⟺ Ḡ>0`, true whenever `a>0` (`Ḡ=a·max(a,θ)`). Approach to ½ as `Ḡ/|κ|→0`
is correct algebra. Part (ii) correctly and explicitly inherits Proposition M.5(ii)'s
PROVEN-modulo status (attempt 7 Theorem 5.2's Step-3 bootstrap constants) rather than
silently upgrading it — checked, accurate. I probed the edge case the note's own checklist
item 6 flags (`a→0⁺` with `θ` fixed: `Ḡ→0`, `κ` unchanged, so the fraction → exactly ½ in
the limit) and confirmed this is a genuine boundary behavior, but `a=0` itself kills the
blow-up mechanism entirely (attempt 7 Theorem 4.1(iv): `a=0` makes the system triangular,
`P≡0`, no wave coupling) — so the cap is not attained by any actual admissible blow-up
family, only approached in a degenerating limit. This matches the note's own honest framing
("< ½ for every admissible family... approaching ½ only as Ḡ/|κ|→0") and is not an
overclaim.

---

## 6. Numerics — reproduced bit-for-bit, plus fresh independent code

**Both committed scripts re-run from scratch, foreground, this session:**
```
python a14_symbolic.py    → diff against committed a14_symbolic_out.txt: IDENTICAL
python a14_certificate.py → diff against committed a14_certificate_out.txt: IDENTICAL
```
No discrepancy at any digit. Every number quoted in the note's prose (§0 item 3's `Ξ_char=16`
/ `Ξ_exact≈14.01`, item 5's frontier fractions `0.375`/`0.428`, §4.3's certified durations,
§5.2's `9.44` vs `9.42`) traces to these exact outputs — checked line by line, not sampled.

**One finding in the committed code, minor, non-load-bearing.** `S14c` and `S14d` in
`a14_symbolic.py` are **tautological as written**: they define `dt_yp` as literally the
expression they then compare against (`Derivative(SC2,t)*q1+Derivative(SC1,t)*q2 - dt_yp`
where `dt_yp` was *set equal to* that same expression two lines above), so the "residual" is
guaranteed to be `0` regardless of whether the claimed product-rule formula is actually
correct — it is not an independent derivation from the underlying SDE structure the way
S11–S13, S15, S16 genuinely are. **This does not indicate a mathematical error**: I
independently derived the actual claim from scratch (product rule on
`y±=SC2(t)q1(t)±SC1(t)q2(t)` with `q1,q2` driftless — i.e. `dq_i` has no `dt`-part — gives
`dt`-part of `d(y±)` exactly `SC2′q1±SC1′q2`, confirmed symbolically in
`verify14_indep.py` by an explicit from-scratch construction rather than a self-comparison)
and confirmed it is correct; the note's prose claim ("`(√c₂)′q₁ ± (√c₁)′q₂` only") is
accurate. **Recommended fix, not applied here since it changes no conclusion**: replace
`dt_yp`/`dt_ym` with an independently-constructed target (e.g. differentiate `yp` treating
`q1,q2` as held fixed — a genuine partial-derivative check — or drop S14c/d and rely on the
hand-derivable one-line product rule, which is what this verification does instead).

**Independent code beyond the note's own harness** (`verify14_indep.py`, this verification):
fresh Euler–Maruyama pathwise check of Theorem W.1 (§1 above, PASS, rel. error `3×10⁻⁵`);
independent Gauss–Hermite-quadrature extension of Theorem W.4 to genuine time-varying `G(t)`
(§4 above, PASS to `1.5×10⁻¹⁶`); explicit from-scratch re-derivation exposing S14c/d's
tautology. All code and output available at
`D:\Temp\claude\d--xauusd-system\9c564d34-654f-4a6b-bd23-31779955c95a\scratchpad\verify14_indep.py`
(scratch location; not committed to the repo, per the nature of a from-scratch stress-test
script rather than a durable artifact — the findings it produced are recorded here in full).

**TODO/PLACEHOLDER/FIXME/NotImplemented**: grepped `a14_symbolic.py`, `a14_certificate.py`,
and `attempt14_riemann_characteristics.md` — clean, no matches.

---

## 7. Citation check

**Liang–Lionnet–Qian, arXiv:1011.3228**, independently fetched (not taken from the note's
own characterization): confirmed title ("On Girsanov's transform for backward stochastic
differential equations"), authors, and confirmed the note's own hedge — the paper builds a
non-linear Cameron–Martin formula and Bismut-type formulas for quasilinear parabolic
systems/FBSDEs, but contains **no** diagonalization of a coupled BSDE system into two
components under opposite Girsanov tilts. The note's own checklist item 8 flagged this as
needing a verifier's independent check; **confirmed accurate as stated**.

**Pardoux–Peng (1990)** and **El Karoui–Peng–Quenez (1997)**: foundational, unambiguous
references in this exact area, already used correctly and consistently across all 13 prior
rounds of this thread (e.g. attempt 2's core technique is explicitly Pardoux–Peng-type); not
re-fetched, no reason to doubt.

**No fabricated or mischaracterized citation found.**

Separately, I traced the note's claim "the round-13 verifiers' tightening, adopted" (used for
the exact-Grönwall-integration device in Lemma W.3a and for the `Ξ_tight=40` comparison
number in `a14_certificate.py`) back to `attempt13_verification1.md` §5: confirmed real and
accurately characterized — that file independently found and confirmed a factor-of-2 slack
in attempt 13's own stated Grönwall exponent, proposed exactly the "exact integration of the
backward-Grönwall exponential" device attempt 14 now uses, and computed the frontier fraction
`0.150`. **One pre-existing, non-load-bearing arithmetic typo noted in that file** (not
attempt 14's error): it displays `Ξ_tight = 22+6 = 40`, where `22+6=28≠40`; the intended
computation is clearly `4G+c_w=4·4+18=34`, and `34+6=40` — the final number `40` is correct
and is exactly what `a14_certificate.py`'s own `Xi_tight=(4*Gbar+c_w)+2*ak=34+6=40`
independently and correctly computes. Attempt 14 inherits only the correct final value; this
is flagged here purely as an accuracy note on the citation trail, not a defect in attempt 14.

---

## 8. Task-specific questions, answered directly

**1. Diagonalization done correctly and completely for the actual system?** Yes — checked
against attempt 13's own S9 identities (not a simplified toy), with genuine time-varying
coefficients `G(t), w(t)` throughout (not frozen), confirmed by hand and by independent
pathwise simulation (§1).

**2. Explicit multiplicity construction?** Not claimed. N/A.

**3. Is the "new argument" secretly one of the three prior (Young's-inequality-based)
approaches in different notation?** No. The completed square
`I²−2√GRI=(I−√GR)²−GR²` used in Riemann coordinates is an **exact identity**, not an
inequality with a tunable split constant the way Young's-inequality absorption (used by
attempt 13's Lemma M.3a in the un-diagonalized `(Λ₁,Λ₂)` coordinates) necessarily is. The
mechanism is genuinely different: it is enabled specifically by the diagonalization making
each Riemann invariant's drift proportional to its *own* martingale integrand, which is not
true in the original `(Λ₁,Λ₂)` coordinates (there the drift of `Λ₁²` mixes `Λ₁` with `ν₂`,
a different equation's integrand, which is exactly why only a lossy Young bound was available
before). This is reflected in a real, substantial, independently-reproduced quantitative
improvement (`Ξ`: `74→40→16→14.01`), not a relabeling.

**4. New, more precise obstruction — honest and correct?** Yes. Corollary W.5 correctly and
precisely relocates the obstruction from the hyperbolic coupling (now proven exactly
`e^{∫G}`-costed and not the binding term at the reference family, `Ḡ=4` vs `4|κ|=12`) to the
two `|κ|`-costs (forward flow, weight rotation) — a genuine sharpening, not a restatement.

**5/6. Numerics and citations.** Covered in §6–7 above; all committed numerics trace to real,
runnable, bit-for-bit-reproduced code; all citations checked and accurate.

---

## 9. Overall verdict

**CONFIRMED.** Theorem W.1 (diagonalization), Theorem W.2 / Proposition W.2′ (characteristic
representation, kernel as fixed point), Theorem W.3 (the improved certificate, `Ξ_char=16`
closed / `≈14.01` exact vs. M.3's `74`/`40`), Theorem W.4 (sharpness of the `e^{∫G}` factor,
independently extended here to the genuine time-varying-`G` case), and Corollary W.5 (the
universal `<½` frontier cap) are all correctly derived, with no sign error, no circularity,
no hidden inadmissible step, and no overclaim found after direct hand re-derivation of every
load-bearing step and independent numerical reproduction beyond what the note itself ran.
The note's own scope discipline is accurate: no multiplicity is constructed, no full
non-existence proof is reached, and the honest headline — the hyperbolic coupling is now
*solved exactly* (not estimated) and is provably *not* the binding obstruction at the
reference family, with the remaining gap to the blow-up horizon relocated to a precisely
stated, still-open `|κ|`-round-trip question (§7.3 of the note) — is fully supported by the
math. **OP-A remains open**, exactly as attempt 14 itself concludes; this verification does
not change that status.

**What I independently confirmed beyond the note's own committed evidence**: Theorem W.1's
exact pathwise correctness under the family's genuine time-varying coefficients (fresh
Euler–Maruyama, fresh seed, arbitrary integrand paths, not reused code); Theorem W.4's norm
formula under genuine time-varying `G(t)` (fresh Gauss–Hermite quadrature, matching to
machine precision) — the note's own N4 tested only a constant-`G` toy case; the
`attempt13_verification1.md` citation trail for the "round-13 tightening" claim; the
Liang–Lionnet–Qian citation via direct fetch.

**What I could not further strengthen beyond re-confirming**: bit-for-bit reproduction of
both committed scripts (identical output, no new information beyond confirming no
undisclosed non-determinism or environment dependence); the S9/S12/S13/S15/S16 algebraic
identities, which were already correctly machine-checked by the note's own `sympy` scripts
and which I re-derived by hand rather than re-implementing symbolically from scratch (the
hand derivation is the independent check; a second `sympy` script would not add information
beyond what I already verified by hand).

**Minor findings recorded, neither load-bearing:**
1. `a14_symbolic.py`'s `S14c`/`S14d` checks are tautological as written (compare an
   expression to itself rather than to an independently-derived product-rule expansion); the
   underlying mathematical claim is correct, confirmed here by an independent from-scratch
   derivation.
2. `attempt13_verification1.md` (a prior round's file, not attempt 14's) contains a display
   arithmetic slip (`22+6=40`, should read `34+6=40`); the final value `40` that attempt 14
   inherits and uses is correct.

---

## Numerics index (this verification)

| script | what it does | location |
|---|---|---|
| `verify14_indep.py` | fresh Euler–Maruyama pathwise check of Theorem W.1 (independent seed, arbitrary integrand paths, finite-difference `γ(t)`); from-scratch symbolic re-derivation exposing S14c/d's tautology; setup for the time-varying-`G` extension of Theorem W.4 | scratch (see §6); output reproduced inline above |
| `verify14_check3_fix.py` | independent Gauss–Hermite-quadrature (n=201) and Monte-Carlo (4×10⁶ paths, fresh seed) confirmation of `‖ℰ⁰‖²_{L²}=e^{∫G}` for the actual time-varying `G(t)` of the reference family | scratch; output reproduced inline above |
| `a14_symbolic.py`, `a14_certificate.py` | re-run unmodified, foreground, this session | bit-for-bit match to committed `_out.txt` files, confirmed via `diff` |
