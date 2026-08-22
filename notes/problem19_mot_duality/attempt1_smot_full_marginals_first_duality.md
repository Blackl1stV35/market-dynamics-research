# Problem 19 — Multi-marginal (super)martingale optimal transport duality for path-dependent costs

**Attempt 1.** Branch `attempts/problem19-smot-full-marginals-duality`, written 2026-08-22.
New problem thread (grand-challenge tier). This round's scoped target and result, in one
paragraph:

> **Result (headline).** For continuous-time SUPERMARTINGALE optimal transport on the Skorokhod
> space `D([0,1],R)` with an arbitrary time-set of marginal constraints `T ⊆ [0,1]` — including a
> full continuum `T = [0,1]` — and a general path-dependent reward `ξ` that is bounded from above
> and upper semicontinuous for Jakubowski's S-topology: (i) the set of supermartingale transport
> plans is S-tight, and when every point of `T` is a right-condensation point of `T` it is closed,
> so a primal OPTIMIZER EXISTS; (ii) the infinitely-many-marginal problem is the limit of
> finitely-many-marginal problems along refining grids; and (iii) the FIRST (Kantorovich,
> marginal-penalization) DUALITY holds with ZERO GAP, `P(µ) = D1(µ)`, both for finitely many
> marginals and — combining (ii) — for the full continuum. This is the supermartingale analogue
> of Guo–Tan–Touzi (2017), which is martingale-only; for supermartingales the only known
> continuous-time duality (Bayraktar–Deng–Norgilas 2023+) is for one specific
> Spence–Mirrlees-type cost family under heavy marginal-regularity assumptions. The proofs are
> NOT verbatim transcriptions: the martingale arguments genuinely break in two places
> (uniform integrability of intermediate marginals FAILS for supermartingales — we give an
> explicit escaping-mass example — and initial-time moments are uncontrolled without a
> constraint at `t = 0` — second explicit example); both breaks are repaired by a one-sided
> truncation argument specific to supermartingales (concave nondecreasing transforms preserve
> supermartingality) that has no martingale counterpart.

**Status labels used below** (house convention): PROVEN (full proof written here),
PROVEN-modulo (proof here relies on a precisely-cited external theorem used as a black box),
NUMERICAL (machine-checked on discretized instances, no proof), OPEN (precisely stated, not
resolved).

Code: `research/problem19_mot_duality/p19_smot_lp.py` (LP experiments on discretized
instances). Results quoted in §8 are read from
`research/problem19_mot_duality/results/p19_lp_results.json`.

---

## 0. Placement in the problem-19 territory, and what this round does NOT do

Problem 19 asks, for continuous-time (super)martingale optimal transport with a continuum of
marginal constraints and GENERAL path-dependent costs: (a) existence of an optimal coupling,
(b) strong duality with the robust pricing–hedging dual, (c) uniqueness of the optimizer.
This is explicitly grand-challenge tier; the task brief instructs to attack the sharpest
tractable sub-question, not force full resolution.

After reading the primary sources (§1), the decisive scoping fact is: **for MARTINGALES,
(a)+(b in its first, Kantorovich form, and its pathwise forms modulo their finite-marginal
theorems) with a continuum of marginals and S-usc path-dependent costs is ALREADY SOLVED by
Guo–Tan–Touzi (SPA 2017)** — their Theorem 3.16 handles arbitrary `T ⊆ [0,1]`. The genuinely
open, sharply-scoped slot adjacent to it is the SUPERMARTINGALE side (the "SMOT" of the problem
statement): Bayraktar–Deng–Norgilas pose the continuous-time full-marginals SMOT problem, prove
weak duality only, and obtain strong duality solely for one specific cost family
(`c ∈ C³`, `c(x,x)=c_y(x,x)=0`, `c_xyy<0`, `c_xy>0`) under a heavy regularity package on the
marginals (their Assumption 3.1: `C⁴_b` distribution function, positive densities, Dispersion
Assumption), by explicitly constructing an optimal hedge. No general-cost duality theorem for
continuous-time supermartingale transport exists in the literature (checked broadly, §1.7).

**This round proves the supermartingale analogue of the GTT architecture up to and including
the first duality** (marginal-penalization / Kantorovich form), for general S-usc bounded-above
path-dependent costs, general PCOCD marginal families (no density, no dispersion, no
smoothness), and marginal time-sets up to the full continuum. It does NOT prove: the pathwise
semi-static superhedging dualities (`D2`/`D3`-type, with the sign-constrained dynamic hedge
`H ≥ 0` appearing in BDN's dual — this needs the dynamic-programming half of GTT (their §5)
adapted to supermartingale models; deferred with a precise plan, §9); uniqueness (open even in
the martingale case at this generality); costs of BDN's unbounded quadratic-variation type
(their `C(x) = ½∫c_yy(x_t,x_t)d[x]^c_t + Σ c(x_{t-},x_t)` is neither bounded above in general
nor S-usc; the two results are genuinely complementary — §7).

One further honest flag up front: our continuum-to-finite reduction (Theorem 5.3) is stated for
`T = [0,1]` (the flagship case; more generally the proof needs every constrained time to be
approximable through constrained times from BOTH sides in the sense used there). In the course
of adapting the proof we found that the general-`T` form of the corresponding martingale
statement ([GTT, Prop. 3.15(i)]) invokes "the same arguments as their Lemma 3.7", which are
available only under their `T₀ = T` structure; at a right-isolated point of `T` the marginal
identification of a limit of optimizers does not follow as stated (the escaping-jump mechanism
of their own Example 3.8 is exactly the obstruction). We do not claim their statement is false
— for S-usc `ξ` the value conclusion plausibly survives — but a different argument appears to
be needed there; see Remark 5.4. Our own statements are scoped to avoid the gap.

## 1. Primary sources actually read, and the exact known frontier

All items below were fetched and read this round (arXiv full texts extracted to plain text where
needed; the GTT and BDN papers were read in the original, section by section — the load-bearing
hypotheses below are quoted from the papers themselves, not from memory).

**1.1 Beiglböck–Henry-Labordère–Penkner (F&S 2013; arXiv:1106.5929).** Discrete time, finitely
many marginals. Establishes the mass-transport formulation of model-independent bounds and
proves "there is no duality gap" (their abstract) for the semi-static dual; primal attainment
holds under compactness-type conditions, dual attainment fails in general. Foundational, but
one-period-per-marginal and discrete-time.

**1.2 Beiglböck–Nutz–Touzi (Ann. Probab. 45(5), 2017; arXiv:1507.00671).** ONE time step, two
marginals on the line. Their Theorem 7.4: for Borel `f : R² → [0,∞]` and `µ ≤_c ν`,
`S_{µ,ν}(f) = I_{µ,ν}(f)` — complete duality with NO regularity on `f`, but only in the
QUASI-SURE formulation: dual triplets `(φ, ψ, h)` with `φ(X)+ψ(Y)+h(X)(Y−X) ≥ f(X,Y)`
`M(µ,ν)`-q.s., integrability in the "concave moderator" sense. Their Examples 8.1–8.2:
pointwise duality has a genuine gap even for bounded lsc `f`, and pointwise dual optimizers can
fail to exist — the quasi-sure relaxation is essential, not technical. The paper does not treat
multi-marginal or continuous time. Lesson imported here: at the fully-general-cost level one
must expect quasi-sure formulations; our first duality avoids this by keeping the marginal
penalization static (the dual variable is a finite vector of vanilla payoffs, no dynamic part).

**1.3 Guo–Tan–Touzi (SPA 127(3), 2017; arXiv:1507.01125) — the paper this round extends.**
Continuous time, `Ω = D([0,1], R^d)`, martingale measures `M`, marginal family
`µ = (µ_t)_{t∈T}`, `T ⊆ [0,1]` ARBITRARY with `1 ∈ T` (a càdlàg peacock). Primal
`P(µ) = sup_{P∈M(µ)} E^P[ξ(X)]`. Three duals: `D1` (Lagrangian penalization of the marginal
constraints by finitely many static vanilla payoffs `λ ∈ Λ^T`, inner sup over ALL martingale
measures), `D2` (static + an `M⁺`-supermartingale deducted, quasi-sure flavor), `D3` (static +
pathwise stochastic integral of a left-continuous bounded-variation dynamic strategy). Their
results, with exact hypotheses:
- Lemma 3.7: if `P^n ∈ M(µ^n)` and `µ^n → µ` in `W1^T`, the sequence is S-tight and every limit
  is a martingale measure; if moreover `T₀ = T` (every `t ∈ T` is `1` or has `[t,t+ε) ∩ T`
  uncountable) the limit is in `M(µ)`. Their Example 3.8 shows closedness FAILS for `T = {0,1}`
  (a jump escaping to `0+`).
- Theorem 3.11: `T` finite, `ξ` bounded from above + Assumption 3.9 (S*-usc jointly with
  convergence at the grid times) + Assumption 3.10(1) (a modulus bound for the "forward-freeze"
  time change `f_ε`): then `P(µ) = D1(µ)`; if `ξ` bounded and (2.5) (positive prices, `µ_0=δ_1`)
  also `= D2(µ)`. Theorem 3.13: adding Assumption 3.12 (local uniform continuity in a
  piecewise-Skorokhod metric `ρ_T`), `P(µ) = D3(µ)`.
- Proposition 3.15 + Theorem 3.16: `ξ` S*-usc bounded from above, ANY `T`: `P(µ|T_n) → P(µ)`
  along refining grids dense in `T` for the lower-limit (Sorgenfrey) topology, hence `P = D1`
  (and `= D2 = D3` under the extra assumptions) for arbitrary `T`, granted the finite-`T`
  dualities. Existence of a primal optimizer under `T₀ = T`.
- Machinery: Jakubowski's S-topology. Crucially their Theorem A.1(i) (= Jakubowski 1997,
  Thm 3.11 + §4) is stated for SUPERMARTINGALES: a sequence of laws under which `X` is a
  supermartingale with `sup_n sup_t E^{P_n}|X_t| < ∞` is S-tight. GTT use it for martingales;
  we use it in its native generality.

**1.4 Bayraktar–Deng–Norgilas (arXiv:2212.14174; Frontiers of Math. Finance 2023) — the
"Supermartingale Brenier" paper.** `Ω = D([0,1],R)`, supermartingale measures `S∞`, FULL
marginals `µ = (µ_t)_{t∈[0,1]}`. Nonemptiness of `S∞(µ)` iff `(µ_t)` is nondecreasing in
convex-decreasing order and right-continuous (they cite Ewald–Yor; the family is then a PCOCD).
Their cost: `C(x) = ½∫₀¹ c_yy(x_t,x_t) d[x]^c_t + Σ_{0≤t≤1} c(x_{t-},x_t)` for
`c ∈ C³` with `c(x,x) = c_y(x,x) = 0`, `c_xyy < 0`, `c_xy > 0` (Assumption 2.2; the
supermartingale Spence–Mirrlees family, arising as the Föllmer-limit of `Σ c(x_{t_{k-1}},x_{t_k})`,
their Lemma 2.3). Dual `D∞`: static calendar of vanillas `λ(x,dt) = λ₀(t,x)γ(dt)` over ALL
maturities plus a dynamic part `H·X` with `H ≥ 0` predictable ("no short-selling"), weak duality
`P∞(µ) ≤ D∞(µ)` stated in general. STRONG duality `P∞ = D∞` is proved ONLY under their
Assumption 3.1 on the marginals ((i) weak-continuity in `t`, (ii) `F ∈ C⁴_b`, positive
densities, (iii) the Dispersion Assumption: a single interval on which the density decreases
between any two close maturities), and only for the Assumption-2.2 cost family — by explicitly
constructing the optimal superhedge for the (decreasing) supermartingale Fréchet–Hoeffding-type
coupling built as a limit of one-period couplings (a local Lévy process à la Carr et al.). The
structural property their proof actually uses is the supermartingale Spence–Mirrlees sign pair
(`c_xy > 0`, `c_xyy < 0`), which makes the one-period DECREASING supermartingale coupling of
Nutz–Stebegg optimal at every step and lets the optimal dual be written in feedback form. What
is simply unaddressed there: any cost outside this family, any marginals outside Assumption 3.1,
and any duality mechanism that does not go through an explicit optimizer.

**1.5 Nutz–Stebegg (Ann. Probab. 46(6), 2018; arXiv:1609.02867).** One-period supermartingale
transport. Strassen-type result (their Prop. 2.1): `S(µ,ν) ≠ ∅` iff `µ ≤_cd ν`, where `≤_cd` is
the convex-decreasing order (`µ(φ) ≤ ν(φ)` for all convex nonincreasing `φ`). Canonical
increasing/decreasing couplings, shadow construction. This supplies the one-period existence
input we use for finite grids.

**1.6 Guyon (SSRN 3397382; F&S 2024) and Guyon–Bourgey (SSRN 4315084).** The joint SPX/VIX
calibration puzzle: a DISCRETE-TIME (two SPX maturities + one VIX maturity) nonparametric
model, built as a dispersion-constrained martingale Schrödinger/Sinkhorn problem; the 2024
refinement adds Newton–Sinkhorn acceleration. Through (entropic) duality it yields a
joint-arbitrage-freeness characterization. These are regularized, discrete-time, numerical
constructions — they do not state or prove the continuous-time structural duality of problem 19,
which is exactly why the continuum-marginals question stays open on the SPX/VIX side.

**1.7 Fresh-literature sweep (checked 2026-08-22).** arXiv:2603.10857 (Che–Lin–Yang–Hu–Fang,
2026, "SPX-VIX Risk Computations via Perturbed Optimal Transport"): computational/perturbative
(Fisher-information linearization of the entropic MOT calibration for fast risk scenarios);
proves no structural duality/existence/uniqueness theorem. arXiv:2603.27940
(Deng–Guo–Norgilas 2026, "Stability of supermartingale optimal transport problems"): weak SMOT
on `R`, TWO marginals, stability of couplings in adapted Wasserstein under `W_r`-perturbation of
the marginals + monotonicity principle — no continuum of marginals, no duality theorem.
Cheridito–Kiiski–Prömel–Soner (Math. Ann. 2021, arXiv:1904.04644): continuous paths, martingale
duality — martingale-only. Källblad–Tan–Touzi (AAP 27(2), 2017): optimal Skorokhod embedding
given full marginals (Azéma–Yor peacocks) — continuous-martingale/SEP route, martingale-only.
Henry-Labordère–Tan–Touzi (SPA 2016): martingale Brenier with full marginals — the martingale
predecessor of BDN, same specific-cost scope. Searches for continuous-time supermartingale
transport duality (S-topology / Skorokhod space / full marginals) return nothing beyond BDN's
specific-cost result: **the general-cost continuous-time SMOT duality slot is open**, and this
note fills its first (Kantorovich) layer.

## 2. Setting and definitions

We work on `Ω := D([0,1], R)`, the Skorokhod space of real càdlàg paths, with canonical process
`X = (X_t)_{0≤t≤1}`, canonical filtration `F_t = σ(X_u, u ≤ t)`, and `𝒫 := 𝒫(Ω, F_1)` the
probability measures on it. Everything below is one-dimensional to match the existence input
(Nutz–Stebegg / Ewald–Yor are stated on `R`); the tightness/closedness/duality arguments are
dimension-free and we flag in Remark 6.6 exactly which single input blocks `R^d`.

**Definition 2.1 (supermartingale measures).** `𝒮 ⊆ 𝒫` is the set of `P` under which `X` is a
`P`-supermartingale for the canonical filtration: `E^P|X_t| < ∞` for all `t` and
`E^P[X_t | F_s] ≤ X_s` `P`-a.s. for all `s ≤ t`.

**Definition 2.2 (convex-decreasing order; PCOCD).** For `µ, ν` probability measures on `R`
with finite first moments, `µ ≤_cd ν` iff `µ(φ) ≤ ν(φ)` for every convex nonincreasing
`φ : R → R` (values in `(−∞, +∞]` allowed via monotone limits). Let `T ⊆ [0,1]` with
`{0,1} ⊆ T` (standing; see Example 3.1 for why `0 ∈ T` is not cosmetic). A family
`µ = (µ_t)_{t∈T}` of finite-first-moment probabilities is a **PCOCD** (s-peacock) if
`µ_s ≤_cd µ_t` whenever `s ≤ t`, `s,t ∈ T`, and `t ↦ µ_t` is right-continuous on `T` for weak
convergence. Write `𝒫^T_cd` for the set of PCOCDs. (Orientation check, derived not recalled:
if `X` is a supermartingale and `φ` convex nonincreasing, Jensen gives
`E[φ(X_t)|F_s] ≥ φ(E[X_t|F_s]) ≥ φ(X_s)` using `E[X_t|F_s] ≤ X_s` and monotonicity — so
`law(X_s) ≤_cd law(X_t)`: the family INCREASES in `≤_cd`. Taking `φ(x) = −x` shows the means
decrease, as they must.)

**Lemma 2.3 (linear-growth test functions suffice; `≤_cd` is `W1`-closed).** `µ ≤_cd ν` holds
as soon as `µ(φ) ≤ ν(φ)` for every convex nonincreasing `φ` of linear growth. Consequently, if
`µ^n ≤_cd ν^n`, `µ^n → µ`, `ν^n → ν` in `W1`, then `µ ≤_cd ν`.

*Proof.* Let `φ` be convex nonincreasing, wlog `φ ≥ 0` is not needed; define, for `k ∈ N`,
`φ_k := φ` on `[−k, ∞)` extended to `(−∞,−k)` by its supporting line at `−k` (slope
`φ'(−k−) ∈ (−∞, 0]`). Each `φ_k` is convex nonincreasing of linear growth, `φ_k ≤ φ_{k+1} ≤ φ`,
and `φ_k ↑ φ` pointwise. Monotone convergence gives `µ(φ) = lim_k µ(φ_k) ≤ lim_k ν(φ_k) = ν(φ)`.
For the closedness statement: each fixed linear-growth continuous `φ_k` integrates continuously
along `W1` (Villani, *Optimal Transport*, Thm 6.9), and a convex `φ_k` is continuous; pass to
the limit in `µ^n(φ_k) ≤ ν^n(φ_k)` and then let `k → ∞`. ∎

**Definition 2.4 (transport plans, primal problem).** For `µ ∈ 𝒫^T_cd`,
`𝒮(µ) := { P ∈ 𝒮 : P ∘ X_t^{-1} = µ_t  for all t ∈ T }`, and for measurable `ξ : Ω → R`
(with `E^P[ξ] := E^P[ξ⁺] − E^P[ξ⁻]`, convention `∞ − ∞ = −∞`),

    P(µ) := sup_{P ∈ 𝒮(µ)} E^P[ ξ(X) ].                                   (2.1)

Nonemptiness `𝒮(µ) ≠ ∅` for `T = [0,1]` is exactly the Ewald–Yor PCOCD characterization (cited
via [BDN, §2.2]); for finite `T` it follows from Nutz–Stebegg's Strassen-type Prop. 2.1 by
Markovian composition of one-period couplings; for general `T` it follows by extending `µ` to
`[0,1]` right-constantly (`µ̄_t := µ_{inf{s ≥ t: s ∈ T̄}}`, the analogue of [GTT, Rmk 2.2(ii)];
the extension is again a PCOCD) and applying Ewald–Yor. So nonemptiness is never a separate
assumption below.

**Definition 2.5 (static instruments and the first dual).** `Λ` := continuous
`λ : R → R` of linear growth; `Λ^T := { λ = (λ_{t_i})_{1≤i≤m} : t_i ∈ T, λ_{t_i} ∈ Λ, m ∈ N }`,
with `λ(ω) := Σ_i λ_{t_i}(ω_{t_i})` and `µ(λ) := Σ_i µ_{t_i}(λ_{t_i})`. The first dual problem:

    D1(µ) := inf_{λ ∈ Λ^T} { µ(λ) + sup_{P ∈ 𝒮} E^P[ ξ(X) − λ(X) ] }.      (2.2)

Weak duality `P(µ) ≤ D1(µ)` is immediate: for `P ∈ 𝒮(µ)`, `E^P[λ(X)] = µ(λ)`.
Financially, (2.2) prices `ξ` by statically holding finitely many vanilla payoffs at
finitely many constrained maturities and closing the residual risk at its worst-case value over
ALL supermartingale models — supermartingale rather than martingale models being the natural
class when the underlying is a dividend/repo/storage-cost-bearing asset, an American-option
exercise value, or any price quoted under one-sided frictions (BDN's "no short selling" dual is
the pathwise shadow of the same asymmetry).

**Definition 2.6 (S-topology; imported).** We use Jakubowski's S-topology on `Ω` and the
associated convergence `⇒*_D` of laws exactly as recalled in [GTT, Def. 3.2–3.4]; we need only:
(J1) [GTT, Thm A.1(i) = Jakubowski 1997]: laws under which `X` is a supermartingale with
`sup_n sup_{t} E^{P_n}|X_t| < ∞` are S-tight; (J2) [GTT, Thm A.1(ii)]: an S-tight sequence has
a subsequence `P_{n_k} ⇒*_D P` with a countable `𝒯 ⊆ [0,1)` such that all finite-dimensional
distributions along times in `[0,1] \ 𝒯` converge weakly; (J3) the Borel σ-field of the
S-topology is `F_1`, and `ω ↦ ω_1`, `ω ↦ ∫₀¹ f(t, ω_t) dt` (f bounded continuous) are
S-continuous, `ω ↦ sup_t ω_t` is S-lsc [GTT, Rmk 3.3]. Note `1 ∉ 𝒯` always. `ξ` is `S*`-usc if
`limsup ξ(ω^n) ≤ ξ(ω)` along every `S*`-convergent sequence.

**Definition 2.7 (convergence of marginal families; condensation set).** `µ^n → µ` in `W1^T`
iff `W1(µ^n_t, µ_t) → 0` for every `t ∈ T`. `T₀ ⊆ T` is the set of `t ∈ T` with `t = 1` or
`[t, t+ε) ∩ T` uncountable for every `ε > 0` (right-condensation points, [GTT, §3.1]). For
`T = [0,1]`: `T₀ = T`.

## 3. Two counterexamples locating the new supermartingale obstructions

Both examples are new to this note (elementary, but we found no supermartingale-transport
statement of either in the literature); both mark real places where the martingale proofs of
[GTT] do not transcribe. **Status: PROVEN** (each is a two-line verification).

**Example 3.1 (without a time-0 constraint, S-tightness and primal attainment fail).**
Let `T' = {1}` (no constraint at 0), `µ_1 = δ_0`. For `n ∈ N` let `P^n := δ_{ω^n}` be the Dirac
mass at the deterministic path `ω^n_t := n·1_{[0,1/2)}(t)`. Each `ω^n` is nonincreasing, so `X`
is a (deterministic) `P^n`-supermartingale, and `X_1 = 0`: `P^n ∈ 𝒮(µ|T')`. But
`sup_t E^{P^n}|X_t| = n → ∞`, and `(P^n)` is not S-tight: S-relatively-compact subsets of `Ω`
are bounded in sup-norm (Jakubowski 1997, compactness criterion: bounded sup-norm and bounded
up-down crossing counts), while `‖ω^n‖ = n`. Attainment also fails: take
`ξ(ω) := 1 − exp(−∫₀¹ ω_t⁺ dt)`. Since `∫₀¹ ω_t dt` and `∫₀¹|ω_t|dt` are S-continuous
[GTT, Rmk 3.3(ii)], `ξ` is S-continuous, bounded, values in `[0,1)` pointwise (every càdlàg path
has `∫ω⁺ < ∞`). Then `E^{P^n}[ξ] = 1 − e^{−n/2} → 1`, so `P(µ|T') = 1`, yet `E^P[ξ] < 1` for
EVERY feasible `P`. No optimizer exists, and the value is a supremum over a non-tight set.
*Why this is supermartingale-specific:* for a martingale, `|X|` is a submartingale, so
`E|X_t| ≤ E|X_1| = µ_1(|x|)` — the terminal constraint alone bounds all moments and [GTT] never
need `0 ∈ T`. A supermartingale may start arbitrarily high and drift down to meet its terminal
law; the time-0 marginal is what removes this freedom. This is why `{0,1} ⊆ T` is standing in
Definition 2.2. (With `0 ∈ T`, `E^P|X_0| = µ_0(|x|)` and Lemma 4.2 bounds everything.)

**Example 3.2 (intermediate marginals are NOT uniformly integrable over `𝒮(µ)`: escaping
mass).** Fix `q ∈ (0,1)`, `a > 0`, `c ∈ (0, qa]`, and the PCOCD on `T = {0,1}`:
`µ_0 = δ_0`, `µ_1 = (1−q)δ_0 + q δ_{−a}` (check: for `φ` convex nonincreasing,
`µ_1(φ) − µ_0(φ) = q(φ(−a) − φ(0)) ≥ 0`, so `µ_0 ≤_cd µ_1`). For `K ≥ max(c/(1−q), c/q, 1)`
define `P^K ∈ 𝒫` by: `X_0 = 0`; at `t = 1/2` the path jumps to one of three branches,
  - up-branch, probability `p_K := c/K`: jump to `K`, then decrease linearly to `0` on
    `[1/2, 3/4]`, stay at `0` on `[3/4, 1]`;
  - down-branch, probability `q`: jump to `−c/q`, then decrease linearly to `−a` on `[1/2, 1]`
    (possible since `c/q ≤ a`);
  - flat branch, probability `1 − p_K − q`: stay at `0`.
Branch membership is decided at time `1/2` (independent randomization). `X` is a
`P^K`-supermartingale: within branches paths are deterministic and nonincreasing, and the only
jump has conditional mean `p_K·K + q·(−c/q) + 0 = c − c = 0 ≤ 0`. The time-1 law is
`(1−q)δ_0 + qδ_{−a} = µ_1` (up- and flat branches end at 0). So `P^K ∈ 𝒮(µ)` for ALL large `K`.
Yet at the unconstrained time `u = 1/2`, for every fixed `R > 0` and `K > R`:

    E^{P^K}[(X_{1/2} − R)⁺] = (K − R)·c/K  →  c > 0   (K → ∞).

Hence `sup_{P∈𝒮(µ)} E^P[(X_u − R)⁺] ≥ c` for every `R`: the family of time-`u` marginals over
the feasible set is NOT uniformly integrable. *Why this is supermartingale-specific:* for
martingales, `(x − R)⁺` is convex, so `E[(X_u − R)⁺] ≤ E[(X_1 − R)⁺] = µ_1((x−R)⁺) → 0`
uniformly over the feasible set — this is precisely the estimate (3.3) in [GTT]'s proof of
their Lemma 3.7, and it is what their martingale-property-passage uses. For supermartingales
`(x−R)⁺` is convex but INCREASING, and the `≤_cd` order controls only convex NONINCREASING
test functions: upward mass on a vanishing-probability branch is invisible to every constrained
marginal (the drift, not the martingale part, brings it back). Note the one-sidedness: the
DOWNWARD side stays uniformly integrable (Lemma 4.2(iii)) because `x ↦ (x⁻ − R)⁺` IS convex
nonincreasing. This asymmetry is the exact shape of the repair in §4: escaping mass can only go
UP, and upward escape only ever helps a supermartingale inequality survive a limit.

**Remark 3.3 (the limit of Example 3.2 is still a supermartingale).** As `K → ∞`, `P^K`
converges (S-topology; the up-branch has vanishing probability) to the law `P*` of: jump at
`1/2` to `−c/q` w.p. `q` then drift to `−a`; stay at `0` w.p. `1−q`. The jump's conditional mean
is `−c < 0`: `P* ∈ 𝒮(µ)`. Escaping upward mass turned an exactly-fair jump (`= 0`) into a
strictly-supermartingale jump (`< 0`) — the inequality survived with room to spare. Theorem 4.3
shows this is not luck but the general mechanism.

## 4. The one-sided truncation lemma and the closedness theorem

**Lemma 4.1 (monotone-convex transforms of supermartingales).** Let `X` be a `P`-supermartingale
and `φ : R → R`.
(i) If `φ` is convex and nonincreasing, with `φ(X_t) ∈ L¹(P)` for all `t`, then `φ(X)` is a
`P`-SUBmartingale.
(ii) If `φ` is concave and nondecreasing, with `φ(X_t) ∈ L¹(P)` for all `t`, then `φ(X)` is a
`P`-SUPERmartingale. In particular `X ∧ R = φ_R(X)`, `φ_R := (· ∧ R)`, is a `P`-supermartingale
for every `R ∈ R` (integrability: `|X_t ∧ R| ≤ |X_t| + |R|`).

*Proof.* (i) Conditional Jensen: `E[φ(X_t)|F_s] ≥ φ(E[X_t|F_s])`, and `E[X_t|F_s] ≤ X_s` with
`φ` nonincreasing gives `φ(E[X_t|F_s]) ≥ φ(X_s)`. (ii) Apply (i) to `−φ(−·)` acting on... more
directly: Jensen for concave `φ`: `E[φ(X_t)|F_s] ≤ φ(E[X_t|F_s]) ≤ φ(X_s)`, the second step by
`E[X_t|F_s] ≤ X_s` and `φ` nondecreasing. ∎

Part (ii) is the engine of this note. It has NO martingale counterpart (`X ∧ R` is not a
martingale when `X` is), which is why [GTT] had to run their limit-passage through the uniform
integrability estimate (3.3) — available to them, fatal for us by Example 3.2. Part (i) supplies
the one-sided (downward) uniform integrability that survives for supermartingales.

**Lemma 4.2 (uniform moment and lower-tail bounds on `𝒮(µ)`).** Let `µ ∈ 𝒫^T_cd`
(`{0,1} ⊆ T`) and `P ∈ 𝒮(µ)`. Then for every `t ∈ [0,1]` (constrained or not):
(i) `E^P[X_t⁻] ≤ µ_1(x⁻)`;
(ii) `E^P|X_t| ≤ µ_0(|x|) + 2 µ_1(|x|)`;
(iii) `E^P[(X_t⁻ − R)⁺] ≤ µ_1((x⁻ − R)⁺)` for every `R ≥ 0`.

*Proof.* (i) `φ(x) = x⁻` is convex nonincreasing; Lemma 4.1(i) makes `X⁻` a submartingale, so
`E X_t⁻ ≤ E X_1⁻ = µ_1(x⁻)`. (ii) `E X_t ≤ E X_0 = µ_0(x) ≤ µ_0(|x|)` (means nonincreasing),
so `E X_t⁺ = E X_t + E X_t⁻ ≤ µ_0(|x|) + µ_1(x⁻)` and `E|X_t| = E X_t⁺ + E X_t⁻`.
(iii) `φ(x) := (x⁻ − R)⁺` is the composition of the convex nondecreasing `(· − R)⁺` with the
convex nonincreasing `x ↦ x⁻`; it is convex and nonincreasing. Lemma 4.1(i) again:
`E φ(X_t) ≤ E φ(X_1) = µ_1((x⁻ − R)⁺)`. ∎

All three bounds depend on `µ` only through `µ_0, µ_1` and are therefore uniform along any
`W1^T`-convergent sequence of PCOCDs (a `W1`-convergent sequence of measures has uniformly
integrable identity, i.e. `sup_n µ^n_1((|x| − R)⁺) → 0` as `R → ∞`; Villani, Thm 6.9).

**Theorem 4.3 (closedness of the supermartingale property under `⇒*_D`; the truncation
argument).** Let `(P^n) ⊆ 𝒮` with `P^n ⇒*_D P` and finite-dimensional convergence along
`[0,1] \ 𝒯`, `𝒯 ⊆ [0,1)` countable (as provided by (J2)). Assume
(a) `sup_n sup_{0≤t≤1} E^{P^n}|X_t| < ∞;`
(b) `lim_{R→∞} sup_n E^{P^n}[(X_1⁻ − R)⁺] = 0.`
Then `P ∈ 𝒮`. If moreover `P^n ∈ 𝒮(µ^n)` with `µ^n → µ` in `W1^T` and `T₀ = T`, then
`P ∈ 𝒮(µ)`.

*Proof.* Call `t ∈ [0,1]` *good* if `t ∉ 𝒯`; note `1` is always good.

*Step 0 (integrability under `P`).* For good `t`: `E^P[|X_t| ∧ M] = lim_n E^{P^n}[|X_t| ∧ M]
≤ C := sup-bound in (a)` for every `M`, so `E^P|X_t| ≤ C` by monotone convergence. For bad `t`:
pick goods `t_k ↓ t` (possible: `𝒯` countable); `X_{t_k} → X_t` `P`-a.s. by right-continuity,
and Fatou gives `E^P|X_t| ≤ liminf_k E^P|X_{t_k}| ≤ C`.

*Step 1 (truncated inequality for prelimits).* Fix `R > 0`. By Lemma 4.1(ii), `X ∧ R` is a
`P^n`-supermartingale; hence for good `u_1 ≤ … ≤ u_r ≤ s < t` and every continuous bounded
`f : R^r → [0, ∞)`, writing `f := f(X_{u_1},…,X_{u_r})`:

    E^{P^n}[ f · (X_t ∧ R − X_s ∧ R) ] ≤ 0.                                (4.1)

*Step 2 (limit passage in (4.1)).* The map `G(v) := f(v_{u_1},…,v_{u_r})·(v_t ∧ R − v_s ∧ R)`
is continuous on `R^{r+2}`, and the vector `(X_{u_1},…,X_{u_r},X_s,X_t)` converges in law under
`P^n` to its law under `P` (all indices good). We claim `E^P[G] ≤ liminf_n E^{P^n}[G] ≤ 0`.
This is a generalized Fatou for weak convergence, valid because the NEGATIVE part of `G` is
uniformly integrable: `G ≥ −‖f‖_∞ ( (X_t ∧ R)⁻ + (X_s ∧ R)⁺ ) ≥ −‖f‖_∞ ( X_t⁻ + R )`, and
`{X_t⁻ under P^n}_n` is UI by (b) with Lemma 4.1(i)/4.2(iii)-style domination:
`E^{P^n}[(X_t⁻ − K)⁺] ≤ E^{P^n}[(X_1⁻ − K)⁺] → 0` uniformly in `n` as `K → ∞` (the function
`(x⁻ − K)⁺` is convex nonincreasing, so its process is a `P^n`-submartingale). Formally: by the
Skorokhod representation theorem pick a.s.-convergent versions `V_n → V` of the finite vectors;
`G(V_n) ≥ −H_n` with `H_n := ‖f‖_∞((V_n)_t⁻ + R)` UI and `H_n → H` a.s., so
`E[G(V)] = E[lim (G(V_n) + H_n)] − E[H] ≤ liminf E[G(V_n) + H_n] − E[H] = liminf E[G(V_n)]`,
using Fatou on the nonnegative sequence and `E[H_n] → E[H]` (UI + a.s. convergence). Hence

    E^P[ f · (X_t ∧ R − X_s ∧ R) ] ≤ 0     for all R > 0.                  (4.2)

Note where Example 3.2 was dodged: the UNBOUNDED-ABOVE part of `X_t` never appears in (4.2) —
`X_t ∧ R ≤ R` — and the unbounded-above part of `−X_s ∧ R`, i.e. `X_s⁻`, only makes `G` LARGE
POSITIVE, which generalized Fatou tolerates for the `≤`-direction. Escaping upward mass can
only DECREASE the limit of the left side: it strengthens the inequality, never breaks it (the
quantitative shadow of Remark 3.3).

*Step 3 (untruncation).* Let `R ↑ ∞` in (4.2). `f·(X_t ∧ R)` and `f·(X_s ∧ R)` increase
pointwise to `f·X_t`, `f·X_s`; both have integrable minorants (`−‖f‖_∞ X_·⁻`, Step 0), so
monotone convergence applies to both sides separately:

    E^P[ f · X_t ] ≤ E^P[ f · X_s ]                                        (4.3)

for all good `u_i ≤ s < t` and continuous bounded `f ≥ 0` of the good coordinates.

*Step 4 (from (4.3) to the supermartingale property).*
(4a) Fix good `s < t`. Let `G⁰_s := σ(X_u : u ≤ s good)` and `Z := E^P[X_s − X_t | G⁰_s] ∈ L¹`.
(4.3) says `E[fZ] ≥ 0` for all `f ≥ 0` bounded continuous in finitely many good coordinates
`≤ s` (the proof of Step 2 never used product structure of `f`). Such `f` are dense in
`L¹`-approximation of indicators of `G⁰_s`-sets: bounded functions of finitely many good
coordinates are L¹-dense in bounded `G⁰_s`-measurables (monotone class), and within finitely
many coordinates continuous `[0,1]`-valued functions approximate indicators in `L¹` of the
corresponding image measure (Lusin); along an approximating sequence `f_k → 1_A` in probability
with `0 ≤ f_k ≤ 1`, `E[|f_k − 1_A||Z|] → 0` (dominated convergence, `|Z| ∈ L¹`). Hence
`E[1_A Z] ≥ 0` for all `A ∈ G⁰_s`, i.e. `E^P[X_t | G⁰_s] ≤ E^P[X_s | G⁰_s] = X_s` (`X_s` is
`G⁰_s`-measurable, `s` being good).
(4b) `F_s ⊆ G⁰_s ∨ 𝒩_P`: for `u < s` bad, take goods `u_k ↓ u` with `u_k < s`; `X_{u_k} → X_u`
a.s. (right-continuity), so `X_u` is a.s. equal to a `G⁰_s`-measurable variable; `u = s` and
good `u` are immediate. Hence `E^P[X_t | F_s] ≤ X_s` a.s., for good `s < t` good.
(4c) Bad `t` (then `t < 1`): goods `t_k ↓ t`. Along goods, `(X_u)_{u good}` is a
`P`-supermartingale by (4a–b); `(X_{t_k})_k` is a reversed (backward) supermartingale with
`sup_k E[X_{t_k}] < ∞` (means increase as `t_k ↓` and are bounded via Step 0), hence uniformly
integrable and `X_{t_k} → X_t` in `L¹` (Doob's backward supermartingale convergence theorem,
e.g. Dellacherie–Meyer V.30 / Revuz–Yor II.(2.3)). Conditioning is an `L¹`-contraction:
`E^P[X_t|F_s] = L¹-lim_k E^P[X_{t_k}|F_s] ≤ X_s` for good `s < t`.
(4d) Bad `s`: goods `s_k ↓ s` with `s_k < t`. By (4b–c), `E^P[X_t | F_{s_k}] ≤ X_{s_k}`. As
`k → ∞`: the left side converges a.s. and in `L¹` to `E^P[X_t | F_{s+}]`,
`F_{s+} := ∩_k F_{s_k}` (Lévy's downward theorem), and `X_{s_k} → X_s` a.s. and in `L¹`
(backward supermartingale again). So `E^P[X_t | F_{s+}] ≤ X_s`; since `F_s ⊆ F_{s+}`, the tower
property gives `E^P[X_t|F_s] = E^P[ E^P[X_t|F_{s+}] | F_s ] ≤ E^P[X_s|F_s] = X_s`. With Step 0
this proves `P ∈ 𝒮`.

*Step 5 (marginal identification, `T₀ = T`).* For `t ∈ T` good: the time-`t` law under `P` is
the weak limit of `µ^n_t`, hence `µ_t`. For arbitrary `t ∈ T`: since `[t, t+ε) ∩ T` is
uncountable for all `ε` (or `t = 1`, good), pick `t_i ↓ t`, `t_i ∈ T \ 𝒯`; then
`X_{t_i} → X_t` `P`-a.s. gives `P∘X_t^{-1} = w-lim_i P∘X_{t_i}^{-1} = w-lim_i µ_{t_i} = µ_t`
by right-continuity of the PCOCD. ∎

**Remark 4.4.** Hypotheses (a)–(b) hold automatically for `P^n ∈ 𝒮(µ^n)`, `µ^n → µ` in
`W1^T`, by Lemma 4.2 and the uniform integrability of `W1`-convergent families — this is how
Theorem 4.3 is invoked below. The `T₀ = T` proviso is not removable in general: [GTT, Ex. 3.8]
(a jump escaping to `0+` with `T = {0,1}`) is verbatim a supermartingale example as well.

## 5. Tightness, existence, and the continuum-to-finite reduction

**Theorem 5.1 (tightness and stability of `𝒮(µ)`; supermartingale analogue of [GTT, Lem 3.7]).**
Let `(µ^n) ⊆ 𝒫^T_cd`, `µ^n → µ ∈ 𝒫^T_cd` in `W1^T`, and `P^n ∈ 𝒮(µ^n)`. Then:
(i) `(P^n)` is S-tight, and every `⇒*_D`-limit point is in `𝒮`;
(ii) if `T₀ = T`, every limit point is in `𝒮(µ)`; in particular `𝒮(µ)` is S-tight and
sequentially closed when `T₀ = T`.

*Proof.* (i) Lemma 4.2(ii) with the `W1`-convergence of `(µ^n_0, µ^n_1)` gives
`sup_n sup_t E^{P^n}|X_t| < ∞`; Jakubowski's criterion (J1) — stated for supermartingales —
yields S-tightness, and (J2) provides subsequential limits with fdd convergence off a countable
`𝒯`. Hypotheses (a), (b) of Theorem 4.3 hold by Lemma 4.2 and `W1`-uniform integrability at the
endpoints (Remark 4.4), so every limit point is in `𝒮`. (ii) Theorem 4.3, Step 5. ∎

**Corollary 5.2 (existence of an optimal transport plan; grand-challenge item (a) for SMOT).**
Let `T₀ = T` (in particular `T = [0,1]`), `µ ∈ 𝒫^T_cd`, and let `ξ` be `S*`-usc and bounded
from above. Then `P(µ) = E^{P*}[ξ]` for some `P* ∈ 𝒮(µ)`.

*Proof.* `𝒮(µ) ≠ ∅` (Definition 2.4 discussion). Take a maximizing sequence
`P^n ∈ 𝒮(µ)` (constant marginals trivially `W1^T`-converge); Theorem 5.1 gives a subsequential
limit `P* ∈ 𝒮(µ)`. Since `ξ` is bounded above and `S*`-usc, the Fatou/portmanteau upper bound
along `⇒*_D` (as in [GTT, proof of Prop 3.15(ii)], using the a.s.-Skorokhod representation
built into Definition 2.6's `⇒*_D`) gives `limsup_n E^{P^n}[ξ] ≤ E^{P*}[ξ] ≤ P(µ)`. ∎

**Theorem 5.3 (continuum-to-finite reduction; full marginals).** Let `T = [0,1]`,
`µ ∈ 𝒫^{[0,1]}_cd`, and `ξ` `S*`-usc and bounded from above. Let `(G_m)` be any increasing
sequence of finite grids with `{0,1} ⊆ G_m` and mesh `|G_m| → 0`. Then

    P(µ|G_m)  ↓  P(µ)      (m → ∞),   where  µ|G_m := (µ_t)_{t∈G_m}.        (5.1)

In particular the limit is the same for every such grid sequence.

*Proof.* Since `𝒮(µ|G_{m+1}) ⊆ 𝒮(µ|G_m)` and `𝒮(µ) ⊆ 𝒮(µ|G_m)`, the values `P(µ|G_m)`
are nonincreasing and `lim_m P(µ|G_m) ≥ P(µ)`. For the converse, pick
`P^m ∈ 𝒮(µ|G_m)` with `E^{P^m}[ξ] ≥ P(µ|G_m) − 1/m` (if all values are `−∞` there is
nothing to prove). All the grid families share the endpoints `µ_0, µ_1`, so the proof of
Theorem 5.1(i) applies verbatim: along a subsequence, `P^{m_k} ⇒*_D P ∈ 𝒮`, with
finite-dimensional convergence off a countable `𝒯 ⊆ [0,1)`.

*Identification `P ∈ 𝒮(µ)` by a put sandwich.* For `K ∈ R` let `φ_K(x) := (K − x)⁺`
(convex, nonincreasing, Lipschitz). Three preliminary facts.
(1) For each `K`, the map `t ↦ µ_t(φ_K)` is nondecreasing on `[0,1]` (definition of `≤_cd`),
hence has at most countably many discontinuities.
(2) Under each `P^{m_k}`, `s ↦ E^{P^{m_k}}[φ_K(X_s)]` is nondecreasing (Lemma 4.1(i):
`φ_K(X)` is a submartingale; integrability from Lemma 4.2(ii)).
(3) The family `{φ_K(X_τ) under P^{m_k}}_k` is uniformly integrable for each fixed `K, τ`:
`φ_K(X_τ) ≤ |K| + X_τ⁻`, and `E^{P^{m_k}}[(X_τ⁻ − R)⁺] ≤ µ_1((x⁻ − R)⁺) → 0` uniformly
(Lemma 4.2(iii); the endpoint `µ_1` is FIXED here). Note this is the DOWNWARD side — the one
that stays uniformly integrable for supermartingales; the escaping-mass phenomenon of Example
3.2 lives entirely on the upward side, which puts never see. This is why the identification
below survives where the martingale argument of [GTT] would have invoked two-sided UI.

Let `D ⊆ [0,1]` be the co-countable set of `τ` at which `t ↦ µ_t(φ_K)` is continuous for
every `K ∈ Q`, and let `τ ∈ (D ∩ [0,1] \ 𝒯) ∪ {1}` — a co-countable set. Fix `K ∈ Q`.
For `M ∈ N` and `ε > 0` set `a := max(G_M ∩ [0,τ])` and pick `b ∈ (∪_m G_m) ∩ (τ, τ+ε]`
if `τ < 1`, `b := 1 =: a` if `τ = 1`. For all `k` large enough that `a, b ∈ G_{m_k}`, fact (2)
and the marginal constraints give

    µ_a(φ_K)  ≤  E^{P^{m_k}}[φ_K(X_τ)]  ≤  µ_b(φ_K).                       (5.2)

Let `k → ∞`: at the good time `τ`, `X_τ` converges in law and fact (3) upgrades weak
convergence of the continuous functional `φ_K` to convergence of expectations:
`E^{P^{m_k}}[φ_K(X_τ)] → E^P[φ_K(X_τ)]`. Then let `M ↑ ∞` and `ε ↓ 0`: `a ↑ τ` (mesh
`→ 0`) so `µ_a(φ_K) → µ_{τ−}(φ_K)` (monotone limit; if `τ` itself is a grid point the limit
is `µ_τ(φ_K)` directly). For `b ↓ τ`: the put is unbounded so weak right-continuity alone is
not enough, but the tails are cd-dominated UNIFORMLY IN `b`: for `M > 0`,
`µ_b(φ_K) − µ_b(φ_K ∧ M) = µ_b((K − M − x)⁺) ≤ µ_1((K − M − x)⁺)` (the excess is itself a
put, and `b ≤ 1` in `≤_cd`), which vanishes as `M → ∞` by integrability of `µ_1`; with
`µ_b(φ_K ∧ M) → µ_τ(φ_K ∧ M)` (bounded continuous, weak right-continuity) this gives
`µ_b(φ_K) → µ_τ(φ_K)`. Since `τ ∈ D`, `µ_{τ−}(φ_K) = µ_τ(φ_K)`, and the sandwich closes:

    E^P[(K − X_τ)⁺] = µ_τ((K − x)⁺)     for all K ∈ Q, hence all K ∈ R      (5.3)

(both sides are 1-Lipschitz in `K`). A law on `R` with finite first moment is determined by its
put function `K ↦ E(K − X)⁺` (its right `K`-derivative is the c.d.f.), so
`P∘X_τ^{-1} = µ_τ` for every `τ` in a co-countable subset of `[0,1]`. Finally, for ARBITRARY
`t ∈ [0,1]`: pick identified `τ_i ↓ t`; right-continuity of `X` under `P` gives
`X_{τ_i} → X_t` a.s., so `P∘X_t^{-1} = w‐lim_i µ_{τ_i} = µ_t` (right-continuity of the
PCOCD). Hence `P ∈ 𝒮(µ)`.

*Conclusion.* `ξ` `S*`-usc and bounded above give, along `⇒*_D` (Skorokhod-representation
built into Definition 2.6),
`lim_m P(µ|G_m) = lim_k E^{P^{m_k}}[ξ] ≤ E^P[ξ] ≤ P(µ)`. With the first paragraph, (5.1)
follows; grid-independence by interlacing any two grid sequences. ∎

**Remark 5.4 (general `T`: an obstruction, also visible in [GTT, Prop 3.15(i)]).** For
time-sets `T` with right-ISOLATED points `t*` (so `T ∩ (t*, t*+ε) = ∅`), the identification
above has nothing to squeeze against on the right of `t*`, and the constraint at `t*` can be
lost in the limit if `t*` falls into the exceptional set `𝒯` of the extracted subsequence —
the escaping-jump mechanism of [GTT, Ex. 3.8] operating on the unconstrained window. We record
the general-`T` reduction as **OPEN** (for supermartingales AND for martingales: the proof of
[GTT, Prop 3.15(i)] for arbitrary `T` invokes "the same arguments as their Lemma 3.7", whose
part (ii) assumes `T₀ = T`; at a right-isolated `t* ∈ ∪T_n ∩ 𝒯` those arguments do not
apply as stated). For `S*`-usc `ξ` we expect the VALUE statement to survive — S-usc
functionals are largely insensitive to one time’s marginal, coordinate projections
`ω ↦ ω_{t*}`, `t* < 1`, not being S-continuous — but an argument is genuinely missing. This
is a precisely-located proof-level observation, not a claimed counterexample to their result.
Everything in §6 needs only finite `T` or `T = [0,1]`, so nothing downstream depends on it.

## 6. The first duality `P = D1` (finitely many marginals, then the continuum)

Throughout this section `T = {0 = t_0 < t_1 < … < t_m = 1}` is finite until Theorem 6.5.
`Δ_T := min_i (t_i − t_{i−1})`. For `ε = (ε_1,…,ε_m) ∈ R^m_+` with `|ε| < Δ_T`, `f_ε` is the
forward-freeze time change of [GTT, eq. (3.4)]: on `(t_{i−1}, t_i]`,
`f_ε(t) := t_{i−1} + (Δt_i/(Δt_i − ε_i))·(t − t_{i−1} − ε_i)⁺`; it is nondecreasing,
`f_ε(t_i) = t_i`, and `ω∘f_ε` freezes `ω` at `ω_{t_{i−1}}` on `[t_{i−1}, t_{i−1}+ε_i)`.

**Assumption 6.1 (cost regularity; identical to [GTT, Assumptions 3.9 and 3.10(1)]).**
(A) `limsup_n ξ(ω^n) ≤ ξ(ω)` whenever `ω^n → ω` in `S*` AND `ω^n_{t_i} → ω_{t_i}` for
`i = 0,…,m−1`.
(B) There is continuous `α : R_+ → R_+`, `α(0) = 0`, with
`ξ(ω) − ξ(ω∘f_ε) ≤ α(|ε|)·(1 + Σ_{i=0}^m |ω_{t_i}| + ∫₀¹|ω_t| dt)` for all `|ε| < Δ_T`.
These are conditions on the COST only; all of [GTT]'s example payoffs (functions of `ω_1`, of
`∫₀¹ φ(t, ω_t)dt`, usc functions of finitely many `ω_{t_i}` combined with S-continuous parts,
minus lookback-type S-lsc functionals) satisfy them unchanged.

**Proposition 6.2 (upper semicontinuity of the value map).** Let `ξ` be bounded from above and
satisfy Assumption 6.1. Then `µ ↦ P(µ)` is `W1^T`-upper semicontinuous on `𝒫^T_cd`.

*Proof.* Define the frozen classes
`𝒮_ε(µ) := {P ∈ 𝒮(µ) : X_t = X_{t_k} on [t_k, t_k + ε_k), k = 0,…,m−1, P-a.s.}` and
`P_ε(µ) := sup_{P∈𝒮_ε(µ)} E^P[ξ]`.

*(i) Freezing loses at most `α(|ε|)`.* For `P ∈ 𝒮(µ)` set `P_ε := P∘X_{f_ε}^{-1}`. The
time-changed process `X∘f_ε` is a supermartingale in its natural filtration: with
`𝒢_s := σ(X_{f_ε(u)} : u ≤ s) ⊆ F_{f_ε(s)}` and `f_ε(s) ≤ f_ε(t)`,
`E[X_{f_ε(t)} | 𝒢_s] = E[ E[X_{f_ε(t)} | F_{f_ε(s)}] | 𝒢_s ] ≤ X_{f_ε(s)}`. Its paths are
frozen on the required windows, and its `t_i`-marginals are those of `X` (`f_ε(t_i) = t_i`):
`P_ε ∈ 𝒮_ε(µ)`. Assumption 6.1(B) plus Lemma 4.2(ii) give
`E^P[ξ] ≤ E^{P_ε}[ξ] + α(|ε|)(1 + (m+2)·B(µ))`, `B(µ) := µ_0(|x|) + 2µ_1(|x|)`, so

    P(µ) = inf_{0<|ε|<Δ_T} { P_ε(µ) + α(|ε|)(1 + (m+2)B(µ)) }.             (6.1)

Since `µ ↦ B(µ)` is `W1^T`-continuous, it suffices to prove usc of `µ ↦ P_ε(µ)` for fixed `ε`.

*(ii) usc of `P_ε`.* Let `µ^n → µ` in `W1^T`, `P^n ∈ 𝒮_ε(µ^n)` with
`limsup_n P_ε(µ^n) = limsup_n E^{P^n}[ξ]`. Theorem 5.1(i) yields `P^{n_k} ⇒*_D P ∈ 𝒮` with
countable exceptional `𝒯`. Frozenness passes to the limit: for good `u < v` in the same window
`(t_i, t_i + ε_i)`, the pair `(X_u, X_v)` under `P^{n_k}` is supported on the closed diagonal
`{x = y}`; the weak limit is too, so `X_u = X_v` `P`-a.s.; right-continuity extends this to the
closed-left window including `t_i`. Marginal identification at grid times NOW works despite `T`
finite — the entire point of freezing: pick good `u ∈ (t_i, t_i + ε_i)`; then
`P∘X_{t_i}^{-1} = P∘X_u^{-1} = w-lim_k P^{n_k}∘X_u^{-1} = w-lim_k P^{n_k}∘X_{t_i}^{-1}
= w-lim_k µ^{n_k}_{t_i} = µ_{t_i}`. (Compare Example 3.2 / [GTT, Ex. 3.8]: freezing excludes
the escape jump on `[t_i, t_i+ε_i)`.) Hence `P ∈ 𝒮_ε(µ)`. Finally, in the Skorokhod-representation
picture of `⇒*_D`, a.s. `S*`-convergent versions ALSO converge at the grid times `t_i`, `i < m`
(choose a good `u` in the `i`-th window: `ω^n_{t_i} = ω^n_u → ω_u = ω_{t_i}`), so Assumption
6.1(A) applies, `ξ` is bounded above, and Fatou gives
`limsup_n E^{P^n}[ξ] ≤ E^P[ξ] ≤ P_ε(µ)`. ∎

**Lemma 6.3 (concavity; closedness of the constraint data).**
(i) If `Q = θP¹ + (1−θ)P²`, `P^i ∈ 𝒮`, `θ ∈ [0,1]`, then `Q ∈ 𝒮`; consequently
`𝒮(θµ¹ + (1−θ)µ²) ⊇ θ𝒮(µ¹) + (1−θ)𝒮(µ²)` and `µ ↦ P(µ)` is concave on `𝒫^T_cd`.
(ii) `𝒫^T_cd` is closed in `M^T` (the `T`-product of the signed-measure space `M` of [GTT,
§4.1] with its `Λ`-weak topology).

*Proof.* (i) The supermartingale property of `X` under `P` is equivalent to the LINEAR-in-`P`
system: `E^P|X_t| < ∞` and `E^P[1_A (X_t − X_s)] ≤ 0` for all `s < t`, `A ∈ F_s`. Both are
stable under convex combinations. (The equivalent linear form sidesteps the fact that
conditional expectations under a mixture are not mixtures of conditional expectations.)
Marginal constraints are affine in `(P, µ)`. Concavity of the sup of a linear functional over
an affine-in-`µ` family of convex sets follows as usual, `−∞` values included.
(ii) Limits of probabilities in the `Λ`-weak topology are probabilities (test `λ ≡ 1` for mass,
`λ ≥ 0` for positivity via Riesz); finite first moments are built into `M`; the `≤_cd`
relations are closed by Lemma 2.3; right-continuity is void for finite `T`. ∎

**Theorem 6.4 (first duality, finitely many marginals). PROVEN (modulo the cited functional-
analytic inputs).** Let `T` be finite with `{0,1} ⊆ T`, `ξ` bounded from above satisfying
Assumption 6.1, `µ ∈ 𝒫^T_cd`. Then

    P(µ) = D1(µ) = inf_{λ∈Λ^T} { µ(λ) + sup_{P∈𝒮} E^P[ ξ(X) − λ(X) ] }.    (6.2)

*Proof.* Extend `P` to `P̃ : M^T → [−∞, +∞)` by `P̃ := P` on `𝒫^T_cd`, `:= −∞` elsewhere.
By Proposition 6.2, Lemma 6.3 and boundedness above of `ξ`, `P̃` is concave, usc, and `< +∞`.
If `P̃ ≡ −∞` then both sides of (6.2) are `−∞` (with the conventions of Definition 2.4:
`E^P[ξ] = −∞` for every `P ∈ 𝒮` forces the inner sup in (6.2) to `−∞` for every `λ`), and
we are done; so assume `P̃` proper. `(M^T, Λ-weak)` is a Hausdorff locally convex space with
dual `Λ^T` ([GTT, Lemma 4.2 / Theorem A.2] — pure measure-functional analysis, no martingale
content; used as a black box). Upper semicontinuity of the EXTENSION in the topology of `M^T`
follows from `W1^T`-usc on the closed convex set `𝒫^T_cd` (on which the `M`-topology is
exactly the `W1`-topology, [GTT, §4.1]) together with `P̃ ≡ −∞ off it` — this passage is
used by [GTT, proof of Thm 3.11(i)] in identical form and we import it as is. Fenchel–Moreau
for proper concave usc functions gives `P̃ = P̃**`, i.e. for `µ ∈ 𝒫^T_cd`:

    P(µ) = inf_{λ∈Λ^T} { µ(λ) + sup_{ν∈M^T} ( P̃(ν) − ν(λ) ) }
         = inf_{λ∈Λ^T} { µ(λ) + sup_{ν∈𝒫^T_cd} ( P(ν) − ν(λ) ) }.

The inner supremum equals `sup_{P∈𝒮} E^P[ξ − λ(X)]`: "≤" since any near-optimizer
`P ∈ 𝒮(ν)` has `E^P[λ(X)] = ν(λ)`; "≥" since ANY `P ∈ 𝒮` has `T`-marginals
`ν_P := (P∘X_t^{-1})_{t∈T}` forming an element of `𝒫^T_cd` (finite first moments by
Definition 2.1; `≤_cd`-monotonicity as derived in Definition 2.2; right-continuity void), so
`E^P[ξ − λ] = E^P[ξ] − ν_P(λ) ≤ P(ν_P) − ν_P(λ)`. Hence the right side of the display is
`D1(µ)`, and `D1(µ) ≥ P(µ)` is weak duality (Definition 2.5). ∎

**Theorem 6.5 (first duality with a CONTINUUM of marginals — the headline). PROVEN (modulo
the same cited inputs).** Let `T = [0,1]`, `µ ∈ 𝒫^{[0,1]}_cd`, and let `ξ` be bounded from
above, `S*`-usc, and such that Assumption 6.1 holds for every finite grid of some
mesh-vanishing refining sequence `(G_m)` with `{0,1} ⊆ G_m` (one such sequence suffices:
Theorem 5.3 makes the primal limit grid-independent). Then

    P(µ) = D1(µ),   with λ ranging over finitely many maturities in [0,1].  (6.3)

Moreover an optimal primal `P* ∈ 𝒮(µ)` exists (Corollary 5.2). In financial terms: the
model-independent price of `ξ` under a full continuum of quoted vanilla curves, over all
SUPERMARTINGALE models consistent with them, equals the cheapest static hedge using finitely
many vanilla maturities plus worst-case valuation of the residual over all supermartingale
models — a robust pricing–hedging duality in Kantorovich form, with no density, dispersion, or
smoothness assumptions on the curves and no structural assumption on the payoff beyond
S-upper-semicontinuity, boundedness above, and the freeze-modulus (B).

*Proof.* For each `m`, `D1(µ|G_m) ≥ D1(µ)`: any `λ` feasible in the `G_m`-problem uses
maturities in `G_m ⊆ [0,1]` and `µ|G_m` agrees with `µ` there, while the inner supremum in
(6.2) does not depend on the constraint set — so the `[0,1]`-infimum runs over a superset of
candidates. By Theorem 6.4 (grid marginals `(µ_t)_{t∈G_m}` form a finite PCOCD) and Theorem
5.3: `P(µ) = lim_m P(µ|G_m) = lim_m D1(µ|G_m) ≥ D1(µ) ≥ P(µ)`, the last step weak duality.
All terms coincide. ∎

**Remark 6.6 (dimension).** Everything up to Theorem 5.1, and Proposition 6.2 through Theorem
6.4, is dimension-free once stated with the componentwise partial order (Lemma 4.1's Jensen arguments
hold verbatim; Jakubowski's criterion applies coordinatewise). The two places `d = 1` is used:
the nonemptiness inputs (Nutz–Stebegg / Ewald–Yor are one-dimensional), and — decisively — the
put-sandwich identification in Theorem 5.3: in `R^d` the natural sandwich functionals
(basket puts `(K − c·x)⁺`, `c ≥ 0`) pin only the laws of nonnegative linear functionals, and
Cramér–Wold along the nonnegative cone does not determine a joint law in general. Multi-asset
full-marginal SMOT reduction is therefore a genuinely open next-round item, relevant to the
SPX/VIX motivation (two coupled curves).

**Remark 6.7 (what the second/third duals would look like, and why they are deferred).** The
SMOT analogues of [GTT]'s `D2/D3` replace their class `M⁺` by supermartingale models and their
unconstrained dynamic strategies by SIGN-CONSTRAINED ones: in BDN's notation, `H ≥ 0`
predictable with `H·X` a `P`-supermartingale for every `P ∈ 𝒮` ("no short-selling" — a long
position in a nonincreasing-drift asset can only lose in expectation, preserving weak duality).
The chain `P(µ) ≤ D1(µ) ≤ D2^s(µ) ≤ D3^s(µ)` holds by the same one-line arguments as [GTT,
Rmk 2.6]. Upgrading Theorem 6.4/6.5 to `D1 = D2^s = D3^s` requires the dynamic-programming
half of [GTT] (their §5: regular conditional kernels, stability of the supermartingale class
under conditioning and concatenation — both true and easy — plus their path-discretization
machinery and, for the quasi-sure `D2^s`, the aggregation issue their Remark 2.4 flags). This
is the sharpest next-round target (§9), not attempted here.

## 7. Honest scope audit: what is genuinely new vs. transcription

This round deliberately follows the GTT architecture, so the audit must separate real
mathematical content from bookkeeping. Item by item:

| item | status | new vs. [GTT]/[BDN]? |
|---|---|---|
| Ex. 3.1 (no time-0 constraint ⇒ tightness+attainment fail) | PROVEN | new; no martingale analogue (there `E∣X_t∣ ≤ E∣X_1∣`) |
| Ex. 3.2 (intermediate marginals not UI; escaping mass) | PROVEN | new; the martingale UI estimate [GTT (3.3)] provably has no SMOT counterpart |
| Lemma 4.1 (monotone-convex transforms) | PROVEN | classical-style, but 4.1(ii) as a LIMIT-PASSAGE device is the note's key move |
| Lemma 4.2 (uniform moments/tails from endpoints) | PROVEN | new in this form (endpoint-only control, `{0,1} ⊆ T` essential by Ex. 3.1) |
| Thm 4.3 (closedness of `𝒮` under `⇒*_D`, one-sided Fatou + truncation + backward-supermartingale bookkeeping) | PROVEN | the technical core; replaces [GTT]'s two-sided-UI passage, which Ex. 3.2 kills |
| Thm 5.1 (S-tightness + stability of `𝒮(µ)`) | PROVEN | assembly: Jakubowski's criterion is natively supermartingale — the tightness input is FREE; the closedness input is Thm 4.3 |
| Cor. 5.2 (existence of optimal SMOT plan, `T₀ = T`) | PROVEN | new at this generality (BDN get existence only under their Assumption 3.1 via explicit construction) |
| Thm 5.3 (continuum→finite reduction, `T = [0,1]`) | PROVEN | new; the put-sandwich identification replaces [GTT]'s two-sided-UI identification and only needs the DOWNWARD-UI side that survives |
| Rmk 5.4 (right-isolated-`T` obstruction; proof-level gap flagged in [GTT, Prop 3.15(i)]) | OPEN (located) | new observation |
| Prop. 6.2, Lemma 6.3, Thm 6.4 (finite-`T` first duality) | PROVEN-modulo ([GTT, Thm A.2] dual-space identification; Fenchel–Moreau) | proof structure mirrors [GTT §4]; supermartingale-specific repairs: freezing preserves supermartingality (time-change lemma), mixture-stability via the linear reformulation, constants via Lemma 4.2 |
| Thm 6.5 (continuum first duality) | PROVEN-modulo (same inputs) | new; the SMOT headline |
| E1–E3 numerics | NUMERICAL | supporting, exact LPs |

**What this does NOT overlap with [BDN]:** their cost `C` is unbounded and not S-usc (quadratic
variation is not an S-continuous functional), so Theorem 6.5 does not contain their duality;
conversely their result covers exactly one cost family and needs densities + dispersion, so it
does not contain Theorem 6.5. The two results meet only at the problem formulation. A shared
corollary is worth recording: for costs in the INTERSECTION (bounded-above S-usc costs, e.g.
`ξ(ω) = g(∫₀¹ φ(t,ω_t)dt, ω_1)` with `g` usc bounded above), our theorem gives BDN-style
robust-pricing content with NONE of their marginal regularity.

**What is imported wholesale:** the S-topology toolkit (Jakubowski; GTT's recollection), the
dual-space identification `M* = Λ` [GTT, Thm A.2], Fenchel–Moreau, Doob's backward
(super)martingale convergence, Lévy's downward theorem, the Ewald–Yor nonemptiness
characterization, Nutz–Stebegg's one-period Strassen. Each use is flagged at point of use.

## 8. Numerical exploration (discrete LP instances)

Code: `research/problem19_mot_duality/p19_smot_lp.py`; results:
`research/problem19_mot_duality/results/p19_lp_results.json` (wall time `6.0 s`;
deterministic, no seeds). Setup: times `0..6`, states `{−2,−1,0,1}` (`16384` paths), marginal
family = the marginal flow of an explicit reference supermartingale (interior drift `−0.10`,
absorbing floor; PCOCD property machine-checked on a put grid), path-dependent bounded cost
`ξ = tanh(mean(x)) + 0.4·exp(−(x_6+1)²)`. All values are exact LPs (HiGHS), supermartingale
constraints imposed at EVERY prefix history (5460 inequality rows), marginals at the
constrained times only. Every number below is read from the JSON.

**E1 (Theorem 5.3 in microcosm).** Values along the nested grids
`{0,6} ⊂ {0,3,6} ⊂ {0,2,3,5,6} ⊂ {0,…,6}`:

    0.235444  ↓  0.062943  ↓  −0.016408  ↓  −0.063571        (monotone: PASS)

The coarse-to-full gap `0.299` is large — with only endpoint quotes the robust price of this
path-dependent claim is badly loose; the continuum (here: all seven times) is what the
reduction theorem is FOR.

**E2 (Theorem 6.4's dual structure).** On the full grid: primal `−0.06357069180456684`, dual
value reconstructed from the LP multipliers `−0.06357069180456698`, gap `1.4e−16` (LP strong
duality is of course exact — this is a sanity check of the construction, not evidence for the
theorem). The structural content: ALL `5460` multipliers on the supermartingale drift rows have
one sign (max `−0.0`, min `−0.0561`; `94` active), i.e. the discrete dynamic hedge `H = −y ≥ 0`
— the exact discrete shadow of the `H ≥ 0` ("no short-selling") constraint in BDN's
continuous-time dual, emerging from the LP rather than being imposed.

**E3 (Example 3.2 quantitatively).** Maximize `E[(X_3 − 0.5)⁺]` (upper tail at an
UNCONSTRAINED midpoint). Martingale plans with terminal law `µ_6` obey the ceiling
`µ_6((x−0.5)⁺) = 0.1018675`; the martingale LP attains EXACTLY the ceiling (`0.1018675`,
equality to machine precision — `(X−K)⁺` submartingale, tight). The supermartingale LP
(constrained at BOTH `0` and `6`, i.e. a strictly harder constraint set) reaches
`0.333333 = 1/3`: excess `0.2315` above any martingale bound. The value `1/3` matches the
hand-computation of the escape mechanism exactly: jump `0 → 1` w.p. `p` compensated by
`0 → −2` requires `p ≤ 2/3`, and tail `= (1 − 0.5)·p ≤ 1/3`, achieved and then drifted away —
upward mass invisible to every constrained marginal. This is the phenomenon that Theorem 4.3's
one-sided argument is built to survive.

## 9. What remains of the grand challenge; sharpest next-round target

Against the problem-19 statement (a) existence / (b) strong duality / (c) uniqueness for
continuum-marginal (S)MOT with general path-dependent costs:

- **(a) existence** — SETTLED at this round's generality for SMOT: Corollary 5.2 (any `T` with
  `T₀ = T`, in particular the full continuum; S-usc bounded-above costs; no marginal
  regularity). Martingale case was already [GTT, Prop 3.15(ii)]. Remaining: costs that are not
  S-usc or not bounded above (BDN's quadratic-variation family; lookback SELLER'S prices, since
  `sup` is only S-lsc); attainment there is genuinely open, and Example 3.1 warns that
  boundedness/semicontinuity are not decorative.
- **(b) duality** — the FIRST (Kantorovich/marginal-penalization) layer is now PROVEN for SMOT
  with the continuum of marginals (Theorem 6.5). The remaining layer is the PATHWISE semi-static
  superhedging duality `D1 = D2^s = D3^s` (sign-constrained dynamic hedge). For martingales GTT
  close this via dynamic programming; for supermartingales it is open and is the sharpest
  next-round target (below). Beyond that: quasi-sure formulations for MEASURABLE (non-usc)
  costs, i.e. the BNT program in continuous time — open even for martingales beyond one period.
- **(c) uniqueness** — untouched, here and in the literature at any comparable generality
  (BDN's Brenier-type uniqueness needs Spence–Mirrlees + Dispersion; problem-19-general
  uniqueness may well be FALSE without such structure; a counterexample hunt is a reasonable
  future round).

**Sharpest next-round target (recommendation): `D1(µ) = D3^s(µ)` for finitely many marginals.**
Concrete plan with the obstacles named: (1) adapt [GTT §5]'s discretization of path space to
supermartingale models — their concatenation/DPP arguments need the class `𝒮` to be stable
under conditioning and finite pasting (both hold; the linear reformulation in Lemma 6.3(i)
makes the verifications one-liners); (2) the dynamic part of the discretized dual inherits
`H ≥ 0` from one-period SMOT duality (Nutz–Stebegg's dual has `h ≥ 0` on the relevant
region); (3) the delicate step is [GTT]'s passage from discretized to pathwise strategies
(their Lemmas 5.10–5.12, the `f_ε`/`b_ε` machinery) — the time-change lemmas carry over
(Proposition 6.2(i)), but the supermartingale version of their Assumption 3.10(2)
(backward-freeze) must be re-checked, since backward freezing shifts mass AGAINST the drift.
A full round's work, well-posed. Secondary targets, in order of expected value:
(i) close Remark 5.4's general-`T` reduction (both martingale and supermartingale) — likely a
short sharp round: either an S-usc-value argument at right-isolated times or a genuine
value-gap counterexample, EITHER outcome publishable-grade for this note's ledger;
(ii) `R^d` (Remark 6.6) — needed before any honest SPX/VIX (joint two-curve) application;
(iii) uniqueness counterexample hunt under full marginals.

**Relation to this research program's applied thread:** none direct this round (this is the
theory ledger); the financial reading of Theorem 6.5 (Remark in §6) is the structural
statement that a continuum of vanilla quotes prices path-dependent claims on
dividend/carry-bearing assets through finitely many maturities at a time, with a long-only
dynamic residual hedge — the `H ≥ 0` sign structure the LP dual reproduced unprompted.

---

## References (primary, as read this round)

- M. Beiglböck, P. Henry-Labordère, F. Penkner, *Model-independent bounds for option prices:
  a mass transport approach*, Finance Stoch. 17(3), 2013. (arXiv:1106.5929)
- M. Beiglböck, M. Nutz, N. Touzi, *Complete duality for martingale optimal transport on the
  line*, Ann. Probab. 45(5), 2017. (arXiv:1507.00671)
- G. Guo, X. Tan, N. Touzi, *Tightness and duality of martingale transport on the Skorokhod
  space*, SPA 127(3), 2017. (arXiv:1507.01125) **[GTT]**
- E. Bayraktar, S. Deng, D. Norgilas, *Supermartingale Brenier's theorem with full-marginals
  constraint*, Frontiers of Mathematical Finance, 2023. (arXiv:2212.14174) **[BDN]**
- M. Nutz, F. Stebegg, *Canonical supermartingale couplings*, Ann. Probab. 46(6), 2018.
  (arXiv:1609.02867)
- C.-O. Ewald, M. Yor, *On peacocks and lyrebirds…*, Math. Finance 28, 2018 (PCOCD
  characterization; cited via [BDN, §2.2]).
- J. Guyon, *The joint S&P 500/VIX smile calibration puzzle solved*, SSRN 3397382 / Risk 2020;
  J. Guyon, F. Bourgey, *Fast exact joint S&P 500/VIX smile calibration in discrete and
  continuous time*, SSRN 4315084.
- C. Che, H. Lin, Y. Yang, G. Hu, L. Fang, *SPX–VIX risk computations via perturbed optimal
  transport*, arXiv:2603.10857 (2026).
- S. Deng, G. Guo, D. Norgilas, *Stability of supermartingale optimal transport problems*,
  arXiv:2603.27940 (2026).
- A. Jakubowski, *A non-Skorokhod topology on the Skorokhod space*, EJP 2, 1997.
- Doob backward supermartingale convergence: C. Dellacherie, P.-A. Meyer, *Probabilities and
  Potential B*, V.30; D. Revuz, M. Yor, *Continuous Martingales and Brownian Motion*, II.(2.3).
- C. Villani, *Optimal Transport: Old and New*, Thm 6.9 (`W1` ⟺ weak + first moments).
