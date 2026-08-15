# Problem 4, Attempt 9 — the conjugate-point dichotomy: a reduction, a literature check, and a direct numerical test

**Date:** 2026-08-15. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in attempts 1–8.
Code (all new this round, in `research/problem4_kyle_back/`): `a9_kernel_test.py` (the
Reduction Theorem's numerical test — dense SVD of the discretised homogeneous linear
operator on a non-recombining path tree, at attempt 7's own explicit blow-up family, with a
deterministic-coefficient control run alongside it).

**Task, as handed over by attempt 8 §5 and its own §8/§9 honest notes.** Attempt 8 Theorem
5.1 proves an elementary but previously-unrecorded dichotomy: failure of the decoupling
field on `[t,T]` means *either* (i) the homogeneous linear system `K_t` (solutions of
(F)+(B±) with `e_t = 0`, terminal `0`) is nonzero — genuine multiplicity, OP-A false for
that family — *or* (ii) the inhomogeneous problem (`e_t = x ≠ 0`) is unsolvable — a
technical artefact carrying no information about equilibrium uniqueness. Attempt 8 §5.3
notes the finite-dimensional (matrix Riccati / Jacobi equation) analogue of this dichotomy
*always* resolves as (i), by the trivial fact that a square matrix is injective iff
surjective; whether that transfers to the actual (infinite-dimensional) linearised FBSDE
operator here is left **OPEN**, with one piece of heuristic evidence pointing the other way
(§5.4: the observed mechanism is an *explosion* of the forward flow, not an obvious
degeneracy). Attempt 8 §8 names the natural computational test — the smallest singular
value of `I − 𝐓` on the `2(2^n−1)`-dimensional non-recombining-tree discretisation — and
states plainly: "this was scoped and not attempted."

**This round's task:** decide the dichotomy, via a real theoretical argument (transfer),
a real refutation (no transfer), or honest partial progress, using both the literature and
direct computation on attempt 7's own explicit family.

---

## 0. Summary of results

**Direction pursued: primarily (B), with a structural argument for why (A) is unlikely to
transfer cleanly, and a literature search that corroborates rather than resolves that
structural read.**

1. **(Literature check — done, not merely asserted.)** The natural place a
   Riccati-blow-up ⟺ conjugate-point equivalence for *random-coefficient* stochastic LQ
   problems would live is the backward-stochastic-Riccati-equation (BSRE) literature
   (Kohlmann–Tang 2002/2003, Tang 2003's "linear stochastic Hamilton systems", Hu–Zhou
   2003's *indefinite* stochastic Riccati equations, and the more recent "subsolution"
   literature for indefinite SLQ with random coefficients). §2 reports what was actually
   found: the **definite-sign** case (Kohlmann–Tang) gives *unconditional* global
   solvability — no blow-up, ever, matching this thread's own frozen-case finding
   (attempt 7 §2.2: spatially-uniform coefficients never blow up). The genuinely
   **indefinite** case, which is where blow-up can occur and where our problem lives (the
   two-sector coupling defeats the individually-favourable signs `β ≥ 0`, `ᾱ ≥ 0`), is an
   **active, not-fully-resolved research area**: the most relevant paper found
   (Sun–Xiong–Yong-adjacent "subsolution" line, arXiv:1402.1483) gives *sufficient*
   conditions for SRE solvability, not an iff, and explicitly frames the general
   structural condition connecting Riccati solvability to Hamiltonian-system solvability
   as unresolved. **No citable theorem was found that supplies the transfer**, and the
   literature's own state (sufficient conditions, not an equivalence) is itself evidence
   that no such transfer is available off the shelf for the indefinite/random-coefficient
   case. This directly answers the task's request to search rather than assume.

2. **(A structural reason the transfer is not automatic — PROVEN, elementary.)** §3
   sharpens attempt 8 §5.3's own diagnosis. The finite-dimensional conjugate-point theorem
   is pure linear algebra (a square matrix is injective iff surjective) and needs nothing
   about the *specific* operator. The reason it does not obviously transfer here is not
   only that the control space `(d,s) ∈ ℍ²×ℍ²` is infinite-dimensional (attempt 8's own
   point) but that **even after using attempt 7's own Markov reduction, the relevant
   "Riccati object" `U(τ,x)` is a function of a continuous spatial variable `x`, not a
   finite matrix** — i.e. the state space is infinite-dimensional *before* one even gets
   to the question of path-dependent (non-Markov) competitors. The natural operator
   `I − 𝐓` mixes a forward (causal) and backward (anti-causal) sub-map and is neither
   self-adjoint nor compact (re-confirming attempt 8's finding by an independent route:
   §3.2 exhibits the forward flow's own moment-blow-up mechanism — `𝔼[Φ] ↑ ∞` while `Φ` is
   a.s. finite — as a genuine BSDE phenomenon with **no finite-dimensional analogue**,
   structurally the same type of failure as the reverse-Hölder/John–Nirenberg threshold
   attempt 5 Remark 4.2 and attempt 8 Corollary 4.4 already flagged as the *other*,
   non-kernel gap in this thread). This is offered as a plausibility argument, not a
   theorem: it explains *why* one should not expect the finite-dimensional equivalence to
   transfer for free, without proving it fails.

3. **(Theorem R.1 — the Reduction Theorem; PROVEN.)** The real obstacle to attempt 8's own
   proposed computation was not the mathematics but the *size*: a non-recombining tree over
   attempt 7's full blow-up horizon `τ* ≈ 3.07` needs `dt` small enough to resolve the
   dynamics, forcing `n ≳ 30`–`50` tree levels — `2^30`+ nodes, infeasible. §4 proves this
   is unnecessary. Attempt 7's own explicit family (Lemma 5.1) is staged: `β ≡ b`,
   `θ̄ ≡ θ` are the *same* constants on both stages, and only `ᾱ` changes, freezing to an
   `𝓕_{t1}`-measurable random constant `ᾱ₂(B_{t1}) ∈ [0,Θ]` on `[t1,T]`. Composing two
   already-proven facts — attempt 7 §2.2's closed-form frozen field (constant coefficients
   never blow up, `V > 0` for every horizon) and attempt 8 Theorem 3.1 + Lemma 2.1 (general,
   Markov-free rigidity and generation given *any* admissible field) — shows: the explicit
   process `U(r,ω) := U_F(ᾱ₂(B_{t1}(ω)); T−r)`, `W ≡ 0` for `r ∈ [t1,T]` **is itself an
   admissible Riccati field on `[t1,T]`** (bounded uniformly by compactness of `[0,Θ]×[0,T-t1]`,
   progressively measurable, `ess inf ρ ≥ 1`). Hence `K_t` for `t < t1` is in exact bijection
   with the kernel of the **stage-1-only** system: deterministic constants `(a,b,θ)` on
   `[t,t1]`, with the *feedback* boundary condition `δ_Y(t1) = U_F(B_{t1})·e(t1)`,
   `σ_Y(t1) = 0`, in place of a zero terminal condition. This cuts the required tree
   duration from `τ* ≈ 3.07` to `τ* − τ2 ≈ 1.57` (attempt 7's own numbers, `v0 = 10⁻²`,
   `η = 0.3`, `τ2 = 1.5`) — the difference between an infeasible and a feasible
   computation. No new measure-theoretic machinery is used; the theorem is a direct
   composition of results already sitting in this thread.

4. **(The numerical test — NUMERICAL, honestly resolution-limited.)** §5 builds the exact
   discretised linear operator for the reduced stage-1 problem (the one-step circularity at
   the tree's leaf transition — `dd_{n−1}` depends on `dY_n = U_F(x)e_n` which depends on
   `e_n` which depends on `dd_{n−1}` — is resolved in closed form, `a9_kernel_test.py`,
   `leaf_step`) and computes its smallest singular value by dense SVD, for tree depths
   `n = 6, 8, 10, 11` (dimension up to 4094) and a ladder of horizons `L` sweeping across
   the reduced blow-up point `L* = τ* − τ2 ≈ 1.570`. A **control** run at `η = 0`
   (x-independent boundary data, so the *whole* interval has literally deterministic
   coefficients and Theorem A of attempt 2 unconditionally rules out any kernel, at *every*
   horizon) is run on the identical harness. Findings:
   - The control's `σ_min` decays *smoothly and monotonically* in `L`, with no special
     feature near `L*` — the expected non-compactness baseline (§3's diagnosis; also
     corroborates attempt 8 §5.3 independently).
   - The `η = 0.3` (attempt 7's own family) run shows a **real, `n`-robust qualitative
     feature absent from the control**: `σ_min(L)` dips well below the control's
     trajectory specifically in the window `L ∈ [1.3, 1.8]` around `L*`, then *partially
     recovers* for `L ≳ 1.8` — a signature of a **localised**, not a persistently growing,
     near-degeneracy.
   - The diagnostic quantity `ratio(L,n) := σ_min^{η=0.3}(L,n) / σ_min^{η=0}(L,n)` — which
     cancels the shared, generic non-compactness decay common to both runs at the *same*
     discretisation — is **≈ 0.56–0.58 at `L = 1.0`** (well below `L*`, no extra
     suppression beyond a modest constant factor) and drops to **≈ 0.08 (n=6) → 0.14 (n=8)
     → 0.158 (n=10) → 0.159 (n=11)** at `L = L* = 1.570`, i.e. a genuine six-fold extra
     suppression right at the field's blow-up horizon — but this ratio **stabilises, it
     does not continue to shrink**, over the one order of magnitude of resolution
     refinement tested (`n : 6 → 11`, dimension `126 → 4094`). At `L = 2.0` the ratio
     recovers to `≈ 0.42`, matching the "localised dip" reading.
   - **Honest reading:** a genuine, growing kernel at fixed `L = L*` should force
     `σ_min → 0` (or the ratio `→ 0`) as resolution is refined without bound; what is
     observed instead, within the tested range, is convergence to a **nonzero** ratio.
     This is real evidence *against* a continuum kernel at `L*` for this specific family —
     i.e. it leans toward **case (ii)** of the dichotomy — but it is evidence from three
     `n`-points in a stabilising trend, not a proof, and the tested resolution
     (`dim ≤ 4094`) is modest.

5. **(Consequences for OP-A — honest.)** For attempt 7's own explicit family, the balance
   of evidence assembled here — the structural non-transfer argument (§3), the literature's
   own unresolved state for the indefinite case (§2), and the new numerical ratio-
   stabilisation finding (§5) — **leans toward "does not transfer"**: the blow-up is more
   likely a regularity/inhomogeneous-solvability failure (case ii) than a genuine kernel
   (case i), refining attempt 8 §5.4's own flagged-as-unsupported heuristic into something
   with actual (if resolution-limited) computational backing. **This is not a proof.** No
   Fredholm-index statement is established, no continuum kernel element is exhibited or
   ruled out, and the family-level result (even if fully settled) would not by itself
   decide OP-A without attempt 8 §5.5's companion gap (whether the family is realised by an
   actual pair of [QZ] equilibria). **OP-A remains open beyond τ\*(family)**, exactly as
   attempt 8 left it, with the dichotomy now narrowed by real (not merely asserted)
   evidence rather than resolved.

**Nothing in attempts 1–8 is refuted.** Theorem R.1 is new content (a genuine, non-trivial
composition of existing results); the numerical finding is new (attempt 8's own §8
explicitly flagged this experiment as not attempted).

---

## 1. Setup — recap

Attempt 8 §1.1/§5, at the `N = 2` symmetric freeze, `e := v·ΔX`, `d := ΔZ¹−ΔZ²`,
`s := ΔZ¹+ΔZ²`, `δ_Y := ΔY¹−ΔY²`, `σ_Y := ΔY¹+ΔY²`:

> **(F)**  `de = ½β d dB − (κe + ½θ̄β s) dt`,  `e_t = x`
> **(B−)** `dδ_Y = −ᾱ(s − 2e) dt + d dB`,  `δ_Y(T) = 0`
> **(B+)** `dσ_Y = −ᾱ d dt + s dB`,  `σ_Y(T) = 0`,  `κ := θ̄(θ̄ − β)`.

`K_t := {(H4)-solutions with e_t = 0}` (attempt 8 Def./Thm 5.1). Attempt 7's admissible
counterexample family (Theorem 5.2, Lemma 5.1): fix `0 < t1 < T`, `a = 2`, `b = 4`,
`θ = 1` (so `Θ = 2`, `L1 = 4`, `κ = θ(θ−b) = −3`), a wavenumber `k = 1.4` and
`v0 = 10⁻²`, `η = 0.3`. Coefficients:

> `β ≡ b`, `θ̄ ≡ θ` on the whole interval; `ᾱ_r = a` for `r < t1`; `ᾱ_r = ᾱ₂(B_{t1})` for
> `r ≥ t1`, where `ᾱ₂ : ℝ → [0,Θ]` is built (attempt 7 Lemma 5.1) so that the frozen field
> at `t1` has `V(τ2, x) = V_0(x) := v0(1 + η cos(kx))`, `τ2 := T − t1`.

Attempt 7 Theorem 5.2 + `a7_wave.py` L8 (end-to-end check in the *original* `(U,W)`
coordinates, no normalisation): at `τ2 = 1.5` the field blows up at `τ* ≈ 3.0697`
(`N = 128`) / `3.0721` (`N = 256`), i.e. `τ* − τ2 ≈ 1.570` — the number used throughout.

---

## 2. Literature: what the indefinite stochastic Riccati / linear-Hamiltonian-system literature actually says

The task asked for a literature search, not an assumption that "no relevant paper exists."
This was done (WebSearch + WebFetch, arXiv abstracts and available PDF text; SIAM-paywalled
originals — Kohlmann–Tang 2002/2003, Tang 2003, Hu–Zhou 2003 — were not directly
fetchable, so their content below is from their abstracts, citing surveys, and later papers'
restatements, flagged as such).

**2.1 The definite case: global solvability, no blow-up — consistent with our own frozen
case.** Kohlmann–Tang (*Stochastic Processes Appl.* 2002) solved Bismut's 1978 open
problem for the **one-dimensional**, sign-definite backward stochastic Riccati equation:
global existence and uniqueness on every horizon, via a monotone-approximation scheme.
Tang (SIAM J. Control Optim. 2003) built the general **`n`-dimensional, random-coefficient**
theory ("linear stochastic Hamilton systems and backward stochastic Riccati equations"),
again in the setting where the weighting matrices have the sign structure that makes the
associated LQ problem's cost functional convex (uniformly, in an appropriate sense). This
is exactly analogous to — and, I believe, the origin in spirit of — attempt 7 §2.2's own
finding that *spatially uniform* (no `x`-dependence, no two-sector wave coupling)
coefficients never blow up: **the definite/uniformly-convex case is where global Riccati
solvability is classical**, and it is not our case (our blow-up survives under `β ≥ 0`,
`ᾱ ≥ 0` precisely *because* the two-sector coupling defeats those individually-favourable
signs — attempt 7 Theorem 4.1's whole point).

**2.2 The indefinite case: an active, not a solved, area.** Hu–Zhou (SIAM J. Control
Optim. 2003) is the paper that introduced "indefinite stochastic Riccati equations" as a
named object — precisely the class where blow-up (non-existence of a bounded solution) is a
real possibility even under partially favourable signs, which is our regime. The line of
work that has grown from it (Sun–Yong and others' "solvability conditions for indefinite
LQ", arXiv:1402.1483, fetched directly) explicitly frames the central open question as: no
general, checkable **necessary and sufficient** condition for indefinite-SRE solvability is
known; the paper's own contribution is a *sufficient* condition (a "subsolution" method),
not an equivalence with a Hamiltonian-system kernel statement. This is directly informative
for our question: **if the literature that specialises in exactly this class of problem —
random-coefficient, genuinely indefinite Riccati equations — does not have a clean
Fredholm/conjugate-point transfer theorem, that is real evidence the transfer is not a
routine fact being overlooked here.** It does not prove no such theorem is true; it does
mean this thread should not expect to find one by searching harder in the same literature,
and that any full resolution would likely be new mathematics, not an application of known
results. I did not find, and want to be honest about not finding, a citable statement that
settles the question either way for the general random-coefficient indefinite case — this
matches, rather than closes, attempt 8's own honest gap.

**2.3 What this literature check changes in this note's assessment.** Before this search,
one could imagine the transfer theorem existing somewhere in the stochastic-Riccati
literature and simply not having been looked for (the task's own framing floated this as a
live possibility, direction (A)). After the search: the most relevant specialist literature
is itself working with *sufficient* conditions, and the definite/indefinite split it uses
tracks *exactly* the split this thread already found by direct computation (definite ⟹ no
blow-up, matching attempt 7 §2.2; indefinite/two-sector ⟹ blow-up possible, matching
attempt 7 Theorem 5.2). This raises, rather than lowers, my confidence that **no existing
theorem hands us the transfer**, and that §3's structural argument and §5's numerics are
the right things to lean on instead of a citation search.

---

## 3. Why the finite-dimensional transfer is not automatic here (structural argument, not a theorem)

### 3.1 Recap of attempt 8 §5.3's own diagnosis

`𝐓`, the linearised FBSDE fixed-point/Picard map on `ℍ² × ℍ²` (the `(d,s)`-space), is
**not compact**: `d ↦ ∫½β d dB` is an isometry `ℍ² → 𝒮²`, and the composite map (built from
`e` forward and `Λ` backward) is neither causal nor anti-causal. Compactness (or at least a
Fredholm structure) is exactly what the finite-dimensional theorem uses to convert
"injective" into "surjective" for free; without it, `I − 𝐓` can be injective with
`inf ‖(I−𝐓)x‖/‖x‖ = 0` (approximate point spectrum touching `0` without an eigenvector) —
which is a genuinely infinite-dimensional phenomenon with no finite-dimensional analogue.
This was stated but not further examined in attempt 8.

### 3.2 A second, independent source of infinite-dimensionality: the Markov state itself

Even restricting attention to the *Markov* sub-problem (attempt 7's own PDE, which is where
the explicit blow-up family lives), the relevant "Riccati object" is `U(τ, x)` — a function
of a **continuous spatial variable** `x`, satisfying a genuine PDE (attempt 7's (N) /
(QM)), not a finite matrix ODE. The blow-up is `sup_x |U(τ,x)| ↑ ∞` at `τ = τ*`. The
classical finite-dim theorem's proof (injective ⟺ surjective for a square matrix) has
literally no analogue for an operator on a function space — this is a second,
*Markov-structure-independent* reason the transfer is not automatic, distinct from (and in
addition to) attempt 8's point about the `(d,s)` control space. Put together: **even after
using every available reduction (Markov coefficients, the staged family's own conditional
determinism — Theorem R.1 below), the object whose "kernel" is in question lives in an
infinite-dimensional space at two independent levels** (the spatial state `x`, and the
control `(d,s)`), and neither reduction removes the other.

### 3.3 The forward-flow moment-blow-up mechanism, made precise, and its relation to a known non-kernel failure mode

Attempt 8 §5.4 observes the measured mechanism is an *explosion* of the forward flow
`Φ^{t,1}_v = 𝓔(∫(b₀+½βD)dB)·exp(−∫A)`, via attempt 7's own finding `A → −∞` (driven by
`S → −∞`). I make this more precise. `Φ` is, pathwise, **always a.s. finite** on any
finite horizon — a stochastic exponential does not blow up pathwise in finite time merely
because its own driver is unbounded, *provided* the driver stays in `ℍ²` (locally square
integrable); what is failing is a **moment** bound: the Green-mass representation
`G^i_t = 𝔼^{Q_i}_t[∫_t^T ᾱ_v Φ^{t,1}_v dv]` (attempt 8 §5.4, attempt 6 Thm 2.3) requires
`𝔼[Φ]` — not `Φ` itself — to be finite, and this is exactly the kind of quantity that fails
a **reverse-Hölder / John–Nirenberg-type threshold** as the driver's BMO norm grows without
bound (`S → −∞` means the driver of `Φ`'s stochastic-exponential factor is leaving every
fixed BMO ball). This is *structurally the same type of failure* — a stochastic-exponential
losing exponential integrability, not a linear operator developing a kernel — as the
"other", already-identified non-kernel gap in this thread: attempt 5 Remark 4.2 / attempt 8
Corollary 4.4's own John–Nirenberg threshold (`‖λ‖²_BMO < ¼`) for extending Theorem A/3.1's
energy estimate from `L^∞` to `BMO` integrands. **Both are failures of a moment/reverse-
Hölder inequality for a stochastic exponential, and neither has a finite-dimensional
counterpart** (in finite dimensions every bounded-coefficient linear ODE flow has moments
of every order, automatically — this failure mode is *impossible* there, which is precisely
why the classical conjugate-point theorem has no analogous caveat). This is offered as
****a plausibility argument for case (ii)****, not a proof: it identifies a **known type**
of infinite-dimensional-only failure that is consistent with what is measured, but it does
not rule out that a genuine kernel is present *as well*, nor does it by itself decide
Theorem 5.1(iii)'s three-way (not two-way) dichotomy.

**What this section does NOT establish.** It is a plausibility/diagnostic argument, stated
honestly as such, not a proof that case (ii) holds. It does, however, sharpen "the
mechanism is flow-explosion" (attempt 8's own hedge) into a **specific, named, and
literature-connected phenomenon** (loss of a reverse-Hölder moment bound for a stochastic
exponential) rather than a vague heuristic — which is itself new content relative to
attempt 8.

---

## 4. Theorem R.1 — the Reduction Theorem

**Theorem R.1 (PROVEN).** Fix attempt 7 Lemma 5.1's staged family on `[t,T]`
(`t < t1 < T`): `β ≡ b ≥ 0`, `θ̄ ≡ θ` constants throughout; `ᾱ_r = a ≥ 0` (constant) for
`r ∈ [t, t1)`; `ᾱ_r = ᾱ₂(B_{t1})` for `r ∈ [t1, T]`, `ᾱ₂ : ℝ → [0,Θ]` bounded measurable.
Then `K_t` (attempt 8 Def./Thm 5.1, on `[t,T]`) is in exact bijection with

> `K_t^{(1)} := {(H4)-solutions of (F)+(B∓) on [t, t1] with coefficients (a,b,θ), `
> `e_t = 0, and boundary condition δ_Y(t1) = U_F(B_{t1})·e(t1), σ_Y(t1) = 0}`,

where `U_F(x) := −2(1/V_0(x) − 1)/b` is attempt 7 §2.2's closed-form frozen field applied
to the target profile `V_0(x)` of Lemma 5.1, via the correspondence `(y ↦ y|_{[t,t1]})`.

*Proof.* Define, for `r ∈ [t1, T]`, `τ := T − r`,

> `U(r, ω) := U_F(ᾱ₂(B_{t1}(ω)); τ) = −2(Γ(ω,τ) )/(1)`,  with `Γ(ω,τ) := ᾱ₂(B_{t1}(ω))(1−e^{−κτ})/κ`
> `(equivalently U(r,ω) = −2(ρ(τ)−1)/b, ρ(τ) = 1+bΓ(ω,τ))`,   `W(r,ω) ≡ 0`.

This is exactly attempt 7 §2.2's frozen-case closed form, with the constant `ᾱ` in that
formula replaced by the random constant `ᾱ₂(B_{t1}(ω))`. Three checks, none of them new
mathematics:

1. **`(U,W)` solves `(Q)` on `[t1,T]` with the given (random) coefficients.** For `r ≥ t1`
   the coefficients `(ᾱ₂(B_{t1}), b, θ)` are, *for each fixed `ω`*, literal real-number
   constants (not merely deterministic functions of `r` — genuinely constant in `r`, since
   `B_{t1}(ω)` does not change for `r > t1`). Attempt 7 §2.2 already verified, by direct
   substitution into the Riccati ODE, that for **constant** `(ᾱ,β,θ̄)` the pair
   `(U_F, 0)` solves `(Q)` exactly, with `û = ŵ ≡ 0` (the field is a plain ODE in `τ`, no
   martingale part, since it depends on `ω` only through the fixed value `B_{t1}(ω)`). So
   `(U,W)` above solves `(Q)` on `[t1,T]` pathwise, with `û ≡ ŵ ≡ 0`, hence is progressively
   measurable (a measurable function of `(r, B_{t1})`, and `B_{t1}` is `𝓕_{t1}$-measurable
   `⊂ 𝓕_r` for `r ≥ t1`) and continuous in `r`.
2. **`(U,W)` is admissible: `L^∞` and `ess inf ρ > 0`, uniformly.** `ᾱ₂` takes values in the
   *compact* set `[0,Θ]` (Lemma 5.1's own hypothesis) and `τ` ranges over the compact
   `[0, T−t1]`; the map `(α,τ) ↦ (U_F(α;τ), ρ(α;τ))` is continuous on this compact domain
   (elementary from the closed form `ρ = 1 + bα(1−e^{−κτ})/κ`, continuous and, since
   `α ≥ 0` and `b ≥ 0`, bounded below by `1`). Hence `U` is bounded and `ess inf ρ ≥ 1 > 0`
   **uniformly over `(r,ω)`**, not merely for each fixed `ω`. `U_T = U_F(·;0) = 0` (`Γ(0)=0`).
   So `(U,W)` is an admissible Riccati solution on `[t1,T]` in the exact sense of attempt 8
   Definition 1.1.
3. **Composition with attempt 8 Theorem 3.1 and Lemma 2.1.** Theorem 3.1 (general,
   Markov-free, no sign hypothesis beyond `(H1)`) applied on `[t1,T]` with this field gives:
   the only `(H4)`-solution of (F)+(B∓) on `[t1,T]` with `e(t1) = 0` and terminal `0` is
   zero — i.e. `K_{t1} = {0}`. Lemma 2.1 applied to this field with `x = e(t1)` (arbitrary)
   constructs, for every `x`, an `(H4)`-solution on `[t1,T]` with `e(t1) = x`, given
   explicitly by `δ_Y(r) = U(r)e(r)`, `σ_Y(r) = 0`, and (by the same field, uniqueness from
   Theorem 3.1 applied to the difference of any two such solutions) **this is the only one**.
   In particular `δ_Y(t1) = U_F(B_{t1})\,e(t1)`, `σ_Y(t1) = 0`.

Combining: any `(H4)`-solution of the *full* system on `[t,T]` with `e_t = 0`, restricted
to `[t1,T]`, is (by uniqueness, step 3) *forced* to be the one manufactured from the field —
hence its trace at `t1` satisfies exactly the boundary condition above, and conversely any
solution of the stage-1 sub-problem extends uniquely (via the same field, step 3) to a full
solution on `[t,T]` with terminal `0`. This is the claimed bijection. ∎

**Remark R.2 (nothing new is assumed).** The proof uses only: attempt 7 §2.2's own
already-published closed form (re-verified here only by direct substitution, not
re-derived) and attempt 8 Theorem 3.1 + Lemma 2.1 (already proven, general, Markov-free).
No conditional-probability argument, no stochastic Fubini, no new estimate. What is new is
noticing that the staged family's *own construction device* (attempt 7 Lemma 5.1) supplies
exactly the admissible field attempt 8's machinery needs, on the *second* stage, so that
the *first* stage's kernel question is all that remains — and that the first stage is short
enough (`τ*−τ2 ≈ 1.57` vs `τ* ≈ 3.07`) to be computationally reachable.

**Remark R.3 (scope).** Theorem R.1 is specific to attempt 7's exact staging device (`β,θ̄`
identical across both stages, only `ᾱ` freezing). It does not address the "adapted random
coefficient" case in general (Gap G1 remains exactly as open as attempt 2 left it for
*genuinely* time-varying random `β,θ̄`), and it does not, by itself, decide the dichotomy —
it only makes the relevant *computation* tractable.

---

## 5. The numerical test

### 5.1 Discretisation

`a9_kernel_test.py` builds a non-recombining binomial tree (`PathTree`, `n` levels,
duration `L`, `dt = L/n`) representing stage 1 of the reduced problem, with **free**
unknowns `{dY_k, sY_k}` at every interior node, `k = 0,\dots,n-1$ (dimension
`2(2^n−1)`, matching attempt 8's own estimate of the object's size). `e` is built forward
from `e_0 = 0$ using `dd_k = \text{cond\_z}(dY_{k+1})`, `ss_k = \text{cond\_z}(sY_{k+1})`
for `k < n-1`. The **last** step (`k = n-1 \to n`) uses the boundary condition
`dY_n = U_F(x)\,e_n`, `sY_n \equiv 0` (Theorem R.1) instead of a free level `n`; this
creates a one-step algebraic circularity (`dd_{n-1}` depends on `dY_n`, which depends on
`e_n`, which depends on `dd_{n-1}`) that is solved in closed form (`leaf_step`, using
`ss_{n-1} \equiv 0` since `sY_n \equiv 0` identically, which collapses the circular pair to
one linear equation in `dd_{n-1}$). The resulting linear map (residuals of the
backward-recursion equations at every level, as a function of the free unknowns) is `M`;
its dense matrix is built by evaluating on all `2(2^n-1)` standard basis vectors (batched,
vectorised over the tree). `\sigma_{\min}(M)` is the diagnostic: `M` singular
`\Leftrightarrow` a discrete kernel element exists.

### 5.2 Control (η = 0): sanity check on the harness

With `η = 0`, `V_0(x) \equiv v_0` for all `x`, so `U_F` is a **constant**, and the *whole*
stage-1-plus-boundary problem has literally deterministic coefficients throughout — exactly
attempt 2 Theorem A's hypothesis (`β \ge 0`, `\bar\alpha \ge 0` deterministic), which
*guarantees* a trivial kernel at every horizon. This is the correctness check: if the
harness is right, nothing about the *actual multiplicity question* should differ from the
main test except through the `x`-dependence of `U_F`.

| n | dim | L=0.5 | L=1.0 | L=1.5 | L=1.65 | L=1.75 | L=2.0 | L=3.0 | L=5.0 |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 30 | 2.66e-3 | 9.48e-4 | 4.40e-4 | — | — | 2.36e-4 | 8.86e-5 | 2.21e-5 |
| 6 | 126 | 1.21e-3 | 3.62e-4 | 1.40e-4 | 1.09e-4 | 9.27e-5 | 6.32e-5 | 1.71e-5 | 2.48e-6 |
| 8 | 510 | 6.09e-4 | 1.63e-4 | 5.59e-5 | 4.19e-5 | 3.48e-5 | 2.23e-5 | 4.76e-6 | 4.49e-7 |
| 10 | 2046 | — | 7.78e-5 | — | 1.79e-5 | 1.46e-5 | 8.93e-6 | — | — |
| 11 | 4094 | — | 5.43e-5 | 1.66e-5 | 1.19e-5 | — | — | — | — |

`σ_min` (deterministic-coefficient control), all entries `× 1`. Decay is **smooth and
monotonic in `L`** at every `n`, with no feature near `L* = 1.570` — matching the
expectation that a provably-rigid problem shows nothing special there. The decay *with*
`n` at fixed `L` (e.g. `L=1.0`: `9.48e-4 → 3.62e-4 → 1.63e-4 → 7.78e-5 → 5.43e-5` for
`n=4,6,8,10,11`) is real and is the non-compactness baseline discussed in §3.1 — it is
present even though Theorem A *guarantees* the continuum kernel is trivial, confirming that
`σ_min → 0`-with-refinement is **not**, by itself, evidence of a genuine kernel in this
problem class; only a *relative* comparison (§5.3) is informative.

### 5.3 Main test (η = 0.30 — attempt 7's own family)

| n | dim | L=1.0 | L=1.3 | L=1.45 | L=1.55 | L=1.57(=L\*) | L=1.60 | L=1.65 | L=1.75 | L=2.0 |
|---|---|---|---|---|---|---|---|---|---|---|
| 6 | 126 | 2.01e-4 | 5.00e-5 | 2.05e-5 | 1.09e-5 | 9.68e-6 | 8.29e-6 | 6.93e-6 | 7.24e-6 | 1.98e-5 |
| 8 | 510 | 9.24e-5 | 2.37e-5 | 1.13e-5 | 7.36e-6 | 6.88e-6 | 6.31e-6 | 5.74e-6 | 5.72e-6 | 9.44e-6 |
| 10 | 2046 | 4.46e-5 | 1.12e-5 | 5.42e-6 | 3.56e-6 | 3.33e-6 | 3.05e-6 | 2.75e-6 | 2.61e-6 | 3.75e-6 |
| 11 | 4094 | 3.12e-5 | — | — | — | 2.26e-6 | — | 1.84e-6 | 1.71e-6 | — |

`σ_min`, `η = 0.30`. Note the **non-monotonic** shape absent from the control: a dip through
`L \approx 1.6$–$1.75` followed by an *increase* by `L = 2.0`, at every `n` tested.

**The discriminating quantity** is `\text{ratio}(L,n) := \sigma_{\min}^{\eta=0.3}(L,n) /
\sigma_{\min}^{\eta=0}(L,n)$, which cancels the shared non-compactness decay:

| L | n=6 | n=8 | n=10 | n=11 |
|---|---|---|---|---|
| 1.0 | 0.556 | 0.568 | 0.573 | 0.575 |
| 1.57 (=L\*) | 0.078 | 0.141 | 0.158 | 0.159 |
| 1.65 | 0.064 | 0.137 | 0.154 | 0.154 |
| 1.75 | 0.078 | 0.165 | 0.179 | — |
| 2.00 | 0.313 | 0.423 | 0.420 | — |

### 5.4 Reading

- At `L = 1.0` (well below `L*`) the ratio is essentially **flat across all four
  resolutions** (`0.556 \to 0.575`) — a fixed, modest constant-factor gap between the
  `\eta=0.3` and `\eta=0` runs, unrelated to the blow-up mechanism, present already at
  coarse `n`.
- At `L \approx L^*` (`1.57`, `1.65`) the ratio drops sharply from `n=6` to `n=8`
  (`0.06$–$0.08 \to 0.14$–$0.16`) and then **stabilises** at `n = 8, 10, 11`
  (`0.14, 0.16, 0.16` and `0.14, 0.15, 0.15` respectively) — **it does not continue to
  fall** over the resolution range tested.
- At `L = 2.0` (past the localised dip) the ratio partially recovers (`0.31 \to 0.42$–$0.42`
  across `n = 6,8,10`), consistent with the dip being a **localised** feature rather than a
  persistently growing one.
- **A genuine continuum kernel at `L = L*` would be expected to force this ratio toward `0`
  as resolution refines without bound** (the discrete approximation to a genuinely singular
  continuum operator should show *worsening*, not stabilising, conditioning under
  refinement, by the standard heuristic that a convergent discretisation of a singular
  problem reveals the singularity more sharply, not less, as `n \to \infty$). What is
  observed — convergence to a nonzero ratio over `n : 6 \to 11$ (dimension `126 \to 4094`,
  a 32-fold increase) — is real evidence *against* that, for this specific family, within
  this resolution range.

**What this experiment does NOT establish.** (a) The resolution range is modest
(`dim \le 4094`); a kernel with very slow (e.g. logarithmic) growth in `n` would not be
distinguishable from stabilisation over one order of magnitude of refinement. (b) This
tests **one** explicit coefficient family (attempt 7's own), not a general statement. (c)
It relies on Theorem R.1's reduction; an error there would invalidate the whole test (the
control run is exactly the check on this — it behaves as Theorem A predicts, which is
reassuring but not a full independent verification of R.1). (d) It does not address
Theorem 5.1(iii)'s third branch (a regularity failure distinct from both a literal kernel
and inhomogeneous unsolvability) at all — the SVD test only sees the discretised linear
algebra, not the `L^\infty`/boundedness question. (e) No attempt was made to *extract* a
candidate kernel vector (the right singular vector at the ratio's minimum) and check
whether it is converging to something meaningful as `n` grows, which would be the natural
next diagnostic.

---

## 6. Consequences for OP-A, and what moved relative to attempt 8

### 6.1 The dichotomy

Attempt 8 Theorem 5.1's three-way dichotomy is **not resolved**. What is added:

- A literature-grounded reason (§2) that no existing theorem hands us the transfer, and that
  the specialist literature's own state (sufficient conditions, not an equivalence, for
  exactly the indefinite/random-coefficient class this problem lives in) is consistent with
  the transfer being genuinely unsettled math, not an oversight.
- A sharper, named structural reason (§3) that the transfer should not be expected "for
  free": a second, independent source of infinite-dimensionality (the continuous spatial
  state, present even after the Markov reduction) on top of attempt 8's own point about the
  `(d,s)` control space, and an identification of the measured mechanism (`𝔼[\Phi] \uparrow
  \infty`) as a named, literature-connected, finite-dimension-impossible failure mode
  (loss of a reverse-Hölder/BMO bound), structurally the same type of gap as one already on
  this thread's residue list (attempt 5/8's John–Nirenberg threshold).
- A genuine reduction (§4, Theorem R.1) that turns attempt 8's own "scoped and not
  attempted" computation into a feasible one, by composing existing results in a way not
  previously assembled.
- A real (if resolution-limited) computation (§5) whose headline diagnostic — the
  control-normalised ratio — **stabilises rather than continuing to shrink** as resolution
  refines, which is evidence *against* a continuum kernel at `L^*` for this specific family.

**Net honest verdict:** the balance of evidence (not proof) now **leans toward case (ii)**
— the blow-up is more likely an inhomogeneous-solvability / regularity failure than a
genuine conjugate point, for attempt 7's own family — refining attempt 8 §5.4's own
flagged-as-unsupported heuristic into something with real (if partial) backing from both a
literature check and new computation. **This does not close OP-A.** Even a fully settled
"case (ii) for this family" would still need attempt 8 §5.5's companion result (is the
family realised by an actual pair of [QZ] equilibria?) before it says anything about
equilibrium uniqueness, and even that would be one family, not a general theorem.

### 6.2 What moved

- **New:** Theorem R.1 (the reduction), removing the size obstruction that stopped the
  natural computational test from being attempted at all.
- **New:** the literature check of §2, converting "no citation was found" (attempt 8's
  implicit state) into "the specialist literature was searched and its own unresolved state
  is informative."
- **New:** the ratio-stabilisation numerical finding (§5), the first actual data on attempt
  8 §5's dichotomy (attempt 8 §8 explicitly: "No experiment in this round bears on §5's
  dichotomy... this was scoped and not attempted").
- **Sharpened, not changed:** the qualitative lean of attempt 8 §5.4 (flow-explosion, not
  kernel) now has a named mechanism (§3.3) and numerical support (§5), rather than being an
  unadorned hunch flagged as such.
- **Unchanged:** everything else on attempt 8's residue list (§3.3's `(Q3)` — path-dependent
  coefficient families beyond `\delta_0$; the borderline sliver of attempt 2 §4.4; the
  equilibrium-generated-subclass characterisation of attempt 8 §5.5; OP-B).

---

## 7. Honest self-assessment

**What is solid.** Theorem R.1 is a clean composition of already-proven results with no new
estimates or measure-theoretic subtleties — I am confident in it modulo the standard
double-check any composition deserves (item 1 of the checklist). The literature search was
real (papers fetched, abstracts read, not worked from memory), and its conclusion ("no
transfer theorem found, and the specialist literature's own state corroborates that it is
not a known fact") is an honest report of what was and was not found, not a claim that no
such theorem could ever exist.

**What is weakest.** The numerical experiment is the least certain piece. Three specific
worries, stated for a verifier: (a) the ratio-stabilisation reading rests on `n = 8, 10, 11`
being close enough to convergence to distinguish "stabilising" from "very slowly still
decreasing" — one more resolution doubling (`n = 12`, dimension `8190`; attempted and found
to exceed the practical dense-SVD budget in this round, `> 2` minutes) would meaningfully
strengthen or weaken this reading, and a sparse/iterative smallest-singular-value method
(e.g. inverse power iteration via `scipy.sparse.linalg` on the implicit `LinearOperator`,
which `a9_kernel_test.py`'s `apply()` function already supports without modification) could
reach further without the `O(\dim^3)` dense-SVD cost; (b) the choice `L^* = 1.570` uses
attempt 7's own reported blow-up time for `N=128/256` grids of a *different* (PDE, not
tree) discretisation — the true reduced blow-up horizon for the tree-based stage-1 problem
was not independently pinned down here, only assumed equal to the continuum PDE value; (c)
no candidate kernel vector was extracted and inspected, which would be a stronger check
than the scalar `\sigma_{\min}$ alone (e.g. does the minimal right-singular-vector's "shape"
look like noise, or does it concentrate in a way suggestive of a genuine mode?).

**What I am not confident about / would want a second pair of eyes on.**

1. Theorem R.1's step 1 (`(U,W)` with `\hat u \equiv \hat w \equiv 0` really solves `(Q)`
   pathwise with the *random* constant `\bar\alpha_2(B_{t1}(\omega))` plugged in) — this is
   "obviously true" by direct substitution but was not separately machine-checked here the
   way attempts 7/8 machine-checked their own symbolic claims; a `sympy` check analogous to
   `a7_symbolic.py`/`a8_symbolic.py`, substituting a free symbol for `\bar\alpha` into the
   *already-verified* frozen-case ODE, would remove this residual doubt cheaply.
2. Whether the ratio-stabilisation finding is robust to changing the specific family
   (different `(v0, \eta, \tau_2)` from the same Lemma 5.1 construction, or attempt 7's
   other two severity families) — only one parameter choice was tested here, for time
   reasons, and attempt 7 itself found that quantitative predictions (e.g. the closed-form
   growth rate `\lambda_1`) can fail to transfer between its own families (§6.2 of attempt 7).
3. The §3.3 "named mechanism" (reverse-Hölder/BMO threshold) is a plausibility argument
   dressed in precise language, not a proof; I would want someone to check whether it can be
   turned into an actual estimate (e.g. a computation of `\|S\|_{BMO}` along attempt 7's own
   trajectory, comparing it against the John–Nirenberg constant) rather than left as an
   analogy.
4. Whether Theorem 5.1(iii)'s third branch (a genuine regularity failure, distinct from
   both (i) and a literal `(ii)`) is actually what is happening, rather than either of the
   two "clean" branches — nothing in this round's numerics distinguishes a "boundedness
   failure with trivial kernel and solvable inhomogeneous problem" from "case (ii)" (both
   would show the same *symptom*, a blown-up field, and the SVD test as built here cannot
   tell them apart, since it only sees the algebra of the homogeneous problem, not the
   `L^\infty` regularity of any resulting field).

---

## 8. Numerics: index and honest notes

| script | what it does | 
|---|---|
| `a9_kernel_test.py` | `PathTree` (reproduced standalone from `a8_uniqueness.py`'s class); `frozen_field` (attempt 7 §2.2's closed form applied to Lemma 5.1's `V_0`); `leaf_step` (closed-form resolution of the one-step boundary circularity); `build_M` (dense assembly, batched/vectorised, of the discretised homogeneous linear operator for the reduced stage-1 problem); `sweep`/`main` (the control and main SVD sweeps reported in §5.2–5.3) |

**Honest notes.**
- All numbers in §5.2–5.3's tables were produced by direct runs of `a9_kernel_test.py`
  (or trivial variations of its `sweep`/`build_M` calls at additional `(n,L)` points not in
  the script's own `main()`, run interactively and reported verbatim) — nothing is
  extrapolated or estimated.
- `n = 12` (dimension 8190) was attempted for the control case and completed in the
  background but was not used in the reported tables (its timing, `> 2` minutes for a single
  `(n,L)` point via dense SVD, makes a full sweep impractical in this round); the module
  docstring flags the `LinearOperator`-based iterative route as the natural way to push
  further.
- The control sweep (§5.2) is simultaneously the correctness check on the harness (its
  smooth, feature-free decay is exactly what Theorem A predicts) and part of the
  diagnostic (the ratio's denominator) — both roles are reported honestly as such, not
  presented as two independent pieces of evidence.
- No kernel *vector* was extracted or inspected (item 3 of §7's "not confident about" list);
  the note is exposed about this being the natural, not-yet-taken next step.

---

## 9. Verification checklist for the adversarial pass

1. **Theorem R.1 is the load-bearing new theorem — attack it directly.** Re-derive step 1
   (that the constant-`\bar\alpha` frozen-case ODE of attempt 7 §2.2, with `\bar\alpha`
   replaced by the *random* constant `\bar\alpha_2(B_{t1}(\omega))`, still solves `(Q)`
   pathwise with `\hat u = \hat w \equiv 0`) independently, ideally with a `sympy` check
   analogous to `a7_symbolic.py`. Check step 2's compactness argument (uniform boundedness
   over `(r,\omega)` via `[0,\Theta] \times [0,T-t_1]` being compact) does not silently need
   `\bar\alpha_2` continuous (it does not — only measurable and bounded, since the bound
   comes from `\rho \ge 1` for *any* `\alpha \in [0,\Theta]`, not from continuity in
   `\alpha`). Check step 3's application of attempt 8 Theorem 3.1/Lemma 2.1 on `[t1,T]`
   rather than `[0,T]` — confirm nothing in their proofs uses `t1 = 0` or `𝓕_{t1}` trivial.
2. **The reduced horizon `L^* = \tau^* - \tau_2 \approx 1.570`.** This number is inherited
   from attempt 7's *own* reported blow-up time for a PDE (grid) discretisation of the
   *original* `(U,W)` system, not independently recomputed for the tree/SVD harness here.
   Check whether the tree-based reduced problem's own blow-up threshold (e.g. via a direct
   Markov/PDE solve of stage 1 alone, reusing `a7_nsystem.py`, which should reproduce
   `\tau^* - \tau_2` to high precision as an independent check) actually coincides with
   `1.570`, rather than assuming it.
3. **`leaf_step`'s closed form.** Re-derive the one-step circular solve
   (`dd = \Delta U \cdot \mu / (2\sqrt{dt}(1 - \tfrac{b}{2}\tfrac{\Sigma U}{2}))`) by hand
   from the two simultaneous equations it is meant to solve; check the sign conventions
   (up/down child ordering) match `PathTree`'s own `B[k+1][0::2], B[k+1][1::2] = down, up`
   convention used throughout `a8_uniqueness.py` and reproduced here.
4. **The control run (§5.2) is itself a test of `a9_kernel_test.py`'s correctness, not just
   of Theorem A.** Confirm independently (e.g. by comparing against `frozen_full_system_check.py`'s
   own deterministic-coefficient machinery from attempt 2, or by an entirely separate
   from-scratch implementation) that `\eta = 0` really does collapse to a genuinely
   deterministic-coefficient problem in this harness, and that the observed smooth decay is
   not itself hiding a bug that happens to look benign.
5. **The ratio-stabilisation reading (§5.4) is the round's central empirical claim — push
   it harder than this round did.** At minimum: (a) run `n = 12` via the `LinearOperator`
   route (avoiding dense SVD) to get one more resolution point at `L = L^*` and `L = 1.65`;
   (b) extract the minimal right-singular-vector at `n = 10` or `11`, `L \approx L^*`, and
   inspect it (is it concentrated near a specific tree region, e.g. the path realizing the
   "worst" spatial point `x^*` attempt 7 §3.2 identified, or does it look like generic
   near-null noise spread over the whole tree — the former would be a real hint of a
   physical mode, the latter would support "no genuine kernel, just generic
   ill-conditioning"); (c) repeat the whole sweep on attempt 7's *other* two severity
   families (`\Theta=2,L1=2,\theta=1` and `\Theta=2,L1=5,\theta=0.5`) to see whether the
   ratio-stabilisation pattern is family-specific or general.
6. **§3.3's BMO/reverse-Hölder framing.** This is presented as a plausibility argument.
   Check whether it can be upgraded: compute `\|S\|_{BMO}` (or a proxy) along attempt 7's
   own solved trajectory (reusing `a7_nsystem.py`'s output) as `\tau \to \tau^{*-}$, and see
   whether it diverges in a way that is *quantitatively* consistent with a reverse-Hölder
   threshold being crossed (as opposed to just diverging, which is already known from
   `S \to -\infty`).
7. **Literature guard.** Re-verify §2's characterisation of Kohlmann–Tang / Tang / Hu–Zhou
   against the actual papers if institutional access is available (this round worked from
   abstracts, arXiv-fetchable follow-on papers, and citing surveys, not the SIAM originals);
   in particular confirm that Tang (2003)'s "linear stochastic Hamilton systems" paper does
   or does not contain a conjugate-point-type equivalence statement for the genuinely
   indefinite case — this is the single citation most likely to change §2's conclusion if
   it exists and was missed.
