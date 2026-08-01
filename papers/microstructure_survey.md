# Market Microstructure and Price Formation — Mathematical State of the Art

**Survey date:** 2026-08-01
**Scope:** (i) emergence of continuous-time price processes from discrete LOB/order-flow
dynamics; (ii) existence/uniqueness/stability of equilibria in non-toy microstructure models;
(iii) the order-flow-imbalance / price-impact relationship; (iv) gaps between what is
empirically robust and what is proven.
**Method:** literature survey (web-verified citations); no new results claimed here. Where I
could not confirm a claim's proof status, that uncertainty is stated explicitly.

Canonical background texts: Bouchaud, Bonart, Donier & Gould, *Trades, Quotes and Prices*
(CUP, 2018); Abergel et al., *Limit Order Books* (CUP, 2016); Çetin & Danilova, *Dynamic
Markov Bridges and Market Microstructure* (Springer, 2018).

---

## 1. What is actually PROVEN

### 1.1 Scaling limits: discrete order flow → continuous-time prices

These are genuine theorems (functional LLNs/CLTs), each for a *specific model class*:

- **Cont & de Larrard (2013)**, "Price dynamics in a Markovian limit order market," *SIAM J.
  Fin. Math.* — best-bid/best-ask queueing model with Poissonian flows; heavy-traffic limit:
  the price converges to a Brownian motion with volatility given *explicitly* in terms of
  order-arrival/cancellation rates and depth. One of the few results deriving a volatility
  formula from flow statistics. (Precursor: Cont, Stoikov & Talreja 2010, *Oper. Res.*)
- **Abergel & Jedidi (2013)**, *IJTAF* — full Markovian LOB with Poisson flows: positive
  recurrence/ergodicity via Lyapunov functions, and asymptotically diffusive price.
  **Abergel & Jedidi (2015)**, *SIAM J. Fin. Math.* — extends stability and the diffusive
  limit to Hawkes-driven flows with exponential kernels (short memory).
- **Horst & Paulsen (2017)**, *Math. Oper. Res.* — law of large numbers: rescaled LOB volume
  densities converge to a deterministic coupled PDE system. Second-order (fluctuation) limits:
  Horst & Kreher; SPDE limits: Bayer, Horst & Qiu (2017).
- **Horst & Xu** ([arXiv:1709.01292](https://arxiv.org/abs/1709.01292)) — scaling limit for a
  LOB *driven by Hawkes random measures* with state-dependent intensities: limit is a coupled
  SDE–ODE–Volterra system; the limiting price is still of diffusive type. A 2025 follow-up
  ([arXiv:2511.18117](https://arxiv.org/html/2511.18117)) adds liquidity migration, again with
  a diffusive limit.
- **Bacry, Delattre, Hoffmann & Muzy (2013)**, *Stoch. Proc. Appl.* — LLN and FCLT for
  multivariate Hawkes processes; their microstructure price model rigorously reproduces the
  signature plot and the Epps effect in the limit.
- **Jaisson & Rosenbaum (2015, 2016)**, *Ann. Appl. Prob.* — nearly-unstable Hawkes processes
  (branching ratio → 1): with light-tailed kernels the rescaled intensity converges to a CIR
  process (Heston-type volatility); with heavy-tailed kernels (tail index α ∈ (1/2,1)) the
  limit is a *rough* fractional diffusion with Hurst H = α − 1/2. **El Euch, Fukasawa &
  Rosenbaum (2018)**, *Finance & Stochastics*, "The microstructural foundations of leverage
  effect and rough volatility" — a Hawkes-based tick-by-tick model whose scaling limit is
  rough Heston, with the leverage effect emerging from bid/ask asymmetry. All rigorous.
  Extension: quadratic Hawkes → "super-Heston" rough volatility with Zumbach effect
  (Dandapani, Jusselin & Rosenbaum, *Quant. Fin.* 2021; empirical QHawkes: Blanc, Donier &
  Bouchaud 2017).

**Honest framing of 1.1.** What is proven is: *there exist* order-flow models whose scaling
limits are diffusions, PDE systems, or rough-volatility processes. It is **not** proven that
the empirical statistics of real order flow *force* any of these limits, and no result yet
gives a **full LOB** (book profile + price jointly) whose limit has rough volatility — the
rough-vol results are for price/intensity processes only, while all full-book limits to date
land on Brownian/PDE-type objects (see Open Problem 3).

### 1.2 Equilibrium existence and uniqueness in strategic models

- **Kyle (1985)**, *Econometrica* — discrete/static model: linear equilibrium exists and is
  unique *within the linear class*.
- **Back (1992)**, *Rev. Fin. Studies* — continuous-time Kyle: equilibrium existence for
  general (non-Gaussian) fundamental distributions, uniqueness *within a class of smooth
  Markovian pricing rules*. The Markov-bridge machinery is systematized in Çetin & Danilova's
  book (2018).
- **Cho (2003)**, *Finance & Stochastics* ([link](https://link.springer.com/article/10.1007/s007800200078)) —
  uniqueness on a larger class of price processes; risk-averse extensions.
- **Back & Baruch (2004)**, *Econometrica* — existence of equilibrium in a dynamic
  Glosten–Milgrom model with a strategic insider, and convergence of Glosten–Milgrom to Kyle
  in the frequent-trading limit. This is the main rigorous bridge between the two canonical
  model families.
- **Collin-Dufresne & Fos (2016)**, *Econometrica* — Kyle equilibrium with stochastic
  noise-trader volatility (existence). Recent variants: "Kyle's model with stochastic
  liquidity" (*Finance & Stochastics*, 2025).
- **Global uniqueness is NOT proven.** The first uniqueness result *without structural
  restrictions on the equilibrium class* appears to be
  [arXiv:2506.12281](https://arxiv.org/html/2506.12281) (2025), via a coupled FBSDE
  characterization — and it holds **only for small time horizon**. General-horizon,
  general-distribution uniqueness (and any serious stability theory) remains open (see Open
  Problem 2).
- **Lasry & Lions price-formation free-boundary PDE (2007)**: well-posedness is settled —
  **Caffarelli, Markowich & Pietschmann (2011)** proved global existence, regularity, and
  asymptotics by transforming to the heat equation
  ([arXiv:1105.1121](https://arxiv.org/pdf/1105.1121)); Neumann-boundary version in
  Caffarelli, Markowich & Wolfram ([arXiv:1106.3851](https://arxiv.org/abs/1106.3851)).
  Caveat: the model is a stylized mean-field description whose *derivation from order-book
  dynamics is itself heuristic*.
- **Mean-field games of execution**: Cardaliaguet & Lehalle (2018), "Mean field game of
  controls and an application to trade crowding," *Math. Fin. Econ.* — existence/uniqueness
  in that MFG class. Rigorous, but impact there is *assumed* (linear), not derived.

### 1.3 No-arbitrage constraints on price impact (theorems, not fits)

- **Huberman & Stanzl (2004)**, *Econometrica*, "Price manipulation and quasi-arbitrage" —
  if permanent impact is time-stationary and there is no quasi-arbitrage, **permanent impact
  must be linear** in traded quantity. A genuine impossibility-style theorem.
- **Gatheral (2010)**, *Quant. Fin.*, "No-dynamic-arbitrage and market impact" — in
  transient-impact (propagator) models: nonlinear instantaneous impact combined with
  exponential decay admits price manipulation; consistency requires a coupled constraint
  between the concavity exponent of impact and the decay exponent of the kernel. (Some steps
  are computational/example-based rather than a full classification.)
- **Alfonsi, Schied & Slynko (2012)** — for linear transient impact, nonincreasing convex
  nonnegative decay kernels exclude price manipulation; with Obizhaeva–Wang (2013) and
  Gatheral, Schied & Slynko (2012, Fredholm approach), **optimal execution under linear
  transient impact is essentially a solved area** — it should not be listed as open.
- **Jusselin & Rosenbaum (2020)**, *Math. Fin.*, "No-arbitrage implies power-law market
  impact and rough volatility" ([arXiv:1805.07134](https://arxiv.org/pdf/1805.07134)) — in a
  linear-propagator framework with Hawkes-type metaorder flow, absence of arbitrage in the
  scaling limit **forces** the metaorder impact function to be a power law, with a one-to-one
  correspondence between the impact exponent and the Hurst exponent of volatility (H ≈ 0
  gives approximately square-root behavior). Rigorous (via hyper-rough Volterra equations),
  but **conditional on linearity of the pricing rule** — it is the strongest known
  "derivation-shaped" result on impact, not an unconditional derivation.

### 1.4 Point-process infrastructure

Hawkes cluster representation (Hawkes & Oakes 1974); stability of nonlinear Hawkes
(Brémaud & Massoulié 1996, *Ann. Prob.*); LLN/CLT (Bacry et al. 2013). Solid and standard —
*in the subcritical, short-to-moderate-memory regime*. Stability/ergodicity theory **at or
near criticality with state dependence** is largely missing (relevant to OP3).

---

## 2. EMPIRICALLY ROBUST but not derived from first principles

- **The square-root impact law.** Peak impact of a metaorder of volume Q:
  I(Q) ≈ Y·σ·(Q/V)^δ with δ ≈ 0.4–0.7 and prefactor Y = O(1). Documented across equities
  (Almgren et al. 2005; Tóth et al. 2011, *PRX*; Bershova & Rakhlin 2013), futures, options,
  and Bitcoin (Donier & Bonart 2015); crossover to linear at small Q (Bucci et al. 2019,
  *PRL*). Recent large-scale evidence is unusually strong: **Sato & Kanazawa's complete
  Tokyo Stock Exchange survey** finds δ = 1/2 "strictly universal" across thousands of
  stocks, with apparent dispersion attributable to finite-sample effects
  ([arXiv:2411.13965](https://arxiv.org/pdf/2411.13965)); the "double square-root law"
  follow-up ([arXiv:2502.16246](https://arxiv.org/pdf/2502.16246)) finds impact unchanged
  under scrambling of trader identities — evidence for a **mechanical** (order-flow driven),
  not informational, origin.
  **Status: repeatedly observed; NOT derived from any first-principles, generally accepted
  model.** What exist are *conditional derivations inside specific frameworks* (Section 3)
  plus the conditional no-arbitrage result of Jusselin–Rosenbaum (Section 1.3).
  Complication: the "second" square-root law (impact ∝ √participation-rate at high rates,
  [arXiv:2311.18283](https://arxiv.org/abs/2311.18283)) is in tension with older claims of
  rate-independence, so the empirical target itself has unresolved structure.
- **Linearity of price change in order-flow imbalance (OFI).** Cont, Kukanov & Stoikov
  (2014), *J. Fin. Econometrics* ([arXiv:1011.6402](https://arxiv.org/pdf/1011.6402)):
  over short windows, price changes are linear in OFI with slope inversely proportional to
  depth; robust across stocks and timescales. The supporting argument (stylized book of
  constant depth) is heuristic; no derivation exists in a strategic equilibrium model.
  Note: they also show the aggregate volume–return "square-root" relation partly *dissolves*
  once conditioned on OFI — the metaorder square-root law (above) and the aggregate
  volume-return relation are distinct facts and should not be conflated.
- **Long memory of order signs.** Sign autocorrelation decays as n^(−γ), γ ∈ [0.4, 0.7]
  (Lillo & Farmer 2004; Bouchaud, Gefen, Potters & Wyart 2004). The *mechanism* — splitting
  of Pareto-distributed metaorders — has a clean semi-derivation (Lillo, Mike & Farmer 2005:
  γ = α_size − 1) with direct broker-data support (Tóth et al. 2015). Robust empirics,
  mechanism plausible, but the size-distribution input is itself unexplained.
- **The diffusivity fine-tuning ("efficiency paradox").** Long-memory signs would make
  prices strongly predictable unless the response/propagator decays as τ^(−β) with
  β ≈ (1−γ)/2 — and empirically it does (Bouchaud et al. 2004; Bouchaud, Kockelkoren &
  Potters 2006, "liquidity molasses"). The balance is *observed*, and *imposed* in propagator
  models; the only derivation-shaped explanation is again Jusselin–Rosenbaum's no-arbitrage
  argument in a linear framework. Why the market self-organizes to this critical balance is
  not proven (Open Problem 4). Still an active topic in 2026
  ([arXiv:2606.16269](https://arxiv.org/html/2606.16269)).
- **Hawkes near-criticality of order flow.** Estimated branching ratios ≈ 0.9–1 (Hardiman,
  Bercot & Bouchaud 2013, [arXiv:1302.1405](https://ar5iv.labs.arxiv.org/html/1302.1405)) —
  but **Filimonov & Sornette** ([arXiv:1308.6756](https://arxiv.org/pdf/1308.6756)) showed
  the criticality index estimate suffers severe upward biases from kernel misspecification,
  edge effects, and outliers. "Markets sit at criticality" is *supported-but-contested*: not
  proven, and arguably not even cleanly identified from data. Treat as an empirical
  hypothesis with a known identification problem, not a stylized fact.

---

## 3. CONJECTURED / heuristic

- **Latent order book & locally linear liquidity (LLOB).** Tóth et al. (2011) posit a
  V-shaped latent liquidity profile vanishing linearly at the price; Donier, Bonart,
  Mastromatteo & Bouchaud (2015) formalize this as a reaction-diffusion continuum model in
  which the square-root law *follows*. But the continuum model is a mean-field physics
  ansatz — it is not derived from any agent-level model by a proven hydrodynamic limit.
  (Hydrodynamic limits *do* exist for zero-intelligence books, e.g.
  [arXiv:1411.7502](https://arxiv.org/pdf/1411.7502), but not for latent books with
  strategic refill.) Simulation support: ε-intelligence agent-based models reproduce the
  square root (Mastromatteo, Tóth & Bouchaud 2014) — numerics, not proof.
- **"Fair pricing" derivation.** Farmer, Gerig, Lillo & Waelbroeck (2013): martingale prices
  + fair-pricing condition + Pareto-3/2 metaorder sizes ⟹ square-root impact. Heuristic
  equilibrium argument whose output exponent is inherited from an assumed input distribution;
  circularity concerns are well known.
- **Bayesian Glosten–Milgrom derivation.** Saddier & Marsili (*J. Stat. Mech.* 2024,
  [arXiv:2303.08867](https://arxiv.org/html/2303.08867v4)): square root emerges from market
  makers' Bayesian over-estimation of metaorder flow. Internally coherent, but again a
  derivation *inside* a stylized model with strong informational assumptions — notable
  because it gets square-root from an *informational* channel just as the newest TSE data
  points *mechanical*. The two stories currently coexist unreconciled.
- **Self-organized criticality / reflexivity narratives** (order flow poised at branching
  ratio 1 as an attractor): heuristic, with the identification caveats above.
- **Universality of the impact prefactor Y** and rate-(in)dependence of peak impact:
  conjectured/unsettled; the "two square-root laws" analysis suggests structure beyond the
  classic statement.
- **Aggregate ("inelastic markets") impact** (Gabaix–Koijen; microstructural reading in
  [arXiv:2108.00242](https://arxiv.org/pdf/2108.00242)): influential, heuristic; the link
  between metaorder-level square-root impact and macro-level price multipliers is an open
  modeling question, not a theorem.

---

## 4. Sharpest open problems

**OP1 — Microfoundation and universality class of the square-root law.**
*Statement.* Exhibit a class of many-agent LOB models — state-dependent order flow including
splitting of heavy-tailed metaorders, plus an endogenous (possibly strategic) liquidity-refill
mechanism — and prove that the expected peak impact of a metaorder of volume Q scales as
σ·(Q/V)^(1/2) in a suitable scaling limit, *uniformly over the class*; characterize the
boundary of the universality class (which flow/refill statistics change the exponent).
*Status.* Conditional derivations exist (LLOB continuum; no-arbitrage linear-propagator;
Bayesian GM), but each assumes a key structural ingredient one would want derived (linear
latent profile; linear pricing rule; specific priors). No hydrodynamic-limit theorem covers
books with self-exciting, long-memory flow and strategic refill.
*Why open.* Genuinely hard on the interacting-particle side (long-range-dependent input,
moving free boundary, strategic feedback), but also under-explored: rigorous-probability
tools (hydrodynamic limits to Stefan-type free-boundary problems, propagation of chaos) have
mostly been applied to zero-intelligence flows. *Angle of attack:* (a) extend
Jusselin–Rosenbaum beyond linear pricing rules; (b) prove a hydrodynamic limit from a
particle-level latent book to the LLOB PDE, turning the physics derivation into a two-step
theorem. The exceptionally clean Sato–Kanazawa empirics make this a well-posed target with a
falsifiable exponent. Verdict: hard-but-attackable; the most attractive problem on this list.

**OP2 — Global uniqueness and stability of Kyle–Back equilibria.**
*Statement.* Continuous-time Kyle–Back with general fundamental distribution and dynamic
noise-trading volatility: prove or disprove uniqueness of equilibrium *among all admissible
equilibria* (not merely within smooth/Markovian-bridge pricing-rule classes) on an arbitrary
horizon; and establish stability — convergence of discrete-time/Glosten–Milgrom equilibria
to the continuous-time equilibrium beyond the cases in Back–Baruch (2004).
*Status.* Existence: broadly proven. Uniqueness: only within restricted classes (Back 1992;
Cho 2003), or unrestricted but **small-time** via FBSDEs
([arXiv:2506.12281](https://arxiv.org/html/2506.12281)).
*Why open.* The equilibrium fixed point (pricing rule ↔ insider strategy) is equivalent to a
coupled, degenerate FBSDE with a singular terminal condition; no monotonicity/contraction
structure is known globally. This is a "deep but conventional" open problem: the tools (FBSDE
well-posedness, optimal-transport constraints) are identified and the small-time result gives
a concrete extension target. No impossibility result is known; multiplicity on long horizons
is a live possibility and would itself be a publishable answer.

**OP3 — A full limit-order-book scaling limit with rough volatility.**
*Statement.* Construct a LOB model with state-dependent, nearly-unstable, heavy-tailed
self-exciting order flow, prove (a) well-posedness/stability of the pre-limit model and (b) a
joint functional limit theorem in which the mid-price converges to a rough-volatility process
(rough Heston or super-Heston) *and* the rescaled book profile converges to a nontrivial
limit.
*Status.* Price-only versions are theorems (Jaisson–Rosenbaum 2016; El Euch et al. 2018).
All *full-book* limits to date (Cont–de Larrard; Abergel–Jedidi; Horst–Paulsen; Horst–Xu,
including the Hawkes-driven and 2025 liquidity-migration versions) produce Brownian/PDE-type
limits because they stay in short-memory or subcritical regimes.
*Why open.* Structural gap in the probability toolkit: ergodicity and limit theory for
*near-critical, state-dependent* Hawkes systems coupled to an infinite-dimensional book state
does not exist; criticality destroys the Lyapunov/Foster arguments underlying all current
book-stability proofs. Hard, but with a visible incremental route (graft Jaisson–Rosenbaum
heavy-tail asymptotics onto the Horst–Xu coupled-limit machinery, first for a two-queue
Cont–de Larrard-type book). Verdict: genuinely difficult; under-explored at the interface
rather than blocked by any known obstruction.

**OP4 — The diffusivity balance as an equilibrium theorem (endogenous fine-tuning).**
*Statement.* Build a model with two strategic populations — liquidity takers whose optimal
splitting of Pareto-sized metaorders generates sign autocorrelation exponent γ endogenously,
and competitive liquidity providers choosing a response/propagator — and prove that *every*
equilibrium satisfies the balance β = (1−γ)/2 (diffusive, unpredictable prices), together
with local stability: perturbations of flow persistence induce liquidity responses restoring
diffusivity.
*Status.* The balance is empirically observed (Section 2) and *imposed* in propagator
models; Jusselin–Rosenbaum derive it from no-arbitrage within a linear pricing framework,
which is an axiom on prices, not an equilibrium of optimizing agents.
*Why open.* No existing equilibrium framework accommodates long-range-dependent strategic
order flow (MFG theory with fractional/long-memory controls is embryonic). More
under-explored than deep, in my assessment — but with a structural caveat: the propagator is
not cleanly identifiable from public data (impact vs. forecasting confound; cf. the
mechanical-vs-informational ambiguity and Filimonov–Sornette-type identification problems),
so empirical discrimination between candidate equilibrium models will be limited. Any attack
should state up front which observable *would* distinguish its equilibrium from the imposed
balance.

**Deliberately NOT listed as open** (well-understood; do not manufacture problems here):
optimal execution under linear transient impact (solved: Obizhaeva–Wang, Alfonsi–Schied,
Gatheral–Schied–Slynko); linearity of permanent impact under no-quasi-arbitrage
(Huberman–Stanzl — a closed theorem); existence of Kyle equilibrium in Gaussian and many
non-Gaussian settings; ergodicity of Markovian Poisson-flow books (Abergel–Jedidi);
subcritical Hawkes stability (Brémaud–Massoulié); well-posedness of the Lasry–Lions
price-formation PDE (Caffarelli–Markowich et al.).

---

## 5. Key sources (primary ones actually consulted or verified this pass)

- Jusselin & Rosenbaum (2020), *Math. Fin.* — [arXiv:1805.07134](https://arxiv.org/pdf/1805.07134)
- Kyle–Back uniqueness, small time — [arXiv:2506.12281](https://arxiv.org/html/2506.12281);
  Cho (2003) — [Springer](https://link.springer.com/article/10.1007/s007800200078);
  stochastic liquidity — [Fin. & Stoch. 2025](https://link.springer.com/content/pdf/10.1007/s00780-025-00574-4.pdf)
- Square-root universality (TSE) — [arXiv:2411.13965](https://arxiv.org/pdf/2411.13965);
  double square-root / mechanical origin — [arXiv:2502.16246](https://arxiv.org/pdf/2502.16246);
  two square-root laws — [arXiv:2311.18283](https://arxiv.org/abs/2311.18283);
  Bayesian theory — [arXiv:2303.08867](https://arxiv.org/html/2303.08867v4);
  Bouchaud's overview — [substack](https://bouchaud.substack.com/p/the-square-root-law-of-market-impact)
- Lasry–Lions PDE — [arXiv:1105.1121](https://arxiv.org/pdf/1105.1121),
  [arXiv:1106.3851](https://arxiv.org/abs/1106.3851)
- Hawkes-driven LOB limits — [arXiv:1709.01292](https://arxiv.org/pdf/1709.01292),
  [arXiv:2511.18117](https://arxiv.org/html/2511.18117);
  Hawkes-LOB long-time behavior — [SIAM](https://dx.doi.org/10.1137/15M1011469)
- Criticality debate — [arXiv:1302.1405](https://ar5iv.labs.arxiv.org/html/1302.1405),
  [arXiv:1308.6756](https://arxiv.org/pdf/1308.6756)
- OFI — Cont, Kukanov & Stoikov, [arXiv:1011.6402](https://arxiv.org/pdf/1011.6402)
- Long memory / diffusivity — Lillo & Farmer (2004)
  [pdf](https://oms-inet.files.svdcdn.com/production/files/longmemory.pdf?dm=1553075547);
  recent: [arXiv:2606.16269](https://arxiv.org/html/2606.16269),
  [arXiv:2509.05065](https://arxiv.org/pdf/2509.05065)

Classical references cited from standard knowledge (not re-fetched this pass; page-level
details should be re-verified before quoting in a paper): Kyle (1985); Back (1992);
Back & Baruch (2004); Collin-Dufresne & Fos (2016); Huberman & Stanzl (2004); Gatheral
(2010); Alfonsi–Schied–Slynko (2012); Obizhaeva & Wang (2013); Cont & de Larrard (2013);
Abergel & Jedidi (2013); Horst & Paulsen (2017); Bacry–Delattre–Hoffmann–Muzy (2013);
Jaisson & Rosenbaum (2015, 2016); El Euch–Fukasawa–Rosenbaum (2018); Brémaud & Massoulié
(1996); Tóth et al. (2011); Donier–Bonart–Mastromatteo–Bouchaud (2015);
Farmer–Gerig–Lillo–Waelbroeck (2013); Lillo–Mike–Farmer (2005); Bouchaud et al. (2004, 2006);
Cardaliaguet & Lehalle (2018); Huang–Lehalle–Rosenbaum (2015).
