# Survey: Statistical Arbitrage Theory

**Date:** 2026-08-06
**Status:** first-pass literature survey of a new area for this repo (survey area #6), with two small
independent numerical verifications run in the course of writing.
**Scope note:** distinct from this repo's earlier surveys (microstructure/price formation, rough
volatility, efficiency/predictability, multi-agent statistical mechanics, optimal execution/impact).
Overlap is cited where it is real — §1.1.6 (execution of a stat-arb position) touches the execution
survey, §2.4 touches the efficiency survey — but the core content here is new ground.

**Verification discipline** (as in this repo's other surveys): claims are labelled
**PROVEN** (theorem, mathematician's standard), **EMPIRICAL** (robustly replicated),
**HEURISTIC** (analogy, conjecture, or simulation-only), and **VERIFIED-HERE** (recomputed
independently while writing this survey; scripts noted). Every non-obvious citation below was
fetched and read, not paraphrased from memory or from search snippets; where a source could only be
reached through a secondary restatement, that is stated explicitly.

---

## 0. Citation audit (do this first, per repo discipline)

The commissioning brief for this survey named **"Jarrow–Kchia–Protter"** as a source of *formal
no-statistical-arbitrage limit theorems*. **This attribution is wrong and should not be propagated.**
Jarrow, Kchia & Protter (2011), *SIAM Journal on Financial Mathematics* **2**, 839–865, is titled
*"How to Detect an Asset Bubble"*; it is about detecting strict-local-martingale behaviour in price
processes, not about statistical arbitrage. Verified by independent search of the SIAM record and
multiple citing sources; no Jarrow–Kchia–Protter statistical-arbitrage paper exists.

The correct lineage for formal statistical-arbitrage theory is:

- **Bondarenko (2003)**, *Review of Financial Studies* **16**(3), 875–919 — the conditional
  ("statistical arbitrage opportunity", SAO) definition and its pricing-kernel characterisation.
- **Hogan, Jarrow, Teo & Warachka (2004)**, *Journal of Financial Economics* **73**(3), 525–565 —
  the *asymptotic* definition (HJTW), and the econometric test.
- **Jarrow, Teo, Tse & Warachka (2012)**, *Journal of Financial Markets* **15**(1), 47–80 — improved
  (Min-*t*) test plus a modified fourth axiom.
- **Rein, Rüschendorf & Schmidt (2021)**, *Mathematical Finance* **31**(2), 563–594 — the current
  state of the art: generalisation to statistical 𝒢-arbitrage, and (importantly) a demonstration
  that Bondarenko's characterisation is *not* an equivalence in general.
- The *large-market* asymptotic-arbitrage line (Kabanov–Kramkov, Klein, Rokhlin,
  Cuchiero–Klein–Teichmann), which is a genuinely different notion — see §1.3.3 and the warning in
  §3.1 against conflating the two.

Two further attribution corrections that matter downstream:

- **"Bondarenko's Proposition 1 characterises no-statistical-arbitrage."** True only under an extra
  hypothesis. Rein–Rüschendorf–Schmidt (2021) prove the "⇐" direction unconditionally
  (their Prop. 3.1) and the equivalence when the market is complete (their Prop. 4.3), and then
  construct an explicit incomplete (trinomial) counterexample to the general converse. See §1.3.1.
- **HJTW's fourth axiom.** Several secondary sources state it as
  `lim Var[Δv(n) | Δv(n) < 0] = 0`. That is *not* HJTW; it is the *modified* axiom introduced by
  Jarrow–Teo–Tse–Warachka (2012, Def. 2) to avoid penalising upside deviations. HJTW's own axiom is
  `lim_n Var_P[v(n)]/n = 0`. Both verified verbatim against JTTW (2012), §2–§3.

---

## 1. What is actually PROVEN

### 1.1 Cointegration / mean-reversion optimal control — the solved core

This is the most complete part of the field. The following are genuine theorems.

#### 1.1.1 The ergodic double-threshold problem (Bertram)

Model the tradeable spread as an OU process
`dX_s = κ(μ − X_s) ds + σ dW_s`, with round-trip proportional cost `c̃`. Standardise via
`Y_t = √(2κ/σ²)(X_s − μ)`, `t = κs`, giving `dY = −Y dt + √2 dB_t` (unit stationary variance) and a
standardised cost `c = √(2κ/σ²) c̃`. For the symmetric double-threshold policy (enter at `+a`,
exit at `−a`, and mirror), profit per cycle is deterministic, `π = 2(2a − c)`, and the expected cycle
length has the closed-form first-passage series

    E[T(a)] = Σ_{k≥1} Γ(k − ½) [ (√2 a)^{2k−1} − (√2 b)^{2k−1} ] / (2k−1)! ,   b = −a,

so the long-run expected profit per unit time is `Π(a) = π / E[T(a)]`. **PROVEN**
(Bertram 2010, *Physica A* **389**(11), 2234–2243; restated with the optimisation geometry in
Holý & Černý 2022, *CEJOR* **30**(2), 667–682, and read verbatim from arXiv:2102.04160). In the
original parametrisation, `Π̃ = √(κσ²/2) · Π` and `ã = √(σ²/2κ) a + μ`, `c = √(2κ/σ²) c̃`
(Holý–Černý eq. (8)–(9), verbatim).

##### Closed forms for the Bertram optimum (re-derived and verified here; priority NOT claimed)

Holý & Černý state, verbatim: *"The optimal solution (a\*, b\*) is not known explicitly (and possibly
is not an elementary function of c), and thus it is obtained numerically."* Baviera & Baldi (2018,
*Energy Economics*; arXiv:1706.07021, read verbatim) and the Hudson & Thames implementation note also
optimise numerically. Working from Bertram's series, three identities drop out that make the optimum
essentially explicit. All are verified to machine precision against the series
(`research/problem7_statarb/bertram_check.py`; **VERIFIED-HERE**, relative error ≤ 1.6·10⁻¹⁴).

> **(A) The expected cycle time is an `erfi` / Dawson function.** Using
> `Γ(k−½) = (2k−2)!√π / (4^{k−1}(k−1)!)`, Bertram's series collapses to a power series in `a²/2`
> that is the termwise integral of `e^{u²/2}`:
>
>     E[T](a, −a) = 2√(2π) ∫₀^a e^{u²/2} du = 4√π · e^{a²/2} · F(a/√2),
>
> `F(x) = e^{−x²}∫₀^x e^{t²}dt` = Dawson's function. Hence `E[T]'(a) = 2√(2π) e^{a²/2}`.
> **(A) is NOT new.** It is Bertram's own published formula in a different normalisation —
> `E[T] = (π/μ)[Erfi((m−θ)√μ/σ) − Erfi((a−θ)√μ/σ)]` — and reappears as Baviera–Baldi's
> `Erd(x,y) := √(π/2)∫_y^x e^{t²/2}dt` (their Glossary; Remark 5 recovers Bertram's eq. 15 as the
> no-stop-loss limit), who trace the first-passage input to Nobile et al. (1985) and
> Borodin–Salminen. It is recorded here because it makes (B) and (C) one line each, and because
> deriving it *from the series* is an independent check that the series and the `erfi` form agree.
>
> **(B) The optimal threshold has an explicit, strictly monotone inverse.** The first-order condition
> `4E[T] = 2(2a−c)E[T]'` reduces, using (A), to
>
>     c = 2a − 2√2 · F(a/√2) ,        dc/da = 2√2 · a · F(a/√2) > 0  for a > 0,
>
> so `a*(c)` is the unique root of a strictly increasing elementary-plus-Dawson equation, with
> `a*(0) = 0`. Strict monotonicity also gives **uniqueness** of the optimum, which the sources above
> obtain only numerically.
>
> **(C) The optimal profit rate is exactly Gaussian-tail shaped.**
>
>     Π*(c) = 4 / E[T]'(a*(c)) = √(2/π) · exp( −a*(c)² / 2 ).
>
> An identity at the optimum, **not** an asymptotic: `ln Π*(c) + a*(c)²/2 = ln√(2/π)` holds to
> 4 decimals at every `c` from 0.001 to 10 in the verification run.

> **ERRATUM (added 2026-08-06 by the adversarial verification of OP1 attempt 1 — the priority
> question below is now SETTLED, against this survey).** All three of (A), (B) and (C) are in the
> literature independently. **Amaral, arXiv:2608.00885, "Optimal Trading of Microstructure Mean
> Reversion" (1 Aug 2026), Appendix B** — full PDF fetched and read — contains: *Prop. B.1*,
> `E_{−θ}[T_{+θ}] = (√(2π)/α)∫₀^u e^{x²/2}dx = (π/α)erfi(u/√2)`, i.e. (A) in the symmetric case,
> derived from the scale and speed densities; and *Prop. B.2*, the unique root of
> `u − γ = √2 D(u/√2)` with `γ = φ/s_G` and `D` = Dawson — which is **verbatim (B)**,
> `c = 2a − 2D(a)` — together with `R̃(θ_D) = α s_G √(2/π) e^{−u_D²/2}` stated as **exact at that
> root**, i.e. **verbatim (C)**. Amaral's main-text band equation `θ*(θ*−φ) = s_G²` is, in his own
> words, "the large-threshold asymptote of an exact first-order condition in the Dawson function,
> solved in Appendix B". **Priority for (A), (B), (C) is therefore not available and must not be
> claimed.** Nothing downstream changes: OP1 needs only that the formulas are correct, Amaral's
> paper contains no estimator, no sampling distribution, no rate and no break-even, and the
> *asymmetric* cycle-time identity that the OP1 attempt actually uses (its Lemma 1, `α ≠ −β`) is
> still outside Amaral's symmetric Prop. B.1.

**Priority caveat (important, and honest).** (B) and (C) are one-line consequences of (A), and (A) is
published. Bertram (2010)'s own abstract states that *"an exact analytic solution [is] obtained for
the case of maximising the expected return"* — a phrase I could **not** resolve, because *Physica A*
**389**(11) is paywalled and I did not read the paper directly. Every secondary source I *did* read
optimises numerically and none states (B) or (C). **So (A) is known and (B),(C) may or may not be in
Bertram (2010).** They are recorded as *re-derivations I could not find stated*, not as new results;
anyone building on them should read Bertram (2010) first. What is not in doubt is that the formulas
are *correct* — that is what the verification script establishes — and correctness is all that OP1
requires.

Consequences, all **VERIFIED-HERE**:

1. **Frictionless maximal rate.** `Π(c=0) = √(2/π) = 0.7978845608…` (series vs. closed form agree to
   1.3·10⁻¹³), i.e. in original units the maximum achievable long-run profit rate of a *perfectly
   known* OU spread is

        Π̃*(c̃ = 0) = σ √(κ/π)   per unit time, in spread units.

   The `σ√κ` scaling is the single most useful summary statistic of a mean-reversion edge, and it is
   exact.
2. **Reproduction of Holý–Černý Fig. 3.** My independent implementation gives
   `Π*(c) = 0.7979, 0.7738, 0.7678, 0.7482, 0.7284` at `c = 0, 0.01, 0.014, 0.03, 0.05` — matching
   their published 0.80→0.72 range over the same interval. Their formula is correct as printed.
3. **The leading cost sensitivity is `c^{2/3}`, not linear.** From (B), `c ~ ⅔a³` as `a → 0`, so
   `a*(c) ~ (3c/2)^{1/3}` and

        Π*(c) = √(2/π) · [ 1 − ½ (3c/2)^{2/3} + O(c^{4/3}) ] .

   Verified: `a*(0.001) = 0.114572` vs. `(3c/2)^{1/3} = 0.114471`. This cube-root singularity is why
   Fig. 3 drops steeply and then flattens, and it means **small costs hurt disproportionately more
   than linear intuition suggests** — the first basis point of cost is worth far more than the tenth.
4. **There is no finite cost at which the edge dies.** `Π*(c) > 0` for every finite `c`. For large
   `c`, `F(x) ~ 1/(2x)` gives `a*(c) → (c + √(c²+16))/4 → c/2 + 2/c`, so by (C)

        Π*(c) ≍ exp(−c²/8)   as c → ∞ .

   The trade *rate* is governed by the Gaussian stationary tail `P(Y > a) ≍ e^{−a²/2}`: raising the
   cost pushes the optimal threshold out into the tail, and profit dies with the tail — but never at
   a finite `c`. *(Numerical caveat: the Bertram series overflows in float64 for `c ≳ 12`; the closed
   forms (A)–(C) have no such limit.)*

**Point 4 is the single most important structural observation in the whole survey.** In the
idealised model with known parameters, transaction costs never create a threshold — they only make
the edge exponentially small. Therefore the widely observed phenomenon "the backtested edge does not
survive realistic costs" **cannot** be a statement about costs alone in a correctly specified OU
model. It must come from estimation error, selection, a finite trading horizon, or a hurdle rate.
Nothing in the published optimal-control literature addresses this. It is the motivation for OP1.

#### 1.1.2 Optimal stopping and optimal double stopping

- **Ekström, Lindberg & Tysk (2011)**, "Optimal liquidation of a pairs trade", in *Advanced
  Mathematical Methods for Finance* (Springer): OU spread, optimal liquidation time is a
  two-boundary hitting time `τ* = τ_B ∧ τ_b`. **PROVEN.** *(Source caveat: the authors' PDF at
  `www2.math.uu.se/~ereks021/pairs.pdf` failed TLS verification from this environment on two
  attempts; the theorem form is taken from the Springer record and from consistent restatements. It
  is reported here at second-hand confidence and is not load-bearing for anything below.)*
- **Leung & Li (2015)**, *IJTAF* **18**(3), 1550020 (arXiv:1411.5062, abstract read verbatim):
  **optimal double stopping** — when to *enter* and then when to *exit* an OU spread under
  transaction costs, solved probabilistically. Adding a stop-loss level: the entry region is a
  *bounded* interval lying strictly above the stop-loss, and a higher stop-loss always implies a
  lower optimal take-profit. **PROVEN.** This is the sharpest fully-rigorous result in the practical
  literature and is the natural benchmark policy class.
- **Zervos, Johnson & Alazemi (2013)**, *Mathematical Finance* **23**(3), 560–578: sequential
  buy-low/sell-high with *fixed* transaction costs for a general one-dimensional Itô diffusion,
  solved in closed analytic form. A clean boundary-classification dichotomy: if 0 is a *natural*
  boundary (e.g. GBM) it is **never** optimal to trade sequentially; if 0 is an *entrance* boundary
  (e.g. mean-reverting CEV) it may be. **PROVEN.** This is the correct general statement of
  "mean reversion is what makes round-tripping worthwhile".
- **Song & Zhang (2013)** (arXiv:1302.6120): optimal pairs-trading rule via quasi-variational
  inequalities with transaction costs and a stop-loss constraint. **PROVEN** within its model.
- **Xing (2019)** (arXiv:1911.10450): *singular* stochastic control formulation (continuous
  position adjustment) under proportional costs for cointegrated pairs. **PROVEN**; complements the
  impulse-control formulations above.

#### 1.1.3 Dynamic portfolio choice with a cointegrated pair

- **Jurek & Yang (2007)**: finite-horizon, non-myopic CRRA arbitrageur facing an OU spread.
  Intertemporal hedging demand is a large fraction of the total allocation; and there is a *critical
  mispricing level beyond which further divergence causes the arbitrageur to reduce the position*.
  **PROVEN** within model.
- **Liu & Timmermann (2013)**, *RFS* **26**(4), 1048–1086 (working paper read verbatim). Two
  cointegrated log-prices with asymmetric error-correction loadings `(λ₁, λ₂)`, CRRA utility. Results
  (all **PROVEN** in-model, all read from the source):
  - Closed form for the **recurring** case: the value function is `W^{1−γ}/(1−γ) · e^{A(t) + ½C(t)x²}`
    with `C` solving a Riccati ODE with explicit roots `C±`.
  - The **delta-neutral** (symmetric long/short) strategy is *generally suboptimal*.
  - **Corollary 1**: at short horizons it can be optimal to be short (or long) *both* legs; this is
    genuinely a multi-period phenomenon.
  - The **non-recurring** ("stopped cointegration") case has **no closed-form solution**; the
    portfolio weights approach a *non-zero* limit as `x → 0`, so unwinding requires a jump in the
    position at convergence. Qualitatively different from the recurring case for small mispricing.
- **Angoshtari (2016)** (arXiv:1608.08268, read verbatim): supplies what Liu–Timmermann lacked —
  (i) the problem can be **ill-posed** ("nirvana", *I*-unstable in the Kim–Omberg / Korn–Kraft
  sense: infinite expected utility at finite horizon) for some `γ`; (ii) a **verification theorem**
  (the classical Fleming–Soner conditions do not apply); (iii) a **necessary and sufficient**
  parameter condition for well-posedness for *all* risk aversions — which turns out to be
  *the same* condition as necessary-and-sufficient for the optimal strategy to be market-neutral.
  **PROVEN.** This is the cleanest theoretical justification of market-neutral pairs trading in
  existence and it deserves to be better known.
- **Boguslavskaya, Boguslavsky & Muravey (2020)** (arXiv:2009.09816): *multiple* mean-reverting
  assets, power utility, semi-explicit solution via a distortion transformation reducing the HJB to
  a linear PDE; explicitly solvable sub-cases (uncorrelated assets; common reversion rate; hedging
  a mean-reverting asset with correlated BMs) and a closed-form analysis of **parameter
  mis-specification** effects on wealth moments. **PROVEN.**
- **Li & Papanicolaou (2022)** (arXiv:1908.02164): multiple cointegrated stocks with eigenportfolio
  factors; HJB for constrained (market-neutral) and unconstrained portfolios, with *sufficient
  conditions on parameters for long-term stability of the HJB solution* — the multi-asset analogue
  of Angoshtari's well-posedness condition. **PROVEN** (sufficient direction only; the sharp
  condition is not known in the multi-asset case — see OP-secondary in §4).

#### 1.1.4 Where the control theory stops

Three gaps are visible from inside the literature itself:

- **Funding/collateral risk is absent.** Liu & Timmermann state it themselves, twice, verbatim:
  footnote 1 — *"Our analysis does not account for funding risk. Even with a textbook arbitrage and a
  logarithmic utility maximizer, explicit modeling of funding risk is very involved… Qualitatively,
  investors should hold smaller positions when funding risk is a concern while quantitatively it is
  difficult to combine both risky arbitrage and funding risk"*; and §8 — *"Perhaps the single most
  important constraint arises from funding risk… We view this as a topic of great interest for
  future research."* Nothing found in the subsequent literature does this. See **OP3**.
- **Parameter uncertainty is assumed away.** Holý & Černý's Assumption 4 is titled, verbatim,
  *"no need to handle errors from econometric estimates"*. Their §5 then studies mis-specification —
  but only as *deterministic* comparative statics on the efficient frontier ("what if `κ` were
  really 2 instead of 10"), with no distributional analysis, no estimator, and no theorem. See
  **OP1**.
- **Hedge-ratio (cointegration-vector) error is unanalysed.** Holý–Černý §5.3, verbatim: a wrong `η`
  *"can lead to non-stationarity of X_s… the mean-reversion feature disappears and the trading
  strategy would lead to unbounded losses, either with nonzero probability, or even with probability
  tending to one… A detailed analysis of such phenomena deserves further investigation."* This is the
  single most dangerous failure mode in practice and there is no theory of it.

#### 1.1.5 Estimation theory of the OU parameters (the constraint nobody prices in)

**PROVEN** (Yu 2012, *Journal of Econometrics* **169**(1), 114–122): the finite-sample bias of the
ML/OLS estimator of the mean-reversion parameter in continuous-time models is of order **T⁻¹** (data
*span*), **not** of order **n⁻¹** (number of observations), so *"the bias will not disappear unless
the data span goes to infinity."*

The corresponding variance statement follows from the Girsanov log-likelihood: for
`dX = −κX dt + σ dW` the observed information is `σ⁻²∫₀^T X² dt → T/(2κ)`, so

    Var(κ̂) ≈ 2κ / T ,   relative s.e. = √(2/(κT)) .

**VERIFIED-HERE** (`research/problem7_statarb/ou_fisher_check.py`, exact-discretisation simulation, exact AR(1)
MLE, 4000 replications per cell, true `κ = σ = 1`):

| span T | n = 4T | n = 16T | n = 64T | √(2κ/T) |
|---|---|---|---|---|
| 25  | sd 0.3619 (bias +0.100) | 0.3150 (+0.082) | 0.3022 (+0.078) | 0.2828 |
| 50  | 0.2377 (+0.048) | 0.2139 (+0.042) | 0.2089 (+0.038) | 0.2000 |
| 100 | 0.1636 (+0.024) | 0.1503 (+0.019) | 0.1447 (+0.022) | 0.1414 |
| 200 | 0.1155 (+0.012) | 0.1032 (+0.010) | 0.1031 (+0.009) | 0.1000 |

Reading: a **64-fold** increase in sampling frequency at fixed span buys an ~11% reduction in the
standard error of `κ̂` (and converges to the continuous-record bound); a 2-fold increase in *span*
buys 29%. Bias is **positive** and tracks `≈2/T`, essentially flat in `n`.

Two consequences that matter and that the control literature never confronts:

- **A hard information asymmetry.** `σ` is estimable at rate `n^{-1/2}` and is effectively *known*
  from high-frequency data. `κ` (and hence the half-life, and hence the entire optimal-threshold
  map) is estimable only at rate `T^{-1/2}` in *calendar span*. To know the mean-reversion speed to
  ±10% you need `κT ≈ 200` — about 200 e-folding times, i.e. ≈ 289 half-lives. A 5-day-half-life
  spread needs ≈ 5.7 years; a 1-month-half-life spread needs ≈ 34 years.
- **The bias has the wrong sign for a trader.** `κ̂` is biased *upward*: you systematically believe
  the spread reverts faster than it does. Via `c = √(2κ/σ²) c̃`, an over-estimated `κ` means an
  over-estimated standardised cost and an *under*-estimated `ã* = √(σ²/2κ) a*` in price units — i.e.
  the plug-in trader sets thresholds too tight, trades too often, and pays too much cost, while
  simultaneously believing the profit rate `σ√(κ/π)` is higher than it is. Every error compounds in
  the same, adverse direction.

#### 1.1.6 Execution of a stat-arb position (overlap with this repo's execution survey)

- **Bergault, Drissi & Guéant (2022)** (arXiv:2103.13773, abstract read verbatim): multi-asset
  optimal execution when prices have *multivariate OU* dynamics and the agent maximises expected
  exponential utility of PnL. The multidimensional HJB reduces to a system of ODEs whose core is a
  **matrix Riccati ODE**; existence and uniqueness are proved via a-priori estimates (classical
  theorems do not apply), with a verification theorem. **PROVEN.** This is the correct bridge
  between the execution literature and stat-arb.
- **Morbelli, Karbach & Derksen (2026)** (arXiv:2606.31387): signature-based optimal execution for
  stat-arb with path-dependent signals; a **quadratic reduction theorem** shows that within
  signature-linear trading speeds the path-dependent problem collapses to a finite-dimensional
  concave QP in the policy coefficients. **PROVEN** (reduction); the empirical claims are
  backtest-level.

### 1.2 Convergence-trading risk — why a real edge loses money

#### 1.2.1 Liu & Longstaff (2004): losses are the *hallmark* of the optimal policy

*RFS* **17**(3), 611–641; read verbatim. Arbitrage value `A_t` is a **Brownian bridge**
(`dA = −αA/(T−t) dt + σ dZ`, converging to 0 at `T`), the investor has log utility, and short
positions must be collateralised: `W_t > Δ|N_t|`. Results, all **PROVEN**:

- The optimal number of units is `N_t = F(A_t, t) W_t` — homogeneous in wealth.
- **Underinvestment**: it is often optimal to take *strictly less* than the collateral constraint
  allows; specifically for `σ²/(Δ(r+α/(T−t))) < |A_t| < …` (their eq. (17)) the constraint is slack
  at the optimum. Position size is bounded in *units* but the *portfolio weight* is unbounded.
- Even under the optimal policy, losses of >75% of portfolio value before the convergence date occur
  in their calibrations; the return distribution is strongly left-skewed early in the trade; and it
  is possible to lose money *at* the convergence date.
- The Brownian bridge admits no equivalent martingale measure (Back–Pliska; Loewenstein–Willard) —
  i.e. this is a genuine textbook arbitrage made risky purely by collateral.

The framing sentence is the paper's own epigraph, from a Wall Street bond trader: *"So there's an
arbitrage. So what? This desk has lost a lot of money on arbitrages."*

#### 1.2.2 Kondor (2009): losses with *no shock at all*

*Journal of Finance* **64**(2), 631–655; read verbatim, including the appendix. This is the sharpest
theoretical result in the convergence-risk literature and is routinely mis-summarised, so the exact
mechanism is worth recording.

Setup: two assets with identical cash flows in segmented local markets; a unit mass of risk-neutral
arbitrageurs; local traders supply a static inverse demand `g(t) = f(x̄(t))` for the gap during a
"window of arbitrage opportunity" `[0, t̃]` with `t̃ ~ Exp(δ)`; arbitrageurs must keep mark-to-market
capital `v(t) ≥ 0`. Absent arbitrageurs the gap is *constant* at `g* = f(0)` until `t̃` — a
fundamentally **riskless** one-sided bet.

The Euler condition `δ g / (dg/dt) = J'(v)` plus the envelope condition
`dJ'/dt = δ(J' − 1)` give the *complete* equilibrium family in closed form:

    g(t) = g_∞ g_0 / ( g_∞ e^{−δt} + g_0 (1 − e^{−δt}) ) ,      J'(v(t)) = 1 + g_0 e^{δt}/(g_∞ − g_0).

**Proposition 1 (PROVEN):** for `v̄₀ ∈ (0, v̄_max)` there is a *continuum* of symmetric equilibria;
in each non-trivial one the conditional gap path `g(t)` is **monotonically increasing**, the
aggregate position `x̄(t)` is monotonically decreasing, the capital constraint is **slack at every
finite t** but binding in the limit.
**Proposition 2 (PROVEN):** adding an arbitrarily small carry cost `m > 0` selects a **unique**
equilibrium, and as `m → 0` it converges to the one with `g_∞ = g*` — the "robust equilibrium".

Consequences (Kondor's own emphasis, and correct):

- Prices **diverge** and arbitrageurs **lose capital** at every instant `t < t̃`, from their own
  individually optimal behaviour, with **no exogenous shock** and **no binding constraint**. The
  mechanism is *not* the loss-spiral / forced-liquidation amplification of Shleifer–Vishny (1997),
  Xiong (2001), Gromb–Vayanos (2002); it is the *opportunity cost of committed capital*: the gap
  must widen to keep an arbitrageur indifferent between investing now and waiting.
- **More arbitrage capital makes the trade worse, not better, in a specific way.** Competition
  lowers the expected gap *and simultaneously lengthens its half-life*
  `h_t = δ^{-1} ln(g*/g(t) + 1)`; the opportunity is *transformed from an arbitrage into a
  speculative bet* as capital rises.
- Predictions: positive liquidity beta for the average hedge fund; left-skewed hedge-fund returns;
  and cross-strategy equalisation of the Sharpe-ratio half-life.

Kondor's own stated next step (§VI, verbatim): *"In future work I plan to consider the applicability
of this model to a multi-asset setup for the purpose of analyzing contagion across markets and the
effects of flight-to-quality and flight-to-liquidity."* An independent search found no paper that
carries this out for Kondor's mechanism. Kondor & Vayanos (2019, *JF* **74**(3)) is a *different*
model (hedgers trading multiple assets with arbitrageurs; endogenous arbitrageur risk aversion), not
the multi-asset version of the 2009 timing mechanism. See **OP4**.

#### 1.2.3 The rest of the limits-to-arbitrage layer

- **Shleifer & Vishny (1997)**: performance-based arbitrage; agency-driven capital withdrawal
  exactly when opportunities are best. **PROVEN** in-model; the intellectual ancestor.
- **Xiong (2001)**: log-utility convergence traders in general equilibrium; normally they *reduce*
  volatility, but amplify adverse shocks when forced to liquidate. **PROVEN** in-model.
- **Gromb & Vayanos (2002, 2018)**: (2018, *JF* **73**(4), 1713–1750) the dynamics of financially
  constrained arbitrage are **self-correcting** — a capital-depleting shock raises returns, which
  replenishes capital; spreads widen more for trades with volatile fundamentals or longer time to
  convergence, and arbitrageurs cut those positions more (except when the volatility is in the
  hedgeable component); financial constraints generate a positive cross-sectional relation between
  spreads/returns and betas w.r.t. arbitrage capital. **PROVEN** in-model.
- **Brunnermeier & Pedersen (2005, 2009)**: predatory trading; the funding-liquidity/market-liquidity
  spiral. **PROVEN** in-model.
- **Cont & Wagalath (2013, 2016)**: fire-sale/deleveraging feedback generates *endogenous* cross-asset
  correlation — the formal statement of "crowding is a risk factor". **PROVEN** in-model.
- **Neuman & Voß (2023)**, *Mathematical Finance* **33**, "Trading with the crowd" (arXiv:2106.09267):
  N-player game with aggregated transient impact and trading signals, unique Nash equilibrium in
  closed form. **PROVEN.** *(Direct overlap with this repo's Problem 5, N-player execution rigidity.)*

### 1.3 Formal statistical-arbitrage / no-asymptotic-arbitrage theory

Three genuinely different formalisations circulate under the same name. Keeping them apart is the
single most common failure in this literature.

#### 1.3.1 Conditional (Bondarenko) statistical arbitrage and its generalisation

**Definition (Bondarenko 2003).** In a finite-horizon economy, a *statistical arbitrage opportunity*
is a zero-cost strategy with payoff `Φ` such that `E[Φ | S_T] ≥ 0` and `E[Φ] > 0`. Unlike a pure
arbitrage it *may* lose money — but not on average in any terminal state. Bondarenko's Proposition 1
asserts that no-SAO ⟺ existence of an equivalent martingale measure with **path-independent**
density.

**Rein, Rüschendorf & Schmidt (2021)**, *Math. Finance* **31**(2), 563–594 (arXiv:1907.09218; read
verbatim, §2–§4) generalise and correct this. For a σ-algebra `𝒢 ⊆ F_T`, an admissible strategy `φ`
is a **statistical 𝒢-arbitrage** if `V_T(φ) ∈ L¹(P)`, `E[V_T(φ) | 𝒢] ≥ 0` a.s., and `E[V_T(φ)] > 0`.
`𝒢 = F_T` recovers classical NA; `𝒢 = σ(S_T)` recovers Bondarenko. Larger `𝒢` ⟹ fewer
opportunities: `𝒢₁ ⊆ 𝒢₂ ⟹ SA(𝒢₂) ⊆ SA(𝒢₁)`.

Results, all **PROVEN**:

- **Prop. 3.1** (sufficiency, unconditional): if `∃ Q ∈ M^e` with `dQ/dP` **𝒢-measurable**, then
  NSA(𝒢). Proof is a two-line Bayes + supermartingale argument.
- **Prop. 4.2** (Kassberger & Liebmann 2017, *Math. Financ. Econ.* **11**(2), 241–262): for the
  *generalised* (payoff-level, `Q`-fixed) notion, `NSA(Q,𝒢) ⟺ dQ/dP` has a 𝒢-measurable version.
  Witness: `X = E[Z|𝒢]/Z − 1 ≥ −1`.
- **Prop. 4.3**: if the market is **complete** (`M^e = {Q}`), then `NSA(𝒢) ⟺ dQ/dP` is
  𝒢-measurable. *So Bondarenko's Proposition 1 is correct — for complete markets.*
- **§3.1**: in an explicit **incomplete** two-period trinomial model, the converse **fails**. The
  general characterisation of NSA(𝒢) is therefore **open**. This is **OP2**.
- **Prop. 4.6**: under NFLVR, `NSA_b(𝒢) ⟺ N-generalised-SA(𝒢)`, where the generalised set is
  `SA(𝒢) = {X ∈ L¹(P) : sup_{Q∈M^e} E_Q[X] ≤ 0, E_P[X|𝒢] ≥ 0, E_P[X] > 0}`. This is the right
  object for a duality attack on OP2.
- **Example 4.4 (very useful, and trading-relevant):** for a complete one-dimensional diffusion
  `dS = a_t dt + b_t dB_t` under Novikov, statistical arbitrage exists **unless `a_t/b_t` is
  constant `dt`-a.e.** In particular Black–Scholes admits none; *any* time-varying market price of
  risk creates statistical arbitrage. (Consistent with Göncü 2015, *Quantitative Finance* **15**(9),
  who derives a Sharpe-ratio constraint as the no-SA condition in the Black–Scholes framework under
  the HJTW definition.)

A caution the authors make themselves (§3.4): a statistical arbitrage can carry *enormous* risk. In
their worked example, average gains of `(1, 0.25, 1)` across three scenarios coexist with a `−17`
loss occurring with probability 0.25. "Arbitrage" here is a statement about conditional means, not
about risk.

**Robust extensions.** Lütkebohmert & Sester (2021), *Quantitative Finance* **21**(3), 379–402
introduce `P`-robust 𝒢-arbitrage (profitable for *every* `P` in an ambiguity set), with a
super-/sub-replication theorem, solved by linear programming. Neufeld, Sester & Yin (2024),
*SIAM J. Financial Mathematics* (arXiv:2203.03179; read verbatim) scale this to ≥50 assets with
neural networks, and — notably — build **transaction, bid-ask and short-borrow costs directly into
the definition** (`(Δ·S)_n − C_n(Δ)` with `c^trans, c^spread, c^short`), plus an explicit budget
constraint `B` and Lipschitz constant `L`. Their Theorem 2.14 shows the penalised NN objective
recovers `P`-robust statistical arbitrage for large enough penalty. **PROVEN.**

#### 1.3.2 Asymptotic (HJTW) statistical arbitrage

**Definition 1 (HJTW 2004; read verbatim from JTTW 2012 §2).** A statistical arbitrage is a
zero-cost self-financing strategy with cumulative discounted profit `u(n)` such that
(1) `u(0)=0`; (2) `lim_n E_P[u(n)] > 0`; (3) `lim_n P(u(n) < 0) = 0`; (4) `lim_n Var_P[u(n)]/n = 0`
if `P(u(n)<0) > 0` ∀ `n < ∞`.

To test it one *assumes* a parametric increment model `Δu_i = μ i^θ + σ i^λ z_i`, under which
statistical arbitrage ⟺ `{μ > 0} ∩ {λ < 0} ∩ {θ > max(λ − ½, −1)}`. HJTW's headline claim — that
this "circumvents the joint-hypothesis problem" — is only half true and they say so: it *replaces* a
joint hypothesis about equilibrium with a joint hypothesis about the profit-increment
parametrisation. JTTW (2012) improve the test from Bonferroni to a **Min-*t*** statistic (the null is
a *union* of sub-hypotheses, so Bonferroni is not even consistent), relax normality and allow MA(1)
errors, and modify axiom (4) to a downside semi-variance
`lim_n Var[Δu(n) | Δu(n) < 0] = 0` (their Definition 2), on Bernardo–Ledoit grounds. Their empirical
finding: >50% of momentum, industry-momentum, value and liquidity strategies generate statistical
arbitrage, most surviving 1.45–2.45% round-trip costs. **PROVEN** (the characterisations),
**EMPIRICAL** (the applications).

#### 1.3.3 Asymptotic arbitrage in *large* markets (a different notion — do not conflate)

This line asks whether a *sequence* of markets admits arbitrage in the limit as the number of assets
grows. It is the FTAP layer behind APT (Ross; Huberman; Chamberlain–Rothschild).

- **Cuchiero, Klein & Teichmann (2016/2023)** (arXiv:1412.7562): formulate **NAFLVR** (no asymptotic
  free lunch with vanishing risk) for markets with possibly uncountably many assets, prove an FTAP —
  NAFLVR ⟺ existence of a separating measure — and give a **counterexample** showing that equivalent
  separating measures need not be equivalent σ-martingale measures, even for countable large markets.
  **PROVEN.**
- **Klein, Lépinette & Ostafe (2014)**, *Finance & Stochastics* **18** (arXiv:1211.0443, abstract read
  verbatim): asymptotic arbitrage of first/second kind and strong asymptotic arbitrage under **small
  proportional costs `λ_n`** are characterised by contiguity of the measures induced by
  `λ_n`-consistent price systems — and, crucially, *"we present an example admitting a strong
  asymptotic arbitrage without transaction costs; but with transaction costs `λ_n > 0` (`λ_n → 0` not
  too fast) there does not exist any form of asymptotic arbitrage."* **PROVEN.** This is the only
  place in the entire literature where "costs kill the arbitrage" is a *theorem with a sharp rate*.
  It is the structural template OP1 should aim at, one level down (single market, estimation error
  instead of dimension).
- **Cuchiero, Klein, Köstenberger & Schmidt (2026)** (arXiv:2504.06686, v3 May 2026; abstract read
  verbatim): quantitative Halmos–Savage theorems for convex, possibly **non-dominated** sets of
  measures; robust FTAP for one-period large markets under Knightian uncertainty in terms of robust
  NAA1 (the large-market analogue of NUPBR) and NAA2; explicit characterisation in the robust
  one-period binomial model. **PROVEN.** Current frontier.
- Related: Rokhlin (2007) — large-market arbitrage is fully determined by the asymptotics of the
  numéraire-portfolio sequence; Cordero, Klein & Perez-Ostafe (2014–2019) — strong asymptotic
  arbitrage in fractional/mixed markets, and critical transaction costs converging to 1.

### 1.4 Relative arbitrage (stochastic portfolio theory) — the sub-area found while reading

Not in the commissioning brief, but it is the closest thing in mathematics to "statistical arbitrage
without a statistical model", and it has the crispest open problems in the whole field. Here
`μ = (μ¹,…,μ^d)` are market weights on the simplex `Δ_d`, the market portfolio is the numéraire, and
a **relative arbitrage over `[0,T]`** is a self-financing `θ` with `V^θ ≥ 0`, `V^θ(T) ≥ V^θ(0)` and
`P(V^θ(T) > V^θ(0)) > 0` (Larsson & Ruf 2021, Def. 2.1; read verbatim).

- **Fernholz & Karatzas (2005)**: under the "sufficient intrinsic volatility" condition
  `Σᵢ ∫₀^t μᵢ^{-1} d[μᵢ,μᵢ] ≥ t`, relative arbitrage exists over *sufficiently long* horizons.
  **PROVEN.**
- **Fernholz, Karatzas & Ruf (2018)**, *Ann. Appl. Probab.* **28**(1), 378–417: settles the long-open
  question — that condition does **not** imply short-horizon relative arbitrage; they exhibit a
  counterexample. Under additional conditions, outperformance over any horizon is possible.
  **PROVEN.**
- **Larsson & Ruf (2021)**, *Mathematical Finance* **31** (preprint read verbatim): under the
  stronger trace condition `tr[μ,μ](t) ≥ t`, characterise the *minimal* horizon `T*` beyond which
  relative arbitrage is guaranteed. `T* = 0` for `d = 2`; `T* = √3/(2π)` for `d = 3`, via the
  **arrival-time function of mean curvature flow**; for `d ≥ 4` via a new "**minimum curvature
  flow**", whose arrival time is the unique viscosity solution of `F(∇u, ∇²u) = 1` with
  `F(p,M) = inf{−½tr(aM) : a ∈ S_+^{d−1}, tr a = 1, ap = 0}`. **PROVEN.** For diverse markets in
  `d=3` (`maxᵢ μᵢ ≤ 1−δ`) the answer sharpens to `√3(1−3δ²)/(2π)`.
- **Ruf & Xie (2020)**, *SIAM J. Financial Math.* **11**(3): under 0.5% proportional costs, *most*
  functionally generated portfolios no longer outperform the market; entropy- and diversity-weighted
  portfolios survive only under specific configurations. **EMPIRICAL.**

Larsson & Ruf's own §6 poses several open problems, of which the sharpest is: **what is the critical
horizon for `G`-sufficiently volatile markets when `G` is the entropy function `G₁(x) = −Σ xᵢ log xᵢ`
(equivalently, under the original Fernholz–Karatzas condition (1.1))?** They conjecture their methods
adapt and that new geometric flows appear. I record this as a genuinely open, author-posed problem
(§4, secondary list) rather than claiming it as my own.

---

## 2. What is EMPIRICALLY ROBUST but not derived

- **Pairs trading works, and decays.** Gatev, Goetzmann & Rouwenhorst (2006), *RFS* **19**(3),
  797–827 documented economically significant profits from a naive distance rule over 1962–2002.
  Do & Faff (2010), *FAJ* **66**(4), 83–95: profitability has declined substantially. Rad, Low & Faff
  (2016), *Quantitative Finance* **16**(10): distance/cointegration/copula methods compared. Krauss
  (2017), *Journal of Economic Surveys* **31**(2), 513–545 is the standard survey. **EMPIRICAL.**
- **Residual-based (factor) stat-arb.** Avellaneda & Lee (2010), *Quantitative Finance* **10**(7),
  761–782 — OU on PCA/ETF residuals with an `s`-score; the industry template. Guijarro-Ordonez,
  Pelger & Zanotti (2021, arXiv:2106.04028) — conditional latent factors + convolutional transformer
  + an optimal trading policy trading off risk-adjusted return against trading constraints; strong
  out-of-sample Sharpe. Li & Papanicolaou (2024, arXiv:2410.06568) — *rank space* residuals show
  enhanced mean reversion. **EMPIRICAL.** Note that all three explicitly move *away* from a
  parametric mean-reversion model, which is itself evidence that the OU specification is the binding
  constraint in practice.
- **The parameter-sensitivity observation is now standard but untheorised.** Li & Papanicolaou state
  it directly ("optimal portfolios demonstrate sensitivity to parameter estimation"); Yeo &
  Papanicolaou (2017, *Risk control of mean-reversion time in statistical arbitrage*; read verbatim)
  open with *"the essential risk of statistical arbitrage lies in the reliable quantification of the
  mean reversion characteristics of residuals"* and *"There are very few studies in the literature
  that address the issue of the mean-reversion of residuals from the statistical arbitrage point of
  view."* Their fix is a screening/goodness-of-fit heuristic validated by backtest — not a theorem.
  **EMPIRICAL / HEURISTIC.**
- **Crowding is real and is the dominant tail risk.** Khandani & Lo (2007, 2011): the August 2007
  quant meltdown is consistent with a forced unwind of one or more large market-neutral books
  cascading through similarly positioned funds; simulated Lehmann (1990) / Lo–MacKinlay (1990)
  contrarian portfolios reproduce the pattern. LTCM 1998 is the canonical convergence-trade
  instance, and Kondor quotes Meriwether's fax verbatim as the model's own prediction realised.
  **EMPIRICAL.**
- **Backtest-to-live decay.** Correlation and cointegration relationships decay sharply between
  in-sample and out-of-sample windows; standard practitioner and academic rules of thumb put
  out-of-sample Sharpe at ½–⅔ of in-sample. **EMPIRICAL**, but the estimates are folklore-grade and
  no structural model predicts the size of the haircut for a *given* spread. This is exactly the gap
  OP1 targets.

---

## 3. What is CONJECTURED / HEURISTIC, sorted honestly

### 3.1 Terminological hazards (three, all common in published work)

1. **"Statistical arbitrage" as three incompatible objects.** Bondarenko's SAO (conditional mean,
   fixed horizon, complete-market characterisation only), HJTW's asymptotic notion (a limit statement
   about one strategy's profit process, requiring a parametric increment model to test), and
   large-market asymptotic arbitrage (a statement about a *sequence of markets*). Papers routinely
   cite results across these without noting that they are not the same condition, and none of them
   implies another.
2. **"Cointegration ⟹ mean-reverting tradeable spread."** Cointegration constrains a linear
   combination to be `I(0)`; it does not deliver an OU process, a stable hedge ratio, or a bounded
   half-life. The failure mode is documented in Holý–Černý §5.3 (wrong `η` ⟹ possible
   non-stationarity ⟹ unbounded losses) and is unanalysed. **HEURISTIC** to assume otherwise.
3. **"No-arbitrage rules out statistical arbitrage."** False, and provably so: Rein–Rüschendorf–
   Schmidt's Example 4.4 shows a complete, NFLVR-satisfying diffusion market admits statistical
   arbitrage whenever the market price of risk `a_t/b_t` is non-constant.

### 3.2 Crowding, capacity and endogenous mean reversion

The empirical picture (§2) is unambiguous; the theory is partial. Kondor (2009) proves that *within
one opportunity* more arbitrage capital lengthens the half-life and lowers the profit; Gromb–Vayanos
(2018) prove that arbitrage capital is self-correcting; Cont–Wagalath prove that deleveraging creates
endogenous correlation. **What does not exist is a model in which the OU parameters `(κ, σ)` of the
spread that stat-arb traders actually estimate are themselves equilibrium objects determined by the
mass of traders estimating them.** That is the object the field talks about ("capacity", "alpha
decay", "crowding") and never writes down. **HEURISTIC** as currently stated; see **OP4**.

### 3.3 Regime switching and structural breaks

Regime-switching spread models (Fanelli, Fontana & Rotondi 2023, arXiv:2309.00875, HMM on
Brent/WTI/Shanghai; Altay, Colaneri & Eksi on drift uncertainty) fit better than single-regime OU and
are profitable in backtest, but the number of regimes and the break dates are estimated from the same
sample used to trade, so the estimation-risk problem is *amplified*, not solved. There is no analysis
of that amplification. **HEURISTIC.**

### 3.4 "The edge does not survive costs"

Given §1.1.1, this statement is *never* a pure cost statement in a correctly specified model — costs
reduce `Π*` by a factor `exp(−a*²/2)` but never to zero. Any claim of the form "cost `c̃` kills this
strategy" is implicitly a claim about estimation error, selection, finite horizon, or a hurdle rate,
and should be restated that way. **This is the central methodological finding of this survey** and it
directly reframes the applied result that motivated this repo (the `xauusd_system` Phase 1/2 finding
that a real measured edge did not survive realistic costs): the correct question is not "is `c̃` too
big?" but "is the data span `T` long enough, relative to `c̃`, for a plug-in policy to be
profitable?".

---

## 4. Open problems

Four proposed problems, each stated precisely enough to start a proof, with the search process and
confidence recorded. A secondary list of author-posed open problems follows.

### OP1 — The break-even data-span theorem for OU statistical arbitrage

**Setting.** Let `X` be OU: `dX_s = κ(μ − X_s) ds + σ dW_s`, `κ, σ > 0` unknown, `μ` unknown.
Observe `X` on `[−T, 0]` at spacing `Δ` (so `n = T/Δ` observations) and form the exact-likelihood
estimates `(κ̂, μ̂, σ̂)`. On `[0, ∞)` trade the **plug-in Bertram policy**: enter at
`ã = μ̂ + √(σ̂²/2κ̂) · a*(ĉ)`, exit at `μ̂ − √(σ̂²/2κ̂) · a*(ĉ)`, where
`ĉ = √(2κ̂/σ̂²) c̃` and `a*(·)` is the (deterministic, known) Bertram optimiser. Let
`R(T, Δ, c̃; κ, σ)` denote the *true* long-run expected profit per unit time delivered by this random
policy, i.e. `E_{κ̂,μ̂,σ̂}[ Π̃_{κ,μ,σ}(ã, b̃) ]`, and let
`Π̃*(c̃) = √(κσ²/2)·Π*(c)` be the oracle rate.

**Problem.**
*(a)* Prove an expansion `R = Π̃* − A(κ, σ, c̃)/T + o(1/T)` as `T → ∞` with `Δ` fixed or `Δ → 0`,
with `A` **explicit**, separating (i) the Jensen/curvature term
`½ Π̃*'' · Var(threshold error)`, (ii) the term generated by the *upward* `O(1/T)` bias of `κ̂`
(Yu 2012), and (iii) the `μ̂` term. Confirm the prediction implied by §1.1.5 that `A` is dominated by
the `κ̂` channel and that all three contributions have the same sign.
*(b)* Define the **break-even span** `T*(κ, σ, c̃; h) = inf{T : R(T,·) > h}` for a hurdle rate
`h ≥ 0` (equivalently, replace `h` by a finite trading horizon `T_trade` and ask for
`E[PnL over [0,T_trade]] > 0`). Give `T*` in closed or semi-closed form. The conjecture, from §1.1.5,
is `κT* ≍ f(c)` with `f` growing at least like `c²`, so that the required *calendar span in
half-lives* grows quadratically in the cost measured in units of `σ/√(2κ)`.
*(c)* **Minimax version.** Over the class of all measurable policies `π` mapping the observed path on
`[−T,0]` to an admissible trading rule, and all `(κ,μ,σ)` in a compact set, bound
`inf_π sup_{κ,μ,σ} [Π̃* − R_π]` from below. Van Trees / Le Cam two-point arguments applied to the OU
LAN structure (the score for `κ` has information exactly `T/(2κ)`) should give the matching lower
bound.
*(d)* **Selection version (the practically decisive one).** Given `N` independent candidate spreads
with true speeds `κᵢ` drawn i.i.d. from a prior `ν`, select the top-`k` by `κ̂ᵢ` (or by a
cointegration test statistic) and trade them. Prove that there is a critical
`N*(T, c̃, ν)` beyond which the expected out-of-sample profit rate of the selected basket is
**negative** — i.e. that searching more pairs, at fixed data span, eventually makes you strictly
worse off. Quantify `N*`.

**Why it matters.** (b) and (d) are, respectively, "how many years of data do I need before this
spread is tradeable at my cost level?" and "how large a search universe can I afford?". Neither has
an answer anywhere in the literature, and both are asked daily. (d) in particular is the structural
form of the backtest-overfitting problem (Bailey–Borwein–López de Prado–Zhu; Harvey–Liu–Zhu), but
with the selection bias propagated through a *known optimal-control map* rather than through a raw
Sharpe ratio — which is what makes it a theorem rather than a multiple-testing correction.

**Why it is tractable.** Every ingredient now exists in *exact closed form*, and each was derived
and verified while writing this survey (§1.1.1):

- `E[T](a) = 4√π e^{a²/2} F(a/√2)` (Dawson), so `E[T]` and all its derivatives are elementary in `F`;
- the optimal threshold is the root of `c = 2a − 2√2 F(a/√2)`, a strictly increasing map, so
  `∂a*/∂c = 1/(2√2 a* F(a*/√2))` is explicit — this is exactly the sensitivity the delta method needs;
- `Π*(c) = √(2/π) e^{−a*(c)²/2}` exactly, so
  `∂Π*/∂c = −Π* a* ∂a*/∂c = −Π*/(2√2 F(a*/√2))`, again explicit;
- the plug-in map `(κ̂, σ̂) ↦ (ã, Π̃)` is then a composition of explicit smooth functions, so the
  second-order Taylor expansion needed for part (a) is a finite computation, *not* an asymptotic
  analysis of an implicitly-defined optimiser;
- the exact Fisher information `T/(2κ)` and the `O(1/T)` upward bias of `κ̂` are verified numerically
  here and analytic in Yu (2012); LAN for the OU family is classical.

Part (a) is therefore a delta-method computation on functions that are all in closed form —
plausibly a few weeks of work. The `c^{2/3}` singularity at small cost (§1.1.1, point 3) is an
important warning: the expansion in `(κ̂ − κ)` is *not* uniform near `c = 0`, and the theorem should
be stated with `c` bounded away from 0, or with the cube-root scaling made explicit. (c) and (d) are
harder but use standard technology.

**Search process and confidence that it is open.** Searched: Google/Bing via WebSearch on ~8 distinct
phrasings ("regret", "sample complexity", "plug-in estimator", "break-even data requirement",
"estimation error propagation", "out-of-sample degradation theorem" × OU/pairs trading/statistical
arbitrage); arXiv full-text API on `abs:"statistical arbitrage"`, `abs:cointegration ∧ cat:q-fin`,
`abs:"mean reversion" ∧ abs:"optimal stopping"`. Read in full the only two papers that come close:
**Holý & Černý (2022)** — which studies mis-specification but only as deterministic comparative
statics on the efficient frontier, with Assumption 4 explicitly disclaiming estimation error — and
**Boguslavskaya–Boguslavsky–Muravey (2020)** §7, which gives closed-form wealth moments under
*mis-specified* (fixed, not estimated) reversion rates. Neither has an estimator, a distribution, a
rate, or a break-even. **Confidence that (a),(b),(d) are open: high (~0.85).** For (c) the minimax
apparatus for *estimating* `κ` certainly exists, so the novelty is entirely in the loss function;
**confidence: moderate (~0.7).**

### OP2 — A fundamental theorem for statistical 𝒢-arbitrage in incomplete markets

**Problem.** Characterise `NSA(𝒢)` in an incomplete market. Precisely: let `S` be a locally bounded
semimartingale satisfying NFLVR, `M^e` its set of equivalent local martingale measures, and
`𝒢 ⊆ F_T` a σ-algebra. Rein–Rüschendorf–Schmidt prove
`∃Q ∈ M^e with dQ/dP ∈ 𝒢  ⟹  NSA(𝒢)`, prove the converse when `|M^e| = 1`, and refute the converse
in general. Find the correct dual object. The natural conjecture, by analogy with
Delbaen–Schachermayer's passage from martingale to *separating/σ-martingale* measures:

> **Conjecture.** `NSA(𝒢)` holds **iff** there exists a **separating** measure (equivalently, an
> element of a suitable closure `M̄` of `M^e` in the `σ(L¹,L^∞)` or Fatou sense) whose density has a
> 𝒢-measurable version.

Equivalently, via RRS Prop. 4.6, characterise when the convex set
`SA(𝒢) = {X ∈ L¹(P) : sup_{Q∈M^e} E_Q[X] ≤ 0, E_P[X|𝒢] ≥ 0, E_P[X] > 0}` is empty. This is a
bipolar/Kreps–Yan separation problem between the cone `C_𝒢 = {X : E_P[X|𝒢] ≥ 0}` and the
superhedging cone; the obstruction to a naive separation argument is exactly that `C_𝒢` is not
`σ(L¹,L^∞)`-closed without extra integrability. Sub-problems worth doing first, in order:
*(i)* finite `Ω` — settle it completely and read off which geometric feature of `M^e` the trinomial
counterexample violates;
*(ii)* finite `Ω`, `𝒢` generated by a finite partition of terminal states — a linear-programming
duality with an explicit dual variable;
*(iii)* the continuous-time diffusion case with a stochastic-volatility incompleteness, where
Example 4.4's criterion (`a_t/b_t` constant) should generalise to a statement about the *set* of
market-price-of-risk processes.

**Why it matters for trading.** Example 4.4 already gives the complete-market answer in a form a
trader can use: **a time-varying Sharpe ratio is exactly what creates statistical arbitrage.** The
incomplete case is the real case (multiple assets, stochastic volatility, jumps), and the answer
would say which *structural* features of a market model do and do not create conditional-mean
profitability — i.e. whether a given modelling choice has smuggled in a fake edge.

**Why it is tractable.** The problem is finite-dimensional in case (i), the counterexample is
explicit and small (6 states, 2 periods), and the whole machinery (Kreps–Yan, Delbaen–Schachermayer
closure arguments, Bouchard–Nutz for non-dominated settings) is standard. The Kassberger–Liebmann
witness `X = E[Z|𝒢]/Z − 1` is an explicit candidate arbitrage that must be *shown not to be
hedgeable* in the counterexample — a concrete handle.

**Search process and confidence.** Read RRS (2021) in full (arXiv:1907.09218 §§1–5); read
Neufeld–Sester–Yin (2024) in full including its literature review of this exact question; searched
arXiv `abs:"generalized statistical arbitrage"`, `abs:"asymptotic arbitrage"`, and the
Cuchiero–Klein–Teichmann/Köstenberger–Schmidt line through 2026. No paper claims the general
converse. RRS themselves frame the failure of the converse as "one motivation of our work" and stop
at sufficient conditions. **Confidence that it is open: high (~0.9).**

### OP3 — Optimal convergence trading with cointegration *and* collateral

**Problem.** Merge Liu–Timmermann (2013) with Liu–Longstaff (2004). Two cointegrated risky assets
plus the market index, as in Liu–Timmermann eqs (2)–(3) with error-correction loadings `(λ₁, λ₂)`
and spread `dx = −λ_x x dt + b_x dZ_x`; CRRA (or log) utility over terminal wealth; **plus** a
Liu–Longstaff collateral constraint `W_t ≥ Δ(|φ₁ₜ| + |φ₂ₜ|)W_t` (or in units,
`W_t ≥ Δ|N_t|`). Establish:
*(a)* Existence/uniqueness of a viscosity solution to the constrained HJB and a **verification
theorem** (Angoshtari's argument for the unconstrained case does not transfer — the constrained
problem's Hamiltonian is not smooth).
*(b)* The **sharp well-posedness condition** replacing Angoshtari's Condition 5.1 — does the
collateral constraint *restore* well-posedness for risk-aversion values where the unconstrained
problem is `I`-unstable? (Conjecture: yes, and the boundary should be describable.)
*(c)* Does Angoshtari's equivalence survive? I.e. is "optimal strategy is market-neutral" still
equivalent to well-posedness under collateral?
*(d)* The **underinvestment region**: characterise `{(x, t) : constraint slack at the optimum}`.
Liu–Longstaff prove slackness for a Brownian bridge and log utility (their eq. (17)); the OU
analogue is unknown, and is the quantitatively interesting object because it says *how much of your
allowed leverage a correctly-behaved arbitrageur should decline to use*.
*(e)* Correlate funding shocks with the spread (Liu–Timmermann's own stated concern: funding risk is
"greatest in bad states… correlated with the arbitrage opportunities") by letting `Δ = Δ(x)` be
increasing in `|x|`, and show the sign of the effect on the optimal position.

**Why it matters.** This is the model of the trade practitioners actually run. Liu–Timmermann's
Corollary 1 (short both legs at short horizons) and Angoshtari's market-neutrality theorem are both
derived *without* funding constraints; if the constrained answer differs, the standard
"delta-neutral" prescription needs revisiting for leveraged books.

**Why it is tractable.** Both parent problems are solved in closed or semi-closed form; the
constrained problem is a standard singular/constrained control problem in two state variables
`(x, t)` after homogeneity reduction in `W`; and Liu–Longstaff already did the log-utility,
one-state-variable version, so there is a limiting case to check against.

**Search process and confidence.** Both parent papers read in full. Searched for follow-ups
("optimal convergence trade + funding/margin/collateral constraint", "cointegration + collateral +
stochastic control", citations of Liu–Timmermann via search). Found Angoshtari (2016) — well-posedness
and verification *without* constraints; Tourin–Yan and Chiu–Wong extensions — mean-variance, also
unconstrained; nothing with a collateral constraint. Liu–Timmermann's §8 states it as an open
research topic and, ~13 years later, nothing found closes it. **Confidence that it is open:
moderately high (~0.8)** — the qualifier is that a small applied literature I may not have reached
imposes leverage caps numerically; but no *theorem* was found.

### OP4 — Endogenous mean reversion: an equilibrium capacity theorem for stat-arb

**Problem.** Construct and solve the model that the "crowding/capacity" literature keeps describing
verbally. Concretely: a continuum (or `N`) of stat-arb traders with total capital `V`, each trading a
common spread with temporary and permanent impact, each solving a Bertram/Leung–Li threshold problem;
close the loop by letting the *realised* spread dynamics be the exogenous fundamental OU plus the
aggregate impact of arbitrageur order flow, i.e.

    dX_t = κ₀(μ − X_t) dt + σ₀ dW_t − γ d(aggregate position)_t ,

and look for a fixed point in which the equilibrium spread is again OU with parameters `(κ(V), σ(V))`
and each trader's threshold policy is optimal against those parameters. Establish:
*(a)* Existence and uniqueness of the fixed point (mean-field-game formulation; the natural tool is
the Neuman–Voß machinery for aggregated transient impact, §1.2.3).
*(b)* The **capacity theorem**: `Π̃*(κ(V), σ(V), c̃)·V` — total industry profit — is single-peaked in
`V`, with an explicit `V_max`. Determine whether the mechanism matches Kondor's
comparative static (gap ↓ *and* half-life ↑ as capital rises), which in this parametrisation is
`σ(V) ↓` and `κ(V) ↓` simultaneously.
*(c)* **Multi-asset / contagion version** — Kondor's own stated next step. With `d` spreads sharing a
common pool of capital and a shared collateral constraint, show that a shock to one spread widens the
others (the theorem behind Cont–Wagalath's endogenous correlation, but generated by *optimal timing*
rather than by mechanical deleveraging).

**Why it matters.** It converts "alpha decay" and "capacity" from folklore into a computable number,
and it tells a trader the one thing the single-agent theory cannot: whether the `κ` you estimated is
a structural parameter or a crowding-dependent one that will move against you as you scale.

**Why it is tractable *in parts*.** (b) with `κ(V), σ(V)` posited exogenously is a one-afternoon
calculation given §1.1.1. (a) is a real MFG existence problem but with a very favourable structure
(linear-quadratic impact, threshold policies, ergodic criterion). (c) is hardest.

**Search process and confidence.** Read Kondor (2009) in full including §VI; checked Kondor–Vayanos
(2019) and Gromb–Vayanos (2018) abstracts and found neither implements Kondor's timing mechanism
multi-asset; searched for MFG/N-player formulations of stat-arb crowding (found Neuman–Voß 2023 for
*execution* with signals, and Cont–Wagalath for mechanical deleveraging, but not for endogenous
spread mean-reversion). **Confidence that the exact fixed-point formulation is open: moderate
(~0.7)** — this is the problem I would most expect to have a partial answer buried in an economics
working paper I did not reach.

### Secondary list: open problems posed by their own authors (recorded, not claimed)

- **Larsson & Ruf (2021), §6:** the critical horizon `T*` for relative arbitrage in
  `G₁`-sufficiently-volatile markets (`G₁` = entropy), i.e. under the original Fernholz–Karatzas
  condition; they conjecture new geometric flows appear. Also: numerical bounds on `T*` for `d > 3`
  via explicit sub/supersolutions of `F(∇u,∇²u)=1`.
- **Holý & Černý (2022), §5.3 and §6:** a full analysis of cointegration-vector (`η`) mis-specification
  — when does it produce non-stationarity and unbounded loss, and at what rate does `E[T_i] → ∞`?
  Also: Bertram-type optimisation under alternative risk measures and multiple simultaneous risk
  constraints.
- **Li & Papanicolaou (2022):** the *sharp* (necessary-and-sufficient) stability condition for the
  multi-asset cointegrated HJB, extending Angoshtari's `d=2` result.

### Ranking

| # | Problem | Tractability | Payoff if solved | Combined |
|---|---|---|---|---|
| **OP1** | Break-even data-span theorem (a,b,d) | **High** — all ingredients closed-form and verified here | **Very high** — answers the field's most-asked practical question and reframes "costs killed the edge" | **1st** |
| OP2 | FTAP for statistical 𝒢-arbitrage, incomplete markets | Medium-high — finite-`Ω` case is small and explicit; general case is a real closure problem | High (theoretical), medium (trading) — says which model features manufacture fake edges | 2nd |
| OP3 | Cointegration + collateral optimal control | Medium — two solved parents, one hard constrained HJB | High — this is the model practitioners actually run | 3rd |
| OP4 | Endogenous mean reversion / capacity | Low-medium — (b) easy, (a) a genuine MFG, (c) hard | Very high if fully solved; partial results still useful | 4th |

### Top recommendation: **OP1(a)+(b), then OP1(d)**

Reasoning:

1. **It is the only one of the four where I can already see the whole proof.** The oracle side is
   fully explicit and verified here (§1.1.1): `E[T](a) = 4√π e^{a²/2}F(a/√2)` (Bertram's published
   `erfi` formula, re-derived from his series as a cross-check), the optimal threshold as the unique
   root of the strictly increasing `c = 2a − 2√2 F(a/√2)`, and `Π*(c) = √(2/π)e^{−a*(c)²/2}` exactly.
   The estimation side is equally explicit: OU Fisher information `T/(2κ)` and the `O(1/T)` upward
   bias, both confirmed by independent simulation. Part (a) is then a delta-method expansion on a
   composition of closed-form functions — no implicitly-defined optimiser to differentiate through.
2. **It resolves a genuine methodological confusion** — §1.1.1 shows that in a correctly specified
   OU model no finite transaction cost ever eliminates the edge, so every published claim of the form
   "costs kill this strategy" is misattributed. Producing the correct attribution (data span, not
   cost) is itself a publishable correction, independent of the quantitative theorem.
3. **It is the one that pays back immediately into the applied side of this research programme.**
   The `xauusd_system` project's Phase 1/2 conclusion — a measured edge that does not survive
   realistic costs — is exactly an instance of the mis-attribution above. `T*(κ, σ, c̃)` would turn
   "pause trading" into a quantitative statement about how much more data, or how much lower a cost
   level, would be required; and OP1(d) would price the multi-symbol search that project has been
   running (5–7 instruments × 7 years) against its break-even universe size.
4. **It fails gracefully.** If the `1/T` expansion turns out not to be uniform, the honest partial
   result — "here is the leading correction, here is the regime where it is valid, here is the
   obstruction" — is still a complete, usable answer, which is the outcome standard this repo
   operates under.

---

## 5. Core reading list

**Cointegration / OU optimal control:** Elliott, van der Hoek & Malcolm (2005) *Quant. Finance* 5(3)
271–276; Bertram (2010) *Physica A* 389(11) 2234–2243; Baviera & Baldi (2018) *Energy Economics*
(arXiv:1706.07021); Ekström, Lindberg & Tysk (2011); Zervos,
Johnson & Alazemi (2013) *Math. Finance* 23(3) 560–578; Leung & Li (2015) *IJTAF* 18(3)
(arXiv:1411.5062) and their book *Optimal Mean Reversion Trading* (World Scientific 2016);
Song & Zhang (arXiv:1302.6120); Xing (arXiv:1911.10450); Holý & Černý (2022) *CEJOR* 30(2) 667–682
(arXiv:2102.04160); Lipton & López de Prado (arXiv:2003.10502).
**Dynamic portfolio choice:** Jurek & Yang (2007); Liu & Timmermann (2013) *RFS* 26(4) 1048–1086;
Angoshtari (arXiv:1608.08268); Boguslavskaya, Boguslavsky & Muravey (arXiv:2009.09816);
Li & Papanicolaou (arXiv:1908.02164); Bergault, Drissi & Guéant (arXiv:2103.13773).
**Convergence-trading risk:** Shleifer & Vishny (1997) *JF* 52(1); Xiong (2001) *JFE* 62(2);
Gromb & Vayanos (2002) *JFE* 66(2–3) 361–407 and (2018) *JF* 73(4) 1713–1750; Liu & Longstaff (2004)
*RFS* 17(3) 611–641; Brunnermeier & Pedersen (2009) *RFS* 22(6); Kondor (2009) *JF* 64(2) 631–655;
Kondor & Vayanos (2019) *JF* 74(3); Cont & Wagalath (2013, 2016); Neuman & Voß (2023) *Math. Finance*
(arXiv:2106.09267).
**Formal statistical-arbitrage theory:** Bondarenko (2003) *RFS* 16(3) 875–919; Hogan, Jarrow, Teo &
Warachka (2004) *JFE* 73(3) 525–565; Jarrow, Teo, Tse & Warachka (2012) *J. Financial Markets* 15(1)
47–80; Göncü (2015) *Quant. Finance* 15(9) 1489–1499; Kassberger & Liebmann (2017) *Math. Financ.
Econ.* 11(2) 241–262; **Rein, Rüschendorf & Schmidt (2021) *Math. Finance* 31(2) 563–594
(arXiv:1907.09218) — the single most important paper in this section**; Lütkebohmert & Sester (2021)
*Quant. Finance* 21(3) 379–402; Neufeld, Sester & Yin (2024) *SIAM J. Fin. Math.* (arXiv:2203.03179).
**Large-market asymptotic arbitrage:** Kabanov & Kramkov (1994, 1998); Klein (2000, 2007);
Rokhlin (math/0702849); Klein, Lépinette & Ostafe (2014) *Finance & Stochastics* 18
(arXiv:1211.0443); Cuchiero, Klein & Teichmann (arXiv:1412.7562, arXiv:1705.02087);
Cuchiero, Klein, Köstenberger & Schmidt (arXiv:2504.06686).
**Relative arbitrage / SPT:** Fernholz (2002); Fernholz & Karatzas (2005, 2009); Fernholz, Karatzas &
Kardaras (2005) *Finance & Stochastics* 9(1); Banner & Fernholz (2008); Fernholz, Karatzas & Ruf
(2018) *AAP* 28(1) 378–417 (arXiv:1608.06121); Larsson & Ruf (2021) *Math. Finance* 31 and
Larsson & Ruf (2020) on the minimum curvature flow; Karatzas & Ruf (2017); Ruf & Xie (2020)
*SIAM J. Fin. Math.* 11(3).
**Estimation:** Yu (2012) *J. Econometrics* 169(1) 114–122; Tang & Chen (2009); Yeo & Papanicolaou
(2017).
**Empirics:** Gatev, Goetzmann & Rouwenhorst (2006) *RFS* 19(3) 797–827; Khandani & Lo (2007, 2011);
Do & Faff (2010) *FAJ* 66(4); Avellaneda & Lee (2010) *Quant. Finance* 10(7) 761–782; Rad, Low & Faff
(2016) *Quant. Finance* 16(10); Krauss (2017) *J. Econ. Surveys* 31(2) 513–545; Guijarro-Ordonez,
Pelger & Zanotti (arXiv:2106.04028); Li & Papanicolaou (arXiv:2410.06568).

---

## 6. Bottom line for this project

1. **The single-agent optimal-control layer is essentially solved and should be treated as
   infrastructure, not as research.** Entry/exit timing (Leung–Li), sequential switching
   (Zervos–Johnson–Alazemi), ergodic thresholds (Bertram), CRRA portfolio choice with cointegration
   (Liu–Timmermann + Angoshtari's well-posedness and verification), multi-asset execution
   (Bergault–Drissi–Guéant). If a stat-arb system is not at least as good as these, the problem is
   implementation, not theory.
2. **The binding constraint is statistical, not control-theoretic.** Costs alone never kill an
   exactly-known OU edge (VERIFIED-HERE: `Π*(c) = √(2/π)e^{−a*(c)²/2} > 0` for all finite `c`, an
   exact identity, decaying only like `e^{−c²/8}`). What kills it is that `κ` is estimable only at
   rate `T^{-1/2}` in *calendar span*, is biased *upward*, and enters every part of the policy —
   thresholds, believed profit rate, and standardised cost — with the errors compounding in the same
   adverse direction. This layer has essentially no theory. **That is OP1 and it is the recommended
   target.**
   *Corollary worth remembering separately:* the frictionless rate is `σ√(κ/π)` and the leading cost
   penalty is `∝ c^{2/3}`, so cost sensitivity is *concave* — the first basis point of cost is far
   more damaging than the tenth.
3. **The equilibrium layer explains why a real edge loses money, and its two mechanisms are
   distinct.** Liu–Longstaff: collateral makes an arbitrage risky and *optimal* behaviour produces
   large interim losses. Kondor: even with slack constraints and no shock, optimal *timing* of
   capital forces the gap to widen. Both are theorems; neither is a spiral story. Any risk model for
   a convergence trade that does not reproduce left-skewed returns and a positive liquidity beta is
   mis-specified.
4. **The formal no-statistical-arbitrage layer is less complete than it looks.** Bondarenko's
   equivalence is only valid in complete markets; the general characterisation is open (OP2). The one
   fully general and trading-usable statement available today is Rein–Rüschendorf–Schmidt's Example
   4.4: **a non-constant market price of risk is exactly what creates statistical arbitrage** in a
   complete diffusion market.
5. **Relative arbitrage (SPT) is the most mathematically mature adjacent area and is worth importing
   from.** It is the one place where "can you beat the benchmark, and in how long?" is answered by a
   sharp theorem (`T* = √3/(2π)` for `d=3`), and where the effect of proportional costs on the answer
   is already an active question.
6. **Do not conflate the three "statistical arbitrage" notions** (Bondarenko-conditional,
   HJTW-asymptotic, large-market-asymptotic). They are different conditions, none implies another,
   and published work crosses between them freely.

---

### Artefacts produced while writing this survey

- `research/problem7_statarb/ou_fisher_check.py` — exact-discretisation OU simulation + exact AR(1)
  MLE, 4000 replications per cell, confirming `sd(κ̂) ≈ √(2κ/T)` and `bias ≈ +2/T`, both essentially
  flat in sampling frequency at fixed calendar span (§1.1.5 table).
- `research/problem7_statarb/bertram_check.py` (+ `bertram_check_results.json`) — independent
  implementation of Bertram's `E[T]` first-passage series; reproduces Holý–Černý Fig. 3; confirms
  `Π(0) = √(2/π)` to 1.3·10⁻¹³; and establishes the three closed forms of §1.1.1 —
  `E[T](a) = 4√π e^{a²/2}F(a/√2)`, `c = 2a* − 2√2 F(a*/√2)`, `Π*(c) = √(2/π)e^{−a*(c)²/2}` — each
  agreeing with the series to ≤ 1.6·10⁻¹⁴, together with the small-cost `a*(c) ~ (3c/2)^{1/3}` and
  large-cost `a*(c) → (c+√(c²+16))/4` limits.

**Status of the §1.1.1 closed forms: verified numerically here, NOT independently adversarially
reviewed, and NOT claimed as new.** A literature check was run *after* deriving them and it
immediately demoted (A): the `erfi` form of Bertram's expected trade length is Bertram's own
published formula and also appears in Baviera–Baldi (2018). (B) and (C) are one-line consequences of
(A) that I could not find stated in any secondary source I read, but Bertram (2010) is paywalled and
its abstract claims an "exact analytic solution" for the expected-return optimum, so **priority is
unresolved**. By this repo's standard the derivations should also be re-done by a separate
adversarial pass. None of this affects their use in OP1, which needs only that they are correct —
which the ≤ 1.6·10⁻¹⁴ agreement with the independent series evaluation establishes.
