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

## 7. What the criterion says about the known literature

## 8. What survives: value, chain-observables, and the hedge

## 9. The `ε`-optimizer reformulation for general `T`

## 10. Numerics

## 11. Honest audit: new vs. transcription, and soft spots

## 12. What remains, and the state of the grand challenge

## References (primary, as read or re-read this round)
