# Problem 12 — the network-cointegration bridge: does spillover centrality bound hedge-ratio precision?

*Branch `attempts/problem12-network-cointegration-bridge`. Written 2026-08-13, attacking
`papers/market_dynamics_survey_area9.md` §2 ("Cross-asset network / lead-lag / contagion
structure"), the third of its three "Sharpest open problems", chosen over the two
HIGH-tractability items (extending Hoffmann–Rosenbaum–Yoshida's lead-lag estimator under
microstructure noise; extending Lütkepohl's CLT to the generalized FEVD) because it plugs
directly into this project's own strongest existing result — problem 7's fully-proven,
adversarially-verified hedge-ratio-error theorem (`notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md`).
Exact question restated in the survey's own words: "formalize whether DY-style spillover
structure carries any provable information about the asymptotic variance of an
Engle–Granger cointegrating vector (hedge ratio) — plugging directly into problem 7's own
proven variance-channel constants (`g1=10.7583` for orthogonal legs) as a concrete numeric
target, either to tighten it or to prove a clean no-free-lunch negative."*

**Status: the no-free-lunch/genericity result (Theorem 1) is CONFIRMED at the population
level to machine precision, connected to problem 7's `g1` corner by an exact continuum-limit
derivation, not an analogy — this half survived independent adversarial verification cleanly.
The "minimal common-factor restriction" result (originally labelled Theorem 2) does NOT
survive verification and is corrected below, not left standing: it is true for the one
example this attempt checked, but false as the general claim it was written as. No simple
positive characterization is established by this attempt — see the correction preamble.**

Code: `research/problem12_network_cointegration/` (`p12_lib.py`, `p12_formula_check.py`,
`p12_genericity_check.py`, `p12_common_factor_theorem2.py`, `p12_regime_counterexample.py`,
`p12_problem7_bridge.py`, `p12_verdict.py`). Every number below is emitted into
`research/problem12_network_cointegration/results/*.json` by those scripts; none is
hand-transcribed. Total run time under five minutes (the finite-sample Monte Carlo dominates).

---

> **ADVERSARIALLY VERIFIED 2026-08-14 — VERDICT: PARTIAL, one headline theorem withdrawn as
> generally stated, by three independent verifiers converging on the same finding.** All three
> independently re-derived Theorem 1's closed forms by hand, re-implemented the GFEVD/VECM
> machinery from scratch, and independently re-derived the exact continuum-limit bridge to
> problem 7 — all confirmed, no issues. All three also independently tested "Theorem 2" (§3,
> the rank-1 common-factor restriction, originally claimed to give exact monotonicity "over
> the entire range of `c` for which the VAR is stable") beyond the single `(v,w,ρ₀,χ)` point
> this attempt itself checked, and all three found it **false as a general claim**:
>
> - Verifier 1 constructed an explicit, exact counterexample within the theorem's own stated
>   hypotheses (`v=(0.4,1.0), w=(1.0,-0.5), ρ₀=0.7, χ=±0.25`) giving `Ω_{11·2}` **strictly
>   decreasing** in `c` (Spearman `ρ=-1.0000` exactly) while the spillover index is strictly
>   increasing — the literal reverse of the claim — and a 60-draw random sweep within the
>   stated class found the claimed direction in only 11/60 draws (32/60 reversed, 17/60
>   non-monotone); even an "economically plausible" positive-loading sub-class failed 38% of
>   the time.
> - Verifier 2 found that, using this attempt's own literal `(v,w,ρ₀,χ)` from §3.1, the
>   *same* stable range of `c` extends to negative values (down to `c≈-2.07`) that this
>   attempt's own script never scanned (it only tried `c≥0.01`) — and there, `Ω_{11·2}` is
>   non-monotone with Spearman `ρ=-1.0000`, again the reverse of the claim.
> - Verifier 3 ran a 193-trial random sweep and found monotonicity failing in 62.2% of valid
>   draws within the exact stated class, including a clean counterexample built from this
>   attempt's own literal `ρ₀=0.85, k=30`.
>
> **Root cause, identified independently by all three and confirmed correct:** the original
> §3 argument correctly shows that under the rank-1 restriction, `Ψ_h` for `h≥1` collapses to
> a single scalar sequence `λ_h(c)` times a fixed matrix — but then incorrectly infers that
> `Ω_{11·2}` (the Phillips-ratio *conditional* variance, a nonlinear/rational function of
> `Ω`'s entries, `Ω_11 − Ω_12²/Ω_22`) must inherit monotonicity from that scalar collapse. It
> does not in general: `Ω_22` also grows with `c` in the general case, and partialling it out
> of `Ω_11` can make the conditional variance behave non-monotonically even while both the raw
> variance and the spillover index move monotonically. This is a genuine logical gap, not an
> unlucky numerical instance — confirmed by three independent proof attempts at explaining it
> the same way. Corrected throughout §0/§3/§6 below; nothing in Theorem 1, §4's problem-7
> bridge, or §5's regime-counterexample is affected (§5's exact reported noise-decay threshold
> was only loosely, not exactly, reproduced by one verifier — its qualitative shape held; not
> a correction, noted for completeness).
>
> One housekeeping gap, also found by all three: `papers/market_dynamics_survey_area9.md`,
> which this note quotes as "the survey's own words," is absent from this branch's own tree
> (it lives on a sibling branch) — the quoted content is verbatim-accurate, but a reader
> checking out only this branch cannot verify it without fetching elsewhere. Not fixed here
> (this branch was built off `main`, per its own stated instruction, and merging the survey
> branch in is left to whoever finalizes this line of work — flagged so it is not forgotten).
>
> Independent verification code:
> `D:/Temp/claude/d--xauusd-system/9c564d34-654f-4a6b-bd23-31779955c95a/scratchpad/p12_verify/`
> (session scratchpad, three verifiers, not repo-committed, per this project's convention).

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| In an **unrestricted** VECM, does DY-style spillover-network centrality (built from the short-run `Γ_j` matrices) carry provable information about, or a bound on, the asymptotic variance of an Engle–Granger-estimated cointegrating vector? | **No — a genuine no-free-lunch/genericity theorem (Theorem 1), confirmed to machine precision.** The classical Phillips (1991) asymptotic law for `T(β̂−β₀)` depends on short-run dynamics only through the single aggregate transfer-function value `Ψ(1)=(I−ΣΓ_j)^{-1}` (a textbook fact: `Ω=Ψ(1)ΣΨ(1)′`). The Pesaran–Shin (1998) generalized FEVD that Diebold–Yilmaz centrality is built from is a horizon-resolved **sum-of-squares** functional of the *full* `{Γ_j}` sequence that does not factor through `Ψ(1)` alone. Verified: 6 genuinely different AR-shapes at fixed aggregate persistence give `Ω,Δ` identical to **1e-15 relative** (§2.3) while the DY total spillover index varies by up to **6.1%** across the same shapes (§2.4). |
| Does this hold in problem 7's own model? | **Yes, in the sharpest possible way.** Problem 7's spread is a pure OU/AR(1) process — `Γ` is **identically zero** (no extra short-run lags at all), so a `Γ`-based spillover network does not merely carry no information, it **does not exist**. Yet `Var(β̂)` is fully alive and precisely quantified (`g₁=10.7583` etc.). This note's own general `Δ_{21}=χσ₁σ₂(ψ(1)−1)` formula reduces **exactly** to problem 7's own `χσσ_B/κ` in the continuous-time limit — verified: relative error `= κΔt` **exactly**, at 9 grid points from `Δt=1` to `Δt=10⁻⁴` (§4.1). |
| Is there a minimal restriction under which centrality **does** carry information, as the survey anticipated ("characterizing the minimal common-factor/proportional-dynamics restriction")? | **No — not established, corrected after adversarial verification.** §3 originally claimed a rank-1 "single common dynamic factor" restriction (`Γ_j = c·ρ₀^{j−1}·M`, only the scalar loading `c` free) makes `Ω_{11·2}` and the DY spillover index both exactly monotone in `c`, "over the entire range of `c` for which the VAR is stable." This is true for the single `(v,w,ρ₀,χ)` point originally checked (Spearman `ρ=1.000000`) but **false as a general claim** — three independent verifiers each found explicit counterexamples within the theorem's own stated hypotheses, including cases where `Ω_{11·2}` and the spillover index move in *opposite* directions (Spearman `ρ=-1.0000`). The rank-1 restriction alone is not sufficient; no simple sufficient condition is established by this attempt. See §3. |
| Strongest attempted counterexample: does a **shared regime** driving both short-run propagation and long-run persistence rescue the general case, as the task explicitly asked to test? | **Partially, and fragile.** A single latent "connectedness regime" `r` that mechanically drives both the extra-lag strength and the aggregate persistence gives real correlation at exact coupling (Spearman `ρ=0.876–0.90`). But the correlation **collapses to statistical insignificance** (`ρ=0.109, p=0.50`) once modest *independent* shape noise (`sd=0.20`, about a third of the regime-loading scale) is layered on top, and turns **significantly negative** at larger noise (`ρ=−0.48` at `sd=0.80`, `p=0.0017`) (§5). |
| Even in the best case (exact coupling, or the exact Theorem-2 restriction), is the relationship practically useful? | **Weakly, at best.** Over the entire stable range of the regime strength (`Ω₁₁` spanning `3.4` to `135`, a 40× range), the DY spillover index moves only from `28.18%` to `28.33%` — a `<1%`-relative range. A perfect rank correlation describes an *ordering*, not a usable *magnitude*: realistic estimation noise in an empirical spillover index would swamp this range (§5, §6). |
| Is the population-level genericity result (Theorem 1) also exactly true finite-sample, at realistic training spans? | **Not fully, and this is the note's most important honest complication.** Finite-`T` Engle–Granger Monte Carlo (`T` up to 32,000 steps, 3,000–8,000 reps per cell) shows the across-shape spread in `Var(β̂)` shrinking from `~18%` (`Θ=100`) to `~8%` (`Θ=800–3200`) as span grows — consistent with convergence toward the population-flat prediction, but the residual `~8%` at `Θ=3200` sits `3–4×` above the raw per-shape Monte Carlo noise floor and is **not conclusively distinguished from a genuine non-vanishing finite-sample effect** with the compute used here (§2.5). At problem 7's own realistic operating spans (`Θ≈100–400`), a real `~10–18%` shape-dependent effect is present, and this attempt does not derive its rate analytically. |
| Overall | The survey's negative expectation is **confirmed decisively**; its positive expectation is **not established**. A genuine, machine-precision no-free-lunch result for the unrestricted case (Theorem 1), sharpened by an exact continuum-limit bridge to problem 7's own `g₁=10.7583` and its `Γ=0` corner, survived independent adversarial verification cleanly. The claimed positive result under a common-factor restriction (originally "Theorem 2") is **REFUTED as generally stated** — true for one checked example, false for the majority of the same hypothesis class, per three independent counterexample constructions. What remains standing on the positive side is only §5's fragile, noise-sensitive regime-linked case (real at exact coupling, collapsing under modest independent shape noise) — real, but not a clean characterization. Full generality (`N>2` assets, other centrality measures, Johansen ML/FM-OLS/DOLS worked through explicitly rather than argued, the exact order of the finite-sample correction, and now also a genuine sufficient condition for the positive case) is out of scope of this attempt — see §6. |

---

## 1. Setup: the two objects being bridged

### 1.1 The VECM decomposition, and why it is a free-parameter space

For a bivariate `Y_t=(Y_{1t},Y_{2t})'` that is `I(1)` and cointegrated with rank 1, the Johansen
VECM is
```
ΔY_t = Π Y_{t-1} + Σ_{j=1}^{p-1} Γ_j ΔY_{t-j} + ε_t ,      Π = α β' ,      β = (1,−β₀)' .
```
The Granger representation theorem (Engle & Granger 1987; correctly proved by Johansen 1991,
*Econometrica* 59(2); see also Johansen 1995, *Likelihood-Based Inference in Cointegrated VAR
Models*, Ch. 4) gives the common-trends representation
```
Y_t = C Σ_{s=1}^t ε_s + stationary + deterministic ,      C = β_⊥ (α_⊥' Γ β_⊥)^{-1} α_⊥' ,
Γ := I − Σ_{j=1}^{p-1} Γ_j ,
```
valid **iff** the single non-degeneracy condition `|α_⊥' Γ β_⊥| ≠ 0` holds (this rules out `I(2)`,
nothing more). Beyond the reduced-rank structure of `Π=αβ'` and this one open, generic
condition, `(α, β, Γ_1,…,Γ_{p-1}, Σ_ε)` are **free parameters** — this is the exact formal
content of the survey's framing ("short-run `Γ` and long-run `α·β′` are free parameters
subject only to stationarity") and the structural reason a genericity argument is the right
first move.

### 1.2 What "spillover-network centrality built from `Γ`" means, concretely

The Diebold–Yilmaz generalized-FEVD spillover index (Pesaran & Shin 1998, *Economics Letters*
58(1); Koop, Pesaran & Potter 1996, *J. Econometrics* 74(1); Diebold & Yilmaz 2009 *Econ. J.*
119(534), 2012 *IJF* 28(1), 2014 *J. Econometrics* 182(1)) is built from the MA(∞)/impulse-response
coefficients `Ψ_h` (`Ψ_0=I`, `Ψ_h=Σ_{j=1}^{min(h,p-1)}Γ_jΨ_{h-j}`) of a **stationary** VAR:
```
θ^g_{ij}(H) = σ_{ii}^{-1} Σ_{h=0}^{H-1} (e_i' Ψ_h Σ e_j)² / Σ_{h=0}^{H-1} (e_i' Ψ_h Σ Ψ_h' e_i) ,
```
row-normalized to `θ̃_{ij}(H)=θ^g_{ij}(H)/Σ_jθ^g_{ij}(H)`, total spillover
`S(H)=100·(Σ_{i≠j}θ̃_{ij}(H))/N`. **Standard empirical practice** (almost every applied
connectedness paper) fits this VAR on **returns/differences** `ΔY_t`, i.e. on `Γ` alone,
never on the error-correction term — matching the survey's own framing precisely, and what
this note calls the **"returns" convention** below. A second, non-standard but theoretically
cleaner **"levels" convention** — GFEVD computed directly on the pair whose long-run
covariance Phillips' formula actually uses (§1.3) — is also reported, for honesty, since the
two turn out to behave differently (§2.4).

### 1.3 What "asymptotic variance of the hedge ratio" means, concretely

Engle–Granger step-1 OLS of `Y_1` on `(1,Y_2)` in the triangular representation
(`Y_{1t}=β₀Y_{2t}+u_{1t}`, `ΔY_{2t}=u_{2t}`) has the classical Phillips (1991, *Econometrica*
59(2), "Optimal Inference in Cointegrated Systems") limit
```
T(β̂−β₀) ⇒ (∫B̃dB + Δ_{21}) / ∫B̃² ,     B = BM(Ω) ,
```
`Ω` the **long-run covariance** of `(u_1,u_2)` and `Δ_{21}` the **one-sided long-run
covariance**. Problem 7's own adversarial verification already identifies its own bias term
as exactly this object (ROADMAP.md, problem-7 row, 2026-08-10 pass: *"the limit law is exactly
the classical Phillips form `T(β̂−β)⇒(∫B̃_v dB_u+Δ_vu)/∫B̃_v²`, with the one-sided long-run
covariance `Δ_vu = ∫₀^∞E[σ_BẆ^B_0 Z_h]dh = χσσ_B/κ`"*) — so this is not a new asymptotic
theory being imported, it is the **same** theory problem 7 already uses, made explicit as a
function of `Γ`.

For *any* linear process `u_t=Ψ(L)ε_t`, the long-run covariance matrix is, by definition
(Phillips & Solo 1992, *Ann. Statist.* 20(2); Hamilton 1994, *Time Series Analysis*, Ch. 10),
```
Ω = Ψ(1) Σ_ε Ψ(1)' .
```
This single textbook identity is most of Theorem 1's engine: `Ω` — hence, via the Phillips
ratio, the entire asymptotic law of `β̂` — is a function of the *aggregate* `Ψ(1)`, never of
the individual `Ψ_h`'s separately. GFEVD, by contrast (§1.2), is built from **sums of
squares** of the individual `Ψ_h`'s. A value of a generating function at one point (`z=1`,
"DC gain") and the sum of squares of its Taylor coefficients (a Parseval/`L²`-energy
quantity) are, in general, unrelated functionals of the same coefficient sequence — that
tension is the entire mathematical content of what follows.

### 1.4 This note's concrete model, and its exact link to problem 7

To make §1.1–1.3 numerically checkable, this note uses the **triangular design**:
```
Y_{2,t} = Y_{2,t-1} + ε_{2t}                         (leg 2: driftless I(1), weakly exogenous)
Z_t     = Σ_{j=1}^k φ_j Z_{t-j} + ε_{1t} ,  corr(ε_1,ε_2)=χ     (Z := Y_1 − β₀Y_2, stationary AR(k))
```
This is a genuine (leg-2-weakly-exogenous) VECM(`k`): the standard Said–Dickey/ADF
reparametrization of the AR(`k`) turns it into
`ΔZ_t = −κ_eff·Z_{t-1} + Σ_{j=1}^{k-1}γ_j ΔZ_{t-j} + ε_{1t}`, `κ_eff := 1−Σφ_j`, i.e. `α_Z=−κ_eff`
is the adjustment speed and `γ_1,…,γ_{k-1}` are exactly the survey's "`Γ`" — the *extra*
short-run lags beyond the pure error-correction term. **`k=1` (no `φ_2,…,φ_k` at all) is
problem 7's own model exactly**: `dX=κ(μ−X)dt+σdW`, `d⟨W,W^B⟩=χdt`, discretized at step `Δt`
with `φ_1=1−κΔt`. Everything below studies what happens once `k>1` is allowed — i.e. once a
real "`Γ`" exists to build a spillover network out of.

Closed forms (derived by hand, `omega_delta_closed_form` in `p12_lib.py`, independently
re-verified two more ways in §2):
```
ψ(1) = 1/(1−Σφ_j)              (the AR(k)-to-MA(∞) DC gain of Z's own dynamics)
Ω_11 = ψ(1)² σ_1²  ,   Ω_12 = ψ(1) χ σ_1 σ_2  ,   Ω_22 = σ_2²
Ω_{11·2} = ψ(1)² σ_1² (1−χ²)                        (the Phillips-ratio conditional-variance scale)
Δ_21 = χ σ_1 σ_2 (ψ(1) − 1)
```

---

## 2. Theorem 1 — no-free-lunch / genericity

> **Theorem 1.** For the triangular model of §1.4, `Ω, Δ_{21}` (hence, via Phillips 1991, the
> entire asymptotic law of `T(β̂−β₀)`) depend on the short-run coefficients `φ_1,…,φ_k` only
> through the single aggregate `ψ(1)=1/(1−Σφ_j)` (equivalently, only through `κ_eff`). The DY
> generalized-FEVD spillover index is a genuine function of the full shape `{φ_j}` — not of
> `ψ(1)` alone — so within the (positive-dimensional) family of shapes achieving any *fixed*
> `κ_eff`, the spillover index varies over a real range while `Ω, Δ_{21}`, and (population-level)
> `Var(β̂)` stay exactly constant.

### 2.1 Proof

The closed forms of §1.4 are visibly functions of `ψ(1)` and `(σ_1,σ_2,χ)` only — no other
feature of `{φ_j}` appears. This is not an approximation: `ψ(1)=Σ_hψ_h` is, by definition,
the value of the AR(k)'s generating function `1/(1−Σφ_jz^j)` at `z=1`, and `Ω=ψ(1)²σ_1²` etc.
follow from the general linear-process identity `Ω=Ψ(1)ΣΨ(1)'` (§1.3) applied to this scalar
case. Meanwhile GFEVD's numerator and denominator (§1.2) are sums, over `h=0,…,H−1`, of
**squares** `(e_i'Ψ_hΣe_j)²` — a Parseval/energy-type functional of the *sequence*
`{Ψ_h}`, not of its sum. Two sequences with the same sum can have arbitrarily different sums
of squares (a Cauchy–Schwarz/Parseval fact: without a shape or decay-rate restriction, no
finite bound relates a linear functional to a quadratic one of the same coefficients). ∎

### 2.2 A concrete counterexample pair

`φ=(0.90)` (pure AR(1), `κ_eff=0.10`) vs. `φ=(0.45,0.45)` (AR(2), `κ_eff=0.10` also): identical
`ψ(1)=10`, but `ψ_1=0.90` vs. `0.45` — visibly different shapes. `p12_formula_check.py` §C
adds four more shapes at the same `κ_eff=0.10` (front-loaded, oscillating, spread-out,
negative-lag).

### 2.3 Numerical verification — population level (`p12_formula_check.py`)

**Part A** (closed form vs. an independent direct-autocovariance-summation route, via the
discrete Lyapunov equation, not using `ψ(1)` at all): `Ω_11` matches to relative error `≤1.7e-15`
(exactly `0` in one case) across 5 shapes spanning `κ_eff∈{0.05,0.10,0.30}`.

**Part B** (closed form vs. a long-simulation partial-sum long-run-variance estimator, `4×10⁶`
steps, 200 blocks): `Ω_11,Ω_12` match within `0.15–1.1σ` of the Monte Carlo standard error for
all 3 shapes tested.

**Part C — the headline check.** Six shapes at *exactly* `κ_eff=0.10`
(`AR1_pure, AR2_split_even, AR2_front_loaded, AR3_oscillating, AR5_spread_out,
AR4_negative_lag`), with visibly different `ψ_h` profiles (e.g. `ψ_1∈{0.30,…,1.20}`):

```
Ω₁₁ across 6 shapes:  min=169.00000000  max=169.00000000  relative spread = 2.19e-15
Δ₂₁ across 6 shapes:  min=4.21200000    max=4.21200000    relative spread = 1.05e-15
```
Machine precision. This is the population-level content of Theorem 1, and it is exact, not
approximate.

### 2.4 GFEVD genuinely varies at the same fixed `κ_eff` (`p12_genericity_check.py`)

Same 6 shapes, `σ_1=1.3,σ_2=0.9,χ=0.4,β₀=1.7`:

| shape | `S_returns(H=10)` | `S_levels(H=10)` |
|---|---:|---:|
| AR1_pure | 30.075 | 16.075 |
| AR2_split_even | 28.751 | 16.075 |
| AR2_front_loaded | 30.048 | 16.075 |
| AR3_oscillating | 29.525 | 16.075 |
| AR5_spread_out | **28.289** | 16.075 |
| AR4_negative_lag | 29.872 | 16.075 |

`S_returns` (the standard empirical convention) ranges `[28.289, 30.075]` at `H=10` — a
`6.1%` relative spread, well above any numerical noise (these are exact population
computations, zero Monte Carlo error) — while `Ω_11,Δ_21` are flat to `1e-15` (§2.3).
**`S_levels` is *exactly* flat** (`16.07510599340808` to 14 digits) — a special feature of
this particular triangular design (leg 2 feeds `Z` only contemporaneously, so `Ψ_h∝e_1e_1'`
for every `h≥1`, and the GFEVD ratio's numerator and denominator then share the *identical*
`ψ_h²` weighting at each horizon and cancel exactly — see §4.2). This is a further,
even-stronger confirmation for the "levels" convention, but honestly flagged as convention-
dependent: it does not, by itself, establish that the standard "returns" convention is flat.

### 2.5 Finite-sample Monte Carlo — the honest complication

Population-level flatness is proved above. Does the actual finite-`T` sampling distribution
of `β̂` behave the same way? `p12_genericity_check.py` simulates the full discrete triangular
system and runs Engle–Granger OLS directly (`simulate_eg_ols`, vectorized across
replications), across the same 6 shapes, at growing `Θ=κ_eff·T`:

| `Θ` | `T` | reps | spread of `Var(T(β̂−β₀))` across shapes | MC noise floor |
|---:|---:|---:|---:|---:|
| 100 | 1,000 | 8,000 | 18.2% | ~1.6% |
| 200 | 2,000 | 8,000 | 14.6% | ~1.6% |
| 400 | 4,000 | 8,000 | 9.5% | ~1.6% |
| 800 | 8,000 | 6,000 | 8.2% | ~1.8% |
| 3,200 | 32,000 | 3,000 | 8.1% | ~2.6% |

The spread shrinks substantially as `Θ` grows (`18%→8%`), consistent with convergence toward
the population-flat prediction of Theorem 1 — but it does not obviously go to zero: it
plateaus near `8%`, roughly `3–4×` the per-shape Monte Carlo noise floor, from `Θ=800` to
`Θ=3200`. A plausible, non-alarming explanation is an order-statistics range effect (a
max-min range over 6 draws is inflated relative to a per-shape standard error, compared to
the smaller, 3-shape check that showed `~4.3%` at `Θ=800` with the same qualitative shrink,
see `research/problem12_network_cointegration/results/p12_genericity_check_results.json`
key `theorem1_finite_sample_theta_sweep`) — but this attempt did **not** run enough
replications or high enough `Θ` to conclusively separate "converged to the noise floor" from
"a small, genuine, undegived finite-sample shape correction survives." **At problem 7's own
realistic operating spans (`Θ≈100–400`), the effect is unambiguously real (`7–11×` the MC
noise floor) and is not analytically derived here.** This is flagged, not hidden, exactly per
this project's house rule.

---

## 3. The minimal common-factor restriction — attempted, and refuted as a general claim

**Corrected after adversarial verification — read this section as a documented failure of a
specific proof attempt, not as an established result.** The original claim was:

> ~~**Theorem 2.** In a general 2-variable VAR(`k`)-in-differences with
> `Γ_j = c·ρ₀^{j-1}·M` (`M=vw'` a *fixed* rank-1 shape direction, `ρ₀` a *fixed* known decay
> rate, only the scalar "loading strength" `c` free), the precision-relevant
> `Ω_{11·2}=[Ψ(1)ΣΨ(1)']_{11·2}` and the DY total spillover index `S(H)` are both strictly
> monotone increasing functions of `c` alone, for any fixed `H≥1`, over the entire range of
> `c` for which the VAR is stable.**~~

This was the survey's own anticipated "minimal common-factor/proportional-dynamics
restriction," and the original argument for it ran: with a single shared direction `M` and a
fixed geometric shape, `Ψ_h ∝` (for `h≥1`) a single scalar sequence `λ_h(c)` times a fixed
matrix — `{Γ_j}`'s entire remaining freedom has collapsed to one number — so both `Ψ(1)=Σλ_h`
and the GFEVD energy `Σλ_h²` increase with `c`, and "no cancellation-vs-energy tension is
possible." **This last inferential step is the error.** `Ω_{11·2}` is not `Ψ(1)` or the GFEVD
energy directly — it is the *conditional* variance `Ω_11 − Ω_12²/Ω_22`, a nonlinear/rational
function of `Ω`'s entries, and `Ω_22` also grows with `c` in the general (both-legs-carry-`Γ`)
case. Partialling `Ω_22` out of `Ω_11` can make the conditional variance move
non-monotonically even while the raw variance and the spillover index both move
monotonically. The scalar collapse of `Ψ_h` is real; the inference from it to monotonicity of
`Ω_{11·2}` does not follow, and does not hold in general.

### 3.1 The original numerical check — real, but a single point, not a proof

`M=v w'`, `v=(1,0.3)`, `w=(0.6,1)`, `ρ₀=0.85`, `k=30` lags (long enough that the geometric
tail beyond it is negligible), `χ=0.2`, `H=10`. Stability holds for `c∈(0, 0.17)`; `c` swept
over `[0.02, 0.9×0.17]`, 24 points:

```
     c    Omega11  Omega11.2  spillover%
0.0200      1.2764     1.1204      3.9345
0.0605      2.6260     1.5879      4.8133
0.1010      8.1651     2.3858      7.0235
0.1530    226.1329     4.4444     12.3570
```
(4 of 24 rows shown; full table in the committed JSON.) Both `Omega11.2` and `spillover%` are
monotone increasing at **every** step of this 24-point grid, and Spearman
`ρ(Ω_{11·2}, S(H)) = 1.000000` there. **This computation is correct and independently
reproduced exactly by all three verifiers** — the error is not in this arithmetic, it is in
generalizing from one `(v,w,ρ₀,χ)` point (and, per §3.2 below, from only the positive-`c`
half of even that one point's own stable range) to a universal claim.

### 3.2 Three independent refutations, within the theorem's own stated hypotheses

- **An exact, closed-form counterexample** (verifier 1): `v=(0.4,1.0)`, `w=(1.0,-0.5)`,
  `ρ₀=0.7`, `χ=±0.25` — over the entire stable range of `c`, `Ω_{11·2}` is **strictly
  decreasing** (Spearman `ρ=-1.0000` exactly) while the spillover index is strictly
  **increasing** — the literal reverse of the original claim, not a borderline or noisy case.
  A 60-draw random sweep over `(v,w,ρ₀,χ)` within the same stated class found the originally-
  claimed direction in only 11/60 draws; 32/60 gave the reverse direction, 17/60 were
  non-monotone. Restricting to an "economically plausible" positive-loading sub-class
  (`v,w>0`, `χ∈[0,0.9)`) still failed 38% of the time.
- **The same `(v,w,ρ₀,χ)` as §3.1 itself, just a wider range of `c`** (verifier 2): the
  stable range for this attempt's own example extends to negative `c` (down to `c≈-2.07`),
  which the original `p12_common_factor_theorem2.py` never scanned (it only tried
  `c≥0.01`). In that unscanned region, `Ω_{11·2}` is non-monotone and Spearman
  `ρ(Ω_{11·2}, S) = -1.0000` — again the reverse of the claim, on the exact parameters this
  note itself chose.
- **A systematic sweep** (verifier 3): 193 trials within the stated hypothesis class found
  `Ω_{11·2}` fails to be monotone in `c` in 62.2% of valid draws, including a clean
  counterexample built from this attempt's own literal `ρ₀=0.85, k=30`.

**Conclusion:** the rank-1 common-factor restriction alone is not a sufficient condition for
centrality to carry provable information about hedge-ratio precision. Whether some *narrower*
restriction (e.g. an added sign or convexity condition on `v,w` relative to `c`) is sufficient
is not established either way — this attempt's positive claim is withdrawn, not replaced with
a corrected one, since no correct general characterization was found in the time available.

---

## 4. The bridge to problem 7, made exact (not by analogy)

### 4.1 The continuum limit reproduces `Δ_vu = χσσ_B/κ` exactly

`p12_problem7_bridge.py` Part A discretizes `κ=0.15, σ=1.0, σ_B=0.8, χ=0.5` (target
`Δ_vu=χσσ_B/κ=2.666667`) at `k=1` (`φ_1=1−κΔt`, `σ_1=σ√Δt`, `σ_2=σ_B√Δt`, the exact
Euler–Maruyama scaling) and evaluates this note's own `Δ_21=χσ_1σ_2(ψ(1)−1)` formula:

| `Δt` | `Δ_21` (discrete) | relative error vs. continuum target |
|---:|---:|---:|
| 1.0000 | 2.266667 | 1.500e-01 |
| 0.1000 | 2.626667 | 1.500e-02 |
| 0.0100 | 2.662667 | 1.500e-03 |
| 0.0010 | 2.666267 | 1.500e-04 |
| 0.0001 | 2.666627 | 1.500e-05 |

The relative error equals `κΔt` **exactly**, at every one of the 9 tested grid points
(`0.15/0.1000=1.5`, matching `κ=0.15` and `Δt=1` etc.) — a clean, checkable, non-asymptotic
identity (`Δ_vu(Δt)=χσσ_B/κ − χσσ_Bκ·Δt/κ`, i.e. `Δ_21(Δt)=Δ_vu(1−κΔt)`, verified directly by
the printed ratios), not just a numerically-converging limit. This is a genuine
**re-derivation** of problem 7's own continuous-time endogeneity term as the `k=1` corner of
this note's general discrete-time VECM formula — the two notes' machinery is now shown to be
literally the same theory at two different levels of generality, not merely thematically
related.

### 4.2 The `Γ=0` corner: what a spillover network looks like when there is no `Γ`

At `k=1` (`φ=(0.90)`, `κ_eff=0.10`, matching §2.4's grid), `p12_problem7_bridge.py` Part B:

| `H` | `S_levels` | `S_returns` |
|---:|---:|---:|
| 1 | 16.0751 | 30.2761 |
| 5 | 16.0751 | 30.1407 |
| 10 | 16.0751 | 30.0751 |
| 40 | 16.0751 | 30.0402 |
| 100 | 16.0751 | 30.0402 |

`S_levels` is exactly `H`-invariant (relative range `8.8×10⁻¹⁴%`, machine zero — the exact
degeneracy of §2.4 is confirmed at `k=1` too, unsurprising since it holds for any `k`). Even
the standard `S_returns` convention is nearly `H`-invariant here (`0.78%` relative range) —
much flatter than the `6.1%` genuine cross-**shape** variation at `k>1` found in §2.4. This is
consistent with `Γ=0` (`k=1`) being the simplest, most degenerate boundary case of the whole
family this note studies: with no extra lags at all, there is very little "shape" left for
even the returns-convention GFEVD to be sensitive to.

### 4.3 Why `g₁=10.7583` etc. cannot depend on `Γ`-shape, structurally

Problem 7's `g₁,g₂,…,g₅` are **universal Brownian-bridge constants** — `E[1/J]`,
`E[W̃(1)²/J]` etc. for `J=∫₀¹W̃²`, arising from the *finite-training-window
self-normalization* of the estimator (dividing by the realized, random `∫W̃²` rather than its
population mean) — a source of randomness that Theorem 1 shows is analytically **orthogonal**
to the short-run-dynamics dependence, which is confined entirely to the scalar `κ` (via the
`σ/(κσ_BT)` prefactor and the `κΔ`-dependent sampling factors `φ_s,φ_μ`, per problem 7's own
Props 1, 6). Since problem 7's own model already has `Γ≡0` (§1.4, `k=1`), this is the
sharpest possible instance of Theorem 1: **a real, proven, independently-adversarially-verified
theorem whose variance-channel constants are, by construction, blind to a network object that
does not even exist in that model.** Extending problem 7's model to `k>1` (as this note does)
would not change this: per Theorem 1, the `T→∞` theory would still depend on the extra lags
only through their contribution to `κ_eff`, so `g₁,…,g₅` — being pure functions of the
Brownian bridge, entering multiplicatively only via the `κ`-dependent prefactor — would be
completely unchanged. Only the finite-`T` correction of §2.5 could, in principle, pick up
shape information, and that is exactly the open item this note flags there.

---

## 5. Self-adversarial check: the strongest attempted counterexample

*Per the task's explicit instruction, this section actively tries to break Theorem 1's
headline "generically zero information" framing — a common-factor-restricted VECM class
where a **shared shock** drives both short-run and long-run dynamics, as suggested.*

Design (`p12_regime_counterexample.py`): fix a weak baseline adjustment `φ_1=0.30`; let a
single latent **regime** `r∈[0,1]` scale the *extra* lags, `φ_{2..5}(r) = r·γ₀·\text{shape}`
(`γ₀=0.60`, `shape=(0.50,0.30,0.15,0.05)`). As `r` rises, **both** objects move
mechanically together: `κ_eff(r)=1−φ_1−r·γ₀` falls (worse cointegrating precision, `Ω_11`
rises) **and** more short-run propagation exists to feed the spillover network. This is the
natural realization, in this note's own model, of "a shared shock drives both."

**Exact coupling** (`shape` fixed, only `r` varies): `Ω_11` spans `3.45→134.7` (a `~40×`
range) as `r:0→0.98`; `S_returns(H=10)` spans only `28.18%→28.33%`. **Spearman
`ρ(Ω_11,S)=0.876` (`p=9.5e-9`)** — a real, substantial, positive relationship: this is a
genuine case where spillover **does** carry information, exactly as the survey's own
alternative hypothesis anticipated.

**Degraded coupling** (independent shape noise `sd` added on top of the *same* `r`-driven
aggregate strength — i.e. the regime still pins the total extra-lag mass exactly, but not its
distribution across lags):

| shape-noise `sd` | Spearman `ρ(Ω_11, S)` | `p`-value |
|---:|---:|---:|
| 0.00 | +0.902 | 2.1e-15 |
| 0.02 | +0.918 | 7.0e-17 |
| 0.05 | +0.902 | 2.1e-15 |
| 0.10 | +0.712 | 2.6e-7 |
| **0.20** | **+0.109** | **0.50** |
| 0.40 | −0.184 | 0.26 |
| 0.80 | −0.481 | 0.0017 |

At `noise_sd=0.20` — a perturbation of about a **third** of the loading scale `γ₀`, i.e. a
modest, realistic amount of shape heterogeneity that a real "connectedness regime" would
plausibly carry — the correlation is statistically indistinguishable from zero. At larger
noise it turns significantly **negative**. **The positive result requires near-exact
common-factor coupling; it does not survive "correlated on average."** This is the honest
verdict of the adversarial test: the strongest attempted counterexample is real but fragile,
and Theorem 1's genericity reasserts itself quickly once any independent shape freedom is
reintroduced — a materially more nuanced finding than a clean yes/no, exactly as the task
anticipated might be necessary.

**A further honesty check on even the best case.** Even at `ρ=0.876–1.000` (exact coupling,
or §3.1's single checked common-factor example — not a general result, see §3), the
*magnitude* is unimpressive: §3.1's spillover index
moved `3.9%→12.4%` (a real range) as `Ω` moved `40×`-plus, but §5's exact-coupling spillover
index moved only `28.18%→28.33%` — under half a percentage point — while `Ω_11` moved `40×`.
A rank correlation of exactly `1` is a mathematical fact about ordering; it says nothing about
whether an estimated spillover index, with real sampling noise, could actually distinguish a
high-precision from a low-precision hedge ratio in practice. This note did not attempt to
quantify realistic GFEVD estimation noise (that would require its own asymptotic theory, per
Diebold & Yilmaz's own 2023 retrospective, arXiv:2211.04184, already flagged by this survey's
§2 as an open gap: *"no consistency/asymptotic-distribution theory exists once the VAR itself
is estimated"*) — so this magnitude caveat is reported qualitatively, not with a formal
signal-to-noise bound.

---

## 6. What is and is not established

- **Established, exact, machine-precision (population level):** Theorem 1 — `Ω,Δ_{21}` for
  the triangular model of §1.4 depend on `{φ_j}` only through `κ_eff` (equivalently `ψ(1)`);
  6 genuinely different shapes at fixed `κ_eff=0.10` give `Ω_11,Δ_21` identical to
  `~1e-15` relative (§2.3), independently cross-checked against a direct-autocovariance route
  (Part A) and a long-simulation estimator (Part B), while the standard-convention DY spillover
  index varies by `6.1%` across the same shapes (§2.4).
- **Established, exact:** the general linear-process fact `Ω=Ψ(1)ΣΨ(1)'` (textbook, Phillips
  & Solo 1992; Hamilton 1994) and the Johansen free-parameter-space fact
  `C=β_⊥(α_⊥'Γβ_⊥)^{-1}α_⊥'` with only the rank-1/non-degeneracy constraints (Johansen 1991,
  1995) — both cited from, not re-derived from, primary/standard sources, and used as the
  formal backing for why a genericity argument is the right first move at all.
- **Established, exact, and a genuine cross-derivation (not an analogy):** §4.1's continuum
  limit — this note's own general discrete-time `Δ_21` formula reduces to problem 7's own
  `χσσ_B/κ`, with the relative error equal to `κΔt` exactly (verified at 9 grid points,
  `Δt=1` to `10⁻⁴`).
- **Refuted as a general claim, corrected after adversarial verification:** the rank-1
  common-factor restriction (§3) does NOT in general make `Ω_{11·2}` and the DY spillover
  index co-monotone in the loading parameter `c` — true for the one `(v,w,ρ₀,χ)` point
  originally checked (Spearman `ρ=1.000000`, independently reproduced exactly), false for the
  majority of the same hypothesis class per three independent counterexample constructions
  (§3.2), including exact `Spearman ρ=-1.0000` reversals. No sufficient condition for the
  positive case is established by this attempt.
- **Established, numerically demonstrated, and the note's own honest self-check:** the
  regime-linked counterexample (§5) — real at exact coupling (`ρ≈0.88–0.90`), collapsing to
  insignificance under modest independent shape noise (`ρ≈0.11` at `sd=0.20`), turning
  significantly negative at larger noise. This is a genuine finding about *how much* structure
  a positive result needs, not a clean resolution either way.
- **Established, numerically demonstrated, honestly flagged as unresolved:** the finite-sample
  complication of §2.5 — the across-shape spread in `Var(T(β̂−β₀))` shrinks from `18%`
  (`Θ=100`) to `8%` (`Θ=3200`) but the residual at large `Θ` is not conclusively separated from
  Monte Carlo noise with the compute used here, and at realistic spans (`Θ≈100–400`) the effect
  is unambiguously real and **not derived analytically**.
- **Not established / explicitly out of scope of this attempt:**
  - **A genuine sufficient condition under which centrality DOES carry provable information
    about hedge-ratio precision — the survey's own explicitly-requested positive
    characterization.** §3's rank-1 common-factor restriction is refuted as sufficient; §5's
    regime-linked case shows a real relationship exists somewhere but is fragile to
    independent shape noise and was not reduced to a clean condition. What (if anything)
    distinguishes the `(v,w,ρ₀,χ)` combinations where §3.2's monotonicity holds from the
    majority where it does not was not characterized.
  - **Only the bivariate (`N=2`) case is treated.** The survey's own object (a genuine
    multi-asset spillover *network*, with `N>2` centrality measures like eigenvector
    centrality or PageRank-style scores, not just the scalar DY total-connectedness index)
    is not addressed — Theorem 1's mechanism (a linear DC-gain functional vs. a quadratic
    energy functional) plausibly generalizes to `N>2` and to other centrality measures built
    the same way (any sum-of-squares-of-`Ψ_h` object), but this was not worked through.
  - **Only the "returns" and "levels" GFEVD conventions are compared** (§1.2). A third,
    arguably more realistic convention — GFEVD computed from the true finite-order VECM's own
    companion-form **levels** VAR (which genuinely mixes `α` and `Γ` through the impulse
    responses, since the companion matrix is built from `I+αβ'+Γ_1` etc.) — is not treated at
    all. Under that convention `α` (hence `κ`) could leak into the spillover index through a
    different channel than the one this note studied (the dominant/persistent eigenvalue of
    the companion matrix), and the clean "Gamma vs. alpha·beta′" separation the survey's own
    framing rests on is murkier there. This is flagged as the single most important scope
    boundary of this attempt, not resolved.
  - **Only Engle–Granger single-equation OLS is treated in depth.** The note argues informally
    (§1.3, and by analogy to problem 7's own Conjecture 11 on FM-OLS/DOLS) that Johansen ML,
    FM-OLS and DOLS should show the *same* `Ψ(1)`-only dependence (their efficiency corrections
    remove the serial-correlation/endogeneity nuisance that would otherwise carry `Γ`-shape
    information, but the *mixing-variable* distribution in Johansen's mixed-normal limit still
    depends on `Γ` only through the same aggregate `C` matrix) — but this was not algebraically
    worked through or numerically checked for those estimators.
  - **The exact rate/order of the finite-sample shape correction (§2.5) is not derived.**
    Whether it is `O(Θ^{-1/2})`, `O(Θ^{-1})`, or something else, and whether it depends on
    `κΔ` (sampling frequency) the way problem 7's own `φ_s,φ_μ` factors do, is open.
  - **No real-data test.** Per this project's own standing practice (problems 3, 6), a
    genuinely open mathematical question is attempted as pure math/simulation first; an
    applied test against real multi-asset data (this repo already has the Dukascopy/Binance
    panels problem 7 used) is a natural next step but was not run here.
  - **This attempt has not yet been independently adversarially verified** (per this
    project's own two-step process, ROADMAP.md "Process per problem"). The self-adversarial
    check of §5 is this attempt's own best effort to break its own headline claim, not a
    substitute for a separate verification pass.

---

## 7. Reproduction

```
cd research/problem12_network_cointegration
python p12_formula_check.py            # Part A/B/C: closed forms vs. two independent routes
python p12_genericity_check.py         # Theorem 1: GFEVD-by-shape, finite-sample Theta sweep
python p12_common_factor_theorem2.py   # Theorem 2: rank-1 common-factor monotone map
python p12_regime_counterexample.py    # Sec 5: exact + degraded regime-linked counterexample
python p12_problem7_bridge.py          # Sec 4: continuum limit, Gamma=0 corner
python p12_verdict.py                  # assembles headline numbers into results/p12_verdict.json
```

All outputs land in `research/problem12_network_cointegration/results/*.json`, committed
alongside this note. No external network calls are made by any script; all VECM/VAR objects
are synthetic (no real market data used in this attempt — see §6).
