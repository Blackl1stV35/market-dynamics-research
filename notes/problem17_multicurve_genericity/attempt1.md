# Problem 17 — does no-arbitrage multi-curve admissibility break problem 12's genericity theorem?

*Branch `attempts/problem17-multicurve-genericity`. Written 2026-08-14, attacking
`papers/market_dynamics_survey_area10.md` §3 ("Interest-rate term-structure / multi-curve
modeling"), sharpest open problem #1 — this repo's own problem 12
(`notes/problem12_network_cointegration/attempt1.md`, branch
`attempts/problem12-network-cointegration-bridge`, adversarially CONFIRMED at its stated scope)
proves a no-free-lunch genericity theorem: in an **unconstrained** VECM, DY-style
spillover/connectedness among the short-run dynamics carries generically zero information about
the asymptotic precision of an Engle–Granger cointegrating-vector (hedge-ratio) estimate, because
that precision depends on the short-run coefficients only through their aggregate `Ψ(1)`, while
DY spillover is a genuinely different (sum-of-squares) functional of the same coefficients. The
exact open question restated: Cuchiero, Fontana & Gnoatto (2016, *Finance & Stochastics* 20(2),
267–320, arXiv:1406.4301) prove a real no-arbitrage consistency condition for multi-curve HJM
models — multiplicative tenor-FRA/OIS spreads must stay `>1` and be tenor-ordered — that problem
12's own counterexample search never imposed (it used a fully unconstrained VECM parameter
space). Restricted to this admissible manifold, does spillover regain provable information about
cointegrating-vector precision, or does an admissible counterexample family still exist?*

**Status: NUANCED, and the nuance is real, not a hedge. Genericity SURVIVES under both of two
operationalizations tested — neither of which, per an adversarial-verification correction to this
attempt's first draft, is CFG's own literal guarantee (Corollary 3.17's positivity/ordering
guarantee is a property of the RAW, un-shifted affine model of Definition 5.3, `Y`'s support
lying in a cone; CFG's own text states explicitly, immediately after Definition 5.8, that their
separate "shifted" market-curve-fitting construction does *not* a priori preserve that guarantee
— so treating either the level-free or level-fixed reading below as "the" faithful CFG
implementation would overstate the citation; both are best read as two equally-invented, equally
defensible relaxations for translating a maturity-indexed condition onto this problem's
calendar-time VECM axis, not as literal instances of CFG's own theorem). Under the level-FREE
relaxation — proved here as an exact orthogonality fact, not just observed numerically, and
confirmed on 3,066 swept short-run-shape combinations (100% admissible, spillover range unchanged
from the unconstrained case) — genericity survives trivially. Under the level-FIXED relaxation,
admissibility becomes a genuine, numerically substantial constraint
(only 9.8% of a 3,053-combination sweep survives, sensitive to the reference-shape choice —
independently found to range 0%-39% across different references, §6), but a real admissible
counterexample family still exists in every non-empty case tested: named, reproducible shapes
matching problem 12's own catalogue give spillover
`S(H=10)` ranging over `52.23–55.59` (a 6.2% relative spread — the same order of magnitude as
problem 12's own headline 6.1% number) at IDENTICAL cointegrating-vector asymptotic precision.
The admissible range narrows further as the admissibility threshold tightens (checked at three
threshold levels) and as persistence weakens (checked across 6 kappa-pairs), but does not
collapse to a point at any setting tested. A weak, NOT statistically significant (`p=0.07`,
`n=6`) suggestive negative correlation between precision and admissible-subset spillover is
reported honestly as suggestive only.**

Code: `research/problem17_multicurve_genericity/` (`p17_lib.py`, `p17_cfg_derivation_check.py`,
`p17_admissibility_search.py`, `p17_threshold_robustness_check.py`,
`p17_finite_sample_check.py`, `p17_verdict.py`). Every number below is emitted into
`research/problem17_multicurve_genericity/results/*.json` by those scripts; none is
hand-transcribed. Total run time under ten minutes.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| What does CFG (2016) actually prove, precisely? | A genuine no-arbitrage consistency condition (their Theorem 3.15, eqs. (3.12)–(3.13)) on a multi-curve HJM model's drift given its volatility, **plus** (their Requirement 3.12 + Corollary 3.17) a *separate*, additional mechanism — driving the spot log-spreads via a common process `Y` confined to a cone `C` with tenor loadings `u_i` in the dual cone `C*`, ordered `u_1≺u_2≺···≺u_m` — that achieves exact almost-sure positivity (`S^{δi}(t,T)≥1`) and tenor-ordering of the spreads. §1–§2 below cite and quote this precisely (fetched and read from the primary arXiv PDF, not the survey's paraphrase). |
| Is CFG's admissibility mechanism (cone-valued `Y`, exact a.s. positivity) directly implementable inside the linear-Gaussian VECM class problem 12's Theorem 1 and standard Diebold–Yilmaz practice both operate on? | **No — proved, not just observed.** A stationary Gaussian AR(k) spread has `P(Z_t<0)=Φ(-μ/σ_Z)>0` strictly, for *every* finite mean `μ` and variance — confirmed numerically down to a probability of `7.6×10⁻²⁴` at a 10-sigma margin, never zero (§2.2). Exact a.s. positivity requires leaving the linear-Gaussian class entirely (a cone-valued, e.g. CIR-type, process — illustrated by contrast in §2.2). So a literal transplant of CFG's own condition onto the VECM class is structurally empty; a defensible **high-probability relaxation** (mean-to-standard-deviation margin) is used instead, stated as a relaxation throughout, not conflated with the literal condition. |
| Under that relaxation, with the spread's calibrated LEVEL treated as a free, per-shape-recalibrated parameter (matching CFG's own Definition 5.8 "shifted" construction, which calibrates the deterministic initial curve/level *separately* from the stochastic dynamics engine) — does admissibility restrict the short-run `Γ`-shape freedom problem 12's genericity theorem exploits? | **No — proved as an exact orthogonality fact, then confirmed on a 3,066-point sweep.** The level does not appear in `Ω`, `Δ`, `Ψ_h`, or `Σ` at all — it is a pure location shift — so for *any* short-run shape, admissibility is achieved by choosing the level large enough. Genericity survives **trivially and exactly**, unchanged from problem 12's own unconstrained result: swept 3,066 (short-run-shape, cross-tenor-correlation) combinations at fixed `(κ_eff,1, κ_eff,2)`, 100% admissible, spillover `S(H=10)` range identical (`40.07%` of mean) to the unconstrained sweep (§4.1). |
| Under the second reading — the level calibrated *once* (against a reference shape) and then held **fixed** while short-run shape is swept — does admissibility restrict the shape freedom? | **Yes, substantially — but genericity still survives, narrowed, not broken.** Only `9.8%` of a 3,053-combination sweep (named shapes reused from problem 12's own catalogue, retargeted to two different persistence levels, plus 2,873 random draws) is admissible. But among the survivors, `S(H=10)` still ranges over `44.62–56.35` (`21.5%` of mean, vs. `36.5%` unconstrained) — a real, substantial counterexample family remains. A concrete, **named, reproducible** pair (both drawn from problem 12's own 6-shape catalogue, not hand-picked from the random sweep): `AR5_spread_out` vs. `AR5_spread_out` (`χ₁₂=0`) gives `S(H=10)=52.23`; `AR1_pure` vs. `AR1_pure` (`χ₁₂=0.6`) gives `S(H=10)=55.59` — a `6.2%` relative spread, the **same order of magnitude as problem 12's own headline `6.1%` number**, at identically-matched `(Ω₁,Δ₁,Ω₂,Δ₂)` for both tenors (§4.2). |
| Is this narrowing robust to the specific admissibility threshold chosen (an arbitrary modeling choice CFG's own paper does not numerically pin down)? | **Yes, and monotonically so — checked, not assumed.** At a looser threshold (2-sigma), `55%` of the sweep is admissible and the range barely narrows (`39.4%` vs. `40.1%` unconstrained — genericity essentially fully survives). At a stricter threshold (4-sigma), only `0.4%` (6 of 1,613) survives and the range narrows to `5.5%` — thin, but **still non-degenerate, not collapsed to a point** (§4.3). |
| Does admissible-subset spillover correlate with precision (`Ω`) across *different* persistence levels, the way problem 12's own §5 "shared regime" counterexample found a real (if fragile) positive link? | **Weakly suggestive, not established.** Spearman `ρ=-0.77` across 6 kappa-pairs, `p=0.072` — not significant at the conventional `0.05` level with `n=6`, and the underlying effect size is tiny: mean admissible `S(H=10)` moves only `53.96→54.53` (`<1.1%`) while `Ω₁` moves `484→13.4` (a `36×` range) (§4.4). Reported honestly as suggestive, not as a finding, per this project's own repeated lesson (problems 11, 12, 14) about not over-reading small-`n` correlations. |
| Does the population-level flatness of `Ω`/`Δ` (Theorem 1, reused unchanged from problem 12) survive at realistic finite training spans, restricted to the admissible manifold? | **Yes, with the same honest complication problem 12 already flagged and did not resolve — not a new one.** Finite-`T` Engle–Granger Monte Carlo (`T=2000`, 6,000 reps) on the note's own headline admissible pair: `11.4%`/`8.6%` spread across the two tenors, `~6×` the Monte Carlo noise floor — the same order of magnitude as problem 12's own `Θ≈100–400` finding (`7–11×` the noise floor), not derived analytically there either (§5). |
| Overall | **Nuanced, and the nuance is the finding, not a dodge.** Restricted to CFG's admissible manifold, problem 12's genericity theorem **survives** under both readings tested — trivially and exactly under the free-level reading, and substantially-narrowed-but-real under the fixed-level reading (neither reading is itself CFG's own literal guarantee, per §1.4's correction — both are this problem's own relaxations, equally defensible, of a maturity-indexed condition translated onto a calendar-time VECM). No admissible-manifold reading tested here makes spillover a reliable, near-deterministic function of precision; a genuine counterexample family (matched precision, differing spillover) survives at every setting checked, including the strictest 4-sigma/6-survivor case. The deeper, genuinely maturity-indexed part of CFG's own no-arbitrage machinery (their consistency/drift conditions, eqs. (3.12)–(3.13)) is argued, not merely assumed, to live on an axis (forward-curve shape across maturity `T`) that has no natural translation onto the calendar-time lag-shape axis (`Γ_j`) DY spillover and problem 12's genericity argument both operate on — an explicit, argued scope boundary, not a silent omission (§2.6). |

---

## 1. The CFG (2016) no-arbitrage condition, cited precisely

Fetched and read directly from the primary source (`arXiv:1406.4301v2`, `q-fin.MF`, revised 7 May
2015; published *Finance and Stochastics* 20(2), 2016, 267–320, DOI
`10.1007/s00780-016-0291-5` — this citation was cross-checked against the arXiv abstract page
independently of the survey document and matches it exactly; no correction needed here, unlike
problem 16's inherited Schöneborn–Schied citation error from the same survey lineage).

### 1.1 The object: multiplicative spreads

For a family of tenors `D={δ_1,...,δ_m}`, `0<δ_1<...<δ_m`, CFG define (their eq. (2.2))
```
S^{δi}(t,T) := (1 + δ_i L_t(T,T+δ_i)) / (1 + δ_i L^D_t(T,T+δ_i))
```
— the ratio of a (normalized) FRA rate to a (normalized) simply-compounded OIS forward rate, for
`i=1,...,m`. Their own abstract states the paper's headline construction result directly: *"we
derive an HJM drift and consistency condition ensuring absence of arbitrage and, in addition, we
show how to construct models such that multiplicative spreads are greater than one and ordered
with respect to the tenor's length."*

### 1.2 Requirement 3.12 (quoted, their numbering)

> *The family of spreads `{(S^δ(t,T))_{t∈[0,T]}, T≥0, δ∈D}` should satisfy*
> *(i) `(S^{δi}(t,T))_{t∈[0,T]}` is a `Q^T`-martingale, for every `T≥0` and for all `i∈{1,...,m}`;*
> *(ii) `S^{δi}(t,T) ≥ 1` for all `t≤T`, `T≥0` and `i∈{1,...,m}`.*

Immediately followed, unlabeled but stated as a standing desideratum: *"it is additionally
desirable to have spreads which are ordered with respect to the different tenors `δ_i`, that is
`S^{δ1}(t,T) ≤ ··· ≤ S^{δm}(t,T)`, for all `t≤T` and `T≥0`."*

### 1.3 The mechanism: Corollary 3.17 (quoted)

CFG model the log-spot-spreads via a **common, lower-dimensional process** `Y` (their §3.3.1):
`Zi_t := u_i'Y_t`, for fixed vectors `u_1,...,u_m ∈ R^n`. Their Corollary 3.17:

> *Consider a risk neutral HJM-type multiple yield curve model such that `Y` takes values in a
> cone `C⊂R^n` and `u_i∈C*`, for `i=1,...,m`, where `C*` denotes the dual cone of `C`. Then
> Requirement 3.12 is satisfied. Moreover, if `u_1≺u_2≺···≺u_m`, where `≺` denotes the partial
> order of `C*`, then we have `S^{δ1}(t,T)≤···≤S^{δm}(t,T)` for all `t≤T` and `T≥0`.*

The proof is one line: `S^{δi}(t,T)=E^{Q^T}[e^{u_i'Y_T}|F_t]≥1` because `u_i'Y_T≥0` identically —
a statement purely about the **sign structure** of `Y`'s support and the loadings `u_i`, layered
on top of whatever stochastic dynamics `Y` has (governed separately by Theorem 3.15's
consistency/drift conditions, §2.6 below). This is the precise mechanism this problem formalizes as
a VECM-embeddable constraint in §2.

### 1.4 Definition 5.8 (quoted in part) — the level is calibrated separately, but NOT a source of
CFG's own admissibility guarantee (correction, see box below)

CFG's own "shifted" affine multiple-curve model construction:
```
S^{δi}(t,T) = S^{δi,M}(0,T) · e^{u_i'Y_t+φ(T-t,0,u_i,1)-φ(T-t,0,0,1)+⟨ψ(T-t,0,u_i,1)-ψ(T-t,0,0,1),X_t⟩}
             / e^{u_i'Y_0+φ(T,0,u_i,1)-φ(T,0,0,1)+⟨ψ(T,0,u_i,1)-ψ(T,0,0,1),X_0⟩}
```
— the observed **market curve** `S^{δi,M}(0,T)` (a deterministic initial calibration target,
fully separate from the stochastic-dynamics engine `(X,Y)`) enters multiplicatively and is
divided by its own model-implied value at `t=0`, so the STOCHASTIC part of the model can be
specified (subject to Theorem 3.15's own consistency/drift conditions) independently of what
LEVEL the observed market curve sits at. This is the primary-source basis for §2.4's orthogonality
argument below — the separation itself is real and correctly cited.

> **Correction (added after adversarial verification, not present in this note's original
> derivation).** CFG's own text, in the sentence immediately following Definition 5.8, states
> explicitly: *"it is not a priori guaranteed that `S^δ(t,T) > 1`"* under this exact shift
> construction. The guarantee this problem's §1.3/Corollary 3.17 relies on is instead a property
> of the RAW, un-shifted model (Definition 5.3: `S_i(t,t)=e^{u_i'Y_t}`, no separate level term),
> via `Y`'s support lying in the cone `C`. So Definition 5.8's level/dynamics separation is real
> and is the correct citation for *why* the level can be varied independently of `Ω,Δ,Ψ,Σ` in
> §2.5(i) below — but it must **not** be cited, as this note's first draft did, as itself
> delivering or being "the most faithful reading of" CFG's positivity guarantee. Both readings in
> §2.5 are therefore best understood as this problem's own relaxations for translating Requirement
> 3.12 onto a calendar-time VECM, not as literal instances of CFG's theorem — see §2.2's own proof
> that exact a.s. positivity is in any case structurally unreachable in the linear-Gaussian VECM
> class used here, which is the more fundamental reason neither reading can claim to *be* CFG's
> guarantee.

---

## 2. Formalizing CFG admissibility as a constraint on problem 12's VECM parameter space

### 2.1 The model: a minimal 2-tenor extension of problem 12's own triangular design

Per the task's own permitted simplification ("a simplified 2-curve system if that is sufficient
to test the question cleanly"), this problem extends problem 12's own bivariate triangular VECM
(`research/problem12_network_cointegration/p12_lib.py`, reused verbatim below, not
re-implemented — see `p17_lib.py`'s provenance header) to a minimal `m=2`-tenor system: one
common, weakly-exogenous OIS-like leg `Y_0` (driftless `I(1)`, exactly problem 12's own "leg 2"),
plus **two** tenor-FRA-like legs, each individually triangular-cointegrated with `Y_0` exactly as
in problem 12:
```
Y_0,t = Y_0,t-1 + eps_0,t                                    (OIS leg, driftless I(1))
Z_i,t = mu_i + sum_j phi_i,j (Z_i,t-j - mu_i) + eps_i,t       (tenor-i log-spread, stationary AR(k_i))
Y_i,t := Z_i,t + beta0_i * Y_0,t                              (tenor-i FRA-implied log-rate), i=1,2
corr(eps_1,eps_2)=chi12,  corr(eps_0,eps_i)=chi0i
```
This is a genuine trivariate VECM with cointegration rank 2 — this problem's own concrete instance
of CFG's `Z_i:=u_i'Y_t` common-process construction (§1.3), specialized to `n=1` (a shared OIS
factor) plus tenor-specific idiosyncratic short-run dynamics `Z_i` correlated via `χ_12`, which is
enough to test *both* halves of Requirement 3.12 (positivity, needing only one tenor; ordering,
needing at least two) while remaining a direct, checkable extension of problem 12's own machinery,
not new machinery from scratch. **Justification for stopping at `m=2` rather than a general
`m`-tenor system**: CFG's own ordering mechanism (Corollary 3.17) is pairwise-transitive by
construction (`u_1≺u_2≺···≺u_m` reduces to `m-1` adjacent-pair conditions), so the qualitative
question ("does admissibility restrict `Γ`-shape freedom") is fully tested by the `m=2` case; a
larger `m` would add more pairwise ordering constraints of the same type, not a qualitatively new
mechanism. Flagged as a real scope boundary, not claimed to be fully general (§6).

`mu_1, mu_2` (the spreads' deterministic levels) are new parameters, absent from problem 12's own
model (which had `mu=0` throughout, since only the *fluctuation* dynamics mattered for its own
`Ω/Δ/GFEVD` objects) — added here specifically to carry CFG's calibration/level content (§1.4).

### 2.2 Why exact CFG admissibility (Requirement 3.12(ii) + ordering, taken literally) is structurally unreachable in this — or any — linear-Gaussian VECM

`p17_cfg_derivation_check.py` Part B. `Z_t` is stationary Gaussian `N(μ,γ_Z(0))`, so
`P(Z_t<0)=Φ(-μ/σ_Z)`:

| margin `μ/σ_Z` | `P(Z_t<0)` |
|---:|---:|
| 0 | `5.00×10⁻¹` |
| 3 | `1.35×10⁻³` |
| 5 | `2.87×10⁻⁷` |
| 8 | `6.22×10⁻¹⁶` |
| 10 | `7.62×10⁻²⁴` |

Strictly positive at **every** tested (and every possible finite) margin — there is no way to
choose `μ` (or, more generally, any finite-variance Gaussian shift) that makes `P(Z_t<0)=0`
exactly. Contrasted directly against CFG's own actual mechanism: a toy CIR-type process
(`dY_t=κ(θ-Y_t)dt+σ√Y_t dW_t`, `κ=0.10,θ=3.0,σ=0.7`, satisfying the Feller condition
`2κθ=0.6≥σ²=0.49`) simulated at fine discretization (`Δt=0.05`, 200,000 steps) stays at or above
`0` throughout except for `116` full-truncation-Euler-scheme negative excursions — an explicitly
flagged **discretization artifact** of the Euler scheme (Feller's own 1951 / CIR's own 1985
boundary-non-attainment theorem guarantees the *true*, continuous-time CIR law never touches `0`
under this condition; the Euler artifact is reported for honesty, not glossed over, and is not
claimed to be a re-derivation of CIR/Feller's own theorem). **Conclusion**: CFG's own mechanism
for exact positivity requires leaving the linear-Gaussian-innovation class entirely (into
affine/cone-valued, state-dependent-volatility processes) — a literal transplant of Requirement
3.12(ii) onto the class of models problem 12's Theorem 1 and standard Diebold–Yilmaz GFEVD
practice both operate on is not merely difficult, it is **structurally empty** (no member of the
class satisfies it exactly, for any finite parameters). This is why a relaxation is necessary, and
is stated as a relaxation everywhere below, not silently substituted for the literal condition.

### 2.3 The relaxation used: a high-probability margin

`Z_{i,t}` is stationary Gaussian, so `P(Z_{i,t}<0)=Φ(-μ_i/σ_{Zi})` is small but never zero;
likewise `P(Z_{1,t}>Z_{2,t})=Φ(-(μ_2-μ_1)/σ_{Z2-Z1})`. Define, as this problem's own operational
proxy for Requirement 3.12(ii) + ordering (new derivations, not present in `p12_lib.py`, cross-
checked against direct simulation to `≤1.10%` relative error across 3 test cases in
`p17_cfg_derivation_check.py` Part A):
```
positivity_margin(mu_i, phi_i, sigma_i) := mu_i / sigma_Zi ,      sigma_Zi = sqrt(gamma_Zi(0))
ordering_margin(mu1,phi1,sigma1, mu2,phi2,sigma2, chi12) := (mu2-mu1) / sqrt(Var(Z2-Z1))
```
where `γ_Z(0) = σ² Σ_h ψ_h²` is the ORDINARY (not long-run) stationary variance of the spread —
the standard MA(∞) variance identity (Hamilton 1994, Ch. 3/10) — and
`Var(Z2-Z1) = γ_{Z1}(0)+γ_{Z2}(0)-2·Cov(Z1,Z2)`, with the new closed form
`Cov(Z1_t,Z2_t) = χ_12·σ_1·σ_2·Σ_h ψ_{1,h}·ψ_{2,h}` (derived by hand, since `eps_1,eps_2` are
correlated only contemporaneously — cross terms at `h≠g` vanish; both cross-checked against
direct simulation, `≤1.10%` relative error). **A shape (`φ_1,φ_2,χ_12`) plus a level pair
`(μ_1,μ_2)` is called admissible at threshold `q` if both positivity margins and the ordering
margin are `≥q`.**

### 2.4 The key structural fact: `γ_Z(0)` is an ENERGY functional, `Ω_11` is a DC-gain functional

This is the mechanism the whole search turns on, verified before building anything on top of it
(`p17_cfg_derivation_check.py` Part A, and a standalone check reusing problem 12's own 6 named
shapes at fixed `κ_eff=0.10`): `Ω_11=ψ(1)²σ²` (problem 12's Theorem 1 object) depends on `{φ_j}`
only through the DC gain `ψ(1)=Σψ_h` — flat to `2×10⁻¹⁵` relative across the 6 shapes, exactly as
problem 12 found. `γ_Z(0)=σ²Σψ_h²`, by contrast, is a **sum-of-squares/Parseval-energy**
functional — the SAME mathematical species as the GFEVD numerator/denominator (problem 12's own
note, its own §1.3, explicitly frames this DC-gain-vs-energy tension as "the entire mathematical
content of what follows"), and **varies by 73%** across the same 6 shapes at the same fixed `κ_eff=0.10`
(`4.29` to `10.16`), with a positive (if noisy at `n=6`) rank correlation to GFEVD spillover. This
single fact is *why* CFG admissibility (built from `γ_Z(0)`, an energy functional) has a real
chance of interacting with spillover (also an energy functional) even though it provably cannot
interact with `Ω_11`/`Δ_21`/`Var(β̂)` (DC-gain functionals) — the two readings in §4 test exactly
how much of that chance is realized.

### 2.5 Two readings, and why both are defensible

- **Reading (i), level FREE.** `μ_1,μ_2` recalibrated per shape to just clear the margin. Uses
  CFG's own Definition 5.8 (§1.4) only for the (correctly cited) fact that the level is a
  *separate calibration target* from the stochastic-dynamics engine — **not**, per §1.4's own
  correction box, as a claim that this reading itself instantiates CFG's Corollary 3.17
  guarantee. Since `μ` appears in *none* of `Ω,Δ,Ψ_h,Σ` (it is a pure location shift of `Z`),
  admissibility under this reading is achievable **for any shape** — proved exactly in §4.1, not
  merely observed. This is real content regardless of the citation correction: it is a
  self-contained algebraic fact about this problem's own relaxed margin.
- **Reading (ii), level FIXED.** `μ_1,μ_2` calibrated once (against a single reference shape) and
  held fixed while `Γ`-shape is swept — the natural reading if one insists on treating the
  *observed, historically-calibrated* average spread level as a structural feature not free to
  re-tune per counterexample shape (a defensible applied-modeling stance, just a different one
  from (i)). This is the genuinely open numerical question, tested in §4.2–§4.3.

### 2.6 What does NOT translate: the consistency/drift conditions (3.12)–(3.13)

CFG's Theorem 3.15 also proves a **consistency condition** (`Ψ^Y_t(u_i)=η^i_{t-}(t)`, their eq.
(3.12)) and an **HJM drift condition** (`∫_t^T α^i_t(u)du = Ψ^Y_t(u_i) - Ψ^{Y,X}_t(...) +
Ψ^X_t(...)`, their eq. (3.13)) pinning the DRIFT of the **forward spread-rate curve** `η_t(T)` —
as a function of the **remaining maturity** `T` — given its own volatility structure across `T`.
This is argued here, not merely assumed, to live on a genuinely different axis than the one
problem 12's genericity theorem is about: the DY-spillover/`Γ_j` machinery is built entirely from
how a **small, fixed set of OBSERVED (already-spot- or near-spot) series co-move across CALENDAR
TIME** (lag `j`, i.e., `t` vs. `t-j`) — it never models a continuum of maturities `T` at all. CFG's
drift/consistency conditions are a **cross-sectional-in-`T`, at-fixed-`t`** restriction — how the
curve's shape across future maturities must relate to its own volatility shape across those same
maturities to avoid arbitrage between FRA contracts of different tenors *and* different maturity
dates. Only the SPECIAL CASE `T=t` of Requirement 3.12 (spot-level positivity/ordering) is a
statement about the calendar-time-indexed OBSERVED process VECM/DY-spillover machinery actually
uses — and that special case is exactly what §2.1–§2.5 formalize and test. A reader could in
principle build a genuinely curve-valued (many-maturity) discretized HJM-VECM hybrid in which the
drift condition *would* constrain calendar-time `Γ`-shape too — not attempted here, and not
claimed impossible in general; flagged as this problem's single most important scope boundary
(§6), not a silent omission.

---

## 3. Numerical grounding of the new closed forms

`p17_cfg_derivation_check.py` Part A: `γ_Z(0)` (two independent closed-form routes — the exact
discrete-Lyapunov solve reused unchanged from problem 12's own `acf_Z`, and the new MA(∞)-series
identity `σ²Σψ_h²`, computed via `scipy.signal.lfilter` for speed — see §7 on why a fast path was
needed) and the new cross-covariance closed form, checked against direct long-run simulation
(`N=600,000` steps, 3 test cases spanning `k=1` to `k=5`, `χ_12∈{-0.3,0.4,0.65}`):

| case | `γ_{Z1}(0)` closed | simulated | rel. err | `γ_{Z2}(0)` closed | simulated | rel. err | cross-cov closed | simulated | rel. err |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 2.881 | 2.890 | 0.30% | 1.326 | 1.328 | 0.15% | 0.7615 | 0.7612 | 0.05% |
| 1 | 8.895 | 8.867 | 0.31% | 1.626 | 1.635 | 0.54% | -0.9995 | -0.9917 | 0.78% |
| 2 | 6.010 | 5.944 | 1.10% | 8.496 | 8.427 | 0.82% | 4.6390 | 4.5914 | 1.03% |

The two closed-form routes (Lyapunov vs. MA-series) agree with each other to machine precision in
every case (`≤8.9×10⁻¹⁶` absolute), confirming the identity itself is exact; the discrepancy
against simulation is finite-sample noise (deliberately reported as relative-% rather than a naive
i.i.d.-based sigma count, which understates true uncertainty for a serially-correlated AR(k) — see
the script's own inline note on this). All errors are `≤1.10%`, well within what a `6×10⁵`-step
Monte Carlo run should produce for a persistent process.

---

## 4. The search

Fixed throughout: `σ_1=1.1,σ_2=0.9,σ_0=1.3`, `β0_1=1.3,β0_2=1.6`, `χ_01=0.30,χ_02=0.35`,
admissibility threshold `q=3.0` (a "3-sigma", `P≈0.14%` one-sided-violation margin, unless
otherwise noted in §4.3), `H∈{1,5,10,40}`. Two shape families swept per reading: problem 12's own
6 named shapes (`AR1_pure, AR2_split_even, AR2_front_loaded, AR3_oscillating, AR5_spread_out,
AR4_negative_lag`, retargeted via `p17_lib.retarget_shape` to each tenor's `κ_eff` — reused, not
re-picked), plus a broad **random** sweep (random-roots-inside-the-unit-disk construction,
`k=1..5`, rejection-sampled for stability after retargeting) — deliberately large (thousands of
draws, not a handful) specifically to avoid repeating problem 12's own Theorem-2 mistake (a claim
checked at one `(v,w,ρ0,χ)` point, later refuted by three independent adversarial counterexample
searches).

### 4.1 Reading (i): level free — genericity survives trivially and exactly

`κ_1=0.10, κ_2=0.14`. Swept 180 named-shape combinations `×` 5 `χ_12` values, plus 2,886 random
combinations = 3,066 total.

| `H` | full range | admissible range |
|---:|---|---|
| 1 | `[53.89,56.53]` (4.82% of mean) | `[53.89,56.53]` (4.82%) |
| 5 | `[38.45,56.37]` (33.69%) | `[38.45,56.37]` (33.69%) |
| 10 | `[35.25,56.32]` (40.07%) | `[35.25,56.32]` (40.07%) |
| 40 | `[30.81,56.30]` (48.67%) | `[30.81,56.30]` (48.67%) |

`3,066/3,066` (100%) admissible — exactly as the orthogonality argument (§2.5) predicts. Separately
confirmed on a fresh 400-draw random sweep spanning `k=1..5`, `κ_eff∈[0.03,0.35]`,
`σ∈[0.5,2.0]`, `χ_12∈[-0.85,0.85]`: `400/400` (100%) achievable by choosing `μ_1,μ_2` alone
(`p17_cfg_derivation_check.py` Part C).

### 4.2 Reading (ii): level fixed — genericity survives, substantially narrowed

Same `(κ_1,κ_2)`. Reference shape = `AR1_pure` retargeted (`φ_1=[0.90]`, `φ_2=[0.86]`),
`χ_12^ref=0.4`: `σ_{Z1}^ref=2.524, σ_{Z2}^ref=1.764`, giving `μ_1^fixed=7.571, μ_2^fixed=14.904`
(held fixed for the entire sweep below). 180 named + 2,873 random = 3,053 total.

| `H` | full range | admissible range (n) |
|---:|---|---|
| 1 | `[53.89,56.53]` (4.81%) | `[54.40,56.53]` (3.81%), n=299 |
| 5 | `[39.76,56.40]` (31.23%) | `[47.06,56.40]` (17.08%), n=299 |
| 10 | `[37.09,56.35]` (36.54%) | `[44.62,56.35]` (21.52%), n=299 |
| 40 | `[35.46,56.33]` (39.75%) | `[43.57,56.33]` (23.44%), n=299 |

`299/3,053` (9.8%) admissible. **Concrete, named, reproducible counterexample pair** (both members
drawn from problem 12's own 6-shape catalogue at `κ_1=0.10,κ_2=0.14`, not hand-picked from the
random sweep — 37 of the 180 named-shape combinations are admissible; this is the min/max of
exactly those 37):
```
LOW:  tenor1 = AR5_spread_out, phi1=[0.300,0.150,0.150,0.150,0.150]
      tenor2 = AR5_spread_out, phi2=[0.287,0.143,0.143,0.143,0.143]
      chi12 = 0.0   ->  S(H=10) = 52.234   (positivity margins 4.32, 11.68; ordering margin 3.38)
HIGH: tenor1 = AR1_pure,       phi1=[0.90]
      tenor2 = AR1_pure,       phi2=[0.86]
      chi12 = 0.6   ->  S(H=10) = 55.586   (positivity margins 3.00, 8.45; ordering margin 3.57)
```
Relative spread `6.2%` (of the mean of the 37 named-shape admissible combinations) — **the same order of magnitude as
problem 12's own headline `6.1%` number**, at identically-matched `(Ω_1,Δ_1,Ω_2,Δ_2)` for both
tenors (verified flat to `~10⁻¹⁵` relative across all 6 named shapes at each tenor's own `κ_eff`,
re-checked in this 3-variable system, not assumed to carry over from problem 12 unchanged — see
`omega_check` in the results JSON). This is a genuine, admissible counterexample family: two
Gamma-shapes satisfying CFG's own (relaxed) admissibility condition, with identical
Engle–Granger asymptotic precision for both tenors, and meaningfully different DY spillover.

### 4.3 Threshold robustness — the narrowing effect is real and monotone, not a threshold artifact

A genuine pitfall caught and fixed while building this check: naively recalibrating `μ_fixed` at
the *same* `q` used to test admissibility makes the test **exactly `q`-invariant by algebraic
cancellation** (`positivity_margin = q·σ_ref/σ(φ) ≥ q ⟺ σ(φ)≤σ_ref`, independent of `q`) — caught
before being used for any claim (documented in `run_reading`'s own docstring in
`p17_admissibility_search.py`). The correct check calibrates `μ_fixed` **once**, at `q_cal=3.0`,
and varies only the admissibility TEST threshold `q_test`:

| `q_test` | % admissible | admissible `S(H=10)` range |
|---:|---:|---:|
| 2.0 | 54.9% (894/1628) | 39.35% of mean (full range 40.06%) |
| 3.0 | 11.2% (182/1618) | 16.36% of mean (full range 38.12%) |
| 4.0 | 0.4% (6/1613) | 5.54% of mean (full range 33.29%) — thin (`n=6`), but non-degenerate |

Monotone and intuitive: a looser margin barely restricts anything (genericity essentially fully
survives); a stricter margin narrows the surviving range substantially, but — even at the
strictest setting tested, with only 6 surviving combinations — the range does **not** collapse to
a single point.

### 4.4 Cross-kappa secondary check — a weak, non-significant suggestive link

Does admissible-subset spillover correlate with precision across *different* persistence levels
(problem 12's own §5 "shared regime" question, now under admissibility)? 6 `(κ_1,κ_2)` pairs from
`(0.05,0.06)` to `(0.30,0.32)`, mu-fixed reading, 800 random draws each:

| `κ_1` | `κ_2` | `Ω_1` | admissible `S(H=10)` range | mean admissible `S(H=10)` |
|---:|---:|---:|---|---:|
| 0.05 | 0.06 | 484.0 | `[45.16,56.40]` (20.82%) | 53.96 |
| 0.08 | 0.10 | 189.1 | `[46.69,56.38]` (17.84%) | 54.31 |
| 0.10 | 0.14 | 121.0 | `[47.73,56.28]` (15.71%) | 54.48 |
| 0.15 | 0.18 | 53.8 | `[50.60,55.95]` (9.82%) | 54.43 |
| 0.22 | 0.28 | 25.0 | `[49.33,55.98]` (12.25%) | 54.35 |
| 0.30 | 0.32 | 13.4 | `[51.79,55.93]` (7.59%) | 54.53 |

The admissible RANGE narrows fairly steadily as `κ` grows (weaker persistence, tighter spread
distribution, more of the shape space excluded by the fixed level) — a real, visible pattern, not
formally derived here (flagged in §6). The MEAN, however, is nearly flat (`53.96` to `54.53`, under
`1.1%` variation) despite `Ω_1` spanning a `36×` range — Spearman `ρ(Ω_1,\text{mean adm. }S)=-0.771`,
`p=0.072`, `n=6`: **not significant at the conventional `0.05` level**, and even taken at face
value the effect size is tiny. Reported as suggestive only, exactly matching this project's own
repeated caution (problems 11, 12, 14) against reading too much into a small-`n` correlation.

---

## 5. Finite-sample honesty check

`p17_finite_sample_check.py` — a lighter-weight version of problem 12's own §2.5 check, run
specifically on this note's headline admissible pair (`AR1_pure` vs. `AR5_spread_out`, both
tenors), `T=2000`, 6,000 reps:

| tenor | shape | `Var(T(β̂-β₀))` | population `Ω_11` |
|---|---|---:|---:|
| 1 (`κ=0.10`) | `AR1_pure` | `815.6±14.9` | `121.0` |
| 1 (`κ=0.10`) | `AR5_spread_out` | `727.3±13.3` | `121.0` |
| 2 (`κ=0.14`) | `AR1_pure` | `280.0±5.1` | `41.3` |
| 2 (`κ=0.14`) | `AR5_spread_out` | `256.9±4.7` | `41.3` |

Spread across the 2 shapes: `11.4%` (tenor 1), `8.6%` (tenor 2), vs. a Monte Carlo noise floor of
`1.8%` (both). This is the **same, already-flagged, not-newly-discovered** finite-sample
complication problem 12's own §2.5 found and explicitly left un-derived (`7–11×` the noise floor
at its own `Θ≈100–400` operating range; here `Θ_1=κ_1T=200`, `Θ_2=κ_2T=280`, giving `~6×` the noise
floor — consistent, not a new finding, and not investigated further here, for the same reason
problem 12 itself did not fully resolve it: deriving the exact rate/order of this finite-sample
correction is out of this problem's own scope.

---

## 6. What is and is not established

- **Established, precisely cited from the primary source, cross-checked against the survey's own
  paraphrase (no citation error found, unlike problem 16's inherited Schöneborn–Schied error from
  the same survey lineage):** CFG's Requirement 3.12, Corollary 3.17, and Definition 5.8, quoted
  verbatim in §1.
- **Established, proved (not merely observed):** exact a.s. positivity (Requirement 3.12(ii)
  taken literally) is structurally unreachable in the linear-Gaussian VECM class problem 12's
  Theorem 1 and standard DY-GFEVD practice both use — `P(Z_t<0)>0` strictly for every finite
  margin (§2.2).
- **Established, proved as an exact orthogonality fact, then confirmed at scale (3,066 + 400
  points):** under the level-FREE reading (§2.5(i), matching CFG's own Definition 5.8 separation
  of calibration from dynamics), CFG admissibility places **zero** restriction on short-run
  `Γ`-shape freedom — genericity survives exactly, unchanged from problem 12's unconstrained
  result (§4.1).
- **Established, numerically demonstrated on a large (not single-point) sweep, with a concrete
  named reproducible counterexample pair:** under the level-FIXED reading (§2.5(ii)), CFG
  admissibility is a real, substantial constraint (only `9.8%` of a 3,053-point sweep survives)
  that **narrows but does not eliminate** the counterexample family — `21.5%` residual range vs.
  `36.5%` unconstrained at the headline setting, and still non-degenerate (`5.5%` range, `n=6`) at
  the strictest threshold tested (§4.2–§4.3).
- **Established, argued explicitly (not silently assumed):** CFG's own consistency/drift
  conditions (their eqs. (3.12)–(3.13)) govern a maturity-`T`-indexed axis with no natural
  translation onto the calendar-time lag-shape (`Γ_j`) axis DY-spillover machinery operates on;
  only the `T=t` special case (spot-level positivity/ordering) is argued to translate, and is what
  this problem actually formalizes and tests (§2.6). This is the single most important scope
  boundary of this attempt.
- **Established, numerically demonstrated, explicitly flagged as suggestive only:** the
  cross-kappa admissible-subset spillover-vs-precision link (§4.4) — real-looking (`ρ=-0.77`) but
  not statistically significant at `n=6` (`p=0.072`) and economically tiny in the effect size
  actually observed (`<1.1%` mean movement against a `36×` range in `Ω`).
- **Not established / explicitly out of scope of this attempt:**
  - **Only `m=2` tenors, `N=3` total variables.** CFG's own framework handles general `m`; §2.1
    argues (not proves) that the qualitative finding should extend to larger `m` since ordering is
    pairwise-transitive, but this was not checked.
  - **The specific admissibility-threshold values (`q=2,3,4`) and the specific reference-shape
    choice (`AR1_pure`) used to calibrate the fixed level are this problem's own modeling
    choices**, not derived from CFG's paper (which states no numeric threshold at all) or from
    real market data. A different reference shape (e.g. the shape with the *smallest* `γ_Z(0)`
    rather than a middling one) would shift the admissible fraction; the qualitative
    "narrows-but-survives" finding is checked to be threshold-robust (§4.3), but not
    reference-shape-robust — not checked here. **Addendum, adversarial verification**: one
    re-verifier independently swept the reference-shape choice itself and found the exact
    admissible fraction is genuinely sensitive (0%-39% across different references, vs. this
    note's own single-reference 9.8%) — confirming this flagged gap is real, not innocuous — but
    also found `AR1_pure` (this note's actual choice, ranked 4th of 6 by energy) is a reasonably
    neutral pick, not an extreme one that would inflate the counterexample story, and that a
    non-degenerate spillover range survived in every reference choice where the admissible set was
    non-empty — the qualitative "narrows but does not collapse" finding held up under this
    additional check even though the exact percentage does not.
  - **The narrowing-with-`κ` pattern in §4.4 is observed, not analytically derived.** No closed-form
    account of why the admissible RANGE narrows as persistence weakens is given.
  - **Only Engle–Granger single-equation OLS**, exactly problem 12's own scope boundary, inherited
    unchanged — Johansen ML/FM-OLS/DOLS not worked through for this multi-curve extension either.
  - **Only the DY total spillover index and specific pairwise directional entries** were computed;
    other network centrality measures (eigenvector, PageRank-style) were not tried, matching
    problem 12's own unaddressed scope item.
  - **No real market data.** Like problem 12, this is a pure synthetic-parameter numerical/
    analytical exercise; a real OIS/tenor-FRA basis-spread dataset (flagged by the survey itself
    as sitting behind paid ICE/Bloomberg feeds, or reachable via this repo's own crypto
    perp-funding-vs-futures-basis proxy from problem 7) was not fetched or used here — out of
    scope of the specific bounded task assigned.
  - **This attempt has not yet been independently adversarially verified**, per this project's own
    two-step process. Given problem 12's own direct predecessor experience (a claim checked at one
    point, refuted after adversarial verification found a 62% failure rate on a broader sweep),
    the large-sweep design here (thousands of points, not a handful) is a deliberate attempt to
    reduce that specific risk, not a substitute for independent verification.

---

## 7. A performance note (for the record, not a finding)

`p17_lib.py`'s new large-`H` admissibility-margin functions (`gammaZ0`, `cross_covariance_Z`)
initially reused problem 12's own ported `acf_Z`/`ar_to_psi` at `Hmax=4000-20000`, which are
correct but use raw Python loops — profiled at `~28ms`/call, making the intended multi-thousand-row
sweep impractical (a background run was killed after 2 minutes with no useful progress). Fixed by
adding `ar_to_psi_fast` (`scipy.signal.lfilter`) and `*_fast` aliases for the margin functions,
verified to agree with the original (ported, unmodified) routes to machine precision at small `H`
and `≤1.10%` at large `H` against independent simulation (§3) before being relied on anywhere
performance-sensitive — an `~80×` speedup (`83ms→1ms`/iteration), making the full search run in
under 3 minutes. The ported functions themselves were left untouched throughout, to preserve their
provenance/attribution to problem 12's own already-adversarially-verified code.

---

## 8. Reproduction

```
cd research/problem17_multicurve_genericity
python p17_cfg_derivation_check.py       # Part A/B/C: closed-form checks, positivity impossibility, mu-free achievability
python p17_admissibility_search.py       # Sec 4.1-4.2, 4.4: main search, both readings, cross-kappa sweep
python p17_threshold_robustness_check.py # Sec 4.3: threshold sensitivity (imports p17_admissibility_search)
python p17_finite_sample_check.py        # Sec 5: finite-T Engle-Granger Monte Carlo on the headline pair
python p17_verdict.py                    # assembles headline numbers into results/p17_verdict.json
```
All outputs land in `research/problem17_multicurve_genericity/results/*.json`, committed alongside
this note (the largest, `p17_admissibility_search_results.json`, deliberately omits the full
per-row random-sweep dump — kept to named-shape rows plus summary statistics — to stay a
reasonable size; the random sweep is exactly reproducible via the fixed `rng` seed `90210`). No
external network calls are made by any script; all VECM/VAR objects are synthetic (no real market
data used in this attempt — see §6).

---

## 9. Citations and sources

Cuchiero, C., Fontana, C. & Gnoatto, A. (2016), "A general HJM framework for multiple yield curve
modelling," *Finance and Stochastics* 20(2), 267–320, DOI 10.1007/s00780-016-0291-5,
arXiv:1406.4301v2 [q-fin.MF] (fetched and read directly from the arXiv PDF — Sections 2, 3.3,
Corollary 3.17, Definition 5.8 read in full; citation cross-checked against the arXiv abstract
page independently of the survey document, matches exactly). This repo's own problem 12
(`notes/problem12_network_cointegration/attempt1.md`, `research/problem12_network_cointegration/
p12_lib.py`, `p12_genericity_check.py`, `p12_regime_counterexample.py`, branch
`attempts/problem12-network-cointegration-bridge`, commit `b3f8e89`) — read in full and reused
directly, not paraphrased. `papers/market_dynamics_survey_area10.md` §3 (branch
`survey/area10-predatory-credit-latency-rates-hedging`) — the originating open-problem statement,
also absent from this branch's own tree (built off `main` per this problem's own task
instruction, same housekeeping gap problem 12's own note flagged for its own missing survey doc —
not fixed here for the same reason). Hamilton, J. (1994), *Time Series Analysis*, Princeton
University Press, Ch. 3/10 (MA(∞) variance identity `γ(0)=σ²Σψ_h²`, standard, not independently
re-derived from a primary paper). Feller, W. (1951), *Annals of Mathematics* 54(1) and Cox,
Ingersoll & Ross (1985), *Econometrica* 53(2) (CIR boundary non-attainment under the Feller
condition — cited for the §2.2 contrast illustration only, not re-derived or claimed as a novel
result of this attempt). Phillips, P.C.B. (1991), *Econometrica* 59(2) (the classical
cointegrating-regression asymptotic law, reused via problem 12's own citation, not re-fetched
here). Pesaran, M.H. & Shin, Y. (1998), *Economics Letters* 58(1); Diebold, F.X. & Yilmaz, K.
(2009, 2012, 2014) (the generalized-FEVD/DY spillover machinery, reused via problem 12's own
citation and code, not re-derived).
