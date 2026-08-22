# Problem 19 — SMOT/MOT, layer 6: uniqueness of the extremal coupling is FALSE, and the exact obstruction is a *gluing gauge*

**Attempt 6.** Branch `attempts/problem19-uniqueness-gauge-rigidity`, written 2026-08-22.
Continues attempt 1 (`attempt1_smot_full_marginals_first_duality.md`), attempt 2
(`attempt2_smot_semistatic_superhedging_duality.md`), attempt 3
(`attempt3_rd_worstof_put_reduction.md`), attempt 4
(`attempt4_mixed_cone_identification_trichotomy.md`) and attempt 5
(`attempt5_general_time_set_dichotomy.md`). All five are CONFIRMED by two independent
adversarial verifications each. This round closes **item (c) of the original grand-challenge
statement — uniqueness — untouched by attempts 1–5** and flagged by attempt 1 itself as
"plausibly false without Spence–Mirrlees structure".

---

This round's scoped target and result, in one paragraph:

> **Result (headline). Uniqueness is REFUTED — and the refutation is structural, not
> pathological.** Posed correctly (per attempt 5's own §11.2(c): only `T^ra = T` makes the
> question well posed, since otherwise no optimizer exists at all), the answer is negative in
> the strongest available regime `T = [0,1]`, in every dimension `d`, for every pointed closed
> convex cone `K` simultaneously, and already for **bounded `S`-continuous** costs. Two
> mechanisms, both proved here. **(1) BLINDNESS (Theorems N1, N2).** `E^P[ξ]` is constant over
> the whole feasible set `𝒮_K(µ)` for every *marginal-measurable* cost (finite sums
> `Σ u_i(ω_{t_i})`, and — when `T` has full Lebesgue measure — integral costs
> `∫ρ(t)g(ω_t)dt`), so the optimal set IS the feasible set; and `E^P[ξ]` depends only on the
> consecutive two-time couplings for every *chain* cost `Σ c_k(ω_{t_k}, ω_{t_{k+1}})`. These
> classes are exactly attempt 5's own Lemma 7.2(i)–(ii) cost classes and exactly the Markov
> cost class attempt 5's numerics assume — so the costs for which this thread's duality package
> is strongest are precisely the ones for which uniqueness fails hardest. **(2) THE GLUING
> GAUGE (Lemmas 6.1–6.2, Theorem D6).** A path measure is *not* determined by its consecutive
> couplings; the residual freedom is an explicit gauge, and it is trivial **iff** a sharp
> fiberwise rigidity condition holds: writing `y = x − bar(ν)`, `L` for the span of the minimal
> face of `K` containing `y`, and `Q` for the orthogonal projection onto `L^⊥`, the fiber
> `(ν, x)` is rigid **iff the `Q`-images of the atoms of `ν` are affinely independent** — in
> particular `|supp ν| ≤ 1 + d − dim L`, but strictly stronger (three *collinear* atoms in
> `R^2` fail). This yields a complete **dichotomy** (Theorem D6) for chain costs: the optimizer
> is unique iff every one-step optimizer is unique AND every fiber is rigid. It recovers the
> known martingale facts as special cases — Spence–Mirrlees ⟹ binomial fibers ⟹ rigid ⟹ unique,
> and the failure at atomic marginals matching Nutz–Stebegg–Tan's own `µ_0`-atomless dichotomy
> — and it produces a **new supermartingale-specific obstruction**: for `K = R_+`, a fiber with
> *strict drift* is rigid only if it is a Dirac, so **uniqueness forces the optimizer to be a
> martingale wherever it genuinely randomizes** (attempt 4's collapse theorem, localized).
> An explicit two-line counterexample (Theorem R) exhibits a càdlàg peacock on `T = [0,1]` for
> which `𝒮_K(µ) = ℳ(µ)` is a nondegenerate *line segment* for every pointed `K`. What survives
> (§8): the optimal *value*; the optimal *consecutive couplings*, i.e. every chain-observable
> quantity; and — assumption-free — **every `ε`-optimal superhedge converges to `ξ` in `L¹(P*)`
> simultaneously for every optimizer `P*`** (Proposition H), so the hedge is pinned exactly
> where it is used, even though (numerically, U7) it is not globally unique. Seven numerical
> experiments (§10), run before the proofs, include a **600/600** agreement check of the
> rigidity criterion against LP-measured gluing widths.

**Status labels** (house convention, unchanged): PROVEN (full proof written here),
PROVEN-modulo (relies on a precisely-cited external theorem used as a black box),
NUMERICAL (machine-checked on discretized instances), OPEN (precisely stated, unresolved).

Code: `research/problem19_mot_duality/p19_uniqueness_lp.py`; results
`research/problem19_mot_duality/results/p19_uniqueness_results.json` and
`.../p19_uniqueness_run_log.txt`.

---

## 0. Scope

**In scope.** Uniqueness of the primal optimizer for the `K`-supermartingale optimal transport
problem of attempts 1–5: `Ω = D([0,1], R^d)`, `K ⊆ R^d` a pointed closed convex cone, `𝒮_K` the
`K`-supermartingale measures (attempt 4, Def. 2.1), `T ⊆ [0,1]` with `{0,1} ⊆ T`, `µ ∈ 𝒫^T_{≤_K}`
a càdlàg peacock, `𝒮_K(µ) := {P ∈ 𝒮_K : P∘X_t^{-1} = µ_t ∀ t ∈ T}`, and

    P(µ) := sup_{P ∈ 𝒮_K(µ)} E^P[ξ] .                                        (0.1)

**Primarily** the case `T^ra = T` (attempt 5's Definition 4.1: every point of `T` below `1` is a
right-accumulation point), where attempt 5's Theorem A/Corollary 4.4 guarantee an optimizer
exists and "is it unique" is therefore a well-posed question; and within that, the strongest
sub-case `T = [0,1]`. **Secondarily** (§9, deliberately short) the `ε`-optimizer reformulation
for general `T`, where attempt 5's Theorem E shows exact optimizers can fail to exist.

**Explicitly out of scope** (queued, unchanged): quasi-sure / merely-measurable costs;
[BDN]'s unbounded quadratic-variation cost family; the "K-shaving" second-layer duality for a
pointed `K ⊆ R^d_+` that is not a coordinate face (attempt 3/4's side quest); and attempt 5's
own residual question P19.5-a (whether [GTT, Prop. 3.15(i)] holds without the freeze modulus
(FM)). None is touched below.

**What this round reuses rather than reproves.** Everything analytic is built on already-proven
machinery from attempts 1–5 and says so at point of use: attempt 4's cone dictionary
(`Lemma 3.1`: `z ∈ K*` ⟺ `⟨z,X⟩` is a supermartingale under every `P ∈ 𝒮_K`; `Lemma 2.3`: the
conjugate description of the test cone; `Theorem 4.3`: the `K*`-worst-of puts identify, so `≤_K`
is a genuine partial order on `𝒫_1(R^d)` for pointed `K`; `Theorem 6.1`: a `K`-supermartingale
with constant mean is a martingale); attempt 3's `R^d` supermartingale Strassen theorem
(`Prop. 5.2`, `Cor. 6.3`) and attempt 4 §6 for general `K`, used only for nonemptiness of
one-step coupling sets; attempt 5's Theorem A/B for the existence side; attempt 2's pathwise
semi-static duality for §8's hedge statement. **Nothing below re-derives any of these.** The
round's own content is: the two blindness theorems, the continuum/discrete dictionary
(Lemma 4.1), the explicit refutation (Theorem R), the rigidity lemmas (6.1, 6.2), the chain-cost
dichotomy (Theorem D6), and the salvage (Proposition H).

## 1. Posing the question correctly

**1.1 Attempt 5's own scoping, quoted.** Attempt 5 §11.2(c) states, verbatim:

> *"**(c) uniqueness** — still untouched here and in the literature at any comparable
> generality. Note however that §6 supplies a new piece of evidence about it: at a discrete
> calendar there is generally **no** optimizer at all, so uniqueness is not merely unproven but
> vacuous there. Any future uniqueness round must therefore either assume `T^ra = T` or work
> with `ε`-optimizers."*

That is the scoping this round adopts, verbatim: §§2–8 assume `T^ra = T`, and §9 is the
`ε`-optimizer half. Attempt 5's Theorem B (`T^ra = T` ⟺ closedness ⟺ attainment) and Theorem E
(an explicit bounded `S`-continuous cost with `sup = 0` and `E^P[ξ] < 0` for every feasible `P`
at any right-isolated point) are the reason: at a realistic quoted calendar the extremal set is
EMPTY, and "is the optimizer unique" is not a question about anything.

**1.2 Three inequivalent things "uniqueness" could mean.** Attempt 1's original suspicion
("plausibly false without Spence–Mirrlees structure") is about the first of these; the classical
MOT literature answers a mixture of the first two; the practically relevant statement is the
third.

  - **(U-model)** Is the optimal *path measure* `P* ∈ 𝒮_K(µ) ⊆ 𝒫(D([0,1],R^d))` unique?
  - **(U-obs)** Are the optimal *finite-dimensional projections* unique — in particular the
    consecutive two-time couplings `P*∘(X_{t_k}, X_{t_{k+1}})^{-1}`, which are what a
    calibrated price of a forward-start / cliquet / variance payoff actually reads?
  - **(U-hedge)** Is the optimal *superhedge* — the object the dual `D1`/`D2ˢ`/`D3ˢ` of
    attempts 1–2 produces, and the object a hedger holds — unique?

This round answers all three: (U-model) **NO**, with an exact criterion for the exceptional
cases (§6); (U-obs) **YES exactly when the one-step optimizers are unique**, which is where the
classical Spence–Mirrlees machinery transfers (§7); (U-hedge) **on the optimal support, YES,
assumption-free** (§8, Proposition H), globally NO (numerics U7).

**1.3 Why one should not expect (U-model), stated before any construction.** The objective
`P ↦ E^P[ξ]` is *linear* and the feasible set is *convex* (§2). A linear program has a unique
optimizer only when the optimal face is a vertex. Classical Monge–Kantorovich uniqueness
theorems (strict convexity of the cost plus absolute continuity of the marginals) do not act by
making the objective strictly concave — they act by forcing the optimizer's *support* into a
rigid set (a graph), and then a graph carries exactly one measure with given marginals. The
whole question is therefore: **does the SMOT problem's cost force the optimizer's support to be
rigid?** For a cost that lives on path space while the constraints live on one-dimensional
marginals, the honest prior is no, and §§3–6 make that precise.

**1.4 Fresh literature sweep (2026-08-22).** Searched specifically for uniqueness results in
martingale / supermartingale optimal transport beyond [GTT]/[BDN], and for the classical OT
uniqueness machinery that could transfer. What exists, and what it does and does not settle:

  - **Beiglböck–Juillet (Ann. Probab. 2016)** and **Henry-Labordère–Touzi (SPA 2016)**: for
    **two** marginals on `R`, a cost with the martingale Spence–Mirrlees property
    `∂_{xyy}c > 0` has the *left-curtain* coupling as its **unique** optimizer. Two marginals
    means there is no intermediate time, hence no gluing gauge, hence (U-model) = (U-obs) there.
  - **Nutz–Stebegg (Ann. Probab. 2018)**, *Canonical supermartingale couplings*: the
    increasing/decreasing supermartingale couplings, again **two** marginals, `d = 1`.
  - **Nutz–Stebegg–Tan (SPA 130(3), 2020)**, *Multiperiod martingale transport*: the closest
    prior art. For `n+1` marginals on `R` and bivariate costs `f(X_0, X_t)` with a
    Spence–Mirrlees property, they define *left-monotone* transports and prove: the bivariate
    projections `P_{0t}` are **uniquely determined**; the full measure is unique **if `µ_0` is
    atomless**; if `µ_0` is a Dirac "the typical case is that there are infinitely many
    left-monotone couplings"; and (their Example 7.17) **left-monotone transports are not
    Markovian in general, even when uniqueness holds**. So the *phenomenon* "observables unique,
    path measure not" is known for `d = 1` martingales with that specific bivariate cost class.
  - **Pass–Hiew (arXiv:2506.05505, June 2025)**, *Remarks on multi-period martingale optimal
    transport*: three-period MOT gluing lemmas and several uniqueness results under assumptions
    on the marginals and cost. Their Remark 2.2 records exactly the point this round's §6 turns
    into a criterion: the set of gluings of two consecutive couplings "is always non-empty,
    since we can take `κ²¹³ = κ²¹κ²³` to be product measure. This is in fact the only glueing
    which is also Markovian." Their Lemma 4.1 (`|supp µ_Y| = 2` ⟹ `Π_M(µ_X,µ_Y)` is a
    singleton) is a statement about the *coupling set*, not about the gluing set.
  - **Ghoussoub–Kim–Lim (Ann. Probab. 47(1), 2019)** and **De March–Touzi (2019)**: structure of
    optimal martingale transport in `R^d` — optimal fibers concentrate on extreme points of the
    convex hull of their support. Related in spirit to §6's `d+1` count but about optimality,
    not about gluing rigidity.
  - **[BDN]** (Bayraktar–Deng–Norgilas, *Supermartingale Brenier's theorem with full-marginals
    constraint*, 2023): constructs a continuous-time supermartingale optimizer for a specific
    path-dependent cost family by *Markovian iteration* of one-period optimal supermartingale
    couplings. Its abstract makes **no uniqueness claim** (checked verbatim this round) — and
    §6 explains why it could not: the Markovian iteration selects one point of a gauge orbit.

  **Nothing found** states a criterion for when a multi-period (super)martingale measure is
  determined by its consecutive couplings, in any dimension or for any cone other than `{0}` in
  `d = 1`; nothing addresses the continuous-time `D([0,1],R^d)` formulation; and nothing treats
  the supermartingale case, where §6 shows the criterion becomes strictly harsher.

## 2. The linear-programming skeleton: the optimal set is a face

**Proposition 2.1 (convexity and linearity). PROVEN.** For every pointed closed convex cone `K`,
every `T` and every càdlàg peacock `µ`: `𝒮_K(µ)` is a **convex** subset of `𝒫(Ω)`, and
`P ↦ E^P[ξ]` is **affine** on it whenever the integrals are defined. Consequently the set of
optimizers of (0.1), when nonempty, is a **convex face** of `𝒮_K(µ)`, and it is a singleton iff
that face is an extreme point.

*Proof.* The marginal constraints `P∘X_t^{-1} = µ_t` are linear in `P`. For the dynamic
constraint, use attempt 4's Lemma 3.1: `P ∈ 𝒮_K` iff for every `z ∈ K*`, every `s ≤ t` and every
`A ∈ F_s`,

    E^P[ ⟨z, X_t − X_s⟩ 1_A ]  ≤  0                                          (2.1)

(indeed `E^P[X_t − X_s | F_s] ∈ −K` a.s. iff `⟨z, E^P[X_t − X_s|F_s]⟩ ≤ 0` a.s. for every `z` in
a countable dense subset of `K*`, iff (2.1) for all `A ∈ F_s`). Each (2.1) is a **linear
inequality in `P`**, and `E^P|X_t| < ∞` is preserved by convex combinations. So `𝒮_K` is convex
and `𝒮_K(µ)` is an intersection of `𝒮_K` with linear equalities. Affineness of `P ↦ E^P[ξ]` is
immediate. The argmax of an affine functional on a convex set is a face. ∎

**Remark 2.2 (what Proposition 2.1 already rules out).** No convexity/strict-convexity property
of the *cost* can produce uniqueness by the classical route, because the objective is affine in
the decision variable no matter what `ξ` is: strict convexity of `x ↦ ξ` translates into nothing
at all about `P ↦ E^P[ξ]`. Uniqueness must come from *extremality of the feasible set at the
optimum*, i.e. from rigidity of the optimizer's support. This is the same mechanism as in
classical optimal transport (Brenier: the twist condition forces the support onto a graph, and a
graph carries exactly one measure with given marginals), and §6 is its SMOT analogue. It also
explains why the brief's suggested "strict convexity of the cost" route cannot work here as
stated, and why the Spence–Mirrlees route can (§7).

**Notation for §§3–8 (effective times).** Write `t_0 = 0 < t_1 < … < t_N = 1` for a finite
increasing family in `T`, and for `P ∈ 𝒫(Ω)` write `P_{k,k+1} := P∘(X_{t_k}, X_{t_{k+1}})^{-1}`
for its **consecutive couplings** and `P_{0…N} := P∘(X_{t_0},…,X_{t_N})^{-1}` for its
finite-dimensional projection.

## 3. Blindness: two cost classes on which the objective is constant

Two theorems, both elementary, both decisive. They say that on the natural cost classes the
optimization problem (0.1) is not selecting anything at all.

**Theorem N1 (marginal-measurable costs: the optimal set IS the feasible set). PROVEN.** Let
`µ ∈ 𝒫^T_{≤_K}` and let `ξ` be of either form

  (i) `ξ(ω) = Σ_{i=1}^m u_i(ω_{t_i})` with `t_i ∈ T` and each `u_i` `µ_{t_i}`-integrable; or
  (ii) `ξ(ω) = ∫_0^1 ρ(t) g(ω_t) dt` with `ρ ∈ L^1([0,1])`, `g` bounded measurable, **and**
       `Leb([0,1] \ T) = 0`.

Then `E^P[ξ]` takes the same value for **every** `P ∈ 𝒮_K(µ)`, namely `Σ_i µ_{t_i}(u_i)` resp.
`∫_0^1 ρ(t) µ_t(g) dt`. Hence `argmax` in (0.1) equals `𝒮_K(µ)`, and the optimizer is unique
**iff `𝒮_K(µ)` is a singleton**.

*Proof.* (i) is immediate from `P∘X_{t_i}^{-1} = µ_{t_i}`. (ii): `(t,ω) ↦ ω_t` is jointly
measurable (attempt 5's Lemma 3.1, Step 1, imported), so Tonelli/Fubini gives
`E^P[∫ρ(t)g(X_t)dt] = ∫ρ(t) E^P[g(X_t)] dt`, and `E^P[g(X_t)] = µ_t(g)` for a.e. `t` because the
constraint holds on `T` and `[0,1] \ T` is Lebesgue-null. ∎

**Corollary N1′ (the collision with attempt 5's own cost classes).** Attempt 5's Lemma 7.2
exhibits the cost classes for which its Theorem D (the value reduction for arbitrary `T`) is
proved: (i) `ξ(ω) = u(ω_1)`; (ii) `ξ(ω) = G(∫ρ(t)g(ω_t)dt)` with `G` Lipschitz; (iii)
range functionals. At `T = [0,1]`, class (i) and the **affine** members of class (ii) are exactly
Theorem N1's hypotheses. So: *for the very costs on which this thread's general-`T` duality
package is strongest, the optimal set is the entire feasible set.* This is not a defect of
attempt 5 — it is the correct reading of what a European payoff is: **a static portfolio of
vanilla options has the same price under every calibrated model, so every calibrated model is
"optimal" for it.** The robust bound is informative; the optimizer is not.

**Theorem N2 (chain costs see only the consecutive couplings). PROVEN.** Let
`t_0 = 0 < … < t_N = 1` lie in `T` and let

    ξ(ω)  =  Σ_{k=0}^{N-1} c_k( ω_{t_k}, ω_{t_{k+1}} )  +  Σ_{k=0}^{N} u_k( ω_{t_k} )   (3.1)

with each `c_k` measurable and integrable against the relevant couplings. Then `E^P[ξ]` depends
on `P ∈ 𝒮_K(µ)` only through `(P_{0,1}, …, P_{N-1,N})`. In particular any two feasible measures
with the same consecutive couplings have the same value, and the argmax is a union of "gluing
sets" (§6).

*Proof.* Immediate. ∎

**Remark 3.1 (how big the chain class is, financially).** (3.1) contains: every European payoff;
every forward-start option and cliquet on consecutive periods; **realized variance
`Σ_k (ω_{t_{k+1}} − ω_{t_k})^2`** and every discretely-monitored variance/volatility swap; every
"local" transaction-cost or slippage functional; and — the reason this matters inside this thread
— **every cost that attempt 5's numerics can encode**, since `p19_generalT_lp.py`'s own header
states that "all costs used here are Markov (a sum of per-time state costs and per-step
transition costs), so the multi-marginal martingale/supermartingale transport problem is EXACTLY
a chain LP over one-step couplings". A chain LP is *structurally incapable* of seeing the
phenomenon of §6; that is why this round's numerics (§10) are full path-space LPs.

**Remark 3.2 (what is NOT in the blind classes).** Genuinely `≥ 3`-variate functionals:
lookbacks `sup_t ω_t`, `inf_t ω_t`, drawdown, Asian-vs-terminal comparisons
`G(∫ρ g(ω_t)dt)` with `G` **nonlinear**, barrier/knock-out payoffs, and any `f(ω_{t_0}, ω_{t_N})`
with `N ≥ 2` (a *non-consecutive* pair). Experiment U1 confirms the split numerically on one
instance, and also shows a caution: a *particular* non-chain cost can still be accidentally blind
on a *particular* instance (there, `−|ω_0 − ω_1|` is constant on the segment by symmetry). The
theorems above are the instance-independent half.

## 4. The exact continuum/discrete dictionary

Everything below is stated in continuous time on `Ω = D([0,1],R^d)` with `T = [0,1]`, but proved
by a finite computation. The bridge is the following lemma, which says that a peacock that is
*constant on an interval* forces every feasible model to be *frozen on that interval* — so a
piecewise-constant peacock makes `𝒮_K(µ)` literally equal to a finite-time polytope, with no
discretization and no approximation.

**Lemma 4.1 (freeze lemma; the dictionary is a bijection). PROVEN.** Let `K ⊆ R^d` be a pointed
closed convex cone, `T = [0,1]`, `µ ∈ 𝒫^{[0,1]}_{≤_K}` a càdlàg peacock, and `s < t` with
`µ_s = µ_t`. Then for every `P ∈ 𝒮_K(µ)`,

    X_u = X_s   for all u ∈ [s,t],   P-a.s.                                   (4.1)

Consequently, if `µ` is constant on each of `[t_0,t_1), [t_1,t_2), …, [t_{N-1},t_N), {t_N}` with
`t_0 = 0 < t_1 < … < t_N = 1` and `m_k := µ_{t_k}`, then the map `P ↦ P_{0…N}` is a **bijection**

    𝒮_K(µ)  ⟷  𝒮_K^{disc}(m_0,…,m_N)
            := { Q ∈ 𝒫((R^d)^{N+1}) : Q∘pr_k^{-1} = m_k,
                 E^Q[ Z_{k+1} − Z_k | Z_0,…,Z_k ] ∈ −K a.s. for all k },      (4.2)

with inverse "embed as the càdlàg path constant on each `[t_k, t_{k+1})`". The bijection is
affine, hence maps faces to faces and optimizers to optimizers for any cost that factors through
`P_{0…N}`.

*Proof.* **Step 1 (`µ` is constant on `[s,t]`).** For `u ∈ [s,t]`, `µ_s ≤_K µ_u ≤_K µ_t = µ_s`.
The order `≤_K` is antisymmetric on `𝒫_1(R^d)` for pointed `K`: `µ ≤_K ν ≤_K µ` gives
`µ(φ) = ν(φ)` for every convex `K`-nonincreasing `φ`, in particular for every `K*`-worst-of put
`h_{z,u}` of attempt 4's Definition 4.1, and attempt 4's Theorem 4.3 (imported) says that family
identifies. So `µ_u = µ_s`.

**Step 2 (each `K*`-projection is a martingale on `[s,t]`).** Fix `z ∈ K*`. By attempt 4's
Lemma 3.1 (imported), `Y := ⟨z,X⟩` is a real `P`-supermartingale, so `u ↦ E^P[Y_u]` is
nonincreasing; by Step 1 it is constant on `[s,t]`. For `s ≤ u ≤ v ≤ t` we then have
`Y_u ≥ E^P[Y_v | F_u]` a.s. with `E^P[Y_u] = E^P[Y_v]`, hence `Y_u = E^P[Y_v|F_u]` a.s.: `Y` is a
martingale on `[s,t]`.

**Step 3 (a martingale with equal endpoint laws is constant).** `law(Y_s) = law(Y_t)` (push
`µ_s = µ_t` forward under `⟨z,·⟩`). For `c ∈ R`, conditional Jensen gives
`E[(Y_t − c)^+ | F_s] ≥ (Y_s − c)^+` a.s.; both sides have the same expectation, so they are
equal a.s. Doing this for all `c ∈ Q` simultaneously, the regular conditional law `κ` of `Y_t`
given `F_s` satisfies `∫(y−c)^+ κ(dy) = (Y_s − c)^+` for all `c ∈ Q`, hence (both sides
continuous in `c`) for all `c ∈ R`; the only probability measure whose call-price function is
`(m − c)^+` is `δ_m`. So `κ = δ_{Y_s}` and `Y_t = Y_s` `P`-a.s.

**Step 4 (assemble).** `K` pointed ⟹ `span K* = R^d`; pick a countable `Z ⊆ K*` spanning `R^d`.
By Steps 2–3, `P`-a.s. `⟨z, X_u − X_s⟩ = 0` for every `z ∈ Z` and every `u` in a countable dense
subset `D` of `[s,t]` with `t ∈ D`; hence `X_u = X_s` for `u ∈ D`, and right-continuity of paths
extends this to all `u ∈ [s,t]`. That is (4.1).

**Step 5 (the bijection).** "⟶": by (4.1), `P` is a.s. carried by paths constant on each
`[t_k,t_{k+1})`, so `P` is determined by `P_{0…N}`, whose marginals are the `m_k`; and for
`u ∈ [t_k, t_{k+1})` one has `F_u = σ(X_{t_0},…,X_{t_k})` `P`-a.s., so the `𝒮_K` property is
exactly the displayed discrete one. "⟵": given `Q`, the embedded process has, for
`u ∈ [t_k,t_{k+1})` and `v ∈ [t_j, t_{j+1})` with `v ≥ u`,
`E[X_v − X_u | F_u] = E[Z_j − Z_k | Z_0..Z_k] = Σ_{i=k}^{j-1} E[E[Z_{i+1}−Z_i|Z_0..Z_i]|Z_0..Z_k]
∈ −K`, since `−K` is a convex cone and is closed under conditional expectation of `−K`-valued
integrable random vectors. Affineness of `P ↦ P_{0…N}` is clear. ∎

**Remark 4.2 (why this matters, twice over).** (a) It makes every finite LP in §10 a *literal*
statement about the continuum problem at `T = [0,1]` — the strongest form of attempt 5's
existence hypothesis — rather than a discretization heuristic. Compare attempt 5's §9, where the
LPs were explicitly only "the discrete shadow" of a continuum statement. (b) It is also the
reason the counterexample of §5 is not a technicality about coarse time grids: the peacock is a
genuine càdlàg peacock on all of `[0,1]`, quoted at *every* maturity, and the non-uniqueness
persists.

## 5. Theorem R: the explicit refutation

**Theorem R (uniqueness fails at `T = [0,1]`, for every `d` and every pointed `K`, with a
bounded `S`-continuous cost). PROVEN.** There exist a càdlàg peacock `µ` on `T = [0,1]` and a
bounded `S`-continuous cost `ξ` such that, for **every** `d ≥ 1` and **every** pointed closed
convex cone `K ⊆ R^d`,

    the set of optimizers of (0.1) is a nondegenerate line segment in 𝒫(Ω).

Explicitly, in `d = 1` (the general `d` is the first-coordinate lift of Remark 5.3): let

    m_0 := (δ_{-1} + δ_{+1})/2,
    m_1 := ¼δ_{-2} + ½δ_0 + ¼δ_{+2},
    m_2 := ¼δ_{-2} + ⅙δ_{-1} + ⅙δ_0 + ⅙δ_{+1} + ¼δ_{+2},                      (5.1)

and define `µ_t := m_0` on `[0,⅓)`, `m_1` on `[⅓,⅔)`, `m_2` on `[⅔,1]`. Then

  **(a)** `µ` is a càdlàg peacock for `≤_K`, for every pointed `K`, in every dimension;
  **(b)** `𝒮_K(µ) = ℳ(µ)` and equals **exactly** the one-parameter family `{P^a : a ∈ [⅙,½]}`
          of Definition 5.1 below — a nondegenerate segment;
  **(c)** every cost in the classes of Theorem N1 or Theorem N2 is **constant** on `𝒮_K(µ)`, so
          its optimal set is the whole segment; and there are bounded `S`-continuous such costs
          that are non-constant on `𝒫(Ω)` (e.g. `ξ(ω) = ∫_0^1 ρ(t)g(ω_t)dt`, and the genuinely
          coupling-dependent `ξ(ω) = ∫∫ρ_1(s)ρ_2(t)c(ω_s,ω_t)ds dt` of Remark 5.4);
  **(d)** by contrast a lookback cost `ξ(ω) = −sup_{t} ω_t` **is** non-constant on the segment
          and has a unique optimizer (`a = ½`).

**Definition 5.1 (the segment).** For `a ∈ [⅙, ½]` put `a′ := ⅔ − a` and let `P^a` be the law of
the càdlàg path that is constant on `[0,⅓)`, `[⅓,⅔)`, `[⅔,1]` with values `(Z_0, Z_1, Z_2)`
distributed as follows: `Z_0 = ±1` with probability ½ each; `Z_1 = 2·sign(Z_0)` with conditional
probability ½ and `Z_1 = 0` with conditional probability ½; given `Z_1 = ±2`, `Z_2 = Z_1`; given
`Z_1 = 0` and `Z_0 = +1`,

    Z_2 ~ ν_+ := a δ_{-1} + (1 − 2a) δ_0 + a δ_{+1},

and given `Z_1 = 0` and `Z_0 = −1`, `Z_2 ~ ν_- := a′δ_{-1} + (1 − 2a′)δ_0 + a′δ_{+1}`.

*Proof of Theorem R.* **(a)** In `d = 1`: `m_0 ≤_cx m_1 ≤_cx m_2` because the explicit
martingale kernels of Definition 5.1 realize them (`E[Z_1|Z_0] = ½·2 sign(Z_0) + ½·0 = Z_0`;
`E[Z_2|Z_1] = Z_1`, since `ν_±` have mean `0` and the `±2` states are absorbing). A martingale
coupling between two laws is exactly a certificate of `≤_cx`. Every convex `K`-nonincreasing
function is convex, so `≤_cx` implies `≤_K` for every `K`; càdlàg-ness in `t` is by construction
(right-constant on three intervals).

**(b)** By Lemma 4.1 with `t_0 = 0, t_1 = ⅓, t_2 = ⅔` (note `µ` is also constant on `[⅔,1]`, so
`t_3 = 1` adds nothing), `𝒮_K(µ)` is in affine bijection with the discrete set
`𝒮_K^{disc}(m_0,m_1,m_2)`. All three `m_k` have mean `0`, so every `Q` in that set has
`E⟨z,Z_k⟩` constant in `k` for every `z ∈ K*`; a `K`-supermartingale with constant mean is a
martingale (attempt 4's Theorem 6.1, imported — or directly: `⟨z,Z⟩` is a supermartingale with
constant expectation, hence a martingale, for every `z ∈ K*`, and `span K* = R^d`). So
`𝒮_K^{disc} = ℳ^{disc}(m_0,m_1,m_2)`, **the same set for every pointed `K`**.

Now compute `ℳ^{disc}`. *Step (i): the coupling `(Z_0,Z_1)` is forced.* A martingale coupling of
`m_0` and `m_1` sends `+1` to a law on `{−2,0,2}` of mean `1` and `−1` to one of mean `−1`, with
weights `½` each summing to `m_1`. Writing `p_{-2},p_0,p_2` for the `+1`-fiber and
`q_{-2},q_0,q_2` for the `−1`-fiber: `−2p_{-2} + 2p_2 = 1`, `−2q_{-2} + 2q_2 = −1`, and
`(p_j + q_j)/2 = m_1(j)`. Put `p_{-2} = s ≥ 0`; then `p_2 = ½ + s` and
`q_2 = 2m_1(2) − p_2 = ½ − (½ + s) = −s`, forcing `s = 0`. Hence
`p = (0, ½, ½)`, `q = (½, ½, 0)` — the kernel of Definition 5.1, uniquely.
*Step (ii): the coupling `(Z_1,Z_2)` is forced.* `−2` is the minimum of `supp m_2`, so the
`m_1`-atom at `−2` (mass ¼) must map to `δ_{-2}` (a mean-`−2` law on `[−2,2]` is `δ_{-2}`);
symmetrically at `+2`. The residual is `m_2 − ¼δ_{-2} − ¼δ_{+2} = ⅙(δ_{-1}+δ_0+δ_{+1})`, which
must be the image of the atom at `0` (mass ½), i.e. the fiber at `0` is
`⅓(δ_{-1}+δ_0+δ_{+1})`, uniquely.
*Step (iii): the residual freedom.* The only remaining choice is how the fiber at `Z_1 = 0`
splits over the two possible values of `Z_0`, subject to `E[Z_2 | Z_0, Z_1] = Z_1 = 0`. Writing
the two halves as `ν_+`, `ν_-` (each a probability, carried with weight ½ each,
`(ν_+ + ν_-)/2 = ⅓(δ_{-1}+δ_0+δ_{+1})`, each of mean `0`): mean `0` forces the `±1` weights
*within each fiber* to be equal, so `ν_+ = aδ_{-1} + (1−2a)δ_0 + aδ_{+1}` and
`ν_- = a′δ_{-1} + (1−2a′)δ_0 + a′δ_{+1}`; the `±1` marginal condition gives `a + a′ = ⅔`, and the
`0`-atom condition `(1−2a)+(1−2a′) = ⅔` is then automatic. Nonnegativity (`a, a′ ≥ 0`,
`1−2a ≥ 0`, `1−2a′ ≥ 0`) is exactly `a ∈ [⅙, ½]`. So `ℳ^{disc} = {Q^a : a ∈ [⅙,½]}`, a
nondegenerate segment, and the `P^a` are pairwise distinct:
`E^{P^a}[Z_0 · 1_{\{Z_2 = 1\}}] = ¼(2a − ⅔)` is strictly increasing in `a` (its total variation
over the segment is `⅙`, matching the LP-measured face width `0.166666667` in U1 to nine
digits).

**(c)** Theorem N1 (with `T = [0,1]`, so `Leb([0,1]\T) = 0`) and Theorem N2 (with the three
effective times) give constancy. `S`-continuity and boundedness of `ω ↦ ∫ρ(t)g(ω_t)dt` for
`ρ` continuous and `g` bounded continuous is exactly the fact attempt 5's verifier 1 established
from Jakubowski's primary source (Jakubowski 1997, Thm 2.3 + Cor. 2.9: an `S`-convergent
sequence is sup-norm bounded and, along a further subsequence, converges pointwise off a
countable set; dominated convergence plus the subsequence principle) — imported verbatim.

**(d)** `sup_t X_t = max(Z_0, Z_1, Z_2)` on these paths. Enumerating the four branches
(`(1,2,2)` with max `2`; `(−1,−2,−2)` with max `−1`; `(1,0,Z_2)` with max `1`; `(−1,0,Z_2)` with
max `1_{\{Z_2 = 1\}}`, of conditional probability `a′`), each of probability `¼`:

    E^{P^a}[ sup_t X_t ]  =  ¼( 2 − 1 + 1 + a′ )  =  ¼( 8/3 − a ) ,

strictly decreasing in `a`, so `ξ = −sup_t ω_t` is maximized exactly at `a = ½`, with value
`−13/24 = −0.5416666…`. (Numerically confirmed, U1: value `−0.541667`, optimal-face width
`5.1e−9`, i.e. `0`; and the spread of `ξ` over the segment is `1/12 = 8.333e−2`, as logged.) ∎

**Remark 5.2 (reading).** The obstruction is not exotic and not a boundary effect. The peacock is
quoted at every maturity in `[0,1]`; the marginals are five-atom measures; both consecutive
couplings are *uniquely determined by the marginals alone*; and yet the model is a whole
segment. What is undetermined is precisely the joint law of `(X_0, X_{2/3})` given
`X_{1/3} = 0` — a **non-consecutive, higher-order correlation**, invisible to every European,
forward-start, cliquet and variance payoff.

**Remark 5.3 (every `d`, every pointed `K`).** Lift `µ` to `R^d` by `µ̃_t := law((Y_t,0,…,0))`
with `Y` the `d = 1` example. `µ̃` is a `≤_K`-peacock for every `K` (a convex `K`-nonincreasing
`φ` restricts to a convex function of the first coordinate, and `≤_cx` was proved in (a)). Every
`P̃ ∈ 𝒮_K(µ̃)` is carried by the first axis (its one-dimensional marginals are, and paths are
right-continuous), so `E[X̃_t − X̃_s|F_s] = (Δ,0,…,0) ∈ −K` with `Δ = E[Y_t−Y_s|F_s]`; since the
means are constant, the collapse argument of (b) applies in each `K*` direction and `P̃` is a
martingale. Hence `𝒮_K(µ̃) ≅ ℳ(µ)`, the same segment, for every `d` and every pointed `K`.

**Remark 5.4 (a blind cost that is genuinely path-dependent).** Take `ρ_1` continuous supported
in `(0,⅓)`, `ρ_2` continuous supported in `(⅓,⅔)`, both with integral `1`, `c` bounded
continuous, and

    ξ(ω) := ∫_0^1∫_0^1 ρ_1(s) ρ_2(t) c(ω_s, ω_t) ds dt .                      (5.2)

`ξ` is bounded and `S`-continuous (same Jakubowski subsequence argument, applied on `[0,1]^2`;
the exceptional set is `(D×[0,1]) ∪ ([0,1]×D)` with `D` countable, hence Lebesgue-null in the
square). On `𝒮_K(µ)` every path is constant on `supp ρ_1` and on `supp ρ_2`, so
`ξ = c(ω_0, ω_{1/3})` there: a genuine two-time coupling functional, **not** marginal-measurable,
yet blind by Theorem N2 — because in this instance the `(0,⅓)` coupling is forced. This is the
cleanest form of the refutation: a bounded `S`-continuous cost that genuinely reads the joint
law, and still cannot separate the segment.

## 6. The gluing gauge and the rigidity criterion

Theorem N2 reduces the uniqueness question for chain costs to: **when is a `K`-supermartingale
measure determined by its consecutive couplings?** This section answers that exactly. Throughout,
`m_0, …, m_N` are the effective marginals of Lemma 4.1, `𝒞_K(m,m′)` denotes the set of one-step
`K`-supermartingale couplings of `m ≤_K m′` (nonempty by the `R^d` supermartingale Strassen
theorem: attempt 3's Prop. 5.2 / Cor. 6.3, attempt 4 §6 — imported), and for `π ∈ 𝒞_K(m,m′)` we
write `κ(x,·)` for its disintegration over the first coordinate.

**Definition 6.0 (the gluing set).** For `π_k ∈ 𝒞_K(m_k, m_{k+1})`, `k = 0,…,N−1`, set

    G(π_0,…,π_{N−1}) := { Q ∈ 𝒮_K^{disc}(m_0,…,m_N) : Q_{k,k+1} = π_k for every k } .

**Lemma 6.0 (decoupling and the Markov section). PROVEN.** (i) The **Markov composition**
`Q^{Mk} := m_0(dz_0) κ_0(z_0,dz_1) ⋯ κ_{N−1}(z_{N−1},dz_N)` lies in `G(π_0,…,π_{N−1})`; in
particular the gluing set is never empty. (ii) Consequently, for a chain cost (3.1),

    P(µ) = Σ_k V_k + Σ_k m_k(u_k),   V_k := sup_{π ∈ 𝒞_K(m_k,m_{k+1})} ∫ c_k dπ,   (6.1)

and `Q` is optimal **iff** every `Q_{k,k+1}` attains `V_k`. So

    argmax  =  ⋃ { G(π_0,…,π_{N−1}) : π_k attains V_k for every k } .          (6.2)

*Proof.* (i) By induction the `k`-th marginal of `Q^{Mk}` is `m_k` and `Q^{Mk}_{k,k+1} = π_k`.
The dynamic constraint: `E[Z_{k+1}|Z_0,…,Z_k] = E[Z_{k+1}|Z_k] = bar κ_k(Z_k,·) ∈ Z_k − K` a.s.,
because `π_k ∈ 𝒞_K`. (ii) `≤` in (6.1) is termwise; `≥` because any tuple `(π_k)` is realized by
its Markov composition, by (i). The characterization of optimality and (6.2) follow. ∎

Lemma 6.0 is the exact structural reason a chain cost cannot select a model: it *decouples*, and
the decoupled problem only ever constrains two-time objects.

### 6.1 The splitting-rigidity lemma

**Definition 6.1a.** Let `x ∈ R^d` and `ν ∈ 𝒫_1(R^d)` with barycentre `m` and `y := x − m ∈ K`.
Call the pair `(ν,x)` **`K`-rigid** if the only decomposition `ν = θν_1 + (1−θ)ν_2` with
`θ ∈ (0,1)`, `ν_i ∈ 𝒫_1(R^d)` and `bar(ν_i) ∈ x − K` for `i = 1,2` is the trivial one
`ν_1 = ν_2 = ν`.

**Lemma 6.1 (`K`-splitting rigidity, exact). PROVEN.** Let `F` be the minimal face of `K`
containing `y`, `L := span F`, and `Q_L : R^d → L^⊥` the orthogonal projection. Define the linear
map

    Λ : L^∞(ν) → R × L^⊥ ,     Λ(g) := ( ∫ g dν ,  Q_L ∫ (x′ − x) g(x′) ν(dx′) ) .   (6.3)

Then

    (ν,x) is K-rigid   ⟺   Λ is injective
                       ⟺   ν is finitely supported, on x_1,…,x_n say, and the points
                           Q_L x_1, …, Q_L x_n are AFFINELY INDEPENDENT in L^⊥.       (6.4)

In particular `K`-rigidity forces `n ≤ 1 + dim L^⊥ = 1 + d − dim L`, but is **strictly stronger**
than that count (three collinear atoms in `R^2` with `L = {0}` satisfy `n = 3 ≤ 3` and are not
rigid — experiment U5).

*Proof.* Splittings are parametrized by `g := θ·dν_1/dν ∈ L^∞(ν)` with `0 ≤ g ≤ 1` `ν`-a.e. and
`∫g dν = θ ∈ (0,1)`; then `ν_1 = gν/θ` and `ν_2 = (1−g)ν/(1−θ)`, and conversely. Put
`v(g) := ∫(x′−x) g(x′)ν(dx′)`. Since `θ > 0` and `1−θ > 0`,

    bar(ν_1) ∈ x − K ⟺ v(g) ∈ −K,      bar(ν_2) ∈ x − K ⟺ (m−x) − v(g) ∈ −K ⟺ v(g) ∈ −y + K.

So the admissible `v`-values form `(−K) ∩ (−y + K) = −( K ∩ (y − K) ) =: −[0,y]_K`.

Two facts about the order interval `[0,y]_K`. **(α)** `[0,y]_K ⊆ F ⊆ L`: if `w ∈ K` and
`y − w ∈ K` then `y = w + (y−w)` exhibits `y ∈ F` as a sum of two elements of `K`, and a *face*
`F` of `K` has the property that this forces `w, y−w ∈ F`. **(β)** `θy ∈ relint([0,y]_K)`
(relative interior in `L`) for every `θ ∈ (0,1)`: `y` lies in the relative interior of the
*minimal* face containing it, so `θy` and `(1−θ)y` do too, whence
`θy ∈ relint F ∩ relint(y − F) = relint(F ∩ (y−F)) = relint([0,y]_K)`, using
`relint(A∩B) = relint A ∩ relint B` for convex `A,B` whose relative interiors meet.

*(Λ injective ⟹ rigid.)* Let `(θ,g)` be admissible. Then `v(g) ∈ −[0,y]_K ⊆ −L`, so
`Q_L v(g) = 0`. Also `v(θ·1) = θ(m−x) = −θy ∈ L`, so `Q_L v(θ·1) = 0`. Hence `h := g − θ` has
`Λ(h) = (0,0)`, so `h = 0` in `L^∞(ν)`, i.e. `g ≡ θ` and `ν_1 = ν_2 = ν`.

*(Λ not injective ⟹ not rigid.)* Take `h ∈ ker Λ`, `h ≠ 0`, normalized to `‖h‖_∞ ≤ 1`. Put
`θ := ½` and `g := ½ + εh`. Then `0 ≤ g ≤ 1` for `ε ≤ ½`, `∫g dν = ½`, and
`v(g) = −y/2 + ε v(h)` with `v(h) ∈ L` (because `Q_L v(h) = 0`). By (β), `−y/2` is in the
relative interior of `−[0,y]_K` inside `−L`, so `v(g) ∈ −[0,y]_K` for all small `ε > 0`. This is
an admissible splitting with `ν_1 ≠ ν_2` (as `h ≠ 0`).

*(The support description.)* If `ν` is finitely supported on `x_1,…,x_n` with weights `w_i > 0`,
then `Λ(g) = Σ_i w_i g_i (1, Q_L x_i − Q_L x)`, so `Λ` is injective iff the vectors
`(1, Q_L x_i − Q_L x) ∈ R × L^⊥` are linearly independent, iff the points `Q_L x_i` are affinely
independent. If `dim L^∞(ν) = ∞` (infinitely many atoms, or a non-atomic part), `Λ` maps an
infinite-dimensional space into `R × L^⊥` of dimension `1 + d − dim L`, so it is not injective. ∎

**Corollary 6.1b (the cases that matter). PROVEN.**
  (i) `K = {0}` (martingales), any `d`: `y = 0`, `L = {0}`, `Q_L = id`. `(ν,x)` is rigid iff
      `supp ν` is an affinely independent set of at most `d+1` points — equivalently, iff **`ν`
      is the unique probability measure on `supp ν` with barycentre `x`**, i.e. `x` has unique
      barycentric coordinates in the simplex spanned by `supp ν`.
  (ii) `K = {0}`, `d = 1`: rigid iff `|supp ν| ≤ 2` — the fiber is **binomial**.
  (iii) `K = R_+`, `d = 1`: if the step is **mean-saturating** (`y = 0`) then, as in (ii), rigid
      iff `|supp ν| ≤ 2`; if the step has **strict drift** (`y > 0`) then `L = R`, `L^⊥ = {0}`,
      `Λ(g) = ∫g dν`, and rigid iff `ν` is a **Dirac**.
  (iv) `K = R^d_+`: `L = span{e_j : y_j > 0}` and `L^⊥ = span{e_j : y_j = 0}`; rigid iff the
      restrictions of the atoms to the **null-drift coordinates** are affinely independent. So
      each coordinate in which the step strictly drifts costs one unit of allowed fiber size.

**Remark 6.1c (the supermartingale-specific bite).** Corollary 6.1b(iii) is the sharpest
new consequence. In the martingale world a rigid fiber is a *binomial* one — a two-point
conditional law, exactly the structure the Spence–Mirrlees / left-curtain machinery produces. In
the supermartingale world, the mean constraint is an *inequality*, and an inequality with slack
is a direction of freedom: a fiber that strictly drifts can always be split (put the low mass in
one piece, the high mass in the other; both still drift down enough). So a strictly-drifting
fiber is rigid only if it does not randomize at all. Combined with attempt 4's collapse theorem
(a `K`-supermartingale with constant mean is a martingale), the reading is: **uniqueness of the
optimizer forces the optimal model to behave like a martingale wherever it genuinely
randomizes**; every genuinely supermartingale step with a non-degenerate conditional law creates
a gauge orbit. This is a supermartingale obstruction with no martingale counterpart, and it is
what a "supermartingale Spence–Mirrlees condition" would have to defeat.

### 6.2 From splitting rigidity to the gluing set

**Lemma 6.2 (three effective times; exact). PROVEN for finitely supported `m_1`,
PROVEN-modulo a measurable selection in general.** Let `N = 2`. Then `G(π_0, π_1)` is a
singleton (equal to `{Q^{Mk}}`) **iff** for `m_1`-a.e. `x`, either `π_0(·|x)` (the backward
conditional law of `Z_0` given `Z_1 = x`) is a Dirac, or `(κ_1(x,·), x)` is `K`-rigid.

*Proof.* **(⟸)** Let `Q ∈ G(π_0,π_1)`. Disintegrate over `Z_1 = x`: `Q` prescribes, for
`β_x`-a.e. `z_0` (with `β_x := π_0(·|x)`), a conditional law `ν_{z_0}` of `Z_2`, subject to
(a) `∫ ν_{z_0} β_x(dz_0) = κ_1(x,·)` (that is `Q_{1,2} = π_1`) and (b) `bar(ν_{z_0}) ∈ x − K`
(the dynamic constraint w.r.t. the full past). If `β_x` is a Dirac, (a) forces
`ν_{z_0} = κ_1(x,·)`. Otherwise suppose `ν_{z_0} ≠ κ_1(x,·)` on a set of positive `β_x`-measure;
pick a bounded measurable `f` with `∫f dν_{z_0} ≠ ∫f dκ_1(x,·)` on a positive-measure set and put
`A := {z_0 : ∫f dν_{z_0} > ∫f dκ_1(x,·)}`. Since the `β_x`-average of `∫f dν_{z_0}` equals
`∫f dκ_1(x,·)` by (a), both `A` and its complement have positive `β_x`-measure. Then
`ν_1 := β_x(A)^{-1}∫_A ν_{z_0}β_x(dz_0)` and `ν_2 := β_x(A^c)^{-1}∫_{A^c} ν_{z_0}β_x(dz_0)`
form a nontrivial splitting of `κ_1(x,·)` with barycentres in the convex set `x − K` —
contradicting `K`-rigidity. So `ν_{z_0} = κ_1(x,·)` for `m_1⊗β`-a.e. `(x,z_0)`, i.e. `Q` is
Markov, i.e. `Q = Q^{Mk}`.

**(⟹, contrapositive)** Suppose on a set `A` of positive `m_1`-measure, `β_x` is not a Dirac and
`(κ_1(x,·),x)` is not `K`-rigid. By the proof of Lemma 6.1, for each such `x` and **every**
`θ ∈ (0,1)` there is an admissible splitting `κ_1(x,·) = θν_1^x + (1−θ)ν_2^x` with `ν_1^x ≠ ν_2^x`
(take `g = θ + εh`, `h ∈ ker Λ`, `ε` small). Since `β_x` is not a Dirac there is a Borel set
`B_x` with `θ_x := β_x(B_x) ∈ (0,1)`. Define `Q′` by replacing `κ_1(x,·)` with `ν_1^x` on `B_x`
and `ν_2^x` on `B_x^c`, for `x ∈ A` (and leaving `Q^{Mk}` untouched off `A`). Then `Q′ ∈ 𝒮_K^{disc}`,
`Q′_{0,1} = π_0`, `Q′_{1,2} = π_1`, and `Q′ ≠ Q^{Mk}`. When `m_1` is finitely supported the
choices are finite in number and no measurability issue arises; in general one needs a
measurable selection of `(B_x, ν_1^x, ν_2^x)`, which we flag rather than prove (§11, soft
spot 2). ∎

**Theorem 6.3 (general `N`; sufficient). PROVEN.** If for every `k ∈ {1,…,N−1}` and `m_k`-a.e.
`x` the fiber `(κ_k(x,·), x)` is `K`-rigid, then `G(π_0,…,π_{N−1}) = {Q^{Mk}}`.

*Proof.* Let `Q ∈ G`. Fix `k ≥ 1`. Conditionally on `Z_k = x`, the family of conditional laws of
`Z_{k+1}` given `(Z_0,…,Z_{k−1})` is a disintegration of `κ_k(x,·)` over the conditional law of
the past given `Z_k = x`, with every piece having barycentre in `x − K`; the merging argument of
Lemma 6.2(⟸) plus rigidity forces every piece to equal `κ_k(x,·)`. Hence
`law(Z_{k+1} | Z_0,…,Z_k) = κ_k(Z_k,·)` a.s., for every `k ≥ 1`; for `k = 0` this is automatic. So `Q` is a Markov chain with initial law `m_0` and kernels `κ_k`, i.e. `Q = Q^{Mk}`. ∎

### 6.3 The dichotomy

**Theorem D6 (uniqueness dichotomy for chain costs). PROVEN (finitely supported marginals);
PROVEN-modulo the selection of Lemma 6.2 in general.** Let `T = [0,1]`, let `µ` be a
piecewise-constant càdlàg `≤_K`-peacock with effective times `t_0 < … < t_N` and marginals
`m_k` (Lemma 4.1), and let `ξ` be a chain cost (3.1) with each `c_k` bounded `≤_K`-integrable.
Then an optimizer exists (attempt 5, Cor. 4.4 — `T^ra = T` holds since `T = [0,1]`), the value
is (6.1), the optimal set is (6.2), and:

  **(a)** `argmax` is a singleton **only if** each one-step problem `V_k` has a unique optimizer
          `π_k^*`;
  **(b)** for `N = 2`, `argmax` is a singleton **iff** `π_0^*, π_1^*` are unique **and** for
          `m_1`-a.e. `x`, `π_0^*(·|x)` is a Dirac or `(κ_1^*(x,·), x)` is `K`-rigid;
  **(c)** for general `N`, if each `π_k^*` is unique and every fiber `(κ_k^*(x,·),x)`,
          `k = 1,…,N−1`, is `K`-rigid, then `argmax = {Q^{Mk}}` — the optimizer is unique **and
          Markov**.

*Proof.* (a) If some `V_k` has two optimizers `π ≠ π′`, the corresponding gluing sets are
nonempty (Lemma 6.0(i)) and disjoint, so (6.2) is not a singleton. (b) Combine (a) with
Lemma 6.2 and (6.2). (c) Combine (a) with Theorem 6.3 and (6.2). ∎

**Remark 6.4 (the gauge is a genuine group action, and it is `ε`-free).** The moves of
Lemma 6.2(⟹) preserve *all* marginals, *all* consecutive couplings, and the `K`-supermartingale
property; they change only non-consecutive joint laws. So they act on `𝒮_K(µ)` preserving
`E^P[ξ]` **exactly**, for every chain cost. Two consequences used later: the optimal set is a
union of full gauge orbits (§6.3), and the same is true of every `ε`-optimal set, for every
`ε > 0` (§9) — the gauge argument never uses optimality.

## 7. What the criterion says about the known literature

The point of a criterion is that it should reproduce what is known and predict what is not.
Corollary 6.1b does both.

**7.1 Spence–Mirrlees ⟹ binomial ⟹ rigid ⟹ unique-and-Markov.** For `d = 1`, `K = {0}` and
atomless marginals, a cost `c_k` with the martingale Spence–Mirrlees property `∂_{xyy}c_k > 0`
has the **left-curtain coupling** as its unique one-step optimizer (Beiglböck–Juillet;
Henry-Labordère–Touzi), and that coupling is carried by the graphs of two maps `T_d ≤ id ≤ T_u`,
i.e. every fiber is **binomial**. By Corollary 6.1b(ii) every fiber is `K`-rigid, so Theorem
D6(c) applies: **the optimal path measure exists, is unique, and is the Markov chain of
left-curtain kernels.** This is the correct SMOT/path-space analogue of the classical uniqueness
theorem, and it makes explicit why the twist condition works: it does *double duty* — it pins
each one-step coupling, and the two-point structure it produces is exactly the rigidity condition
that pins the gluing.

**7.2 Atoms break it, and the mechanism matches Nutz–Stebegg–Tan.** When a marginal has an atom,
the left-curtain coupling spreads that atom over a set of more than two points, so the fiber is
no longer binomial and Corollary 6.1b(ii) fails. Theorem D6(b) then predicts non-uniqueness of
the *path measure* while (6.2) still allows the *one-step couplings* to be unique. That is
exactly the dichotomy Nutz–Stebegg–Tan (SPA 2020) report for multiperiod martingale transport:
the bivariate projections are uniquely determined; the full measure is unique when `µ_0` is
atomless; "if `µ_0` is a Dirac mass, the typical case is that there are infinitely many
left-monotone couplings"; and left-monotone transports "are not Markovian in general, even if
uniqueness holds" (their Example 7.17). **This round does not reprove those results; it explains
them from a different direction** — as the failure of a fiberwise rigidity condition rather than
as a property of `µ_0` — and in doing so extends the statement to `R^d`, to arbitrary pointed
cones, and to continuous time. Their Example 7.17 (non-Markov optimizers) and this round's
gauge are two views of the same object: their example exhibits one non-Markov point of a gauge
orbit; Lemma 6.2 says exactly when the orbit is nontrivial.

**7.3 The `d+1` count in `R^d`.** Corollary 6.1b(i) says a martingale fiber is rigid iff its
support is an affinely independent set of at most `d+1` points — for `d = 1` the familiar
binomial structure, for `d = 2` a genuine triangle (and **not** three collinear points, a case
that a naive "count ≤ d+1" criterion gets wrong; experiment U5 checks exactly this). This sits
next to, but is not the same as, the `R^d` structure theorems of Ghoussoub–Kim–Lim (Ann. Probab.
2019) and De March–Touzi: those say the *optimal* fiber concentrates on extreme points of the
convex hull of its support; Lemma 6.1 says when *any* fiber, optimal or not, admits no
mean-constrained splitting. The two are logically independent — extremality of the support does
not bound its cardinality — but they act in the same direction, and the natural conjecture (not
pursued here, §12) is that a genuine `R^d` twist condition forces both at once.

**7.4 Pass–Hiew's gluing lemmas.** Pass–Hiew (arXiv:2506.05505) study exactly the three-period
gluing problem for `d = 1` martingales. Their Remark 2.2 records that the product (Markov)
gluing always exists and is the only Markovian one — i.e. the gauge orbit always contains the
Markov point, which is Lemma 6.0(i) here. What Lemma 6.2 adds is the **criterion**: when the
orbit is a single point. Their uniqueness theorems (4.2, 4.5, 4.8) are obtained under specific
assumptions on the marginals and cost; Lemma 6.1 supplies the underlying invariant.

**7.5 [BDN]'s Markovian iteration.** [BDN] construct their continuous-time supermartingale
optimizer by "Markovian iteration of one-period optimal supermartingale couplings", and make no
uniqueness claim. Corollary 6.1b(iii) explains why they could not: their one-period couplings are
Nutz–Stebegg canonical supermartingale couplings, which contain strictly mean-decreasing steps
with non-degenerate fibers, and every such step is non-rigid. Their construction therefore
selects one point — the Markov point — of a nontrivial gauge orbit. That the selected model is
canonical and computable is a virtue; that it is *the* optimizer is not a theorem, and by
Theorem D6 it cannot be one for the cost classes at issue.

## 8. What survives: value, chain-observables, and the hedge

The brief asks explicitly what weaker uniqueness can be salvaged. Three statements, in increasing
order of how much they say and decreasing order of how much they assume.

**8.1 The value.** `P(µ)` is of course unique; and for chain costs it is *computable by
decoupling*, (6.1) — the multi-marginal problem is `N` independent one-step problems. This is
worth stating because it is the practical content of a robust bound.

**8.2 The chain-observable content (U-obs).** By (6.2), the optimal **consecutive couplings** are
unique exactly when each one-step problem has a unique optimizer — a condition entirely about
two-marginal transport, where the classical machinery (Spence–Mirrlees, left-curtain,
Nutz–Stebegg's canonical supermartingale couplings) applies unchanged. So:

> **Proposition 8.1. PROVEN.** For a chain cost, every quantity that is a function of the
> consecutive two-time couplings — every European price, every forward-start option, every
> cliquet on consecutive periods, every discretely monitored variance or volatility swap — takes
> the **same value under every optimizer**, provided only that each one-step optimizer is
> unique. The non-uniqueness of the model is confined entirely to non-consecutive, higher-order
> correlations.

*Proof.* Immediate from (6.2) and Definition 6.0. ∎

Financially this is the right statement: the calibrated, observable content of the extremal model
is determined; the model itself is not. A calibration procedure that reports "the" worst-case
model is reporting an arbitrary point of a gauge orbit (§7.5).

**8.3 The hedge (U-hedge).** The practically relevant object is the superhedge, not the model.
Here there is a clean, **assumption-free** statement, and an honest numerical limitation.

> **Proposition H (hedge determinacy on the optimal support). PROVEN.** Let `ξ` be bounded above
> and `S*`-usc, `T^ra = T`, and let `𝒜` be *any* class of superhedges with
> `inf{ E^{µ}[static part] : h ∈ 𝒜, h ≥ ξ pointwise } = P(µ)` — for instance the semi-static
> classes `D1`, `D2ˢ`, `D3ˢ` of attempts 1–2, for which this is exactly the duality theorem
> `P = D1 = D2ˢ = D3ˢ` proved there. Let `(h_n) ⊆ 𝒜` be any minimizing sequence of superhedges
> with prices `p_n ↓ P(µ)`. Then for **every** optimizer `P*` of (0.1),
>
>     h_n → ξ   in L¹(P*) ,   and  h_n ≥ ξ pointwise.                          (8.1)
>
> In particular all optimizers see the *same* limiting hedge payoff, namely `ξ` itself, `P*`-a.s.
> If the dual infimum is attained by some `h*`, then `h* = ξ` `P*`-a.s. simultaneously for every
> optimizer `P*`, i.e. **the optimal hedge is uniquely determined on
> `U := ⋃{ supp P* : P* optimal }`.**

*Proof.* `h_n ≥ ξ` pointwise and, for an optimizer `P*`, `E^{P*}[h_n] ≤ p_n` [verifier-1
correction: the previous draft claimed the stronger `E^{P*}[h_n] = p_n`, inconsistent with its
own parenthetical justification — the static part prices to `E^{µ}` **exactly**, for every
`P ∈ 𝒮_K(µ)` including `P*`, by the marginal constraint alone, but the dynamic part is only a
`P*`-supermartingale integral with **nonpositive** expectation, generally strict; `≤` is what the
cited weak-duality computation (attempt 1's Def. 2.5, attempt 2 §2, imported) actually gives, and
it is all the argument below uses] while `E^{P*}[ξ] = P(µ)`. Hence
`0 ≤ E^{P*}[h_n − ξ] ≤ p_n − P(µ) → 0`, and `h_n − ξ ≥ 0` gives `L¹(P*)`-convergence. The attained
case is the special case `h_n ≡ h*`, where `p_n = p* = P(µ)` exactly (no duality gap), forcing
`E^{P*}[h_n − ξ] = 0` and hence `h* = ξ` `P*`-a.s. ∎

**Remark 8.2 (the complementary shape, and the honest limit).** Proposition H has an appealing
complementarity with §§5–6: *the larger the optimal face, the larger `U`, hence the more of the
hedge is pinned.* Maximal primal non-uniqueness (a blind cost, where `argmax = 𝒮_K(µ)`) pins the
hedge on the union of the supports of **all feasible models**. But the converse temptation —
"non-uniqueness of the model is harmless because the hedge is unique" — is **false as stated**,
and the numerics say so: in experiment U7 (60 scored LP instances) the ON-support hedge width was
`0` in `60/60` cases (maximum over the sweep `8.3e−9`, i.e. LP zero — Proposition H confirmed),
while the OFF-support hedge width was strictly positive in `5/60`. The superhedge is pinned
exactly where it is used and genuinely free elsewhere; it is not globally unique. Experiment U6
also shows a case with a wide primal face (`0.419`) and a numerically unique hedge — so no
implication holds in either direction in general. This is the honest answer to the brief's item 4: **the salvageable statement is
Proposition H, not "the hedge is unique".**

## 9. The `ε`-optimizer reformulation for general `T`

This is the round's secondary target (attempt 5's option (b)). The answer is negative, for two
*independent* reasons, and the negative is easy — which is why this section is short.

**Proposition 9.1 (the gauge is `ε`-free). PROVEN.** Let `T` be arbitrary, `µ` a càdlàg peacock,
`ξ` a chain cost (3.1) with effective times in `T`, and `ε > 0`. Then the `ε`-optimal set
`{P ∈ 𝒮_K(µ) : E^P[ξ] ≥ P(µ) − ε}` is a union of **full gauge orbits**: if `P` is `ε`-optimal and
`P′` is obtained from `P` by a splitting move of Lemma 6.2(⟹), then `P′` is feasible and
`E^{P′}[ξ] = E^P[ξ]`, so `P′` is `ε`-optimal too. Hence the `ε`-optimal set is a singleton only
if the gauge orbit of each of its points is trivial — the same rigidity condition as in §6,
*uniformly in `ε`*.

*Proof.* The moves preserve every marginal, every consecutive coupling and the
`K`-supermartingale property (Lemma 6.2(⟹) and Remark 6.4), and chain costs are functions of the
consecutive couplings only (Theorem N2). Optimality is never used. ∎

**Proposition 9.2 (a second, disjoint source at right-isolated times). PROVEN.** Let `t* ∈ T` be
right-isolated with successor `σ = σ(t*)`, and let `(µ, ξ)` be attempt 5's Theorem E pair (a
càdlàg peacock and a bounded `S`-continuous `ξ` with `P(µ) = 0` and `E^P[ξ] < 0` for every
feasible `P`). Then for every `ε > 0` the `ε`-optimal set contains the infinite family
`{P^s : s ∈ (t*, s_ε)}` of attempt 5's proof — pairwise distinct measures (they differ in the
law of `X_u` for `u ∈ (t*, s)`) — for a suitable `s_ε > t*`.

*Proof.* Attempt 5's Theorem E computes `E^{P^s}[ξ] = −∫_{t*}^{s} ρ(t)dt → 0` as `s ↓ t*` and
`P(µ) = 0`; choose `s_ε` with `∫_{t*}^{s_ε}ρ < ε`. Distinctness is immediate from the jump
times. ∎

**Reading.** At a realistic (discrete) calendar there are therefore *two* independent obstructions
to a well-posed uniqueness statement: the exact optimizer does not exist at all (attempt 5,
Theorem B), and the `ε`-optimal sets are large both for the reason that makes existence fail
(Proposition 9.2 — an escaping family) and for the reason that makes uniqueness fail at
`T^ra = T` (Proposition 9.1 — the gauge). Reformulating the question in terms of `ε`-optimizers
does not rescue anything. What *could* still be asked is recorded as OPEN in §12 (P19.6-b): is
the set of `S`-limit points of `ε`-optimizers (`ε ↓ 0`) a singleton for a given cost? Attempt 5's
Theorem C constrains such limits by the order sandwich `µ_{t*} ≤_K law(X_{t*}) ≤_K µ_{σ(t*)}`,
and its Theorem C′ shows the whole interval is attained by limits of *feasible* sequences; what
is not known is whether the *optimizing* sequences' limit set can be forced to be a point.

## 10. Numerics

Code `research/problem19_mot_duality/p19_uniqueness_lp.py`; results
`research/problem19_mot_duality/results/p19_uniqueness_results.json` and `…_run_log.txt`
(wall time `74.6 s`; exact LPs via HiGHS; every random draw seeded, `default_rng(20260822)`).
All experiments were run **before** the proofs of §§4–8 were written. Every number quoted below
is read from the log.

**Formulation, and why it differs from every earlier round's.** The decision variable here is the
**full path law** `P(x_0,…,x_N)` on a product state grid — `S^{N+1}` variables — with the
marginal constraints and the *history-wise* dynamic constraints
`E[⟨z, X_{k+1} − X_k⟩ 1_{\{(X_0..X_k)=h\}}] ≤ 0` for every history `h` and every generator
`z ∈ K*` (equalities for `K = {0}`). This is deliberate: attempt 5's numerics state in their own
header that their costs are Markov "so the problem is EXACTLY a chain LP over one-step
couplings" — and by Theorem N2 a chain LP is *structurally blind* to the object under study.
Non-uniqueness is certified by an **optimal-face width**: solve `max c·P`, then maximize and
minimize a probe functional `ψ·P` subject to feasibility and `c·P ≥ V − 10^{-9}`; a strictly
positive width is a certificate of multiple optimizers, and `0` (to LP tolerance) certifies
uniqueness in every probed direction. Probes are all pairwise cross-time products
`x_k^{(i)} x_m^{(j)}`, the indicators `x_0 · 1_{\{x_N = s\}}`, and random Gaussian directions.
By Lemma 4.1, each such LP is an exact statement about the continuum problem at `T = [0,1]` for
the corresponding piecewise-constant peacock, not a discretization of it.

**U1/U2 (the blindness ladder, and the segment of Theorem R).** Instance (5.1), `d = 1`,
`K = {0}`, three effective times, `5`-point state grid, `125` path variables.
  - Feasible-set width on the targeted probe `x_0 1_{\{x_2 = 1\}}`: `0.166666667`, matching the
    analytic prediction `1/6` of Theorem R(b) to nine digits. The four explicit measures
    `P^a`, `a ∈ {⅙, ¼, ⅓, ½}`, are verified feasible to `10^{-12}`.
  - Spread of each cost over the segment: `0.000e+00` for `european`, `additive`,
    `chain_absdiff`, `chain_varswap` (realized variance), `chain_smirrlees`; `8.333e−2 = 1/12`
    for `lookback_max`; `2.721e−1` for a random path functional. (`cross_0N = −|x_0 − x_2|` also
    gives `0` — the accidental instance-specific blindness of Remark 3.2.)
  - Optimal-face widths: `4.211e−01` (= the full feasible width) for **all** blind costs, versus
    `5.05e−09` and `4.22e−09` (LP zero) for `lookback_max` and a random cost. **The blindness
    ladder is exactly as Theorems N1/N2 predict**, and the lookback optimum `−0.541667 = −13/24`
    matches Theorem R(d) exactly.

**U3 (the rigidity criterion, swept).** `200` random instances per configuration on a `7`-point
grid, three configurations (martingale `K = {0}`; `K = R_+` with mean-saturating steps; `K = R_+`
with strict drift). For each, the LP-measured width of the **gluing set** `G(π_0,π_1)` is
compared with the prediction of Lemmas 6.1/6.2 (backward fiber Dirac, or `Q_L`-images of the
forward-fiber atoms affinely independent):

| configuration | agreement | predicted rigid | predicted free | mismatch |
|---|---|---|---|---|
| martingale `K = {0}` | **200/200** | 176 | 24 | 0 |
| `K = R_+`, mean-saturating | **200/200** | 173 | 27 | 0 |
| `K = R_+`, strict drift | **200/200** | 182 | 18 | 0 |

**600/600 agreement, zero mismatches.**

**U4 (the supermartingale sharpening).** Five designed instances, all PASS, isolating
Corollary 6.1b(iii): a `2`-point fiber with `bar ν = x` is rigid under both `K = {0}` and
`K = R_+` (gluing width `0`); the *same* `2`-point fiber with strict drift is **free** under
`K = R_+` (width `1.0000`); a `3`-point saturating fiber is free under both (widths `0.6343`,
`1.4068`). So drift alone, with the fiber size unchanged, destroys rigidity — the
supermartingale-specific obstruction, exhibited.

**U5 (the `R^d` count, and why the naive count is wrong).** `d = 2`, `K = {0}`, `15`-point grid,
`3375` path variables. A `2`-point fiber and a genuinely triangular `3`-point fiber are **rigid**
(width `0`), a `4`-point fiber is free (`0.4107`) — confirming the threshold `1 + d = 3` rather
than `2`. And the discriminating case: a **collinear** `3`-point fiber, which the naive count
`|supp ν| ≤ d+1` would call rigid, is **free** (`0.4685`), as the exact affine-independence form
of Lemma 6.1 predicts. 4/4 PASS. This experiment is the reason §6 states the criterion in its
exact form.

**U6 (hedge uniqueness on the segment instance).** LP duality gap `≤ 2.2e−16` in all four cases
(so the discrete duality is exact, as expected). For the two chain costs the primal face is wide
(`4.194e−01`) yet the hedge face is `2.4e−08`, i.e. LP zero: on this instance the superhedge is
unique even though the model is a segment.

**U7 (the hedge sweep — where the honest limit shows up).** `60` scored random instances,
`d = 1`, `K = {0}`, with the hedge-face width split by whether the probed path is in
`U = ⋃ supp P*` (computed as the support of a relative-interior point of the optimal face,
obtained by averaging `17` optimal vertices):

    primal non-unique                 2
    primal unique                    58
    ON-support hedge non-unique       0        (max ON-support width over the sweep: 8.3e-09)
    OFF-support hedge non-unique      5

Proposition H is confirmed exactly (`0/60` violations on-support); and the OFF-support column is
what forbids the stronger claim "the hedge is unique". Methodological note, recorded
deliberately: an early version of this experiment reported `5` apparent on-support violations,
all of which were tolerance artifacts — three from including paths of mass `~10^{-9}` in `U`, two
from the `10^{-9}` slack used to pin the dual objective. Tightening the support threshold to
`10^{-7}` and the dual slack to `10^{-12}` removed all five. The numerics were what stopped the
note from over-claiming a hedge-uniqueness theorem, which is exactly what they are for.

## 11. Honest audit: new vs. transcription, and soft spots

**11.1 Item-by-item audit.**

| item | status | new vs. literature / attempts 1–5? |
|---|---|---|
| §1 the three inequivalent readings (U-model / U-obs / U-hedge), and attempt 5's scoping applied | — | framing; the scoping is attempt 5's own §11.2(c), quoted |
| §1.4 literature sweep (NST 2020, Pass–Hiew 2025, BJ, HLT, NS, GKL, De March–Touzi, BDN) | — | new sweep; NST's "unique iff `µ_0` atomless / not Markov in general" and Pass–Hiew's Rmk 2.2 are the closest prior art and are credited as such |
| Prop. 2.1 (`𝒮_K(µ)` convex, objective affine, argmax is a face) | PROVEN | elementary; stated because it kills the "strict convexity of the cost" route outright |
| Thm N1 (marginal-measurable costs are blind; argmax = feasible set) | PROVEN | elementary but, as far as this round could determine, **not stated anywhere** in this form; Cor. N1′ (the collision with attempt 5's own Lemma 7.2 classes) is new |
| Thm N2 (chain costs see only consecutive couplings) | PROVEN | elementary; the point is Remark 3.1 — it is exactly attempt 5's own numerics' cost class |
| **Lemma 4.1 (freeze lemma; the continuum/discrete dictionary is a bijection)** | PROVEN | **new**; it is what makes every finite LP here a literal `T = [0,1]` statement, and what makes Theorem R a continuum theorem rather than a discrete one |
| **Thm R (explicit peacock on `[0,1]` whose feasible set is a segment, for every `d` and every pointed `K`)** | PROVEN | **new**; the refutation |
| **Lemma 6.1 (`K`-splitting rigidity, exact: `Λ` injective ⟺ `Q_L`-images affinely independent)** | PROVEN | **new**; the round's central technical device. `K = {0}`, `d = 1` reduces to the known "binomial" structure; the cone- and dimension-dependence is new |
| Cor. 6.1b (the four cases) + Rmk 6.1c (drift destroys rigidity) | PROVEN | **new** for `K ≠ {0}`; (i)–(ii) are folklore-adjacent for martingales |
| Lemma 6.0 (decoupling; Markov section) | PROVEN | Pass–Hiew's Rmk 2.2 states the Markov-section half for `d = 1` martingales; the decoupling identity (6.1) is standard once stated |
| Lemma 6.2 (gluing set is a singleton ⟺ fiberwise criterion), Thm 6.3 (general `N`, sufficient) | PROVEN (finite support) / PROVEN-modulo (selection) | **new** |
| **Thm D6 (the uniqueness dichotomy for chain costs)** | PROVEN (finite support) | **new**; the round's main positive statement |
| §7 reconciliation with NST / Pass–Hiew / GKL / BDN | — | new reading; no claim to reprove their theorems |
| Prop. 8.1 (chain-observables unique iff one-step optimizers unique) | PROVEN | immediate from (6.2); the financially meaningful salvage |
| **Prop. H (every minimizing sequence of superhedges → `ξ` in `L¹(P*)` for every optimizer)** | PROVEN | **new**; assumption-free, and it is the honest answer to the brief's item 4 |
| Props. 9.1–9.2 (the `ε`-reformulation fails, twice) | PROVEN | **new**; 9.2 is a corollary of attempt 5's Theorem E |
| U1–U7 | NUMERICAL | supporting; exact LPs, `600/600` on the criterion |

**What is imported wholesale** (each flagged at point of use, none re-proved): attempt 4's
Lemma 2.3 (conjugate description of `C_K`), Lemma 3.1 (`K*` = the supermartingale portfolios),
Theorem 4.3 (`K*`-worst-of puts identify — used for antisymmetry of `≤_K`), Theorem 6.1 (constant
mean ⟹ martingale); attempt 3's Prop. 5.2 / Cor. 6.3 and attempt 4 §6 (supermartingale Strassen,
for nonemptiness of one-step coupling sets); attempt 5's Theorem A/Cor. 4.4 (existence at
`T^ra = T`), Theorem E (the escaping family, for Prop. 9.2), and its verifier-1 derivation of
`S`-continuity of `ω ↦ ∫ρ(t)g(ω_t)dt` from Jakubowski (1997), Thm 2.3 + Cor. 2.9; attempts 1–2's
duality `P = D1 = D2ˢ = D3ˢ` and the weak-duality computation (for Prop. H); Beiglböck–Juillet /
Henry-Labordère–Touzi's left-curtain uniqueness (§7.1, as a black box).

**11.2 Soft spots, in decreasing order of how much they should worry a verifier.**

1. **Theorem D6 and Lemma 6.2 are stated for a *chain* cost and for *finitely many effective
   times*.** Both restrictions are load-bearing. A cost that couples non-consecutive times
   (`f(ω_{t_0}, ω_{t_2})`, lookbacks, barriers) is **not** covered by the dichotomy: for such
   costs §6 says nothing, and U1 shows they can have unique optimizers. **The honest claim is
   therefore: uniqueness is refuted (§5, §3), and completely characterized *within the chain
   class* (§6) — not characterized in general.** Characterizing the optimal face for genuinely
   `≥3`-variate costs is the main thing this round does not do (§12, P19.6-a).
2. **The measurable selection in Lemma 6.2(⟹).** For finitely supported `m_1` (every instance in
   §5 and §10) the construction is finite and explicit. For general `m_1` one must select
   `(B_x, ν_1^x, ν_2^x)` measurably in `x`. This is a routine-looking but genuinely unwritten
   step; a verifier should either supply it (a measurable-selection theorem applied to the closed
   correspondence `x ↦ {admissible splittings}`, which is nonempty-valued exactly on the
   non-rigid set) or restrict the statement. The `⟸` direction, Theorem 6.3, and everything in
   §5 are free of it.
3. **Lemma 6.1's facts (α) and (β) about `[0,y]_K`.** (α) uses the defining property of a face
   (`w + w′ ∈ F`, `w,w′ ∈ K` ⟹ `w,w′ ∈ F`) — correct, but worth checking against one's preferred
   definition of "face" of a convex cone. (β) uses `y ∈ relint F` for `F` the *minimal* face
   containing `y`, and `relint(A ∩ B) = relint A ∩ relint B` when the relative interiors meet
   (Rockafellar, Thm 6.5). Neither is deep; both are used in the "not rigid" direction only.
4. **Theorem R's claim that `𝒮_K(µ) = ℳ(µ)` for every pointed `K`** rests on the constant-mean
   collapse (attempt 4's Thm 6.1) plus `span K* = R^d`. The `d ≥ 2` lift (Remark 5.3) is stated
   in a paragraph and not belaboured; the one step to check is that a feasible `P̃` is carried by
   the first axis, which uses right-continuity of paths plus a countable dense set of times.
5. **Proposition H assumes only that some class of superhedges achieves the value** — i.e. it
   assumes no duality gap. For this thread that is a theorem (attempts 1–2, and attempt 5's
   Cor. 7.3 for general `T`), so the assumption is discharged; but the proposition as stated is
   conditional and should be read that way.
6. **The optimal-face-width certificate is one-sided in the "unique" direction.** A measured
   width of `0` certifies uniqueness only *in the probed directions*; with `≈ 20` probes per
   instance (including all cross-time products and several random directions) a nonzero width in
   an unprobed direction is unlikely but not excluded. All the *positive* (non-uniqueness) claims
   are certificates and are not affected; the "unique" entries in U1/U6/U7 are the ones carrying
   this caveat.
7. **No claim is made** about non-chain costs (item 1), about quasi-sure/unbounded costs, about
   the K-shaving side quest, or about attempt 5's open P19.5-a.

## 12. What remains, and the state of the grand challenge

**12.1 The residual questions of THIS round, stated precisely.**

> **OPEN (P19.6-a) — the non-chain case.** Let `T = [0,1]`, `K` pointed, `µ` a càdlàg peacock,
> and let `ξ` be bounded `S`-continuous but **not** chain-measurable (e.g. `ξ = −sup_t ω_t`, or
> `ξ = G(∫ρ g(ω_t)dt)` with `G` strictly convex, or `ξ = f(ω_{t_0}, ω_{t_N})` with `N ≥ 2`).
> Characterize the optimal face. Is there a "path-space twist condition" on `ξ` — necessarily
> one that constrains `ξ` as a function of `≥ 3` time coordinates jointly — under which the
> optimizer is unique for **every** peacock? §6 shows the answer cannot come from the one-step
> couplings alone; the natural conjecture is that such a condition must force the optimal
> *`(N+1)`-dimensional* support to be a "`(d+1)`-ary tree", i.e. fiberwise rigidity at every node,
> and Lemma 6.1 says exactly what "rigid" must mean.

> **OPEN (P19.6-b) — the `ε`-limit set.** For general `T` (with right-isolated points, so no
> optimizer exists), is the set of `S`-limit points of `ε`-optimizers as `ε ↓ 0` a singleton for
> a given cost? Attempt 5's Theorem C constrains such limits by the order sandwich; §9 shows the
> `ε`-optimal sets themselves are always large.

> **OPEN (P19.6-c) — a supermartingale Spence–Mirrlees condition.** By Remark 6.1c, any
> condition delivering uniqueness for `K = R_+` must force the optimal one-step coupling to have
> Dirac fibers wherever it strictly drifts. Nutz–Stebegg's canonical supermartingale couplings do
> **not** have that property. Is there a natural cost class for which the optimal supermartingale
> coupling is "binomial-or-frozen" in this sense — or is uniqueness structurally unavailable for
> genuinely supermartingale models with `≥ 3` marginals? The latter is this round's guess.

**12.2 Against the problem-19 statement (a) existence / (b) duality / (c) uniqueness.**

  - **(a) existence** — SETTLED by attempt 5's Theorem B: exactly `T^ra = T`, necessary and
    sufficient. Unchanged this round.
  - **(b) duality** — `P = D1` and `P = D1 = D2ˢ = D3ˢ`, in `R^d`, for every pointed closed
    convex cone, for an arbitrary marginal time set under (FM) (attempt 5, Cor. 7.3). Unchanged
    this round, except that Prop. H shows the dual object is better behaved than the primal one:
    the optimal *hedge* is determined on the optimal support even when the optimal *model* is a
    whole face.
  - **(c) uniqueness** — **REFUTED as a general statement, and characterized within the chain
    class.** Precisely: (i) FALSE for every marginal-measurable cost, where the optimal set is
    the entire feasible set (Thm N1) — this includes every European payoff and, at `T = [0,1]`,
    every linear integral cost, i.e. exactly attempt 5's Lemma 7.2(i)–(ii) classes; (ii) FALSE
    in general for chain costs, with an explicit peacock on `T = [0,1]` whose feasible set is a
    nondegenerate segment for every `d` and every pointed `K` (Thm R); (iii) TRUE for chain costs
    exactly under the two conditions of Theorem D6 — unique one-step optimizers plus fiberwise
    `K`-rigidity — which the classical martingale Spence–Mirrlees structure supplies (§7.1) and
    which genuinely supermartingale steps provably destroy (Rmk 6.1c); (iv) for non-chain costs,
    OPEN (P19.6-a); (v) the `ε`-reformulation does not help (§9). **What survives is the value,
    the consecutive couplings, and the hedge on the optimal support (§8).**

**12.3 Recommended next targets, in order of expected value.**

  1. **(P19.6-a)**, the non-chain case — the only place a *general* uniqueness theorem could
     still live, and now a sharply posed question rather than an open-ended one.
  2. **(P19.5-a)** from attempt 5 — whether [GTT, Prop. 3.15(i)] holds without (FM). Still the
     thread's oldest unclosed item.
  3. **Unbounded / quasi-sure / measurable costs** (queued item (7)).
  4. The **"K-shaving" side quest** from attempts 3/4.
  5. **(P19.6-c)**, a supermartingale twist condition — likely negative, and a clean negative
     would close the supermartingale half of uniqueness completely.

**12.4 Relation to this research program's applied thread.** None direct (this is the theory
ledger). The transferable statement, which sharpens attempt 5's §11.4: for a robust-pricing
problem, *do not report "the" worst-case model*. Even at a fully quoted continuum calendar —
where attempt 5 guarantees an optimizer exists — the optimizer is generally a whole convex face,
and any calibration routine that returns a single model is returning an arbitrary point of a
gauge orbit selected by its own algorithm (typically the Markov point, §7.5). What is meaningful
and reportable is the value, the optimal consecutive couplings, and the superhedge — which
Proposition H shows is determined exactly on the paths the optimal models actually charge.

---

## References (primary, as read or re-read this round)

- M. Beiglböck, N. Juillet, *On a problem of optimal transport under marginal martingale
  constraints*, Ann. Probab. 44(1), 2016 — left-curtain coupling; uniqueness of the optimizer
  under the martingale Spence–Mirrlees condition. Used as a black box in §7.1.
- P. Henry-Labordère, N. Touzi, *An explicit martingale version of the one-dimensional Brenier
  theorem*, Finance Stoch. 20, 2016 — the explicit construction and its "at most one solution"
  statement.
- M. Nutz, F. Stebegg, *Canonical supermartingale couplings*, Ann. Probab. 46(6), 2018
  (arXiv:1609.02867) — two-marginal `d = 1` supermartingale couplings; §7.5.
- **M. Nutz, F. Stebegg, X. Tan, *Multiperiod martingale transport*, SPA 130(3), 1568–1615, 2020
  (arXiv:1703.10588)** — the closest prior art: bivariate projections uniquely determined; full
  measure unique iff `µ_0` atomless; infinitely many left-monotone couplings when `µ_0` is a
  Dirac; Example 7.17, left-monotone transports are not Markovian in general. Read this round;
  §§1.4, 7.2.
- **B. Pass, J. Hiew, *Remarks on multi-period martingale optimal transport*, arXiv:2506.05505
  (June 2025)** — three-period gluing lemmas (2.1, 2.4), Remark 2.2 (the product gluing is the
  only Markovian one), Lemma 4.1, and uniqueness Theorems 4.2/4.5/4.8. Read this round; §§1.4,
  7.4.
- N. Ghoussoub, Y.-H. Kim, T. Lim, *Structure of optimal martingale transport plans in general
  dimensions*, Ann. Probab. 47(1), 2019 (arXiv:1508.01806); H. De March, N. Touzi, *Irreducible
  convex paving for decomposition of multidimensional martingale transport plans*, 2019 — the
  `R^d` structure line; §7.3.
- E. Bayraktar, S. Deng, D. Norgilas, *Supermartingale Brenier's theorem with full-marginals
  constraint*, Frontiers of Mathematical Finance, 2023 (arXiv:2212.14174) **[BDN]** — abstract
  re-read verbatim this round; construction by Markovian iteration, **no uniqueness claim**;
  §7.5.
- G. Guo, X. Tan, N. Touzi, *Tightness and duality of martingale transport on the Skorokhod
  space*, SPA 127(3), 2017 (arXiv:1507.01125) **[GTT]** — the thread's base paper; used here only
  through attempts 1–5.
- A. Jakubowski, *A non-Skorokhod topology on the Skorokhod space*, EJP 2, 1997 — Thm 2.3 and
  Cor. 2.9, via attempt 5's verifier-1 derivation, for `S`-continuity of the time-averaged
  functionals used in Theorem R(c) and Remark 5.4.
- R. T. Rockafellar, *Convex Analysis*, Thm 6.5 (relative interiors of intersections) — Lemma
  6.1, fact (β).
- Attempt 1 `attempt1_smot_full_marginals_first_duality.md` (+ verifications 1–2); attempt 2
  `attempt2_smot_semistatic_superhedging_duality.md` (+ 1–2); attempt 3
  `attempt3_rd_worstof_put_reduction.md` (+ 1–2); attempt 4
  `attempt4_mixed_cone_identification_trichotomy.md` (+ 1–2); attempt 5
  `attempt5_general_time_set_dichotomy.md` (+ 1–2) — this thread's own proven machinery,
  imported at point of use and never re-derived.
