# Survey area #9 — five new candidate areas, market-dynamics mathematics

*Branch `survey/area9-jump-tail-network-options-amm-orderbook`. Written 2026-08-13, after every
applied thread this project had tried through problem 10 closed — ten of eleven with a rigorous
negative (NO-GO / no-live-edge / null), one (problem 7, statistical arbitrage) with a real,
adversarially-verified theorem that turned out not to be testable at real-world scale. This survey
follows the same discipline as the original 5-area survey and the problem-7/8/9/10 surveys that
followed it: literature-grounded, proven/empirical/conjectured tagging, ranked by tractability,
checked against real data feasibility for this account before any experiment is proposed.*

**Method.** Five parallel, independently-researched surveys (one per candidate area), each required
to (a) read this repo's `ROADMAP.md` and every prior survey paper in full before writing anything,
so as not to duplicate ground already covered by problems 1–10; (b) tag every claim
PROVEN / EMPIRICALLY ROBUST / CONJECTURED against a real, checked citation; (c) name the sharpest
open, checkable mathematical problem(s) in the area, and explicitly argue why each is distinct from
this repo's existing closed problems; (d) assess data feasibility for *this account specifically*
(what infrastructure already exists, what would need to be built, at what real cost); (e) give an
honest STRONG_CANDIDATE / WEAK_CANDIDATE / NOT_RECOMMENDED verdict. A sixth agent then synthesized
and ranked all five, instructed to treat data feasibility as a hard constraint, not a soft one, and
to say plainly if none cleared the bar.

**Areas already covered by problems 1–10 (not re-surveyed here):** microstructure/price formation
(problem 1, horizon structure vs. real order flow), rough volatility (problems 2 and 6, Hawkes
exponent gap and Volterra pathwise uniqueness), market efficiency/predictability and multi-agent
statistical mechanics (problems 3 and 5), Kyle–Back information/adverse-selection (problem 4),
statistical arbitrage / OU mean reversion (problem 7), synthetic market generation / quantum
Boltzmann machines (problem 8), quantum amplitude estimation (problem 9), and five more
quantum-computing paradigms (problem 10). Applied spin-offs already closed: futures-roll calendar
spreads, horizon-structure vs. real order flow, crypto perpetual-funding adverse selection,
low-cap order-flow, execution-cost/spread modeling (which also found and fixed a real
high/close data-swap bug in the sibling trading repo), rough-vol forecasting, crypto regime
dichotomy.

---

## Verdict, stated first

| rank | area | data feasibility | recommendation |
|---|---|---|---|
| **1** | **Jump-diffusion / extreme-value tail-risk theory** | `ready_now` — existing FX/XAUUSD/crypto tick data, zero new infra | **STRONG_CANDIDATE — selected** |
| 2 | Cross-asset network / lead-lag / contagion structure | `buildable_reasonable_effort` | STRONG_CANDIDATE |
| 3 | Options-implied information / vol-surface dynamics | `buildable_reasonable_effort` (crypto-first; XAUUSD/FX options are a real, paid, unbudgeted cost) | STRONG_CANDIDATE |
| 4 | AMM / DEX market microstructure (LVR, MEV) | `buildable_reasonable_effort` | STRONG_CANDIDATE |
| 5 | Limit-order-book depth / queue-reactive models | `major_new_infrastructure_needed` — this account's actual traded instrument (retail XAUUSD/FX) has no public LOB to observe at all | **NOT_RECOMMENDED** |

**Winner: jump-diffusion / extreme-value tail-risk theory for FX and crypto returns.** Four of five
areas cleared the house bar (a real proven core, a genuinely open and checkable problem, a plausible
trading-relevant implication, feasible data) — a notably stronger crop than problem 10's five
quantum candidates, all of which were killed on survey alone. The winner is picked not because its
open problem is uniquely deep, but because it is the only one `ready_now` on data (no new pipeline
needed — this project has been burned once already, in problem 7, by an options/derivatives-style
data gap it did not budget for) and because its proven core is the most classical and
lowest-citation-risk of the five (Barndorff-Nielsen–Shephard, Pickands–Balkema–de Haan,
Hsing/Drees, Sibuya/Ledford–Tawn — all decades-old, top-journal results, independently re-checked
against primary or near-primary sources here). Uniquely among the five, it also names a concrete,
*already-existing* gap in the sibling `xauusd_system` trading repo's own live risk-management code
— checkable today, independent of whether the open mathematics below is ever resolved.

---

## 1. Jump-diffusion / extreme-value tail-risk theory (WINNER)

### 1.1 What is actually PROVEN

**Jump-vs-volatility identification.** Barndorff-Nielsen & Shephard (BNS), *J. Financial
Econometrics* 2(1), 2004: bipower variation `BV_t = (π/2)Σ|r_i||r_{i+1}| →_p ∫σ²ds` even with
finite-activity jumps, while realized variance `RV_t →_p ∫σ²ds + Σ(Δjumps)²` — the gap `RV−BV`
consistently isolates the jump contribution. BNS, *J. Financial Econometrics* 4(1), 2006: the joint
CLT for `(RV,BV)` under the null of no jumps, giving known-asymptotics ratio/log/adjusted test
statistics for a general Itô semimartingale with stochastic volatility (possibly with leverage) —
this is the exact "genuine jump vs. high volatility" theorem. Mancini, *Scand. J. Statist.* 36(2),
2009: a pathwise threshold estimator separating jump times from diffusive increments, valid even
under infinite-activity Lévy jumps. Aït-Sahalia & Jacod, *Ann. Statist.* 37(1), 2009: a ratio
statistic valid for any Itô semimartingale, robust to the Blumenthal–Getoor jump-activity index.

**Peaks-over-threshold foundations.** Pickands (1975) and Balkema–de Haan (1974), independently:
the Pickands–Balkema–de Haan theorem — `F` is in the max-domain of attraction of a GEV iff the
conditional excess distribution over a threshold converges to a Generalized Pareto Distribution.
A genuine iff characterization, not a heuristic. Smith, *Biometrika* 72(1), 1985: consistency and
asymptotic normality of the GPD MLE for shape `ξ>−1/2`.

**Hill-estimator theory under dependence** — the exact machinery the open problem below needs.
Hsing, *Ann. Statist.* 19(3), 1991: consistency and a CLT for the Hill estimator under strongly
mixing stationary sequences. Resnick & Stărică, *Ann. Appl. Probab.* 8(4), 1998: consistency for
general stationary sequences including ARCH-type processes. Drees, *Ann. Appl. Probab.* 10(4), 2000:
a functional CLT for the tail empirical process under β-mixing, giving Hill-estimator asymptotic
normality with a long-run-variance correction (not the naive iid variance `1/k`) whenever extremes
cluster. Leadbetter (1983) defines the extremal index `θ∈(0,1]` that measures exactly this
clustering.

**Multivariate extreme value theory / tail dependence.** Sibuya, *Ann. Inst. Statist. Math.* 11,
1960: for bivariate Gaussian (or elliptical, correlation `<1`) vectors the tail dependence
coefficient is **exactly 0** — asymptotic tail independence despite arbitrary bulk correlation.
This is the theorem that makes a covariance/Gaussian-copula risk model provably blind to correlated
crash risk (the mechanism behind the Gaussian-copula CDO mispricing critique). Ledford & Tawn,
*Biometrika* 83(1), 1996: the coefficient of tail dependence `η∈(0,1]` refines the binary Sibuya
dichotomy — `P(X>t,Y>t) ~ L(t)t^{−1/η}`; `η=1` (non-vanishing slowly-varying limit) = asymptotic
dependence, `η<1` = asymptotic independence with residual dependence strength `η`. Basrak & Segers,
*Stoch. Proc. Appl.* 119(4), 2009: extend multivariate regular variation to stationary time series
via the spectral tail process. Rootzén & Tajvidi, *Bernoulli* 12(5), 2006: the multivariate
generalized Pareto distribution.

**Explicit jump-diffusion model classes with proven closed-form structure.** Duffie, Pan & Singleton,
*Econometrica* 68(6), 2000: affine jump-diffusions with state-dependent (not Hawkes-self-exciting)
jump intensity `λ_t = λ_0+λ_1 V_t` admit closed-form transforms. Aït-Sahalia, Cacho-Diaz & Laeven,
*J. Financial Economics* 117(3), 2015: mutually-exciting (Hawkes-type) compound-jump processes for
cross-market contagion, closed-form moment/covariance structure, stationarity condition on the
excitation matrix's spectral radius.

**Genuinely new (2023–2025) probabilistic ground, checked to abstract depth only — full-PDF reading
is a prerequisite before any attempt, not yet done.** arXiv:2503.01004 (2025): multivariate hidden
regular variation for heavy-tailed Hawkes cluster sizes. arXiv:2311.02655 (2023): second-order
regular variation and second-order approximation of Hawkes processes. arXiv:2311.11730 (2023):
subcritical (spectral radius `<1`) multivariate Hawkes processes are geometrically β-mixing. None
of the three addresses statistical estimation (Hill/POT consistency, threshold selection).

### 1.2 EMPIRICALLY ROBUST but not derived from first principles

Power-law-like decay of unconditional FX/equity/crypto return tails (Hill indices typically 3–5) is
one of the most replicated stylized facts in empirical finance (Longin 1996, 2005). GARCH-driven
volatility clustering filtered by a two-stage "fit GARCH, apply POT to standardized residuals"
procedure (McNeil & Frey, *J. Empirical Finance* 2000) is the industry-standard approach — but it
*assumes* near-iid residuals, exactly what self-exciting jump clustering (as opposed to
volatility-modulated jump arrival) would violate. Empirically, most FX/equity/crypto asset pairs
show Ledford–Tawn asymptotic independence (`η<1`) rather than clean dependence or independence — an
intermediate regime a Gaussian/linear-correlation risk model is provably blind to.

### 1.3 CONJECTURED / heuristic

Whether real FX/crypto/XAU jump clustering is *genuine* self-exciting jump-intensity behavior
(Hawkes-type `λ_t` responding to jump arrivals) versus an *epiphenomenon* of ordinary GARCH/SV
volatility clustering merely modulating jump-arrival rate is not settled by any rigorous
distinguishing test found here. Optimal POT threshold selection remains an actively-debated,
heuristic area in practice (Scarrott & MacDonald, *REVSTAT* 2012) despite an asymptotic
second-order theory that in principle pins the MSE-optimal rate.

### 1.4 Sharpest open problems, ranked by tractability

1. **(HIGH tractability, selected for attempt.)** Build the statistical estimation layer
   (Hill/POT consistency, asymptotic normality, explicit "effective extremal index") for the far
   tail of a *stationary* (subcritical) heavy-tailed self-exciting jump-diffusion, combining three
   separately-proven pieces that have never been combined: (i) subcritical multivariate Hawkes
   processes are geometrically β-mixing (arXiv:2311.11730); (ii) the cluster-size tail is
   characterized via multivariate hidden regular variation (arXiv:2503.01004) and second-order
   regular variation (arXiv:2311.02655); (iii) Hill/POT consistency and CLTs under exactly this
   kind of β-mixing are already proven (Hsing 1991; Drees 2000; Resnick–Stărică 1998). Open task:
   derive the explicit extremal-index-type correction as a function of the Hawkes branching ratio
   and jump-mark tail index, and check whether the mixing rate in (i) actually satisfies the rate
   conditions (ii)/(iii) require. **Distinct from problem 2**: problem 2 studies the *critical*
   scaling limit (branching ratio → 1) of Hawkes intensity, a functional-weak-convergence question
   about pathwise roughness; this is a *stationary/subcritical* far-tail question about rare events
   in the process's stationary output, using entirely different machinery (regular variation,
   extremal index, mixing-based CLTs).
2. **(MEDIUM.)** Derive (or determine there is no closed form for) the bivariate/multivariate tail
   dependence coefficient for the Aït-Sahalia–Cacho-Diaz–Laeven mutually-exciting contagion model,
   as an explicit function of the excitation matrix and jump-mark distribution. The contagion
   literature has closed-form first/second moments but no closed-form *extreme-tail* dependence
   coefficient — a different, higher-order object moment matching cannot supply.
3. **(LOW.)** A rigorous nonparametric test, with known asymptotic null distribution in the
   BNS/Aït-Sahalia–Jacod tradition, distinguishing genuine self-exciting jump clustering from
   ordinary GARCH/SV-modulated jump arrival. Lower tractability is honest, not conservative: no
   direct literature gap was confirmed here beyond an abstract-level search.

### 1.5 Trading-relevant implication — including a concrete, already-real gap

Two concrete gaps were found by inspecting the sibling `xauusd_system` repo's own live code, not
hypothesized in the abstract:

- **`research/portfolio_risk_costadjusted.py`**, which sizes the simultaneously-traded
  XAUUSD/USDJPY/GBPJPY multi-symbol portfolio, uses only the mean-variance/covariance matrix
  (Sharpe ratio, diversification ratio). By **Sibuya's theorem**, this is provably blind to
  correlated tail/crash risk whenever the true joint extreme-tail dependence between these three
  markets is nonzero — even though bulk correlation and this risk model both look identical to a
  regime with zero tail dependence. A USD-liquidity-crisis regime hitting gold and JPY-crosses
  simultaneously via correlated jump arrivals is exactly the scenario Gaussian-correlation risk
  sizing misses *by construction*, not by bad luck.
- **`research/garch_barrier_montecarlo.py`** fits a GJR-GARCH(1,1,1)-t model (purely diffusive,
  parametric-heavy-tail, no jump component) for first-passage/barrier Monte Carlo that feeds
  stop-loss distance calibration. The fitted Student-t degrees-of-freedom parameter has never been
  cross-checked against a nonparametric Hill/POT tail-index estimate on the same data, and no
  BNS-style test has ever been run to check whether the fat tails GARCH-t absorbs are diffusive
  overdispersion or genuine jumps — which would change barrier-hit probabilities in a way GARCH-t
  cannot represent.

Both are low-effort, immediately actionable **diagnostic** checks that need no new theory — they
apply already-proven classical tests to existing code and data. The genuinely new, provably-better
tail-risk-based position-sizing rule would follow only from finishing open problem 1 above (an
extremal-index/tail-dependence-based sizing rule, correctly scaled by the Hawkes branching ratio or
Ledford–Tawn `η`, rather than by raw variance) — that rule does not exist yet and is CONJECTURED,
not proven, until the math is done.

### 1.6 Data feasibility

`ready_now`. Fully buildable on data already on hand — dense Dukascopy tick/minute FX and XAUUSD
data (2003–2026), and crypto spot/perpetual data already fetched for problem 7. Sufficient sample
size for Hill/POT estimation, BNS bipower-variation jump tests (need intraday data, already
available), and multivariate tail-dependence estimation. No options/derivatives pipeline is needed
anywhere in this area — BNS/Aït-Sahalia–Jacod jump tests, Hill/POT estimation, and Ledford–Tawn tail
dependence are all built from realized high-frequency returns, not implied volatility. What is
missing is analysis code (jump-detection pipeline, GPD/Hill fitter with mixing-corrected CIs,
mutually-exciting jump-intensity MLE), not data.

### 1.7 Sources

Barndorff-Nielsen & Shephard, *J. Financial Econometrics* 2(1) 2004 and 4(1) 2006 (bipower
variation, jump tests) · Mancini, *Scand. J. Statist.* 36(2) 2009 (threshold estimation) ·
Aït-Sahalia & Jacod, *Ann. Statist.* 37(1) 2009, DOI 10.1214/07-AOS568 (jump-ratio test) · Pickands,
*Ann. Statist.* 3 1975; Balkema & de Haan, *Ann. Probab.* 2 1974 (Pickands–Balkema–de Haan) · Smith,
*Biometrika* 72(1) 1985 (GPD MLE) · Hill, *Ann. Statist.* 3(5) 1975 · Hsing, *Ann. Statist.* 19(3)
1991 · Resnick & Stărică, *Ann. Appl. Probab.* 8(4) 1998 · Drees, *Ann. Appl. Probab.* 10(4) 2000 ·
Leadbetter, *Z. Wahrsch.* 65, 1983 (extremal index) · Sibuya, *Ann. Inst. Statist. Math.* 11 1960 ·
Ledford & Tawn, *Biometrika* 83(1) 1996 · Resnick, *Heavy-Tail Phenomena*, Springer 2007 · Basrak &
Segers, *Stoch. Proc. Appl.* 119(4) 2009 · Rootzén & Tajvidi, *Bernoulli* 12(5) 2006 · Basrak,
Davis & Mikosch, *Stoch. Proc. Appl.* 99, 2002 (Kesten-renewal-equation machinery — the *same*
object this repo's problem 3 already used, flagged as such, not new ground) ·
Barndorff-Nielsen & Shephard, *JRSS-B* 63(2) 2001 · Duffie, Pan & Singleton, *Econometrica* 68(6)
2000 · Aït-Sahalia, Cacho-Diaz & Laeven, *J. Financial Economics* 117(3) 2015 · arXiv:2503.01004
(2025, abstract-level only) · arXiv:2311.02655 (2023, abstract-level only) · arXiv:2311.11730 (2023,
abstract-level only) · McNeil & Frey, *J. Empirical Finance* 7, 2000 · Scarrott & MacDonald,
*REVSTAT* 10(1) 2012 · This repo: `ROADMAP.md`, `SYNTHESIS.md`, `papers/rough_volatility_survey.md`
· Sibling repo `D:/xauusd_system`: `research/portfolio_risk_costadjusted.py`,
`research/garch_barrier_montecarlo.py` (read in full for the trading-relevant-implication gap
analysis).

---

## 2. Cross-asset network / lead-lag / contagion structure (runner-up)

Four separate proven bodies of math, none previously touched by this repo. **Lead-lag**:
Hoffmann–Rosenbaum–Yoshida (*Bernoulli* 2013): a modified Hayashi–Yoshida contrast estimator is
consistent at rate `Δ_n^{-1}`; their own Section 3.4 states plainly the model does *not* handle
microstructure noise — an author-acknowledged open gap. **Spillover networks**: the Diebold–Yilmaz
generalized-FEVD connectedness index is an exact algebraic object given a fitted VAR, but — per
Diebold & Yilmaz's own 2023 retrospective (arXiv:2211.04184, fetched and read) — no
consistency/asymptotic-distribution theory exists once the VAR itself is estimated; described
explicitly as "empirical description... with minimal assumptions." Lütkepohl (1990) proved the CLT
for the *classical* (Cholesky) FEVD; this has not been extended to the generalized version.
**Signatures**: Hambly & Lyons (*Annals of Math* 2010) prove path-signature uniqueness, a real
theorem, but not a statistical estimation result — no consistency/rate theorem was found for the
signed-Lévy-area lead-lag statistics actually used in practice (Cartea–Cucuringu–Jin 2023, a real,
citable ~20% annualized/Sharpe>3 backtest, unverified by this project's own discipline).
**Contagion**: Acemoglu–Ozdaglar–Tahbaz-Salehi (*AER* 2015) prove a genuine phase-transition
"robust-yet-fragile" theorem for debt-clearing networks — real, but for a structurally different
object (balance-sheet exposure, not variance spillover) with no known bridge and no data this
account can obtain (interbank exposure data).

**Sharpest open problems**: (i, HIGH) extend HRY's lead-lag estimator to be consistent under
microstructure noise via pre-averaging (Zhang–Mykland–Aït-Sahalia 2005); (ii, HIGH) extend
Lütkepohl's CLT to the generalized FEVD, characterizing the nonstandard/boundary asymptotics that
arise because a true zero spillover cannot be excluded a priori; (iii, MEDIUM, the trading-relevant
one) formalize whether DY-style spillover structure carries any provable information about the
asymptotic variance of an Engle–Granger cointegrating vector (hedge ratio) — plugging directly into
problem 7's own proven variance-channel constants (`g1=10.7583` for orthogonal legs) as a concrete
numeric target, either to tighten it or to prove a clean no-free-lunch negative.

**Data**: `buildable_reasonable_effort` — the DY/network study needs only a VAR fit on data already
on hand (Dukascopy multi-symbol bars, the 57-symbol Binance panel from problem 7); the noise-robust
lead-lag extension needs tick-level (not minute-bar) timestamps, a same-source engineering extension
of hours, not new infrastructure; the contagion bridge (AOT) is not realistically buildable (no
interbank exposure data anywhere accessible) and is set aside as pure theory only.

**Sources**: Hoffmann, Rosenbaum & Yoshida, *Bernoulli* 19(2) 2013 · Hambly & Lyons, *Annals of
Math* 171(1) 2010 · Gyurkó, Lyons, Kontkowski & Field, arXiv:1307.7244 · Cartea, Cucuringu & Jin,
SSRN 4599565 · Diebold & Yilmaz, *Econ. J.* 119(534) 2009, *IJF* 28(1) 2012, *J. Econometrics*
182(1) 2014, and the 2023 retrospective arXiv:2211.04184 · Pesaran & Shin, *Econ. Letters* 58(1)
1998 · Koop, Pesaran & Potter, *J. Econometrics* 74(1) 1996 · Lütkepohl, *Rev. Econ. Stat.* 72(1)
1990 (secondary-source confirmed, primary text paywalled) · Acemoglu, Ozdaglar & Tahbaz-Salehi,
*AER* 105(2) 2015 · Bai, *J. Econometrics* 122(1) 2004 (PCA/factor recovery of nonstationary panels'
common trends) · Avellaneda & Lee, *Quant. Finance* 10(7) 2010 (eigenportfolio stat-arb).

---

## 3. Options-implied information / volatility-surface dynamics

The richest primary-source-verified theorem set of the five. **Model-free variance-swap
replication**: Neuberger (1994) + Carr–Madan (1998) + Breeden–Litzenberger (1978) combine to give
the exact closed form for the fair variance-swap strike under a continuous risk-neutral price
process, with an explicit static+dynamic hedge (Martin 2017, *QJE*, Result 5, verified verbatim from
the published PDF). **Static no-arbitrage, exact and general**: Roper (2010), read in full —
Theorem 2.1: a call-price surface is free of static arbitrage *iff* it is the conditional
expectation of a nonnegative martingale; Theorem 2.9/2.15: explicit necessary-and-sufficient
conditions directly on the implied-variance surface (Durrleman's condition), used to show Gatheral's
own published SVI parameters and Avellaneda's SABR smile are *not* arbitrage-free despite satisfying
a simpler sufficient condition. **SVI/SSVI-specific**: Gatheral & Jacquier (2014), full text
verified — Theorem 4.1 (calendar-spread-free iff conditions), Theorem 4.2 (single-slice
butterfly-free iff `θφ(θ)(1+|ρ|)<4`), Remark 4.4 (an explicit power-law family globally
arbitrage-free whenever `η(1+|ρ|)≤2`). **Physical-vs-risk-neutral bridge**: Martin (2017), full text
verified — Identity (4) and the "negative correlation condition" (NCC) yield a model-free lower
bound on the equity premium, `E_t R_T − R_{f,t} ≥ SVIX²_{t→T}/R_{f,t}`, proven exactly (not
approximately) for a log-utility investor.

**Sharpest open problem (HIGH tractability, genuinely novel)**: for a rough-volatility model under
`P` (e.g. the Volterra square-root class this repo already studied in problem 6) lifted to `Q` via a
Girsanov change of measure whose kernel acts only as a bounded drift shift on the driving Brownian
motion — leaving the Volterra/fractional convolution kernel untouched — prove the `P`-a.s. and
`Q`-a.s. Hölder/scaling (roughness) exponent of the volatility path are identical almost surely
(since `P~Q` share null sets and the scaling exponent is pathwise); then characterize the class of
admissible measure changes, if any, under which the risk-neutral roughness *can* genuinely differ.
Gatheral–Jaisson–Rosenbaum explicitly defer this connection as future work; Bayer–Friz–Gatheral's
rough Bergomi model resolves it only by *positing* the same `H` under both measures, not proving it
forced. This connects directly to problems 2 and 6's already-built Hawkes/Volterra machinery without
duplicating either.

**Trading-relevant implication**: VRP-harvesting/short-variance strategies (one of the most
documented risk premia in derivatives, with well-known crash risk this repo's own convergence-risk
survey material already covers); Martin's SVIX gives a real-time, model-free, zero-estimation
crash-probability signal, portable to a crypto index today.

**Data**: `buildable_reasonable_effort`, split sharply by instrument. **Crypto (BTC/ETH via
Deribit)**: genuinely buildable — a free public REST/WebSocket API with full options order books,
DVOL implied-vol index, history back to 2018-08-13, the same class of exchange-API work already
built for problem 7. **XAUUSD/FX (this project's actual flagship instruments)**: a real,
non-trivial, currently-unbudgeted cost — gold options trade on COMEX behind paid CME DataMine
subscriptions with thin strike density (which directly worsens the discretization-error open
problem); FX options are overwhelmingly OTC with no public order book at all. A crypto-first build
is the realistic near-term path.

**Sources**: Roper (2010), full text · Gatheral & Jacquier, *Quant. Finance* 14(1) 2014, full text
· Martin, *QJE* 132(1) 2017, full text · Gatheral, Jaisson & Rosenbaum, *Quant. Finance* 2014/2018
(*Volatility is Rough*) · Britten-Jones & Neuberger, *JF* 55 2000 · Carr & Madan (1998, in
*Volatility*) · Neuberger (1994) · Breeden & Litzenberger, *J. Business* 51 1978 · Bollerslev,
Tauchen & Zhou, *RFS* 22 2009 · Carr & Wu, *RFS* 22 2009 · Bollerslev & Todorov, *JF* 66 2011 ·
Bayer, Friz & Gatheral, *Quant. Finance* 16(6) 2016 · Cont & Das, *Sankhya B* 2022/2024 · Deribit
API documentation (via Tardis.dev, CryptoDataDownload).

---

## 4. AMM / DEX market microstructure (LVR, MEV)

A genuinely rigorous, still-actively-growing theorem family with the same "closed-form-on-both-
sides" character that made problem 7 tractable. **Loss-versus-rebalancing**: Milionis, Moallemi,
Roughgarden & Zhang (arXiv:2208.06046) derive, via Itô's lemma on the CFMM's implied value function,
the exact instantaneous adverse-selection rate `LVR(P) = −(σ²P²/2)V''(P)` — a genuine "Black–Scholes
formula for AMMs": driven purely by quadratic variation and curvature, provably independent of
drift, the exact analogue of the theta-bleed of a short-gamma options book (formula cross-checked
via two independent renderings; original PDF's exact theorem numbering not independently confirmed
this pass — a real citation-confidence caveat). Milionis, Moallemi & Roughgarden extend this with
fees and Poisson block times (arXiv:2305.14604). **CFMM structure**: Angeris, Kao, Chiang, Noyes &
Chitra (arXiv:1911.03380) prove, via convex optimization, that a CFMM's post-trade price is forced
to the external reference price up to a bounded fee-set spread; Angeris, Evans, Chitra et al.
(arXiv:2103.14769) prove a genuine bijection theorem — via Fenchel conjugacy, CFMMs are exactly
static option-replicating portfolios. **MEV/auction theory**: a very recent paper
(arXiv:2603.16333, ~2026) applies the classical, rigorously-proven Milgrom–Weber (1982)
affiliated-values linkage principle to 2.2M real MEV-auction transactions, proves English/second-
price auctions strictly dominate Dutch/first-price under affiliation, quantifies the revenue gap
(14–28%), and flags an unexplained large-`N` revenue non-monotonicity as still open.

**Sharpest open problem (MEDIUM tractability)**: derive the equilibrium *division* of the LVR
extraction rate between the informed searcher (net of priority-auction rent) and the block
proposer/builder, by coupling the LVR/fee/Poisson-block model to a rigorously (non-simulation)
derived priority-auction equilibrium under affiliated private signals of realized MEV value —
extending Milgrom–Weber the way arXiv:2603.16333 has begun to, but starting from the AMM's own
closed-form extraction process. A HIGH-tractability companion problem (the exact joint optimum over
fee rate and concentrated-liquidity range width) is more mechanical: every needed ingredient already
exists in closed form, but no paper found here claims the exact joint solution — two very recent
(2025–2026) attempts are both explicitly short of it.

**Trading-relevant implication**: an LP fee-tier/range-selection break-even calculation (the AMM
analogue of problem 7's break-even-data-span question) and a rigorous ceiling on avoidable
MEV/slippage cost for routing any crypto spot order through a DEX pool instead of a CEX — directly
relevant to the crypto legs problem 7's own stat-arb tests already trade. The honest caveat, learned
directly from problem 7's own real-data rounds: a proven theorem about how much LVR/MEV *exists*
does not automatically imply a *capturable* edge for a retail-scale participant — competitive
rent-dissipation (there: crowding among stat-arb traders; here: professional block-builder
competition) can eat almost the entire theoretical edge before a small account sees any of it. The
honest framing is to crack the capture-*division* math first, then test division empirically, not
to naively backtest "be an LP" or "run a sandwich bot."

**Data**: `buildable_reasonable_effort` — pool reserves and swap events via The Graph's public
Uniswap subgraphs or direct RPC event decoding (free, no KYC); CEX reference prices already
available; MEV/auction data via free public dashboards (EigenPhi, zeromev.org) and documented
Flashbots/MEV-Boost relay APIs. A few days of engineering, comparable to or less than problem 7's
crypto-exchange ingestion work.

**Sources**: Milionis, Moallemi, Roughgarden & Zhang, arXiv:2208.06046 · Milionis, Moallemi &
Roughgarden, arXiv:2305.14604 · Angeris, Kao, Chiang, Noyes & Chitra, arXiv:1911.03380 · Angeris &
Chitra, arXiv:2003.10001 · Angeris, Evans, Chitra et al., arXiv:2103.14769 · Chung & Shi,
arXiv:2111.03151 (SODA 2023) · Daian, Goldfeder, Kell et al. (*Flash Boys 2.0*), arXiv:1904.05234 ·
Mazorra, Reynolds & Daza, arXiv:2208.13464 · arXiv:2603.16333 (~2026) · arXiv:2506.02869 (2025) ·
arXiv:2602.09887 (2026) · Zhou, Qin, Torres, Le & Gervais, arXiv:2009.14021 · Canidio & Danos,
arXiv:2301.13785 (*Management Science* 2024) · Canidio & Fritsch, arXiv:2307.02074 (AFT 2023) ·
Milgrom & Weber, *Econometrica* 50(5) 1982.

---

## 5. Limit-order-book depth / queue-reactive models — NOT RECOMMENDED

Real theorems exist and are genuinely distinct from problem 1's linear scalar order-sign object:
Cont & de Larrard (2013) prove a closed-form directional-probability formula and a heavy-traffic
diffusion limit for a level-1 queue model; Huang, Lehalle & Rosenbaum (2015) and Huang & Rosenbaum
(2017) prove ergodicity and diffusion limits for the full multi-level, state-dependent-intensity
"queue-reactive" book; Huang, Rosenbaum & Saliba (2019) prove a closed-form equilibrium book-shape
theorem from Glosten–Milgrom primitives. Xu, Gould & Howison (arXiv:1907.06230) give real, robust
empirical evidence that multi-level order-flow imbalance improves fit over level-1 alone on six
liquid Nasdaq stocks — genuinely distinct from problem 1's already-tested (NO-GO) scalar object. A
crisp open problem exists (does the diffusion limit's variance admit a closed form as a function of
a low-dimensional depth-shape statistic, or can two specifications with identical level-1 statistics
be exhibited with provably different limiting variance — attackable via quasi-birth-death
matrix-analytic theory).

**Why it is not recommended anyway**: verified by direct repo inspection, no L2/L3 order-book code
or data exists anywhere in this project or the sibling trading repo. This account's actual
live-traded instrument (retail XAUUSD/FX via MT5 brokers) is dealer/ECN-aggregated last-look quote
streams — **there is no public limit order book to observe for the traded instrument itself, even
in principle**. A genuine LOB exists one step removed in COMEX gold futures (paid CME DataMine
data) or institutional FX ECNs (four/five-figure monthly feeds, effectively inaccessible to a retail
account). Crypto L2 depth is obtainable prospectively via the same `ccxt` infrastructure already in
use, but no historical archive exists anywhere and free retail APIs do not provide retroactive
history — a genuinely new, unbudgeted vendor cost or a months-long collection project either way.
Per this project's own standing discipline, a data blocker this hard ends the candidate now rather
than after a costly build-out, exactly as happened for every quantum thread once a practical
blocker was identified even where the underlying mathematics was legitimate. The shape-sufficiency
open problem remains a legitimate target for a pure-math-only attempt (no applied test, in the
spirit of problems 3 and 6) if this project wants another closed-form theorem for its own sake, but
it should not be promoted to the applied pipeline.

**Sources**: Cont & de Larrard, *SIAM J. Financial Math.* 4(1) 2013 (arXiv:1104.4596) · Huang,
Lehalle & Rosenbaum, *JASA* 110(509) 2015 (arXiv:1312.0563) · Huang & Rosenbaum, *SIAM J. Financial
Math.* 2017 (arXiv:1505.04936) · Huang, Rosenbaum & Saliba, arXiv:1902.10743 · Xu, Gould & Howison,
arXiv:1907.06230 · Kelly & Yudovina, arXiv:1504.00579.

---

## 6. What happens next

Per the standing house rule, the winning area's open problem must be cracked mathematically —
adversarially verified — before any applied test is run. That work continues on branch
`attempts/problem11-jump-tail-risk` (see `notes/problem11_jump_tail_risk/`). The two "immediately
actionable, no new theory required" diagnostic checks against the sibling repo's live risk code
(§1.5 above) are run in parallel, since they apply already-proven classical tests rather than new,
unverified theory.
