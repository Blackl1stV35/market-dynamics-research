# Survey area #10 — five new candidate areas, market-dynamics mathematics

*Branch `survey/area10-predatory-credit-latency-rates-hedging`. Written 2026-08-15, after survey
area 9's four candidates (jump-tail-risk, network-cointegration, P/Q roughness, AMM/DEX
LVR-capture) were fully cracked, adversarially verified, and applied against real data as problems
11–14 — three real theorems confirmed (one after a serious bug was found and repaired), one
applied bridge closed honestly as data-insufficient (problem 13), one applied bridge mechanically
confirming but explicitly flagged as uninformative given current public data granularity
(problem 14). This survey follows the same discipline: literature-grounded, proven/empirical/
conjectured tagging, ranked by tractability, checked against real data feasibility for this account
before any experiment is proposed.*

**Method.** Five parallel, independently-researched surveys (one per candidate area), each required
to (a) read this repo's `ROADMAP.md` and every prior survey/problem note in full before writing
anything, so as not to duplicate ground already covered by problems 1–14; (b) tag every claim
PROVEN / EMPIRICALLY ROBUST / CONJECTURED against a real, checked citation; (c) name the sharpest
open, checkable mathematical problem(s) in the area, and explicitly argue why each is distinct from
this repo's existing closed problems; (d) assess data feasibility for *this account specifically*
(what infrastructure already exists, what would need to be built, at what real cost, verified
directly rather than assumed — per the hard lesson problem 13 and problem 14's applied bridges both
taught about wrong prior assumptions on data availability); (e) give an honest STRONG_CANDIDATE /
WEAK_CANDIDATE / NOT_RECOMMENDED verdict. A sixth agent then synthesized and ranked all five,
instructed to treat data feasibility and retail-accessibility as hard constraints, not soft ones,
and to say plainly if none cleared the bar.

**Areas already covered by problems 1–14 (not re-surveyed here):** microstructure/price formation
(problem 1), rough volatility (problems 2 and 6, plus problem 13's P/Q roughness-invariance
extension), market efficiency/predictability and multi-agent statistical mechanics (problems 3 and
5), Kyle–Back information/adverse-selection (problem 4), statistical arbitrage / OU mean reversion
(problem 7), synthetic market generation / quantum Boltzmann machines (problem 8), quantum
amplitude estimation (problem 9), five more quantum-computing paradigms (problem 10),
jump-diffusion/extreme-value tail risk (problem 11), cross-asset network/spillover/cointegration
(problem 12), options-implied volatility-surface P/Q roughness (problem 13), and AMM/DEX market
microstructure / MEV auction theory (problem 14). Also already surveyed and NOT_RECOMMENDED for
data infeasibility: limit-order-book depth / queue-reactive models.

---

## Verdict, stated first

| rank | area | data feasibility | recommendation |
|---|---|---|---|
| **1** | **Discrete-hedging error theory under rough volatility** | `ready_now` — reuses this repo's own fitted Volterra square-root simulator/params, zero new data infra | **STRONG_CANDIDATE — selected** |
| 2 | Predatory / adversarial optimal execution | `buildable_reasonable_effort` | STRONG_CANDIDATE |
| 3 | Interest-rate term-structure / multi-curve modeling | `buildable_reasonable_effort` | STRONG_CANDIDATE |
| 4 | Cross-venue latency arbitrage / "race to zero" | `buildable_reasonable_effort` | STRONG_CANDIDATE |
| 5 | Credit risk / CDS / default clustering | `buildable_reasonable_effort` (math), but **institutionally inaccessible** | **NOT_RECOMMENDED** |

**Winner: discrete-hedging error theory for options market-makers under rough volatility.** All
five areas surfaced a real proven core and at least one genuinely open, checkable problem — the
strongest crop this project has surveyed yet (stronger even than area 9's four-of-five hit rate).
The winner is picked because it is the only one rated `ready_now`: the entire numerical attack on
its sharpest open problem runs on machinery and fitted parameters already on disk (the Volterra
square-root simulator and H≈0.05–0.15 calibration from problems 2/6/13), with the one new piece of
work being analysis code (an option-repricing routine along simulated paths), not a new data
pipeline. It also produced a specific, falsifiable, self-generated conjecture — a candidate
`O(n^{1-4H})` discrete-hedging-error rate with a critical threshold at `H=1/4`, below which the
classical "rebalance more, hedge better" prescription may invert — landing squarely inside this
project's own already-calibrated volatility regime. Runner-up **predatory / adversarial optimal
execution** has arguably even higher single-item tractability (a direct, verification-style
extension of this repo's own adversarially-confirmed Theorem R from problem 5) and equally strong
self-critical honesty, but its trading-relevant path is more indirect and its data verdict sits one
tier below `ready_now`. **Credit risk / default clustering** is the one area killed outright: real,
rigorous mathematics (including a genuine credit-market analogue of problem 13's own P/Q question,
answered in the *opposite* direction), but CDS/CDX derivatives have no retail execution venue at
all under any circumstances — a harder, categorical access wall than any data-cost gap this project
has hit before, correctly overriding real math quality per this project's own standing discipline.

---

## 1. Discrete-hedging error theory under rough volatility (WINNER)

### 1.1 What is actually PROVEN

Classical, decades-deep, well-corroborated core (two 1980s/1990s primary texts are paywalled/
pre-arXiv and were not independently fetched here — flagged explicitly, corroborated instead via
multiple independent citing sources, matching this project's own citation-audit discipline):

- **Boyle & Emanuel** (*J. Financial Economics* 8(3), 1980, 259–282): for Black-Scholes delta-
  hedging rebalanced at `n` equally-spaced times, the local P&L discrepancy on each interval is
  `(1/2)Γ_i S_i²σ²Δt(Z_i²−1)`; summing gives `Var[ε_n] = O(Δt) = O(1/n)` — the textbook √n rule
  (halving the standard deviation needs 4× the rebalances).
- **Bertsimas, Kogan & Lo** (*JFE* 55(2), 2000, "When is Time Continuous?"): generalizes to any
  Markov diffusion (local/stochastic vol included), proves the √n-scaled error converges to a
  mixed-Gaussian limit, recovering Boyle-Emanuel as the Black-Scholes special case.
- **Hayashi & Mykland** (*Mathematical Finance* 15(2), 2005, 309–343): extends to general
  continuous Itô processes / multidimensional Brownian motion — the classical `O(1/n)` rate is
  proven to survive for *any* standard (non-rough, `H=1/2`) stochastic-volatility model.
- **Whalley & Wilmott** (*Mathematical Finance* 7(3), 1997, 307–324): the complementary "how often
  to rebalance" question — under proportional transaction cost `λ→0`, the asymptotically optimal
  policy is a no-transaction band of width `O(λ^{1/3})`, trading `O(λ^{2/3})` expected cost against
  tracking error.
- **Gobet & Temam** (*Finance & Stochastics* 5(3), 2001, 357–367; correction 2014) / **Fukasawa**
  (*Ann. Appl. Probab.* 21(4), 2011; *Finance & Stochastics*, 2014): for kinked payoffs (e.g.
  digitals) the equidistant-grid rate degrades to `n^{-1/4}`; Fukasawa proves a general lower bound
  for any continuous-semimartingale integrand and constructs non-uniform (Malliavin-weighted) grids
  that repair the rate back to `n^{-1/2}`.
- **Tankov & Voltchkova** (*Stoch. Proc. Appl.* 119(6), 2009): under exponential-Lévy (jump-
  diffusion) dynamics, a pure delta-hedge's error floor does *not* vanish as `n→∞` — a genuinely
  different limiting regime from the diffusion case.

**For rough volatility (`H<1/2`, this repo's own Volterra square-root/rough-Heston class from
problems 2/6/13), no proven rate for the discrete-hedging-error variance/distribution was found**,
despite a systematic multi-angle search. Two adjacent-but-distinct results must not be conflated
with it: **Fukasawa, Horvath & Tankov** (arXiv:2105.04073, 2021) prove continuous-time market
*completeness* under one-factor rough vol, with only an empirical backtest (27% RMSE reduction), no
discretization-rate theorem. **Armstrong & Ionescu** ("Gamma Hedging and Rough Paths,"
arXiv:2309.05054, *Finance & Stochastics* 2025) is the closest genuine match — a rigorous, pathwise
(rough-path, model-free) proof that discrete-time Gamma-hedging error converges to zero as
mesh→0 for price paths of finite `p`-variation, `p<3` — but requires roughness no worse than
Hölder-1/3, gives only a *qualitative* sublinear bound (no explicit power-of-`n` or power-of-`H`
rate), and treats roughness in the *traded price path* via a smooth deterministic local-vol map, not
roughness of an auxiliary stochastic-volatility factor driving Gamma as in the Volterra square-root
class. Its `p<3` threshold excludes the empirically-calibrated regime this repo's own problem 2
estimates (`H≈0.05–0.15`). A separate, easily-conflated strand — weak-convergence rate of
*simulating* a rough-vol SDE path (arXiv:2203.02943, arXiv:2203.09298) — is a completely different
object from hedging P&L tracking error, explicitly not conflated here. Garino, Nourdin & Vallois
(arXiv:2005.02621) prove asymptotic error distributions for fBm-driven Riemann sums only for
`H≥1/2` — stopping exactly at the rough boundary. Dolinsky (arXiv:2606.11393, June 2026) proves a
genuinely new large-deviations-type scaling limit for discretization error, but restricted to
classical smooth diffusions, no rough/fractional setting.

### 1.2 Empirically robust

The Black-Scholes-regime "hedging error shrinks like `1/√n`" rule is one of the most
practitioner-replicated facts in derivatives trading — but this folklore has never been checked
specifically for a rough-vol underlying. Fukasawa-Horvath-Tankov's 27% hedging-RMSE-reduction
backtest is real evidence that rough-vol-aware hedging outperforms in practice, but measures a
model-misspecification gain, not a discretization-rate law, and does not vary rebalancing frequency
`n`. Separately and only suggestively: an `H=1/4`-type critical-threshold phenomenon recurs
repeatedly in the *adjacent* rough-volatility high-frequency estimation CLT literature (e.g.
arXiv:2504.09276), a real, independently-documented structural feature of rough-vol asymptotics
generally — corroborating the *plausibility* of a similar threshold in the discrete-hedging-error
object, but not a proof transferred from one object to the other.

### 1.3 Conjectured (genuinely new, derived in this survey — NOT sourced from any paper found)

An Itô-Taylor-style heuristic local expansion, in the spirit of the classical Boyle-Emanuel
derivation: for a Delta+Vega hedge in the Fukasawa-Horvath-Tankov-completed rough-vol market
(underlying + a variance-swap-type instrument spanning forward variance, using this repo's own
Volterra square-root class), the classical `S`-gamma term contributes the unchanged `O(1/n)`
variance, but a second, rough-vol-specific term — from discretely rebalancing the Vega/variance-swap
leg against an `H`-Hölder (not semimartingale) state variable — has per-interval fluctuation of
order `Δt^{4H}` rather than `Δt²`, because `E[(ΔV)²] ~ Δt^{2H}` for `H<1/2`. Summing `n=T/Δt` such
terms gives total variance `O(n^{1-4H})` for this component: this exactly recovers Boyle-Emanuel's
`O(1/n)` at `H=1/2` (a self-consistency check), degrades for `1/4<H<1/2`, and — the sharp,
checkable, headline claim — **flips sign at the critical threshold `H=1/4`**: for `H<1/4` the naive
fixed-frequency discrete rehedging error does not vanish and may actually *grow* as `n→∞`,
qualitatively reversing the textbook "hedge more often, do better" prescription. Since this repo's
own problem 2 estimates `H≈0.05–0.15` for real FX/XAUUSD/crypto volatility, the empirically-relevant
regime sits *below* this threshold. This conjecture rests on an unverified-here assumption (that
`Γ_VV`, the second Vega-type derivative, generically inherits exactly `H`-Hölder — not better — path
regularity from `V`), which is precisely problem 6/13's own still-open lower-Hölder-regularity
question for the square-root/CIR case — the conjecture is explicitly conditional on that open item,
not independent of it. It also concerns one specific ("naive," frozen-compensator, fixed-`Δt`)
hedging strategy, not the best-achievable rate — Fukasawa's optimal-discretization program (which
repairs Gobet-Temam's degraded digital-option rate via non-uniform grids) raises the live
possibility that a smarter, Volterra-kernel-aware adaptive grid could restore a better rate even
below `H=1/4`, itself part of the open problem, not resolved either way.

### 1.4 Sharpest open problems

1. **(medium tractability)** Rigorously derive (prove or refute) the rate of `Var[ε_n]` — or the
   full scaling-limit distribution — of discrete Delta+Vega hedging error in the Volterra
   square-root / rough-Heston class as a function of `H`, for the natural fixed-`Δt` hedge.
   Conjecture: `O(n^{1-4H})`, critical threshold at `H=1/4`. Conditional on problem 6/13's own
   still-open lower-Hölder-regularity fact for `V`. Distinct from problem 13 (P/Q roughness-
   *invariance* of a fixed model under measure change, no discretization anywhere), problem 6
   (pathwise *uniqueness* of the SDE, no hedging), problem 11 (stationary-regime tail statistics of
   a jump process, not a hedged position's replication error), and the numerical-scheme weak-error
   literature (discretizes the model, not a trading strategy's P&L).
2. **(medium tractability)** Extend Armstrong & Ionescu's pathwise rough-path Gamma-hedging
   convergence theorem — proven only for `p<3` (Hölder-1/3) — down to the empirically-relevant
   `H<1/3` regime, using higher-order/branched rough-path machinery or the specific Gaussian/
   Volterra structure of rough-vol models. A direct technical extension of a specific, very recent
   (2025) theorem; no overlap with problems 1–14's own machinery.
3. **(low tractability)** Does the Whalley-Wilmott `O(λ^{1/3})` no-transaction-band asymptotic
   survive under rough vol, and if naive discretization variance can grow with `n` for `H<1/4`
   (open problem 1), does the rough-vol optimal-rebalancing problem acquire a genuine *interior*
   optimum in `n` rather than the classical monotone structure? Conditional on open problem 1;
   no direct literature gap independently confirmed beyond that.

### 1.5 Trading-relevant implication

If the `H=1/4` threshold conjecture is even directionally correct, it gives a provable (once
proven) rebalancing-frequency rule with a sharp, counter-intuitive warning: since this repo's own
problem 2 calibrations put real FX/XAUUSD/crypto volatility roughness at `H≈0.05–0.15` — below the
conjectured critical threshold — naive fixed-frequency discrete Delta+Vega rehedging of any options
exposure on these underlyings could have tracking-error variance that does *not* shrink (and may
grow) with more frequent rebalancing, directly reversing the Black-Scholes-textbook intuition
behind most practitioner hedging schedules. Checkable two ways without new data: (a) a pure
simulation test using this repo's own already-fitted Volterra square-root parameters and
path-simulation code (`p13_lib.py`) to generate synthetic rough-vol paths, price a European option
along each path (the one new code needed), run the discrete Delta+Vega hedge at varying `n`, and
measure the empirical log-log slope of `Var[ε_n]` vs `n` against the conjectured `1-4H` exponent;
(b) eventually, a real test against genuine options data using the Deribit options client already
built in problem 13's applied bridge (crypto BTC/ETH, not XAUUSD/FX, per that bridge's own
documented data limits). **Honest caveat**: this area's clearest application is options delta/
vega-hedging, which is not what the live `xauusd_system` overlay does day to day (a discretionary
spot/CFD trader, not an options market-maker) — the implication is more directly relevant to this
repo's separate Deribit crypto-options capability than to the live account itself.

### 1.6 Data feasibility — `ready_now`

Strongest data-feasibility profile of any candidate surveyed to date, though not literally
zero-effort. Already on hand, no new fetch needed: the Volterra square-root SDE simulator and
fitted `(H, kernel, vol-of-vol)` parameters from problems 2/6/13, this repo's dense Dukascopy FX/
XAUUSD tick data (2003–2026) and crypto data (already used for the `H≈0.05–0.15` calibration this
conjecture leans on), and — for an eventual real-data leg — the Deribit options client from problem
13's applied bridge. The one genuinely new piece of work: an option-repricing routine along each
simulated rough-vol path (nested Monte Carlo, or a rough-Heston fractional-Riccati semi-closed
form) — analysis code, not a data pipeline, matching the exact category of gap area9 flagged for
its own winning problem-11 candidate.

### 1.7 Sources

Boyle & Emanuel (1980) *JFE* 8(3); Bertsimas, Kogan & Lo (2000) *JFE* 55(2); Hayashi & Mykland
(2005) *Math. Finance* 15(2); Whalley & Wilmott (1997) *Math. Finance* 7(3); Gobet & Temam (2001)
*Finance & Stochastics* 5(3); Fukasawa (2011) *Ann. Appl. Probab.* 21(4); Fukasawa (2014) *Finance
& Stochastics*; Tankov & Voltchkova (2009) *SPA* 119(6); Rosenbaum & Tankov, arXiv:1108.5940;
Fukasawa, Horvath & Tankov (2021), arXiv:2105.04073; Armstrong & Ionescu (2023/2025), arXiv:2309.05054,
*Finance & Stochastics* 2025; Dolinsky (2026), arXiv:2606.11393; Garino, Nourdin & Vallois,
arXiv:2005.02621; weak-error rough-vol simulation, arXiv:2203.02943, arXiv:2203.09298; Hurst-
estimation-rate corroboration, arXiv:2504.09276; this repo's `ROADMAP.md`, `papers/
market_dynamics_survey_area9.md`, and problem 6/11/12/13/14 notes (all fetched via `git show` from
their unmerged branches).

---

## 2. Predatory / adversarial optimal execution

### 2.1 What is actually PROVEN

Four canonical papers, all fetched and read in full from primary sources, give a rigorous
equilibrium theory, distinct from this repo's problem 5 (symmetric N-player rigidity, no
distressed/predator asymmetry) and problem 4 (Kyle-Back adverse selection about fundamental value,
not front-running a forced liquidator's inventory — Brunnermeier-Pedersen draw this distinction
themselves: "the predator derives profit from the price impact of the prey and not from his own
price impact").

- **Brunnermeier & Pedersen** (*J. Finance* 60(4), 2005, 1825–1863; NBER WP10755). Complete-
  information continuous-time model with position limits, a speed cap, and an exogenous distressed
  set forced to liquidate by `T`. Proposition 1–2 give the exact single- and multi-predator
  equilibria and price path, proving overshooting. **Proposition 3 proves overshoot `= x̄I^d/(I−1)`
  exactly: strictly positive for any finite number of predators, strictly decreasing in that
  number, →0 as it →∞** — the exact "more predators reduce the effect" theorem. Proposition 4
  proves a systemic-risk survival-threshold theorem. Propositions 5–6 prove `V^paper > V^orderly >
  V^distressed` and that this ordering survives the `I^p→∞` limit even as overshoot vanishes
  (predation-in-price and predation-in-value are *not* the same limit). **Proposition 7 proves a
  general existence-genericity result: in any equilibrium of the full game, predatory trading
  occurs with strictly positive probability**, because sidelined capacity has an opportunity cost
  that must be offset by crisis profits.
- **Carlin, Lobo & Viswanathan** (*J. Finance* 62(5), 2007, 2235–2274). Linear-impact one-shot game
  with an exact N-trader Nash trading-rate closed form. Proves the predator's profit is a *fixed
  fraction* of the victim's loss, `V_p/ΔV_d ∈ [1/2, 4/5]` — predation is a genuine deadweight loss,
  never a pure transfer (unlike BP's zero-sum construction, a contrast the paper states explicitly).
  Gives an exact repeated-game trigger-strategy cooperation threshold and a sharp critical ratio
  (`4.6729` under Gaussian shocks) below which no discount factor supports cooperation.
- **Schöneborn & Schied**, *Liquidation in the Face of Adversity: Stealth vs. Sunshine
  Trading* (SSRN/MPRA working paper, also circulated as an EFA 2008 conference paper).
  *Citation note: this entry previously cited the venue as "Finance and Stochastics 13,
  2009, 181–204" — that is a mismatch. That journal entry is a different Schöneborn
  paper, "Risk aversion and the dynamics of optimal liquidation strategies in illiquid
  markets" (a single-investor HJB/PDE problem), not the predatory-trading/stealth-vs-
  sunshine paper described below. Per dblp's complete listing of Schöneborn's
  publications, the actual paper below was never formally journal-published. Corrected
  here; the same error was independently found and fixed in
  `notes/problem16_predatory_rigidity/attempt2_multiplicity_repair.md` (item 6b) on
  branch `attempts/problem16-predatory-rigidity`.* Two-stage model with
  asymmetric *time horizons* (not asymmetric information). Proves an exact dichotomy theorem:
  competitors are pure liquidity providers, mixed, or pure predators, according to explicit
  threshold conditions on an "elastic vs. plastic" market-type ratio — the first proof that
  predation is not universal but exactly conditioned on market microstructure type. Proves that in
  the competitive limit, competitors become *net liquidity providers* in every market type. Proves
  an exact sunshine-vs-stealth-trading threshold: pre-announcing a liquidation is provably
  beneficial iff a specific ratio `<2`.
- **Moallemi, Park & Van Roy** (*J. Financial Markets* 15(4), 2012, 361–391; arXiv:0801.3001). The
  first model with genuine Bayesian incomplete information (order flow itself unobserved). Proves
  Gaussian-belief self-consistency and reduces the search for a linear-Gaussian Perfect Bayesian
  Equilibrium to a finite root-finding system. A single scalar "relative volume" is proven to be the
  sufficient statistic governing equilibrium shape. **Critically, the paper's own §2.4 states as an
  assumption, not a proven theorem, that history-dependent or randomized deviations from the linear
  equilibrium are unprofitable** — an explicitly open gap in the primary source itself — and its own
  conclusion lists "Uncertain Trader" and "Multi-player Games" as unaddressed extensions.

### 2.2 Empirically robust

Empirically thin relative to problem 11's area. All four papers' real-world support is narrative/
case-study (LTCM 1998, the 1987 crash, Askin/Granite 1994, Amaranth 2006 vs. Coval-Stafford's real
>10%/year abnormal liquidity-provision returns) — none run a systematic, pre-registered statistical
test of the model's own core prediction against real market data.

### 2.3 Sharpest open problems

1. **(high tractability)** This repo's own problem-5 Rigidity Theorem R (N≥3 symmetric strategic
   traders with general convex costs are forced, at any open-loop Nash equilibrium, to have exactly
   quadratic costs) is proven only for the fully symmetric case. Does the same rigidity survive once
   one player is instead subject to a hard, exogenous terminal-liquidation constraint (the
   "distressed trader"), while the remaining players stay free convex-cost optimizers? Either the
   predators' own subdifferential argument is unaffected (quadratic-cost rigidity forced even
   asymmetrically — proving the shared linear-impact/quadratic-cost restriction across BP, CLV, and
   Schöneborn-Schied is a structural necessity, not a modeling convenience), or the constraint opens
   a strictly larger class of non-quadratic predatory equilibria. Directly composes this repo's own
   adversarially-verified machinery with a structural feature no predatory-trading paper has ever
   combined with a general convex-cost question — problem 5's own ROADMAP entry explicitly flags
   this as unresolved residue.
2. **(medium tractability)** Moallemi-Park-Van Roy's linear-Gaussian PBE is proven only for `N=1`
   arbitrageur. Does it extend to `N≥2` Cournot-competing arbitrageurs sharing an identical public
   signal, and does any informational edge vanish as `N→∞` the way overshoot vanishes in BP/
   Schöneborn-Schied's complete-information limits? The paper's own explicitly-listed open extension.
3. **(low tractability)** Prove or refute Moallemi-Park-Van Roy's own unproven §2.4 assertion that
   arbitrary randomized/history-dependent deviations are unprofitable; if a deviation is profitable
   in some regime, give the exact quantified value of randomization. A literal, explicitly-flagged
   gap in the primary source — but this repo's own problem 4 already spent two adversarial rounds on
   exactly this flavor of global-verification difficulty in a narrower setting, a real calibration
   point against overestimating tractability here.

### 2.4 Trading-relevant implication

Honest and two-part. This account's own live positions are almost certainly never a genuine
predation target — the theory does not describe a live risk to this account and should not be
oversold as one. But there is a real, unused, testable signature: BP's Proposition 3 (overshoot
`∝1/`number of predators) and Schöneborn-Schied's elastic/plastic dichotomy both make sharp,
falsifiable predictions about price paths around an identifiable, exogenously-timed, known-size
forced-liquidation event — exactly what crypto perpetual-futures exchanges publish in real time as
public liquidation feeds, reachable via this account's existing exchange-API infrastructure from
problem 7. A genuine, not-yet-run test: pull liquidation-cascade events and test for a statistically
detectable overshoot-and-recovery pattern scaling with cascade size and inversely with a market-
participation proxy. Per house discipline, this applied bridge is a distinct, later decision, and
its own retroactive-historical-feed-depth assumption has not yet been verified.

### 2.5 Data feasibility — `buildable_reasonable_effort`

The pure-math open problem (#1) needs only this repo's own existing problem-5 proof notes, no new
data at all. The applied bridge would reuse problem 7's existing crypto exchange-API infrastructure
for liquidation feeds — buildable, not on hand today.

### 2.6 Sources

Brunnermeier & Pedersen (2005) *J. Finance* 60(4); Carlin, Lobo & Viswanathan (2007) *J. Finance*
62(5); Schöneborn & Schied, *Liquidation in the Face of Adversity: Stealth vs. Sunshine
Trading* (SSRN/MPRA working paper, EFA 2008 — not *Finance and Stochastics* 13 (2009), a
distinct single-investor paper by Schöneborn; see §2.1 above for the correction); Moallemi,
Park & Van Roy (2012)
*J. Financial Markets* 15(4), arXiv:0801.3001; this repo's `ROADMAP.md` problem-5 entry; Campbell &
Nutz, *Mathematical Finance* (arXiv:2501.09638), underlying problem 5's rigidity result; Coval &
Stafford (2007) *JFE* 86.

---

## 3. Interest-rate term-structure / multi-curve modeling

### 3.1 What is actually PROVEN

- **HJM drift condition** (Heath, Jarrow & Morton, *Econometrica* 60(1), 1992): absence of
  arbitrage forces the forward-rate drift to be pinned by volatility alone. Existence/uniqueness of
  the resulting infinite-dimensional SPDE is a separate theorem (Filipović, LNM 1760, Springer
  2001).
- **Short-rate special cases**: Vasicek (*JFE* 5(2), 1977) — closed-form affine bond price; CIR
  (*Econometrica* 53(2), 1985) — strong existence/uniqueness via Yamada-Watanabe, strict positivity
  iff the Feller condition holds, noncentral-chi-squared transition law (originally Feller 1951, in
  a population-genetics context); Hull-White (*RFS* 3(4), 1990) — provably the HJM special case with
  deterministic exponentially-decaying volatility. The short-rate ⟺ HJM bridge is itself a theorem
  (Björk & Christensen 1999; Ritchken & Sankarasubramanian 1995), not folklore.
- **Multi-curve HJM, post-2008**: Cuchiero, Fontana & Gnoatto (*Finance & Stochastics* 20(2), 2016,
  267–320, arXiv:1406.4301) prove a genuine multi-curve analogue of the HJM drift condition — a
  consistency condition on multiplicative tenor-FRA/OIS spreads ensuring spreads stay `>1` and
  tenor-ordered. Crépey, Grbac & Nguyen (*Math. & Financial Econ.* 6(3), 2012) give an earlier
  affine construction tying the LIBOR-OIS spread to a Duffie-Singleton-style default intensity.
  Piterbarg's (2010) collateral-discounting replication argument is a genuine no-arbitrage proof
  (under stated assumptions) that fully collateralized derivatives must be discounted at the
  collateral/OIS rate.
- **Scope correction**: the claim that the basis "reflects credit+liquidity risk premia" is *not* a
  model-free theorem — it is Filipović & Trolle's (*JFE* 109(4), 2013) specific econometric
  decomposition inside their own affine model, empirically robust but not universal.

### 3.2 Empirically robust

LIBOR-OIS blew from ~10bp to >350bp at the October 2008 Lehman peak and never structurally reverted
— the empirical fact that created the field. Siriwardane, Sunderam & Wallen ("Segmented Arbitrage,"
*J. Finance* 2025, NBER WP 30561) document persistent, only ~22%-correlated arbitrage spreads across
markets, consistent with segmented funding/balance-sheet constraints rather than a single
frictionless intermediary model. **Verified directly**: USD LIBOR is now fully discontinued (final
wind-down 30 Sep 2024); SOFR is a secured/near-risk-free rate with an ISDA fallback spread an order
of magnitude below the LIBOR-OIS peak — the live, current-era basis is structurally smaller and
differently-driven than the object most 2009–2020 literature was built around.

### 3.3 Sharpest open problems

1. **(medium tractability)** Cuchiero-Fontana-Gnoatto's no-arbitrage condition forces tenor spreads
   onto a nonlinearly-constrained manifold that problem 12's genericity theorem never imposed
   (that counterexample search used a fully unconstrained VECM parameter space). Restricted to this
   admissible manifold, does DY-style spillover/connectedness regain provable information about
   Engle-Granger cointegrating-vector asymptotic variance, or does an admissible counterexample
   family still exist inside the constrained set? Directly checkable with problem 12's own existing
   code, reparametrized to the admissible subclass.
2. **(medium tractability)** Using this repo's own BNS/Mancini jump-detection code from problem 11,
   is a real OIS/SOFR tenor-basis proxy diffusion-dominated (and possibly rough) or jump-dominated
   at fine timescales — never asked of any interest-rate object here or found in the literature.
   Conditional on a diffusion/rough finding: does problem 13's P/Q roughness-invariance theorem
   (proved for continuous semimartingales under Girsanov drift shifts) extend to the jump-
   compensator-altering measure changes multi-curve affine models actually use?
3. **(low tractability)** Does a well-posed continuous-time strategic-equilibrium model exist for an
   informed trader with a private signal about a latent short-rate factor trading a continuum of
   maturities, extending problem 4's Kyle-Back machinery (proven only for a scalar terminal payoff)?
   Flagged as genuinely hard, not a quick corollary — problem 4's own history took two full
   adversarial rounds for the two-asset case.

### 3.4 Trading-relevant implication

Institutional rates trading (OTC OIS/basis swaps) is not retail-accessible at all. Three tiers of
retail proxy exist at genuinely differing fidelity: rate-sensitive ETFs (pure duration, no basis
content); CME SOFR/Treasury futures and inter-commodity spreads (the closest real proxy, but margin
figures need direct broker verification, and full contract size is priced for professional use); and
— the strongest, most honestly retail-accessible analogue — the **crypto perpetual-funding-rate vs.
dated-futures-basis curve**, which this repo's own problem 7 (`applications/problem7-statarb-perpbasis`
branch) already built and tested, making open problem 1 directly testable with zero new
infrastructure before touching any paid rates data. Carry forward Segmented Arbitrage's own finding
that competitive/capital-constrained arbitrage can eat most of a theoretical edge before a small
account sees any of it.

### 3.5 Data feasibility — `buildable_reasonable_effort`

Free and deep: US Treasury par yield curve (FRED, since 1962), FRED SOFR overnight (since 2018).
The actual multi-tenor OIS swap curve needed for a full multi-curve system lives behind paid
ICE/Bloomberg feeds — a real, unbudgeted cost, the same shape of gap problem 13 hit with CME
DataMine. The genuinely `ready_now` piece is the crypto perp-funding-vs-futures-basis proxy, zero
new infrastructure, reusing problem 7's pipeline.

### 3.6 Sources

Heath, Jarrow & Morton (1992) *Econometrica* 60(1); Vasicek (1977) *JFE* 5(2); Cox, Ingersoll & Ross
(1985) *Econometrica* 53(2); Feller (1951) *Annals of Mathematics* 54(1); Hull & White (1990) *RFS*
3(4); Björk & Christensen (1999) *Math. Finance* 9(4); Filipović, LNM 1760 (2001); Cuchiero, Fontana
& Gnoatto (2016) *Finance & Stochastics* 20(2), arXiv:1406.4301; Crépey, Grbac & Nguyen (2012)
*Math. & Financial Econ.* 6(3); Filipović & Trolle (2013) *JFE* 109(4); Piterbarg (2010), *Risk*;
Siriwardane, Sunderam & Wallen (2025) *J. Finance*, NBER WP 30561; Back & Zender (1993) *RFS* 6(4);
FCA LIBOR-cessation notice; FRED SOFR series.

---

## 4. Cross-venue latency arbitrage / "race to zero"

### 4.1 What is actually PROVEN

**Budish, Cramton & Shim** (*QJE* 130(4), 2015, full text verified). Proposition 1: a unique
symmetric equilibrium bid-ask spread pinned by an indifference condition (race rents = liquidity-
provider revenue). **Proposition 5 proves the "rents scale with volatility, not speed" theorem**:
the arms-race prize increases in jump frequency and volatility but is *invariant* to the cost of
speed and to absolute speed differentials — the race is an equilibrium constant of the continuous
limit order book (CLOB) design, not a rent competition erodes. Proposition 6 proves the market is
time-efficient but not volume-efficient. Proposition 7 proves frequent batch auctions eliminate
sniping exactly, turning speed competition into Bertrand price competition. **BCS explicitly do not
prove an optimal batch length** — stated as open future work. Baldauf & Mollner (*J. Finance* 75(3),
2020) separately prove an asymmetric random speed bump is the welfare-optimal policy response in a
multi-exchange random-latency model. Kyle & Obizhaeva (*Econometrica* 84(4), 2016) prove market-
microstructure invariance (bet-risk/transaction costs scale with the 2/3 power of trading activity
in business time) — no paper connects this to a latency-race rent formula; that bridge is
unestablished, not merely under-cited.

### 4.2 Empirically robust

Aquilina, Budish & O'Neill (*QJE* 137(1), 2022) use privileged LSE message data: races are frequent
(~1/minute/symbol), extremely fast (median winning margin 46 microseconds), and large (~20% of
volume, $2.3–8.4B/year estimated cost), concentrated among ~6 firms taking ~80% of wins. BCS's own
correlation-breakdown analysis, independently robust and obtainable from *ordinary* (not
privileged) millisecond quote data: correlation falls to 0.008 at 1ms by 2011. Foucault, Kozhan &
Tham (*RFS* 30(4), 2017) independently corroborate with triangular-FX-arbitrage data — a second,
independent confirmation in a different asset class.

### 4.3 Sharpest open problems

1. **(high tractability)** Extend the Hoffmann-Rosenbaum-Yoshida lead-lag contrast estimator
   (*Bernoulli* 19(2), 2013 — consistent for the delay parameter but explicitly disclaims
   microstructure-noise robustness) to a noise-robust version with a proven consistency rate and
   CLT, combining it with Rosenbaum's uncertainty-zones machinery or Podolskij-style pre-averaging
   (both proven for covariance estimation, not yet for the lead-lag delay parameter itself). Area 9's
   own survey already flagged this as high-tractability; no problem number has attempted it.
2. **(medium tractability)** Derive a closed-form optimal batch interval directly from BCS's own
   race primitives by adding the investor delay-cost microfoundation BCS themselves flag as
   missing, and check consistency against Du & Zhu's and Fricke & Gerig's independent reduced-form
   characterizations.
3. **(low tractability)** Does the BCS race-prize formula, re-expressed in Kyle-Obizhaeva "business
   time," obey the same cross-asset invariance scaling Kyle-Obizhaeva prove for transaction costs —
   or is a genericity/no-free-lunch result the correct answer, in the same shape as problem 12's own
   result?

### 4.4 Trading-relevant implication

Honestly, no direct participation is possible: retail infrastructure cannot compete for microsecond
races, and this account's actual traded instrument (dealer/ECN-aggregated last-look XAUUSD/FX) does
not even have the continuous limit order book BCS's mechanism requires — the same structural wall
that already closed the LOB-depth candidate. But a real, non-participatory statistical signature
exists: the correlation-breakdown/Epps-effect decay curve and the noise-robust lead-lag estimator
from open problem 1 both quantify how "stale" and adversarially exploitable quotes are at short
horizons — a diagnostic state variable for when the account's own orders are more likely to suffer
adverse-selection-driven slippage, directly relevant to this account's own documented execution-
quality concerns in the sibling `xauusd_system` repo, informing *when to avoid immediacy* rather
than attempting to win a structurally closed race.

### 4.5 Data feasibility — `buildable_reasonable_effort`

FX/XAUUSD: Dukascopy tick data is on hand but single-source, insufficient for a genuine cross-venue
race study (no public CLOB for retail FX/XAUUSD exists — a real CLOB exists one step removed in
COMEX gold futures, but that is paid CME DataMine data). Crypto is the realistic near-term path:
real single-exchange infrastructure exists from problem 7, but true cross-exchange races need new
(buildable, days-scale) multi-exchange ingestion — a materially lower bar than the LOB-depth
candidate since only synchronized top-of-book/last-trade timestamps are needed, not full L2/L3 depth.

### 4.6 Sources

Budish, Cramton & Shim (2015) *QJE* 130(4); Aquilina, Budish & O'Neill (2022) *QJE* 137(1); Du &
Zhu (2017) *Rev. Econ. Stud.* 84(4); Foucault, Kozhan & Tham (2017) *RFS* 30(4); Baldauf & Mollner
(2020) *J. Finance* 75(3); Fricke & Gerig (2018) *Quantitative Finance* 21(2); Kyle & Obizhaeva
(2016) *Econometrica* 84(4); Hoffmann, Rosenbaum & Yoshida (2013) *Bernoulli* 19(2); Rosenbaum
(2011) *J. Financial Econometrics* 9(2); Christensen, Kinnebrock & Podolskij (2010) *J. Econometrics*;
Epps (1979); this repo's `papers/market_dynamics_survey_area9.md` §5 (LOB-depth NOT_RECOMMENDED).

---

## 5. Credit risk / CDS spreads / default clustering — NOT_RECOMMENDED

### 5.1 What is actually PROVEN

Structural (Merton 1974, Black-Cox 1976, Leland 1994/Leland-Toft 1996) and reduced-form
(Jarrow-Turnbull 1995, Lando 1998, Duffie-Singleton 1999) default-model theory is classical and
fully settled — no open gap found. Self-exciting/contagion: the base stability theory (Brémaud &
Massoulié, *Ann. Probab.* 24(3), 1996) is the **same theorem family problems 2 and 11 already use**
— stated here explicitly per the task's own instruction to check for "same math, different
application" honestly. What is genuinely new and credit-specific: Errais, Giesecke & Goldberg
(*SIAM J. Financial Math* 1, 2010, primary PDF read in full) define the affine point-process class
and prove existence/uniqueness of the generalized-Riccati transform engine behind portfolio-credit
pricing under self-excitation. Azizpour, Giesecke & Schwenkler (*JFE* 129(1), 2018, primary PDF
read in full) estimate a Hawkes+frailty intensity model by filtered MLE on 43 years of real US
corporate default data. **The credit-market analogue of this repo's own problem 13 P/Q question**:
the classical point-process Girsanov theorem (Brémaud 1981, Ch. VI) proves that under an admissible
equivalent measure change, a point process's intensity transforms by an *arbitrary* strictly-
positive predictable factor — the mirror image of problem 13's own answer (a diffusion's pathwise
Hölder exponent is *forced* invariant, because it is a Borel-measurable functional of the sample
path alone; a point-process intensity is not such a pathwise functional, so that argument simply
does not apply here).

### 5.2 Empirically robust

Berndt, Douglas, Duffie, Ferguson & Schranz (BIS WP 173, 2005) find R²≈74% regressing log(CDS
spread) on log(EDF) across 69 firms, with large, strongly time-varying implied risk premia — a real
instance of the "no forced invariance" conclusion above. Azizpour-Giesecke-Schwenkler's own
headline: the self-exciting contagion channel is more significant than latent frailty in 43 years
of real data, and dropping it produces excessively volatile VaR forecasts. The CDS-bond basis is
persistently nonzero in practice (Bai & Collin-Dufresne, *Financial Management*, 2019) because
Duffie's idealizing frictionless assumptions are violated (funding-cost asymmetry, counterparty
risk, repo specialness).

### 5.3 Sharpest open problems (surveyed only — not pursued, see verdict below)

1. Characterize the admissible measure changes under which a self-exciting/affine default-
   clustering intensity stays within the same parametric family under `Q` as under `P`, and how the
   `P`-subcriticality condition maps to a `Q`-subcriticality condition.
2. Extend the propagation-of-chaos/mean-field LLN theorem proven for non-absorbing Hawkes networks
   to the absorbing setting that matches real credit contagion (a defaulted obligor stops
   generating new arrivals but keeps exciting survivors).
3. Derive a rigorous CDS-bond-basis no-arbitrage *bound* incorporating funding/counterparty risk as
   a function of the underlying default-clustering intensity's own jump-clustering risk.

### 5.4 Why NOT_RECOMMENDED despite real mathematics

**This asset class is structurally institutional-only in a way that is a binding constraint
independent of the mathematics.** CDS (single-name) and CDX/iTraxx index swaps have no retail
execution venue at all — not merely expensive data, but no public exchange: bilateral,
ISDA-master-agreement-gated, dealer-intermediated, typically $1mm+ minimum notionals. Even a fully-
cracked theorem about self-exciting default-clustering intensities could not be traded directly by
this account. Retail-accessible proxies exist (HYG/LQD/JNK credit ETFs, FRED's ICE BofA OAS series,
CME's new Bloomberg IG/HY credit futures, launched June 2024 but still thin — ~6,800 contracts
open interest industry-wide as of Sept. 2025) but are dominated by duration/rate risk and generic
risk-appetite moves, not specifically the correlated-jump/default-clustering tail the mathematics is
about. Per this project's own standing discipline (applied explicitly to the LOB candidate in area
9: "a data blocker this hard ends the candidate now rather than after a costly build-out"), the same
treatment is warranted here for an *access* blocker rather than a data blocker — a categorically
harder wall than anything else this project has evaluated. The pure P/Q subcriticality-transfer
question may still be worth a standalone, no-applied-pipeline attempt in the spirit of problems 3
and 6, but it should not be promoted to this account's applied/trading research pipeline.

### 5.5 Sources

Merton (1974) *J. Finance* 29(2); Black & Cox (1976) *J. Finance* 31(2); Leland (1994) *J. Finance*
49(4); Jarrow & Turnbull (1995) *J. Finance* 50(1); Lando (1998) *Rev. Derivatives Research* 2(2-3);
Duffie & Singleton (1999) *RFS* 12(4); Brémaud & Massoulié (1996) *Ann. Probab.* 24(3); Duffie,
Filipović & Schachermayer (2003) *Ann. Appl. Probab.* 13(3); Errais, Giesecke & Goldberg (2010)
*SIAM J. Financial Math* 1; Azizpour, Giesecke & Schwenkler (2018) *JFE* 129(1); Aït-Sahalia,
Cacho-Diaz & Laeven (2015) *JFE* 117(3); Giesecke & Weber (2004/2006); Dai Pra, Runggaldier, Sartori
& Tolotti (2009) *Ann. Appl. Probab.* 19(1); Giesecke, Spiliopoulos & Sowers (2013) *Ann. Appl.
Probab.* 23(1); Delattre, Fournier & Hoffmann (2016) *Ann. Appl. Probab.* 26(1); Brémaud (1981),
*Point Processes and Queues*, Ch. VI; Cheridito, Filipović & Kimmel (2007) *JFE* 83(1); Duffie
(1999) *Financial Analysts Journal* 55(1); Bai & Collin-Dufresne (2019) *Financial Management*;
Berndt, Douglas, Duffie, Ferguson & Schranz (2005), BIS WP 173; Driessen (2005) *RFS* 18(1); FRED
BAMLH0A0HYM2; CME Bloomberg IG/HY Credit Futures product page; Florida-UCLA-LoPucki Bankruptcy
Research Database.

---

## Synthesis notes

Weighed explicitly: data feasibility and retail-accessibility as hard constraints, not soft ones
(credit's real mathematics loses to an institutional-access wall harder than any data-cost gap seen
before); whether a candidate can make progress using only this repo's own already-proven machinery
and already-fetched/fittable data (the pattern behind this project's most reliable results —
problems 2, 5, 7, 12, and 14's own math half); and honesty about the risk of a headline claim
checked at only one point in its own parameter space (a hard-won lesson from problems 11, 12, and
14). Every one of the four non-credit areas explicitly names this risk and commits to a genuine
sweep before any headline claim — the winning candidate's own conjecture (`O(n^{1-4H})`, `H=1/4`)
is stated as a first-pass heuristic requiring rigorous derivation and a sweep across `H`, not a
single-point confirmation.

**Next step, deliberately not taken in this survey round**: a full crack-and-verify cycle on the
discrete-hedging-error candidate (open problem 1 above) — deriving the `O(n^{1-4H})` rate rigorously
or refuting it, via the same house process (crack → adversarial verify → repair if needed) used for
problems 11–14. Left for explicit review and prioritization.
