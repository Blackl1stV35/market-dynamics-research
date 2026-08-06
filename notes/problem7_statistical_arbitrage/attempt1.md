# Problem 7 / OP1 — the break-even data-span theorem for OU statistical arbitrage

**Attempt 1.** 2026-08-06, branch `problem7-statarb`.
Target: `papers/statistical_arbitrage_survey.md` §4, OP1(a)–(d).
Scripts: `research/problem7_statarb/op1_*.py` (all results reproducible from the committed JSON).

> **Adversarially verified 2026-08-06.** Verdict and full evidence chain: the problem-7 row of
> `ROADMAP.md`. Independent rebuild: `research/problem7_statarb/verify_attempt1_part{A,B,C}.py`
> (imports nothing from `op1_*.py`). Summary: **nothing REFUTED**; Lemma 1, Theorems 1–4,
> Lemma 2, Corollaries 5–7 and the (d) refutation all CONFIRMED, part (c) confirmed as a sketch,
> (d′) PARTIAL as claimed. Two DOWNGRADES, both citation-characterisation, neither touching a
> theorem: the Amaral erratum in §11 and the Holý–Černý symmetry erratum in §4 below. Three
> internal nits recorded in the ROADMAP row (§6 lists *five* surviving explanations while §10.5
> says "four"; hypothesis (H1) should be stated with *truncated* moments, which is what the proof
> of Theorem 3 actually uses; the `2A−c>0` claim over 3.6M draws was verified analytically and by
> the verifier, but the committed T3 script records only `frac(R≤0)`).

**Verdict up front.** Parts (a), (b), (c) are **SOLVED**, with explicit constants, a matching
lower bound, and numerical confirmation to ~1% at every tested configuration. Part (d) is
**REFUTED as posed** and replaced by a corrected statement that is **PARTIAL** (structure
established, one constant measured rather than proved).

Along the way **three** of the survey's own expectations about the *shape* of the answer turned
out to be wrong, all three in the trader's favour. These corrections are the most interesting
content here:
1. the `O(1/T)` upward bias of `κ̂` contributes **nothing** at order `1/T` — the envelope theorem
   annihilates it (§5);
2. the binding estimation constraint is the long-run **mean**, not the reversion speed — the `ŝ`
   channel is at most 18.1% of the shortfall at every cost level (§5, Corollary 5), so the
   break-even span is ~18× shorter than the survey's `κT ≈ 200` heuristic suggests (§7);
3. searching a **larger** universe of candidate pairs helps, not hurts, until `N` is exponentially
   large in `κT` (§9).

---

## 0. Scorecard

| Claim | Status | Confidence |
|---|---|---|
| **Lemma 1** — exact cycle time for the *asymmetric* policy, `E[T](α,β) = √(2π)(G(α)−G(β))` | **PROVEN** (+ 3 independent numerical routes, two to 1e-16) | 0.99 |
| **Theorem 1** — `s`-sufficiency: the realised rate depends on `(κ̂,μ̂,σ̂)` only through `(ŝ,μ̂)`, `ŝ=σ̂/√(2κ̂)` | **PROVEN** (identity) | 0.99 |
| **Theorem 2** — the profit-rate Hessian at the optimum is `−(QΠ̃*/2)·I₂` in the two threshold levels: exactly **isotropic** | **PROVEN** (sympy + numerics) | 0.98 |
| **Theorem 3 (a)** — `R = Π̃*[1 − 𝒜(c,κΔ)/(κT)] + O(T⁻²)` with `𝒜` explicit; the `κ̂`-bias term is **absent at first order** (envelope) | **PROVEN** modulo standard estimator second-order asymptotics (H1); MC-confirmed | 0.92 |
| **Theorem 4** — self-protection: the plug-in policy's realised rate is **strictly positive for every training span**, so the `h=0` break-even span is 0 | **PROVEN** (one line) | 0.99 |
| **(b)** break-even span `κT*(δ) = 𝒜(c)/δ`, `𝒜 → 1` (c→0), `𝒜 = c²/4 + 2 + O(c⁻²)` (c→∞); exact version tabulated | **PROVEN** given Thm 3 | 0.92 |
| **Corollary 5** — the `ŝ` channel is ≤ **18.1%** of `𝒜` at *every* cost; the binding constraint is `μ̂`, not `κ̂` | **PROVEN** (`sup_c Ψ' = 0.94157`) | 0.95 |
| **(c)** matching local-asymptotic-minimax lower bound with the **same constant** ⟹ the plug-in MLE is first-order minimax | **PROVEN** at the stated regularity level | 0.85 |
| **(d)** as posed (expected out-of-sample profit turns negative beyond `N*`) | **REFUTED** for a pure-OU pool (Thm 4); **restated** with nulls | 0.9 / 0.6 |
| **(d′)** with a non-mean-reverting (null) component: `N*` exists, `ln N* = Θ(κT)`; null tail rate `λ ≈ 0.239` measured | **PARTIAL** | 0.6 |

---

## 1. Set-up and notation

True spread `dX_s = κ(μ − X_s)ds + σ dW_s`, `κ,σ > 0`. Write

```
s := σ/√(2κ)      (stationary standard deviation of X)
Y_t := (X_s − μ)/s ,  t = κs      ⟹  dY = −Y dt + √2 dB,  Y_∞ ~ N(0,1)
c  := c̃/s        (round-trip cost of one leg, in stationary standard deviations)
```

(the standardisation is Holý–Černý (2022) eqs (8)–(9), read verbatim — see §11.)

Throughout,
```
G(a) := ∫₀^a e^{u²/2} du = √2 e^{a²/2} F(a/√2)          (F = Dawson)
D(a) := G(a) e^{−a²/2} = √2 F(a/√2)                      (D(a) = 1/a + 1/a³ + O(a⁻⁵))
```

A **double-threshold policy** `(α,β)`, `α > β`, is: go short when `Y` hits `α`, reverse to long
when it hits `β`, reverse again at `α`, forever. Over one full cycle `α → β → α` the deterministic
profit is `π = 2[(α−β) − c]`. Write `A = (α−β)/2` (half-width) and `m = (α+β)/2` (centre).

The oracle (Bertram) optimum is `m = 0`, `A = a*(c)` = the unique root of `c = 2a − 2D(a)`; the
oracle rate is `Π*(c) = √(2/π) e^{−a*(c)²/2}` in standardised units and
`Π̃*(c̃) = κ s Π*(c) = σ√(κ/π) e^{−a*²/2}` per unit calendar time in price units. Note the useful
exact identity, immediate from the first-order condition,

```
D* := D(a*(c)) = a*(c) − c/2 > 0 .                                       (1)
```

**The plug-in trader.** From `X` on `[−T,0]` sampled at spacing `Δ` (`n = T/Δ`) form
`(κ̂, μ̂, σ̂)`, then trade the *frozen* policy with price levels
`μ̂ ± √(σ̂²/2κ̂)·a*(ĉ)`, `ĉ = √(2κ̂/σ̂²) c̃`. Let `R(T,Δ,c̃;κ,σ)` be the expectation over the
training sample of the resulting **true** long-run rate.

---

## 2. Lemma 1 (exact cycle time for an arbitrary double-threshold policy)

> **Lemma 1.** For `dY = −Y dt + √2 dB` and any `α > β`,
> ```
> E[T](α,β) := E_α[T_β] + E_β[T_α] = √(2π) · ( G(α) − G(β) ) .
> ```

*Proof.* The scale density is `s'(y) = e^{y²/2}` and the speed density `m(y) = e^{−y²/2}`; both
`±∞` are natural (inaccessible). For a regular one-dimensional diffusion with the far boundary
natural, the standard first-passage formula (Itô–McKean; Borodin–Salminen) gives, for `y > β`,

```
E_y[T_β] = ∫_β^y s'(z) · (∫_z^∞ m(v) dv) dz .
```

(Equivalently: `u(y)=E_y[T_β]` solves `u'' − y u' = −1`, `u(β)=0`; the integrating factor
`e^{−y²/2}` gives `u'(y) = e^{y²/2}∫_y^∞ e^{−v²/2}dv`, the unique solution that does not grow
like `e^{y²/2}`, i.e. the minimal non-negative one.) By the reflection `Y → −Y`, which preserves
the law,

```
E_β[T_α] = ∫_{−α}^{−β} e^{u²/2} ∫_u^∞ e^{−v²/2} dv du = ∫_β^α e^{w²/2} ∫_{−w}^∞ e^{−v²/2} dv dw .
```

Adding, and using `∫_u^∞ e^{−v²/2}dv + ∫_{−u}^∞ e^{−v²/2}dv = ∫_{−∞}^{∞} e^{−v²/2}dv = √(2π)`
(the second integral equals `∫_{−∞}^{u}` by symmetry),

```
E[T](α,β) = √(2π) ∫_β^α e^{u²/2} du = √(2π)(G(α)−G(β)) .  ∎
```

**Why this matters.** The two one-sided passage times are individually messy (each involves an
incomplete Gaussian integral inside the outer integral); their *sum* telescopes to a single
elementary integral. This is what makes the whole plug-in problem tractable, because a
mis-estimated `μ` produces an *asymmetric* policy and Bertram's published series is only ever
used at `β = −α`. Setting `β = −α` recovers the survey's identity (A),
`E[T] = 4√π e^{a²/2}F(a/√2)`.

**Not new in series form.** Bertram (2010) Thm 1, as restated verbatim in Holý–Černý,
gives `E[T] = Σ_k Γ(k−½)[(√2α)^{2k−1} − (√2β)^{2k−1}]/(2k−1)!` for general `(α,β)`. Since that
series is odd and separates in `α,β`, it *is* `√(2π)(G(α)−G(β))`. Lemma 1 is therefore the
closed form of a published series, obtained here independently and, importantly, *proved* rather
than pattern-matched. **VERIFIED-HERE** three ways
(`op1_check_lemma1.py`, `op1_check_lemma1_mc.py`):

* vs Bertram's series, 10 asymmetric pairs: relative error ≤ **7.8e-16**;
* vs an independent two-sided scale/speed quadrature: ≤ **6.0e-13**;
* vs **direct Monte-Carlo of the traded OU** (exact transition, grid-monitored barriers,
  20 000 paths, three `(α,β)` pairs incl. two asymmetric): raw error falls from `6.1–9.2%` to
  `1.3–2.9%` as `dt` shrinks `4e-3 → 2.5e-4` — the classical `O(√dt)` discrete-monitoring bias —
  and is `≤ 1.6%` at every `dt` once the Broadie–Glasserman–Kou continuity correction
  (`β = −ζ(½)/√(2π) = 0.5826`, barriers widened by `β√2·√dt`) is applied. The MC never touches
  any of the analytics.

**Consequence.** The realised long-run rate of *any* frozen double-threshold policy under the
true dynamics is, exactly,

```
Φ(A,m;c) = 2(2A − c) / ( √(2π) [ G(m+A) − G(m−A) ] ) ,      Π̃ = κ s Φ .        (2)
```
Note `0 < Φ ≤ Π*(c)` whenever `2A > c`, and `Φ → 0` as `A → ∞` or `|m| → ∞`: **the loss
functional is bounded**, which is what makes the expansion in §5 easy to control.

---

## 3. Theorem 1 — `s`-sufficiency

> **Theorem 1.** `ĉ = c/ρ` where `ρ := ŝ/s`, `ŝ := σ̂/√(2κ̂)`. Consequently, in true standardised
> coordinates the plug-in policy is
> ```
> A = Ψ(ρ) := ρ · a*(c/ρ) ,        m = (μ̂ − μ)/s ,
> ```
> and the realised rate `κ s Φ(Ψ(ρ), m; c)` depends on the estimates **only through `(ŝ, μ̂)`**.

*Proof.* `ĉ = √(2κ̂/σ̂²)c̃ = c̃/ŝ`, and the half-width in price units is `ŝ a*(c̃/ŝ)`; divide by
`s`. ∎

Trivial to prove, but it reorganises the whole problem, and it is *not* stated in the literature
(Holý–Černý's §5.1 writes exactly the two ingredients — `ã = √(σ²/2τ)a + μ` and
`c̃ = √(σ²/2τ)c` — and then says "All three parameters therefore affect the entry and exit
levels", without noticing that `(τ,σ)` enter only through `σ/√(2τ)`; their §5.2 then studies
mis-specification of `τ` and of `σ²` as two *separate* experiments).

**Corollary 1.1 (a one-parameter family of harmless errors).** The realised rate is invariant
under `(κ̂,σ̂) → (λ²κ̂, λσ̂)` for any `λ>0`. Getting the half-life badly wrong costs nothing
provided the implied stationary standard deviation is right.

**Corollary 1.2.** The survey's §1.1.5 diagnosis — "`κ` is estimable only at rate `T^{−1/2}` in
calendar span, so you need `κT ≈ 200` for ±10%" — is correct about `κ`, but `κ` per se is not
what the policy needs. What it needs is `s`, and (§5) it needs it only to second order.
**VERIFIED-HERE**: `op1_expansion_mc.py` T1, max discrepancy between the policy computed from
`(κ̂,μ̂,σ̂)` and from `(ŝ,μ̂)` over 200 draws = **6.7e-16**.

---

## 4. Theorem 2 — the profit-rate surface is locally isotropic

> **Theorem 2.** At the oracle optimum `(α,β) = (a*, −a*)`,
> ```
> ∇²_{(α,β)} Φ = −(Q(c) Π*(c) / 2) · I₂ ,      Q(c) := a*/D* = 2a*/(2a* − c) > 0,
> ```
> equivalently, in half-width/centre coordinates,
> ```
> Φ_AA = Φ_mm = −Q(c) Π*(c) ,   Φ_Am = 0 .
> ```
> In price units the Hessian in the two threshold *levels* is `−(QΠ̃*/(2s²))·I₂`.

*Proof.* Write `Φ = K n/d` with `K = 2/√(2π)`, `n = α−β−c`, `d = G(α)−G(β)`. Then
`Φ_α = K(d − n G'(α))/d²`, `Φ_β = K(−d + n G'(β))/d²`. Both vanish iff
`G'(α) = G'(β)` and `d = nG'(α)`, i.e. `β = −α` and `2G(a) = (2a−c)e^{a²/2}`, which is the
first-order condition `c = 2a − 2D(a)`. (In particular the optimum over *all* `(α,β)` is
automatically symmetric — an analytic proof of a fact Holý–Černý state without proof.)
[**VERIFIER'S ERRATUM 2026-08-06:** the original text here attributed the symmetry to Holý–Černý's
contour plots, quoting their §4.3. Read verbatim, they state `b* = −a*` for the *unconstrained*
problem (4) as already known — "The optimal solution (a\*, b\*) is known to satisfy the property
b\* = −a\*", their §3 — and the contour-plot sentence belongs to the *risk-constrained* problem
(6): "The shape of contour lines from Figure 5 suggests that **even in case (6)**, the symmetry
condition is satisfied." The ellipsis in the original quotation hid "even in case (6)". The proof
above is correct and is still worth having, but it is not filling the gap originally described.] At a critical point the second derivatives simplify to
```
Φ_αα = −K n G''(α)/d² ,   Φ_ββ = −K n·(−G''(β))/d² ,   Φ_αβ = K(n_α d_β − n_β d_α)/d² ,
```
and with `G''(y) = y e^{y²/2}`, `β = −α = −a`, `d = 2G(a)`, `n = 2a−c = 2D*`:
`Φ_αβ = K(e^{β²/2} − e^{α²/2})·(−1)/d² = 0`, and
```
Φ_αα = Φ_ββ = −K·2D*·a e^{a²/2}/(4G²) = −(a/D*)·(2e^{−a²/2}/√(2π))/2 = −Q Π*/2 ,
```
using `G = D* e^{a²/2}` and `Π* = 2e^{−a²/2}/√(2π)`. The `(A,m)` form follows because
`(α,β) ↦ (A,m)` is `√2` times an orthogonal map, so the Hessian is multiplied by `2`. ∎

**VERIFIED-HERE** (`op1_check_curvature.py`): sympy reproduces `∇²_{(α,β)}Φ + (QΠ*/2)I₂ = 0`
**identically** (after identifying `G(a) = √(π/2)erfi(a/√2)`, which sympy does not do on its own);
numerically `Φ_AA`, `Φ_mm` match `−QΠ*` to `≤ 9.3e-8` (finite-difference limited) and
`Φ_Am = 0` to machine zero, at `c ∈ {0.01,…,8}`.

**Reading.** The loss surface is a *round* paraboloid in the two price levels. A one-tick error
in the entry level costs exactly what a one-tick error in the exit level costs, and a `ε`-error in
the half-width costs exactly what an `ε`-error in the centre costs — always, at every cost level.
`Q(c) = 2a*/(2a*−c)` is the single curvature number: `Q(0)=1`, `Q ~ c²/4` for large `c`, i.e. the
surface gets sharply peakier as costs rise.

---

## 5. Theorem 3 — the `1/T` expansion  [OP1(a)]

Let `u := ρ − 1 = ŝ/s − 1` and `m := (μ̂−μ)/s`.

**(H1) Estimator second-order asymptotics.** `E[u] = O(1/T)`, `E[u²] = v + O(T⁻²)`,
`E[m] = 0`, `E[m²] = w + O(T⁻²)`, `E[um] = 0`, `E[u³], E[um²], E[u²m²], E[u⁴], E[m⁴] = O(T⁻²)`,
and `(u,m)` has sub-exponential tails uniformly in `T`.

**(H2) Reflection symmetry.** `(u,m) =_d (u,−m)`. (True for the exact Gaussian MLE and for
(sample sd, sample mean): the model is invariant under `X − μ ↦ −(X − μ)`.)

**Lemma 2 (the variances, exactly).** For the stationary Gaussian AR(1) obtained by exact
discretisation, with `ρ_Δ = e^{−κΔ}`, `n = T/Δ`:
```
v  = Var(log ŝ) = (Δ/(2T))·coth(κΔ)        = φ_s(κΔ)/(2κT),    φ_s(x) := x coth x
w  = Var(μ̂)/s² = (Δ/T)·coth(κΔ/2)          = 2φ_μ(κΔ)/(κT),    φ_μ(x) := (x/2)coth(x/2)
```
with `φ_s(0)=φ_μ(0)=1` (continuous record). (`Var(ŝ/s) = Var(log ŝ) + O(T⁻²)`, so the same `v`
serves for `E[u²]`.) *Proof.* Reparametrise the AR(1) by
`(μ, ρ_Δ, v²_inn)`; the Gaussian information is block diagonal with
`Var(ρ̂) = (1−ρ²)/n`, `Var(v̂²_inn) = 2v⁴/n`, asymptotically independent, and `μ̂` orthogonal to
both. `s² = v²_inn/(1−ρ²)` gives
`Var(log ŝ²) = 4ρ²/((1−ρ²)n) + 2/n = (2/n)(1+ρ²)/(1−ρ²)`, and `(1+e^{−2x})/(1−e^{−2x}) = coth x`.
For `μ̂` (the sample mean, first-order efficient for the mean of a stationary AR),
`Var = (s²/n)(1+ρ)/(1−ρ) = (s²Δ/T)coth(κΔ/2)`. ∎
Incidentally, the *sample* variance has exactly the same first-order variance as the MLE at every
`Δ`, so the theorem is insensitive to which of the two the trader uses.

**VERIFIED-HERE** (`op1_estimator_moments.py`, 60 000 reps/cell, `κ=σ=1`):

| `T` | `Δ` | `Var(ln ŝ_MLE)` | `Var(ln ŝ_samp)` | pred | `Var(μ̂)/s²` | pred |
|---|---|---|---|---|---|---|
| 100 | 1.0 | 0.006683 | 0.006599 | 0.006565 | 0.021183 | 0.021640 |
| 100 | 0.25 | 0.005088 | 0.005053 | 0.005104 | 0.020165 | 0.020104 |
| 400 | 0.25 | 0.001273 | 0.001271 | 0.001276 | 0.005014 | 0.005026 |
| 400 | 0.0625 | 0.001252 | 0.001250 | 0.001252 | 0.005007 | 0.005002 |

(agreement 0.1–2%, and the two estimators agree with each other to <1%.)

> **Theorem 3.** Under (H1)–(H2), for fixed `c > 0`,
> ```
> R(T,Δ,c̃) = Π̃*(c̃) · [ 1 − 𝒜(c, κΔ)/(κT) ] + O(T⁻²) ,
>
>      𝒜(c, x) = Q(c) · [ ¼ Ψ′(c)² φ_s(x) + φ_μ(x) ] ,
>      Q(c)  = 2a*/(2a* − c) ,
>      Ψ′(c) = a* − c·a*′(c) = a* − c/(a*(2a* − c))  ,
> ```
> and the `O(1/T)` **bias** of `κ̂` (equivalently of `ŝ`) contributes **nothing at order `1/T`**.

*Proof.* By Theorem 1, `R = κs·E[F(u,m)]` with `F(u,m) := Φ(Ψ(1+u), m; c)`, and `0 < F ≤ Π*` by
Lemma 1's corollary, so `E[F]` is well defined and bounded.

*(i) The envelope kills the bias.* `∂_u F(0,0) = Φ_A(a*,0;c)·Ψ′(1) = 0`, because `a*` maximises
`A ↦ Φ(A,0;c)` (Theorem 2's first-order condition). Also `∂_m F(0,0) = Φ_m(a*,0;c) = 0`, since
`Φ(A,·;c)` is even in `m` (`G` is odd, so `G(m+A)−G(m−A)` is even in `m`). Hence **both**
first-order terms vanish, whatever the bias of the estimator.

*(ii) Second order.* `∂²_{uu}F(0,0) = Φ_AA·Ψ′(1)²` (the `Φ_A Ψ″` term drops), `∂²_{mm}F(0,0) =
Φ_mm`, `∂²_{um}F(0,0) = Φ_Am Ψ′ = 0`. By Theorem 2 `Φ_AA = Φ_mm = −QΠ*`. Therefore
```
E[F] = Π* − ½QΠ*[ Ψ′(1)² E(u²) + E(m²) ] + (remainder).
```
Substituting Lemma 2 and `κs·Π* = Π̃*` gives the stated form. `Ψ′(1) = a*(c) − c a*′(c)` follows
from `Ψ(ρ) = ρ a*(c/ρ)`; and differentiating `c = 2a − 2D(a)` with `D′ = 1 − aD` gives
`dc/da = 2aD(a)`, so `a*′(c) = 1/(2a*D*) = 1/(a*(2a*−c))` by (1).

*(iii) Remainder.* On `E_ε := {|u| ≤ ε, |m| ≤ ε}` with `ε` fixed small, `F` is `C⁴` with bounded
derivatives; Taylor to third order with a fourth-order Lagrange remainder gives
```
E[F 1_{E_ε}] = (2nd-order expression) + (1/6)E[F_uuu u³ + 3F_uum u²m + 3F_umm um² + F_mmm m³]
               + O(E u⁴ + E m⁴) .
```
The two terms **odd in `m`** (`E[u²m]`, `E[m³]`) vanish identically by (H2); `E[u³] = O(T⁻²)` (the
third cumulant of a quadratic form in a stationary Gaussian is `O(T)` before the `(2Ts²)³`
normalisation); `E[u⁴] = 3v² + O(T⁻³)` and `E[m⁴] = 3w²` are `O(T⁻²)`. The one remaining term,
`E[u m²]`, could *a priori* be `O(T^{−3/2})`; it is not. With `Z = X−μ`, `m = ∫Z/(Ts)`, and
`u ≃ (∫Z² − Ts²)/(2Ts²)`, Wick's formula for centred Gaussians gives
`E[(∫Z²)(∫Z)²] − E[∫Z²]E[(∫Z)²] = 2∫₀^T (∫₀^T γ(t−r)dr)² dt ≈ 2T(2s²/κ)²`, so
`E[u m²] ≈ 4/(κ²T²)`. Off `E_ε`, `0 < F ≤ Π*` and `P(E_ε^c)` is exponentially small by (H1), so
that contribution is `o(T⁻²)`. ∎

### Verification of Theorem 3

`op1_expansion_mc.py`, **120 000 replications per cell**. Each replication simulates a genuine OU
training path, fits it, forms the plug-in policy, and then evaluates the policy's true long-run
rate *exactly* via (2) — so the trading side contributes zero Monte-Carlo error. `𝒜_emp :=
(1 − R/Π̃*)·κT`.

| `c` | `Δ` | `κT` | `R/Π̃*` (±se) | predicted | `𝒜` | `𝒜_emp` | ratio |
|---|---|---|---|---|---|---|---|
|0.3|0.25|25|0.953395 ±0.000165|0.947236|1.3191|1.1651|0.883|
|0.3|0.25|100|0.987206 ±0.000048|0.986809|1.3191|1.2794|0.970|
|0.3|0.25|400|0.996727 ±0.000013|0.996702|1.3191|1.3092|**0.993**|
|1.0|0.25|400|0.995329 ±0.000017|0.995254|1.8983|1.8684|**0.984**|
|1.0|1.00|400|0.994799 ±0.000018|0.994768|2.0928|2.0803|**0.994**|
|3.0|0.25|400|0.989595 ±0.000035|0.989340|4.2639|4.1621|**0.976**|
|3.0|1.00|400|0.988352 ±0.000038|0.988115|4.7540|4.6592|**0.980**|

`𝒜_emp − 𝒜` halves as `T` doubles, confirming the `O(T⁻²)` remainder. Richardson extrapolation
`2𝒜_emp(2T) − 𝒜_emp(T)` (which annihilates the `1/T` tail) gives, for `c=0.3, Δ=0.25`:
**1.3363, 1.3080, 1.3281, 1.3146** against `𝒜 = 1.3191` — all within `1.7σ`. The `Δ`-dependence
(`φ_s`, `φ_μ`) is reproduced across a 4× change in sampling spacing at every `c`.

### Corollary 5 — which parameter actually binds

`𝒜 = Q·[¼Ψ′² φ_s + φ_μ]` splits into an `ŝ` channel and a `μ̂` channel. Numerically
(`op1_tables.py`),

```
sup_c Ψ′(c) = 0.941569  attained at c = 3.0385
```

> **Corollary 5.** For every `c > 0`, `1 ≤ 𝒜(c)/Q(c) ≤ 1 + 0.9416²/4 = 1.2216`. Hence the
> `ŝ` channel contributes **at most 18.1%** of the first-order shortfall, and the `μ̂` channel at
> least 81.9% — at *every* cost level. For realistic costs (`c ≲ 0.3`) the `ŝ` channel is about
> **6%** (`c=0.3`: `¼Ψ′² = 0.0648`, share `6.1%`). (Stated for the continuous record; coarse
> sampling raises the `ŝ` share slightly, to `21.2%` at `κΔ = 1`, since `φ_s > φ_μ`.)

Two effects compound: `Var(μ̂)/s² = 4·Var(ln ŝ)` exactly (in the continuous-record limit), and the
sensitivity of the rate to `ŝ` is damped by `Ψ′(c)² ≤ 0.887` while the sensitivity to `μ̂` is
undamped. **This inverts the survey's diagnosis** (§1.1.5, "the binding constraint is that `κ` is
estimable only at rate `T^{−1/2}`"): the reversion speed is indeed hard to estimate, but the
policy barely cares. The long-run **mean** is what the policy cares about, and it is estimable at
the same `T^{−1/2}`-in-span rate — that is the real constraint. (Consistent with, but much
sharper than, Holý–Černý's Fig. 8 observation that mis-specifying `μ` moves the realised frontier
while the *believed* frontier is unchanged.)

---

## 6. Theorem 4 — self-protection (and why (b) and (d) need restating)

> **Theorem 4.** For every realisation of `(κ̂, μ̂, σ̂)` with `κ̂, σ̂ > 0`,
> ```
> 2A − c = 2ρ · D(a*(ĉ)) > 0 ,
> ```
> so the realised long-run rate is **strictly positive**. Consequently `R(T,Δ,c̃) > 0` for every
> `T > 0`, however short, and the break-even span at hurdle `h = 0` is `T* = 0`.

*Proof.* `2A − c = 2ρa*(ĉ) − ρĉ = ρ(2a*(ĉ) − ĉ) = 2ρ D(a*(ĉ))` by (1), and `D > 0` on `(0,∞)`. ∎

Equivalently: the plug-in half-width in **price** units satisfies `H = ŝ a*(c̃/ŝ) > c̃/2` always,
with `H ↓ c̃/2` as `ŝ ↓ 0`. The policy is self-protecting: however badly the spread's scale is
mis-estimated, the band never closes inside the round-trip cost. The mechanism is that the trader
knows their own cost `c̃` exactly, and the Bertram map always leaves the margin `D(a*)` above
`ĉ/2` *in the trader's own units*, which scales linearly back to true units.

**Remark 4.1 (the one hypothesis that is load-bearing).** Theorem 4 uses `ĉ = c̃/ŝ` with the
*true* `c̃` — i.e. the trader knows their own trading cost exactly, which is the realistic case
(costs are contractual, not estimated from the spread). If instead the trader plans with
`c̃_b < c̃_true`, the margin becomes `2A − c_true = ρ(2a*(c̃_b/ŝ) − c̃_true/ŝ)`, which is negative
whenever `c̃_true > 2H = 2ŝ a*(c̃_b/ŝ)`. So **under-estimating one's own cost is a genuinely
different and genuinely fatal failure mode**, qualitatively unlike mis-estimating `(κ,μ,σ)`: the
latter can only shrink the edge, the former can reverse its sign. This is worth separating in any
post-mortem of a failed strategy.

**VERIFIED-HERE.** Over 3.6M replications spanning `κT ∈ [2,400]`, `2A − c > 0` in **every**
draw. At absurdly short spans (`κT = 2`) float64 underflows `Φ` to 0 in ~3% of draws; each such
draw was re-evaluated in 60-digit arithmetic and found strictly positive, with
`log₁₀ Φ` as low as `−3.9·10⁵`. So the theorem is not vacuous but it *is* toothless in the far
tail: "positive" can mean `10^{−400000}`.

### Corollary 6 (attribution) — sharpening the survey's central finding

The survey established: in a correctly specified OU model with **known** parameters, no finite
transaction cost kills the edge (`Π*(c) = √(2/π)e^{−a*²/2} > 0` for all `c`). Theorem 4 extends
this to the **plug-in** trader with an arbitrarily short training sample. Therefore a claim of
the form *"the measured edge did not survive realistic costs"* cannot be explained by

* costs alone (survey), **nor**
* costs plus finite-sample estimation error on a correctly specified single OU spread (here).

It must come from one of: **(i)** model mis-specification — the spread is not a stationary OU,
which in the pairs setting is dominated by cointegration-vector error (Holý–Černý §5.3, still
open); **(ii)** selection over a pool containing non-mean-reverting candidates (§9); **(iii)** a
finite trading horizon; **(iv)** a hurdle rate; **(v)** *under-estimating one's own cost*
(Remark 4.1) — the only one of the five that can flip the sign rather than merely shrink the edge.
This is a strictly sharper attribution than the survey's §3.4, and it eliminates the second of the
survey's own four candidate explanations while adding one it did not list.

---

## 7. Part (b) — the break-even data span

> **Corollary 7.** Fix a *relative* tolerance `δ ∈ (0,1)` and require `R ≥ (1−δ)Π̃*`. Then
> ```
> κ T*(δ) = 𝒜(c, κΔ)/δ · (1 + O(δ)) .
> ```
> Asymptotics of `𝒜` (continuous record):
> ```
> 𝒜(c) = 1 + (4/9)a*(c)² + O(a*⁴) = 1 + (4/9)(3c/2)^{2/3} + …          (c → 0)
> 𝒜(c) = a*(c)² − a*(c)^{−2} + …   = c²/4 + 2 + O(c⁻²)                  (c → ∞)
> ```
> In calendar time, for `c ≳ 5`,
> ```
> T*(δ) ≈ (1/δ) [ 2/κ + c̃²/(2σ²) ]  =  (1/δ) [ 2·(mean-reversion time) + ½·(cost-crossing time) ],
> ```
> where `τ_c := c̃²/σ²` is the time the *unconstrained* diffusion needs to travel one round-trip
> cost. Note the cost term is **`κ`-free**.

This confirms the survey's conjecture `κT* ≳ c²` and pins the constant: `κT* = c²/(4δ)` to leading
order, i.e. the required span *in e-folding times* is quadratic in the cost measured in stationary
standard deviations. **VERIFIED-HERE** (`op1_tables.py` X1): `𝒜(20) = 102.0001` vs `2+c²/4 = 102`;
`𝒜(50) = 627.0000` vs `627`; `𝒜(0.01) = 1.02750` vs `1 + (4/9)a*² = 1.02734`.

**Exact (non-asymptotic) break-even.** The `1/T` expansion over-states `T*` once `δ` is not small.
Inverting the Gaussian-limit `R` directly (`op1_core.break_even_kappaT`, 64×64 Gauss–Hermite over
the limit law of `(log ŝ, m)`):

| `c` | `δ` | `κT*` asymptotic | `κT*` exact | ratio |
|---|---|---|---|---|
|0.3|0.02|65.6|63.8|0.974|
|0.3|0.10|13.1|11.4|0.870|
|0.3|0.25|5.2|3.6|0.685|
|1.0|0.10|18.9|16.6|0.878|
|3.0|0.10|42.3|36.7|0.867|
|8.0|0.10|180.1|145.7|0.809|

so `𝒜/δ` is a **conservative** (upper) estimate, exact to 3% at `δ = 2%` and 13–20% high at
`δ = 10%`. (The Gaussian-limit `R` is itself only accurate for `κT ≳ 10`: at `κT = 8` it reads
0.864 against a direct MC value of 0.881, and at `κT = 2` it is badly off, 0.635 vs 0.711.)

### The practical punchline, and a second correction to the survey

Worked calibrations (`op1_tables.py` X4), `δ = 10%`, spread quoted in log units:

| half-life | `σ`/day | `c̃` (round trip) | `s` | `c` | `𝒜(c)` | `T*` |
|---|---|---|---|---|---|---|
| 5 d | 1.0% | 5 bp | 1.90% | 0.026 | 1.053 | **76 trading days** |
| 5 d | 1.0% | 20 bp | 1.90% | 0.105 | 1.141 | **82 days** |
| 5 d | 1.0% | 50 bp | 1.90% | 0.263 | 1.281 | **92 days** |
| 21 d | 1.0% | 20 bp | 3.89% | 0.051 | 1.085 | **329 days (1.3 yr)** |
| 1 d | 1.0% | 20 bp | 0.85% | 0.235 | 1.258 | **18 days** |

Compare the survey's §1.1.5: *"To know the mean-reversion speed to ±10% you need `κT ≈ 200` …
A 5-day-half-life spread needs ≈ 5.7 years."* That is true of `κ̂` and **irrelevant** to
profitability. To be within 10% of the oracle *profit rate*, `κT ≈ 11` suffices — about **18×
less data** — because (Theorem 1) `κ` is not what the policy needs, and (Theorem 3) what it does
need enters only quadratically. At `κT = 11` the stationary sd is estimated to only ±21%, and the
resulting rate loss is 10%.

At realistic costs, `𝒜(c) ≈ 1`, so the whole thing collapses to a slogan:

> **`κ T* ≈ 1/δ`.** To capture `1 − δ` of the oracle rate you need roughly `1/δ` e-folding times
> (`1.44/δ` half-lives) of training data — and at least 80% of that requirement is there to
> locate the spread's **mean**, not its speed.

---

## 8. Part (c) — matching minimax lower bound

Let a *policy* be any pair of price levels `(p₊, p₋)` measurable with respect to the training
path (this is the right class: by Theorem 2's first-order condition the oracle optimum over all
`(α,β)` is the symmetric double threshold, and for an ergodic criterion with proportional costs
threshold policies are optimal among all admissible strategies). Reparametrise as
`H = (p₊−p₋)/2`, `C = (p₊+p₋)/2`. By Theorem 2, the regret is, locally,

```
L(H,C;κ,μ,σ) := Π̃* − Π̃(H,C) = (Q Π̃*/(2s²))·[ (H − q(s))² + (C − μ)² ] + O(‖·‖³),
                q(s) := s·a*(c̃/s) ,   q′(s) = a*(c) − c a*′(c) = Ψ′(c) .
```

This is a bounded, bowl-shaped, locally quadratic loss for estimating the two-dimensional
functional `(q(s), μ)` from an OU record.

**Information.** Continuous record, `σ` known (recoverable exactly from the quadratic variation):
the score for `μ` is `(κ/σ)W_T`, giving `I(μ) = κ²T/σ² = κT/(2s²)`; the score for `κ` has
`I(κ) = T/(2κ)`, and `s = σ(2κ)^{−1/2}` gives `I(s) = I(κ)(dκ/ds)² = 2κT/s²`. The information
matrix is **diagonal**: the cross term vanishes by the same reflection symmetry (H2) that made
`E[um] = 0`.

> **Theorem 8 (LAM lower bound).** For any sequence of policies and any `(κ,μ,σ)`,
> ```
> lim inf_T  sup_{|θ−θ₀| ≤ b/√T}  (κT/Π̃*) · E_θ L  ≥  Q(c)·[ ¼Ψ′(c)² + 1 ]  =  𝒜(c)
> ```
> as `b → ∞`. The plug-in MLE attains it (Theorem 3). Hence **the plug-in Bertram policy is
> first-order local-asymptotic-minimax optimal**, and `𝒜(c)` is the minimax constant.

*Proof sketch.* The OU family is LAN with the information above (classical). The loss is bounded
and bowl-shaped in `(H,C)`, so Hájek–Le Cam's local asymptotic minimax theorem applies coordinate
by coordinate after the (orthogonal) diagonalisation; equivalently, apply the van Trees inequality
with a smooth prior supported on the local neighbourhood, which gives Bayes risk
`≥ q′(s)²/I(s) + 1/I(μ) + o(1/T)` for the bracketed quadratic. Substituting,
```
(QΠ̃*/(2s²))·[ Ψ′²·s²/(2κT) + 2s²/(κT) ] = Π̃*·Q[¼Ψ′² + 1]/(κT) = Π̃*·𝒜/(κT).  ∎
```

**Consequences.**
* No Bayesian, robust, or shrinkage rule improves the leading constant. In particular, "shrink
  `κ̂` down to correct its upward bias" cannot help at order `1/T`: by the envelope identity the
  bias was never costing anything at that order.
* The functional is 2-dimensional, so there is no Stein phenomenon to exploit either.
* The one thing that *does* beat the constant is a different **experiment**, not a different
  estimator: `φ_s(x) = x coth x ≥ 1` and `φ_μ(x) = (x/2)coth(x/2) ≥ 1`, with equality only in the
  continuous-record limit, so sampling faster helps — but only by removing that factor. At
  `κΔ = 1` (one observation per e-folding time) the penalty is `𝒜 = 2.093` against `1.885` for a
  continuous record at `c = 1`: **11%**, and refining `Δ` further buys nothing beyond that. Span
  is not substitutable by frequency, exactly as the survey said — and this is now the quantitative
  version of that statement.

**Honest scope.** (i) The bound is over policies frozen at time 0; a trader who re-estimates on a
rolling window is outside this class and should do strictly better (open, §10). (ii) The
restriction to threshold policies is where I lean on the ergodic-control literature rather than
proving it. (iii) The constant is first-order only.

---

## 9. Part (d) — selection. **The survey's conjecture is false as posed.**

> OP1(d) asked: "Prove that there is a critical `N*(T, c̃, ν)` beyond which the expected
> out-of-sample profit rate of the selected basket is **negative** — i.e. that searching more
> pairs, at fixed data span, eventually makes you strictly worse off."

**Refutation for the model as stated.** If every candidate is a genuine OU process with
`κᵢ > 0`, Theorem 4 says the realised long-run rate of *each* traded spread is strictly positive,
**for every realisation of the training data**. Selection is a function of the training data; it
cannot manufacture a negative expectation out of a family of almost-surely-positive random
variables. So no such `N*` exists. The winner's curse in this model degrades the *magnitude* of
the edge, never its sign.

**What the phenomenon actually requires.** A pool containing candidates that are *not*
mean-reverting. That is also the empirically right model: a pairs search screens thousands of
pairs of which most are not cointegrated.

**Lemma 9 (null lemma, exact).** Let the spread `X` be a square-integrable martingale on
`[0,τ]` (e.g. a driftless Brownian motion — a failed cointegration), and let the strategy hold a
predictable position in `{−1,0,+1}` set by thresholds fixed at time 0, liquidating at `τ`. Then
```
E[PnL_τ] = −(c̃/2)·E[units traded] < 0 ,
```
because `E[∫ pos dX] = 0`. **VERIFIED-HERE** (`op1_selection.py` S1, 300 000 reps): the gross
term `E[∫pos dX]` measures `0.0087 ± 0.0178`, `0.0240 ± 0.0358`, `−0.0108 ± 0.0178` in three
configurations — all within `0.7σ` of zero — while `E[PnL]` tracks `−(c̃/2)E[units]` to ~1σ.

**The null's bleed, and the cube-root law again.** For a null with volatility `σ₀`, the plug-in
band is `H = ŝ a*(c̃/ŝ)` with `ŝ ≍ σ₀√T` (the estimator reads the random walk's sample sd), so
`ĉ = c̃/ŝ` is *small* and `H ≈ (3c̃/2)^{1/3} ŝ^{2/3}`. By Brownian scaling the expected number of
band traversals over `[0,τ]` is exactly a universal function of `σ₀√τ/H`, of order `σ₀√τ/H`.
Hence
```
B := −E[PnL_null over τ]  ≍  c̃^{2/3} σ₀^{1/3} τ^{1/2} T^{−1/3}
```
— the same `c̃^{2/3}` cube-root law that governs the oracle's cost sensitivity (survey §1.1.1,
point 3), arriving here by a completely different route.

**The selection race.** Under the null, `Tκ̂` converges to a Dickey–Fuller-type functional
`ξ = −∫W̃dW̃/∫W̃²` whose law does not depend on `T`. Its right tail is exponential:
heuristically, `ξ > x` needs `∫₀¹W̃² ≲ 1/(2x)`, and the small-ball rate
`−log P(∫₀¹W² ≤ ε) ~ 1/(8ε)` gives `λ = 1/4`. **MEASURED** (`op1_selection.py` S2,
300 000 draws per `T`): the law of `Tκ̂` is `T`-invariant (median `4.379, 4.357, 4.341` at
`T = 50, 100, 200`) and the tail rate is
```
λ̂ = 0.2363 / 0.2399 / 0.2387   (mean-excess)      0.2337 / 0.2396 / 0.2409  (survival fit)
```
i.e. `λ ≈ 0.239`, close to but consistently a little below the heuristic `1/4` (the demeaning
changes the constant; see §10). Empirically
`E[max over N₀ nulls of Tκ̂] ≈ λ^{−1} ln N₀ + 3.9`, the offset holding to `±0.5` across six pool
sizes from `N₀ = 30` to `10⁴` (and `3.9 = λ^{−1}(ln C + γ)` with `C ≈ 1.4`, the Gumbel location).
For the signals, the *naive* Gaussian-max heuristic `max over N₁ of Tκ̂ ≈ κT + 2√(κT ln N₁)` would
give a crossover at
```
ln N_cross ≈ λ²[1 + √(1 + 1/λ)]² · κT = ((3+√5)/8)κT = 0.6545 κT  (λ=¼) ;  0.613 κT  (λ=0.239)
```
(solve `L/λ = κT + 2√(κT L)`), since the null side grows like `ln N` and the signal side only like
`√(ln N)`.

**That heuristic is wrong at moderate `κT`, and the simulation says so.** At `κT = 10` the law of
`κ̂` is still strongly right-skewed (near-unit-root regime), so its maximum over `N₁` draws is far
above the Gaussian prediction: measured `max Tκ̂ over 1000 signals = 46.4`, against
`10 + 4.47·3.24 = 24.5` from `N(κT, 2κT)`. The formula above is therefore a **large-`κT`
asymptotic only** and badly *under*-states `N_cross` at the spans that matter.

**And the basket turns negative later still.** With `G` the per-signal gain and `B` the
per-*selected*-null bleed, the basket's expectation is negative iff the null fraction of the
selection exceeds `G/(G+B)`; measured `G/B ≈ 30–100`, so this needs an essentially all-null
selection.

**VERIFIED-HERE, two independent designs.**

*(A) Direct simulation of the whole pool* (`op1_selection.py` S3; `T=100, Δ=0.25, τ=100,
c̃=0.05, k=5, π₀=0.99`, 400 reps, every candidate simulated and traded):

| `κT_sig` | `N`: 30 → 10 000 | E[PnL/name] | null frac | E[PnL\|sig] | E[PnL\|null] |
|---|---|---|---|---|---|
| 5 | | 0.03 → 0.15 (all within ±0.3 of 0) | 0.973 → 0.956 | ~10 | ~−0.3 |
| 10 | | **0.63 → 2.32 (increasing)** | 0.956 → 0.822 | ~15 | ~−0.3 |
| 20 | | **1.30 → 17.87 (increasing)** | 0.941 → 0.202 | ~22 | ~−0.2 |

*(B) Order-statistics resampling from a 200 000-draw library* (`op1_selection_large.py`, 3000 reps,
`N` up to `10⁹`; reliable while the library's extreme tail is not exhausted, i.e. `N ≲ 10⁶` here):

| pool | `N` = 10 | 10² | 10³ | 10⁴ | 10⁵ | 10⁶ |
|---|---|---|---|---|---|---|
| `κT=10`, `π₀=0.99`: E[PnL/name] | −0.22 | 0.99 | 1.99 | 2.72 | 3.49 | **4.94** |
| `κT=10`: null fraction | 1.000 | 0.914 | 0.855 | 0.807 | 0.753 | 0.659 |
| `κT=20`, `π₀=0.99`: E[PnL/name] | −0.24 | 3.64 | 12.86 | 18.15 | 19.82 | **21.82** |
| `κT=20`: null fraction | 1.000 | 0.819 | 0.401 | 0.168 | 0.086 | 0.000 |
| `π₀=1` (pure null): E[PnL/name] | −0.099 | −0.264 | −0.229 | −0.331 | −0.252 | −0.406 |

(se ≈ 0.06–0.11 throughout; the `κT=20` oracle gain per signal is 23.60, so at `N = 10⁶` the
selected basket is already capturing 92% of the oracle.)

Two clean readings:

* **For any distinguishable signal, expected PnL is monotone *increasing* in `N` over five to six
  decades**, and the null fraction of the selection monotonically *falls*. No `N*` is reached
  anywhere in the accessible range. For a signal so slow that it is indistinguishable from a
  random walk (`κT = 5`; the null's own median `Tκ̂` is 4.36) the basket is pinned at ≈ 0
  irrespective of `N`.
* **The pure-null pool (`π₀ = 1`) does exhibit a genuine winner's curse, but a weak, logarithmic
  one**: the bleed roughly quadruples from `N = 10` to `N = 10⁶` (−0.099 → −0.406), i.e. about
  `−0.06` per decade. It grows only logarithmically because the most extreme selected null still
  has an `ŝ` bounded away from 0, so its band width — and hence its trading frequency — grows only
  slowly.

**Restated result.**

> **Theorem 9′ (partial).** With `π₀ < 1`, expected basket PnL is *increasing* in `N` throughout
> `N ≪ N*`, and `ln N* = Θ(κT)` with a constant strictly larger than the `0.61–0.65` given by the
> Gaussian-max heuristic. With `π₀ = 1` the expectation is negative for every `N` and worsens
> logarithmically in `N` — the only regime in which "search more, lose more" is literally true.

The honest headline is therefore the **opposite** of the folklore the survey was trying to
formalise: at fixed span, enlarging the search universe is beneficial until `N` is exponentially
large in `κT` — beyond `10⁶` candidates already at `κT = 10`. What kills a pairs programme is not
`N`; it is `π₀ → 1` (a universe with no real cointegration in it) and `κT ≲ 5` (spreads too slow
to be told apart from random walks in the available span).

Label: **(d) REFUTED as posed; (d′) PARTIAL** — the mechanism, the null lemma, the null tail law
and the two limiting regimes are established, but `λ` is measured rather than proved, the Gumbel
offset is empirical, the crossover constant is only bracketed from below, and `N*` itself was
never reached numerically (the library design runs out of extreme-tail resolution at `N ≈ 10⁶`).

---

## 10. What remains open

1. **`λ` analytically.** The exponential tail rate of the demeaned Dickey–Fuller functional
   `ξ = −∫W̃dW̃/∫W̃²`. The plain-BM heuristic gives `1/4`; measurement gives `0.239 ± 0.003`.
   Closing this needs the small-ball asymptotics of `∫₀¹ W̃²` *jointly* with the numerator, which
   is a clean and probably known Laplace-transform computation.
1b. **The signal-side extreme-value law at moderate `κT`.** The Gaussian-max approximation for
   `max_i Tκ̂_i` over `N₁` genuine spreads fails badly for `κT ≲ 20` (measured 46.4 vs a predicted
   24.5 at `κT=10, N₁=10³`). The right object is the extreme-value law of the *near-unit-root* OU
   MLE, which would turn the `ln N_cross = Θ(κT)` bracket into a sharp constant and is the single
   missing ingredient for a complete (d′).
2. **Uniformity in `c` near 0.** `𝒜(c)` is perfectly regular at `c = 0` (`𝒜(0)=1`), but the
   *remainder* constant in Theorem 3 degrades as `c ↓ 0`, because `a*′(c) ~ c^{−2/3}` makes the
   third derivative of `F` blow up. The theorem as proved is for fixed `c > 0`, uniform on
   `[c₀, ∞)`. The survey anticipated exactly this and it is the one place its warning was right.
3. **Rolling re-estimation.** The whole analysis freezes the policy at time 0. A trader who
   re-estimates on a rolling window of span `T` is outside the minimax class of §8 and should
   attain a strictly smaller constant; computing it is a well-posed and probably tractable
   extension (the loss is still (2), now with a slowly-varying random `(A_t, m_t)`).
4. **Finite trading horizon for signals.** `R` is a long-run rate. For `κτ = O(1)` there is an
   `O(1/(κτ))` start-up correction (the first cycle is not in the stationary regime) which is not
   computed here and which interacts with (d′).
5. **Hedge-ratio error.** The dangerous mis-specification (Holý–Černý §5.3, verbatim: a wrong `η`
   *"could lead to non-stationarity … unbounded losses"*) is untouched, and Theorem 4 explicitly
   does **not** cover it — self-protection is a statement about mis-estimating a correctly
   specified OU, not about the spread failing to be OU. This is now the sharpest open item in the
   whole programme, since §6 shows it is one of only four surviving explanations.
6. **Optimality of threshold policies** among *all* admissible ergodic strategies under
   proportional costs, which §8 assumes.
7. **Non-Gaussian / Lévy-driven spreads**, where `Var(ln ŝ)` acquires a kurtosis term and Lemma 2
   changes.

---

## 11. Citation audit (repo discipline: everything load-bearing fetched and read)

* **Holý & Černý (2022), *CEJOR* 30(2) 667–682 = arXiv:2102.04160.** PDF fetched and text
  extracted in full (15 pages). **The survey's characterisation is CONFIRMED verbatim.**
  Assumption 4 is literally titled *"(no need to handle errors from econometric estimates)"* and
  reads *"The constants η, µ, τ, σ are known (and need not be estimated from observable
  finite-sample data …)"*. §5.2 "Misspecification of µ, τ and σ²" is **entirely** deterministic
  comparative statics: one hand-picked benchmark (`µ=1, τ=10, σ²=1e−4, c̃=0.0015`) and three
  figures plotting the efficient frontier at six hand-picked wrong parameter values
  ("Slightly Misestimated Long-Term Mean µ = 1.001", "Overestimated Speed of Reversion τ = 50",
  …). There is **no estimator, no distribution, no variance, no bias, no rate in `T`, no
  expansion, no break-even, no Hessian, and no `s`-sufficiency observation.** Their abstract's
  claim to "quantification of the loss caused by the imprecise estimate compared to a theoretical
  trader knowing the parameters exactly" refers to those three figures. §5.1 eqs (8)–(9) are the
  standardisation used here, quoted correctly by the survey. §5.3 is quoted correctly.
* **Bertram (2010), *Physica A* 389(11) 2234–2243.** Still paywalled; not read. Lemma 1's series
  form is his Theorem 1 *as restated verbatim in Holý–Černý* (read here). Nothing in this note
  depends on Bertram's own statement being other than what Holý–Černý report. Priority for the
  closed forms remains unresolved, exactly as the survey flagged; Lemma 1 (the *asymmetric*
  closed form) is the piece I actually need and it is proved from scratch above.
* **Amaral (2026), arXiv:2608.00885, "Optimal Trading of Microstructure Mean Reversion"
  (submitted 1 August 2026).** *Found during this attempt; not in the survey.* Abstract read
  verbatim. In a microstructure model (mid-price gap around a latent efficient price) he obtains
  `R* = α s_G √(2/π) e^{−θ*²/2s_G²}` with `θ*(θ* − φ) = s_G²`. Translating (`a = θ*/s`,
  `c = 2φ/s`), his threshold equation is `a(a − c/2) = 1`, i.e. `a·D̃(a) = 1` with `D̃(a) := 1/a`
  — which is **exactly the large-cost asymptotic of the exact Bertram condition**
  `c = 2a − 2D(a)`, since `D(a) = 1/a + 1/a³ + O(a⁻⁵)`. **VERIFIED-HERE** (`op1_tables.py` X3):
  the two thresholds differ by `1.5e−3` relative at `c = 10` and `2.6e−6` at `c = 50`, but by
  `89%` at `c = 0.1` — so the correspondence is genuine and asymptotic only. Two things follow:
  (i) the survey's closed form (C), `Π* = √(2/π)e^{−a*²/2}`, has now been arrived at
  independently in the published literature within the last week, which is worth recording for
  the priority question the survey left open; (ii) Amaral's paper contains **no** estimation
  error, no plug-in analysis, and no data-span requirement — he treats `α` and `s_G` as known —
  so OP1 remains open at the point this note attacks it.

  > **VERIFIER'S ERRATUM (2026-08-06, adversarial pass).** This bullet was written from the
  > abstract; the full PDF was fetched and read during verification and the characterisation is
  > materially incomplete. Amaral's **Appendix B** contains the *exact* results, not only the
  > asymptote: *Prop. B.1* gives `E_{−θ}[T_{+θ}] = (√(2π)/α)∫₀^u e^{x²/2}dx = (π/α)erfi(u/√2)`
  > from the scale/speed densities — by exactly the `N(x)+N(−x)=1` telescoping used in Lemma 1
  > above, in the symmetric case — and *Prop. B.2* gives the unique root of
  > `u − γ = √2 D(u/√2)`, `γ = φ/s_G`, which is **verbatim** the survey's closed form (B)
  > `c = 2a − 2D(a)`, with `R̃(θ_D) = αs_G√(2/π)e^{−u_D²/2}` stated as **exact at that root** =
  > **verbatim** closed form (C). Amaral labels his eq. (3.7) as "the large-threshold asymptote of
  > an exact first-order condition in the Dawson function, solved in Appendix B" in his own
  > introduction, and explicitly discards it below `γ ≈ 0.28` — so the `X3` cross-check's "89%
  > apart at `c = 0.1`" is measuring a formula its author already excludes there. Two corrections
  > follow: (1) the survey's open priority question for (A), (B), (C) is **settled — priority is
  > not available for any of them**; (2) Theorem 1's "not stated in the literature" is weakened,
  > since Amaral's parametrisation by the single ratio `γ = φ/s_G` makes the *policy* half of
  > `s`-sufficiency (`θ* = s_G u*(φ/s_G) = q(s)`) manifest — Corollary 1.1 and the whole
  > estimation-theoretic content remain new. Point (ii) of this bullet stands and was
  > re-confirmed: Amaral has **no** estimator, distribution, rate or break-even, so OP1 itself is
  > untouched.
* **Yu (2012), *J. Econometrics* 169(1) 114–122** (the `O(1/T)` bias). *Not fetched* — taken from
  the survey. It is **not load-bearing**: Theorem 3 shows the bias contributes nothing at order
  `1/T`. For the record I re-derived the continuous-record known-`µ` constant analytically
  (`E[κ̂−κ] ≈ 2/T`, from `E[κ̂−κ] ≈ σ E[MI]/Ī²` with `M = ∫XdW`, `I = ∫X²dt`, and
  `d/ds E[X_s²M_s] = −2κE[X_s²M_s] + σ³/κ`), and measured `≈ 4.2/T` for unknown `µ`
  (`op1_estimator_moments.py`). Both are consistent with "O(1/T) in span, flat in `n`".
* **Broadie–Glasserman–Kou (1997)** continuity correction `β = −ζ(½)/√(2π) = 0.5826`, used only to
  interpret the discrete-monitoring bias in the MC cross-check of Lemma 1.
* Independent search for prior work on the specific results here (8 phrasings across
  "plug-in"/"estimation error"/"break-even"/"sample complexity"/"regret" × OU / pairs trading /
  statistical arbitrage, plus arXiv title/abstract queries) returned nothing containing an
  estimator-level analysis of the Bertram policy. The survey's confidence (~0.85 that (a),(b),(d)
  are open) is upheld.

---

## 12. Artefacts

| script | what it establishes |
|---|---|
| `op1_core.py` | the closed forms, the plug-in map, Gauss–Hermite `R`, exact break-even solver, arbitrary-precision `log Φ` |
| `op1_check_lemma1.py` (+ `_results.json`) | Lemma 1 vs Bertram's series (≤7.8e-16) and vs an independent quadrature (≤6.0e-13); `a*` optimality on a 400 001-point grid; `2Ψ(ρ)−c>0` over `ρ∈[0.02,200]` |
| `op1_check_lemma1_mc.py` (+ `_results.json`) | Lemma 1 vs direct Monte-Carlo of the traded OU, `O(√dt)` convergence + BGK correction |
| `op1_check_curvature.py` (+ `_results.json`) | Theorem 2 symbolically (sympy: residual exactly `0`) and numerically (≤9.3e-8); envelope identity to 1e-11; `𝒜(c)` and its two asymptotic regimes |
| `op1_estimator_moments.py` (+ `_results.json`) | Lemma 2 (`Var(ln ŝ)`, `Var(μ̂)`) and their `Δ`-dependence; MLE ≡ sample-moment equivalence; bias constants |
| `op1_expansion_mc.py` (+ `_results.json`) | **Theorem 3**, 120 000 reps × 30 cells, incl. Richardson extrapolation; Theorem 1 identity; Theorem 4 incl. 60-digit re-check of every float64 underflow |
| `op1_tables.py` (+ `_results.json`) | `𝒜(c)` table, channel split (`sup Ψ′ = 0.941569`), asymptotic vs exact break-even, Amaral cross-check, worked calibrations |
| `op1_selection.py` (+ `_results.json`) | null lemma (S1), null tail rate `λ ≈ 0.239` (S2), selection experiment (S3) |
| `op1_selection_large.py` (+ `_results.json`) | order-statistics resampling design for `N` up to `10⁹` |
