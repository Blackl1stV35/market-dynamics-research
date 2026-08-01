# Heterogeneous-Agent and Statistical-Mechanics Approaches to Markets: What Is Proven, What Is Robust, What Is Conjectured

Literature survey, 2026-08-01. Area: mean-field games (MFG) in finance; heterogeneous
agent models (HAMs); self-organized criticality (SOC) / power-law claims for markets;
Kyle-model strategic trading equilibria. Discipline: claims are sorted by epistemic
status (PROVEN / EMPIRICALLY ROBUST / CONJECTURED), with the sharpest open problems
at the end. Verified against the literature via web search on 2026-08-01; arXiv IDs
given where known.

---

## 1. PROVEN — results with genuine mathematical rigor

### 1.1 Kyle-model equilibria: the rigorously solved benchmark

The Kyle model is the one corner of this whole area where "solved" means
theorem-level solved — but only on a surprisingly small island, and the boundary of
that island is well mapped.

**Static and discrete dynamic (Kyle 1985, *Econometrica*).** With a Gaussian asset
value, Gaussian noise trade, and a risk-neutral informed trader facing a competitive
market maker: existence and uniqueness of the *linear* equilibrium in one period;
existence of a linear recursive equilibrium in the N-auction dynamic model, with
convergence to a continuous-time limit. Uniqueness in the static model is within the
linear class (nonlinear equilibria are ruled out under additional conditions, but the
textbook statement is linear-class uniqueness).

**Continuous time (Back 1992, *RFS*).** Existence of equilibrium for a general
(atomless, not necessarily Gaussian) terminal-value distribution, with the pricing
rule characterized by a filtering/PDE structure; uniqueness holds *within the class
of pricing rules that are functions of cumulative order flow* (Markovian pricing
rules). This is the canonical rigorous non-Gaussian result — but note it is
continuous-time and risk-neutral; the discrete multi-period non-Gaussian problem has
no comparable theory.

**Where existence has been rigorously extended:**
- **Risk-averse insider:** Baruch (2002), Cho (2003); multidimensional risk-averse
  case: SIAM J. Fin. Math. (arXiv:2111.01957).
- **Risk aversion + non-Gaussian beliefs simultaneously:** Bose & Ekren, *Annals of
  Applied Probability* 33(6A), 2023 (arXiv:2008.06377): existence via a coupled
  quasilinear-parabolic / Fokker-Planck system with an optimal-transport-type
  terminal constraint — but only for **sufficiently small risk aversion** (the
  contraction argument fails otherwise). This smallness restriction is an honest
  marker of where the theory currently ends.
- **Dynamic private information:** Back & Pedersen (1998).
- **Stochastic noise-trader volatility:** Collin-Dufresne & Fos (*Econometrica*
  2016) — equilibrium exists and generates stochastic price impact and volatility;
  one of the few rigorous bridges from strategic trading to time-varying volatility.
- **Multiple insiders:** Holden & Subrahmanyam (1992) in discrete time; Back, Cao &
  Willard (*Econometrica* 2000) in continuous time: a **unique linear equilibrium
  exists iff the insiders' signals are imperfectly correlated; no linear equilibrium
  exists in continuous time with perfectly correlated (identical) signals** — the
  rat-race competition degenerates. This is a genuine, proven breakdown point of the
  framework, not a technicality: the continuous-time many-insider limit with common
  information is singular.
- **Structure of admissible pricing rules:** Çetin & Danilova (SIAM J. Control
  Optim., arXiv/DOI 10.1137/20M1319267) — general Kyle-Back models, showing which
  pricing rules can and cannot support equilibrium; see also their monograph
  *Dynamic Markets with Many Agents* / Markov-bridge line (Campi-Çetin-Danilova
  2011, SPA).

**Uniqueness beyond a structural class is essentially brand new.** Until very
recently *all* uniqueness results restricted the pricing rule (linear, Markovian).
A first global-uniqueness result for the continuous-time Kyle-Back model without
such structural restriction has only just been claimed (see arXiv:2506.12281, "A New
Approach for the Continuous Time Kyle-Back Strategic Insider Equilibrium Problem,"
2026, and references therein, incl. an FGV working paper "On uniqueness of
equilibrium in the Kyle model"). Status: recent, should be treated as
provisional until digested — but it marks uniqueness as an *active*, not settled,
frontier. Related 2026 activity: Kyle models with price-responsive traders
(arXiv:2601.09872), trading constraints (SIAM J. Control Optim. 21M1446617),
insider trading with penalties via quadratic BSDEs (arXiv:2311.12743).

**Honest summary of the solvable island:** risk-neutral or slightly-risk-averse,
continuous-time, effectively Gaussian-or-bridgeable value distributions, one insider
or a few with non-identical signals. Outside it — discrete multi-period non-Gaussian,
many insiders with nearly common information, meaningful risk aversion, and any
setting where the market maker is not a competitive filter — existence is open or
known to fail, and uniqueness is (with the one new exception above) open everywhere.

### 1.2 Mean-field games: rigorous theory, and what the finance applications actually assume

**The abstract theory is rigorous and mature.**
- Lasry & Lions (2006-07): the coupled HJB / Fokker-Planck system; existence under
  standard assumptions; **uniqueness under Lasry-Lions monotonicity**. Independent
  origin: Huang, Caines & Malhamé (2006), Nash-certainty-equivalence.
- Cardaliaguet's *Notes on Mean Field Games* (from Lions' Collège de France
  lectures) is the canonical rigorous entry point; Carmona & Delarue's two-volume
  *Probabilistic Theory of Mean Field Games* (2018) is the probabilistic treatise
  (FBSDE formulation, common noise, MFG of controls).
- **The convergence problem (does the MFG actually approximate N-player Nash?) is
  rigorously solved in important regimes:** Cardaliaguet, Delarue, Lasry & Lions
  (*The Master Equation and the Convergence Problem in Mean Field Games*, Princeton
  2019) prove convergence of closed-loop N-player equilibria with rates, *when the
  master equation is smooth* (in practice: under monotonicity/uniqueness). Lacker
  (arXiv:1808.02745, Ann. Appl. Probab.) proved a compactness-based convergence
  theorem **without uniqueness**: limit points of closed-loop N-player equilibria
  are weak MFG solutions; extensions with common noise (Lacker & Le Flem,
  arXiv:2107.03273) and interaction through controls (arXiv:2108.02992). Carmona &
  Lacker (Ann. Appl. Probab. 2015) gave the probabilistic weak formulation used by
  most finance applications.

**Rigorous MFG results in trading — with the key caveat.**
- Cardaliaguet & Lehalle, "Mean field game of controls and an application to trade
  crowding" (*Math. Fin. Econ.* 2018; arXiv:1610.09904): optimal liquidation where
  the permanent price move is driven by the *mean of the crowd's trading rate* —
  an MFG of controls; existence/uniqueness proven for their system.
- Explicitly solvable crowd-trading models: Neuman & Voß, "Trading with the Crowd"
  (arXiv:2106.09267); optimal liquidation MFGs (Fu-Graewe-Horst-Popier); relative
  performance criteria (Lacker & Zariphopoulou, *Math. Finance* 2019); systemic risk
  (Carmona-Fouque-Sun 2015). Recent: broker-vs-many-traders stochastic games
  (arXiv:2506.08992).
- **Caveat that defines Open Problem 1 below:** in *every* one of these, the price
  impact mechanism (Almgren-Chriss linear temporary/permanent impact, or a given
  kernel) is an **exogenous input**. The MFG rigorously determines equilibrium
  *flows given impact*; no MFG to date rigorously *derives* the empirical impact
  structure (concave/square-root impact, long-memory order flow) as an output.

**Rigorous mean-field / scaling limits of non-game market models.**
- Föllmer (1974) random economies; Föllmer & Schweizer (1993) diffusion limits of
  temporary price equilibria; Föllmer, Horst & Kirman (*J. Math. Econ.* 2005):
  rigorous existence/ergodicity of the price process for interacting heterogeneous
  agents in a random environment. Horst (2005, *Econ. Theory*) — non-ergodic asset
  prices, rigorous.
- Limit order books: Horst & Paulsen (*Math. OR* 2017, arXiv:1501.00843) — law of
  large numbers for LOBs (coupled nonlinear PDE/ODE limit); Horst & Kreher
  (arXiv:1502.04359, SIAM J. Fin. Math.) — state-dependent order flow; diffusion
  approximations (arXiv:1608.01795). Rigorous — but the order flows are
  *zero-intelligence* point processes, not optimizing agents.
- **The single best rigorous micro-to-macro stylized-fact result:** Hawkes-based
  microstructure converging to rough volatility with leverage effect (El Euch,
  Fukasawa & Rosenbaum 2018, "The microstructural foundations of leverage effect
  and rough volatility"). Genuine limit theorem — but the near-criticality of the
  Hawkes flow (branching ratio → 1) is a *scaling assumption*, an input, not derived
  from anyone's optimization. The pattern recurs: rigorous limits exist; criticality
  and impact shapes are always assumed, never earned.

### 1.3 Heterogeneous agent models: exactly what is proven

- **Brock & Hommes 1997 (*Econometrica*, "A Rational Route to Randomness") and 1998
  (*JEDC*, "Heterogeneous beliefs and routes to chaos in a simple asset pricing
  model").** What is actually rigorous: the deterministic skeleton's **local
  bifurcation results** — existence and location of period-doubling /
  Neimark-Sacker (Hopf) bifurcations of the fundamental steady state as the
  intensity of choice β increases, and existence of homoclinic bifurcations in
  limiting regimes (the "rational route to randomness"). What is **numerical, not
  proven**: the global chaotic dynamics — strange attractors, positive Lyapunov
  exponents, the coexisting-attractor structure — established via bifurcation
  diagrams and computed Lyapunov exponents, not theorems (the 1998 paper itself
  says "a mixture of local bifurcation theory and numerical methods"). The
  celebrated volatility-clustering-from-belief-switching story
  (Gaunersdorfer-Hommes et al.) is likewise simulation plus normal-form analysis.
- **Stochastic versions are essentially unproven territory.** The empirically
  estimated Brock-Hommes models are the deterministic map plus noise; there is no
  rigorous ergodicity theory, no proven stationary distribution, no proven tail
  behavior for the noisy fitness-switching model. (Contrast: the *non*-fitness-based
  interacting-agent line of Föllmer-Horst-Kirman does have rigorous ergodicity.)
- **Kirman's ant/herding model (1993)** is rigorously understood (a birth-death
  chain with known Beta-like stationary distribution); Alfarano, Lux & Wagner
  (2005/2008) get closed-form moments for simplified herding models via diffusion
  approximations (semi-rigorous: moment closure / approximation steps).
- **Lux & Marchesi (1999, *Nature*)**: simulation only. Lux's master-equation
  treatments use mean-field and moment-closure approximations that are heuristic in
  the mathematical sense. No theorem establishes that the Lux-Marchesi model has
  power-law return tails or long-memory volatility.
- **Minority Games (Challet-Marsili-Zhang).** "Exactly solvable" in the
  statistical-physics sense: replica method and generating-functional (De Dominicis)
  analysis give the phase transition at α_c ≈ 0.3374 between predictable and
  unpredictable phases, replica-symmetry-broken Nash equilibria, etc. **None of this
  is mathematically rigorous** — replica and generating-functional computations are
  physics-exact, not proofs. Rigorous spin-glass techniques (Guerra-Talagrand-style)
  have not, to my knowledge, been carried through for the MG. This is the clearest
  case in the whole area of "solved by physics standards, open by mathematics
  standards."
- **The one fully rigorous fat-tail mechanism in market-adjacent models is not
  agent-based at all:** Kesten-Goldie theory for stochastic recurrence equations
  X_{t+1} = A_t X_t + B_t, applied to GARCH: power-law tails of the stationary
  distribution with computable tail index (Kesten 1973; Mikosch & Stărică 2000;
  Buraczewski-Damek-Mikosch, *Stochastic Models with Power-Law Tails*, Springer
  2016). Light-tailed inputs, provably heavy-tailed outputs. This is the rigor
  benchmark any agent-based fat-tail claim should be reduced to (see Open Problem 3).

---

## 2. EMPIRICALLY ROBUST — solid data, heuristic theory

These are the facts a first-principles theory must reproduce; the current
"statistical mechanics" explanations of them are analogical or mechanical, not
derived from optimization.

1. **Stylized facts of returns (Cont 2001, *Quant. Fin.* — the canonical list):**
   heavy tails (tail index roughly 3-5, finite variance — *not* Lévy-stable),
   absence of linear autocorrelation, volatility clustering with slowly decaying
   ACF of |r|, leverage effect, aggregational Gaussianity. Extremely robust across
   assets, decades, countries.
2. **The "inverse cubic law"** for return tails and related power laws for volume
   and number of trades (Gopikrishnan-Plerou-Gabaix-Stanley 1998-2003). Robust as a
   heavy-tail description; the specific exponent-3 universality claim should be
   held more loosely — Clauset, Shalizi & Newman (SIAM Rev. 2009) showed how much
   published power-law fitting is unreliable, and stretched-exponential
   alternatives fit comparably in some studies (e.g., physics/0305089).
   **Explanation status:** Gabaix et al. (*Nature* 2003) derive the exponents from
   large-fund sizes (Zipf) plus square-root impact plus optimization — an actual
   economic mechanism, but its empirical foundations were sharply contested by
   Farmer & Lillo (*Quant. Fin.* 2004, "On the origin of power-law tails in price
   fluctuations") and Farmer et al. ("What really causes large price changes?" —
   answer: liquidity gaps in the book, not big volumes). The dispute was never
   cleanly resolved; treat the mechanism as contested.
3. **Long memory of order flow:** trade-sign autocorrelation decays as a
   non-integrable power law (Bouchaud-Gefen-Potters-Wyart 2004; Lillo & Farmer
   2004). Best-supported origin: **order splitting** (Lillo-Mike-Farmer model,
   2005) — strong recent quantitative confirmation from Tokyo Stock Exchange
   account-level data (Sato & Kanazawa, *Phys. Rev. Lett.* 131, 197401, 2023).
   The LMF model is a stochastic behavioral model; within-model derivations are
   semi-rigorous, and the *splitting behavior itself* is assumed, not derived from
   equilibrium optimization.
4. **The square-root impact law:** peak impact of a metaorder of size Q scales as
   σ√(Q/V), remarkably universal — equities across countries, futures, options,
   Bitcoin; still being confirmed and refined in 2024-2026 (arXiv:2411.13965 strict
   universality; arXiv:2606.24019; arXiv:2607.04280 showing order splitting *and*
   liquidity replenishment are jointly necessary). **Theory status:** the latent /
   locally-linear order book (LLOB) framework (Donier, Bonart, Mastromatteo &
   Bouchaud 2015) derives √Q from a reaction-diffusion PDE for latent liquidity —
   elegant, but the liquidity dynamics are posited, not derived from agents'
   optimization; Tóth et al. 2011 explicitly tie it to "the critical nature of
   liquidity." An exactly solvable microstructure model reconciling persistent
   order flow, square-root impact, and diffusive prices now exists
   (Kanazawa et al., arXiv:2502.17906, "Why do financial prices exhibit Brownian
   motion despite predictable order flow?") — again mechanical, not
   equilibrium-derived. No-arbitrage/martingale arguments show the three facts
   (long-memory flow, concave impact, diffusive prices) must be jointly fine-tuned
   (Jaisson 2015); *why the market self-tunes there is exactly the open question*.
5. **Hawkes near-criticality:** estimated branching ratios of order-flow
   self-excitation sit close to 1 (Hardiman-Bercot-Bouchaud 2013) — suggestive of
   near-criticality, but Filimonov & Sornette showed apparent criticality can be an
   artifact of model misspecification (unaccounted exogenous baseline
   nonstationarity). Robust as "high endogeneity," not robust as "critical point."

---

## 3. CONJECTURED — the SOC / "markets are critical" program, honestly assessed

**The claim.** Markets self-organize to the vicinity of a critical point (edge of
stability/chaos), which *explains* fat tails, long-range correlations, and
avalanche-like crashes without exogenous cause. Lineage: Bak-Paczuski-Shubik
(*Physica A* 1997); Cont-Bouchaud percolation herding (2000);
Challet-Marsili-Zhang's grand-canonical Minority Game (stylized facts appear near
its phase transition, with the suggestive mechanism that agents exploiting
predictability push the system toward the unpredictable critical region); modern
statement: Bouchaud, "The Self-Organized Criticality Paradigm in Economics &
Finance" (arXiv:2407.10284, 2024) — notably framed in conditional language
("may explain," "could offer"), plus the endogenous-liquidity-crisis line
(Fosset-Bouchaud-Benzaquen).

**Why skepticism is warranted — substantively, not rhetorically:**
1. **Observational equivalence.** LeBaron (2001, "Stochastic volatility as a simple
   generator of apparent financial power laws and long memory") showed a small,
   boring stochastic-volatility model reproduces the scaling evidence. Power-law
   *appearance* in finite samples does not discriminate critical dynamics from
   garden-variety mixture/SV mechanisms. Kesten theory (Section 1.3) shows heavy
   tails need no criticality at all.
2. **The tuning problem.** Cont-Bouchaud produces power laws only *at* percolation
   criticality — tuned, hence not *self*-organized; "self-organized percolation"
   patches are ad hoc. The grand-canonical MG's drift-to-criticality is a
   simulation observation plus physics arguments, not a theorem.
3. **The rigor gap is deeper than finance.** SOC is not rigorously established even
   for the original sandpile: avalanche-exponent power laws for the 2D
   Bak-Tang-Wiesenfeld / Abelian sandpile remain unproven; rigorous SOC exists only
   in stylized models via the modern program relating driven-dissipative dynamics
   to conservative phase transitions (activated random walks —
   Rolla-Sidoravicius-Zindy and successors). Nothing resembling a market model has
   a rigorous SOC theorem. Anyone claiming "markets are provably SOC" is claiming
   something not yet proven for sandpiles.
4. **Statistical critiques.** Clauset-Shalizi-Newman on power-law inference;
   Filimonov-Sornette on apparent Hawkes criticality; and the empirical SOC
   studies themselves (e.g., Bartolozzi et al. 2005) report inconsistencies with
   classical conservative SOC (laminar-time memory), retreating to "near-SOC."
5. **Log-periodic crash prediction (Sornette et al.)** — the most falsifiable
   branch of the criticality program — remains statistically contested; treat as
   conjecture with a mixed forecasting record.

**Fair statement of the current state:** "markets are highly endogenous/reflexive,
operate near marginal efficiency and marginal liquidity, and this is *suggestive*
of proximity to instability" is defensible. "Markets are self-organized critical"
is, as mathematics, entirely open — and as empirics, underdetermined against
non-critical alternatives.

---

## 4. OPEN PROBLEMS — the sharpest, most concrete

**OP1. A first-principles MFG that *outputs* the order-flow stylized facts.**
Construct a mean-field game (or prove none exists in a natural class) in which
optimizing agents — facing execution costs, information, and each other — generate
in equilibrium: (i) trade-sign autocorrelation ~ t^{-γ}, γ<1; (ii) concave
(√Q-like) metaorder impact; (iii) semimartingale/diffusive prices — with the impact
kernel determined *endogenously* by market clearing, not assumed. Every ingredient
exists separately: MFG of controls with price impact (Cardaliaguet-Lehalle),
order-splitting behavior (LMF, now empirically validated), mechanical consistency
(LLOB; Jaisson's fine-tuning relations; arXiv:2502.17906). No one has closed the
loop: it is an **open construction problem**, and I found no paper claiming it.
Verdict: **genuinely deep** — it requires non-Markovian MFGs with interaction
through controls where the fixed point runs over impact kernels, plus a reason the
equilibrium sits at the Jaisson-consistent (marginally efficient) point. Tractable
first bite: MFG limit of N optimal splitters against a liquidity-provider
population, asking only for (i)+(iii).

**OP2. Kyle beyond the solvable island.** Three precise sub-questions:
(a) global uniqueness of Kyle-Back equilibria without structural restrictions —
just cracked open (arXiv:2506.12281); verify, then extend to risk aversion /
dynamic information; (b) the many-insider mean-field limit: Back-Cao-Willard
equilibria exist for N insiders with imperfectly correlated signals but degenerate
as correlation → 1; is there a well-posed MFG-Kyle that is the N→∞ limit, and does
it regularize or inherit the degeneracy? (c) removal of Bose-Ekren's
small-risk-aversion restriction. Verdict: **active and hard but not hopeless**;
(b) appears genuinely **under-explored** — I found no rigorous mean-field-Kyle
convergence theorem — and is the natural meeting point of the MFG convergence
technology (Lacker; CDLL master equation) with the one rigorously solved
strategic-trading model.

**OP3. Rigorous stochastic dynamics for Brock-Hommes-type HAMs.** For the noisy
BH98 model at finite intensity of choice: prove existence/uniqueness of a
stationary distribution and ergodicity; then prove tail behavior of stationary
returns — ideally via reduction to a Kesten-type stochastic recurrence system with
regime-switching coefficients, importing Kesten-Goldie/ Buraczewski-Damek-Mikosch
technology to get a *computable tail index as a function of β* (and, as a harder
second step, quantitative bounds showing slowly-decaying ACF of squared returns).
Almost everything currently believed about this model is deterministic-skeleton
bifurcation analysis plus simulation. Verdict: **under-explored rather than deep**
— the tools (Markov chains in random environments, SRE tail theory, random
dynamical systems) exist and the model is low-dimensional. This is the most
attackable problem on this list and a natural first target for this project.

**OP4. A theorem-level SOC (or anti-SOC) result for any market model.** Either:
exhibit an agent-based market model with an explicit self-tuning mechanism and
*prove* convergence to a critical manifold with power-law avalanche statistics; or
prove a negative result — e.g., that the grand-canonical Minority Game's apparent
drift-to-criticality requires parameter tuning, or that a natural class of
adaptive-liquidity models has off-critical stationary states with merely apparent
scaling (formalizing LeBaron's critique). Verdict: the positive direction is
**very deep** — plausibly harder than rigorous sandpile SOC, which is itself open;
only the activated-random-walk program gives modern tools. The negative/
falsification direction is cheaper and scientifically valuable, but less glamorous.
Not recommended as a primary target; OP3 → OP2(b) → OP1 is the sensible escalation
path.

---

## 5. Key references (by section)

Kyle line: Kyle (Econometrica 1985); Back (RFS 1992); Holden-Subrahmanyam (JF 1992);
Foster-Viswanathan (JF 1996); Back-Pedersen (1998); Back-Cao-Willard (Econometrica
2000); Baruch (2002); Cho (2003); Campi-Çetin-Danilova (SPA 2011); Collin-Dufresne &
Fos (Econometrica 2016); Çetin-Danilova (SICON, 10.1137/20M1319267); Bose-Ekren (AAP
2023, arXiv:2008.06377; SIAM JFM, arXiv:2111.01957); arXiv:2506.12281;
arXiv:2601.09872; arXiv:2311.12743.

MFG: Lasry-Lions (2006-07); Huang-Caines-Malhamé (2006); Cardaliaguet, *Notes on
Mean Field Games*; Carmona-Delarue (Springer 2018, 2 vols.); Cardaliaguet-Delarue-
Lasry-Lions (Princeton 2019); Carmona-Lacker (AAP 2015); Lacker (arXiv:1808.02745);
Lacker-Le Flem (arXiv:2107.03273); arXiv:2108.02992; Cardaliaguet-Lehalle (MAFE
2018, arXiv:1610.09904); Neuman-Voß (arXiv:2106.09267); Carmona-Fouque-Sun (2015);
arXiv:2506.08992.

Mean-field limits / LOB: Föllmer (1974); Föllmer-Schweizer (1993);
Föllmer-Horst-Kirman (JME 2005); Horst (Econ Theory 2005); Horst-Paulsen (Math OR
2017, arXiv:1501.00843); Horst-Kreher (arXiv:1502.04359; arXiv:1608.01795);
El Euch-Fukasawa-Rosenbaum (2018).

HAM: Brock-Hommes (Econometrica 1997; JEDC 1998); Hommes-Wagener (2009 survey);
Gaunersdorfer-Hommes; Lux-Marchesi (Nature 1999); Kirman (1993);
Alfarano-Lux-Wagner (2005/2008); Challet-Marsili-Zhang (Minority Games; replica &
generating-functional literature, e.g. cond-mat/9904071, cond-mat/0007397,
cond-mat/0410335).

Tails/SRE rigor: Kesten (1973); Goldie (1991); Mikosch-Stărică (2000);
Buraczewski-Damek-Mikosch (Springer 2016); Klüppelberg-Pergamenchtchikov (2004).

Empirics/econophysics: Cont (QF 2001); Gopikrishnan et al. (1998-99); Gabaix et al.
(Nature 2003) vs Farmer-Lillo (QF 2004) and Farmer et al. ("What really causes
large price changes?"); Clauset-Shalizi-Newman (SIAM Rev 2009);
Bouchaud-Gefen-Potters-Wyart (2004); Lillo-Farmer (2004); Lillo-Mike-Farmer (2005);
Sato-Kanazawa (PRL 131, 197401, 2023); Tóth et al. (PRX 2011); Donier-Bonart-
Mastromatteo-Bouchaud (2015, LLOB); Jaisson (2015); arXiv:2502.17906;
arXiv:2411.13965; arXiv:2606.24019; arXiv:2607.04280; arXiv:2606.16269.

SOC: Bak-Paczuski-Shubik (Physica A 1997); Cont-Bouchaud (2000); Stauffer-Sornette
(1999); Bouchaud (arXiv:2407.10284, 2024); Fosset-Bouchaud-Benzaquen;
Hardiman-Bercot-Bouchaud (2013); Filimonov-Sornette (2012, 2015 critique); LeBaron
(QF 2001); Bartolozzi et al. (Physica A 2005); Rolla-Sidoravicius-Zindy (activated
random walks / rigorous SOC program).
