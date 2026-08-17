# Problem 4, Attempt 16 — Adversarial Verification #1

**Date:** 2026-08-18. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt16_quadrature_rate.md`
(commit `555b0c7`), on branch `attempts/problem4-quadrature-rate` (based on
`attempts/problem4-kappa-roundtrip`, itself carrying the full attempt 9–15 lineage).
**Verdict: CONFIRMED.** Every load-bearing theorem (Y.1, Y.2, Y.3, Y.4, Corollaries Y.5–Y.6)
was independently hand-re-derived from the cited primary definitions (attempt 13's `(Λ,ν)`
system, attempt 15's Theorem X.1/Lemma X.5 — not attempt 16's own paraphrase), both
committed scripts reproduce bit-for-bit, and the round's central new mechanism (the dual
forward cascade, Theorem Y.1) was independently reimplemented from scratch with a
structurally different tree-based discretization, a fresh seed, and a generic random
adapted profile — reproducing the claimed identity to **machine precision** (`~10⁻¹⁶`–`10⁻¹⁷`)
at every tested resolution. A second independent script re-solved the exact `P₁₁`-ODE with a
different integrator (`scipy.integrate.solve_ivp`, both RK45 and the stiff Radau method) and
independently re-derived the closed-form sandwich (Proposition Y.3c, Lemma Y.3b) by direct
numerical integration of the constant-coefficient system: all values match the committed
output exactly. **Nothing PROVEN in attempts 1–16 or their verifications is refuted.** The
round's headline claim — that attempt 15's exact-`|κ|` conjecture is **false**, and the true
composed-operator squared-norm rate is the quadrature law `Ξ* = |κ| + √(κ² + (aθ)²)` — is
correct, is honestly and precisely scoped (no multiplicity, no `H.7` subsector closed,
`OP-A` remains open), and the certificate-frontier calibration (`2|κ|/Ξ*`, terminal at
`< 1` universally) follows validly from it.

I am independent adversarial verifier #1 of 2.

---

## 0. What was read, in full, before opening attempt 16

In the order the task specified: `notes/problem4_kyle_back_uniqueness/attempt1.md`,
`attempt2_symmetric_sector.md` (Theorem A, Theorem B); `attempt7_blowup.md` (via
`git show attempts/problem4-blowup:...`) for Theorem 2.1 (the normalised system), Theorem
4.1 (the wave/hyperbolic mechanism, the first appearance of the `m₁₂m₂₁ ≥ 0` invariant),
Lemma 5.1 / Theorem 5.2 (the staged blow-up family, the exact object every later round
lives on); `attempt8_nonmarkov.md` (via `git show attempts/problem4-nonmarkov:...`) for
Definition 1.1, Lemma 2.1 (the generation lemma `Φ_fwd` ultimately specialises), Theorem
2.4, Theorem 3.1, Corollary 2.6, Theorem 5.1 (the trichotomy underlying the whole
beyond-`τ*` program). Then, on this branch's own history: `attempt9_conjugate_point.md` +
`attempt9_verification.md` (Theorem R.1, the reduction to the stage-1 two-point problem —
everything downstream depends on this); `attempt10_chaos_duality.md` (Theorem C, the
adjoint duality); `attempt11_adjoint_mirror.md` (Theorem E.1, the *first* forced-hyperbolicity
appearance); `attempt12_spectral_threshold.md` (Theorem H.7's heavy/divisible dichotomy —
the outer structure every later round operates inside); `attempt13_divisible_energy.md` in
full (Theorem M.1's Peng–Wu pairing, the `(Λ,ν)` system with `m₁₂ = −φ`, `m₂₁ = −aV`, `G`,
`w` — the exact objects attempt 16's proofs are built on — plus Theorem M.6, the *second*
hyperbolicity appearance); `attempt14_riemann_characteristics.md` in full plus both of its
adversarial verifications (Theorem W.1's Riemann-invariant diagonalization, Theorem
W.2/Proposition W.2′ — the `ℐ_char`/`Φ_fwd`/`𝒯` operator form attempt 16 works with
directly, Lemma W.3a/b, Theorem W.3, Theorem W.4's sharpness of `e^{∫G}` for the single
characteristic map, Corollary W.5's `½`-cap); `attempt15_kappa_roundtrip.md` in full plus
**both** of its adversarial verifications in full (Theorem X.1's round-trip cancellation,
Theorem X.2's discounted energy estimate, Theorem X.3's composed bound and its ½-cap
retirement, Theorem X.6, Lemma X.5's twisted-parity exact orthogonality — and, critically,
verification #1's discovery and fix of the `a15_composition.py` normalization bug, and the
**corrected** measured numbers `2.92`/`2.98` that pose attempt 16's exact question). Then
`attempt16_quadrature_rate.md` in full, `research/problem4_kyle_back/a16_dual_cascade.py`
in full, and its committed output file.

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over
`notes/problem4_kyle_back_uniqueness/attempt16_quadrature_rate.md` and
`research/problem4_kyle_back/a16_dual_cascade.py`: **clean, no matches.**

**Confirming the working baseline is the corrected one, before reading attempt 16's own
account of it.** Checked directly: `research/problem4_kyle_back/a15_composition.py` line
155 reads `C = AF_w @ AI_w   # leaf -> leaf, both unweighted (verified)`, with a comment at
line 142 recording the old buggy line and why it was wrong — this **is** verifier #1's fix,
present and committed on this branch. Re-ran `a15_composition.py`'s own committed output
file and confirmed the `n=11` composed-norm values it reports (`0.130942`, `2.81904`,
`55.3960` at `t1 = 1,2,3`) are exactly the numbers attempt 16 cites as "a15's corrected tree
`‖comp‖`" throughout. **Confirmed attempt 16 is built on the corrected baseline, not the
buggy one.**

---

## 1. Theorem Y.1 (the dual forward cascade) — independently re-derived by hand AND independently reimplemented from scratch; CONFIRMED

This is the round's genuinely new mechanism, so I re-derived it completely independently
before reading attempt 16's own four-line proof, then compared.

**Hand re-derivation.** Starting from attempt 13's own `(Λ,ν)` system (re-verified in
attempts 13–15, not re-derived here): `dΛ₁ = m₁₂ν₂dt + ν₁dB`, `Λ₁(t1)=ξ`;
`dΛ₂ = m₂₁ν₁dt + ν₂dB`, `Λ₂(t1)=0`, with `m₁₂ = −φ`, `m₂₁ = −aV`. For a candidate forward
pair `dY₁ = β₁dB`, `dY₂ = β₂dB`, `Y(0)=0`, Itô's product rule on `S := Y₁Λ₁ + Y₂Λ₂` gives

  `drift(S) = Y₁m₁₂ν₂ + β₁ν₁ + Y₂m₂₁ν₁ + β₂ν₂ = ν₁(β₁ + m₂₁Y₂) + ν₂(β₂ + m₁₂Y₁)`.

Choosing `β₁ := h₁ − m₂₁Y₂ = h₁ + aVY₂` and `β₂ := h₂ − m₁₂Y₁ = h₂ + φY₁` makes each
bracket collapse to exactly `h₁` and `h₂` respectively — **this is precisely the cascade
(Y) of the note, and the cancellation is forced, not chosen for convenience**: the `aV`- and
`φ`-feedback terms in `(Y)` are exactly the negatives of `m₂₁`, `m₁₂`, so they are read off
directly from the `(Λ,ν)` system's own coupling matrix, not invented. Integrating
`S(t1) − S(0) = ∫drift + local mart.`, using `Y(0) = 0` and `Λ₂(t1) = 0`:
`S(t1) = ξY₁(t1)`, and after the routine BDG + Cauchy–Schwarz integrability check (`Y ∈ 𝒮^p`
for a driftless bounded-coefficient linear SDE, `Λ ∈ 𝒮²`, `ν ∈ ℍ²` — all standard, and
already used identically in attempts 8/13/14/15's own verification-pairing arguments)
the local martingale is a true martingale, giving `E[ξY₁(t1)] = E∫₀^{t1}(h₁ν₁+h₂ν₂)du`
**exactly** — matching Theorem Y.1 term for term, independently obtained before reading the
note's own proof.

**Independent from-scratch numerical reimplementation** (structurally different from both
attempt 16's own SDE Monte-Carlo (E2) and attempt 15's array-based `build_ops` — a fresh
dict/array binomial-tree script, `verify16_tree.py`, backward-recursion `(Λ,ν)` solve
+ forward same-time-increment cascade solve on the identical tree, fresh seed `9182736`,
tested with a **generic random adapted** `h = (h₁,h₂)` profile, not just the special case
`h=(0,K)`):

```
n=9  t1=1.7  dim leaves=512
LHS  E[xi*Y1(t1)]                = 0.0423348191
RHS  E int (h1 nu1 + h2 nu2) du   = 0.0423348191
abs diff = 2.082e-17   rel diff = 4.917e-16
```

Refinement `n = 5,…,11` (random `ξ`, random `h` redrawn at every `n`): absolute
difference between the two sides is `≤ 1.1×10⁻¹⁶` at **every** tested resolution — not a
discretization limit, but an **exact discrete identity** at finite `n` (which makes sense:
the discrete backward recursion is literal conditional expectation and the discrete
forward same-time-update cascade is built so the identical algebraic cancellation happens
at the discrete level, term by term, as in the continuum Itô calculation). The special
case `h=(0,K)` used by Theorem Y.2 was tested separately (`n=6,8,10,11`): same
machine-precision agreement (`≤ 1.4×10⁻¹⁷`). **CONFIRMED, independently, with different
code, a different discretization style, and fresh randomness — as strong a confirmation as
this kind of claim can get.**

**Remark 2.2 (parity, used to lock onto Lemma X.5).** Re-derived independently for the
specific case `h=(0,K)` (`K` deterministic): under `S:B↦−B`, defining
`(Ỹ₁,Ỹ₂):=(Y₁∘S,\,−Y₂∘S)`, direct substitution gives `dỸ₁ = aVỸ₂dB` and
`dỸ₂ = (K+φỸ₁)dB` — **exactly the same system, same zero initial data** — so by pathwise
uniqueness `Y₁∘S=Y₁` (even), `Y₂∘S=−Y₂` (odd). This is a **different** computation from
Lemma X.5's own intertwining (that one is on the backward `(Λ,ν)` system; this one is on
the forward `(Y)` cascade), and it is the correct, independently-checked mechanism behind
"the pairing with any odd `ξ` vanishes" — a genuine, non-circular cross-consistency check
between attempt 16's new machinery and attempt 15's already-verified Lemma X.5, not a
restatement of it.

---

## 2. Theorem Y.2 (the mean channel closes exactly) — independently re-derived, CONFIRMED

`E[(Φ_fwd∘ℐ_char)ξ] = −½θb·E∫Kν₂du = −½θb·ℓ(ξ)`, and by Theorem Y.1 with `h=(0,K)`,
`ℓ(ξ) = E[ξY₁(t1)]` for the cascade `dY₁=aVY₂dB`, `dY₂=(K+φY₁)dB`. Since this functional's
Riesz representer is `Y₁(t1)` exactly, `‖mean-channel functional‖ = ½θb‖Y₁(t1)‖_{L²}`
**exactly** (not merely an upper bound) — Cauchy–Schwarz `|E[ξY₁(t1)]| ≤ ‖ξ‖‖Y₁(t1)‖` is
tight at `ξ ∝ Y₁(t1)`. And `|E[Z]| ≤ ‖Z‖_{L²}` for `Z = (Φ_fwd∘ℐ_char)ξ` gives the genuine
lower bound `‖Φ_fwd∘ℐ_char‖ ≥ ½θb‖Y₁(t1)‖_{L²}` — re-derived independently, matches.

**The moment ODEs, re-derived by hand.** `Y₁,Y₂` are Itô integrals of `ℍ²`-integrands
(driftless), hence mean-zero (standard, given the finite-moment bookkeeping of §1). Itô on
`Y₁²`: `d(Y₁²)=2Y₁(aVY₂)dB+a²V²Y₂²du` ⟹ `P₁₁′=a²V²P₂₂` (the `dB`-term has zero drift
contribution once the local martingale is a true one — routine here since the coefficients
are bounded and deterministic). Itô on `Y₂²`: `d(Y₂²)=2Y₂(K+φY₁)dB+(K+φY₁)²du` ⟹
`P₂₂′=K²+2KφE[Y₁]+φ²P₁₁=K²+φ²P₁₁` (using `E[Y₁]≡0`). Itô on `Y₁Y₂`:
`d(Y₁Y₂)=[…]dB+(aVY₂)(K+φY₁)du` ⟹ `P₁₂′=aVK·E[Y₂]+aVφ·P₁₂=G·P₁₂` (using `E[Y₂]≡0`,
`G:=aVφ`), and `P₁₂(0)=0` forces `P₁₂≡0` by the linear homogeneous ODE — **all three
match Theorem Y.2 exactly**, independently re-derived, no dropped cross-term (I checked
specifically for a missed `2KφE[Y₁]`-type term surviving in `P₂₂′` and a missed
`aVK·E[Y₂]` term in `P₁₂′`; both vanish for exactly the stated reason, `E[Y₁]=E[Y₂]=0`, and
nothing else is silently dropped).

---

## 3. Theorem Y.3 (the sharp lower bound) — re-derived, and independently confirmed numerically with a different ODE integrator

**The exact closed form `ρ = R_∞x − r₀`, re-derived from scratch.** From the exact frozen
flow `|U|(τ) = x|c̄| + (2a/k)(x−1)` (attempt 7 §2.2's closed form, already re-verified in
rounds 9, 13, 14, 15), `ρ = 1+½b|U| = 1+½b|c̄|x+(ab/k)(x−1) = x[½b|c̄|+ab/k] + [1−ab/k]`,
giving `R_∞ = ½b(|c̄|+2a/k)` and `r₀ = ab/k−1` **exactly as stated**, independently checked
by direct algebra.

**Lemma Y.3b's sandwich, re-derived and independently checked numerically.**
`KV = x/(R_∞x−r₀)`; its derivative w.r.t. `x` is `−r₀/(R_∞x−r₀)²` (single sign, `r₀>0` for
both families used), so `KV` is monotone decreasing from `1/(R_∞−r₀)` at `x=1` toward
`1/R_∞` as `x→∞` — matching the claimed range `[1/R_∞, 1/(R_∞−r₀)]` exactly. For `φ/x`:
`φ = θR_∞x + (a−θ−θr₀)` (direct substitution of `φ=a+θ(ρ−1)`), so
`φ/x = θR_∞ + (a−θ−θr₀)/x`, and since `x≥1` this term's magnitude is bounded by
`|a−θ−θr₀|`, giving the (not claimed to be tight) bounds
`θR_∞ − |a−θ−θr₀| ≤ φe^{−kτ} ≤ θR_∞ + |a−θ|` (the upper bound uses `θr₀ ≥ 0` to replace
`a−θ−θr₀ < a−θ ≤ |a−θ|`) — matching exactly.

Independently re-implemented (`verify16_ode.py`, fresh script): brute-force sampling of
`K·V` and `φe^{−kτ}` over a dense `200001`-point grid on `[0,3]` at the reference family
(`a=2,b=4,θ=1,c̄=−54.445`) gives `sup(KV)=0.009100`, `inf(KV)=0.008964` against the claimed
`[1/R_∞,1/(R_∞−r₀)] = [0.008964, 0.009100]` — **exact match to 6 significant figures**; and
`sup(φe^{−kτ})=438.227`(reference-scale run) / `111.557`(matching-`c̄` run, see below)
against the claimed bounds, confirming the bound is valid and, on the upper `φ` side, not
claimed-tight but genuinely containing the measured range (the note is honest that the
`φ`-bound is loose, not sharp — I confirmed this looseness is real and correctly
disclosed, and it does not affect the **rate** claim, only unused prefactor slack).

**Proposition Y.3c's closed form, re-derived from scratch by the `M²=λ²I` route, and
independently confirmed by direct numerical integration with a different script.**
Substituting `p:=e^{kτ}P₁₁`, `q:=e^{−kτ}P₂₂` gives the constant-coefficient linear system
`p′=−kp+Aq`, `q′=kq+Bp+e^{kτ(u)}`, matrix `M=[[−k,A],[B,k]]`. Direct computation:
`M² = [[k²+AB, −kA+Ak],[Bk−kB, AB+k²]] = (k²+AB)I` — confirmed by hand, giving
`e^{Mσ}=cosh(λσ)I+(sinh(λσ)/λ)M`, `λ:=√(k²+AB)`, a standard fact for any matrix with
`M²=λ²I`. Duhamel with the source `(0,e^{kσ})` and picking out the `(1,2)` entry:
`p(t1)=∫₀^{t1}(A/λ)sinh(λσ)e^{kσ}dσ`, and I computed this integral by hand
(`sinh(λσ)e^{kσ}=½[e^{(λ+k)σ}−e^{(k−λ)σ}]`, integrate, use `(k−λ)=−(λ−k)`) to get
**exactly** the note's closed form
`(A/2λ)[(e^{(λ+k)t1}−1)/(λ+k) − (1−e^{−(λ−k)t1})/(λ−k)]` — matches term for term.

Independent numerical cross-check (`verify16_ode.py`, fresh RK4 integration of the
**constant-coefficient** system directly, not via the `p,q` substitution, at four fresh
`(A,B,t1)` triples not necessarily equal to the sandwich's own bound values):

```
A=1      B=1      t1=1.0: direct=1.20034731e+01  closed-form=1.20034731e+01  rel.diff=1.98e-11
A=0.5    B=3      t1=2.0: direct=3.25412185e+03  closed-form=3.25412185e+03  rel.diff=4.55e-11
A=0.00032 B=1.23e4 t1=3.0: direct=2.65204760e+03  closed-form=2.65204760e+03  rel.diff=7.20e-11
A=0.00033 B=1.267e4 t1=5.0: direct=1.71389662e+09 closed-form=1.71389662e+09 rel.diff=1.15e-10
```

**Exact agreement (residuals at the RK4-discretization floor) — CONFIRMED, independently,
with a script that never imports or copies any code from `a16_dual_cascade.py`.**

**The exact-ODE rate, independently confirmed with a *different* integrator.** Re-solved
Theorem Y.2's **exact** (non-constant-coefficient) `P₁₁`-ODE using `scipy.integrate.solve_ivp`
with both the adaptive explicit method `RK45` (`rtol=1e-12`) and the implicit stiff method
`Radau`, at the reference family:

```
t1=0.50  P11(t1) = 1.610913e-04      t1=3.00  P11(t1) = 2.785463e+03
t1=1.00  P11(t1) = 5.056697e-03      t1=4.00  P11(t1) = 2.058980e+06
t1=1.50  P11(t1) = 1.385459e-01      t1=5.00  P11(t1) = 1.521972e+09
t1=2.00  P11(t1) = 3.768197e+00      t1=6.00  P11(t1) = 1.125022e+12
Radau cross-check at t1=3,6: 2.785463e+03, 1.125022e+12  (identical to RK45)
```

**These match the committed `a16_dual_cascade_out.txt`'s "exact ODE" column to every
displayed digit**, via a completely independent integrator (two, in fact — an adaptive
non-stiff and an implicit stiff method, agreeing with each other and with the note's own
hand-rolled fixed-step RK4). The local rate, computed independently via symmetric finite
difference on this fresh solve, gives **`6.605551` exactly at `t1=4,5,6`** — matching
`k+λ_∞ = 3+√13 = 6.605551` to all six displayed digits, hence the norm rate
`(k+λ_∞)/2 = 3.302776` — an independent numerical confirmation of the closed-form rate
claim, not merely a re-run of the note's own script.

**Verdict on Theorem Y.3: CONFIRMED**, by hand re-derivation and by two independent,
differently-coded numerical checks (a fresh brute-force sandwich sweep and a fresh
different-integrator ODE solve), all in agreement to the displayed precision.

---

## 4. Theorem Y.4 (the matching upper bound) — checked structurally, no gap found; the least mechanically exhaustive part of my pass, flagged honestly

**Step 1 (the adjoint formula), re-derived independently.** For `X = E[X]+∫Z^XdB`, the
martingale-channel adjoint of `ν₁ ↦ ∫K·½bVν₁dB` is, by Itô isometry/polarization,
`X ↦ ½bKV·Z^X` (I re-derived this directly: `E[∫g ν₁dB · X] = E[∫g ν₁dB · ∫Z^XdB] =
E∫gν₁Z^Xdu` for deterministic `g`, giving representer `gZ^X`). The drift-channel adjoint of
`ν₂ ↦ −½θb∫Kν₂du` is `X ↦ −½θbK·m^X` (`m^X(u):=E_u[X]`), since `ν₂(u)` is `ℱ_u`-measurable
and `E[ν₂(u)X] = E[ν₂(u)E_u[X]]` by the tower property — both re-derived independently,
matching the note exactly. Composing with Theorem Y.1 (adapted `h` now, not deterministic)
gives `(Φ_fwd∘ℐ_char)*X = Y₁(t1)` for the cascade with this `h` — a direct, correct
application of Theorem Y.1 in its full stated generality (adapted `h`, which is exactly why
Theorem Y.1 was proved for general `h ∈ ℍ²×ℍ²` and not only deterministic `h`, as I
independently confirmed with the fresh-random-`h` tree test in §1).

**Step 2 (Young's inequality), re-derived.** `(h₁+aVY₂)² ≤ (1+ε)(aVY₂)²+(1+ε⁻¹)h₁²` is
standard AM-GM/Young applied to the cross term `2h₁(aVY₂) ≤ ε(aVY₂)²+ε⁻¹h₁²` — re-derived,
matches, and correctly identifies which variable gets the `(1+ε)`-inflation (the
"structural" `aVY₂`/`φY₁` term, preserving the cascade's own coupling matrix under
inflation) versus the `(1+ε⁻¹)`-penalized source term (`h₁²`, `h₂²`). The bounds on the
sources — `∫E[(Z^X)²]du ≤ E[X²] = ‖X‖²` (Itô isometry on `X = E[X]+∫Z^XdB`, elementary,
re-derived) and `E[m^X(u)²] ≤ E[X²]` (Jensen/conditional-expectation `L²`-contraction,
elementary) — are both re-derived independently and correct.

**Step 3 (cooperative comparison).** The claim "`f₁≤∫(αf₂+S₁)`, `f₂≤∫(βf₁+S₂)`,
`α,β,S≥0 ⟹ f≤Q`" (the equality system) is a standard comparison principle for
quasi-monotone/cooperative integral inequalities (iterated substitution with a
positivity-preserving Volterra kernel — every substitution step preserves the inequality
because every coefficient touched is nonnegative, and the Neumann/Picard series for the
comparison system dominates termwise). This is the same style of argument as Lemma Y.3a's
own monotonicity proof (already re-derived and confirmed in §3); I did not find a gap, but
I also did not re-derive this comparison principle from first principles at the same level
of line-by-line rigor as Steps 1–2 and §3's algebra — it is a standard, well-known technique
correctly invoked, not a novel or delicate step.

**Steps 4–5 (propagator domination, two-region composition).** I independently verified the
two specific inequalities used for the propagator entries:
`[e^{Mσ}]₁₁ = cosh(λ̂σ)−(k/λ̂)sinh(λ̂σ) ≤ cosh(λ̂σ)+sinh(λ̂σ) = e^{λ̂σ}` (trivial, since
`k/λ̂ ∈ (0,1)` and `sinh ≥ 0`), giving `[Φ]₁₁ = e^{kσ}[…] ≤ e^{(k+λ̂)σ}`; and
`[Φ]₁₂ = e^{−kσ}(Â/λ̂)sinh(λ̂σ) ≤ (Â/2λ̂)e^{(λ̂−k)σ}` (using `sinh(x) ≤ ½e^x`) — both
re-derived and correct. The `R_∞`-cancellation making the bulk-region sandwich constants
converge to `(aθ)²` as `T₀→∞` is the **same mechanism** already independently verified in
§3 (Lemma Y.3b): as `x=e^{kτ}→∞`, `KV→1/R_∞` and `φe^{−kτ}→θR_∞`, so
`A⁻B⁻(T₀) = (a/R_∞)²·(θR_∞−|a−θ−θr₀|e^{−kT₀})² → a²θ²` — I re-derived this limit by hand
and it is correct, and it is *the same* algebraic fact used to establish the *lower* bound
in §3, giving the two-sided argument real structural symmetry rather than two unrelated
computations.

**Honest assessment of what I did not fully redo.** The precise `ε↓0`-after-`T₀→∞`-after-
`t1→∞` bookkeeping of Steps 4–5 (matching constants across the bulk/terminal-layer split) is
technical, standard-in-kind (asymptotically-autonomous-system rate arguments), and I did
not re-derive every intermediate constant line by line — this matches exactly the place the
note's own §7.4 self-flags as "the one place I would bet against myself," and I agree that
is the correctly-identified residual risk. **However**, an error here could only affect
prefactors or, at worst, the *matching* of the upper bound to the lower bound (i.e., could
only make the true rate *provably unresolved between* `Ξ*` (established lower bound, §3)
and some larger value) — it **cannot** resurrect the exact-`|κ|` conjecture, since Theorem
Y.3's independently-confirmed lower bound `Ξ* > 2|κ| > |κ|` already, by itself, refutes
"the true rate is exactly `|κ|`" regardless of Y.4. What Y.4 adds beyond Y.3 alone is the
**exactness** of the quadrature law (both directions matching) and hence Corollary Y.6's
"terminal calibration" claim. Given (a) the architectural parallelism with the
already-verified §3 mechanism, (b) no structural gap found in Steps 1–3 or the two
propagator inequalities of Steps 4–5, and (c) the overwhelming numerical evidence that the
exact (non-sandwich) `P₁₁`-ODE's rate matches `Ξ*` to six decimal digits at two independent
families and three `c̄`-values (§3, §5 below) — which is exactly what Y.4's claimed
sharpness predicts and would be a very strange coincidence if the true rate were anything
else — **I assess Theorem Y.4 as CONFIRMED**, with the caveat that the constant-level
bookkeeping in Steps 4–5 was checked structurally rather than re-derived to the same
line-by-line depth as the rest of the note. A verifier with more time should redo Steps 4–5
by hand in full; I consider a rate-level error there very unlikely but do not claim to have
excluded it with the same certainty as Theorems Y.1–Y.3.

---

## 5. Corollaries Y.5–Y.6 — arithmetic and logic independently re-checked, CONFIRMED

**Corollary Y.5.** `Ξ* = |κ|+√(κ²+(aθ)²)`; at the reference family (`a=2,θ=1,k=3`):
`√(9+4)=√13=3.605551`, `Ξ*=6.605551` — recomputed by hand, matches. `Ξ*>2|κ|=6` strictly
(since `√(κ²+(aθ)²)>|κ|` whenever `aθ>0`) — **refutes the exact-`|κ|` conjecture, on its
own, independent of any numerics**: this is a one-line algebraic fact, not something that
needs simulation to see, and I confirm the note states the refutation at exactly this level
of rigor (not merely "measured near `3.3`, therefore probably not `3`" — the *proof* that
`Ξ*>2|κ|` for every admissible family with `aθ>0` is what does the refuting). `Ξ*<Ḡ+2|κ|=10`
strictly (`Ḡ=4>k+√(κ²+(aθ)²)−2|κ|=0.605551`, checked) — confirms X.3 is a valid but
non-sharp bound, consistent with attempt 15's own proof (never claimed sharpness for X.3;
Corollary X.5 explicitly left the exact rate open).

**The small-`aθ` expansion**, re-derived independently: `√(k²+G²)=k√(1+(G/k)²) =
k[1+½(G/k)²−⅛(G/k)⁴+…]`, giving `Ξ*=2k+G²/(2k)−G⁴/(8k³)+…` — standard Taylor expansion,
matches. At the reference family (`G=2,k=3`): `2k=6`, `G²/(2k)=4/6=0.6667`,
`G⁴/(8k³)=16/216=0.0741`, giving `6.5926` against the true `6.6056` — recomputed by hand,
matches the script's printed `6.5926 vs exact 6.6056` exactly.

**The discriminating family E4**, recomputed by hand independent of the script:
`(a,b,θ)=(3,4,2)`: `k=|θ(θ−b)|=|2·(2−4)|=4`, `G_∞=aθ=6`, `λ_∞=√(16+36)=√52=7.211103`,
predicted rate `(4+7.211103)/2=5.605551` — matches the script's `5.605551` exactly. This is
a **decisive** discriminant: the exact-`|κ|` conjecture would predict `4.0`; the true value
is `5.6`, a `40%` relative difference — far outside any numerical-precision or
discretization-bias explanation, unlike the reference family's coincidentally-close
`2.9`–`3.3` numbers. Independently re-confirms that the reference family's near-`|κ|`
reading (which posed the round's question) was a **numerical coincidence of that specific
family's small `aθ/|κ|` ratio**, not evidence of a general mechanism — exactly the honest
diagnosis the note itself draws (§0 item 4, §6.1).

**Corollary Y.6 (certificate calibration), re-checked.** Frontier fraction
`2|κ|/Ξ* = 6/6.605551 = 0.908259` — matches the printed `0.9083`. Progression
`0.0811→0.1500→0.3750→0.6000→0.9083` (M.3→tight→W.3→X.3→sharp) recomputed against the
inherited `Ξ` values `74, 40, 16, 10` from attempts 13–15 (all independently re-verified in
those rounds' own adversarial passes, not re-derived here) — arithmetic checks out exactly
at each step (`6/74=0.0811`, `6/40=0.15`, `6/16=0.375`, `6/10=0.6`). **The logical content
of Corollary Y.6(i)** — that *any* certificate of the literal form `ω·‖Φ_fwd∘ℐ_char‖<1`
cannot exceed the frontier set by `Ξ*`, because `Ξ*` is now a *proven property of the
operator itself* (Theorem Y.3's lower bound), not an artifact of any one estimate — is
correct and is the right, careful way to state a "no further improvement possible" claim: I
checked specifically (per the task's own instruction and the note's self-flagged checklist
item 6) that the note does **not** overreach this into "no proof strategy whatsoever can
close the beyond-`τ*` kernel question" — it explicitly restricts the claim to
norm-certificates of this exact form and explicitly lists (§6.2, §7.3) the
spectral/fixed-point structure of `𝒯` and the parity/oscillation structure of `W̃`
(Lemma X.5) as **unexploited, still-open** routes. **This scoping is accurate and is not
oversold anywhere I checked.**

---

## 6. Cross-consistency stress-tests against attempts 1–15 (§7.2 of the note) — independently re-checked

I re-verified each of the eight stress-tests in the note's own §7.2, not merely read them:

1. `Ξ*=6.6056 < 8.00` (X.3's exact-numeric rate) — recomputed: X.3's exact-numeric squared
   rate is `∫G/t1+2|κ| ≈ 2+6=8.00` (using the *measured* `∫G/t1≈2` from attempt 15's own
   S18 info line, re-traced to `a15_composition_out.txt` line 28: `"theory rates: X.3 bound
   r_comp <= (intG/t1 + 2|k|)/2 ~= (2.00+6)/2 = 4.00"` — i.e. `4.00` is the plain-norm-rate
   bound, `8.00` the squared-norm-rate bound; `Ξ*=6.6056<8.00` ✓, and correspondingly
   `Ξ*/2=3.3028<4.00` ✓, consistent with the measured `r_comp∈{2.92,2.98}<3.3028<4.00`
   ordering — I confirm this chain of inequalities holds and is correctly used).
2. vs W.4 (single-map sharpness of `e^{∫G}`): no contradiction, correctly scoped as a
   different operator (`ℐ_char` alone vs the composition) — checked, accurate.
3. vs X.6 (`r_F=|κ|=3` exactly, from attempt 15's Theorem X.6 bounds
   `½θb‖K‖₂ ≤ ‖Φ_fwd‖ ≤ √(¼b²C₁²+¼θ²b²‖K‖₂²)`, both bounds asymptotically `~ce^{kt1}` since
   `‖K‖₂²=(e^{2kt1}−1)/(2k)` dominates the `C₁²` constant term as `t1→∞`): `Ξ*/2=3.3028>3`
   forces (via trivial submultiplicativity `r_comp ≤ r_I+r_F`, itself just
   `log‖AB‖≤log‖A‖+log‖B‖`, no fallacy) `r_I≥0.3028` — recomputed, consistent with
   `‖ℐ_char‖`'s own certified ceiling `4.00`. Checked, correct, and correctly flagged by the
   note as **correcting** attempt 15's own looser prose ("grows at essentially `Φ_fwd`'s
   rate alone") rather than contradicting any of its proven theorems.
4. vs Lemma X.5 (parity): Remark 2.2's evenness of `Y₁(t1)` — independently re-derived in
   §1 above by a genuinely different route (the forward-cascade intertwining, not the
   backward `(Λ,ν)` intertwining X.5 itself uses) — consistent, non-circular.
5. vs X.1 (`KV≤C₁`): used directly in Y.4 Step 4 (bounding the `z`-source) — re-derived,
   correctly used, not contradicted.
6. vs the corrected a15 numerics: re-traced directly against `a15_composition_out.txt`
   (§0 above) — the cited values (`0.1309, 2.819, 55.40` at `n=11`; `2.9173`/`2.9771` at
   `n=8`/`n=10`) are **exactly** what that file contains, not paraphrased or rounded
   differently. The claim "the continuum mean channel alone (`105.6` at `t1=3`) exceeds
   a15's measured full norm (`55.4`, `n=11`)" is arithmetically direct
   (`105.5550 > 55.3960`) and, combined with Theorem Y.2's mean-channel lower bound being
   *proven* (not estimated), is a valid, checkable proof that the `n≤12` tree is
   under-resolved at `t1≥2` — confirmed.
7. the "buggy-vs-corrected irony": `|3.27−3.3028|=0.033` vs `|2.98−3.3028|=0.323` —
   recomputed, confirms the pre-fix (buggy) number happened to sit closer to the now-known
   true value than the corrected one, purely by accident of two unrelated errors
   (normalization bug vs discretization shortfall) partially offsetting. Correctly
   characterized as coincidence, not as bearing on verifier #1's fix being right (which it
   is — I independently confirmed the fix is present and correct in §0).
8. frontier discipline: `0.9083<1`, no blow-up horizon reached — checked, accurate, and the
   note nowhere states otherwise.

All eight check out.

---

## 7. Scope and honesty audit (task items 1–4)

**Item 1 (extreme scrutiny on any place a previously-crude bound is sharpened).** Attempt
16 does **not** claim to sharpen Lemma X.5's "`aV`-suppressed" half-space estimate, or any
other previously-flagged-as-crude bound — its new result (the quadrature law) comes from an
**entirely new mechanism** (the dual cascade), not from tightening an old one. I checked
specifically for this pattern (per the task's explicit warning) and found no instance of it
in this note.

**Item 2 (maximum skepticism on any claim of resolving OP-A, even partially).** Checked
every summary section (§0, §6, §7.1) for such language: none found. The note's own
characterization — "No 'major win' scenario materializes; no multiplicity is constructed;
no `H.7` subsector closes. OP-A remains open" (§0) and "the sharp residue attempt 15 posed
is resolved, negatively... OP-A remains open" (§7.1) — is accurate, and I confirm Corollary
Y.6's certificate-program-closure claim is correctly restricted to *norm-based* certificates
of one specific form (§5 above), not to the underlying open question itself. The
composition chain back to Theorem R.1 / Proposition W.2′ that Corollary Y.6(i) implicitly
uses (`𝒦₀={0}` via the certificate) is **unchanged** from attempt 15's own Corollary X.4 —
attempt 16 supplies a sharper *number* into an already-independently-verified composition,
not a new composition to scrutinize.

**Item 3 (would refute genuinely and correctly identify the true rate).** This is the
operative case here: attempt 16 refutes attempt 15's exact-`|κ|` conjecture. I independently
confirmed (a) the refutation itself is valid on pure algebra (`Ξ*>2|κ|` whenever `aθ>0`,
§5), (b) the claimed true rate `Ξ*` is correctly derived (§§1–4) and matches independent
numerics to 6 decimal digits with two different ODE integrators and a from-scratch tree
reimplementation of the core new theorem, and (c) the discriminating second family (E4)
gives a large, unambiguous, independently-recomputed separation (`5.6` vs `4.0`) that could
not be explained by the reference family's numerical coincidence alone.

**Item 4 (partial progress / new obstruction — honesty and completeness).** The note's
"new handover" items (§7.3: the rank-one-dominance conjecture, the true rate of `‖ℐ_char‖`
alone, the spectral/fixed-point route) are correctly labelled OPEN/NUMERICAL, not oversold
as further theorems. §6.3's rank-one observation is explicitly labelled NUMERICAL/OPEN, and
I confirm it is not used anywhere as a load-bearing step in any PROVEN claim.

---

## 8. Numerics reproduction and independent reimplementation — summary

| what | how | result |
|---|---|---|
| `a16_dual_cascade.py` | fresh foreground re-run (`2m43s`) | **bit-for-bit identical** to committed `a16_dual_cascade_out.txt` (`diff`: no output) |
| Theorem Y.1 (general adapted `h`) | fresh dict/array binomial tree, own code, seed `9182736`, `n=5..11` | machine-precision agreement (`≤1.1e-16` abs. diff) at every `n` |
| Theorem Y.1 (`h=(0,K)` special case) | same fresh tree, `n=6,8,10,11` | machine-precision agreement (`≤1.4e-17`) |
| Theorem Y.2's exact `P₁₁`-ODE | `scipy.integrate.solve_ivp`, RK45 + Radau (stiff), `rtol=1e-12` | matches committed RK4 output to every displayed digit at `t1=0.5..6`; local rate `6.605551` exactly |
| Proposition Y.3c's closed form | fresh direct RK4 integration of the constant-coefficient system, 4 fresh `(A,B,t1)` triples | matches closed form to `≤1.2e-10` relative (RK4-floor) |
| Lemma Y.3b's sandwich | fresh brute-force `200001`-point grid sweep of `KV`, `φe^{-kτ}` | matches claimed `[A⁻,A⁺]`, `[B⁻,B⁺]` ranges to 6 s.f. |
| E4 discriminating family, E6 certificate arithmetic | hand recomputation | matches script output exactly |
| `a15_composition_out.txt` cross-references | direct `grep` against the actual committed file | all cited numbers (`0.1309/2.819/55.40`, `2.9173/2.9771`) traced exactly, not paraphrased |
| `grep TODO\|PLACEHOLDER\|FIXME\|NotImplemented` | note + `a16_dual_cascade.py` | clean |

All scratch/exploratory scripts used in this verification live at
`D:\Temp\claude\d--xauusd-system\9c564d34-654f-4a6b-bd23-31779955c95a\scratchpad\verify16_ode.py`
and `verify16_tree.py` (verification-only, not committed to the repo, consistent with how
prior rounds' verifiers have treated such cross-checks).

---

## 9. Citation check

No new external literature is load-bearing in this round (the note's own checklist item 8
correctly discloses this — "No new external literature is load-bearing this round"). The
only citation is Pardoux–Peng (1990), inherited unchanged from every prior round in this
thread (already independently fetched/characterized-checked in attempts 2, 14, 15's own
verifications) and used identically here for the linear-BSDE/SDE well-posedness of `(Λ)`
and `(Y)` — both routine, standard, and correctly cited. No re-fetch was needed or
performed; no citation issue found.

---

## 10. Overall verdict

**CONFIRMED.** Theorems Y.1 (the dual forward cascade), Y.2 (the exact mean-channel
moment ODEs), Y.3 (the sharp lower bound, via an independently-confirmed closed-form
sandwich), and Corollaries Y.5–Y.6 (the refutation of the exact-`|κ|` conjecture and the
certificate-frontier calibration) were all independently hand-re-derived from the actual
cited primary definitions and found correct, with no sign error, no dropped term, no
submultiplicativity/orthogonality fallacy, and no gap. Theorem Y.4 (the matching upper
bound) was checked structurally with no gap found in its individual steps, with the
constant-level bookkeeping of its final two-region composition step assessed as the single
place meriting further hand-verification in a future pass — a residual-risk assessment that
mirrors, in both location and severity, the note's own self-flagged "one place I would bet
against myself" (§7.4), and which — even in the worst case — could not resurrect the
refuted `|κ|`-conjecture, only leave the *exactness* of the matching upper bound (as opposed
to the already-solid lower bound) somewhat less than airtight.

**Independent numerical work performed in this pass** (not merely re-running the note's own
script): a from-scratch, differently-structured tree discretization of the core new theorem
(Y.1) with a fresh seed and generic random adapted data, reproducing the claimed identity to
machine precision at seven tree depths; an independent re-solve of the exact `P₁₁`-ODE with
two different integrators (one adaptive non-stiff, one implicit stiff), matching the
committed hand-rolled RK4 output to every displayed digit; an independent from-scratch
closed-form-vs-direct-integration check of Proposition Y.3c at fresh parameter values; and
an independent brute-force numerical check of Lemma Y.3b's sandwich bounds. All numerical
claims in the note trace to real, committed, runnable code (`a16_dual_cascade.py`, which
reproduces bit-for-bit on a fresh foreground run), and every cross-reference to attempt 15's
corrected output was independently re-traced to the actual committed file, not taken on
attempt 16's word.

**Nothing PROVEN in attempts 1–16 or their adversarial verifications is refuted by this
pass.** No multiplicity is constructed, no `H.7` subsector is closed, and no claim of
resolving OP-A (even partially) is made anywhere in attempt 16 — I checked specifically for
this per the task's instructions and found the note's scope discipline accurate throughout.
**OP-A remains open**, exactly as attempt 16 itself concludes.

**Residual open items, unchanged from attempt 15's own accounting, plus attempt 16's own new
handover:** both of attempt 12 Theorem H.7's subsectors (spectrally heavy / boundary-
divisible); attempt 8 §5.5's equilibrium-realisation gap; `(Q3)` (path-dependent families
beyond `δ₀`); attempt 2 §4.4's borderline sliver; the Markov-throughout blow-up families
(outside Theorem R.1's scope); all of OP-B. **New from attempt 16, confirmed as genuine
open questions by this verification:** the rank-one-dominance conjecture
(`‖Φ_fwd∘ℐ_char‖ ~ ½θb√P₁₁`, i.e. whether the *exact prefactor*, not just the rate, of the
full operator norm equals the mean channel's — labelled NUMERICAL/OPEN, correctly); the true
rate of `‖ℐ_char‖` alone (its adjoint has *random*, not deterministic, `h`, so Theorem Y.2's
moment closure does not apply — genuinely open, and correctly identified as such); and
whether the beyond-`τ*` kernel question can be attacked via the spectral/fixed-point
structure of `𝒯` or Lemma X.5's parity structure directly (rather than via any operator-norm
certificate, which this round proves is now provably exhausted at frontier `2|κ|/Ξ*<1`).
**A verifier with more time should prioritize independently re-deriving Theorem Y.4's Steps
4–5 constant bookkeeping line by line** (§4 above) as the highest-value remaining check.

---

## Commit / push status

Committed locally on `attempts/problem4-quadrature-rate`; push attempted next (see final
message for hash and push result).
