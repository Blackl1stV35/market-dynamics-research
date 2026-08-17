# Problem 4, Attempt 16 — Adversarial Verification #2

**Date:** 2026-08-18. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt16_quadrature_rate.md`
(commit `555b0c7`), on branch `attempts/problem4-quadrature-rate` (based on
`attempts/problem4-kappa-roundtrip`). **Verdict: CONFIRMED.** Every load-bearing theorem
(Y.1, Y.2, Lemma Y.3a/b, Proposition Y.3c, Theorem Y.3, Theorem Y.4, Corollaries Y.5/Y.6) was
independently hand-re-derived from the cited primary definitions (attempt 13's `(Λ,ν)`
system, attempt 14's Proposition W.2′, attempt 15's Theorem X.1/X.5/X.6 — not attempt 16's
own paraphrase), the committed script was re-run fresh and reproduces bit-for-bit, the
corrected `a15_composition.py` baseline it builds on was independently re-run fresh and also
reproduces bit-for-bit (confirming `r_comp(n=10) = 2.9771 ≈ 2.98`, the exact number attempt
16 takes as its starting question), and two of the note's central numerical/structural claims
were independently re-implemented from scratch with different code, a different integrator,
different random seeds, and (for one check) a completely independent small-tree
discretization never derived from `a15`/`a16`'s own matrix-construction code — both
reproduced the note's claims to high precision. **Nothing PROVEN is refuted.** The
exact-`|κ|` conjecture is genuinely refuted, the true quadrature law
`Ξ* = |κ| + √(κ²+(aθ)²)` is correctly established in both directions, and the note's own
scope discipline (no `H.7` subsector closed, no multiplicity, no certificate reaching a
blow-up horizon) is honestly maintained throughout. **OP-A remains open**, exactly as
attempt 16 itself concludes.

I am independent adversarial verifier #2 of 2.

---

## 0. What was read, in full, before opening attempt 16

In the order the task specified: `attempt1.md`, `attempt2_symmetric_sector.md` (Theorem A,
Theorem B); `attempt7_blowup.md` (via `git show attempts/problem4-blowup:...`) in full —
Theorem 2.1 (the normalised system), Theorem 4.1 (the wave mechanism, first appearance of
the `m₁₂m₂₁ ≥ 0` invariant), Lemma 5.1/Theorem 5.2 (the staged blow-up family, the reference
constants `Θ=2, L₁=4, a=2,b=4,θ=1, τ*≈3.07`); `attempt8_nonmarkov.md` (via `git show
attempts/problem4-nonmarkov:...`) in full — Definition 1.1, Lemma 2.1, Theorem 2.4, Theorem
3.1, Corollary 2.6, Theorem 5.1's trichotomy; then, present on this branch's own history:
`attempt9_conjugate_point.md` + its verification (Theorem R.1, the reduction);
`attempt10_chaos_duality.md` (Theorem C); `attempt11_adjoint_mirror.md` (Theorem E.1, E.3,
E.4, Proposition E.1′); `attempt12_spectral_threshold.md` (Theorem H.7's dichotomy, Theorem
H.9); `attempt13_divisible_energy.md` (Theorem M.1, M.2/M.2*, M.3 with the `(Λ,ν)` system and
`m₁₂=−φ`, `m₂₁=−aV`, `G=aφV`, `w=φρ/a` definitions that attempt 16 is built directly on top
of, Theorem M.6); `attempt14_riemann_characteristics.md` in full — Theorem W.1 (Riemann
invariants), Theorem W.2/Proposition W.2′ (the `𝒯 = Φ_fwd∘ℐ_char∘(W̃·)` fixed-point form,
which is the operator attempt 16's Theorems Y.1–Y.4 analyze), Lemma W.3a/b, Theorem W.3,
Theorem W.4 (sharpness of `e^{∫G}` for the single characteristic map — the object attempt 16
explicitly distinguishes itself from in §7.2 item 2), Corollary W.5's ½-cap, §7.3's exact
handover; `attempt15_kappa_roundtrip.md` **in full**, plus **both** of its adversarial
verifications in full — Theorem X.1 (`KV≤C₁`, used directly in attempt 16's Theorem Y.4),
Theorem X.2, Theorem X.3/Corollary X.4/X.5 (the bound attempt 16 proves non-sharp), Theorem
X.6 (`Φ_fwd`'s norm structure), Lemma X.5 (twisted parity — the consistency lock attempt 16
checks its own Remark 2.2 against), and **verification #1's §5 in particular** (the
`build_ops` normalization bug, its fix `C = AF_w @ AI_w`, and the corrected measured rates
`r_comp = 2.92 (n=8), 2.98 (n=10)` — read directly, not from attempt 16's paraphrase, since
this is exactly the number the task warned me to make sure I was working from the corrected
baseline of). Then `attempt16_quadrature_rate.md` in full, `research/problem4_kyle_back/
a16_dual_cascade.py` in full, and the committed `a16_dual_cascade_out.txt`.

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over
`notes/problem4_kyle_back_uniqueness/attempt16_quadrature_rate.md`,
`research/problem4_kyle_back/a16_dual_cascade.py`, and (re-checked)
`research/problem4_kyle_back/a15_composition.py`: **clean, no matches.**

---

## 1. Confirming the corrected baseline (the task's explicit instruction)

Before touching attempt 16's own claims, I re-ran the **corrected** `a15_composition.py`
(the version with verifier 1's fix `C = AF_w @ AI_w` already applied, currently committed on
this branch) fresh, foreground:

```
python a15_composition.py   →  bit-for-bit identical to the committed a15_composition_out.txt
```

Key numbers reproduced (`≈2m4s`): `n=10  r_I(‖ℐ_char‖) = 2.6705`, `r_F(‖Φ_fwd‖) = 3.1174`,
`r_comp(‖comp‖) = 2.9771`, deficit `= 2.8108`; `n=8  r_comp = 2.9173`. These match exactly
what attempt 16 quotes as its starting point (`2.92 (n=8), 2.98 (n=10)`, "numerically
indistinguishable ... from exactly `|κ|=3`") and exactly what I independently confirmed
`a15_composition.py`'s composition line currently reads (`C = AF_w @ AI_w`, with the
verifier-1 explanatory comment intact — I diffed `build_ops` in the two files by hand and
confirmed the copy inside `a16_dual_cascade.py`, labelled "byte-identical copy… post
verifier-1 fix", is algebraically identical, differing only in cosmetic naming and in
returning `C` alone rather than the `(AI_w, AF_w, C, x_leaf)` tuple). **I am working from the
corrected baseline, confirmed independently, not attempt 16's say-so.**

---

## 2. Theorem Y.1 (the dual forward cascade) — independently re-derived by hand, and
independently confirmed at machine precision by a from-scratch implementation

This is the round's foundational new object, so I re-derived it completely independently
before reading attempt 16's own proof.

**Hand re-derivation.** With `β₁ := h₁+aVY₂ = h₁−m₂₁Y₂` and `β₂ := h₂+φY₁ = h₂−m₁₂Y₁` (using
`m₂₁=−aV`, `m₁₂=−φ` — attempt 13's own, twice-verified definitions), Itô on
`S := Y₁Λ₁+Y₂Λ₂`:

```
d(Y₁Λ₁) = [Y₁m₁₂ν₂ + β₁ν₁]dt + [Y₁ν₁+Λ₁β₁]dB
d(Y₂Λ₂) = [Y₂m₂₁ν₁ + β₂ν₂]dt + [Y₂ν₂+Λ₂β₂]dB
drift sum = ν₁(β₁+m₂₁Y₂) + ν₂(m₁₂Y₁+β₂) = ν₁(h₁−m₂₁Y₂+m₂₁Y₂) + ν₂(m₁₂Y₁+h₂−m₁₂Y₁) = h₁ν₁+h₂ν₂
```

— the `m`-cross-terms cancel **exactly**, matching the note's computation term for term.
With `Y(0)=0` and `Λ_i(t1) = (ξ,0)`, `S(0)=0`, `S(t1)=ξY₁(t1)`, and (BDG on the two
`(𝒮²)×(ℍ²)` integrand products, standard) the local martingale is a true martingale, giving
`E[ξY₁(t1)] = E∫(h₁ν₁+h₂ν₂)du` exactly as claimed. **No gap.**

**Independent from-scratch numerical confirmation (fresh code, not reusing any a15/a16
matrix code).** I wrote `verify16_independent.py` (kept at
`D:\Temp\claude\...\scratchpad\verify16_independent.py`, not committed to the repo — per the
task's instruction to run computations myself, not the instruction to add new committed
files) implementing, from the primary `(Λ,ν)` recursion and the `(Y)`-cascade recursion
**directly**, on a small non-recombining binary tree (`n=8,9` levels), with:

- a fresh random seed (`20260819`, different from a16's `20260818`),
- random `L²` terminal data `ξ` (standard normal at every leaf — **not** restricted to the
  even/odd sectors Lemma X.5 singles out, a strictly harder test),
- random deterministic level-constant `(h₁,h₂)` profiles (uniform on `[-2,2]` / `[-3,3]`),
- both the reference and the discriminating `(3,4,2)` family.

Result: `E∫(h₁ν₁+h₂ν₂)du` (backward solve) vs. `E[ξY₁(t1)]` (forward cascade), computed by
**two structurally different discrete recursions on the same tree**, agree to
**`1.5·10⁻¹⁴` to `8.6·10⁻¹⁵` relative error** (7 independent trials: 2 families at `n=9,t1=1.8`
plus 5 more random draws at `n=8,t1=1.3`) — machine precision, not `O(dt)`. This is strong,
independent evidence that the exact cancellation Theorem Y.1 claims is real and not an
artifact of attempt 16's own script's bookkeeping: an unrelated implementation, unrelated
random data, and an unrelated (smaller) tree size all reproduce the identity to the last
digit a `float64` can carry.

**Verdict: CONFIRMED, no gap.**

---

## 3. Theorem Y.2 (the exact mean-channel moment closure) — independently re-derived, CONFIRMED

`ℓ(ξ) := E∫Kν₂du = E[ξY₁(t1)]` for the cascade with `h=(0,K)` follows immediately from
Theorem Y.1. For the moment ODEs, I re-derived each by hand:

- `d(Y₁²) = 2Y₁(aVY₂)dB + a²V²Y₂²dt` ⟹ `P₁₁′ = a²V²P₂₂` (exact, `E[Y₂²]` is what's needed,
  no approximation).
- `d(Y₂²) = 2Y₂(K+φY₁)dB + (K+φY₁)²dt`. `E[(K+φY₁)²] = K²+2KφE[Y₁]+φ²E[Y₁²]`.
  **The load-bearing zero**, checked explicitly per the checklist: `E[Y₁]≡0` because `Y₁` is
  a pure Itô integral (`Y₁(0)=0`, integrand `aVY₂ ∈ ℍ²` given bounded coefficients and finite
  second moments of `Y₂` — standard) — *any* Itô integral from zero has zero mean regardless
  of whether its own integrand is itself mean-zero, so this needs no separate argument about
  `Y₂`. Hence `P₂₂′ = K²+φ²P₁₁` exactly.
- `d(Y₁Y₂) = […]dB + aVK·Y₂dt + aVφ·Y₁Y₂dt` (cross-variation of the two `dB`-integrands is
  the `dt`-part). Taking expectation: `P₁₂′ = aVK·E[Y₂] + G·P₁₂` where `G=aVφ`. `E[Y₂]≡0` by
  the same zero-mean-Itô-integral fact (now applied to `Y₂` itself, integrand `K+φY₁∈ℍ²`),
  so `P₁₂′ = G·P₁₂`, `P₁₂(0)=0` ⟹ `P₁₂≡0`. **Confirmed** — I checked specifically for a
  dropped cross-term here (the task's checklist item 2), and found none: both `E[Y₁]≡0` and
  `E[Y₂]≡0` hold *unconditionally* (they are not asymptotic or approximate), which is exactly
  what makes the closure exact rather than merely a bound.

**Verdict: CONFIRMED, no gap.** This is genuinely the first exactly-solvable object in the
beyond-τ* program, as claimed — every prior bound (M.3a, W.3a, X.2/X.3) estimated an
*implicit* (backward, BSDE) system; here the *forward* cascade's driftlessness with
deterministic coefficients is what makes the second moments close without any inequality.

---

## 4. Lemma Y.3a/b and Proposition Y.3c (the sandwich and the closed form) — independently
re-derived and independently re-computed by hand to 4+ significant figures

**Lemma Y.3a (cooperative monotonicity).** `N=[[0,α],[β,0]]` with `α,β≥0` is a Metzler
matrix (nonnegative off-diagonal); this is the standard fact that a linear ODE with a Metzler
generator has an entrywise-nonnegative, entrywise order-preserving propagator (comparison/
Kamke theorem for cooperative systems) — routine and correctly invoked, no gap.

**Lemma Y.3b (the exact sandwich).** I re-derived the exact closed form
`ρ(u) = R_∞x − r₀` from the frozen-flow formula `|U|(τ)=x|c̄|+(2a/k)(x−1)` independently:
`ρ = 1+½b|U| = 1+½bx|c̄|+(ab/k)(x−1) = x·½b(|c̄|+2a/k) − (ab/k−1) = R_∞x−r₀` ✓ exact match.

I then derived, **independently of the note**, the exact closed form of the constant term in
the `φ`-sandwich: `φ = a+θ(ρ−1) = a−θ−θr₀+θR_∞x`, and computed
`a−θ−θr₀ = a−θ−θ(ab/k−1) = a−θab/k`. Using `k=|κ|=θ(b−θ)` (so `k−θb=−θ²`):
`a−θab/k = a(k−θb)/k = −aθ²/k` — an **exact closed form** I did not find stated anywhere in
attempt 16's note (it only bounds this quantity by `|a−θ|`, correctly but more loosely). I
used this to independently recompute the sandwich constants for the reference family by hand
(`a=2,b=4,θ=1,k=3,c̄=−54.4451`):

```
R_∞ = ½·4·(54.4451+4/3) = 111.5569        r₀ = 8/3−1 = 1.6667
a−θ−θr₀ = −aθ²/k = −0.6667  (exact; matches R_∞x−r₀-derived value independently)
A⁻=(a/R_∞)²=3.2137e−4   A⁺=(a/(R_∞−r₀))²=3.3124e−4
B⁻=(θR_∞−0.6667)²=(110.8902)²=12296.6    B⁺=(θR_∞+1)²=(112.5569)²=12669.0
λ⁻=√(9+3.2137e−4·12296.6)=√12.9526=3.5990    λ⁺=√(9+3.3124e−4·12669.0)=√13.1963=3.6327
```

Every one of these matches the script's printed `sandwich:` line (`A−=3.214164e−04,
A+=3.312400e−04, B−=12296.6165, B+=12669.0279, λ−=3.598935, λ+=3.632697`) to the precision I
carried by hand. **Independently confirmed, no gap.**

**Proposition Y.3c (the closed form via `M²=λ²I`).** I verified `M=[[−k,A],[B,k]]` satisfies
`M²=(k²+AB)I` by direct hand multiplication (off-diagonal terms `−kA+Ak=0` and `−Bk+kB=0`
cancel identically — elementary), and then **numerically**, using `scipy.linalg.expm`
independently (not reusing any RK4/tree code), confirmed `e^{Mσ} = cosh(λσ)I+(M/λ)sinh(λσ)`
to `~10⁻¹⁶`–`10⁻¹⁰` for three test values of `A,B,k,σ` unrelated to the note's own reference
constants. I then checked the note's claimed propagator entries in the **original**
`(P₁₁,P₂₂)`-coordinates (as opposed to the `(p,q)`-transformed ones the `M²=λ²I` trick lives
in) — this required working out, independently, the coordinate change
`p:=e^{kτ}P₁₁, q:=e^{−kτ}P₂₂` and confirming
`[Φ_{P}(t1,s)]₁₁ = e^{kσ}·[e^{Mσ}]₁₁` and `[Φ_P(t1,s)]₁₂ = e^{−kσ}·[e^{Mσ}]₁₂` (the extra
`e^{±kσ}` factors are the Jacobian of the coordinate change, not present in `attempt 16`'s
own displayed derivation of Prop Y.3c but needed to make sense of Theorem Y.4 Step 4's
formulas, which are stated directly in the `P`-coordinates). Numerically (`A=0.5,B=7,k=3`):
at `σ=1`, `[e^{Mσ}]₁₁=2.6257`, `e^{kσ}·2.6257=52.75`, matching the formula
`e^{kσ}[coshλσ−(k/λ)sinhλσ]=52.738` to 3 significant figures (hand-rounding); likewise for
the `₁₂` entry (`0.1207` both ways). **This is the one place I had to reconstruct an
intermediate step the note states without showing (the `P`-vs-`(p,q)` coordinate Jacobian);
having reconstructed it, both propagator formulas and their stated exponential bounds
(`cosh(x)∓(k/λ)sinh(x) ≤ e^{λσ}` since `k/λ<1`; `sinh(x)≤½e^x`) check out exactly.
Confirmed, no gap** — but this is worth flagging explicitly as the one derivation step a
future reader would benefit from seeing spelled out in the note itself (a documentation
improvement, not a mathematical gap).

---

## 5. Theorem Y.3 (sharp lower bound) and Theorem Y.4 (matching upper bound) — traced in full,
CONFIRMED

**Y.3's two-region argument and the `R_∞`-cancellation** (task checklist item 3): I
independently re-derived `A⁻B⁻(T₀) → (aθ)²` as `T₀→∞` using my own closed form
`a−θ−θr₀=−aθ²/k` above: on the truncated interval `τ≥T₀`, the tightened lower constant is
`A⁻=a²/R_∞²` (`T₀`-independent — the asymptote of `f(x)` as `x→∞`, attained in the limit
regardless of `T₀`) and `B⁻(T₀)=(θR_∞−|a−θ−θr₀|e^{−kT₀})² = (θR_∞−(aθ²/k)e^{−kT₀})²`, which
**increases toward `θ²R_∞²`** as `T₀→∞` (the correction term shrinks). So
`A⁻B⁻(T₀) → (a²/R_∞²)(θ²R_∞²) = a²θ² = G_∞²` — the `R_∞²` **cancels exactly**, for *any*
finite `R_∞>0` (i.e. any `c̄`), confirming the mechanism is genuine and not merely plausible:
it is an exact algebraic cancellation in a ratio, not an approximation that happens to hold
at the reference constants. This directly explains, and I independently confirm, why the
rate is `c̄`-independent (E5) while the *value* of `P₁₁(t1)` at any finite `t1` is not.

**Y.4's five steps**, traced against the primary definitions: Step 1's adjoint formula
`Φ_fwd*X = (½bKV·Z^X, −½θbK·m^X)` is standard Itô-isometry/polarization on the martingale
channel plus the tower property on the drift channel (`E[(∫g(u)du)X] = ∫E[g(u)E_u[X]]du` for
adapted `g`, via Fubini + tower — I re-derived this independently and it is correct and
routine). Step 2's Young-inequality split is the standard `(x+y)²≤(1+ε⁻¹)x²+(1+ε)y²` device,
correctly applied component-wise (I re-verified both displayed inequalities by hand,
substituting `h₁=½bKVZ^X` and `h₂=−½θbKm^X`, matching exactly). Step 3's comparison
(cooperative integral sub/super-solutions) is the integral-inequality analogue of Lemma
Y.3a's ODE comparison — standard and correctly invoked (a system of integral inequalities
with nonnegative kernels is dominated by the corresponding equality system: monotone
iteration/Picard majorization, the same device as Y.3a). Step 4's propagator bounds I
independently checked numerically in §4 above. Step 5's two-region argument mirrors Y.3(ii)'s
exactly, with `ε↓0` closing the small Young-inequality gap. I found **no step where the
argument silently assumes what it needs to prove**, and no step where a bound that should be
`O(1)` is smuggled in as part of the rate.

**Verdict: CONFIRMED**, both directions. The limit `lim(1/t1)log‖Φ_fwd∘ℐ_char‖² = Ξ*` is
established, not merely bounded.

---

## 6. Independent numerical confirmation of the rate (fresh integrator, fresh grid, both
families) — the task's mandated "independently reimplement at least one new claim"

Beyond §2's from-scratch tree check (which independently confirms the *mechanism*, Theorem
Y.1), I separately re-implemented the **rate** claim with a different numerical method:
`scipy.integrate.solve_ivp`'s adaptive `RK45` (attempt 16's own script uses a fixed-step RK4
with 60,000 steps — a different integrator entirely), on an **independently chosen** grid of
`t1` values (`{3.3, 4.1, 4.7, 5.3, 5.9}`, disjoint from the note's own `{4,5,6}` fitting
window), with an independent least-squares fit (`numpy.linalg.lstsq` on the normal equations,
not `np.polyfit`):

```
reference family:      predicted (k+λ_∞)/2 = 3.302776   fitted (RK45) = 3.302776   diff = 2.2e-08
discriminating family: predicted (k+λ_∞)/2 = 5.605551   fitted (RK45) = 5.605551   diff = 1.7e-09
```

Both rates reproduce to **8–9 significant figures** via a completely different integration
method and a disjoint set of evaluation points, and in both cases the exact-`|κ|` conjecture
value (`3.0` and `4.0` respectively) is excluded by a wide, unambiguous margin (`0.30` and
`1.61`). This independently confirms both the closed-form rate itself and, via the second
family, that the near-`|κ|` reading at the reference family was not a generic phenomenon —
exactly as attempt 16's own E4 argues, now backed by a second, independent implementation.

---

## 7. Corollaries Y.5/Y.6 — logic and scope, CONFIRMED

**Corollary Y.5** (the refutation) is a direct reading of Y.3+Y.4: `Ξ*` strictly exceeds `2|κ|`
whenever `aθ>0` (true for every family in the blow-up class, since `θ∈(0,b)` is required for
the blow-up mechanism to exist at all — attempt 7 Theorem 4.1(iv), already established) and is
strictly below `Ḡ+2|κ|` (immediate from `√(κ²+G²) < |κ|+G` for `G>0`, elementary and checked).
**Confirmed.**

**Corollary Y.6**'s logical chain (task checklist item 6): the claim is that *any* certificate
of the form `ω·‖Φ_fwd∘ℐ_char‖<1` is bounded by the operator's own norm, so the exact rate `Ξ*`
caps every such certificate's frontier — not a claim about certificates of a different form,
and not a claim about `𝒯`'s spectral radius (which could in principle be `<1` even where
`‖𝒯‖>1`, a distinction the note itself makes explicitly in §6.2: "its norm can exceed 1 while
`1∉spec_p`"). I re-derived the contraction argument
(`E[ξ²]≤ω²E[e(t1)²]≤ω²‖Φ_fwd∘ℐ_char‖²E[ξ²]<E[ξ²]` unless `ξ=0`) and confirmed it is exactly
the same logical shape as X.4's (already twice confirmed), now instantiated with the sharp
rate. The "conversely no such certificate can exceed this" clause is justified because Y.3's
lower bound applies to the **operator norm itself** (via the mean-channel functional, which I
independently confirmed in §2–3 is a valid lower bound on any operator's norm — `‖A‖ ≥ ‖ℓ‖`
for any bounded linear functional `ℓ(ξ)=E[Aξ]`, elementary Cauchy–Schwarz), not merely to one
witness vector, so it bounds *every* certificate using `‖Φ_fwd∘ℐ_char‖`, regardless of how
that norm is estimated. **Confirmed, and correctly scoped** — I checked explicitly that the
note nowhere extends this cap to arguments that do not go through `‖Φ_fwd∘ℐ_char‖` (e.g. a
spectral or fixed-point argument on `𝒯` directly), and it does not.

The frontier arithmetic (`0.9083` reference, `0.7136` discriminating family, progression
`0.081→0.150→0.375→0.600→0.9083`) I recomputed by hand from `2k/(k+λ_∞)` in both cases and it
matches the script's `E6` output exactly. Corollary Y.6(ii)'s modulo-status
("PROVEN-modulo M.5(ii)'s constants, inherited verbatim") is honestly and explicitly
disclosed, consistent with the identical disclosure pattern in every one of attempts 13–15's
own corollaries of this type — not silently upgraded.

---

## 8. Scope discipline and the composition back to OP-A (task items 2 and 8)

Per the task's instruction to apply maximum skepticism to any claim of resolving OP-A even
partially: **attempt 16 makes no such claim, anywhere, and I read every load-bearing
paragraph specifically checking for one.** §0, §6.2, §7.1, and §7.3 all state explicitly and
consistently: no multiplicity is constructed; no `H.7` subsector (spectrally-heavy /
boundary-divisible) closes; the certificate frontier is `<1` universally, so the
norm-certificate program *cannot* reach any blow-up horizon (the opposite of a partial
resolution — the note proves a **negative**, calibrated result: this entire proof
*architecture* is now known to terminate short of the target, not that it succeeds). The one
place a careless reading could over-credit the note is §6.3's "numerically rank-one" /
prefactor-formula speculation — I checked this is explicitly labelled OPEN/NUMERICAL and
explicitly disclaimed as not load-bearing for any theorem ("no theorem in this note rests on
any numerical result"), which I independently confirm is an accurate self-assessment: none of
Y.1–Y.4/Y.5/Y.6's proofs depend on it.

Since attempt 16 does not claim to close any part of the kernel/multiplicity question, the
task's instruction to re-verify "the full chain of reasoning connecting the rate result back
to the actual kernel-triviality/multiplicity question" reduces to confirming the note
correctly *declines* to make that connection beyond what Theorem R.1/Proposition W.2′ already
established (twice-verified in rounds 9 and 14) — which it does. The operator
`Φ_fwd∘ℐ_char` and the fixed-point form `𝒯=Φ_fwd∘ℐ_char∘(W̃·)` are Proposition W.2′'s objects,
unchanged; attempt 16 computes a sharper property of one factor of that composition and
correctly propagates the consequence only as far as the certificate-frontier corollary, not
further.

---

## 9. Citation check

No new external literature is load-bearing (the note's own honest disclosure, §"Citations").
I ran one fresh WebSearch ("adjoint of linear BSDE solution operator forward SDE moment
closure variance ODE") as a check on checklist item 8(a) (whether the moment-closure device
of Theorems Y.1/Y.2 has prior art); results returned adjoint-sensitivity methods, deep-BSDE
numerics, and FBSDE well-posedness papers — nothing resembling the specific
adjoint-of-a-linear-BSDE-solution-map-is-an-explicit-forward-cascade-with-closed-moments
construction. Consistent with the note's own "no new external literature is load-bearing"
framing; does not change any conclusion.

---

## 10. Overall verdict

**CONFIRMED.** Theorem Y.1 (the dual forward cascade) is correct — hand-re-derived and
independently confirmed at machine precision by a from-scratch tree implementation using a
fresh seed, fresh random data (including data outside the parity sectors Lemma X.5
privileges), and two different families. Theorem Y.2 (the exact mean-channel moment closure)
is correct, with the specific load-bearing zero (`E[Y₁]≡E[Y₂]≡0`, unconditionally) checked and
confirmed to need no approximation. Lemma Y.3a/b and Proposition Y.3c are correct; the
sandwich constants and the `M²=λ²I` closed form were independently recomputed by hand and
numerically (via `scipy.linalg.expm`, unrelated to the note's own RK4/tree code) and match to
the precision carried. Theorem Y.3's lower bound and Theorem Y.4's matching upper bound were
both traced step by step against the cited primary sources; the `R_∞`-cancellation
underlying `c̄`-independence was independently re-derived via a closed form
(`a−θ−θr₀=−aθ²/k`) not stated in the note itself. The rate `Ξ*=|κ|+√(κ²+(aθ)²)` was
independently reproduced to 8–9 significant figures via a different integrator on a disjoint
grid, for both the reference and discriminating families, decisively excluding the
exact-`|κ|` conjecture in both cases. Corollaries Y.5/Y.6 follow correctly from the theorems
and are honestly scoped (the modulo-status of Y.6(ii) is preserved, not silently dropped).
The committed script reproduces bit-for-bit; the corrected `a15_composition.py` baseline it
depends on was independently re-run and also reproduces bit-for-bit, confirming the exact
numbers (`2.92`/`2.98`) that motivated this round's question. No `TODO`/`PLACEHOLDER`/
`FIXME`/`NotImplemented` found anywhere in the new note or code.

**What survives unchanged.** Theorem X.3 remains a correct (now known non-sharp) upper bound;
Theorem W.4's sharpness of `e^{∫G}` for the single characteristic map is untouched (a
different operator); Lemma X.5 and Theorem X.6 are used, not contradicted (their parity/
structure claims are consistent with — indeed are a discrete/continuum shadow of — Theorem
Y.1's own parity fact, Remark 2.2, which I confirm matches Lemma X.5's `E[ν₂]≡0`-on-odd fact
exactly under the correspondence `h=(0,K)`). **Nothing PROVEN in attempts 1–16 or their
verifications is refuted.**

**What is genuinely new and correctly established.** The dual forward cascade (Theorem Y.1)
is a real, previously-unused technique in this thread — turning a backward (implicit,
BSDE-type) estimation problem into a forward, exactly-solvable moment ODE by passing to the
adjoint. The exact-`|κ|` conjecture attempt 15 posed is **refuted**, with the true law
identified, proven in both directions, and independently reproduced. The norm-certificate
program that rounds 13–15 were sharpening (`0.081→0.150→0.375→0.600`) is now **exactly and
provably capped** at `2|κ|/Ξ* <1` for every admissible family — a genuine, terminal
calibration of that specific proof architecture, honestly reported as a negative result for
the architecture, not a step toward closing OP-A.

**Residual open items, unchanged by this round:** both of attempt 12 Theorem H.7's
subsectors (spectrally heavy / boundary-divisible); the equilibrium-realisation gap (attempt
8 §5.5); `(Q3)` (path-dependent families beyond `δ₀`); attempt 2 §4.4's borderline sliver; the
Markov-throughout blow-up families (outside Theorem R.1's scope); all of OP-B. **New
handover, correctly flagged as OPEN/NUMERICAL and not proven:** the rank-one-dominance
conjecture of §6.3 (`‖Φ∘ℐ‖ ~ ½θb√P₁₁`, i.e. whether the mean channel eventually captures the
*entire* norm, not just the rate); the true rate of `‖ℐ_char‖` alone (its adjoint has genuinely
random `h`, so the moment closure that makes `Φ_fwd∘ℐ_char`'s mean channel exact does not
apply to it in isolation); and the spectral (beyond-norm) analysis of `𝒯` as the only
remaining certificate-type route to the blow-up horizon, now that the norm route is proven
terminal. **OP-A remains open.**

---

## 11. Numerics/checks index (this pass)

| what | how | result |
|---|---|---|
| `a15_composition.py` (post-fix, current committed) | fresh re-run, foreground, `≈2m4s` | bit-for-bit identical; `r_comp(n=10)=2.9771` confirmed as attempt 16's actual starting baseline |
| `a16_dual_cascade.py` | fresh re-run, foreground, `≈2m43s` | bit-for-bit identical to committed `a16_dual_cascade_out.txt` |
| Theorem Y.1 | independent hand re-derivation from attempt 13's primary `(Λ,ν)` definitions | matches exactly, no gap |
| Theorem Y.1 | independent from-scratch small-tree implementation, fresh seed `20260819`, 2 families, 7 trials, data outside Lemma X.5's parity sectors | agrees to `10⁻¹⁴`–`10⁻¹⁵` relative error (machine precision) |
| Theorem Y.2 | independent hand re-derivation, specifically hunting for a dropped cross-term (task checklist item 2) | matches exactly; the two zero-mean facts (`E[Y₁]≡0`, `E[Y₂]≡0`) confirmed unconditional |
| Lemma Y.3b's sandwich constants | independent hand computation (new closed form `a−θ−θr₀=−aθ²/k` derived along the way) | matches script's printed values to the precision carried |
| Proposition Y.3c's `M²=λ²I` / propagator | independent numerical check via `scipy.linalg.expm`, 3 test cases unrelated to reference constants; reconstructed the `P`-vs-`(p,q)` coordinate Jacobian the note doesn't show | matches to `10⁻¹⁰`–`10⁻¹⁶`; propagator formulas and bounds confirmed |
| Theorem Y.3's `R_∞`-cancellation | independent algebraic re-derivation via the new closed form above | confirmed exact, for any finite `c̄` |
| Theorem Y.4, Steps 1–5 | traced against primary sources; Step 1's adjoint formula independently re-derived | no gap found |
| Exact rate `Ξ*`, both families | independent re-implementation: `scipy.integrate.solve_ivp` (RK45, adaptive) on a disjoint `t1`-grid, independent least-squares fit | reference `3.302776` vs predicted `3.302776` (diff `2.2e-8`); discriminating `5.605551` vs predicted (diff `1.7e-9`) |
| Corollaries Y.5/Y.6 | independent hand recomputation of all arithmetic; logic of the "conversely" clause checked | matches exactly; correctly scoped |
| Scope discipline (no OP-A/H.7 overclaim) | full read of §0/§6/§7 specifically hunting for overclaim | none found |
| Literature (checklist item 8a) | fresh WebSearch | nothing pre-empting; consistent with note's own disclosure |
| `TODO\|PLACEHOLDER\|FIXME\|NotImplemented` grep | note + `a16_dual_cascade.py` + re-checked `a15_composition.py` | clean, no matches |

Scratch/exploratory script for this pass:
`D:\Temp\claude\d--xauusd-system\9c564d34-654f-4a6b-bd23-31779955c95a\scratchpad\verify16_independent.py`
(verification-only, not committed to the repo per the harness's scratchpad convention — the
durable record is this report plus the reproducibility of the two committed scripts it
re-ran).
