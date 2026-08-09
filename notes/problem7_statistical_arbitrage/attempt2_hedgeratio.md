# Problem 7 / OP1 — hedge-ratio estimation error in OU statistical arbitrage

**Attempt 2.** 2026-08-07 / 2026-08-09 / 2026-08-10, branch `problem7-statarb-hedgeratio`.
*(The 2026-08-10 pick-up session finished the two Monte-Carlo experiments left unrun by a session
crash, added an independent from-scratch re-derivation of every constant, added a numerical test
of Theorem 9, and corrected three errors — see the errata in §8, §12.5 and §12.3.)*
Target: open item **5** of `notes/problem7_statistical_arbitrage/attempt1.md` §10 —

> **5. Hedge-ratio error.** The dangerous mis-specification (Holý–Černý §5.3, verbatim: a wrong
> `η` *"could lead to non-stationarity … unbounded losses"*) is untouched, and Theorem 4
> explicitly does **not** cover it — self-protection is a statement about mis-estimating a
> correctly specified OU, not about the spread failing to be OU. **This is now the sharpest open
> item in the whole programme**, since §6 shows it is one of only four surviving explanations.

Attempt 1 (`attempt1.md`) is the base: it solved OP1(a)–(c) for a trader who knows the
cointegrating vector and estimates only `(κ, μ, σ)`. Everything below is *additive* on top of it
and uses its notation without restating it.

Scripts: `research/problem7_statarb/p7_hr_*.py`, all results reproducible from the committed
JSON and `.log` files.

> **Adversarially verified 2026-08-10.** Verdict and full evidence chain: the problem-7 row of
> `ROADMAP.md`. Independent rebuild: `research/problem7_statarb/p7_hr_adversarial_verify.py`
> (+ `_results.json`), which imports nothing from `op1_core.py` or any `p7_hr_*.py` — `G` from
> `erfi` rather than `dawsn`, a fresh `a*(c)` solver, a fresh Simpson path MC, a fresh
> OU+I(1)+OLS training MC with new seeds, fresh trading MCs. Summary: **Props 1–3, Theorem 4,
> Cor 4.1, Props 5–6, Theorem 7 at `χ=0`, Cors 8–9 and Theorem 9 all CONFIRMED**; every proof
> step re-derived by hand; the Isserlis reductions (previously supported only by a 3–4 digit MC)
> **proved symbolically for a general bivariate normal**; the corrected Theorem 9(b) prefactor
> **confirmed and strengthened** on four wander levels instead of two. **One DOWNGRADE:**
> Theorem 7 / (H3) at `χ ≠ 0` omits a channel that is *linear* in `e` (§11.8 below, new open
> item 10) — it is exactly zero at `χ = 0`, it does not move any constant, but it is in the
> unfavourable direction, so "the leading-order formula is conservative" is established at
> `χ = 0` only. Four cosmetic corrections are marked in place below.

---

## 0. Scorecard

| Claim | Status | Confidence |
|---|---|---|
| **Prop 1** (C1) — `β̂ − β₀ = σ/(κσ_B T)·𝐄 + O_p(T^{−3/2})`, `𝐄 = [χΛ⁺/2 + √(1−χ²)√J ζ]/J` | **PROVEN**; MC-confirmed | 0.95 |
| **Prop 2** (C2–C4) — the three second moments `Γ₀, Γ₁, Γ₂` in terms of five Brownian constants `g₁…g₅` | **PROVEN**; MC-confirmed | 0.93 |
| **Prop 3** — `g₁…g₅` exactly, by KL-tilt quadrature; `g₂ = 2` exactly | **PROVEN** (`g₂` exactly, others exact-quadrature); **7** independent routes, the 7th using neither the KL eigenvalues nor any MC | 0.98 |
| **Theorem 4** — the exact identity `g₄/4 + g₅ = g₂ + g₁`, hence `Γ₀ + 2Γ₁ = 2 + g₁χ²` | **PROVEN** (explicit antiderivative; `sympy simplify → 0` independently) | 0.99 |
| **Cor 4.1 (the tripling)** — Engle–Granger *exactly triples* the location-error variance at `χ = 0`: `E[m̂²] = 6/Θ` vs OP1's `2/Θ` | **PROVEN**; MC-confirmed directly (§11.5 T-A) | 0.96 |
| **Prop 5** (C5) — the OLS residual variance is biased down by `2E[𝐄²J]/Θ`; at `χ=0` exactly `2/(κT)`: *the cointegrating regression costs `2/κ` of span, not one observation* | **PROVEN** (exact OLS identity + Prop 2) | 0.93 |
| **Prop 6** (C6) — the orthogonal part of `𝐄` carries the sampling factor `φ_μ(κΔ)`, **not** `φ_s` | **PROVEN** at `χ = 0`; MC-confirmed to `κΔ = 2` | 0.88 |
| **Theorem 7 (main)** — `R/Π̃* = 1 − (𝒜+ℬ)/Θ − 𝒞·κτ/Θ² + h.o.t.` with `ℬ, 𝒞` explicit | **PROVEN modulo (H3)**; (H3) now *directly tested* against a trading MC and confirmed to `≤1.1%` at `λ ≤ 2.5e−3`, `χ = 0` (§11.6); both constants confirmed as exact leading coefficients in isolation (§11.4, §11.5) | 0.88 (`χ=0`) |
| — the same, for **correlated legs** `χ ≠ 0` | **DOWNGRADED by the verification pass.** The constants `ℬ, 𝒞` stand, but (H3) is now known to omit a channel *linear* in `e` and proportional to `χ`, measured at up to `230σ` (§11.8); it makes Theorem 7 **under-state** the `χ²` penalty. The `χ²` sampling correction also remains underived | 0.65 |
| **Cor 8** — at `χ=0`, `ℬ/𝒜 = 2/(1+¼Ψ′²) ∈ [1.6372, 2]` at **every** cost level | **PROVEN** given Thm 7; constants re-derived independently | 0.90 |
| **Theorem 9 (self-protection, restated)** — sign survives (`PnL → +∞` a.s.), **rate does not** (`→ 0` like `τ^{−1/2}`), drawdown is a.s. unbounded | **PROVEN**; all three parts now MC-confirmed against a `β`-known control (§11.7) — `√τ` fits the PnL to `1.0%` where linear-in-`τ` fails at `12%`, and conversely for the control | 0.94 |
| — its **prefactor** `N(τ) ≍ |e|σ_B√τ/Ĥ` | **REFUTED** and replaced (§11.7): the `|e|`-dependence is *inverted*; correct law `E[N] ≈ ρ*w_eff√(2τ/π)/(|e|σ_B)`, `w_eff` recovered as `1.672`/`1.602` from two independent arms, and confirmed by the verification pass on **four** wander levels (`N√τ⁻¹·d` spread `1.095×` against `14.8×` for the refuted law) — with `w_eff` drifting `1.58 → 1.73`, so it is a ~10% law, not exact | 0.88 |
| **Cor 10** — break-even span `Θ*(δ, κτ)` in closed form; the `T* ∝ √τ` law | **PROVEN** given Thm 7 | 0.80 |
| **Conj 11** — FM-OLS/DOLS kill the whole `χ²` part, giving `ℬ = 2Q(1−χ²)` | **CONJECTURE** (mechanism identified, not proved) | 0.5 |

**One-line verdict.** Hedge-ratio error enters at **two** orders at once: a *static* channel at
exactly the same `1/T` order as OP1's own channels, which is **1.64–2× larger than the entire
OP1 shortfall at every cost level** and grows like `g₁χ²`; and a *dynamic* channel at the new
order `τ/T²` that has no OP1 analogue and that eventually destroys the rate entirely.
Self-protection survives in **sign** but not in **rate**.

---

## 0.1 The four questions this attempt was set, answered

**(Q1) Does hedge-ratio error enter at the same order `1/T` as OP1's own channels, or a
different one? — Both, and that is the whole story.**

The naive expectation is that it is *higher* order and negligible, because cointegrating OLS is
super-consistent: `β̂ − β₀ = O_p(1/T)`, not `O_p(T^{−1/2})`. That expectation is wrong, and it is
wrong for a specific and checkable reason. What the policy feels is not `e := β̂ − β₀` but the
**level error** `e·(P^B_0 − P̄^B)`, and the regressor at the moment trading starts is `O_p(σ_B√T)`
away from its training-window mean because it is `I(1)`. The two rates cancel **exactly**:

```
|e| = O_p(T^{−1}) ,  |P^B_0 − P̄^B| = O_p(σ_B T^{1/2})  ⟹  ν₀ = O_p(Θ^{−1/2}) = same order as m₀ .
```

So there is a **static channel at exactly `1/T`**, constant `ℬ`, sitting alongside `𝒜`. And
because `P^B` keeps moving after training stops, there is *also* a **dynamic channel at the new
order `κτ/Θ²`**, constant `𝒞`, which has no OP1 analogue at all: it depends on the **trading
horizon**, not only on the training span. Super-consistency buys exactly one thing — it makes the
dynamic channel `O(τ/T²)` rather than `O(τ/T)`, i.e. survivable — and nothing else.

**(Q2) Does self-protection (OP1 Theorem 4) survive? — In sign yes, in rate no, in drawdown
emphatically no.** (Theorem 9, §10.) Attempt 1's `2Ĥ > c̃` is a statement about the *map* `ŝ ↦ Ĥ`
and is untouched, so for **every** realisation of the training data — however badly `β̂` misses —
cumulative PnL `→ +∞` a.s. But the traded object `X̂ = X − eP^B` is a random walk plus an OU, so
band traversals arrive at rate `τ^{−1/2}`: the long-run **rate is 0**, and the interim drawdown is
a.s. **unbounded**. Attempt 1's Theorem 4 and Holý–Černý's "unbounded losses" warning are
therefore *both correct, about different quantities* — the first about the sign of the terminal
PnL, the second about the path. Resolving that apparent contradiction is one of the two things
this note contributes that could not have been guessed from either source alone.

**(Q3) Which channel dominates at realistic parameters? — The hedge ratio, decisively, and
within it the *dynamic* part as soon as you trade for more than ~0.4 of your training span.**

* Hedge ratio vs OP1's own: `ℬ/𝒜 ∈ [1.6372, 2]` at `χ = 0` at **every** cost level (Cor 8),
  rising to `4.40 / 8.34 / 11.0` at `χ = 0.5 / 0.8 / 0.95`.
* Static vs dynamic *within* the hedge-ratio channel: they are equal at
  `κτ = 2Θ(2 + g₁χ²)/Γ₂`, i.e. at `τ/T = 0.372` (`χ=0`), `0.460` (`χ=0.5`), `0.502` (`χ=0.8`).
* At the canonical operating point (`Θ = 100`, `τ = T`, `χ = 0`, `c ≈ 0.1`) the leading-order
  shortfall splits **12% OP1-own / 24% static hedge / 64% dynamic hedge**.
* And *inside* the location story, attempt 1's Corollary 5 is reinforced, not overturned: the
  scale channel `ŝ` falls from `≤ 18.1%` of the shortfall to `≤ 6.9%`. Hedge-ratio error does not
  open a new *kind* of channel — it multiplies the **location-error variance** by `3` at `χ = 0`
  and by up to `13.76` as `|χ| → 1`. Everything that matters is still "where is the middle of the
  band", never "how fast does it revert".

**(Q4) Is there a clean combined shortfall formula? — Yes, and it is exactly OP1's, with one
extra dimensionless argument.** Because `κτ/Θ² = (τ/T)/Θ`, Theorem 7 can be written in attempt
1's own shape,

```
        R  =  Π̃*(c̃) · [ 1  −  𝒜_eff / (κT) ]  +  h.o.t. ,

  𝒜_eff( c, χ, κΔ, τ/T )  =  𝒜(c,κΔ)  +  ℬ(c,χ,κΔ)  +  𝒞(c,χ,κΔ) · (τ/T)

                          =  Q(c) · [ ¼Ψ′(c)² φ_s(κΔ)                     ( ŝ            )
                                    +          φ_μ(κΔ)                    ( μ̂            )
                                    + 2(1−χ²)  φ_μ(κΔ) + (2+g₁)χ²         ( β̂  static    )
                                    + ½Γ₂(χ,κΔ) · (τ/T)          ]        ( β̂  dynamic   )
```

— **one** curvature number `Q(c) = 2a*/(2a*−c)` multiplying **four** additive variance channels,
with the entire hedge-ratio contribution carried by the universal Brownian constants
`g₁ = 10.7583` and `g₃ = 197.129` (`g₂ = 2` exactly, and `g₄, g₅` eliminated by Theorem 4). The
single new argument is `τ/T`: *how long you intend to trade a frozen hedge ratio, relative to how
long you trained it.* At `τ = T`, `χ = 0`, continuous record, `𝒜_eff/𝒜 → 8.3` for small `c` —
attempt 1 cut the survey's data requirement by ~18×, and hedge-ratio error puts a factor 8.3 of it
back.

---

## 1. Model M and what changes

```
dP^B_t = σ_B dW^B_t                                  (leg B: driftless I(1))
X_t   := P^A_t − β₀ P^B_t ,   dX = κ(μ − X)dt + σ dW ,   d⟨W, W^B⟩ = χ dt , |χ| < 1
```
so `(P^A, P^B)` is cointegrated with cointegrating vector `(1, −β₀)` and the spread is exactly
attempt 1's OU. Training window `[−T, 0]`, spacing `Δ`, `n = T/Δ`, `Θ := κT`.

**Engle–Granger step 1** (what every pairs desk does): OLS of `P^A` on `(1, P^B)`,
```
β̂ = Σ P̃^B_i P̃^A_i / Σ (P̃^B_i)² ,      μ̂ = mean(P^A) − β̂ · mean(P^B)   (the intercept)
```
(tilde = demeaned over the window). **Step 2**: fit the OU to the residual
`X̂_i − μ̂`, `X̂ := P^A − β̂ P^B`, and trade the frozen policy `μ̂ ± ŝ a*(c̃/ŝ)` over `[0, τ]`.
Write `e := β̂ − β₀`; note `β₀` cancels out of `e`, so WLOG `β₀ = 0` in all simulations.

Attempt 1's **Theorem 1 (`s`-sufficiency) is untouched**: of the four estimated quantities only
`(ŝ, μ̂, β̂)` can matter, and `(κ̂, σ̂)` still enter only through `ŝ`.

### Three things are structurally new

**(i) The traded object is not OU and not stationary.**
```
X̂_t = X_t − e P^B_t
```
is an OU *plus a scaled random walk*. Its long-run rate is `0`, so **attempt 1's criterion does
not exist here** and the theorem must be stated for a finite trading horizon `τ`. This is the
formal content of Holý–Černý's warning, and it is why hedge-ratio error is genuinely a different
animal rather than "one more estimated parameter".

**(ii) Super-consistency is exactly cancelled by the regressor's divergence.**
`β̂` converges at rate `T`, not `√T` — the classical cointegration super-consistency — so one
might expect the hedge-ratio channel to be higher-order and negligible. It is not. What the
policy feels is not `e` but the *level error* `e·(P^B_0 − P̄^B)`, and `P^B_0 − P̄^B = O_p(σ_B√T)`.
The two rates cancel exactly:
```
|e| = O_p(1/T) ,   |P^B_0 − P̄^B| = O_p(σ_B √T)   ⟹   ν₀ := −(e/s)(P^B_0 − P̄^B) = O_p(Θ^{−1/2}) ,
```
which is **exactly** the order of OP1's own location error `m₀ = (μ̄ − μ)/s = O_p(Θ^{−1/2})`.
This is the single most important structural fact in this note.

**(iii) The error keeps growing after training stops.** `ν_t = −(e/s)(P^B_t − P̄^B)` is a random
walk in `t`. At `t = 0` it contributes a static `O(1/Θ)` variance; thereafter it adds
`e²σ_B²t/s²`, i.e. a term growing linearly in the trading horizon. Hence the new order `τ/T²`.

---

## 2. Proposition 1 — the law of the hedge-ratio error  (claim C1)

Let `W^c` be the standard Brownian motion on `[0,1]` obtained by rescaling `W^B` over the
training window (`r = 0` ↔ `t = −T`, `r = 1` ↔ `t = 0`, the moment trading starts), and write
```
W̃(r) := W^c(r) − ∫₀¹ W^c ,      J := ∫₀¹ W̃(r)² dr ,
Λ⁺    := W̃(1)² − W̃(0)² + 1  ( = 2∫₀¹ W̃ dW^c + 2 ,  E[Λ⁺] = 1 ) ,
ζ | W^c ~ N(0,1)  independent of  W^c .
```

> **Proposition 1.** In the continuous-record limit,
> ```
> e = β̂ − β₀ = σ/(κ σ_B T) · 𝐄 + O_p(T^{−3/2}) ,      𝐄 := [ χΛ⁺/2 + √(1−χ²)√J ζ ] / J .
> ```

*Proof.* Since `P̃^B` is demeaned, `∫ P̃^B X̃ dt = ∫ P̃^B Z dt` with `Z := X − μ`. Denominator:
`∫₀^T (P̃^B)² dt = σ_B² T² J`. For the numerator use `κ Z dt = σ dW − dZ` and Itô's product rule
`d(P̃^B Z) = P̃^B dZ + Z dP^B + χσσ_B dt`:
```
κ ∫₀^T P̃^B Z dt = σ ∫₀^T P̃^B dW + χσσ_B T + σ_B ∫₀^T Z dW^B − [P̃^B Z]₀^T .
```
`Z` is stationary, so the last two terms are `O_p(√T)` while the first two are `O_p(T)`.
Splitting `W = χW^B + √(1−χ²)W^⊥`,
```
∫₀^T P̃^B dW = χ σ_B T · (Λ⁺ − 2)/2  +  √(1−χ²) σ_B T √J · ζ ,
```
using `∫₀^T W̃^B dW^B = T∫₀¹W̃ dW^c = T(Λ⁺−2)/2` and the fact that, conditionally on `W^B`, the
orthogonal stochastic integral is centred Gaussian with variance `∫(P̃^B)²dt = σ_B²T²J`.
The Itô covariation term `+χσσ_B T` **exactly converts `(Λ⁺−2)/2` into `Λ⁺/2`**. Dividing,
`e = σ/(κσ_B T)·𝐄 + O_p(T^{−3/2})`. ∎

**Remark 1.1 (this is the Engle–Granger endogeneity bias).** The `χΛ⁺/2` piece is the familiar
second-order bias of cointegrating OLS with an endogenous regressor (the one-sided long-run
covariance `∫₀^∞ E[Ż_{t+h} dP^B_t] = χσσ_B/κ` is precisely the `+χ` above). It is the *only*
source of the `χ`-dependence in everything that follows, and it is what FM-OLS and DOLS are
built to remove — see Conjecture 11.

**Remark 1.2 (the mean of `𝐄` is not `χ/2`).** The time reversal `r ↦ 1−r` maps `W̃(r) ↦ W̃(1−r)`
in law (proof: `V(r) := W^c(1−r) − W^c(1)` is a standard BM and `Ṽ(r) = W̃(1−r)`), so it fixes `J`
and swaps the two endpoints. Hence `E[(W̃(1)² − W̃(0)²)/J] = 0` and
```
E[𝐄] = (χ/2)·E[Λ⁺/J] = (χ/2)·E[1/J] = χ g₁/2 ≈ 5.379 χ ,
```
**not** `χ/2`. (The preserved pre-crash script predicted `χ/2`; that was a bug, corrected here and
confirmed by MC: at `χ = 0.5, Θ = 1600`, `E[𝐄]` measures `2.692 ± 0.026` against `χg₁/2 = 2.690`.)

---

## 3. Proposition 2 — the three second-moment constants  (claims C2–C4)

Substituting Prop 1 and rescaling (`σ/s = √(2κ)`, `P^B_0 − P̄^B = σ_B√T·W̃(1)`):
```
ν₀ = −√(2/Θ) · 𝐄 · W̃(1) ,        m₀ = √(2/Θ) · ξ + O_p(Θ^{−1}) ,   ξ := χW^c(1) + √(1−χ²)V(1) ,
```
with `V` the Brownian motion driving the orthogonal part of `W`. Define the trader's realised
location error at the start of trading,
```
m̂ := m₀ − ν₀ = (μ̂ + e P^B_0 − μ)/s        (the band's centre offset from the OU's own mean at t=0)
```
[*Erratum 2026-08-10 (verification pass): this line previously read `m̂ := m₀ − ν₀ = (μ̂ − μ)/s`.
The second equality is false — `(μ̂ − μ)/s = m₀ − eP̄^B/s` — because the traded signal is
`X̂ − μ̂ = (X − μ) − [(X̄ − μ) + e(P^B_t − P̄^B)]`, so what the OU actually sees is the band centred
at `μ̂ + eP^B_t`. The first equality, `m̂ = m₀ − ν₀`, is correct and is what every script computes
(`m_hat = m0 - nu0`), so no number is affected.*]

> **Proposition 2.** With `Θ = κT → ∞` and `σ_ν² := e²σ_B²/(s²κ)` (the wander per e-folding time),
> ```
> Θ E[ν₀²]/2   → Γ₀ := E[ W̃(1)² 𝐄² ] = (1−χ²) g₂ + (χ²/4) g₄            (static)
> −Θ E[m₀ν₀]/2 → Γ₁ := E[ ξ W̃(1) 𝐄 ] = (χ²/2) g₅                        (cross)
> Θ² E[σ_ν²]/2 → Γ₂ := E[ 𝐄² ]        = (1−χ²) g₁ + (χ²/4) g₃            (dynamic)
> ```
> where
> ```
> g₁ = E[1/J]           g₂ = E[W̃(1)²/J]        g₃ = E[Λ⁺²/J²]
> g₄ = E[W̃(1)²Λ⁺²/J²]   g₅ = E[W^c(1) W̃(1) Λ⁺/J] .
> ```

*Proof.* Direct expansion, using `E[ζ|W^c] = 0`, `E[ζ²|W^c] = 1`. The only non-obvious step is
`Γ₁`: of the four cross terms, `E[χW^c(1)·√(1−χ²)√Jζ·W̃(1)/J] = 0` and
`E[√(1−χ²)V(1)·χΛ⁺W̃(1)/(2J)] = 0` by independence and centring, and the `(1−χ²)` term is
```
(1−χ²) E[ W̃(1) J^{−1/2} (∫₀¹ W̃ dV) V(1) ] = (1−χ²) E[ W̃(1) J^{−1/2} ∫₀¹ W̃(r) dr ] = 0
```
because `W̃` is demeaned. So only `(χ²/2) g₅` survives. ∎

**Lemma 2.1 (the two channels stay additive).** Under `(Z, W, W^B) ↦ (−Z, −W, −W^B)` the OLS
error `e` is invariant while `m₀, ν₀, m̂` all change sign and `ŝ` is invariant. Hence
`(m̂, ŝ) =_d (−m̂, ŝ)` and `E[m̂ f(ŝ)] = 0` for every `f`: attempt 1's hypothesis (H2) survives
verbatim, so the `ŝ` channel and the location channel are still additive at second order. ∎

---

## 4. Proposition 3 — the five constants, exactly

The demeaned Brownian motion has covariance `K(r,u) = min(r,u) − r + r²/2 − u + u²/2 + 1/3` and
the **exact** Karhunen–Loève expansion
```
W̃(r) = Σ_{k≥1} √λ_k ξ_k φ_k(r) ,    λ_k = (kπ)^{−2} ,   φ_k(r) = √2 cos(kπr) ,   ξ_k iid N(0,1)
```
(`K·1 = 0` forces the mean-zero cosine subspace; both boundary terms `∂_r K` vanish at `r = 0` and
`r = 1`, i.e. Neumann at *both* ends). Then `P := W̃(1) = Σ p_kξ_k`, `p_k = √2(−1)^k/(kπ)`;
`Q := W̃(0) = Σ q_kξ_k`, `q_k = √2/(kπ)`; `W^c(1) = P − Q`; `J = Σ λ_kξ_k²`.
Checks: `Σλ_k = 1/6 = E[J]`, `Σp_k² = 1/3 = K(1,1)`, `Σp_kq_k = −1/6 = K(1,0)`. ✔

Under the exponential tilt `e^{−αJ}` the `ξ_k` remain independent Gaussians with variances
`(1+2αλ_k)^{−1}`. With `u := √(2α)` and `Π_k(1 + u²/(kπ)²) = sinh u / u`:
```
L(u) := E[e^{−αJ}] = (u / sinh u)^{1/2}
S₁(u) := E_tilt[P²] = E_tilt[Q²] = coth(u)/u − 1/u²          (= Σ 2/((kπ)²+u²))
S₂(u) := E_tilt[P Q]            = 1/(u sinh u) − 1/u²        (= Σ 2(−1)^k/((kπ)²+u²))
```
Using `E[F/J] = ∫₀^∞ E[F e^{−αJ}]dα`, `E[F/J²] = ∫₀^∞ α E[F e^{−αJ}]dα`, `dα = u du`, and the
Isserlis reductions `E_tilt[Λ⁺²] = 4d+1`, `E_tilt[P²Λ⁺²] = 12S₁d + 4d + S₁`,
`E_tilt[(P−Q)PΛ⁺] = 2d + S₁ − S₂` with `d := S₁² − S₂²`:

> **Proposition 3.**
> ```
> g₁ = ∫₀^∞ u^{3/2}(sinh u)^{−1/2} du                       = 10.758257848201532…
> g₂ = ∫₀^∞ L S₁ u du                                        = 2       EXACTLY
> g₃ = ∫₀^∞ (u³/2) L (4d + 1) du                             = 197.129138132965…
> g₄ = ∫₀^∞ (u³/2) L (12S₁d + 4d + S₁) du                    =  37.535613124804…
> g₅ = ∫₀^∞ L (2d + S₁ − S₂) u du                            =   3.374354567000…
> ```
> and, as auxiliary constants used below,
> `g₆ := E[Λ⁺²/J] = ∫₀^∞ L(4d+1)u du = 12.223981…`, `E[1/J²] = 186.178594…`.

*Proof that `g₂ = 2`.* `S₁(u)·u = coth u − 1/u = −2 (d/du) log L(u)`, so the integrand is
`−2 L′(u)` and `g₂ = −2[L]₀^∞ = −2(0 − 1) = 2`. ∎

`g₁` also has the closed series `g₁ = 6√π Σ_{n≥0} C(2n,n) 4^{−n} (4n+1)^{−5/2}` (expand
`(sinh u)^{−1/2} = √2 e^{−u/2}(1−e^{−2u})^{−1/2}` and integrate term by term).

---

## 5. Theorem 4 — an exact linear identity, and the tripling

The five constants are not independent.

> **Theorem 4.**
> ```
> g₄/4 + g₅ = g₂ + g₁            (exactly)
> ```
> Consequently the whole **static** hedge-ratio penalty collapses onto the single constant `g₁`:
> ```
> Γ₀ + 2Γ₁ = (1−χ²)g₂ + χ²(g₄/4 + g₅) = g₂ + g₁χ² = 2 + g₁ χ² ,
> ```
> and the trader's total location-error variance obeys
> ```
> Θ E[m̂²]/2  →  1 + Γ₀ + 2Γ₁  =  3 + g₁ χ² .
> ```

*Proof.* The integrand of `g₄/4 + g₅ − g₂ − g₁` is
```
Ψ(u) = L(u)·[ (u³/8)(12S₁d + 4d + S₁) + u(2d − S₂ − 1) ] .
```
Put `p := tanh(u/2)`, so that `coth u = (1+p²)/(2p)`, `csch u = (1−p²)/(2p)`,
`S₁ − S₂ = p/u`, `d = 1/u² − 2p/u³`, and `L′/L = (1/u − coth u)/2`. Reducing the bracket,
```
(u³/8)(12S₁d+4d+S₁) + u(2d−S₂−1) = [u² coth u/8 − 5u/8] + [coth u/2 − 1/(2u)] + [(1−3p²)/(2u) − p/u²] .
```
Each square bracket is `f′ + f·(1/u − coth u)/2 = (Lf)′/L` for, respectively,
`f₁ = −u²/4`, `f₂ = −1`, `f₃ = 2p/u`. Hence `Ψ = (L f)′` with
```
f(u) = −u²/4 − 1 + 2 tanh(u/2)/u .
```
`L(0)=1` and `f(0⁺) = 0 − 1 + 1 = 0`; `L(u) ~ √(2u)e^{−u/2}` kills `−u²/4` at infinity. So
`∫₀^∞ Ψ = [L f]₀^∞ = 0`. ∎

**Verified** (`p7_hr_gconstants_verify.py` V5): the antiderivative identity holds pointwise to
`1.9e−48` relative at seven values of `u`; the boundary terms are `−3.3e−41` and `−7.4e−39`; the
quadrature of `Ψ` is `−1.1e−43`; and the claimed numerical values satisfy
`g₄/4 + g₅ − g₂ − g₁ = +4.4e−16`.

> **Corollary 4.1 (the tripling).** At `χ = 0` (orthogonal legs), Engle–Granger estimation of the
> hedge ratio **exactly triples** the variance of the trader's location error:
> ```
> E[m̂²] = 6/Θ        against attempt 1's        E[m₀²] = 2/Θ .
> ```
> The three units are: `1` for estimating `μ`, and `g₂ = 2` for the endpoint contamination
> `ν₀` — i.e. **the hedge ratio costs twice what the mean costs.**

The `g₂ = 2` here has a pretty reading. `E[W̃(r)²/J]` integrates to `E[J/J] = 1` over `r ∈ [0,1]`,
yet equals `2` at the endpoints: the demeaned bridge-like process is *most* uncertain exactly
where the trader has to stand, at the right edge of the training window.
(**Verified** numerically: `∫₀¹E[W̃(r)²/J]dr = 1.004 ± 0.004`, endpoints `2.000` and `2.002`.)

---

## 6. Proposition 5 — the regression costs `2/κ` of span  (claim C5)

> **Proposition 5.** Exactly (an algebraic OLS identity, no asymptotics):
> `ŝ²_resid = ŝ²_X − e²σ_B² T J`. Hence
> ```
> E[ŝ²_resid]/s² = E[ŝ²_X]/s² − 2E[𝐄²J]/Θ + o(1/Θ) ,
> E[𝐄²J] = (1−χ²) + (χ²/4) g₆ ,       g₆ = E[Λ⁺²/J] = 12.22398… .
> ```
> At `χ = 0` the deficit is exactly `2/(κT)`.

*Proof.* The normal equation `Σ resid·P̃^B = 0` gives `Σ X̃ P̃^B = e Σ (P̃^B)²`, so
`Σ resid² = Σ X̃² − e² Σ (P̃^B)²`; divide by `n` and substitute `Σ(P̃^B)²/n → σ_B²TJ` and
Prop 1. ∎

**Reading.** A naive degrees-of-freedom correction would say the extra regressor costs *one
observation*, i.e. a relative `Δ/T` of the variance. It actually costs `2/(κT)` — the equivalent
of `2/κ` of **calendar span**, i.e. **two e-folding times of data**, independent of how finely
you sample. Since `Δ ≪ 1/κ` in any realistic design, this is larger than the naive correction by
the factor `2/(κΔ)`, which is the number of observations per e-folding time.

**This bias does not by itself cost profit.** By attempt 1's envelope identity
(`∂_u F(0,0) = Φ_A(a*,0;c)Ψ′(1) = 0`) an `O(1/T)` *bias* in `ŝ` contributes nothing at order
`1/T` to the rate. The same protection extends to every scale-type distortion the hedge ratio
introduces (the residual's diffusion coefficient acquires a relative `−2χ𝐄/Θ`; the extra
variance contribution to `Var(log ŝ)` is `O(Θ^{−2})`). **What survives at order `1/T` is
exclusively the location channel** — which is why Theorem 7 has the shape it does. Prop 5 matters
for *inference* (a Dickey–Fuller or half-life estimate computed on an Engle–Granger residual is
optimistic by two e-folding times of data) and for the interpretation of a deceptively narrow
band, not for the rate.

---

## 7. Proposition 6 — the sampling factor is `φ_μ`, not `φ_s`  (claim C6)

> **Proposition 6.** With discrete sampling at spacing `Δ`, the conditional variance of the
> orthogonal part of the numerator of `e` is multiplied by `φ_μ(κΔ) = (κΔ/2)coth(κΔ/2)`. Hence
> ```
> Γ₀ = (1−χ²) φ_μ(κΔ) g₂ + (χ²/4) g₄ ,     Γ₂ = (1−χ²) φ_μ(κΔ) g₁ + (χ²/4) g₃ ,
> ```
> `Γ₁` unchanged.

*Proof (at `χ = 0`).* `Var(Δ Σ_i P̃^B_i Z_i | P^B) ≈ Δ Σ_i (P̃^B_i)² Δ · s² coth(κΔ/2)`, and
`Δ s² coth(κΔ/2) = (2s²/κ)·φ_μ(κΔ)`, against `2s²/κ` in the continuous record. ∎

**Reading.** The hedge-ratio channel is a *long-run-variance* functional — the score is
`∫ P̃^B dW`, a sum of levels — so it carries the same sampling factor as `μ̂` and **not** the
`φ_s(κΔ) = κΔ coth(κΔ)` of the scale channel. Attempt 1's §8 conclusion is therefore reinforced:
sampling faster buys you at most the `φ` factors and nothing more; span is not substitutable by
frequency, in this channel either.

*Scope.* The `χ²` part's `Δ`-dependence is **not** derived. All `χ ≠ 0` verification cells run at
`κΔ = 0.05` where `φ_μ = 1.000208`, so any such correction is bounded by `2·10⁻⁴` and invisible.

---

## 8. Theorem 7 — the combined shortfall  [the main result]

**(H3) Adiabatic hypothesis.** Over the trading window the realised instantaneous rate of the
frozen policy is `κ s Φ(Â, m̂ + (e/s)(P^B_t − P^B_0); c) + o(·)`, i.e. the traded spread behaves
at each instant like an OU with the same `(κ, σ)` and a slowly displaced centre. (Justification:
the centre moves by `O(1/Θ)` per e-folding time, so it is quasi-static relative to the OU's own
cycle; not proved, tested in §10.)

**(H4)** `Θ → ∞` and `κτ/Θ² → 0`.

**Remainder order (added 2026-08-10).** Theorem 7 says `h.o.t.` where attempt 1's Theorem 3 could
say `O(T⁻²)`, and that weakening is necessary rather than laziness: Proposition 1 carries an
`O_p(Θ^{−1/2})` *relative* remainder, which propagates to a relative `O(Θ^{−1/2})` error in every
`Γ`, i.e. an `O(Θ^{−3/2})` absolute term in the shortfall. So the correct reading is
`1/Θ + O(Θ^{−3/2})`, and the `2–5%` deficits measured at `Θ = 400` throughout §11 are exactly
that order. Nothing here is proved; it is stated so that the convergence rate is not mistaken for
attempt 1's.

> **Theorem 7.** Under attempt 1's (H1)–(H2), Lemma 2.1, (H3) and (H4), for fixed `c > 0`,
> ```
>  R(T, τ, Δ, c̃)                𝒜(c, κΔ) + ℬ(c, χ, κΔ)          κτ
>  ────────────  =  1  −  ─────────────────────────────  −  𝒞(c,χ,κΔ) ───   +  h.o.t.
>    Π̃*(c̃)                          Θ                             Θ²
>
>   𝒜(c,κΔ) = Q(c)[ ¼Ψ′(c)² φ_s(κΔ) + φ_μ(κΔ) ]                        (attempt 1, Theorem 3)
>   ℬ(c,χ,κΔ) = Q(c)[ Γ₀ + 2Γ₁ ] = Q(c)[ 2φ_μ(κΔ)(1−χ²) + (2+g₁) χ² ]   (static, NEW)
>   𝒞(c,χ,κΔ) = Q(c) Γ₂ / 2 = Q(c)[ (1−χ²)g₁φ_μ(κΔ) + χ² g₃/4 ] / 2     (dynamic, NEW)
> ```
> with `Q(c) = 2a*/(2a*−c)` and `Ψ′(c) = a* − c/(a*(2a*−c))` as in attempt 1. In the
> continuous record `ℬ = Q(c)[2 + g₁χ²]`, which is Theorem 4.

> **Erratum, 2026-08-10 (pick-up session).** The line above previously read
> `ℬ = Q[2φ_μ(1−χ²) + g₁χ²]`, dropping the `2χ²`. That expression does **not** reduce to
> Theorem 4's own `Γ₀ + 2Γ₁ = 2 + g₁χ²` at `φ_μ = 1`; it understates `ℬ` by `10.7%` at
> `χ = 0.5` and `14.4%` at `χ = 0.8`. The error was confined to this displayed formula (and to
> the corresponding line of `p7_hr_rate_mc.py`'s docstring). **Every script computes
> `ℬ = Q(Γ₀ + 2Γ₁)` from the `Γ`'s directly**, so no number anywhere in this note or in any
> committed JSON was affected, and Corollary 8's quoted ratios were already correct. Found and
> fixed by the independent re-derivation `p7_hr_indep_check.py` (I3).

*Proof.* By attempt 1's Theorem 2 the loss is locally isotropic,
`Φ = Π* − (QΠ*/2)[Ψ′(1)²u² + m²] + …`, with `u = ŝ/s − 1` and `m` the centre offset. The centre
offset at calendar time `t ∈ [0,τ]` is `m̂ + (e/s)(P^B_t − P^B_0)`, whose second term is
independent of the training window (future increments) with variance `e²σ_B²t/s²`. Averaging
over the trading window,
```
(1/τ)∫₀^τ E[(centre offset)²] dt = E[m̂²] + E[e²]σ_B²τ/(2s²)
                                 = (2/Θ)(φ_μ + Γ₀ + 2Γ₁)  +  Γ₂ κτ/Θ² ,
```
by Prop 2 and Theorem 4. Multiplying by `Q/2`, adding attempt 1's `ŝ` channel
`(Q/2)Ψ′²·φ_s/(2Θ)` (unchanged, by Prop 5's remark), and using Lemma 2.1 to drop the cross term,
gives the stated form. ∎

**Structural reading — the single most important sentence in this note.** Attempt 1's
Corollary 5 found that the binding constraint is the **long-run mean**, not the reversion speed
(the `ŝ` channel is ≤ 18.1% of `𝒜`). Hedge-ratio error does **not** open a new kind of channel:
to first order it acts *purely as an inflation of that same location-error variance*, multiplying
it by `(φ_μ + 2φ_μ(1−χ²) + (2+g₁)χ²)/φ_μ`, i.e. by **3 at `χ = 0`** and by up to `≈ 13.76` at
`|χ| → 1`. The location channel's share of the static shortfall rises from attempt 1's `≥ 81.9%`
to **`≥ 93.1%`** (at `χ=0`, continuous record: `3/(3 + 0.2216) = 93.1%`; higher at `χ ≠ 0`).

---

## 9. Corollaries

### Cor 8 — which channel dominates

> **Corollary 8.** At `χ = 0` and continuous record,
> ```
> ℬ/𝒜 = 2 / (1 + ¼Ψ′(c)²) ∈ [ 2/1.22164 , 2 ] = [ 1.6372 , 2 ]      for EVERY c > 0,
> ```
> using attempt 1's `sup_c Ψ′ = 0.941569`. The minimum `1.6372` is attained at `c ≈ 3.04`; both
> limits `c → 0` and `c → ∞` give exactly `2`. Hence
> ```
> 𝒜 + ℬ ∈ [2.6372 𝒜 , 3 𝒜] ,
> ```
> and the break-even training span is between `2.64×` and `3×` attempt 1's, at every cost level,
> **even when the two legs are uncorrelated**. For correlated legs `ℬ/𝒜` grows without bound in
> `χ`: at `c = 0.3` it is `4.40` at `χ = 0.5`, `8.34` at `χ = 0.8`, `11.0` at `χ = 0.95`.

### Cor 9 — break-even span, and the `√τ` law

Requiring `R ≥ (1−δ)Π̃*` over a trading horizon `τ`:

> **Corollary 9.**
> ```
>                  (𝒜+ℬ) + √( (𝒜+ℬ)² + 4δ𝒞·κτ )
> Θ*(δ, κτ) = κT* = ─────────────────────────────
>                              2δ
> ```
> with two regimes:
> ```
> κτ ≪ (𝒜+ℬ)²/(δ𝒞) :   Θ* ≈ (𝒜+ℬ)/δ            (attempt 1's shape, 2.64–3× the constant)
> κτ ≫ (𝒜+ℬ)²/(δ𝒞) :   Θ* ≈ √( 𝒞 κτ / δ )       (NEW:  T* ∝ √τ )
> ```

**The `√τ` law is the qualitatively new practical statement.** In attempt 1 the required training
span depended only on the tolerance. Here it depends on **how long you intend to trade the frozen
hedge ratio**, and grows like its square root. Equivalently, inverted:

> **A hedge ratio trained on span `T` may be traded for `κτ ≤ δ₂ Θ²/𝒞` before the wander alone
> costs `δ₂` of the oracle rate.**

At `c = 0.3, χ = 0, δ₂ = 5%`: `κτ_max ≈ 0.0075 Θ²`, i.e. `0.38Θ` at `Θ = 50`, `0.75Θ` at
`Θ = 100`, `3.0Θ` at `Θ = 400`. **At the spans that matter (`Θ ≈ 100`) the rule of thumb is
"trade the frozen hedge ratio for about as long as you trained it, then re-estimate".**

### Worked calibrations (`p7_hr_tables.py` T5, `δ = 10%`, log-unit spreads)

| half-life | `σ`/day | `c̃` | `c` | `𝒜` | `ℬ` | `𝒞` | `T*` attempt 1 | `T*` +static | `T*` full (`τ=T`) |
|---|---|---|---|---|---|---|---|---|---|
| 5 d | 1.0% | 5 bp | 0.026 | 1.053 | 2.080 | 5.59 | **76 d** | **226 d** | **630 d** |
| 5 d | 1.0% | 20 bp | 0.105 | 1.141 | 2.211 | 5.95 | 82 d | 242 d | 671 d |
| 5 d | 1.0% | 50 bp | 0.263 | 1.281 | 2.418 | 6.50 | 92 d | 267 d | 736 d |
| 21 d | 1.0% | 20 bp | 0.051 | 1.085 | 2.127 | 5.72 | 329 d | 973 d | **2706 d (10.7 yr)** |
| 1 d | 1.0% | 20 bp | 0.236 | 1.258 | 2.383 | 6.41 | 18 d | 53 d | 145 d |

("full" solves the fixed point `Θ = Θ*(δ, κτ = Θ)`: *I will trade the frozen hedge ratio for as
long as I trained it.*) The headline: attempt 1 cut the survey's data requirement by ~18×;
**hedge-ratio error puts a factor of 8.3 back**, and for a monthly-half-life spread it pushes the
requirement past a decade. Attempt 1's slogan `κT* ≈ 1/δ` becomes

> **`κT* ≈ 3/δ`** for a frozen hedge ratio traded briefly, and `κT* ≈ √(𝒞κτ/δ)` once the
> trading horizon is long — with at least 93% of the requirement there to locate the spread's
> **level**, not its speed.

---

## 10. Theorem 9 — self-protection: what survives and what does not

Attempt 1's Theorem 4 said the plug-in policy's realised rate is *strictly positive for every
training span*, because `2A − c = 2ρD(a*(ĉ)) > 0`. Holý–Černý predicted this would fail under
hedge-ratio error ("unbounded losses"). Both are right, about different things.

> **Theorem 9.** Fix any realisation of the training data with `ŝ > 0` and `e ≠ 0` (a.s.), and
> let `Ĥ = ŝ a*(c̃/ŝ)` be the plug-in half-width in price units. Let `σ₁ < σ₂ < …` be the
> successive threshold-hitting times of the traded signal `X̂_t − μ̂`. Then:
>
> **(a) Sign survives.** `Ĥ > c̃/2` still holds (attempt 1's Theorem 4 is a statement about the
> map `ŝ ↦ Ĥ`, untouched by the dynamics). `X̂ = X − eP^B` has `limsup = +∞` and `liminf = −∞`
> a.s. (`X` is stationary, `−eP^B` a nondegenerate driftless BM), so by continuity **every**
> `σ_k` is a.s. finite and `σ_k ↑ ∞`. Evaluated *along the subsequence* `(σ_k)`, the cumulative
> PnL is **deterministic and strictly increasing**:
> ```
> PnL(σ_k) = (k−1)(2Ĥ − c̃) + (start-up)  →  +∞  a.s.
> ```
> No realisation of the training data — however bad `β̂` — can make the strategy lose money in the
> limit.
>
> **(b) The rate does not survive.** The number of band traversals in `[0,τ]` is
> `N(τ) = Θ(√τ)` — by Brownian scaling, `N` depends on `(v, Ĥ, τ)` only through `v√τ/Ĥ` — so
> [**the prefactor originally written here, `N(τ) ≍ |e|σ_B√τ/Ĥ`, is wrong: see the correction at
> the end of §11.7. The `√τ` scaling below, and parts (a) and (c), are unaffected.**]
> ```
> PnL(τ)/τ  =  (2Ĥ − c̃) N(τ)/τ  =  Θ(τ^{−1/2})   →  0 ,
> ```
> a.s. and in expectation. The long-run rate is `0`, not positive. (§11.7 measures the constant:
> `PnL(τ)/τ ≈ (2Ĥ−c̃)ρ*w_eff√(2/π)/(|e|σ_B√τ)`.)
>
> **(c) Drawdown does not survive.** Between hitting times the mark-to-market of the open position
> is `pos·(X̂_t − X̂_{σ_k})`, whose infimum over `t` is a.s. `−∞` as `k → ∞`. **This is exactly
> Holý–Černý's "unbounded losses" — and it is a drawdown statement, not a sign statement.**

**Three-regime picture.**

| regime | behaviour |
|---|---|
| `κτ ≪ Θ²/Γ₂` | Theorem 7: `R/Π̃* = 1 − (𝒜+ℬ)/Θ − 𝒞κτ/Θ²` |
| `κτ ≳ Θ²/Γ₂` | wander dominates; rate decays as `τ^{−1/2}` |
| `τ → ∞` | rate `→ 0`; cumulative PnL `→ +∞`; drawdown `→ −∞` |

**Consequence for attempt 1 §6 (Corollary 6, the attribution list).** Attempt 1 eliminated
"costs plus finite-sample estimation error on a correctly specified single OU spread" as an
explanation for a measured edge dying out of sample, leaving five candidates of which
**(i) cointegration-vector error** was the first. That candidate is now *quantified rather than
eliminated*: it cannot flip the sign of the realised edge (Thm 9a) but it is by far the largest
of the shrinking mechanisms (Cor 8), and it is the only one whose damage **grows with how long
you trade** (Thm 7's `κτ/Θ²` term) and which produces **unbounded interim drawdowns** (Thm 9c).
A programme that measures a positive in-sample edge, deploys it, and then bleeds slowly while
occasionally taking a huge mark-to-market hit is behaving exactly as Model M predicts.

---

## 11. Verification

Every number below is reproducible from the committed JSON/logs. Nothing in the verification
imports the derivations it is testing.

### 11.1 The five constants — seven independent routes

`p7_hr_gconstants_verify.py` (routes 1–6) and `p7_hr_indep_check.py` (route 7, added in the
pick-up session of 2026-08-10, written from scratch and importing nothing from the other
modules).

| route | result |
|---|---|
| **discretised covariance**, no KL analytics and **no Monte Carlo at all**: `K(r,u)` re-derived by hand, `M = W^{1/2}KW^{1/2}` eigen-decomposed on grids `n = 1000/2000/4000`, tilted moments read off the *discrete* spectrum, Isserlis reductions redone for general `(Var P, Var Q, Cov)` so that `Var P = Var Q` emerges as a check rather than an input, Richardson in `1/n` | all five to `3e−7 … 2e−6` relative; the auxiliary `g₆ = 12.223978` and `E[1/J²] = 186.178209` likewise to `2e−7` and `2e−6`; `Σℓ = 1/6`, `Σp² = Σq² = 1/3`, `Σpq = −1/6` to `1e−9` |
| **exact quadrature**, closed-form `S₁,S₂,L`, nodes `[0,1,5,20,60,∞]` (preserved script) | the five values |
| **re-quadrature**, `S₁,S₂,L` re-summed from the KL series, nodes `[0,½,2,8,30,100,∞]` | reproduces all five to `0.00e+00` (float64); closed-form vs series `≤ 1.97e−46` |
| **extended binomial series** for `g₁`, `n ≤ 2·10⁵` + analytic tail | `10.758257848202`, i.e. `−1.8e−15` vs claim; **and it explains the preserved script's `5.87e−7` gap exactly** as its `n = 400` truncation tail (predicted `5.859e−7`) |
| **Karhunen–Loève coefficient MC** (no time discretisation), `K = 5000`/`50000` | all five within `|z| ≤ 1.84`; `E[J], E[P²], E[Λ⁺]` at their exact values |
| **path MC** (preserved script, `n_steps` up to 8192) | all five within `≈ 0.2%` |
| **Wick/Isserlis reductions** re-derived by bivariate-normal MC at three tilts | agree to 3–4 digits |
| **`g₂ = 2` as an identity** | `|S₁(u)u + 2 dlogL/du| ≤ 2.2e−40` |
| **Theorem 4 identity** (numerically) | pointwise `1.9e−48` rel.; `∫Ψ = −1.1e−43`; boundary terms `~1e−39`; and `g₄/4+g₅−g₂−g₁ = +8.9e−6` on the *independent* route above |
| **Theorem 4 identity** (**symbolically**, `p7_hr_indep_check.py` I2) | `sympy.simplify(Ψ − (Lf)′) == 0` — a genuine symbolic proof of the antiderivative, not a numerical one; residual `≤ 1.1e−140` at 7 points; `(Lf)(0⁺) = 0`, `(Lf)(400) = −1.6e−81` |

### 11.2 Claims C1–C6 (`p7_hr_beta_law.py`, exact-transition OU + BM, 20k–60k reps/cell)

`Θ`-convergence at `χ = 0` (continuous-record predictions in brackets):

| quantity | `Θ=100` | `Θ=400` | `Θ=1600` | predicted |
|---|---|---|---|---|
| `Γ₂ = E[𝐄²]` | 9.762 | 10.561 | 10.738 ± 0.148 | **10.7605** |
| `Γ₀` | 1.852 | 1.942 | 2.012 ± 0.035 | **2.0004** |
| `Γ₁` | −0.008 | +0.006 | −0.002 ± 0.010 | **0** |
| `Θ E[m̂²]/2` | 2.832 | 2.955 | 3.011 ± 0.042 | **3.000** (the tripling) |
| residual-variance deficit `× Θ` | 1.873 | 1.972 | 2.000 ± 0.020 | **2.0004** (C5) |

The deficit falls by `5.0×` and `8.7×` per `4×` in `Θ` — at least the `O(1/Θ)` implied by the
`O_p(Θ^{−1/2})` relative remainder in Prop 1.

Other cells (all at `Θ = 400` unless noted):

* **C1's mean.** `χ=0.5`: `E[𝐄] = 2.650 ± 0.015` vs `χg₁/2 = 2.690`; at `Θ = 1600`,
  `2.692 ± 0.026` vs `2.690` (`z = +0.10`). The pre-crash prediction `χ/2 = 0.25` is refuted by
  `160σ`.
* **Invariance.** Changing `σ_B` `1 → 3` and `(κ,σ)` `(1,1) → (2.5,0.7)` moves nothing beyond MC
  error — all five constants are universal, as claimed.
* **`χ`-symmetry.** `χ = +0.5` and `χ = −0.5` agree (`Γ₂`: 19.63 vs 19.75; `Γ₀`: 3.733 vs 3.785),
  confirming everything depends on `χ²`.
* **`χ = 0.5, Θ = 1600`.** Every quantity within `1.2σ` of prediction (`Γ₂` 20.255 ± 0.298 vs
  20.391; `Γ₀+2Γ₁` 4.767 vs 4.690; `ΘE[m̂²]/2` 5.760 ± 0.085 vs 5.689).
* **C6.** At `κΔ = 1`: `Γ₂ = 11.361 ± 0.090` vs `g₁φ_μ(1) = 11.640`; at `κΔ = 2`:
  `13.874 ± 0.109` vs `g₁φ_μ(2) = 14.126` — a 31% sampling effect, reproduced. (Both carry the
  same ~2% finite-`Θ` deficit as the `κΔ = 0.05` cells.) Meanwhile attempt 1's `Θ E[m₀²]/2`
  tracks `φ_μ` exactly: `1.3036` vs `1.3047` at `κΔ = 2`.

### 11.3 The rate theorem (`p7_hr_rate_mc.py` R1) — semi-exact, no trading MC

Each replication simulates a real training window, forms the plug-in Engle–Granger policy, and
evaluates the realised rate through attempt 1's **exact** closed form `Φ(A,m;c)` averaged over
the trading window under (H3) — so the trading side contributes no Monte-Carlo error and no
discrete-monitoring bias. `c = 0.3`, `κΔ = 0.05` unless noted.

| `χ` | `Θ` | `κτ` | total shortfall emp / pred | **OP1 control** (`β` known) emp / pred | hedge-ratio only emp / pred |
|---|---|---|---|---|---|
| 0 | 400 | 100 | 0.012718 / 0.013576 = **0.937** | 0.003219 / 0.003278 = **0.982** | 0.009500 / 0.010298 = 0.922 |
| 0 | 400 | 400 | 0.022599 / 0.025997 = 0.869 | 0.003219 / 0.003278 = 0.982 | 0.019380 / 0.022718 = 0.853 |
| 0 | 1600 | 400 | 0.003312 / 0.003394 = **0.976** | 0.000814 / 0.000820 = **0.993** | 0.002498 / 0.002574 = **0.970** |
| 0.5 | 400 | 100 | 0.022809 / 0.025560 = 0.892 | 0.003232 / 0.003278 = 0.986 | 0.019577 / 0.022282 = 0.879 |
| 0 | 400 | 100, `κΔ=1` | 0.013789 / 0.014732 = 0.936 | 0.003522 / 0.003592 = 0.981 | 0.010266 / 0.011140 = 0.922 |
| 0 | 400 | 100, `σ_B=4` | 0.012947 / 0.013576 = 0.954 | 0.003257 / 0.003278 = 0.994 | 0.009690 / 0.010298 = 0.941 |
| 0 | 400 | 100, `c=1` | 0.017102 / 0.018548 = 0.922 | 0.004624 / 0.004714 = 0.981 | 0.012478 / 0.013834 = 0.902 |
| 0 | 400 | 100, `c=3` | 0.034110 / 0.039538 = 0.863 | 0.010294 / 0.010578 = 0.973 | 0.023815 / 0.028960 = 0.822 |

Three things to read off.

* The **OP1 control arm** — the same machinery with `β` known — reproduces attempt 1's
  `𝒜(c,κΔ)` to `0.982` at `Θ = 400` and `0.993` at `Θ = 1600`, matching attempt 1's own reported
  ratios (`0.984–0.994` at `Θ = 400`). That validates the R1 apparatus against an independently
  verified result before it is used on anything new.
* `σ_B` `1 → 4` changes nothing (`0.9409` vs `0.9225`, within the drift of the two independent
  training samples): the hedge-ratio constants really are universal.
* The `κΔ = 1` row confirms Prop 6 at the **rate** level: the static prediction rises from
  `0.00616` to `0.00666` (the factor `φ_μ(1) = 1.082` on `Γ₀`) and the measured ratio is
  unchanged at `0.922`.

The remaining `3–18%` under-shoot of the *hedge-ratio-only* column is the higher-order behaviour
of the two new channels, and it is **measured** in §11.4 (dynamic) and §11.5 (static) rather than
left as an unexplained gap. Rescaling each cell's predicted static and dynamic pieces by the
saturation factors those two isolated experiments measure at the same `(c, χ, Θ)` and
`(c, χ, λ)`:

| cell | `emp` | leading order | ratio | saturation-corrected | ratio |
|---|---|---|---|---|---|
| `c=0.3 χ=0 Θ=400 κτ=100` | 0.009500 | 0.010298 | 0.923 | 0.010016 | **0.948** |
| `c=0.3 χ=0 Θ=400 κτ=400` | 0.019380 | 0.022718 | 0.853 | 0.020648 | **0.939** |
| `c=0.3 χ=0 Θ=1600 κτ=400` | 0.002498 | 0.002574 | 0.970 | 0.002559 | **0.976** |
| `c=0.3 χ=0.5 Θ=400 κτ=100` | 0.019577 | 0.022282 | 0.879 | 0.021020 | **0.931** |
| `c=0.3 χ=0.8 Θ=400 κτ=100` | 0.034740 | 0.040976 | 0.848 | 0.038122 | **0.911** |
| `c=1.0 χ=0 Θ=400 κτ=100` | 0.012478 | 0.013834 | 0.902 | 0.013278 | **0.940** |
| `c=3.0 χ=0 Θ=400 κτ=100` | 0.023815 | 0.028960 | 0.822 | 0.027797 | **0.857** |
| `c=0.3 χ=0 Θ=400 κτ=100, κΔ=1` | 0.010266 | 0.011140 | 0.922 | 0.010835 | **0.948** |
| `c=0.3 χ=0 Θ=400 κτ=100, σ_B=4` | 0.009690 | 0.010298 | 0.941 | 0.010016 | **0.967** |

That closes roughly **half** the gap, uniformly and in the right direction. Of the ~5% that
remains at `Θ = 400`, most is the `O(Θ^{−1/2})` remainder of Proposition 1, which the isolated
experiments deliberately exclude by drawing the Brownian functionals from their limit law: §11.2
measures `Γ₀` and `Γ₂` themselves to be `2.9%` and `1.9%` low at `Θ = 400`, and applying those two
numbers on top brings row 1 to `0.973`. The last few percent is **cross-channel non-additivity** —
§11.4 and §11.5 each switch the other channel off, but jointly the displacement is
`m̂ + wander` and `Φ` is not globally quadratic, so the two saturations compound rather than add.
That residual is not computed here, and it is in the trader's favour throughout. The `c = 3` row
(`0.857`) is the worst and is expected to be: saturation is strongest at large `c`, and `c = 3` is
outside the range of the isolated tables, so its correction is extrapolated from `c = 1`.

### 11.4 The dynamic constant in isolation (`p7_hr_dynamic_channel.py`)

R1 cannot drive `λ := κτ/Θ²` small while keeping the dynamic channel visible. This script
switches off everything but the wander (the trader is given the exact `s` and `μ`) and draws `𝐄`
**directly from its Brownian law** via the KL representation — no OU path, no `Θ`, no time
discretisation — so it evaluates the `λ`-expansion and nothing else.

With `λ := κτ/Θ²`, the predicted dynamic shortfall is exactly `𝒞λ`. Measured ratio
`shortfall / (𝒞λ)`, 150 000 draws per row:

| `λ` | `c=0.3, χ=0` | `c=0.3, χ=0.5` | `c=1.0, χ=0` | `c=1.0, χ=0.5` |
|---|---|---|---|---|
| `1e−5` | **1.0043** | **0.9989** | **0.9978** | **0.9923** |
| `3e−5` | **1.0030** | **0.9961** | **0.9960** | **0.9884** |
| `1e−4` | **0.9986** | **0.9867** | **0.9899** | 0.9756 |
| `3e−4` | 0.9865 | 0.9623 | 0.9736 | 0.9435 |
| `1e−3` | 0.9494 | 0.8952 | 0.9254 | 0.8603 |
| `3e−3` | 0.8697 | 0.7735 | 0.8287 | 0.7214 |
| `1e−2` | 0.7096 | 0.5760 | 0.6513 | 0.5155 |
| `3e−2` | 0.5136 | 0.3801 | 0.4530 | 0.3277 |

(MC standard errors `≤ 0.5%` of the shortfall throughout; the `E[𝐄²]` of the drawn sample
matches `Γ₂` to `0.5%`, e.g. `10.812` vs `10.7583` at `χ=0`.)

**The ratio converges to `1.000` as `λ → 0` in all three columns** — `𝒞 = QΓ₂/2` is the exact
leading coefficient of the dynamic channel. Above `λ ≈ 3e−4` the leading term progressively
**over-states** the loss, by 5% at `λ = 1e−3` and 29% at `λ = 1e−2`; the direction is favourable
to the trader, so `𝒞κτ/Θ²` is a conservative bound. The saturation sets in earlier for larger
`χ` and larger `c` (both raise the effective displacement relative to the band), and it sets in
much earlier than a Gaussian `𝐄` would predict, because `E[𝐄⁴]/E[𝐄²]² = 4.83` against `3`.

**Practical corollary.** The leading-order formula should be trusted for `λ = κτ/Θ² ≲ 3·10⁻⁴`,
i.e. `κτ ≲ 3·10⁻⁴ Θ²` — which at `Θ = 100` means `κτ ≲ 3`, and at `Θ = 400` means `κτ ≲ 48`.
Outside that, use it as an upper bound on the loss.

### 11.5 The static constant in isolation (`p7_hr_static_channel.py`)

The exact companion of §11.4 for the other channel. Everything except the location error is
switched off — the trader is given the exact `s`, and there is no wander — and the location error
is drawn **directly from its limit law** via the Karhunen–Loève representation,
```
m̂ = √(2/Θ)·M ,   M := ξ + 𝐄·W̃(1) ,   ξ := χW^c(1) + √(1−χ²)V(1) ,
```
so there is no OU training path, no time discretisation, and no `O(Θ^{−1/2})` remainder from
Proposition 1. What is left under test is the `1/Θ` expansion itself, and Theorem 4 directly.

**(T-A) Theorem 4, measured.** `E[M²]` against `1 + Γ₀ + 2Γ₁ = 3 + g₁χ²`, 4 000 000 draws per row
— *this is the tripling (Cor 4.1) measured directly, with no OU path anywhere in the experiment*:

| `χ` | `E[M²]` measured | predicted `3 + g₁χ²` | `z` |
|---|---|---|---|
| 0 | 2.9983 ± 0.0028 | **3.0000** | −0.59 |
| 0.5 | 5.6875 ± 0.0059 | **5.6896** | −0.34 |
| 0.8 | 9.8746 ± 0.0094 | **9.8853** | −1.14 |

(and `E[𝐄²]` in the same draws is `10.7561 / 20.3773 / 35.4253` against `Γ₂ = 10.7583 / 20.3893 /
35.4136`.) Theorem 4 is therefore confirmed **as a statement about the trader's realised location
error**, not merely as an identity between quadratures.

**(T-B) the static shortfall.** Measured ratio `shortfall / (Q(c)(3+g₁χ²)/Θ)`:

| `χ` | `c` | `Θ=25` | `50` | `100` | `400` | `1600` | `6400` | `25600` |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.3 | 0.7676 | 0.8621 | 0.9233 | 0.9786 | 0.9941 | 0.9981 | **0.9991** |
| 0 | 1.0 | 0.7106 | 0.8207 | 0.8969 | 0.9703 | 0.9919 | 0.9975 | **0.9990** |
| 0.5 | 0.3 | 0.6224 | 0.7524 | 0.8512 | 0.9553 | 0.9880 | 0.9967 | **0.9989** |
| 0.5 | 1.0 | 0.5553 | 0.6940 | 0.8078 | 0.9388 | 0.9832 | 0.9954 | **0.9986** |
| 0.8 | 0.3 | 0.5306 | 0.6755 | 0.7959 | 0.9348 | 0.9816 | 0.9945 | **0.9978** |
| 0.8 | 1.0 | 0.4616 | 0.6096 | 0.7424 | 0.9118 | 0.9747 | 0.9927 | **0.9974** |

**The ratio converges to `1.000` in all six columns**, so `ℬ = Q(Γ₀+2Γ₁)` is the exact leading
coefficient of the static channel, exactly as §11.4 established for `𝒞`. The `1−ratio` deficit
falls by `3–4×` per `4×` in `Θ` (`χ=0, c=0.3`: `0.0214 → 0.0059 → 0.0019 → 0.0009`), i.e. the
correction is `O(Θ⁻¹)` **relative** — a genuine second-order term, not a mis-specified
first-order one. As with the dynamic channel the leading
term **over-states** the loss (ratio `< 1` everywhere), so it is conservative; and the saturation
sets in earlier for larger `c` and larger `χ`, for the same reason (both raise the displacement
relative to the band, pushing the policy out of the quadratic region of `Φ`).

### 11.6 The adiabatic hypothesis (H3), isolated  (`p7_hr_adiabatic_test.py`)

`p7_hr_rate_mc.py` **R2** runs the threshold strategy on the realised path in three arms on
common random numbers — **A** full Engle–Granger plug-in, **B** `β` known (attempt 1's setting),
**C** oracle — with the Broadie–Glasserman–Kou continuity correction applied identically to all
three, so the discrete-monitoring and start-up biases are common and the informative statistics
are the differences. Its raw output:

| `c` | `χ` | `Θ` | `κτ` | `λ=κτ/Θ²` | `B−C` (OP1 own) | pred | `A−B` (hedge) | leading-order pred |
|---|---|---|---|---|---|---|---|---|
| 0.3 | 0 | 100 | 100 | `1e−2` | −0.01237 ± 0.00038 | −0.01311 | −0.05896 ± 0.00066 | −0.09087 |
| 0.3 | 0 | 50 | 100 | `4e−2` | −0.02403 ± 0.00046 | −0.02623 | −0.12511 ± 0.00095 | −0.31423 |
| 0.3 | 0.5 | 100 | 100 | `1e−2` | −0.01237 ± 0.00038 | −0.01311 | −0.10418 ± 0.00082 | −0.18327 |

The **`B−C` column is the control and it passes**: the OP1-own channel reproduces attempt 1's
`𝒜/Θ` to 0.94 and 0.92 at `Θ = 100` and `50`, in line with attempt 1's own finite-`Θ` ratios at
those spans (0.970 at `κT = 100`, 0.883 at `κT = 25`). The `A−B` column, however, sits at
0.40–0.65 of the leading-order prediction, `z` in the tens.

**That comparison is not a test of (H3), and reading it as one would be wrong.** Theorem 7 has
two separable ingredients: (1) the adiabatic *model*, and (2) the *expansion* of that model to
leading order in `1/Θ` and `λ`. Comparing a direct trading MC against (2) conflates the two, and
these three cells sit at `λ = 1e−2` to `4e−2`, where §11.4 has already measured the dynamic term's
leading coefficient to over-state the loss by 29–49% on its own. So `p7_hr_adiabatic_test.py`
runs, at *identical* parameters, the adiabatic model evaluated **exactly** (R1) against the direct
trading MC (R2), and compares them **to each other** — both differenced against the `β`-known arm,
so the start-up transient and the monitoring bias, which the adiabatic model does not contain at
all, cancel:

| `c` | `χ` | `Θ` | `κτ` | `λ` | leading order | **R1** (adiabatic, exact) | **R2** (direct MC) | `R2/R1` | `z` on the gap |
|---|---|---|---|---|---|---|---|---|---|
| 0.3 | 0 | 400 | 100 | `6.25e−4` | 0.010298 | 0.009536 ± 0.000099 | 0.009448 ± 0.000404 | **0.991** | **−0.21** |
| 0.3 | 0 | 100 | 25 | `2.5e−3` | 0.041191 | 0.031060 ± 0.000246 | 0.030708 ± 0.000897 | **0.989** | **−0.38** |
| 0.3 | 0 | 100 | 100 | `1e−2` | 0.090874 | 0.057436 ± 0.000329 | 0.059342 ± 0.000660 | 1.033 | +2.59 |
| 0.3 | 0.5 | **400** | 100 | `6.25e−4` | 0.022282 | 0.019516 ± 0.000182 | 0.019931 ± 0.000486 | **1.021** | **+0.80** |
| 0.3 | 0.5 | 100 | 25 | `2.5e−3` | 0.089126 | 0.058614 ± 0.000389 | 0.066533 ± 0.001050 | 1.135 | +7.07 |
| 0.3 | 0.5 | 100 | 100 | `1e−2` | 0.183274 | 0.095577 ± 0.000484 | 0.104906 ± 0.000831 | 1.098 | +9.70 |

(The last three rows were added on 2026-08-10: the original run tested `χ ≠ 0` at one point only,
which could not separate "(H3) fails for correlated legs" from "(H3) fails when the displacement
is large".)

Read this as three separate statements.

* **(H3) is confirmed, to Monte-Carlo accuracy, inside the regime where Theorem 7 is claimed —
  for correlated legs too.** At `Θ = 400` the adiabatic model and the real traded strategy agree
  to `0.9%` (`z = −0.21`) at `χ = 0` and to `2.1%` (`z = +0.80`) at `χ = 0.5`; both are
  statistically indistinguishable from exact agreement. The slow displacement really is
  quasi-static relative to the OU's own cycle, as (H3) asserts.
* **(H3) degrades at short training spans, and in the *un*favourable direction** — the adiabatic
  model *under*-states the loss, by `3.3%` at `χ = 0` and `10–14%` at `χ = 0.5`, all at `Θ = 100`.
  Since the leading-order expansion *over*-states by `58–92%` at those same cells, the net
  leading-order formula remains conservative; but the two errors have opposite signs and must not
  be conflated.
* **The error is governed by `Θ`, not by `λ`** — which is the informative finding, and it is the
  opposite of what the single old `χ ≠ 0` cell suggested. At `χ = 0.5, Θ = 100` the gap is
  `13.5%` at `λ = 2.5e−3` and `9.8%` at `λ = 1e−2`, i.e. it *shrinks* as `λ` grows, while
  dropping to `2.1%` when `Θ` is raised to 400 at small `λ`. So it is not the quasi-static
  approximation failing under a fast wander. The candidate mechanism that fits the sign and both
  orderings is the **start-up transient**: R1 charges the frozen policy its *long-run* rate from
  `t = 0`, whereas the real strategy begins away from the stationary regime of the displaced band,
  a correction of order `1/(κτ)` in the displacement — which is why the `κτ = 25` cell is worse
  than the `κτ = 100` one, and why it bites hardest at `χ = 0.5, Θ = 100` where
  `E[m̂²] = 2·5.69/Θ` makes the displacement largest. That is attempt 1's own §10 open item 4
  (finite trading horizon) resurfacing, amplified by hedge-ratio error, rather than a failure of
  (H3) proper. **It is not disentangled here**, and both readings are recorded in §12.

### 11.7 Theorem 9 — the `τ^{−1/2}` law, measured (`p7_hr_theorem9_mc.py`)

Theorem 9 was, until this run, the only major claim in the note with **no** numerical support: it
is argued from Lévy's downcrossing theorem and the oscillation of Brownian motion. Because it
conditions on the training draw, it can be tested directly: fix `e` (hence the wander volatility
`v = |e|σ_B = d·s`) and fix `Ĥ`, then trade the real threshold strategy on the real contaminated
path `V = X + w`. One simulated path per replication is checkpointed at `κτ = 25 … 6400`, so all
horizons share random numbers; 6000 replications per arm; `c = 0.3`, `κΔ = 0.01`, BGK correction
applied identically. **`d = 0` is attempt 1's setting and is the control.**

| arm | `PnL/τ` at `κτ = 25 → 6400` | fit `A√τ + B` | fit `aτ + b` | log-log slope of `PnL/τ` (tail) | `P(PnL>0)` | worst MtM `25 → 6400` |
|---|---|---|---|---|---|---|
| `d = 0` | 0.3991 → **0.4029** (flat) | max resid **18.0%** | max resid **0.0%** | **+0.0003** | 1.0000 | −1.36 → −2.52 |
| `d = 0.05` | 0.3944 → **0.1423** | max resid **2.6%** | max resid 12.2% | **−0.292** | ≥0.9997 | −1.38 → −5.10 |
| `d = 0.10` | 0.3750 → **0.0786** | max resid **1.0%** | max resid 11.7% | **−0.391** | ≥0.9995 | −1.44 → **−8.38** |

**The control validates the apparatus first.** The `d = 0` arm earns `98.2%` of the oracle rate
`Π̃* = κsΠ*(0.3) = 0.41013` at *every* horizon from `κτ = 25` to `6400` (`0.3991 → 0.4029`), the
missing `1.8%` being the common start-up and discrete-monitoring bias; and `PnL/rev = 1.05`
against `2Ĥ − c̃ = 1.034`. Only then are the contaminated arms read.

* **(9a) confirmed.** `2Ĥ − c̃ = 1.034 > 0` in every arm, `E[PnL]` grows without bound
  (`502.9` at `κτ = 6400` and still rising), and `P(PnL > 0) ≥ 0.9995` everywhere. The sign
  survives.
* **(9b) confirmed.** With hedge-ratio error the cumulative PnL is a clean `A√τ + B` (residuals
  `1.0%` and `2.6%`) and *not* linear in `τ` (residuals `12%`); with `β` known it is exactly
  linear (residual `0.0%`) and `√τ` fails (`18%`). The local log-log slope of `PnL/τ` marches
  monotonically `−0.087 → −0.429` as `κτ` goes `25 → 6400` at `d = 0.10`, i.e. towards `−1/2`
  from above, exactly as a `A√τ + B` law with `B < 0` requires. **The rate does not survive.**
* **(9c) confirmed.** The worst open-position mark-to-market grows as a power of `τ`
  (slope `+0.371` at `d = 0.10`, `+0.276` at `d = 0.05`) while the `d = 0` control is
  essentially flat (`+0.080`, the `O(√log τ)` growth of the maximum excursion of a *stationary*
  process — correctly not a power law). **The drawdown does not survive.**

> **Correction to Theorem 9(b)'s prefactor (2026-08-10).** §10 wrote
> `N(τ) ≍ |e|σ_B√τ/Ĥ`, reading the traversal count straight off Lévy downcrossing for the
> wander. **The `τ^{1/2}` scaling is right; the dependence on `|e|` is inverted.** The data say
> `N` *falls* as `|e|` grows: halving `d` from `0.10` to `0.05` roughly **doubles** `N/√τ`
> (`6.62 → 12.69`). The mechanism the naive reading misses is that the traversals are supplied by
> the **OU's own oscillation** during the time the wander parks the spread near the band, not by
> the wander's own crossings. The occupation time of a driftless BM of volatility `v` in a fixed
> window of width `w` over `[0,τ]` is `≈ w√(2τ/π)/v`, so
> ```
> E[N(τ)]  ≈  ρ*(c) · w_eff · √(2τ/π) / v ,        τ ≫ (Ĥ/v)² ,
> ```
> with `ρ*(c)` the oracle's own traversal rate (measured `0.3514` in the `d = 0` arm) and `w_eff`
> an `O(s)` window width. Solving for `w_eff` from the two arms independently gives
> **`1.672` and `1.602`** — agreeing to `4%`, which is the real confirmation that this, and not
> the published prefactor, is the operating mechanism. Consequences: the asymptotic rate is
> ```
> PnL(τ)/τ  ≈  (2Ĥ − c̃) ρ* w_eff √(2/π) / ( |e|σ_B √τ )  ∝  1/(|e|√τ) ,
> ```
> which is still `→ 0` like `τ^{−1/2}` (so Theorem 9(b) as a *statement* stands, and 9(a), 9(c)
> are untouched), but a *larger* hedge-ratio error lowers the asymptotic rate rather than raising
> the traversal count. This regime is `τ ≫ (Ĥ/v)²` and is disjoint from Theorem 7's
> small-displacement expansion; the two are the first and third rows of §10's three-regime table
> and do not compete.

### 11.8 A channel (H3) omits at `χ ≠ 0`  (verification pass, 2026-08-10)

`p7_hr_adversarial_verify.py` part E2. (H3) is *exactly* right as a decomposition: `X̂ = X − eP^B`
is the **same** OU `(κ, σ, s)` plus a wander, identically, with no change of `κ` or `σ`. (That is
worth saying, because the obvious objection — the traded spread's local quadratic variation is
`σ_eff² = σ² − 2eχσσ_B + e²σ_B²`, so surely it loses a further `Qχ²g₁/(2Θ)` — is **wrong as
stated**: `X̂` is not an OU with volatility `σ_eff`, it is an OU with volatility `σ` plus a
correlated wander, and the two readings disagree even about the sign of the coefficient in
`Var(X̂_t)`.)

What (H3) *does* silently assume is that the wander may be treated as **independent** of the OU's
own excursions. It cannot: `d⟨W, W^B⟩ = χ dt`, so when `χ ≠ 0` the wander is systematically
displaced in the direction of the OU's recent shocks, and the band-crossing rate of *OU + a
correlated wander* differs from that of *OU + an independent wander* at **first order in `e`** —
an object that cannot appear anywhere in Theorem 7, every term of which is `e²`.

Measured by a common-random-number sign test (same OU path, same `W^B`, wander `+v` vs `−v`;
everything in Theorem 7 is invariant under `v → −v`):

| `|v|/s` | `κτ = 16` | `64` | `256` | local-volatility asymptote `2Qχ|v|/σ` |
|---|---|---|---|---|
| 0.10 | `+1.14%` (`z=+6.8`) | `+3.73%` (`z=+37.7`) | `+5.96%` (`z=+121.5`) | `+8.69%` |
| 0.20 | `+7.29%` (`z=+36.3`) | `+11.61%` (`z=+116.0`) | `+10.69%` (`z=+230.2`) | `+17.28%` |

(rate difference as a fraction of the oracle rate, `c = 0.3`, `χ = 0.5`, 60 000 paths per cell.)

Three readings.

* **It is real and it is large in the raw**, up to `230σ`. The two `|v|` rows collapse onto one
  another at matched `ψ := e²σ_B²τ/s² = d²κτ` (`0.42` vs `0.43` at `ψ = 0.64`; `0.67` vs `0.69`
  at `ψ = 2.56`), so the effect is `2Qχ|v|/σ · f(ψ)` with `f` rising from `0` to `1`. At `t = 0`
  it is exactly zero, which is why the **static** channel `ℬ` — a statement about `t = 0` — is
  untouched, and why §11.5 measures `ℬ` correctly in isolation.
* **It vanishes identically at `χ = 0`**, twice over: the wander is then independent of the OU's
  driver, and `E[e] = 0` anyway. Every `χ = 0` result in this note is therefore unaffected.
* **At `χ ≠ 0` it is in the trader's disfavour.** `E[e]` has the sign of `χ` (Remark 1.2), so the
  trader systematically lands on the low-rate side, and the omitted term is
  `≈ Qχ²g₁ f(2Γ₂λ)/(2Θ)`. At `Θ = 400, κτ = 100, χ = 0.5` that is `~1e−4` against a `~2e−2`
  shortfall — invisible, and consistent with §11.6's `z = +0.80`; at `Θ = 100` it is a few tenths
  of a percent, i.e. a real part of the `10–14%` gap §11.6 attributes to the start-up transient.
  **§11.6's attribution is therefore incomplete**: a second mechanism exists, is measured, is
  exactly zero at `χ = 0` (where §11.6 measures only `0–3%`, which a start-up transient alone
  would not explain), and is not in the theory at all. The two are still not disentangled.

Consequence for the headline claim: "the leading-order formula over-states the loss and is
therefore conservative" is established at `χ = 0`. At `χ ≠ 0` it remains true *net* in every cell
measured (the expansion's saturation is much the larger effect), but it is no longer a
one-sided argument, because one of the two errors now has a named mechanism pushing the other way.

---

## 12. Status: what is proven, what is only measured, what is open

Before the list of open items, the honest three-way partition. The scorecard in §0 gives
confidences; this says what *kind* of statement each result is.

**A. Proven, in the ordinary mathematical sense** (given the model of §1 and, where stated,
attempt 1's (H1)–(H2)):

* **Prop 1 / C1** — the limit law of `β̂ − β₀`. A four-line Itô argument; the only inputs are
  classical cointegration asymptotics, used as known.
* **Prop 2 / C2–C4** — `Γ₀, Γ₁, Γ₂` in terms of `g₁…g₅`. Direct expansion plus two exact
  cancellations (both re-derived by hand in the pick-up session).
* **Prop 3** — the five constants. `g₂ = 2` is an exact identity (`S₁u = −2(log L)′`). The other
  four are exact quadratures of closed-form integrands; **seven** mutually independent routes
  agree, the seventh (§11.1) using neither the Karhunen–Loève eigenvalues nor any Monte Carlo.
* **Theorem 4** — `g₄/4 + g₅ = g₂ + g₁`. An explicit antiderivative, and `sympy.simplify` returns
  exactly `0` on an independent implementation. This is a *theorem*, not a numerical coincidence.
* **Cor 4.1** — the tripling `E[m̂²] = 6/Θ` at `χ = 0`. Immediate from Theorem 4.
* **Prop 5 / C5** — the residual-variance deficit. An exact algebraic OLS identity plus Prop 2.
* **Prop 6 / C6** at `χ = 0` — the sampling factor is `φ_μ`, not `φ_s`.
* **Theorem 9 (a) and (c)** — the sign survives, the drawdown does not. One-line arguments from
  attempt 1's Theorem 4 and from the oscillation of Brownian motion.
* **Theorem 9 (b)** *as a scaling statement* — `N(τ) = Θ(√τ)`, hence rate `→ 0`. (Its published
  *prefactor* was wrong and is refuted in §11.7.)

**B. Numerically supported but not proven.** These are the load-bearing gaps; nothing here should
be quoted as a theorem.

* **(H3), the adiabatic hypothesis**, and therefore **Theorem 7, Cor 8, Cor 9** which rest on it.
  (H3) is now *measured* against a direct trading MC rather than merely assumed — error `≤ 1.1%`,
  statistically zero, for `λ ≤ 2.5e−3` at `χ = 0` (§11.6). It is not proved; a homogenisation /
  two-timescale argument on an OU with slowly varying centre looks like the right tool.
* **That `ℬ` and `𝒞` are the exact leading coefficients.** Both are now confirmed *in isolation*
  by driving the relevant expansion parameter over three decades and watching the ratio converge
  to `1.000` (§11.4, §11.5). That is strong evidence, not a remainder bound: no `O(·)` estimate
  for the second-order terms is proved anywhere in this note.
* **The corrected Theorem 9(b) prefactor** `E[N] ≈ ρ*w_eff√(2τ/π)/(|e|σ_B)`. The mechanism is
  identified and the constant `w_eff` is recovered consistently (`1.602`, `1.672`) from two
  independent arms, which is why it is believed; but `w_eff` is *measured*, not computed, and the
  occupation-time argument behind it is heuristic.
* **Prop 6 at `χ ≠ 0`** — not derived at all; the `χ²` channel's `Δ`-dependence is unknown, and
  all `χ ≠ 0` cells are run at `κΔ = 0.05` where any such correction is bounded by `2·10⁻⁴`.
* **(H3) at `χ ≠ 0` is incomplete, not merely unproved** (§11.8, added by the verification pass).
  It omits a channel linear in `e` and proportional to `χ`, measured at up to `230σ`, which makes
  Theorem 7 **under-state** the `χ²` penalty by `≈ Qχ²g₁f(2Γ₂λ)/(2Θ)`. The function `f` is
  measured, not derived. Everything at `χ = 0` is unaffected.

**C. Open** — the list below.

**One caveat that applies to all of A and B.** Everything is conditional on Model M: a *single*
`I(1)` second leg, driftless, with a genuinely cointegrated spread that is exactly OU, and a
trader who knows their own cost `c̃` exactly and freezes `β̂` at time 0. Attempt 1's Remark 4.1
(under-estimating one's own cost is the one failure mode that can flip the *sign*) is untouched
and remains outside all of this.

1. **(H3), the adiabatic hypothesis, is assumed, not proved.** It remains the one load-bearing
   unproved step in Theorem 7. It is now *directly measured* (§11.6) rather than merely assumed:
   at `χ = 0` its error is `≤ 1.1%` (statistically zero) for `λ ≤ 2.5e−3` and `+3.3%` at
   `λ = 1e−2`. But a proof is still missing, and would presumably come from a homogenisation /
   two-timescale argument on the OU with slowly-varying centre, which looks standard but is not
   done here. At `χ = 0.5` the error is also `≤ 2.1%` (`z = +0.80`) once `Θ = 400`. **What is
   *not* resolved is what the residual `10–14%` at `Θ = 100, χ = 0.5` actually is.** §11.6 shows
   it tracks `Θ` and *anti*-tracks `λ`, which points at the **start-up transient** — attempt 1's
   own §10 open item 4, the `O(1/(κτ))` correction from the first cycle not being in the
   stationary regime — amplified by the larger displacement rather than at a failure of the
   quasi-static picture. Separating the two requires a start-up-corrected R1, which is not built
   here. Until it is, Theorem 7 should be read as validated for `Θ ≳ 400`, and treated as an
   upper bound on the achievable rate (i.e. a lower bound on the loss) below that.
2. **The `Δ`-dependence of the `χ²` channel** (Prop 6 is proved only at `χ = 0`).
3. **The second dynamic constant.** `𝒞` is only the leading coefficient, and the law of `𝐄` is
   heavy-tailed (`E[𝐄⁴]/E[𝐄²]² = 4.826` at `χ=0` against `3` for a Gaussian, since
   `E[𝐄⁴] = 3E[1/J²] = 558.5`). The leading term therefore **over-states** the dynamic loss —
   by `5–16%` at `λ = 1e−3`, `15–39%` at `λ = 3e−3` and `41–94%` at `λ = 1e−2` across the four
   `(c, χ)` columns of §11.4 — conservative, i.e. in the trader's favour, but the next
   coefficient is not computed. The static channel saturates the same way and in the same
   direction (§11.5).
4. **A minimax lower bound for the hedge-ratio channel**, the analogue of attempt 1's §8. Almost
   certainly the Engle–Granger two-step is **not** first-order minimax here, which leads to:
5. **Conjecture 11 (the practical payoff).** All the `χ`-dependence traces to a single term, the
   endogeneity bias `χΛ⁺/2` of Prop 1 — precisely what Phillips–Hansen FM-OLS and Stock–Watson
   DOLS are constructed to annihilate. If a first-order-efficient cointegration estimator removes
   it exactly, then `𝐄 → √(1−χ²)ζ/√J` and
   ```
   Γ₁ → 0 ,   Γ₀ → 2(1−χ²) ,   Γ₂ → (1−χ²)g₁ ,   so   ℬ → 2Q(1−χ²)  and  𝒞 → Q g₁(1−χ²)/2 ,
   ```
   i.e. **better than the uncorrelated case**. The reductions (`ℬ` static / `𝒞` dynamic) would be
   `3.13× / 2.53×` at `χ = 0.5`, `12.34× / 9.14×` at `χ = 0.8`, `60.1× / 43.4×` at `χ = 0.95`.
   [*Corrected 2026-08-10: this line previously claimed `24.6×` for the dynamic reduction at
   `χ = 0.8`, which is `2 × 12.34` — the static factor doubled by slip. The correct dynamic factor
   is `Γ₂/((1−χ²)g₁) = 35.414/3.873 = 9.14`.*] Whether that is attainable —
   and whether `2Q(1−χ²)` is the minimax constant — is open, and is the single highest-value
   next step: it is a change of estimator, costs nothing, and the model says it should matter
   more than any other choice in the pipeline.
6. **Rolling re-estimation of `β`.** Any real desk re-estimates. That removes the `τ^{−1/2}`
   decay and converts the problem into a stochastic-control one (when to re-hedge, given that
   re-hedging pays the cost `c̃` and resets the wander). Attempt 1's §10 item 3 asked the same for
   `(κ,μ,σ)`; here it is sharper, because the `κτ/Θ²` term gives an explicit re-estimation
   trigger.
7. **Higher-dimensional cointegration** (`k > 1` regressors): the constants should become traces
   of matrix Brownian functionals, with `g₂ = 2` presumably becoming `2k`. Untested.
8. **The cost model.** `c̃` is held fixed throughout, as in attempt 1. If transaction costs are
   proportional to each leg's notional, then a wrong `β̂` also perturbs the cost by a relative
   `|e|/|β₀|`, contributing at order `1/T` with coefficient `−c·E[|𝐄|]σ/(2D*κσ_B T|β₀|)`, `c = c̃/s` [*factor `c` inserted 2026-08-10: the relative rate change for a relative cost perturbation `δ_c` is `Φ_c·(c̃δ_c/s)/Π* = −cδ_c/(2D*)`, since `Φ_c/Π* = −1/(2D*)`*]. This is
   the **only** non-universal channel found — it depends on `β₀` and `σ/σ_B` — and in the
   realistic regime `σ ≪ σ_B` (a spread much quieter than its legs) it is *smaller* than the
   universal channels by that ratio. Excluded deliberately; flagged for completeness.
9. **Non-Gaussian legs**, and the `π₀ = 1` selection interaction with attempt 1 §9.
10. **The correlated-wander channel of §11.8** — the band-crossing rate of an OU plus a *correlated*
    slow wander, to first order in the wander's volatility. This is the missing piece of Theorem 7
    at `χ ≠ 0`, it is unfavourable, and it is probably the most tractable item on this list: it is a
    one-dimensional first-passage perturbation problem with no estimation theory in it at all.
    Solving it would also settle how much of §11.6's `10–14%` residual is the start-up transient
    (attempt 1's own open item 4) and how much is this.

---

## 13. Artefacts

| script | what it establishes |
|---|---|
| `p7_hr_constants.py` (+ `_results.json`) | `g₁,g₂` from the Nyström KL spectrum; path MC for `g₁…g₅` *(preserved pre-crash)* |
| `p7_hr_constants_exact.py` (+ `_results.json`) | the exact quadrature for `g₁…g₅`; `g₂ = 2`; binomial series for `g₁` *(preserved pre-crash)* |
| `p7_hr_gconstants_verify.py` (+ `_results.json`, `.log`) | six independent routes to `g₁…g₅`; closes the preserved `5.9e−7` gap; **proves Theorem 4**; reversal symmetry `E[Λ⁺/J] = g₁`; the `r`-profile `∫E[W̃(r)²/J]dr = 1` |
| `p7_hr_beta_law.py` (+ `_results.json`, `.log`) | **C1–C6** by exact-transition MC; two prediction bugs in the preserved version fixed |
| `p7_hr_rate_mc.py` (+ `_results.json`, `.log`) | **Theorem 7** semi-exactly (R1, with an OP1 control arm) and by direct trading MC (R2, the (H3) test) |
| `p7_hr_dynamic_channel.py` (+ `_results.json`, `.log`) | the dynamic constant `𝒞` isolated, `λ` swept over 3.5 decades |
| `p7_hr_static_channel.py` (+ `_results.json`, `.log`) | the static constant `ℬ` isolated, `Θ` swept over 3 decades; Theorem 4 measured directly *(written pre-crash, first run 2026-08-10)* |
| `p7_hr_adiabatic_test.py` (+ `_results.json`, `.log`) | **(H3) alone**: the adiabatic model vs a direct trading MC of the same statistic *(written pre-crash, finished 2026-08-10)* |
| `p7_hr_indep_check.py` (+ `_results.json`) | **independent re-derivation**: `g₁…g₅` from a discretised covariance with no KL analytics and no MC; Theorem 4 symbolically in sympy; found the `ℬ` display error *(2026-08-10)* |
| `p7_hr_theorem9_mc.py` (+ `_results.json`, `.log`) | **Theorem 9** by direct trading MC: the `τ^{−1/2}` rate decay and a **power-law** growth of the worst mark-to-market (log-log slopes `+0.276`/`+0.371`, i.e. *below* `√τ` — 9(c) as stated, a.s. unboundedness, is untouched but `√τ` is not the measured exponent), against a `d = 0` control *(2026-08-10)* |
| `p7_hr_tables.py` (+ `_results.json`, `.log`) | the constant tables, `ℬ/𝒜` bounds, break-even spans, frozen-hedge horizons, worked calibrations |
| `p7_hr_adversarial_verify.py` (+ `_results.json`) | **adversarial verification pass**: symbolic Isserlis for a general bivariate normal, 50-dps re-quadrature on a different partition, fresh Simpson path MC, fresh OU+OLS training MC, Theorem 9 on four wander levels, the §11.8 sign test, the self-protection margin scan *(2026-08-10, imports nothing from any other module here)* |

## 14. Citation position

No literature search was repeated for this attempt beyond attempt 1's §11; the relevant fact
recorded there stands: **Holý–Černý (2022) §5.3 is the only place the hedge-ratio problem is
raised, and it raises it as a warning with no analysis** ("could lead to non-stationarity …
unbounded losses"), while their Assumption 4 is literally titled *"(no need to handle errors from
econometric estimates)"*. The cointegration-econometrics side of Prop 1 (super-consistency, the
`∫W̃dW/∫W̃²` limit law, the endogeneity bias) is entirely classical — Phillips–Durlauf, Stock
(1987), Phillips–Hansen — and is used here as known input, not claimed. **What is new is the
composition**: routing that limit law through attempt 1's isotropic-curvature loss surface to get
a profit-rate constant, the five Brownian constants, the identity of Theorem 4, and the
separation into a same-order static channel and a new `τ/T²` dynamic one.

**Related work found by the verification pass (2026-08-10), neither of which touches the result
but both of which belong here.**

* **Clegg & Krauss (2018), *Quantitative Finance* 18(1) 121–138, "Pairs trading with partial
  cointegration."** *Partial cointegration* is exactly the structure of the traded object under
  hedge-ratio error: a mean-reverting component **plus a random walk**, i.e. `X̂ = X − eP^B`. They
  give a state-space MLE, a likelihood-ratio test and an R package (`partialCI`), and they use the
  random-walk share as a *pair-selection* criterion. Theorem 9 here is, in effect, the trading
  theory of a partially cointegrated spread whose random-walk share is **induced by estimation
  error** rather than intrinsic — and their "proportion of variance attributable to mean
  reversion" is the natural estimator of this note's `e²σ_B²τ/s²`, whose expectation Theorem 7
  predicts to be `2Γ₂κτ/Θ²`. That makes it the single most directly testable prediction in this
  note. What they do not have: any profit-rate expansion, any `1/T` law, and no separation of
  induced from intrinsic random-walk share.
* **The NYCU / *Computational Economics* line** (Comp. Econ. 64(5) 2717–2745, 2024, "Improving
  Cointegration-Based Pairs Trading Strategy with Asymptotic Analyses and Convergence Rate
  Filters"; and its 2024 RQFA and 2025 Comp. Econ. companions). These replace the training-window
  *sample* mean by an **asymptotic mean** around which the VECM portfolio actually oscillates, and
  report that the resulting thresholds are materially better. Mechanically that is the same
  "endpoint contamination" phenomenon as `ν₀` — the reason the centre of the band is wrong is that
  the estimated relation is anchored to the window, not to the level the spread will revert to
  after it. But it is a deterministic correction: no variance, no rate in `T`, no cost dependence,
  no hedge-ratio-error channel, and no profit-rate constant.

Six fresh searches (hedge-ratio/cointegrating-vector estimation error × pairs trading × profit
rate / break-even / plug-in, plus arXiv 2026 sweeps) returned nothing containing an
estimation-error expansion of the profit rate under hedge-ratio error. **The novelty claim above
stands.**
