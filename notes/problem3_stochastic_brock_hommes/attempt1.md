# Problem 3, Attempt 1 — Ergodicity and tail behavior of the stochastic Brock–Hommes model

Status: WORKING NOTE (attempt, pre-verification). 2026-08-02.
Target: survey OP3 (`papers/multiagent_statmech_survey.md` §4): for the noisy Brock–Hommes
(1998) model at finite intensity of choice, (a) existence/uniqueness of a stationary
distribution, (b) geometric ergodicity, (c) reduction to a Kesten-type stochastic recurrence
equation (SRE) with a provable power-law tail index as a function of the intensity of choice β.

Honest headline before the details:

- For the **canonical** noisy BH98 two-type model (dollar-profit fitness), parts (a) and (b)
  are **resolved here with a sharp dichotomy**: geometric ergodicity for `g < R²`, and
  non-existence of any stationary distribution (transience) for `g > R²` — for *every* β > 0.
  Part (c) has a **proven negative answer**: in the entire ergodic regime the stationary tails
  are lighter than every exponential, so the canonical noisy BH98 model **cannot** produce
  power-law tails, at any β. The Kesten mechanism is structurally disabled by the model's own
  fitness feedback.
- For a **minimally modified** BH-type model (bounded/ordinal fitness + a common taste shock
  in the discrete-choice switching — both with economic precedent, both flagged explicitly as
  modifications), the Kesten program **works**: the model reduces exactly, along large
  excursions, to an IID-coefficient SRE; ergodicity holds iff a computable Lyapunov exponent
  γ(β) < 0; and there is a computable tail index κ(β) solving `E[A(β)^κ] = 1`, decreasing in β
  from +∞ toward an explicit limit `κ_∞ = log(1/p)/log(g/R)`. The tail claim is proven modulo
  one explicitly-stated transfer lemma (L2 below) whose proof is sketched but not fully
  written; simulations match the predicted κ(β) closely (§9).

Everything is labeled: PROVEN (full argument written here), PROVEN-MODULO (argument complete
except an explicitly identified lemma or bookkeeping step, with the gap stated), SKETCH
(strategy with key estimate, not a proof), OPEN.

---

## 0. Relation to prior literature (verification log)

Searched 2026-08-01/02 (see survey for the broader map). Directly relevant prior work:

- Brock & Hommes, *JEDC* 1998 (BH98): deterministic skeleton only; local bifurcation theory
  plus numerics. No stochastic theory.
- Chiarella, He & Zheng, *JEDC* 35 (2011) 148–162, "An analysis of the effect of noise in a
  heterogeneous agent financial market model": continuous-time variant, stochastic
  (P-)bifurcation analysis of stationary *measures*, largely numerical; no discrete-time BH98
  ergodicity theorem, no tail theorem.
- Föllmer, Horst & Kirman, *J. Math. Econ.* 2005: rigorous ergodicity for interacting-agent
  pricing, but switching is *not* fitness-based (no realized-profit feedback) — exactly the
  feature that makes BH98 hard, and the feature this note handles.
- Kesten (*Acta Math.* 1973), Goldie (*Ann. Appl. Probab.* 1991), Buraczewski–Damek–Mikosch
  (Springer 2016) [BDM]: the SRE tail machinery; never, as far as my searches show, connected
  to fitness-switching asset-pricing models. de Saporta (*SPA* 115, 2005) and Roitershtein
  (*Ann. Appl. Probab.* 17, 2007) extend Kesten to Markov-modulated coefficients (used in §8).
- Empirical BH estimations (Boswijk–Hommes–Manzan and successors) *assume* stationarity of the
  noisy model. No published proof of that assumption was found. Theorems A/B below are, to my
  knowledge, the first to settle when it actually holds for the canonical specification.

I did not find any prior theorem on (a), (b), or (c) for the discrete-time noisy BH98 model.
This is consistent with the survey's assessment ("stochastic versions are essentially unproven
territory"). Novelty should still be treated as provisional until the adversarial-verification
pass (ROADMAP step 2) re-searches independently.

---

## 1. The canonical model (Model D), precisely specified

Two belief types about the deviation `x_t = p_t − p*` of the price from the (constant)
fundamental `p* = ȳ/r`. Gross return `R = 1 + r > 1`. All randomness is defined on a common
probability space; `(ε_t)` and (in Model N) `(η_t)` are independent IID sequences.

**Beliefs** (BH98 conventions; forecasts at date t use information through `t−1`):
- Type 1, fundamentalists: `f_{1,t} = 0`, at per-period information cost `C ≥ 0`.
- Type 2, trend chasers: `f_{2,t} = g·x_{t−1}`, `g > 0`, cost 0.

**Pricing** (mean–variance demand, risk aversion `a`, perceived conditional variance `σ²`,
zero outside supply, market clearing; noise-trader/supply shock `ε_t`):

    x_t = (1/R) · n_{2,t} · g · x_{t−1} + ε_t                                   (1)

**Fitness** = realized dollar excess profit of the position held from `t−1` to `t`
(demand `z_{h,t−1} = (f_{h,t−1} − R x_{t−1})/(aσ²)`):

    π_{h,t} = (x_t − R x_{t−1}) · (f_{h,t−1} − R x_{t−1}) / (aσ²),
    U_{1,t} = π_{1,t} − C,     U_{2,t} = π_{2,t}.

**Switching** (discrete choice, intensity of choice `β ≥ 0`), using the most recently
realized fitness:

    n_{2,t+1} = exp(β U_{2,t}) / [exp(β U_{1,t}) + exp(β U_{2,t})] = G(β φ_t),   (2)
    G(z) := 1/(1+e^{−z}),
    φ_t := U_{2,t} − U_{1,t} = (x_t − R x_{t−1}) · g x_{t−2} / (aσ²) + C.        (3)

(The forecast difference is `f_{2,t−1} − f_{1,t−1} = g x_{t−2}`; the `R x_{t−1}` parts of the
two demands cancel in the difference. This is the standard BH98 two-type reduction; the
deterministic skeleton of (1)–(3) is the well-known third-order map of BH98 §4 / Hommes 2013
Ch. 6. If BH98's exact table uses a lag convention shifted by one in the fitness, nothing
below changes — only the constants in the proofs.)

**The Markov chain.** With `ρ := g/R` and state `S_t := (x_t, x_{t−1}, x_{t−2}) ∈ ℝ³`:

    x_{t+1} = A_{t+1} · x_t + ε_{t+1},      A_{t+1} := ρ · G(β φ_t) ∈ (0, ρ),    (4)

with `φ_t` the deterministic function (3) of `S_t`. `S_{t+1} = (x_{t+1}, x_t, x_{t−1})` is a
time-homogeneous Markov chain on ℝ³. Equation (4) *looks* like an SRE
`X_{t+1} = A_{t+1} X_t + B_{t+1}`, but the coefficient `A_{t+1}` is an **endogenous** function
of the state — not IID, not exogenously modulated. That is the whole difficulty of OP3.

**Assumption (A1)** (noise): `ε_t` IID with a density `h_ε` that is continuous and strictly
positive on ℝ, and `E[e^{s|ε|}] < ∞` for all `s > 0` (e.g. Gaussian). Symmetry of `h_ε` is
*not* needed except where noted.

**Assumption (A2)** (parameters): `R > 1`, `g > 0`, `β ≥ 0`, `C ≥ 0`, `aσ² > 0`.

Remark (noise placement). (1) injects noise in the pricing equation (noise traders /
stochastic supply — the specification used by the empirical BH literature). BH98's own
convention computes fitness from the deviation expression (3) without an extra noise term;
if one also carries the pricing noise into realized profits, `φ_t` acquires a perturbation
`ε̃_t · g x_{t−2}/(aσ²)` of size `O(|ε̃| · |x|)`. All results below survive this (the decisive
terms in the proofs are of size `x²` and the perturbation is `O(x^{3/2})` on the relevant
events); I flag each use. Dividend noise added to fundamentals likewise only changes `ε`'s
distribution. So "noise on fundamentals, on switching, or both" from the problem statement is
covered: Model D has market/fundamental noise; Model N (§6) adds switching noise.

---

## 2. Toolbox: exact statements used

**(T1) Drift criterion for V-geometric ergodicity** (Meyn & Tweedie, *Markov Chains and
Stochastic Stability*, 2nd ed., Thm 15.0.1 + Ch. 15; "(V4)"): Let `Φ` be ψ-irreducible and
aperiodic, `V : X → [1, ∞]` finite somewhere. Suppose there exist a petite set `C`, constants
`λ < 1`, `b < ∞` with

    P V (x) ≤ λ V(x) + b·1_C(x)   for all x.

Then `Φ` is positive Harris recurrent with unique invariant probability π, `π(V) < ∞`, and
there are `ϱ < 1`, `M < ∞` with `‖P^n(x,·) − π‖_V ≤ M ϱ^n V(x)` (V-uniform ergodicity).

**(T2) m-step drift transfer** (standard; e.g. MT Ch. 19 arguments): if `P^m V ≤ λ V + b`
with `V ≥ 1`, `λ < 1`, and `P^j V < ∞` pointwise for `j < m`, then
`W := Σ_{j=0}^{m−1} λ^{−j/m} P^j V` satisfies `P W ≤ λ^{1/m} W + b λ^{−(m−1)/m}`, `W ≥ V`,
and `{W ≤ l} ⊂ {V ≤ l}`. So a drift for the m-skeleton yields (V4) for the chain with the
Lyapunov function W. *Proof*: `P W = Σ_{j=1}^{m} λ^{−(j−1)/m} P^j V
= λ^{1/m}[Σ_{j=1}^{m−1} λ^{−j/m} P^j V] + λ^{−(m−1)/m} P^m V
≤ λ^{1/m}[W − V] + λ^{−(m−1)/m}(λ V + b) = λ^{1/m} W + (λ^{1/m} − λ^{1/m})V + b λ^{−(m−1)/m}.` ∎

**(T3) Recurrence/transience dichotomy** (MT Thm 8.0.1; Thm 9.0.1): a ψ-irreducible chain is
either recurrent or transient; a recurrent chain is Harris recurrent on a full absorbing set
H, and from every `x ∈ H` every set of positive ψ-measure is visited infinitely often a.s.
Consequently: if from *every* state the event {`|x_t| → ∞`} has positive probability, no
invariant probability measure exists.

**(T4) Kesten–Goldie theorem** (Kesten 1973; Goldie 1991 Thm 4.1; BDM Thm 2.4.4). Let
`(A, B)` be IID pairs (A, B may be dependent within a pair), `A > 0` a.s., and suppose:
  (G1) `E[log A] < 0`;
  (G2) there is `κ > 0` with `E[A^κ] = 1`;
  (G3) `E[A^κ log⁺ A] < ∞` and `E[|B|^κ] < ∞`;
  (G4) the law of `log A` is non-arithmetic, and `P(A x₀ + B = x₀) < 1` for every `x₀`.
Then the SRE `Y_{t+1} = A_{t+1} Y_t + B_{t+1}` has a unique stationary law `Y`, and

    P(Y > t) ~ c₊ t^{−κ},   P(Y < −t) ~ c₋ t^{−κ},   c₊ + c₋ > 0.

If additionally the law of `(A,B)` is symmetric under `B ↦ −B`, then `c₊ = c₋ > 0`.

**(T5) Markov-modulated Kesten** (de Saporta, *SPA* 2005, finite driving chain; Roitershtein,
*AAP* 2007, and Collamore, *AAP* 2009, more general): for
`Y_{t+1} = a(Δ_t, η_{t+1}) Y_t + B_{t+1}` with `(Δ_t)` a finite irreducible aperiodic Markov
chain, `a > 0`, under non-arithmeticity, moment conditions, and the spectral condition that
the Perron root `ϱ(M_κ)` of the tilted matrix `M_κ(δ, δ') := E[a(δ,η)^κ ; Δ' = δ']` equals 1,
the stationary tail is `~ c(δ) t^{−κ}`. (Used only in §8; hypotheses checked there at
proposition level, not re-derived.)

---

## 3. Theorem A (Model D, PROVEN): geometric ergodicity for g < R²

> **Theorem A.** Assume (A1), (A2), `β > 0`, and `0 < g < R²`. Then the chain (4) is
> ψ-irreducible, aperiodic, positive Harris recurrent with a unique invariant probability π,
> and V-uniformly (hence geometrically) ergodic for the Lyapunov functions built in the proof.
> Moreover `E_π[e^{s|x|}] < ∞` for every `s > 0`.
>
> For `β = 0` the chain is the linear AR(1) `x_{t+1} = (ρ/2)x_t + ε`, ergodic iff `g < 2R`.
> For `g < R` (any `β ≥ 0`) one-step contraction gives the same conclusions trivially.

Note `R² < 2R` (as `R < 2`), so for β > 0 the binding threshold is `g = R²`. Economically:
`g < R²` iff a pure-chartist bubble `x_t ≈ ρ x_{t−1}` grows *slower* than the risk-free
gross rate — so riding it loses money relative to bonds. That loss is the stabilizer.

### 3.1 Lemma 1 (irreducibility; PROVEN)

The 3-step transition kernel has a jointly continuous, strictly positive density: given
`S₀ = (x₀, x₋₁, x₋₂)`, writing `F(S) := ρ G(βφ(S)) · x` for the deterministic part,

    p₃(S₀; y₁, y₂, y₃) = h_ε(y₁ − F(S₀)) · h_ε(y₂ − F(y₁, x₀, x₋₁)) · h_ε(y₃ − F(y₂, y₁, x₀)),

positive and continuous by (A1) and continuity of F. Hence the chain is
Lebesgue-ψ-irreducible and aperiodic, and every compact set is small (minorize by
`inf_{S₀∈K} p₃ > 0` times Lebesgue measure on a unit cube). ∎

### 3.2 The key structural fact

For `g < R²`, i.e. `ρ < R`, define the **gap** `κ₀ := R − ρ > 0`. From (4),

    x_{t+1} − R x_t = (A_{t+1} − R) x_t + ε_{t+1},   with  A_{t+1} − R ∈ (−R, −κ₀].     (5)

So **whenever `|x_t|` is large, the next realized excess return is large and of the opposite
sign to `x_t` — deterministically, regardless of the fractions**. Combined with (3), whose
"position size" factor is the *twice-lagged* deviation, any path that stays large and
sign-aligned for two steps hands the chartists a realized relative loss of order `x²`, which
the logit (2) converts into `n_2 ≤ exp(−β·Θ(x²))`. That is the collapse mechanism. The rest
is bookkeeping, done carefully once:

### 3.3 Collapse Lemma (PROVEN)

Fix parameters as in Theorem A and any `s > 0`. There exist constants
`γ ∈ (0,1), η₀ ∈ (0,1), K, c, C_s > 0` (depending on `R, g, β, C, aσ², s` only) such that for
every `S₀` with `M := |x₀| ≥ K`:

    E[ e^{s|x₃|} | S₀ ] ≤ C_s e^{s θ M},     with  θ := max(ρ²γ + 3ρ²η₀, 2η₀) < 1/4.   (6)

*Proof.* Choose `γ` with `ρ²γ < 1/8` and then `η₀ < min(γ/4, κ₀γ/2, 1/24ρ²)`. Work on the
good-noise event `E := {|ε_j| ≤ η₀ M, j = 1,2,3}`; by (A1),
`P(E^c) ≤ 3 e^{−t η₀ M} E e^{t|ε|}` for every `t`, and on `E^c` we still have the a priori
bound `|x₃| ≤ ρ³M + ρ²|ε₁| + ρ|ε₂| + |ε₃|`, so by Cauchy–Schwarz
`E[e^{s|x₃|} 1_{E^c}] ≤ e^{sρ³M} (E e^{2s(ρ²|ε₁|+ρ|ε₂|+|ε₃|)})^{1/2} (3e^{−tη₀M} Ee^{t|ε|})^{1/2} ≤ 1`
for `M ≥ K` once `t` is fixed with `t η₀ > 2sρ³` — this uses all-order exponential moments
from (A1). On `E`, split:

*Case 1 (collapse at step 1):* `|x₁| ≤ γM`. Then `|x₂| ≤ ργM + η₀M`,
`|x₃| ≤ ρ²γM + (ρ² + ρ + 1)η₀M ≤ θM`. Done.

*Case 2 (no collapse):* `|x₁| > γM`. Since `x₁ = A₁x₀ + ε₁` with `A₁ > 0` and
`|ε₁| ≤ η₀M < (γ/2)M`, necessarily `sign(x₁) = sign(x₀)` and `A₁ ≥ γ − η₀ > 0`. By (5),

    x₂ − R x₁ = (A₂ − R)x₁ + ε₂,  so  |x₂ − Rx₁| ≥ κ₀γM − η₀M ≥ (κ₀γ/2)M,
    sign(x₂ − Rx₁) = −sign(x₁) = −sign(x₀).

Then the step-3 fitness (3) is
`φ₂ = (x₂ − Rx₁)·g x₀/(aσ²) + C ≤ −(κ₀γ/2)(g/aσ²) M² + C =: −c₂M² + C`, so

    A₃ = ρG(βφ₂) ≤ ρ e^{βC} e^{−βc₂M²},
    |x₃| ≤ A₃|x₂| + |ε₃| ≤ ρ³ M e^{βC−βc₂M²} + η₀M ≤ 2η₀M ≤ θM     for M ≥ K.

(The sub-case `|x₂| ≤ (whatever)` needs no separate treatment: only the bounds
`|x₂| ≤ ρ|x₁| + η₀M ≤ ρ²M + ρη₀M + η₀M` and `|x₂ − Rx₁| ≥ κ₀|x₁| − η₀M` were used, and both
hold always. Note step 2's coefficient `A₂` was never restricted — the argument does not care
what the fractions do at step 2.) Combining cases with the `E^c` bound gives (6). ∎

If fitness carries the realized pricing noise (Remark §1), `φ₂` acquires `O(η₀M·M)` slack;
`c₂` shrinks but the sign and the `M²` scale are unchanged for `η₀` small. Robust.

### 3.4 Proof of Theorem A

Fix `s > 0`. Take `δ > 0` with `δρ² + δ²ρ < 1/4` and set

    V(S) := exp( s(|x₀| + δ|x₋₁| + δ²|x₋₂|) )  ≥ 1.

*Drift for the 3-skeleton.* Let `M = |x₀|`.
(i) If `M ≥ K`: `|x₂| ≤ ρ²M + (ρ+1)η₀M + (E^c-terms)`, `|x₁| ≤ ρM + η₀M + …`, so with the
Collapse Lemma and Hölder (splitting the three factors of
`e^{s|x₃|} e^{sδ|x₂|} e^{sδ²|x₁|}` — each estimated as in §3.3, noise factors bounded by
`E e^{3sδ(·)|ε|}`-type constants):

    E[V(S₃) | S₀] ≤ C'_s · exp( s(θ + δρ² + δ²ρ)M ) ≤ C'_s e^{sM/2}
                  ≤ λ V(S₀)  whenever  M ≥ K' ≥ K,   λ := C'_s e^{−sK'/2} < 1,

choosing `K'` large (`V(S₀) ≥ e^{sM}`).
(ii) If `M < K'` but `δ|x₋₁| + δ²|x₋₂| ≥ K''`: the lagged coordinates leave the state in ≤ 2
steps and every new coordinate is bounded by `ρ³K' + noise`, so `E[V(S₃)|S₀] ≤ C_{K'}`,
which is `≤ λV(S₀)` once `K''` is large.
(iii) On the remaining compact set `E[V(S₃)|S₀]` is bounded (A bounded, (A1)).
Hence `P³V ≤ λV + b·1_{compact}` globally, with the compact small by Lemma 1. `P^jV < ∞`
pointwise for j = 1, 2 (same crude bounds). By (T2) + (T1), the chain is V-uniformly ergodic
with `π(W) < ∞`, hence `π(V) < ∞`, i.e. `E_π e^{s|x|} < ∞`. As `s > 0` was arbitrary, all
exponential moments of π are finite. `β = 0` and `g < R` cases: linear AR(1) / one-step
contraction, classical. ∎

**Corollary C (no fat tails; PROVEN).** For every `β > 0`, `g < R²`: the stationary law of
`x` (and hence of returns `x_t − x_{t−1}`) satisfies `P_π(|x| > M) ≤ C_s e^{−sM}` for every
s. In particular the tails are lighter than every exponential; **no power law, no regular
variation, at any intensity of choice.** The same holds trivially for β = 0, g < 2R.

**Diagnosis of why Kesten fails.** (4) *is* an SRE with `P(A > 1) > 0` (when `g > R`), and
one might hope for Kesten tails. But (G1)–(G4) require the coefficient process to be
independent of the level. Here `A_{t+1} ≤ ρ e^{βC} e^{−βc|x-recent|²}` along the tail-relevant
(sign-aligned, large) trajectories: the multiplicative noise is *extinguished quadratically in
the level* by the dollar-fitness feedback. Multiplicative amplification self-terminates at
`|x| ≈ x* ≈ sqrt((C + O(1/β)) aσ² / (g κ₀))`; beyond that, only additive noise remains, and
(A1) makes those tails light. The failure is structural, not technical.

---

## 4. Theorem B (Model D, PROVEN): no stationary distribution for g > R²

> **Theorem B.** Assume (A1), (A2), `β > 0`, and `g > R²`. Then from **every** initial state,
> `P(|x_t| → ∞) > 0`; the chain is transient and admits **no** invariant probability measure.

*Proof.* Now `ρ > R`; set `κ₁ := ρ − R > 0` and `q := R + κ₁/2 ∈ (R, ρ)`. Define the bubble
cone `C_M := { x₀ ∈ [M, 2M], x₋₁ ∈ [x₀/ρ, x₀/q], x₋₂ ∈ [x₋₁/ρ, x₋₁/q] }` (nonempty, open).

*Escape from the cone.* Claim: on `C_M` with `M` large, the event
`Ω* := {q x_j ≤ x_{j+1} ≤ 2ρ x_j for all j ≥ 0}` has positive probability. Note the cone
gives `q x_{j−1} ≤ x_j ≤ 2ρ x_{j−1}` also for `j = 0, −1`. Inductively, suppose these ratio
bounds hold up to index j, and `x_j ≥ M q^j / (2ρ)²`. Then
`x_j − R x_{j−1} ≥ (q − R)x_{j−1} = (κ₁/2)x_{j−1} ≥ (κ₁/4ρ) x_j > 0` and
`x_{j−2} ≥ x_j/(2ρ)² > 0`, so by (3)

    φ_j ≥ (κ₁/2) x_{j−1} · g x_{j−2}/(aσ²) ≥ c₃ x_j²,     c₃ := κ₁ g/(16 ρ³ aσ²) > 0
    A_{j+1} ≥ ρ G(β c₃ x_j²) ≥ ρ (1 − e^{−βc₃x_j²}).

For `x_j ≥ K₁(β)` this gives `A_{j+1} ≥ q + κ₁/4` (recall `ρ = q + κ₁/2`), hence
`q x_j ≤ x_{j+1} ≤ (ρ + κ₁/4) x_j ≤ 2ρ x_j` provided `|ε_{j+1}| ≤ (κ₁/4) x_j`. Since
`x_j ≥ Mq^j/(2ρ)²` grows geometrically and `E|ε| < ∞`,
`Σ_j P(|ε| > (κ₁/4)Mq^j/(2ρ)²) < ∞` and is `< 1` for `M` large, so `P(Ω*) > 0`. On `Ω*`,
`x_t ≥ M q^t/ρ² → ∞`: the unit ball is visited finitely often.

*Globalization.* By Lemma 1 (which used only (A1), valid for any g), from every state the
chain enters `C_M` in 3 steps with positive probability. Hence `P_x(|x_t| → ∞) > 0` for all x.
If an invariant probability π existed, the chain would be positive, hence recurrent, hence
Harris on a full absorbing set H (T3), from which every positive-Lebesgue set is visited
infinitely often a.s. — contradicting the escape probability at every state. ∎

**The β-discontinuity.** For `g ∈ (R², 2R)` the model is geometrically ergodic at `β = 0`
(AR(1) coefficient `ρ/2 < 1`) yet transient for **every** `β > 0`: an arbitrarily small
intensity of choice destroys stability. The fitness feedback is destabilizing in this band
(chartists *profit* along bubbles when `g > R²`, so switching reinforces them), and
stabilizing for `g < R²` (Theorem A). The boundary case `g = R²` is OPEN (the gap κ₀
degenerates; presumably null-recurrent-or-transient depending on finer structure, cf. unit
root). Amusing calibration note: BH98's classic example `g = 1.2, R = 1.1` sits just inside
the ergodic region (`R² = 1.21`); published estimated intensity-of-choice models should be
checked against `g < R²` — estimation *assumes* the stationarity that Theorem B can revoke.

**Answer to OP3(a)–(c) for the canonical model.** (a)+(b): sharp dichotomy at `g = R²`,
proven, all β > 0. (c): provably NO — there is no parameter regime of the canonical noisy
BH98 model with a stationary power law. Numerically observed "fat tails" in such simulations
must be transients, near-`R²` pre-asymptotics, or artifacts of other specification choices.
This sharpens the survey's suspicion (§3 there): the folk claim "BH switching + noise ⇒ fat
tails" is false as stated for the canonical specification.

---

## 5. Interlude: what structural feature would restore Kesten tails?

The proof of Corollary C isolates the culprit: **fitness measured in dollar profits scales
quadratically in the deviation** — position size `∝ x` times price move `∝ x` — so the logit
sees `±βx²` and saturates, killing (`g < R²`) or freezing (`g > R²`) the multiplicative noise
exactly where tails are made. For Kesten tails one needs the coefficient process to remain
*non-degenerately random, level-independently*, along large excursions, with `E log A < 0 <
P(A > 1)`. That dictates the minimal modification: make the fitness *scale-free in the
deviation* (bounded / ordinal / risk-normalized), and keep genuine randomness in the switching
itself. Both ingredients have independent economic standing:

- **Ordinal (sign) fitness**: agents switch on *which strategy has recently been winning*,
  not by how many dollars — rank-based imitation is standard in the behavioral/imitation
  literature, and any bounded monotone transform of relative profits (e.g. profits normalized
  by a recent-realized-variance risk estimate, cf. the risk-adjusted fitness already used by
  Gaunersdorfer–Hommes for volatility clustering) has the same large-|x| effect. The sign
  specification is the cleanest member of this class; the smooth-bounded class is discussed
  in §8.
- **Common taste shock in the discrete choice**: the logit itself is the aggregate of IID
  Gumbel idiosyncratic utility shocks (Brock–Durlauf discrete choice); a *common* component
  η_t of the utility shock does not average out and appears inside G as an aggregate
  "sentiment" shock. This is precisely "noise in trader switching decisions" from the problem
  statement, and it is the mathematical carrier of DSSW-style noise-trader risk.

These are modifications of BH98 — flagged as such. The point of §3–4 is that *some*
modification is provably necessary, which converts what would be an ad-hoc choice into a
diagnosed one.

---

## 6. Model N, precisely specified

State `S_t = (x_t, x_{t−1}, x_{t−2})`; parameters `R > 1`, `g ∈ (R, R²)` (so `1 < ρ < R`;
the case `g > R²` is §8), `β > 0`, ordinal-fitness scale `d > 0`, chartist net attractiveness
`c₀ ∈ ℝ` (e.g. fundamentalists' information cost), noise (A1) for ε plus:

**Assumption (A3)**: `η_t` IID, independent of `(ε_t)`, with density positive on all of ℝ and
`E|η| < ∞` (Gaussian used in numerics).

    D_t := sign( (x_t − R x_{t−1}) · x_{t−2} ) ∈ {−1, 0, +1}                     (7)
    n_{2,t+1} = G( β( d·D_t + c₀ + η_{t+1} ) )                                   (8)
    x_{t+1} = ρ · n_{2,t+1} · x_t + ε_{t+1}.                                     (9)

(7) is the sign of the BH98 relative-profit difference (3) (the factor `g/(aσ²) > 0` does not
affect the sign; ties `D=0` are a null set under any continuous state distribution and any
convention works). Define the two coefficient distributions

    A^− := ρ G(β(c₀ − d + η)),      A^+ := ρ G(β(c₀ + d + η)),      (η ~ law of η_t)

and

    Λ^−(s) := log E[(A^−)^s],   γ(β) := (Λ^−)'(0) = log ρ + E[ log G(β(c₀ − d + η)) ].   (10)

`Λ^−` is convex, `Λ^−(0) = 0`, slope `γ(β)` at 0, and `Λ^−(s) → ∞` (since
`P(A^− > 1) = P(η > d − c₀ + β^{−1} log(R/(g−R))) > 0` by full support and `ρ > 1`). Hence:

> if `γ(β) < 0`, there is a **unique** `κ = κ(β) > 0` with `E[(A^−)^κ] = 1`.          (11)

### 6.1 Freezing Lemma (PROVEN)

Say `S_t` is **L-mature** if `min(|x_t|, |x_{t−1}|, |x_{t−2}|) ≥ L` and
`sign(x_t) = sign(x_{t−1}) = sign(x_{t−2})`. Since `A ≤ ρ < R` always (this is where
`g < R²` enters), (5) holds verbatim for Model N, so on any L-mature state with
`|ε_t| < κ₀ L`:

    sign(x_t − R x_{t−1}) = −sign(x_{t−1}),   hence   D_t = −sign(x_{t−1})·sign(x_{t−2}) = −1.

**Along mature excursions the chain (9) coincides exactly with the IID-coefficient SRE**

    Y_{t+1} = A^−_{t+1} Y_t + ε_{t+1},      A^−_{t+1} = ρG(β(c₀ − d + η_{t+1})).    (12)

No approximation: equality of coefficients on an explicit event, with the complementary event
requiring a noise draw of size `κ₀L`. Economically: bubbles under `g < R²` are runs during
which chartists visibly underperform (`D = −1`) yet keep or regain market share purely
through favorable sentiment draws `η > d − c₀ + O(1/β)` — mispricing sustained by
noise-trader sentiment against realized losses. The tail index κ(β) in (11) is exactly the
Cramér-type balance point of this tug-of-war.

---

## 7. Theorems D, D', E: ergodicity dichotomy and the tail index

> **Theorem D (PROVEN).** Model N with (A1), (A3), `g ∈ (R, R²)`, `β > 0` and `γ(β) < 0` is
> ψ-irreducible, aperiodic, positive Harris, V-geometrically ergodic for
> `V(S) = 1 + |x₀|^s + a₁|x₋₁|^s + a₂|x₋₂|^s` (suitable small `s > 0`, weights `a_i > 0`).

*Proof.* Lemma 1 applies verbatim (coefficient in (0, ρ), (A1)). Drift for the m-skeleton,
`m` chosen below; let `M = |x₀| ≥ K` and fix `s ∈ (0, 1]` small enough that
`Λ^−(s) < 0` (possible by `γ(β) < 0`). Set thresholds `γ_j := γ ρ^{−(m−j)}`, `j = 1..m`, and
the good-noise event `E = {|ε_j| ≤ η₀ γ₁ M, ∀j ≤ m}` (constants `γ, η₀` as in §3.3, plus
`η₀ < κ₀γ₁/2`; `P(E^c)` handled exactly as in §3.3 with polynomial moments — only
`E|ε|^{2}` and Markov needed now).

*Collapse branch* `B_j` (first `j ≤ m` with `|x_j| ≤ γ_j M`): afterwards
`|x_m| ≤ ρ^{m−j}γ_j M + Σ_i ρ^{m−i}|ε_i| = γM + O_{L^s}(1)`, contributing
`≤ γ^s M^s + C_m`.

*No-collapse branch:* `|x_j| > γ_j M` for all `j ≤ m`. As in §6.1, signs are preserved
(`|x_j| > γ_j M > |ε_j|/…`), so for every `j ≥ 2` the triple `(x_j, x_{j−1}, x_{j−2})` is
sign-aligned with all entries `≥ γ_j M`… except that `x₋₁, x₋₂` (the *initial* lags) may be
arbitrary — which affects only `D₀, D₁`, i.e. only `A₁, A₂`. For `j ≥ 2`, `D_j = −1` exactly,
so `A_{j+1} = A^−_{j+1}`. Pointwise, `A_j ≤ Â_j := ρG(β(c₀ + d + η_j))` always (G monotone).
Hence on this branch

    Π_{j=1}^m A_j^s ≤ Â₁^s Â₂^s Π_{j=3}^m (A^−_j)^s        (independent factors),
    E[ |x_m|^s 1_{NC} ] ≤ E[Â^s]² · e^{(m−2)Λ^−(s)} · M^s + C_m.

Choose `m` with `E[Â^s]² e^{(m−2)Λ^−(s)} ≤ 1/8` and `γ^s ≤ 1/8`:
`E[|x_m|^s | S₀] ≤ (1/4 + o(1))M^s + C`. Lag terms: `E|x_{m−1}|^s, E|x_{m−2}|^s ≤ ρ^{sm}M^s + C`;
choose `a₁ = a₂ = 1/(8ρ^{sm})`. Total: `E[V(S_m)|S₀] ≤ (3/4)V(S₀) + C` for `|x₀| ≥ K`; the
mixed/compact cases as in §3.4. (T2) + (T1) conclude. ∎

> **Theorem D' (PROVEN-MODULO routine details).** Same setting but `γ(β) > 0`: from every
> state `P(|x_t| → ∞) > 0`; no invariant probability exists.

*Proof sketch (the one nontrivial estimate).* From an L-mature state with `x₀ = M` large, as
long as the path stays `≥ M^{1/2}`, the true chain equals (12); write
`Y_t = Π A^−(M − W_t)` with `W_t := Σ_{j≤t} (Π_{i≤j}A^−_i)^{−1}|ε_j|` (Grincevičius/Vervaat).
By SLLN for `log A^−` (integrable by (A3): `log G(z) ≈ z` as `z → −∞`), `Π_{i≤t}A^−_i =
e^{t(γ + o(1))} → ∞` a.s.; `W_t ↑ W_∞ < ∞` a.s.; and `P(inf_t Σ_{i≤t} log A^−_i > −K₂) > 0`
for some `K₂` (positive-drift random walk). On the intersection (probability > 0 for M
large): `x_t ≥ e^{−K₂}(M − W_∞) → ∞` and never drops below `e^{−K₂}M/2 ≥ M^{1/2}`, so
maturity (hence the frozen dynamics) is maintained by induction, modulo the same
noise-domination events used above (summable). Globalize via Lemma 1 and conclude via (T3) as
in Theorem B. The "routine details" are the induction bookkeeping tying maturity of all three
coordinates to the level bound; no new idea is needed. ∎

**The dichotomy is sharp in γ:** stationarity iff `γ(β) < 0` (boundary `γ(β) = 0` OPEN).
Note `γ(0⁺) → log(ρ/2) < 0` and `γ(β) → −∞` as `β → ∞` (for `P(η < d − c₀) > 0`), but γ need
not be monotone: for `c₀ > d` (chartist cost advantage exceeding the ordinal penalty),
`dγ/dβ|₀ = (c₀ − d)/2 > 0` and an **instability window** `β ∈ (β₁, β₂)` with `γ > 0` can
open, with re-entrant stability at large β — "a rational route to transience and back".
Numerically exhibited in §9 (P4).

> **Theorem E (PROVEN-MODULO Lemma L2): power-law tails with computable index.**
> Model N, (A1) with symmetric `h_ε`, (A3), `g ∈ (R, R²)`, `β > 0`, `γ(β) < 0`, and
> non-arithmeticity of `log A^−` (automatic under (A3) since `A^−` has a density). Let κ(β)
> solve (11). Then the stationary law π of Theorem D satisfies
>
>     P_π( x > M ) ~ (c/2) M^{−κ(β)},   P_π( x < −M ) ~ (c/2) M^{−κ(β)},   c > 0.
>
> Proven here: (i) all Kesten–Goldie hypotheses (G1)–(G4) for the frozen SRE (12) — (G1) is
> `γ(β) < 0`; (G2) is (11); (G3) is trivial (`A^− ≤ ρ` bounded; `E|ε|^κ < ∞` by (A1)); (G4)
> by densities. So the frozen SRE has exact Kesten tails with index κ(β). (ii) Lemma L1
> below: large immature states are super-exponentially rare under π. Remaining gap: Lemma L2
> (transfer of the tail asymptotic from (12) to the true chain), stated with proof strategy.

**Lemma L1 (PROVEN).** Under π (which exists by Theorem D), for `L` fixed and `M > ρL + 1`:

    π( |x_t| ≥ M, S_t not L-mature ) ≤ C e^{−c M}.

*Proof.* Stationarity + (9). (a) If `|x_{t−1}| ≤ L`: `|x_t| ≤ ρL + |ε_t|` forces
`|ε_t| ≥ M − ρL`; probability `≤ Ce^{−cM}` by (A1). (b) If `|x_{t−1}| ≥ L` but
`sign(x_t) ≠ sign(x_{t−1})`: `A_t x_{t−1}` has the sign of `x_{t−1}`, so `|ε_t| ≥ M`. (c)
Conditions involving `x_{t−2}`: iterate the same argument one more step (two-step transition,
two independent ε's; the middle coordinate's cases split as above). Union bound. ∎

**Lemma L2 (GAP — stated, strategy sketched, not proven).** Let X ~ π (first coordinate) and
let `ψ(S, η, ε)` denote the true one-step update (9). Then Goldie's implicit renewal theorem
(Goldie 1991, Thms 2.3/4.1 scheme) applies with comparison coefficient `A^−`, i.e.

    ∫₀^∞ | P(ψ(S,η,ε)_x > t) − P(A^− X > t) | t^{κ−1} dt < ∞,

and similarly on the negative half-line; consequently the true stationary tail has the same
`t^{−κ}` asymptotic (and constant given by Goldie's formula) as the frozen SRE.
*Strategy:* the integrand differs from the standard Goldie SRE computation only on the event
{S not L-mature}. Split `P(ψ > t)` into mature (identical to the SRE term, standard Goldie
manipulation, needs `E|A^−X + ε|^κ − |A^−X|^κ| < ∞`-type bounds exactly as in the classical
proof) and immature. For the immature part: `ψ ≤ ρ|x| + |ε|`, so `{ψ > t, immature}` requires
either `|x| ≥ t/(2ρ)` and immature — probability `≤ Ce^{−ct}` by Lemma L1 — or `|ε| ≥ t/2`
— probability `≤ Ce^{−ct}` by (A1). Both integrate finitely against `t^{κ−1}`. What is NOT
yet written: the mature-part comparison requires π-integrability statements of the form
`E_π[|x|^{κ−δ}] < ∞` (true: κ is the tail index of the *dominating* frozen SRE plus L1, but
this needs a short a-priori-bound argument, e.g. domination of the true chain by the SRE with
coefficient `Â ∨ A^−` on a good event, or a Goldie-Grübel-style bootstrap), and the boundary
terms at excursion entry (the two steps where `A ∈ {A^+, A^0}` before freezing — finitely
many per excursion, each multiplying the excursion start by at most `ρ`, which shifts the
Goldie constant but not the index; controlling this cleanly inside the implicit-renewal
integral is the fiddly part). I see no obstruction of principle, and §9 shows the predicted
κ(β) matches simulation to within Hill-estimator error at two different β and two different
noise scales — but by this project's standards Theorem E stays PARTIAL until L2 is written
out and adversarially checked. An alternative, possibly cleaner route to L2: the
regeneration/excursion decomposition of π (π-mass above M = expected exceedance occupation
per regeneration cycle / expected cycle length) plus the Kesten renewal theorem applied to
the excursion-level random walk `log|x|`; this is the Collamore–Vidyashankar (SPA 2013)
nonlinear-renewal viewpoint, whose hypotheses ("perturbation vanishing at infinity",
their cancellation condition) our freezing structure satisfies in the strongest possible
form (exact equality above level L, error events exponentially small in L).

### 7.1 The tail index formula and its comparative statics

    κ(β) solves   (g/R)^κ · E[ G(β(c₀ − d + η))^κ ] = 1.                        (13)

- `β → 0⁺`: `A^− → ρ/2 < 1` a.s. (as `g < 2R` automatically here), `P(A^− > 1) → 0`,
  `κ(β) → ∞`: light tails, recovering the linear benchmark.
- `β → ∞`: `G(β(c₀−d+η)) → 1{η > d−c₀}`, so with `p := P(η > d − c₀)`:
  `κ(β) → κ_∞ = log(1/p) / log(g/R)` — an explicit, strictly positive floor.
- Numerically (§9) κ(β) is monotone decreasing on the grid tested: **higher intensity of
  choice ⇒ heavier tails**, the quantitative "rational route to fat tails" that OP3 asked
  for. (Monotonicity of (13) in β is plausible but not proven — CONJECTURE.)
- Any empirical index (e.g. the cubic-law range 3–5) is attainable: κ_∞ depends only on
  `p` (how often sentiment favors the losing chartists) and `ρ` (extrapolation strength).
  Calibration honesty: at daily horizons `R ≈ 1.0002`, so matching κ ≈ 3–5 forces `p`
  close to 1 or per-period extrapolation `ρ` well above R — the mechanism is structurally
  right but quantitatively strained at high frequency, like most low-dimensional HAMs.
- The additive-noise scale σ_ε does not appear in (13): a sharp falsifiable prediction
  (checked in §9: Hill index unchanged under σ_ε → σ_ε/2, while the *scale* of x changes).

**What produces the fat tail, mechanically:** sentiment shocks η occasionally hand the
losing chartists enough market share that `A^− = ρ n₂ > 1` for a geometric run of steps;
run-length × growth-rate large deviations balance at exactly the exponent κ solving (13).
Light-tailed inputs (Gaussian ε, η), provably heavy-tailed output — the GARCH/Kesten
mechanism (survey §1.3), now *derived from* a fitness-switching heterogeneous-agent
structure rather than assumed in a volatility recursion. Also a rigorous version of DSSW
noise-trader risk: mispricings persist exactly as long as the sentiment lottery keeps
rescuing the destabilizing type.

---

## 8. The regime g > R² for Model N, and smooth bounded fitness (SKETCH level)

**(i) g > R² (ρ > R).** Freezing at `D ≡ −1` fails: along a mature excursion
`D_{t+1} = sign(A_{t+1} − R)` (same computation as §6.1 but the sign of `A − R` is now
genuinely random since `P(A > R) = P(G > R²/g) ∈ (0,1)`). So `(D_t)` becomes, along
excursions, an autonomous 2-state Markov chain driven by η:
`P(D_{t+1} = +1 | D_t = s) = P( ρG(β(ds + c₀ + η)) > R )`, and the coefficient is
`A_{t+1} = a(D_t, η_{t+1})` — exactly a finite-state Markov-modulated SRE (T5). Ergodicity
should hold iff the modulated Lyapunov exponent `γ_mod(β) = Σ_s ν(s) E[log a(s,η)] < 0`
(ν = stationary law of the sign chain), by the same m-step drift with the modulated product
bound; and the tail index should solve `ϱ(M_κ) = 1` for the explicit 2×2 tilted matrix
`M_κ(s,s') = E[ a(s,η)^κ ; sign(a(s,η) − R) = s' ]`, by de Saporta/Roitershtein (T5) plus an
L1/L2-type transfer. I have verified the reduction and that the modulating chain is
irreducible/aperiodic with non-arithmetic log-coefficients; I have NOT verified
Roitershtein's/de Saporta's remaining hypotheses line-by-line, nor written the transfer.
Status: SKETCH (clean conjecture with a named-theorem path).

**(ii) Smooth bounded fitness.** Replacing sign by a smooth bounded odd transform ψ of the
normalized profit difference (e.g. `tanh`, or profits over a GARCH-style perceived-risk
normalizer `aσ² + λΣx²_recent`) makes `D_∞` a smooth function of the *direction/ratio*
variables `(x_{t−1}/x_t, x_{t−2}/x_t)` — the model at infinity becomes an exactly
scale-invariant iterated random map, i.e. an SRE modulated by a *continuous-state* ratio
chain. The right technology is then transfer-operator/spectral (Guivarc'h–Le Page style;
BDM Ch. 5; Mirek 2011 for contractive-on-average Lipschitz iterations). All the structure is
in place (the η-noise gives the ratio chain a Doeblin component), but carrying the spectral
conditions through is genuinely more work. Status: OPEN here; the sign model is the member
of the bounded-fitness class where everything collapses to IID/finite-modulation.

---

## 9. Numerical corroboration

Scripts: `research/problem3_stochastic_brock_hommes/sims.py` and `sims_window.py`
(stdlib-only; quadrature for (10)/(13); 2×10⁷-step simulations; Hill estimator on top order
statistics; full output in `results.txt` alongside). Corroboration, not proof. Test
parameters are deliberately stylized (`R = 1.5, g = 2.0 < R² = 2.25`, `d = 1`, `η, ε ~
N(0,1)`) to place κ in an observable range for 2×10⁷ samples.

**P1 — theory curves (13), c₀ = 0.8.** `p = P(η > 0.2) = 0.4207`, `κ_∞ = 3.009`. κ(β)
decreases monotonically on the grid: κ(0.25) = 206.8, κ(1) = 18.36, κ(2) = 7.88,
κ(4) = 4.797, κ(10) = 3.582, κ(40) = 3.136 → κ_∞. γ(β) < 0 throughout (no window at c₀=0.8).

**P2 — simulation vs. prediction (the main check).** 2×10⁷ steps each:

| run | predicted κ(β) | Hill (k = 1000 / 5000 / 50000) | log-log tail slope |
|---|---|---|---|
| β = 4, σ_ε = 1   | **4.797** | 4.75 / 4.63 / 4.35 | ≈ −4.5 over M ∈ [16, 128] |
| β = 10, σ_ε = 1  | **3.582** | 3.27 / 3.49 / 3.47 | ≈ −3.66 over M ∈ [16, 362] |
| β = 10, σ_ε = ½  | **3.582** | 3.40 / 3.55 / 3.52 | ≈ −3.3 to −3.5 (scale shifted down) |

Three distinct confirmations: (i) quantitative match of the index to within Hill error at two
different β; (ii) exceedance curves are straight in log-log over 2.5+ decades of probability;
(iii) **halving σ_ε leaves the index unchanged while shifting the scale** (P(|x|>2) drops
from 10^−0.52 to 10^−0.93) — the signature separating a Kesten (multiplicative) tail from
any additive-noise artifact, as (13) predicts since σ_ε does not enter it. Freezing check:
`D_t = −1` on **100%** of mature-large steps (782/782, 3483/3483, 274/274 across the three
runs) — the Freezing Lemma's reduction is exact in practice, not just asymptotic.

**P3a — Model D, ergodic regime** (`R=1.1, g=1.18 < R²=1.21`, β=5, 4×10⁶ steps):
max|x| = 39.1 over the whole run; exceedance curve strongly concave in log-log (local slope
steepens from ≈ −2.5 at M≈4 to ≈ −8 at M≈20); Hill "estimates" drift upward as the threshold
rises (6.1 → 7.8) — the classic light-tail signature. Consistent with Corollary C: no power
law, super-exponential decay.

**P3b — Model D, transience and the β-discontinuity** (`g = 1.25 ∈ (R², 2R)`): from the
bubble-cone state (50, 44, 38.7): β = 0 collapses back (max|x| = 29.6, no escape — ergodic,
as `g < 2R`); β = 0.25, 1, 5 all cross |x| = 10¹⁰ by step 149. From the **origin**, β = 1
escapes by step 2725 and β = 5 by step 1956 — the chain finds the bubble cone by itself;
transience is rapid and global, matching Theorem B.

**P4 — instability window (Theorem D' regime).** At `c₀ = 2, d = 1`: γ(β) rises from
−0.405 to a peak of −0.069 (β ≈ 2) without crossing zero — no window. At `c₀ = 3, d = 1`:
**γ(β) > 0 exactly for β ∈ (0.7, 33.6)** — the predicted intermediate-β instability window
with re-entrant stability, confirmed by simulation: β = 0.5 stable (κ = 6.27, no cap
crossing in 10⁶ steps); β = 4 and β = 30 escape past 10¹³ within ~150 steps. Caveat found
and worth recording: at β = 40 (γ = −0.054 < 0, recurrent) the sim still crosses the cap,
because κ(40) = 0.014 — a near-critical stationary law with infinite mean (`κ_∞ = 0.081`
here). Finite-cap simulation cannot discriminate recurrence near the window edge; only the
theory can, which is rather the point of having it. It also shows κ(β) sweeping the entire
range (0, ∞): all tail severities, including infinite-variance and infinite-mean regimes,
are realized by this one mechanism as β and c₀ − d vary.

---

## 10. Honest accounting

**Proven (full arguments in this note):**
1. Theorem A: canonical noisy BH98, `g < R²`, any `β > 0`: unique stationary distribution,
   V-uniform geometric ergodicity, all exponential moments of π finite. [OP3(a),(b): YES]
2. Corollary C: hence NO power-law tails anywhere in the canonical model's ergodic regime;
   the Kesten mechanism is structurally disabled by dollar-profit fitness. [OP3(c): proven
   negative]
3. Theorem B: `g > R²`, any `β > 0`: transience, no stationary distribution; discontinuous
   destabilization at β = 0⁺ for `g ∈ (R², 2R)`. Sharp dichotomy at `g = R²` (boundary open).
4. Model N: Freezing Lemma (exact reduction to an IID SRE along mature excursions);
   Theorem D: geometric ergodicity iff-side `γ(β) < 0`; Kesten hypotheses (G1)–(G4) for the
   frozen SRE; Lemma L1. Theorem D' (transience for `γ(β) > 0`) modulo routine bookkeeping.

**Proven-modulo (explicit gap):**
5. Theorem E: stationary tail `~ c·M^{−κ(β)}` for Model N with κ(β) solving (13) — modulo
   Lemma L2 (Goldie-transfer from the frozen SRE to the true chain). The gap is localized,
   two concrete routes are laid out, and simulations match κ(β) quantitatively.

**Conjectured:** monotone decrease of κ(β); Model N `g > R²` modulated-Kesten picture (§8i);
null behavior at the boundaries `g = R²`, `γ(β) = 0`.

**Open:** smooth bounded fitness (continuum modulation, §8ii); fitness memory `w > 0` (adds
a fitness coordinate to the state; expect same phenomenology, not attempted); many types
(H > 2: the state stays 3-dimensional only for the two-type reduction); quantitative
volatility-clustering bounds (OP3's "harder second step" — ACF of x² under π; nothing here
addresses it).

**Assumptions imposed beyond the canonical model (flagged per project discipline):**
- Model N's bounded/ordinal fitness and the common taste shock η are modifications of BH98.
  They are economically defensible (rank-based imitation; risk-normalized fitness à la
  Gaunersdorfer–Hommes; random-utility common shock) — but the honest statement is that the
  *canonical* model provably cannot deliver OP3(c), and Model N is the minimal repair
  diagnosed by the failure analysis, not an innocent re-parametrization.
- (A1) full-support light-tailed pricing noise: full support is load-bearing for
  irreducibility (standard); all-order exponential moments are used in Theorem A's
  exponential Lyapunov function (polynomial-moment variants would weaken Corollary C's
  conclusion to "all moments finite", still excluding power laws of any index).
- Ties `D = 0` and the boundary parameter sets have measure zero and are handled by
  convention.

**Where an adversarial check should push hardest:** (i) the constants/case-tree of the
Collapse Lemma (§3.3) and its Model-N analogue (§7) — the arguments are elementary but
bookkeeping-dense, exactly where sign errors hide; (ii) the factorization step
`E[ΠA^s 1_{NC}] ≤ E[Â^s]²E[(A^−)^s]^{m−2}` (pointwise domination + independence — verify no
conditioning leak); (iii) whether Lemma L2's sketch survives being written down (the
excursion-entry boundary terms); (iv) independent re-derivation of (5), the single structural
inequality carrying Theorems A–E; (v) a fresh literature pass for any prior stochastic-BH
ergodicity result my searches missed.

## 11. References

- Brock, W.A. & Hommes, C.H. (1997), *Econometrica* 65, 1059–1095; (1998), *JEDC* 22,
  1235–1274. Hommes, C.H. (2013), *Behavioral Rationality and Heterogeneous Expectations in
  Complex Economic Systems*, CUP.
- Kesten, H. (1973), *Acta Math.* 131, 207–248. Goldie, C.M. (1991), *Ann. Appl. Probab.* 1,
  126–166. Buraczewski, D., Damek, E. & Mikosch, T. (2016), *Stochastic Models with
  Power-Law Tails*, Springer.
- de Saporta, B. (2005), *Stoch. Proc. Appl.* 115, 1954–1978. Roitershtein, A. (2007),
  *Ann. Appl. Probab.* 17, 572–608. Collamore, J.F. (2009), *Ann. Appl. Probab.* 19,
  1404–1458. Collamore, J.F. & Vidyashankar, A.N. (2013), *Stoch. Proc. Appl.* 123,
  3378–3429. Mirek, M. (2011), *Probab. Theory Relat. Fields* 151, 705–734.
- Meyn, S. & Tweedie, R. (2009), *Markov Chains and Stochastic Stability*, 2nd ed., CUP.
- Chiarella, C., He, X.-Z. & Zheng, M. (2011), *JEDC* 35, 148–162. Föllmer, H., Horst, U. &
  Kirman, A. (2005), *J. Math. Econ.* 41, 123–155. Gaunersdorfer, A. & Hommes, C.H. (2007),
  in *Long Memory in Economics*. Brock, W.A. & Durlauf, S.N. (2001), *Rev. Econ. Stud.* 68,
  235–260. De Long, Shleifer, Summers & Waldmann (1990), *J. Polit. Econ.* 98, 703–738.
- Boswijk, H.P., Hommes, C.H. & Manzan, S. (2007), *JEDC* 31, 1938–1970 (estimation assuming
  stationarity).
