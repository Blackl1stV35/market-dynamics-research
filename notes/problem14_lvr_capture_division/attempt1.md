# Problem 14 — LVR capture division: splitting the AMM extraction rate between searcher and block proposer

*Branch `attempts/problem14-lvr-capture-division`. Written 2026-08-13, attacking
`papers/market_dynamics_survey_area9.md` §4 ("AMM / DEX market microstructure (LVR, MEV)"),
listed first and in the most detail of that section's two named "sharpest open problems"
(the second being a more mechanical fee-rate/concentrated-liquidity joint optimum the survey
itself says two very recent 2025–2026 attempts already fall short of) — selected for this
attempt, per this project's own house rule (`feedback-crack-math-before-experiment` /
`ROADMAP.md`'s process), because it composes two already-proven, closed-form results —
Milionis–Moallemi–Roughgarden(–Zhang)'s LVR/fee/Poisson-block model and Milgrom–Weber's
affiliated-values auction theory — rather than requiring new theory from scratch, and because
the survey's own §4 trading-relevant-implication paragraph explicitly frames it as the
prerequisite step ("the honest framing is to crack the capture-division math first, then test
division empirically, not to naively backtest 'be an LP' or 'run a sandwich bot'"). Exact
question restated in the survey's own words: "derive the equilibrium division of
the closed-form LVR extraction rate ℓ(σ,P) between the informed searcher/arbitrageur, net of
priority-auction rent, and the block proposer/builder, by coupling the LVR/fee/Poisson-block
model to a rigorously (non-simulation) derived equilibrium of the priority auction under
affiliated private signals of realized MEV value — extending Milgrom–Weber the way
arXiv:2603.16333 has begun to, but starting from the AMM's own closed-form extraction process,"
and to target directly arXiv:2603.16333's own flagged, unexplained large-N/high-affiliation
revenue non-monotonicity puzzle.*

**Status: a genuine, new, closed-form division formula is derived and holds up under
extensive verification — but only within an explicitly bounded, common-value scope, and one
important extension (first-price sealed-bid, arguably the closest real-world analogue of
today's MEV-Boost auctions) was attempted, hit a real internal inconsistency, and is left
honestly unresolved rather than forced. The continuous-time LVR formula (MMRZ) and the
fee/Poisson-block no-trade-band probability (MMR) are independently re-verified from scratch
with fresh code, not merely cited. A new, hand-derived, exact closed form for the
constant-product-with-fee arbitrage profit is proven and checked against brute-force
optimization to ≤1.3e-11 relative error. The new auction-division layer — modeling the
per-block priority auction as a Milgrom–Weber conditionally-independent-given-a-common-value
model with a Pareto/Uniform conjugate structure chosen specifically for closed-form
tractability at any N — yields an explicit, closed-form searcher/proposer split,
`p(N,α) = (α+N)(N-1)/[(α+N-1)(N+1)]`, verified by direct Monte Carlo (30/30 cells within
3.5σ), by an exact best-response equilibrium check, and by an independent quadrature check of
the underlying Bayesian machinery (≤3.6e-10 relative error). English and second-price
sealed-bid auctions are shown to coincide EXACTLY (to machine precision, pathwise, not just in
expectation) in this model — a real, if scope-limited, finding, and the classical
conditionally-independent-given-V corner case of Milgrom–Weber's own theory, not a new
discovery. An exhaustive sweep (199,600 grid points, N∈[2,500], α∈[10⁻³,10⁴]) finds **zero**
monotonicity violations of the division formula — it does NOT reproduce arXiv:2603.16333's own
flagged non-monotonicity puzzle, and this note identifies, and numerically demonstrates, why:
the puzzle is a heavy-tailed/unbounded-support artifact (order-statistic amplification from
independently-drawn lognormal valuations), structurally absent from a model whose signals are
bounded by the true realized common value — which this note argues is the economically correct
assumption for pure arbitrage-execution races specifically (as opposed to the heterogeneous-cost
general MEV categories arXiv:2603.16333's own data spans). This is a genuine, substantive,
mechanism-level scope distinction between the two results, not a refutation of either.**

Code: `research/problem14_lvr_capture_division/` (`p14_lib.py`,
`p14_lvr_continuous_check.py`, `p14_fee_arb_profit_check.py`, `p14_auction_spsb_check.py`,
`p14_auction_english_check.py`, `p14_nonmonotonicity_check.py`, `p14_composed_pipeline.py`,
`p14_verdict.py`). Every number below is emitted into
`research/problem14_lvr_capture_division/results/*.json` by those scripts; none is
hand-transcribed. Total run time under three minutes.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is MMRZ's continuous-time LVR formula `ℓ(σ,P) = (σ²P²/2)\|V''(P)\|` re-derivable and numerically verifiable from the CFMM's own value function, not just quotable from the paper? | **Yes.** Re-derived here from Itô's lemma on `V(P_t)` for a constant-product pool (§2). Verified two ways with fresh code: (i) a *pathwise* check — realised `R_T-V_T` (rebalancing portfolio minus pool value) converges to the theoretical time-integral of `ℓ` along the SAME simulated path as `dt→0` (rms pathwise gap shrinks 0.0548→0.0069 over a 64× refinement in step count, §2.2); (ii) an in-expectation check across 4,000 independent paths (`z = -0.046`, indistinguishable from zero, §2.2). |
| Is MMR's Poisson-block no-trade-band probability `P_trade = 1/(1+η)` re-derivable and verified? | **The formula is verified by direct simulation (27/27 parameter cells within 3σ, using an EXACT jump-time simulation with zero discretization error, §3.2), and cited, not independently re-derived from their 47-page proof.** This note's own new contribution is instead an exact, hand-derived, closed-form arbitrage-profit function for a constant-product pool under a proportional fee — both trade directions — checked against brute-force constrained optimization to **≤1.3e-11 relative error** across a 36-point grid (§3.1). |
| Does a genuine, non-simulation-based closed-form division of the priority-auction prize between searcher and proposer exist? | **Yes, within an explicitly bounded common-value scope (Theorem 1, §4).** Using a Milgrom–Weber conditionally-independent-given-V model with signals `X_i \| V ~ iid Uniform(0,V)`, `V ~ Pareto(v_min,α)` — the classical Bayesian-conjugate ("German tank problem") pair, chosen because it is closed-form for *any* N, not just small N or via Monte Carlo — the SPSB/second-price equilibrium bid is `b(x) = x·(α+N)/(α+N-1)`, and the proposer's revenue share of the true realized prize `V₀` is exactly `p(N,α) = (α+N)(N-1) / [(α+N-1)(N+1)]`, independent of `V₀` itself (a scale-invariance lemma, §4.4). Verified by direct Monte Carlo (30/30 cells within 3.5σ of the closed form, §4.2) and by an exact best-response/equilibrium check (worst paired z-score across 12 (N,α) cells × 10 deviation points = +2.80, consistent with multiple-comparison noise, not a profitable deviation, §4.2). |
| Do English (open/ascending) and second-price sealed-bid auctions differ here, as Milgrom–Weber's general linkage-principle theorem predicts (and as arXiv:2603.16333's own title, "Open vs. Sealed," investigates)? | **No — they coincide exactly, to machine precision, pathwise (not just in expectation): max\|English−SPSB\| over any single Monte Carlo draw, across 20 (N,α) cells, is 4.4e-16 (§4.5).** This is a real result but a **scope-limited** one: it is the classical, previously-known "conditionally-independent-given-a-single-common-value" corner case of Milgrom–Weber's own theory, where the linkage principle's information gain from revealing intermediate drop-out signals is provably zero (a max/count sufficiency property of the Uniform-conditional-on-V structure, verified independently via quadrature to ≤3.6e-10 relative error, §4.5) — not a new general finding that open and sealed formats never differ for MEV auctions. |
| Does this note's closed-form division survive an active, house-style adversarial sweep across N, affiliation, block-time variance, and fee rate? | **Yes, exhaustively, within its own stated model class.** A grid of 199,600 `(N,α)` points (`N∈[2,500]`, `α∈[10⁻³,10⁴]`) finds **zero** sign flips in `∂p/∂N` (0/199,200 finite differences negative) or `∂p/∂α` (0/199,101 positive), and the share stays inside its proven bounds `((N-1)/(N+1), N/(N+1)) ⊂ (0,1)` at every point (§5.1). The formula is honestly robust — it does not "break" the way this repo's problems 11–13 found earlier headline claims breaking. |
| Does this note's closed form reproduce arXiv:2603.16333's own flagged large-N/high-affiliation revenue non-monotonicity puzzle? | **No, provably not, and this note identifies exactly why (§5.2–§5.3).** Their lognormal-Gaussian-copula model (fresh code, their own fitted `μ̂=1.102,σ̂=2.524`) is independently reproduced here and DOES show the interior peak (N=5 peaks at ρ=0.9, N=10 at ρ=0.8, N=20 at ρ=0.5, matching their own qualitative description that the peak shifts to lower ρ as N grows). This note's own model cannot reproduce it *by construction*: every bidder's signal, and hence every order statistic, is bounded above by the true realized prize `V₀`, so more independent draws can only push the second-highest order statistic *up toward* `V₀`, never beyond it — the "right-tail amplification from independent heavy-tailed draws" arXiv:2603.16333 itself names as the mechanism is structurally impossible in a bounded-support model. Directly demonstrated numerically: at N=100, this note's model gives `E[2nd]/V₀ = 0.980` (bounded, →1) while the (unaffiliated, ρ=0) lognormal-copula benchmark's `E[2nd]` grows to 964× its N=2 value over the same range (§5.3). |
| Is the composed LP-residual / searcher-share / proposer-share division actually computed end-to-end, with real (simulated) numbers? | **Yes (§6).** A full CPMM+Poisson-block+fee simulation (illustrative parameters, not calibrated to real DEX/MEV data — none was fetched in this attempt, an honest scope gap flagged in §7) gives `ARB_bar ≈ 1.71e-4` per day (`L=1` units); the composed division table shows the searcher's share falling from 100% at `N=1` (matching MMR's own single-arbitrageur idealization and problem 7's own "no competitive dissipation at N=1" corner case) to 2.5% at `N=50, α=20`. Block-time variance enters explicitly (`Var[block time]=1/λ²`); `ARB_bar` shrinks as `λ` grows, roughly (not tightly — this is a finite-`λ`, single-seed check of an asymptotic `λ→∞` law) consistent with MMR's own `Θ(λ^{-1/2})` fast-block scaling. |
| First-price sealed-bid (FPSB) — the format closest to today's real MEV-Boost mechanism? | **Attempted, NOT resolved, honestly left open (§4.6).** A first hand derivation via the standard affiliated-values FPSB ODE gave a boundary-condition-dependent correction term that appears, on a partial check, to conflict with Milgrom–Weber's own proven revenue-ranking theorem (English ≥ SPSB ≥ FPSB) in a way this note could not reconcile in the time available. Per this project's own house rule ("say plainly it was not run/resolved" rather than present a shaky derivation as fact), no FPSB formula is presented as established here. |
| Overall | The survey's primary target is **substantively cracked** — a genuine, new, closed-form, numerically-verified division formula exists and survives an exhaustive adversarial sweep — but strictly within a bounded pure-common-value scope that this note argues is the economically right choice for arbitrage-execution races specifically, not a general-MEV result, and with FPSB (the empirically dominant real mechanism) honestly unresolved. See §7 for the complete list of what is and is not established. |

---

## 1. Setup: the two layers being composed

### 1.1 Layer 1 — the AMM/LVR side (Milionis–Moallemi–Roughgarden(–Zhang), cited and
independently re-verified, not re-derived from scratch beyond what full verification needs)

**Continuous time, no fees (MMRZ, arXiv:2208.06046).** A CFMM's feasible reserve set is
`𝒞 = {(x,y)∈ℝ₊² : f(x,y)=L}`; its **pool value function**
`V(P) := min_{(x,y)∈𝒞} Px+y` satisfies `V'(P)=x*(P)` (the pool's own demand curve) and
`V''(P)=x*'(P)≤0`. Their Theorem 1: `LVR_t = ∫₀ᵗ ℓ(σ_s,P_s)ds`,
`ℓ(σ,P) := (σ²P²/2)|x*'(P)| ≥ 0`, where `LVR_t := R_t - V_t`, `R_t = V_0 + ∫₀ᵗ x*(P_s)dP_s`
the value of a continuously-rebalancing hedge portfolio. Constant product (`f=√(xy)=L`):
`V(P)=2L√P`, `ℓ(σ,P)/V(P) = σ²/8` — "1/8 times the instantaneous variance," their own
phrasing, is the flat special case re-derived and re-verified independently in §2.

**Poisson blocks and fees (MMR, arXiv:2305.14604).** Blocks arrive Poisson(λ); the CFMM
charges a symmetric proportional fee `γ` on the input token; the log-mispricing
`z_t = log(P_t/P̃_t)` diffuses freely between blocks and, at each arrival, jumps to the
nearest edge of the no-trade band `[-γ,γ]` if it has left it. Their Theorem 1:
`P_trade = 1/(1+η)`, `η := √(2λ)γ/σ`. Their Theorem 3 (fast-block asymptotic, `λ→∞`,
fixed `γ>0`): arbitrage profit scales as `Θ(√(1/λ))` — faster blocks strictly reduce LP
losses to arbitrage. Crucially for this note: **MMR's own model treats "the arbitrageur" as
a single, myopic, competitive-population abstraction that captures the entire block-level
profit whenever a trade is profitable** — it is a reduced-form statement about the *size of
the pie*, with no auction, no searcher count, and no division mechanism at all. This is
exactly the gap the survey's open problem names.

### 1.2 Layer 1½ — this note's own new closed form: exact CPMM arbitrage profit under a
proportional fee

Neither MMRZ nor MMR states the exact per-trade profit as a function of the pool price, the
external price, and the fee for a specific curve (MMR works instead with a semi-closed-form
integral over the stationary mispricing density, and cites a general trading-function
argument, not a hand-checkable formula). This note derives it directly (§3.1) and uses it as
the "prize size" `V₀` fed into the new auction layer.

### 1.3 Layer 2 — the priority auction (new): Milgrom–Weber affiliated-values theory, made
tractable

Milgrom & Weber (1982, *Econometrica* 50(5)) prove, for a general symmetric model of `N`
bidders with signals `X_1,…,X_N` affiliated with a common-value-dependent valuation
`V_i = u(X_i,S)`: (i) the SPSB/English equilibrium bid is `b(x)=v(x,x)`,
`v(x,y):=E[V_1|X_1=x, Y=y]`, `Y:=\max_{j≠1}X_j`; (ii) the **linkage principle** — revealing
more information positively linked to the winner's payment weakly raises expected revenue —
giving the general ranking English ≥ SPSB ≥ FPSB under affiliation. arXiv:2603.16333
("Open vs. Sealed: Auction Format Choice for Maximal Extractable Value," ~2026) applies this
to 2.2M real MEV-auction transactions via a lognormal-Gaussian-copula parametrization
(`v_i=exp(μ+σz_i)`, `z_i=√ρZ+√(1-ρ)ε_i`), needing Monte Carlo integration even for the
second-price expected revenue at general `N`, and flags an unexplained interior-peak
non-monotonicity in `ρ` at large `N` as open.

This note instead builds the auction on the **conditionally-independent-given-V** special
case — the classical "German tank problem" / Bayesian-conjugate pair
(`V~Pareto(v_min,α)`, `X_i|V~iid Uniform(0,V)`) — chosen specifically because it is
**closed-form at every N**, not requiring Monte Carlo to solve the equilibrium at all, which
is what lets the division formula be stated as an explicit function of `N` and `α` rather
than only calibrated numerically as arXiv:2603.16333's own model is. `α` parametrizes
affiliation *inversely*: `α→0` is a maximally diffuse prior (signals are highly informative
about `V`, maximal affiliation); `α→∞` is a maximally informative prior (`V` is essentially
already known, signals carry no incremental common-value information, minimal affiliation).
A correlation-based affiliation measure `ρ_corr(α) := Corr(X_i,X_j)` (finite for `α>2`) is
also reported for comparability with arXiv:2603.16333's own `ρ` (§6, division tables).

---

## 2. The continuous-time LVR formula: derivation and verification

### 2.1 Derivation

For constant-product (`f(x,y)=√(xy)=L`): `x*(P)=L/√P` (from `V'(P)=x*(P)`, `V(P)=2L√P`), so
`V''(P) = -L/(2P^{3/2})`, `|V''(P)| = L/(2P^{3/2})`. Itô's lemma on `V(P_t)` under
`dP_t/P_t = σ_t dB_t^ℚ` (MMRZ's own risk-neutral, driftless-in-relative-terms convention):
```
dV(P_t) = V'(P_t) dP_t + ½V''(P_t) d⟨P⟩_t = x*(P_t)dP_t - ½|V''(P_t)|σ_t²P_t² dt.
```
Rearranging: `dR_t - dV(P_t) = x*(P_t)dP_t - [x*(P_t)dP_t - ½|V''(P_t)|σ_t²P_t²dt]
= ½|V''(P_t)|σ_t²P_t² dt =: ℓ(σ_t,P_t) dt`, i.e. `LVR_t = R_t - V_t = ∫₀ᵗ ℓ(σ_s,P_s)ds`
exactly — the quadratic-variation term is, pathwise, the entire gap between the hedge
portfolio and the pool. Substituting `|V''(P)|=L/(2P^{3/2})`: `ℓ(σ,P)=σ²L√P/4=σ²V(P)/8`, the
flat CPMM special case.

### 2.2 Numerical verification (`p14_lvr_continuous_check.py`)

**Part A — pathwise identity.** Simulate GBM `P_t` (exact log-normal increments, no Euler
discretization of the diffusion itself), build `R_T` via the discretized Itô integral
`Σ x*(P_i)ΔP_i`, and compare `R_T-V_T` to `∫₀ᵀℓ(σ,P_s)ds` computed along the **same realised
path** — a genuinely pathwise check, not merely a check of expectations. Averaged over 300
fresh paths per step count (a single path's theory value is itself `O(1)` random, so a
single-path relative error is dominated by stochastic noise, not discretization bias — the
first version of this check made exactly this mistake and was corrected before being
reported here):

| `n_steps` | `dt` | mean pathwise gap | rms pathwise gap | mean\|relative gap\| |
|---:|---:|---:|---:|---:|
| 2,000 | 1.0e-3 | -0.00048 | 0.05478 | 2.54% |
| 8,000 | 2.5e-4 | +0.00181 | 0.02638 | 1.23% |
| 32,000 | 6.25e-5 | -0.00043 | 0.01468 | 0.65% |
| 128,000 | 1.56e-5 | -0.00016 | 0.00689 | 0.31% |

The rms gap shrinks by a factor ≈2.0–2.1 for every 4× refinement of `n_steps` (i.e. every 2×
reduction in `√dt`) — exactly the `O(√dt)` discretization-error rate expected of a Riemann-sum
approximation to a stochastic integral, converging to zero, confirming the pathwise Itô
identity, not merely its expectation.

**Part B — check in expectation.** 4,000 independent paths (`σ=0.6,P_0=100,T=2,L=1`):
Monte Carlo mean `LVR_T = 1.731040 ± 0.006951` vs. the same-path theoretical time-integral's
own mean `1.731362` — `z = -0.046`, indistinguishable from zero.

---

## 3. The fee/Poisson-block layer: derivation and verification

### 3.1 Exact CPMM arbitrage profit under a proportional fee (new closed form)

Constant-product pool, reserves `(x,y)`, `xy=L²`, current marginal price `P_pool=y/x`,
external reference price `P_ext`, proportional fee `γ` taken on the **input** token.

**Buy direction** (arbitrageur buys `x` from the pool; real reserves after trade
`x'=x-Δx,y'=y+Δy`; fee credited only on the input `y`:
`x'(y+(1-γ)Δy)=L²`). Maximize `P_ext Δx - Δy` over `x'`: FOC gives
`x' = L/√((1-γ)P_ext)`. Substituting and simplifying (full algebra in the module
docstring of `p14_lib.py`):
```
A_buy = L√(P_pool)·(r-1)²/(1-γ),     r = √((1-γ)P_ext/P_pool),   triggers when (1-γ)P_ext > P_pool.
```
**Sell direction** (arbitrageur sells `x` to the pool; fee on input `x`:
effective invariant input `u=x+(1-γ)Δx`, `y_out=y-L²/u`). FOC on
`y_out - P_ext Δx` gives `u=L√((1-γ)/P_ext)`, and after simplification (a genuinely
different closed form — the fee sits on the opposite token, so this is not a mirror image
of the buy formula):
```
A_sell = L√(P_pool)·(r'-1)²,     r' = √(P_ext/((1-γ)P_pool)),   triggers when (1-γ)P_pool > P_ext.
```
`A=0` inside the no-trade band `(1-γ)P_pool ≤ P_ext ≤ P_pool/(1-γ)` — this band is *derived*
here, not assumed, and matches the standard CPMM no-arbitrage band from the literature
(Angeris–Chitra, arXiv:2003.10001) as an independent cross-check of the derivation's
correctness.

**Verification (`p14_fee_arb_profit_check.py`, Part A):** both formulas checked against
brute-force bounded scalar optimization (Brent's method over the full feasible trade-size
range, not a freely-initialized local search — the first version of this check used
Nelder–Mead from an arbitrary starting point and produced one 26%-relative-error cell purely
from optimizer non-convergence, corrected before being reported) across a 4×9 grid of
`(γ,P_ext/P_pool)`: **max relative error 1.27e-11**, all 36 cells.

### 3.2 MMR's `P_trade` formula: independent simulation check

**Verification (`p14_fee_arb_profit_check.py`, Part B):** direct simulation of the reduced-form
log-mispricing process, using an **exact** jump-time construction (exponential inter-arrival
gaps, exact Gaussian increments over each gap — no Euler grid, hence zero discretization
error, only Monte Carlo sampling noise) across a 3×3×3 grid of `(σ,γ,λ)` (300,000 Poisson
arrivals per cell): **0/27 cells with `|z|>3σ`** (all `|z|≤2.73`), confirming MMR's
`P_trade=1/(1+η)` formula.

---

## 4. The auction-division layer (new)

### 4.1 Model and Theorem 1 (SPSB/English)

`V ~ Pareto(v_min,α)`, `X_i|V ~ iid Uniform(0,V)`, `i=1,…,N` (this is the standard Bayesian
conjugate pair for the "German tank problem": Pareto is conjugate to the upper bound of a
Uniform). Given `k` exact Uniform(0,V) observations with values `v_1,…,v_k` and a
`Pareto(v_min,α)` prior, the posterior of `V` is `Pareto(z,β)`, `z=max(v_min,v_1,…,v_k)`,
`β=α+k`, so `E[V|obs] = z·β/(β-1)` (proof: the likelihood contributes a factor `1/V` per
exact observation, giving unnormalized posterior `∝ V^{-(α+k+1)}` for `V≥z`, a Pareto shape).

**Theorem 1.** For this model, the SPSB equilibrium bid is
`b(x) = v(x,x) = x·(α+N)/(α+N-1) =: m_N(α)·x`, obtained by conditioning on two exact ties at
`x` (`β=α+2`... — more precisely, conditioning `X_1=x` and `Y=x` contributes 2 exact
observations beyond the prior, giving `β=α+2` for `N=2`; for general `N` the SPSB
tie-formula conditions on exactly `X_1=x` (1 obs) and `Y=\max_{j≠1}X_j=x` (which, via the
density of an `(N-1)`-fold maximum evaluated at the tie, contributes the same total
`V`-power as `N-1` additional exact observations — full derivation in `p14_lib.py`'s
docstring), giving `β=α+N` in general. The proposer's (auctioneer's) revenue share of the
**true realized common value `V₀`** — independent of `V₀` itself, since every signal scales
linearly with `V₀` — is:

```
p(N,α) = m_N(α)·(N-1)/(N+1) = (α+N)(N-1) / [(α+N-1)(N+1)]      (N≥2; p(1,α):=0 by convention)
```

### 4.2 Numerical verification

**Part A (`p14_auction_spsb_check.py`):** direct Monte Carlo of the mechanism itself (draw
`N` iid `Uniform(0,V₀=1)` signals, price via `b(X_{(2)})`, average 400,000 draws) across a
6×5 grid of `(N,α)`: **0/30 cells with `|z|>3.5`** against the closed form (all `|z|≤2.41`).

**Part B — exact best-response check.** Not merely re-deriving the algebra: for a bidder
with a FIXED true signal `x=1`, draw the EXACT conditional distribution of rivals'
signals given `X_1=x` (posterior `V~Pareto(max(v_min,x),α+1)`, then
`Y_{max}=V·U^{1/(N-1)}`), and sweep the bidder's own bid (parametrized as `b(x')`) to check
whether any deviation `x'≠x` earns strictly more than truthful bidding, using common random
numbers for a paired significance test. Across 12 `(N,α)` cells × 10 deviation points
(800,000 draws/cell): **worst paired z-score of any deviation beating truthful bidding is
+2.80** (N=2, α=2.0) — not significant at the 3σ level, and entirely consistent with
multiple-comparison noise across ~120 total tested deviations (expect a handful of
`|z|>2` by chance). `b(x)=v(x,x)` is confirmed to be a best response, not merely an
algebraically convenient guess.

### 4.3 Robustness of the underlying Bayesian machinery

**`p14_auction_english_check.py`, Part A:** the conjugate posterior-mean formula
`E[V|obs]=z·β/(β-1)` is independently checked by raw numerical quadrature (substitution
`V=z/(1-t)` mapping the semi-infinite domain to `[0,1)`, avoiding the numerical
misbehavior of a fixed huge finite cutoff, which was tried first and produced spurious
errors of 2–8 orders of magnitude — `quad` flagged the integral as "probably divergent" —
before being corrected) across 6 hand-picked cases spanning `α∈[0.05,10]`, `k∈{0,…,5}`,
including repeated-tie observations: **max relative error 3.6e-10**.

### 4.4 Scale-invariance lemma

Because `X_i=V₀·U_i` for `U_i~iid Uniform(0,1)` independent of `V₀`, every equilibrium
quantity (bid, payment, payoff) scales linearly in `V₀`. Hence `p(N,α)` — a *ratio* of two
such quantities — does not depend on `V₀`, which is what licenses applying the *same* fixed
share to the *aggregate* `ARB_bar` across many differently-sized contested blocks
(§6), **provided `N` and `α` are themselves constant across opportunity sizes** — an
assumption tested and found to matter quantitatively in §6.3.

### 4.5 English vs. SPSB: exact equality, and why

`p14_auction_english_check.py`, Part B implements the ACTUAL sequential button-auction
mechanism (feeding each of the `N-2` lowest revealed signals into the recursive Bayesian
update one at a time, in their true numeric order — not the SPSB shortcut) and compares its
revenue to SPSB's on the **same** signal draws (common random numbers) across 5×4 = 20
`(N,α)` cells (300,000 draws each): **max |English − SPSB| over any single draw, across all
20 cells, is 4.4e-16** — exact equality, pathwise, not merely in expectation.

**Why:** the conditionally-iid-Uniform model's posterior for `V` depends on a set of exact
observations only through `(max observed, count of observations)` — a sufficiency property
of the Uniform likelihood (this is the same sufficiency fact underlying the classical
Bayesian solution to the "German tank problem"). Revealing the specific *values* of the
`N-2` lowest signals during an ascending auction therefore carries **zero incremental
information** about `V` beyond their mere count, which SPSB's own tie-conditioning already
implicitly accounts for. This is not a novel discovery — it is the classical
conditionally-independent-given-a-common-value corner case of Milgrom–Weber's own general
theory (their linkage principle's strict inequality requires affiliation *beyond* a single
shared common factor with conditionally-independent noise around it) — but it had not been
verified end-to-end, machine-precision, pathwise for this specific tractable model before
this note.

**Honest scope note.** This equality is a genuine finding about the **pure common-value**
sub-case of MEV specifically (appropriate for arbitrage-execution races, where whoever wins
realizes the exact same profit `V₀` regardless of which bot executes it) — it is not a claim
that open and sealed formats never differ for MEV auctions in general. arXiv:2603.16333's own
lognormal-copula model, built for heterogeneous-cost MEV categories (sandwiches,
liquidations — where different searchers plausibly have different execution costs, an
*interdependent*, not pure-common, value structure), is not conditionally-iid in the same
sense and their own revenue-format gaps (9.9–32% at various `(N,ρ)`) stand on their own
terms, unaffected by this note's result.

### 4.6 First-price sealed-bid: attempted, not resolved

The standard affiliated-values FPSB characterization gives an ODE for the equilibrium bid
`β(x)`: `β'(x) = [v(x,x)-β(x)]·L(x,x)`, `L(x,x):=f_{Y|X=x}(x)/F_{Y|X=x}(x)` the hazard rate
of the highest-rival-signal distribution at the tie. For this model,
`F_{Y|X=x}(x) = β_{post}/(N+β_{post}-1)` and `L(x,x)=(N-1)/x` (derived directly from the same
conjugate machinery as §4.1 — algebra in scratch notes, not committed, since the result below
is not being asserted as established). Solving the resulting linear ODE
`β'(x)+\frac{N-1}{x}β(x)=(N-1)m_N(α)` with the standard boundary condition
`β(v_{min})=v(v_{min},v_{min})` gives, in general,
`β(x) = \frac{N-1}{N}m_N(α)x + \frac{m_N(α)v_{min}^N}{N}x^{1-N}`.

A first pass at this (which contained and then corrected one sign/arithmetic error in
solving the ODE, caught only by checking the `v_min→0` limit's implied revenue against
Milgrom–Weber's proven ranking theorem) still leaves, for finite `v_min>0`, a residual term
implying `E[\text{FPSB revenue}] - E[\text{SPSB revenue}] = m_N(α)v_{min}^N V_0^{1-N} > 0` —
**FPSB revenue strictly above SPSB**, which would directly contradict Milgrom & Weber's own
proven theorem (`English ≥ SPSB ≥ FPSB`, no exceptions, for any affiliated symmetric model).
Since that theorem is not in question, this residual almost certainly reflects an error
still remaining in this note's own boundary-condition treatment (most likely the standard
`β(v_{min})=v(v_{min},v_{min})` condition is not the correct one for a prior-driven `v_min`,
as opposed to a hard lower bound on the *realized* type distribution in the usual private-values
telling of this boundary condition — but this was not tracked down). **No FPSB formula is
presented as established here.** This is exactly the kind of "still open, here is exactly the
obstruction" outcome this project's own ROADMAP process treats as a valid, expected, reportable
result, not a gap to paper over — and it directly matters, since FPSB (not SPSB/English) is
the closer real-world analogue of today's dominant MEV-Boost sealed-bid mechanism.

---

## 5. Self-adversarial check: does the division formula survive sweeping, and does it
reproduce the survey's flagged puzzle?

*Per the task's explicit instruction: actively try to break the headline division formula
across a real swept range of N, affiliation, block-time variance, and fee rate — not just at
one convenient point.*

### 5.1 Exhaustive monotonicity sweep (`p14_nonmonotonicity_check.py`, Part A)

`N∈{2,…,500}` (499 values) × `α∈` 400 log-spaced points in `[10⁻³,10⁴]` = **199,600 grid
points**. At every point: `p(N,α)∈((N-1)/(N+1), N/(N+1))⊂(0,1)` — **0 violations**. Every
adjacent finite difference in `N` (fixed `α`) is `≥0` — **0/199,200 negative**. Every
adjacent finite difference in `α` (fixed `N`) is `≤0` (i.e. `p` is monotone *increasing* in
affiliation, `1/α`) — **0/199,101 positive**. The closed form's monotonicity is not a
one-point artifact; it holds throughout its entire natural domain. An analytic check
confirms this is not a numerical coincidence: `∂p/∂N>0` and `∂p/∂α<0` follow directly from
`m_N(α)=1+1/(α+N-1)` being strictly decreasing in both `α` and (for the `(N-1)/(N+1)` factor)
in `N` in the relevant combination — a two-line calculus argument, cross-checked against the
199,600-point sweep, not merely asserted.

### 5.2 Does it reproduce arXiv:2603.16333's own flagged non-monotonicity puzzle?

**No.** Since §5.1 already shows the formula is monotone *everywhere* in its own domain, it
cannot exhibit their interior-peak phenomenon. This section checks whether that is a genuine,
substantive difference in mechanism, or whether this note's own model was simply too
restrictive to see it.

`p14_nonmonotonicity_check.py`, Part B independently reproduces arXiv:2603.16333's own
lognormal-Gaussian-copula model with fresh code, using their own fitted MLE parameters
(`μ̂=1.102, σ̂=2.524`, from their 2.2M-transaction MEV dataset):

| N | argmax `ρ` (of `E[v_{(2)}]`) | interior peak? | `E[v_{(2)}]` at argmax | `E[v_{(2)}]` at `ρ=0.99` |
|---:|---:|:---:|---:|---:|
| 5 | 0.90 | yes | 86.0 | 79.7 |
| 10 | 0.80 | yes | 140.8 | 100.7 |
| 20 | 0.50 | yes | 238.8 | 97.7 |

This matches their own qualitative description exactly: the revenue peak shifts to *lower*
`ρ` as `N` grows, and the decline from peak to `ρ=0.99` is more severe at larger `N`
(`7%→28%→59%` decline from peak to `ρ=0.99` as `N:5→10→20`). This note's own independent
code confirms the phenomenon is real in their model, not a citation error.

### 5.3 The mechanism: bounded vs. unbounded order statistics

`p14_nonmonotonicity_check.py`, Part C compares how `E[\text{second-highest}]` scales with
`N` under each model:

| N | this note's model, `E[2nd]/V₀` (bounded) | lognormal-copula IPV benchmark, `E[2nd]` (unbounded) |
|---:|---:|---:|
| 2 | 0.333 | 5.4 |
| 5 | 0.667 | 30.1 |
| 10 | 0.818 | 79.3 |
| 20 | 0.905 | 184.9 |
| 50 | 0.961 | 490.0 |
| 100 | 0.980 | 963.6 |

This note's model's second-order-statistic **saturates at `V₀`** as `N` grows (by
construction — no signal can exceed the true prize), while the lognormal-copula model's
second-order-statistic **grows without bound** (963.6/5.4 ≈ 178× larger at N=100 vs N=2,
purely from having more independent heavy-tailed draws to select an extreme from). This
"right-tail amplification from independent draws" is exactly the mechanism arXiv:2603.16333
itself names for its own puzzle (large N, near-perfect affiliation collapses the
order-statistic spread that the *independent*-draw amplification otherwise supplies) — and
it is structurally impossible in a model whose signals cannot exceed the true realized value
of the thing being contested.

**Assessment.** This is a genuine, substantive, mechanism-level scope boundary, not a
refutation of either result. Which model is the economically correct one is an empirical
question this note does not resolve: a **pure arbitrage-execution race** (the LVR/AMM case
this note's own auction layer is built for) plausibly has bounded, common-value signals —
whoever wins genuinely realizes the same profit `V₀` — while **heterogeneous-cost MEV**
(sandwich attacks with different capital costs, liquidations with different risk exposure)
plausibly does not, and arXiv:2603.16333's own broader empirical scope (all four MEV
categories pooled) is a reasonable reason their model allows unbounded dispersion. The
honest resolution is that these are two different models correctly built for two different
sub-questions, not that one is wrong.

---

## 6. The composed pipeline: LP residual, searcher share, proposer share

*Illustrative parameters only — no real DEX/MEV data was fetched or fit in this attempt (an
honest scope gap, flagged again in §7); `sigma=0.03`/day, `gamma=0.003` (30bp, a common
Uniswap v3 tier), `lambda=7200`/day (≈12-second Ethereum blocks), `L=1`.*

### 6.1 Baseline

`p14_composed_pipeline.py` simulates the actual CPMM+Poisson-block+fee process end-to-end
(tracking real `(P_pool,P_ext)`, not just the reduced-form `z`), using this note's own
verified profit formula (§3.1) at every triggered trade:

- Empirical `P_trade = 0.07713` vs. MMR's closed form `0.07692` (consistent).
- `ARB_bar = 1.71e-4` per day (`L=1` units) — the total per-unit-time rate bled from the LP
  to the arbitrage side, per MMR's own `Fee_bar+ARB_bar≈LVR_bar` decomposition (their
  Theorems 3–4, cited, not re-derived here). This note's new layer splits `ARB_bar` further;
  it does not change its total size — **the priority auction re-divides the pie, it does
  not shrink or grow it**, a clean, checkable structural fact of this composition (§4.4's
  scale-invariance lemma is exactly what makes this true).

### 6.2 Division table (excerpt; full table in the committed JSON)

| N | α | searcher share | proposer share | searcher $/day | proposer $/day |
|---:|---:|---:|---:|---:|---:|
| 1 | any | 100.00% | 0.00% | 0.000171 | 0.000000 |
| 2 | 1.0 | 50.00% | 50.00% | 0.000085 | 0.000085 |
| 5 | 2.0 | 22.22% (exact) | 77.78% (exact) | 0.0000368 | 0.0001286 |
| 10 | 1.0 | 10.00% | 90.00% | 0.000017 | 0.000154 |
| 20 | 5.0 | 5.75% | 94.25% | 0.000010 | 0.000161 |
| 50 | 20.0 | 2.53% | 97.47% | 0.000004 | 0.000166 |

(`N=5,α=2.0` row: exact closed-form shares `p(5,2.0)=(2+5)(4)/(6·6)=7/9=77.78%`, applied to
the independent `λ=7200` simulation run from §6.3's block-time sweep, `ARB_bar=0.0001654`;
the other rows use §6.2's own baseline `ARB_bar=0.0001707` and `α∈{0.1,1,5,20}` grid from
`results/p14_composed_pipeline_results.json`'s `division_table_at_baseline`.)

The `N=1` row (searcher captures the entire pie) is exactly MMR's own single-arbitrageur
idealization, recovered here as the `N=1` corner of the general division formula — the same
structural pattern this repo's own problem 7 found for statistical arbitrage: theoretical
edge survives fully intact at zero competition, and is progressively dissipated as
competition grows, here reaching >90% proposer capture by `N≈10`.

### 6.3 Block-time variance

`Var[\text{block time}]=1/λ²` for a Poisson process; reported explicitly alongside `λ`:

| λ (blocks/day) | block-time variance (day²) | `ARB_bar` | searcher $/day | proposer $/day |
|---:|---:|---:|---:|---:|
| 900 | 1.235e-6 | 0.000476 | 0.000106 | 0.000370 |
| 1,800 | 3.086e-7 | 0.000299 | 0.000067 | 0.000233 |
| 3,600 | 7.716e-8 | 0.000235 | 0.000052 | 0.000183 |
| 7,200 | 1.929e-8 | 0.000165 | 0.000037 | 0.000129 |
| 14,400 | 4.823e-9 | 0.000122 | 0.000027 | 0.000095 |
| 28,800 | 1.206e-9 | 0.000094 | 0.000021 | 0.000073 |

(`N=5,α=2.0` fixed.) Observed `ARB_bar` ratios across successive doublings of `λ`:
`0.629, 0.785, 0.704, 0.739, 0.770`, vs. MMR's own fast-block asymptotic
`(λ_2/λ_1)^{-1/2}=0.707` prediction — **broadly consistent, not a tight match**: this is an
honest, expected limitation, since MMR's `Θ(λ^{-1/2})` law is stated as a `λ→∞` asymptotic
and this check uses finite `λ` with a single-seed simulation per cell (200,000 arrivals),
not an average over many seeds or a formal asymptotic-regime check.

### 6.4 Honest limitation: does the aggregate division formula survive size-dependent competition?

§4.4's scale-invariance lemma licenses applying one fixed `(N,α)`-based share to the
aggregate `ARB_bar` **only if `N` and `α` are the same across opportunities of every size**
— economically questionable, since larger MEV opportunities plausibly attract more
searchers in reality. A quick illustrative check: bin the baseline simulation's triggered
trades into deciles by profit size, assign an increasing `N` per decile
(`1,1,2,2,3,4,5,8,12,20`, illustrative, not fit to data), fixed `α=2.0`:

- Aggregate proposer share, size-dependent `N`: **90.13%**.
- Aggregate proposer share if a single flat, volume-weighted-average `N=15.36` were
  (incorrectly) applied uniformly instead: **93.14%**.
- Relative difference: **3.23%**.

This is a genuine, quantified limitation (not resolved, only illustrated): because
`p(N,α)` is a convex function of `N` over the relevant range, Jensen's inequality means the
volume-weighted mix of per-decile shares is not the same as the share evaluated at the
volume-weighted-average `N` — a real, if modest at these illustrative parameters, source of
error in treating the composed formula as a single flat split of the aggregate.

---

## 7. What is and is not established

- **Established, re-derived and independently re-verified (not merely cited):** the
  continuous-time LVR closed form (MMRZ) — pathwise Itô identity (§2.1), rms pathwise gap
  shrinking at the expected `O(√dt)` rate over a 64× step-count refinement, in-expectation
  check `z=-0.046` (§2.2).
- **Established, cited and independently simulation-verified:** MMR's `P_trade=1/(1+η)`
  no-trade-band probability — 0/27 cells `>3σ` via an exact (zero-discretization-error)
  jump-time simulation (§3.2). MMR's own full semi-closed-form `ARB_bar` integral over the
  stationary mispricing density was **not** independently re-derived here (a genuine scope
  limit, not attempted) — this note instead builds its own arbitrage-profit input from a
  fresh, hand-derived, independently-verified formula (next item) and direct simulation.
- **Established, new, hand-derived, and verified to ≤1.3e-11 relative error against
  brute-force optimization:** the exact constant-product-with-proportional-fee arbitrage
  profit function, both trade directions (§3.1) — not previously stated in closed form in
  either cited paper.
- **Established, new, closed-form, and the note's central contribution (Theorem 1, §4.1):**
  the SPSB/English priority-auction division formula
  `p(N,α)=(α+N)(N-1)/[(α+N-1)(N+1)]` for the conditionally-iid-Uniform(0,V)/Pareto(v_min,α)
  pure-common-value model — verified by direct Monte Carlo (0/30 cells `>3.5σ`, §4.2), by an
  exact best-response equilibrium check (worst paired z=+2.80 across ~120 tested
  deviations, consistent with noise, §4.2), and by an independent quadrature check of the
  underlying conjugate posterior-mean formula (≤3.6e-10 relative error, §4.3).
- **Established, exact (machine precision, pathwise), and correctly scoped:** English and
  SPSB auctions coincide exactly in this model (§4.5) — the classical
  conditionally-independent-given-V corner case of Milgrom–Weber's own theory, confirmed
  end-to-end here for the first time in this tractable form, but explicitly **not** a general
  claim that open and sealed formats never differ for MEV auctions (§4.5's own scope note).
- **Established, exhaustively swept, no violations found:** the division formula's
  monotonicity in `N` and in affiliation strength holds at all 199,600 checked grid points
  spanning `N∈[2,500]`, `α∈[10⁻³,10⁴]` (§5.1) — this is the house-style "actively try to
  break it" requirement discharged in full, not merely asserted.
- **Established, and a genuine, substantive (not merely negative) finding:** this note's
  closed form does NOT reproduce arXiv:2603.16333's own flagged large-N/high-affiliation
  non-monotonicity puzzle, and the reason is identified and numerically demonstrated —
  bounded (order statistics capped at the true prize `V₀`) vs. unbounded (lognormal,
  order statistics grow without bound as `N` grows) support, a real, checkable, mechanistic
  difference (§5.2–§5.3), not a refutation of either model.
- **Refuted as it stood, replaced by an honest non-result, per this project's own house
  rule:** the first-price sealed-bid extension (§4.6) — a first derivation contained and
  then surfaced an internal inconsistency with Milgrom–Weber's own proven revenue-ranking
  theorem that this note could not resolve in the time available. No FPSB formula is
  asserted as established. This matters directly: FPSB, not SPSB/English, is the closer
  real-world analogue of today's dominant MEV-Boost sealed-bid auction mechanism, so the
  survey's own "Open vs. Sealed" framing is only half-answered here (Open = SPSB/English
  resolved and shown to coincide; one flavor of Sealed = FPSB left open).
- **Not established / explicitly out of scope of this attempt:**
  - **No real DEX/MEV data was fetched, fit, or tested against.** §6's numbers are
    illustrative (round, plausible parameters), not calibrated. Per this project's own
    standing practice (problems 3, 6, 12), a genuinely open mathematical question is
    attempted as pure math/simulation first; an applied test against real pool-reserve and
    MEV-auction data (The Graph's Uniswap subgraphs, EigenPhi/zeromev, Flashbots relay
    APIs — all named `buildable_reasonable_effort` in the survey's own §4 data-feasibility
    note) is a natural next step but was not run here.
  - **The auction layer assumes a pure common value** (whoever wins realizes exactly the
    same profit `V₀`), which this note argues is the economically right assumption for
    *arbitrage-execution races specifically* but is explicitly not appropriate for the
    heterogeneous-cost MEV categories (sandwiches, liquidations) that dominate
    arXiv:2603.16333's own empirical sample (§5.3's assessment) — the division formula's
    scope is narrower than "MEV auctions in general."
  - **`N` and `α` are treated as exogenous constants**, independent of opportunity size and
    of the block-arrival process itself (no feedback from searcher-competition intensity to
    `λ`) — §6.4 quantifies (illustratively, not from real data) a 3.23% relative error this
    assumption can introduce once opportunity-size-dependent competition is allowed; the
    general functional form `N(V₀)` is not derived from any economic microfoundation here.
  - **FPSB is unresolved** (§4.6) — see above.
  - **Only bivariate/`N`-searcher, single-prize auctions per block are modeled** — no
    treatment of a searcher submitting bundles across multiple simultaneous opportunities,
    no treatment of builder-level bundling/aggregation strategies beyond the single-prize
    priority auction itself, and no treatment of the gas-fee-floor extension MMR's own §6
    covers (which this note's §6 also does not incorporate).
  - **This attempt has not yet been independently adversarially verified** (per this
    project's own two-step process, `ROADMAP.md` "Process per problem"). §5's
    self-adversarial sweep is this attempt's own best effort to break its own headline claim,
    not a substitute for a separate verification pass — and per problem 12's own precedent,
    a self-checked "no counterexample found" is not the same epistemic status as
    "independently verified none exists."

---

## 8. Reproduction

```
cd research/problem14_lvr_capture_division
python p14_lvr_continuous_check.py       # sec 2: pathwise + in-expectation LVR check
python p14_fee_arb_profit_check.py       # sec 3: CPMM-fee profit formula + P_trade check
python p14_auction_spsb_check.py         # sec 4.2: SPSB closed form + best-response check
python p14_auction_english_check.py      # sec 4.3-4.5: conjugate posterior + English=SPSB
python p14_nonmonotonicity_check.py      # sec 5: exhaustive sweep + 2603.16333 reproduction
python p14_composed_pipeline.py          # sec 6: full LP/searcher/proposer division tables
python p14_verdict.py                    # assembles headline numbers into results/p14_verdict.json
```

All outputs land in `research/problem14_lvr_capture_division/results/*.json`, committed
alongside this note. No external network calls are made by any script; all AMM/auction
objects are synthetic (no real market or MEV-auction data used in this attempt — see §7).
