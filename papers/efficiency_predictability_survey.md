# Survey: Market Efficiency, Predictability, and the Mathematics of Momentum / Mean-Reversion

**Date:** 2026-08-01
**Status:** first-pass literature survey (web-verified named results; no numerical work).
**Verification discipline:** claims below are labeled by epistemic status — PROVEN (theorem, mathematician's
standard), PHYSICS-EXACT (exact in the theoretical-physics sense: replica / generating-functional / scaling
arguments, believed exact but not rigorously proven), EMPIRICAL (robustly replicated), HEURISTIC (analogy or
conjecture). Where the literature itself is sloppy about this distinction, that is flagged explicitly.

---

## 1. What is actually PROVEN

### 1.1 The Fundamental Theorem of Asset Pricing (FTAP) and the semimartingale property

- **Discrete time, finite horizon (fully clean):** Dalang–Morton–Willinger (1990). No-arbitrage ⟺ existence of
  an equivalent martingale measure. No technical caveats. PROVEN.
- **Continuous time:** Delbaen–Schachermayer (1994, *Math. Annalen*; 1998 for the general unbounded case).
  For a locally bounded semimartingale price process, **NFLVR** (No Free Lunch with Vanishing Risk — a
  precise closure of "no arbitrage") ⟺ existence of an equivalent local martingale measure (equivalent
  σ-martingale measure in the general case). PROVEN.
- **Semimartingale necessity:** absence of free lunch even over *simple* predictable strategies already forces
  the price process to be a semimartingale (Delbaen–Schachermayer 1994, Thm 7.2). This is the sense in which
  "no arbitrage ⟹ semimartingale" is a theorem. PROVEN.

**What this does and does not say about predictability — the precise statement:**

1. The martingale property delivered by FTAP holds under an *equivalent measure Q*, **not** under the physical
   measure P. By Girsanov, a price process can carry essentially arbitrary predictable drift and
   autocorrelation structure under P and still satisfy NFLVR — the measure change absorbs it. A trending
   diffusion (dS = μ S dt + σ S dW, μ > 0) is "predictable in mean" at every horizon and is the *canonical
   arbitrage-free model*. **No-arbitrage is compatible with any amount of statistical predictability that
   cannot be converted into a riskless (vanishing-risk) profit.**
2. The one genuine bite: *non-semimartingale* memory is excluded in frictionless continuous trading.
   Fractional Brownian motion with H ≠ 1/2 admits arbitrage in the frictionless setting (Rogers 1997;
   Cheridito 2003 for explicit strategies). So "long memory in the price process itself, exploitable with
   continuous costless trading" is ruled out. PROVEN.
3. **But this bite disappears under frictions.** Guasoni (2006, *Math. Finance*): with arbitrarily small
   proportional transaction costs, fBm price models are arbitrage-free. Guasoni–Rásonyi–Schachermayer (2008,
   *Ann. Appl. Prob.*): "consistent price systems" + the *stickiness* condition (the price is never certain to
   exit a ball by a fixed time) suffice for no-arbitrage under proportional costs — a huge class of
   non-semimartingales qualifies. PROVEN.

**Punchline (important for this research thread):** the entire arbitrage-theoretic apparatus constrains
predictability only at the "free lunch" boundary. Momentum, mean-reversion, variance-ratio violations — all
live strictly inside the region FTAP is blind to. Anyone citing "prices must be (semi)martingales" as an
argument against momentum is misreading the theorem twice over (wrong measure, and drift is allowed).
Quantitative refinements exist — Hansen–Jagannathan bounds relate predictability to the volatility of the
stochastic discount factor, and "no good deal" restrictions (Cochrane–Saá-Requejo 2000) cap Sharpe ratios
rather than just excluding arbitrage — but these are *bounds given an SDF model*, not microstructural
predictions.

### 1.2 The classical "EMH theorems" and their actual content

- **Samuelson (1965), "Proof that properly anticipated prices fluctuate randomly":** under common information,
  risk-neutral valuation, and constant discount rates, futures prices are martingales. PROVEN — but nearly
  tautological, as Samuelson himself stressed ("does not prove that actual competitive markets work well").
  The martingale property is *assumed in* via risk-neutral expected-value pricing.
- **LeRoy (1973), Lucas (1978), Prescott–Mehra:** with risk-averse agents, it is *marginal-utility-weighted*
  prices that are martingales; raw prices need not be. PROVEN. Consequence: measured return autocorrelation
  is not, by itself, evidence against equilibrium/efficiency.
- **Fama (1970, 1991): the joint-hypothesis problem.** Every test of efficiency is a joint test with an
  equilibrium model of expected returns; EMH alone is not falsifiable. This is a (correct) methodological
  observation, not a theorem, but it has theorem-like force: it explains why 50 years of "anomaly vs.
  risk-premium" debates are undecidable at the level of return data alone.
- **Grossman–Stiglitz (1980):** informationally efficient markets are *impossible* when information is costly —
  in equilibrium, prices must leave enough predictability to compensate information acquisition. PROVEN
  within their (static, CARA-Gaussian) model. This is the intellectual ancestor of everything in §2.3: markets
  are pinned near, not at, efficiency, by the economics of the arbitrage industry itself.

### 1.3 Genuinely rigorous "statistical mechanics of markets" results (the short list)

These are the places where physics-flavored market modeling has produced actual theorems:

- **Nearly-unstable Hawkes processes → rough volatility.** Jaisson–Rosenbaum (2015, 2016): order flow modeled
  as a Hawkes process with branching ratio → 1 (near-criticality) and heavy-tailed kernels converges, under
  rescaling, to rough-Heston-type limits (Hurst H < 1/2). El Euch–Fukasawa–Rosenbaum built the
  microstructural foundation of rough volatility this way. These are *scaling-limit theorems* — the one place
  where "the market is near a critical point" is a proved statement about a specified model class, with the
  empirical counterpart (branching ratios estimated ≈ 0.9–1, Hardiman–Bercot–Bouchaud 2013) measurable. See
  §3.3 for the identifiability caveat.
- **Locally-linear latent order book (LLOB) → square-root impact.** Donier–Bonart–Mastromatteo–Bouchaud (2015):
  in a reaction-diffusion model of latent liquidity, metaorder impact is derived (PDE-level rigor) to be
  square-root in executed volume, with the V-shaped vanishing of liquidity at the mid-price doing the work.
  This "locally critical liquidity" is a derivation within a model, not an analogy.
- **Brock–Hommes (1997, 1998), "rational routes to randomness":** heterogeneous agents (fundamentalists vs.
  chartists) switching strategies by evolutionary fitness generate Hopf/homoclinic bifurcation routes to
  chaotic price dynamics as the switching-intensity parameter grows. Rigorous dynamical-systems analysis of a
  stylized deterministic skeleton. This is the closest thing to a *theorem* producing endogenous
  trend-and-reversal cycles — but the model is too stylized to predict real horizons (see Open Problem 1).
- **Multifractal random walk (Bacry–Delour–Muzy 2001):** a bona fide stochastic process with exact
  multifractal scaling and log-correlated volatility — rigorous object, matching several stylized facts.
  (Whether markets "are" MRW is an empirical question; the process itself is clean mathematics.)

---

## 2. What is EMPIRICALLY ROBUST but not explained from first principles

### 2.1 Variance-ratio evidence and the sign structure of autocorrelation across horizons

Lo–MacKinlay (1988) rejected the random walk for 1962–1985 weekly US data with variance ratios: **positive**
serial correlation in weekly/monthly *index* returns (strongest in small-cap portfolios), **negative** weekly
autocorrelation for *individual* securities (bid-ask bounce + idiosyncratic reversal), the cross-autocorrelation
structure driving contrarian profits (Lo–MacKinlay 1990). Two robust meta-facts:

- The canonical **horizon sign structure**: reversal at ~1 week–1 month (Jegadeesh 1990; Lehmann 1990),
  momentum at ~3–12 months (Jegadeesh–Titman 1993), reversal again at ~3–5 years (De Bondt–Thaler 1985), and
  at the intraday end, near-zero return autocorrelation beyond minutes. This sign-alternating pattern
  replicates broadly. **No first-principles derivation of this structure exists** (see Open Problem 1).
- **Adaptive attenuation:** index-level weekly autocorrelation largely disappeared after the 1990s — an
  efficiency measure that *drifts with the trading ecology*, which is the strongest stylized fact in favor of
  the AMH reading (§3.4) and against any static characterization of efficiency.

### 2.2 Momentum: breadth, longevity, decay

- **Cross-sectional momentum:** Jegadeesh–Titman (1993); still significant 30 years later across markets
  (survey: Financial Markets & Portfolio Mgmt 2022). **Time-series momentum:** Moskowitz–Ooi–Pedersen (2012),
  58 futures/forwards, 12-month own-return predicts, persists ~1 year, partial reversal beyond.
  **Cross-asset & cross-century replication:** Asness–Moskowitz–Pedersen (2013) "Value and Momentum
  Everywhere"; Lempérière et al. (2014) "Two Centuries of Trend Following" and Hurst–Ooi–Pedersen's century
  study find trend-following t-statistics near 10 over ~200 years of data across asset classes. By the
  standards of empirical finance this is about as robust as it gets.
- **Honest caveats, empirically established:** (i) much of the MOP TSM alpha is attributable to
  volatility-scaling / leverage rather than the momentum signal per se (Kim–Tse–Wald 2016; Goyal–Jegadeesh
  2018; Huang et al. "Time series momentum: Is it there?"); (ii) **momentum crashes** — violent left-tail
  events when trends reverse in high-volatility rebounds (Daniel–Moskowitz 2016); (iii) **post-publication
  decay** — McLean–Pontiff (2016): anomaly returns are ~26% lower out-of-sample and ~58% lower
  post-publication on average. Momentum has decayed less than most anomalies but is not exempt. Decay itself
  is evidence *for* the Grossman–Stiglitz/AMH picture: predictability is a rent that is competed away at a
  measurable rate.
- Behavioral "explanations" (underreaction/overreaction: Barberis–Shleifer–Vishny; Daniel–Hirshleifer–
  Subrahmanyam; Hong–Stein slow information diffusion) are *post-hoc parameterizations*, not derivations:
  each can be tuned to produce momentum at the observed horizon, none predicts the horizon ex ante.

### 2.3 The order-flow puzzle: Bouchaud/Lillo/Farmer's "why markets are (nearly) efficient" line

The sharpest quantitative facts in the whole survey:

- **Order-flow sign autocorrelation is long-memory:** C(τ) ~ τ^(−γ) with γ ≈ 0.5, persisting over days to
  weeks (Lillo–Farmer 2004, "The Long Memory of the Efficient Market"; Bouchaud–Gefen–Potters–Wyart 2004).
  Mechanism: order-splitting of metaorders whose sizes are Pareto-distributed — the Lillo–Mike–Farmer (2005)
  model *derives* γ = α − 1 from the metaorder-size tail exponent α ≈ 1.5. Order flow is thus **highly
  predictable by trivial linear models**.
- **Yet price returns are nearly uncorrelated beyond minutes.** The resolution (propagator model,
  Bouchaud et al. 2004): the impact of a single trade *decays* as a power law, and price diffusivity requires
  the fine-tuning relation **β = (1 − γ)/2** between the impact-decay exponent β and the flow-memory exponent
  γ. Equivalently: liquidity providers dynamically adjust so that the predictable component of flow is
  exactly compensated — "liquidity molasses." Efficiency here is not an equilibrium fact but a **dynamically
  enforced, self-organized balance**, empirically verified at the exponent level. Bouchaud–Farmer–Lillo
  (2008, "How Markets Slowly Digest Changes in Supply and Demand") is the canonical synthesis: most measured
  "information" in prices is order flow itself, not external news; agents are at best weakly informed.
- **Square-root impact law:** metaorder impact ~ σ √(Q/V), universal across asset classes, venues, and
  decades (Toth et al. 2011 "Anomalous Price Impact and the Critical Nature of Liquidity"; unified treatment
  arXiv:2506.07711 and the 2026 "unified theory of order flow, market impact and volatility" preprint,
  arXiv:2601.23172). Partially derived (LLOB, §1.3) — the one stylized fact with a credible mechanistic
  derivation.
- **Statistical vs. fundamental efficiency (Bouchaud's distinction):** markets are *statistically* efficient
  (hard to predict returns) while plausibly *fundamentally* inefficient (excess volatility in the Shiller
  sense; prices within "a factor 2" of value only in the long run — Bouchaud et al. 2017 "Black Was Right").
  These are different mathematical statements and the literature routinely conflates them.

**What is missing:** all of §2.3 operates at horizons of trades-to-weeks; momentum lives at months. Nothing in
the propagator/LLOB machinery currently bridges the 3–4 orders of magnitude in timescale to *predict* where
the momentum band sits. That gap is Open Problem 1.

---

## 3. What is CONJECTURED / HEURISTIC — the criticality question, sorted honestly

### 3.1 Analogy only (flagged as such)

- **"Power laws ⟹ criticality."** The most common fallacy in econophysics prose. Power-law tails in returns
  and volumes (the "cubic law") have several *non-critical* generative mechanisms: Gabaix et al.'s theory
  derives the cubic/half-cubic exponents from the Zipf distribution of institutional investor sizes plus
  square-root impact — no phase transition anywhere; Kesten/multiplicative processes with reflection,
  subordination, and heavy-tailed liquidity fluctuations (Lux's critique of Gabaix) do the same. A 2024
  review ("The Self-Organized Criticality Paradigm in Economics & Finance", arXiv:2407.10284) concedes that a
  joint test of power-law behavior, finite-size scaling, *and* universality within a properly defined
  renormalization-group fixed point **is still missing** for financial data. Until such a test exists,
  "markets are critical because fat tails" is HEURISTIC, full stop.
- **Self-organized criticality claims (Bak-style).** Early SOC-in-economics models (Bak–Chen–Scheinkman–
  Woodford) require implicit tuning (conservation laws, boundary conditions) that markets do not obviously
  possess; empirical SOC studies find "near-SOC" behavior inconsistent with classical conservative SOC
  models. HEURISTIC.
- **Log-periodic power laws / critical crashes (Johansen–Ledoit–Sornette).** Sounds maximally rigorous
  (discrete scale invariance, complex critical exponents), but the statistical support is fragile: fitting
  degeneracies, overfitting critiques, failed/ambiguous out-of-sample crash predictions. A cautionary example
  of criticality *language* outrunning demonstrated content. HEURISTIC with contested empirics.

### 3.2 Physics-exact but not mathematician-rigorous

- **Minority Game phase transition.** The MG (Challet–Marsili–Zhang) has a genuine phase transition at
  α_c ≈ 0.337 (S = 2) between an *unpredictable* (symmetric) phase and a *predictable* (broken-symmetry)
  phase, with predictability H as order parameter — the cleanest existing formalization of "efficient ↔
  inefficient regime change." Solved by replica statics and by Heimel–Coolen's generating-functional
  dynamics in the N→∞ limit; Coolen's *The Mathematical Theory of Minority Games* (OUP) systematizes this.
  **Status: PHYSICS-EXACT.** These are De Dominicis path-integral / replica computations — exact by physics
  standards, but no Talagrand/Guerra-style rigorous proof (as eventually happened for the SK model's Parisi
  formula) appears to exist for the MG phase diagram. The gap is real and is Open Problem 2.
- **Marginal efficiency / self-organization to criticality.** In grand-canonical MGs (agents enter/exit by
  profitability), the market self-tunes toward the critical point, where fat tails and volatility clustering
  emerge as critical/finite-size effects (Challet–Marsili; "From Minority Games to Real Markets"). This is
  the *only* mechanism in the literature that would explain why markets sit near the efficient/inefficient
  boundary rather than on either side — conceptually important, PHYSICS-EXACT at best, and the mapping from
  α (strategy-space complexity per agent) to any *measurable* market quantity has never been convincingly
  established. That mapping failure is why the MG remains a metaphor rather than a theory of real markets.
- **Cont–Bouchaud (2000) percolation herding:** fat tails from random trader clusters near the percolation
  threshold. The percolation mathematics is rigorous; the model must be *placed* at the threshold by hand —
  no mechanism keeps a market there. Half-analogy.

### 3.3 Where near-criticality has been made rigorous — with one big caveat

The Hawkes-process line (§1.3) is the honest success story: "branching ratio ≈ 1" is a measurable notion of
market criticality, and its scaling limits are theorems. **Caveat (identifiability):** estimated
near-criticality can be an artifact — misspecified exogenous baseline intensity, unobserved news flow, or
wrong kernel families bias branching-ratio estimates toward 1 (Hardiman–Bouchaud on estimation; the
Filimonov–Sornette "quantifying reflexivity" debate). Whether markets are *really* near the Hawkes critical
point or just look that way under misspecification is unresolved — Open Problem 3.

### 3.4 The Adaptive Markets Hypothesis: informal framework, partial formalization

- **Lo (2004, JPM)** is explicitly a *framework, not a model*: evolutionary language (competition, adaptation,
  selection) reconciling EMH with behavioral anomalies. Standard criticisms are correct: as stated in 2004 it
  makes no precise quantitative predictions and is hard to falsify.
- **Lo–Zhang (2024, OUP, Clarendon Lectures)** partially fixes this: the Brennan–Lo "Origin of Behavior"
  binary-choice evolutionary models and their extensions derive risk aversion, probability matching, and
  group selection of behaviors from selection dynamics — real mathematics, PROVEN within the models. But the
  formal layer derives *behaviors*, not *market-level efficiency dynamics*: there is still no AMH theorem of
  the form "efficiency measure X(t) evolves according to Y as the strategy population evolves." The empirical
  AMH literature (time-varying variance ratios, Kalman-filtered AR coefficients, e.g. arXiv:2310.04125)
  measures time-varying efficiency but with ad hoc statistical models. **AMH status: informal framework +
  formal micro-foundations that do not yet reach the hypothesis's actual claims.** The gap between the
  Lo–Zhang evolutionary layer and the GCMG self-organization mechanism (§3.2) is striking — they are two
  halves of the same missing theory and, as far as this survey found, no one has joined them.

---

## 4. Open problems (sharpest first)

### OP1 — A horizon-structure theorem for momentum/reversal (the horizon-selection problem)

**Statement.** Given a market's microstructure parameters — metaorder size-tail exponent α (hence flow-memory
γ = α − 1), impact-decay exponent β, metaorder duration distribution, latent-liquidity depth/renewal rates,
and a population of feedback (trend-reactive) agents with memory kernel — derive the sign structure of the
return autocovariance function across horizons: predict *where* the reversal→momentum→reversal crossovers sit
and their magnitudes.

**Current status: entirely empirical/ad hoc.** The stylized sign structure (§2.1) has no derivation. The
microstructure literature (§2.3) explains near-zero autocorrelation at trade-to-week horizons via the
β = (1−γ)/2 balance, and stops. Behavioral HAMs (Brock–Hommes, Chiarella, He–Li; continuous-time versions via
stochastic delay differential equations) produce trend-and-reversal endogenously — with the oscillation
timescale set by the *assumed* chartist memory length, i.e., the horizon is an input, not an output. Farmer's
market-force/ecology line ("Market Force, Ecology and Evolution"; Scholl–Calinescu–Farmer PNAS 2021) says
trend-follower capital density determines trend amplification and induced oscillation — the right causal
language, simulation-level only.

**Why it is hard:** bridging ≥3 orders of magnitude in timescale; the momentum band plausibly emerges from the
*interaction* of slow metaorder execution, slow capital reallocation, and herding — a multi-timescale,
non-equilibrium closure problem. **Assessment: under-explored more than deep.** The ingredients exist
(propagator + LMF + LLOB + fair-pricing condition of Farmer–Gerig–Lillo–Waelbroeck + HAM feedback); nobody has
assembled them into a single model and computed Cov(r_t, r_{t+τ}) as a function of τ. A tractable first
target: compute the full autocovariance function of returns in a propagator model with *two* metaorder
populations (informed slow, feedback fast) and check whether a positive-autocorrelation band appears between
the flow-memory scale and the capital-reallocation scale. This directly addresses the horizon-mismatch
question that motivated this research thread.

### OP2 — Rigorous minority-game phase transition and self-organized marginal efficiency

**Statement.** (a) Prove, at the mathematician's standard, the MG phase diagram (existence of the
thermodynamic limit, location of α_c, behavior of predictability H) currently known only via replica/GFA.
(b) Harder and more important: prove that grand-canonical entry/exit dynamics *converge to* the critical
surface (self-organized marginal efficiency) rather than merely being consistent with it.

**Assessment: genuinely deep.** (a) is SK-model-hard — the tools (Guerra interpolation, Talagrand,
Panchenko) exist for spin glasses but the MG's non-Hamiltonian, adaptive dynamics resist them; (b) adds
non-equilibrium self-organization, for which no general rigorous machinery exists. Payoff if solved: the first
theorem-level statement of "markets are pinned at the efficiency phase boundary" — the rigorous version of
Grossman–Stiglitz in a dynamic setting.

### OP3 — Is Hawkes near-criticality real or an identifiability artifact?

**Statement.** Characterize precisely when a branching ratio n → 1 is identifiable from event data against the
alternatives (time-varying exogenous intensity, misspecified/heavy-tailed kernels, latent common factors).
Provide finite-sample tests with controlled size, and re-assess the empirical "critical reflexivity" claims
(Hardiman–Bercot–Bouchaud 2013; Filimonov–Sornette) under them.

**Assessment: under-explored and tractable** — mostly hard statistics (identifiability theory for
self-exciting point processes) rather than deep probability. High value: it decides whether the *one*
rigorous criticality framework (§1.3) actually applies to markets, or whether even the best case of
"markets are critical" evaporates under honest econometrics.

### OP4 — Quantitative no-good-deal bounds on multi-horizon predictability

**Statement.** FTAP says nothing about magnitudes. Build the theory that links a bound on the SDF volatility /
maximal Sharpe ratio (Hansen–Jagannathan, Cochrane–Saá-Requejo) plus explicit frictions (transaction costs,
capital constraints à la Shleifer–Vishny limits-to-arbitrage) to a *bound on the admissible autocovariance
function of returns across horizons* — i.e., "given measured arbitrage capital and cost structure, at most
this much momentum at horizon τ is consistent with equilibrium."

**Assessment: moderately explored in disconnected pieces** (good-deal bounds; frictional FTAP à la
Guasoni–Rásonyi–Schachermayer; limits-to-arbitrage) — the synthesis into horizon-resolved predictability
bounds appears not to exist. Tractable in stylized settings; would give the first *quantitative* bridge
between the arbitrage-theoretic layer (§1) and the empirical layer (§2), and a falsifiable version of
"markets are as efficient as the arbitrage industry can afford to make them."

---

## 5. Core reading list

**Arbitrage / martingale theory:** Dalang–Morton–Willinger 1990; Delbaen–Schachermayer 1994, 1998; Rogers,
*Arbitrage with fBm*, Math. Finance 1997; Guasoni, Math. Finance 2006; Guasoni–Rásonyi–Schachermayer, Ann.
Appl. Prob. 2008; Karatzas–Kardaras (numéraire portfolio, NUPBR).
**Classical EMH:** Samuelson 1965; Fama 1970, 1991; LeRoy 1973; Lucas 1978; Grossman–Stiglitz 1980.
**Variance ratios / horizon structure:** Lo–MacKinlay 1988, 1990; Jegadeesh 1990; De Bondt–Thaler 1985.
**Momentum empirics:** Jegadeesh–Titman 1993; Moskowitz–Ooi–Pedersen 2012; Asness–Moskowitz–Pedersen 2013;
Lempérière et al. 2014; Daniel–Moskowitz 2016; McLean–Pontiff 2016; Goyal–Jegadeesh 2018.
**Order flow & impact:** Bouchaud–Gefen–Potters–Wyart 2004; Lillo–Farmer 2004; Lillo–Mike–Farmer 2005;
Bouchaud–Farmer–Lillo 2008; Toth et al. 2011; Donier et al. 2015 (LLOB); Bouchaud–Bonart–Donier–Gould,
*Trades, Quotes and Prices* (CUP 2018), ch. 13 (propagator); arXiv:2506.07711; arXiv:2601.23172.
**Criticality / stat-mech:** Challet–Marsili–Zhang, *Minority Games* (OUP 2005); Coolen (OUP 2005);
Heimel–Coolen 2001; Cont–Bouchaud 2000; Gabaix et al. 2003/2006 + Lux critique; arXiv:2407.10284 (SOC review
2024); Jaisson–Rosenbaum 2015/2016; El Euch–Rosenbaum; Hardiman–Bercot–Bouchaud 2013; Filimonov–Sornette
2012 and critiques.
**AMH / HAM:** Lo JPM 2004; Lo–Zhang, *The Adaptive Markets Hypothesis* (OUP 2024); Brennan–Lo 2011;
Brock–Hommes 1997, 1998; Hommes, *Heterogeneous Agent Models in Finance* (survey); Scholl–Calinescu–Farmer,
PNAS 2021.

---

## 6. Bottom line for this project

1. Arbitrage theory (the only fully rigorous layer) is *structurally incapable* of saying anything about
   momentum magnitudes or horizons — do not look there for constraints beyond the free-lunch boundary; look
   at OP4 for how it *could* be made to say something.
2. The best-established quantitative science is the order-flow/impact layer (§2.3) — exponent-level verified,
   partially derived, and stops exactly where momentum begins. The horizon gap (OP1) is real, matches this
   project's motivating question, and looks under-explored rather than fundamentally blocked.
3. Treat all criticality language as HEURISTIC by default. The two exceptions with rigorous content are the
   Hawkes scaling limits (subject to OP3's identifiability caveat) and the LLOB derivation of square-root
   impact. The Minority Game is the right *conceptual* formalization of the efficient/inefficient phase
   boundary but is physics-exact only, and unmapped to data.
4. Recommended first target: **OP1** (tractable, directly motivated, assembles existing machinery), with
   **OP3** as a secondary statistically-flavored target. OP2 is the deep prize but likely a multi-year
   spin-glass-grade effort.
