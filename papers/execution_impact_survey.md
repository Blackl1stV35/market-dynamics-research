# Optimal Execution and Market Impact — Survey of the Rigorous State of the Art

*Literature survey, 2026-08-01. Area: Almgren-Chriss and extensions; the square-root impact
law (derived vs fitted); transient vs permanent impact and decay kernels; adversarial /
game-theoretic optimal execution. Companion to the open-problems scoping pass (README).*

*Discipline note: claims below are labeled by epistemic status — PROVEN (theorem under
stated assumptions), EMPIRICAL (robustly replicated data regularity), CONJECTURED, OPEN.
"Proven" never means "true of markets"; it means "true of the stated model".*

---

## 0. The cast of models

Three broadly separate modeling layers exist, and it matters that they are separate:

- **L1 — Order-flow / microstructure layer**: latent order book models (Tóth et al. 2011;
  Donier-Bonart-Mastromatteo-Bouchaud 2015 "LLOB"), Hawkes-process order flow
  (Jusselin-Rosenbaum 2020), propagator models (Bouchaud et al. 2004), Kyle-type
  equilibrium (Kyle 1985 and descendants).
- **L2 — Impact-law layer**: the functional form of price impact of a metaorder of size Q
  executed over time T: peak impact I(Q) ≈ Y·σ·(Q/V)^δ with δ ≈ 1/2 (square-root law),
  plus a decay profile after completion.
- **L3 — Execution / control layer**: given an impact model, the stochastic-control or
  game problem of optimal liquidation (Bertsimas-Lo 1998; Almgren-Chriss 2001;
  Obizhaeva-Wang 2013; Gatheral-Schied-Slynko 2012; Schied-Zhang 2017; Guéant's monograph
  2016; Cartea-Jaimungal-Penalva 2015).

A central honest finding of this survey: **there is no rigorous end-to-end chain
L1 → L2 → L3.** Each layer is well-developed internally; the joints between them are where
the assumptions that "encode the answer" live. Details per layer below; the joint
assessment is in §4.

---

## 1. What is PROVEN with mathematical rigor

### 1.1 Almgren-Chriss and the stochastic-control formulation of execution

- **Bertsimas-Lo (1998)** [PROVEN]: discrete time, linear permanent impact, risk-neutral
  expected-cost minimization. Dynamic programming gives the unique optimal policy; with
  price-independent linear impact it is the equal-split (TWAP) schedule. Elementary and
  fully rigorous.
- **Almgren-Chriss (2000/2001)** [PROVEN]: arithmetic Brownian price, linear permanent +
  linear temporary impact, mean-variance objective *restricted to deterministic
  trajectories*. The cost functional is a strictly convex quadratic form in the trajectory,
  so existence and uniqueness of the optimizer is immediate; the solution is the explicit
  sinh/exponential schedule x(t) = X·sinh(κ(T−t))/sinh(κT). The "efficient frontier of
  liquidation" is rigorous within this class. Caveats that are themselves rigorous
  results:
  - **Lorenz-Almgren (2011)** [PROVEN]: within *adaptive* strategies, mean-variance is
    time-inconsistent and deterministic schedules are strictly dominated — adaptive
    "aggressiveness-in-the-money" strategies improve the frontier. So the classical A-C
    solution is optimal only in the deterministic class or under CARA preferences.
  - **Schied-Schöneborn-Tehranchi (2010)** [PROVEN]: for CARA (exponential) utility in the
    A-C model, the optimal strategy *is* deterministic — a genuine verification theorem
    closing the gap between the deterministic and adaptive formulations for that
    preference class.
- **HJB / BSDE formulation** [PROVEN, technically substantial]: continuous-time liquidation
  with a hard terminal constraint X(T) = 0 gives an HJB equation with *singular terminal
  condition*. Existence/uniqueness of the value function as minimal (viscosity or
  classical) solution, and verification, are established by Graewe-Horst-Séré (2018),
  Ankirchner-Jeanblanc-Kruse (2014) via BSDEs with singular terminal values, and by
  Schied-Schöneborn (2009) for infinite-horizon CARA liquidation (classical solutions of
  nonlinear parabolic PDEs, with dimension-reduction). Matrix-Riccati versions for
  multi-asset LQ execution have rigorous existence/uniqueness and verification theorems.
  Robust/uncertain-fill and stochastic-liquidity extensions have viscosity-solution
  characterizations (e.g. optimal liquidation under stochastic price impact).
- **Verdict**: the L3 control layer for *linear* (or convex instantaneous) impact is
  mathematically mature. Existence/uniqueness of optimal execution strategies is settled
  under explicit convexity/monotonicity assumptions. Nothing here says anything about
  whether the impact model is right.

### 1.2 No-manipulation theorems: the rigorous constraints on impact models

These are the deepest genuinely *proven* results in the area, because they constrain model
classes rather than solving one model.

- **Huberman-Stanzl (2004)** [PROVEN]: if price impact is purely permanent and
  time-independent, absence of "quasi-arbitrage" (round-trip sequences with unbounded
  expected profit / Sharpe) forces the permanent impact function to be **linear**. This is
  the reason every serious model puts nonlinearity in the temporary/transient component.
- **Gatheral (2010), "No-dynamic-arbitrage and market impact"** [PROVEN within its model
  class]: in the propagator framework S(t) = S₀ + ∫ f(v(s)) G(t−s) ds + noise, absence of
  price manipulation implies joint constraints on the instantaneous impact f and decay
  kernel G:
  - exponential decay G is compatible **only** with linear f;
  - power-law decay G(τ) ~ τ^(−γ) with power-law f(v) ~ v^δ requires (necessary condition)
    **δ + γ ≥ 1**; and γ < 2−log3/log2 ≈ 0.415 is needed on the small-γ side for
    consistency with concave impact. Empirically δ ≈ 0.5 and γ ≈ 0.4–0.5: markets sit
    close to the boundary δ + γ = 1 (Gatheral notes the inequalities are "close to
    equalities" in data). This near-saturation is a striking fact — see Conjecture C2.
- **Alfonsi-Schied-Slynko (2012)** [PROVEN]: with linear transient impact, discrete or
  continuous trading, they characterize absence of standard *and* "transaction-triggered"
  price manipulation: the decay kernel should be **convex and nonincreasing**; absence of
  classical manipulation is equivalent (via Bochner's theorem) to the kernel being
  **positive definite**. Under convexity, optimal strategies exist, are unique, and do not
  alternate buy/sell.
- **Gatheral-Schied-Slynko (2012)** [PROVEN]: linear transient impact — the optimal
  execution problem reduces to a generalized **Fredholm integral equation of the first
  kind**; for strictly positive-definite kernels, existence and uniqueness of the optimal
  (measure-valued) strategy holds; explicit solutions for exponential and capped-linear
  kernels. Obizhaeva-Wang (2013, circulated 2005) is the special case G exponential:
  closed-form optimum = initial block + constant rate + terminal block.
- **Verdict**: for **linear** transient impact, L3 is essentially solved and the
  no-manipulation boundary of the model class is exactly mapped. For **nonlinear**
  transient impact it is not — see Open Problem OP2.

### 1.3 Conditional derivations of the square-root law — the crux

Is the square-root law *derived* or *fitted*? Answer after reading the three main
derivation programs: **every existing "derivation" is conditional on one strong input that
is itself either empirical or structural, and the three programs use different such
inputs.** None is circular in a trivial sense, but none is assumption-free.

1. **Farmer-Gerig-Lillo-Waelbroeck (2013), "How efficiency shapes market impact"**
   [PROVEN given assumptions]. Assumptions: (i) prices are martingales; (ii) a **fair
   pricing** condition — competition among execution intermediaries forces the average
   execution price of a metaorder to equal the post-completion reverted price; (iii) the
   metaorder size distribution is a power law p(Q) ~ Q^(−(1+β)). Conclusion: peak impact
   scales as I(Q) ~ Q^(β−1), and for the empirically observed tail index **β ≈ 3/2** one
   gets I(Q) ~ √Q, with permanent impact ≈ 2/3 of peak. **Honest reading**: the theorem is rigorous, but the
   exponent 1/2 is imported from the empirical metaorder-size tail exponent 3/2. The
   derivation *transfers* the mystery (why 1/2?) to another empirical regularity (why
   3/2?), it does not eliminate it. It also assumes metaorder start/end are discernible in
   equilibrium.

2. **Tóth et al. (2011) / Donier-Bonart-Mastromatteo-Bouchaud (2015) — latent/locally
   linear order book (LLOB)** [heuristic PDE derivation; not yet a rigorous scaling
   limit]. Assumptions: latent intentions diffuse in price space with
   deposition/cancellation (reaction-diffusion); the stationary latent liquidity profile
   then vanishes **linearly** at the mid-price, ρ(x) ≈ L·x; a metaorder eats through this
   profile. Conclusion: peak impact ~ √(Q/L), concave √(vt) trajectory in-flight, and (in
   the "fast execution" regime) impact nearly independent of execution rate — all
   consistent with data; the linear-in-Q regime for small Q (Bucci et al. 2019 crossover)
   also comes out. **Honest reading**: the locally-linear profile is *derived* from
   diffusion + stationarity rather than assumed, which is the strongest first-principles
   feature of any program — but (a) the reaction-diffusion dynamics of *latent* liquidity
   is itself a structural postulate about unobservable quantities, calibrated after the
   fact; (b) the pure LLOB predicts impact decays to **zero** (no permanent component),
   contradicting the empirical ~2/3-of-peak plateau, and needs multi-timescale liquidity
   extensions (Benzaquen-Bouchaud 2018) to fix decay; (c) no rigorous hydrodynamic-limit
   theorem takes a particle-level order-flow model to the LLOB PDE with the constants
   controlled (hydrodynamic limits of LOBs exist — Horst et al. — but not ones that then
   deliver the square-root metaorder impact as a theorem).

3. **Jusselin-Rosenbaum (2020), "No-arbitrage implies power-law market impact and rough
   volatility"** [PROVEN given assumptions]. Assumptions: order flow is a linear
   (nearly-unstable) Hawkes process; a specific linear coupling of flow to price; absence
   of statistical arbitrage in a scaling limit. Conclusions: metaorder impact **must** be
   power-law (the functional form is forced, a real advance), with a one-to-one map
   between the impact exponent and the Hurst exponent H of volatility; the empirically
   rough regime H ≈ 0.1 gives an impact exponent ≈ 1/2 and recovers the long memory of
   order-flow signs. **Honest reading**: "power law" is derived; the *value* 1/2 is again
   imported — this time from the empirical roughness of volatility (or equivalently the
   Hawkes kernel tail). Also everything is within a linear-Hawkes model class.

4. **Recent unification attempts (2023–2026)** [EMPIRICAL + heuristic]: the "two square
   root laws" program (arXiv:2311.18283) derives both the √(volume) in-flight law and the
   √(participation) law from order-flow no-arbitrage arguments; "Diffusive in plain
   sight" (arXiv:2606.07059) and "A unified theory of order flow, market impact and
   volatility" (arXiv:2601.23172) argue the square-root law is a near-inevitable
   consequence of price **diffusivity** itself (impact must scale as σ√(Q/V) on
   dimensional/diffusive grounds, with the nontrivial content being the O(1) prefactor Y
   and the participation-rate independence). This "it's just diffusivity" view is gaining
   ground but is not yet a theorem from a micro-founded model.

   **Overall verdict on "derived vs fitted"**: the square-root law is best described as an
   empirical law with **three independent conditional derivations, each importing exactly
   one empirical exponent** (metaorder tail 3/2, latent-liquidity linearity/diffusivity,
   volatility roughness H≈0). The striking part is that three very different single
   assumptions all land on 1/2 — suggesting the law is overdetermined and robust, which is
   itself something no one has explained rigorously (see OP1).

### 1.4 Game-theoretic execution: what is actually proven

- **Brunnermeier-Pedersen (2005)** [PROVEN in-model]: stylized multi-trader model in which
  a distressed liquidator's need to sell is known; equilibrium predators sell alongside
  then buy back, causing **price overshooting** and reduced liquidation value; predator
  competition mitigates the damage. Economically foundational; mathematically a simple
  (mostly deterministic) equilibrium — not a general stochastic game.
- **Carlin-Lobo-Viswanathan (2007)** [PROVEN in-model]: repeated-game version — cooperation
  (liquidity provision) sustained by trigger strategies, with **episodic breakdowns into
  predation** when stakes get large. Again: stylized, permanent+temporary linear impact.
- **Schöneborn-Schied (2009)** [PROVEN in-model]: with *temporary*-dominated impact,
  strategic counterparties may optimally trade *against* the liquidator (liquidity
  provision), reversing the predation prediction — the sign of strategic response depends
  on the impact decomposition. Important honest point: **the qualitative game prediction
  flips depending on which impact model you assume**, and the impact model is not itself
  pinned down by theory (see §1.3).
- **Schied-Zhang (2017/2019)** [PROVEN]: two (then n) traders, **linear transient** impact
  (exponential or general positive-definite kernel formulations), quadratic transaction
  costs, deterministic (open-loop) strategy classes: existence and **uniqueness of Nash
  equilibrium**, closed forms; the "**hot-potato game**" — for small transaction costs the
  equilibrium oscillates (the position is passed back and forth); a critical cost level
  θ* above which oscillations vanish. Luo-Schied extend to risk-averse n-player with
  unique equilibrium. Related instability results (Schied et al.) show equilibrium
  behavior degenerating as trading frequency → ∞ without costs.
- **Campbell et al. (2025, Math. Finance; arXiv:2501.09638)** [PROVEN]: N-player
  Obizhaeva-Wang execution game in continuous time: **without regularization no Nash
  equilibrium exists at all**; with instantaneous-rate costs a unique closed-form
  equilibrium exists; existence without rate costs is restored **iff** a very particular
  time-dependent block-trade cost is added, and (unlike the one-player problem) the
  regularization does not vanish in the limit. This is strong evidence that the
  finite-player transient-impact game is **genuinely ill-posed at the boundary of its
  natural formulation** — the erratic discrete-time equilibria observed earlier are not
  numerical artifacts.
- **Mean-field limits** [PROVEN in LQ settings]: Cardaliaguet-Lehalle (2018) MFG of
  controls for trade crowding (existence/uniqueness in their LQ setting);
  Casgrain-Jaimungal (2020) heterogeneous-beliefs / partial-information MFGs via FBSDEs;
  Fu-Graewe-Horst-Popier for MFGs with singular terminal condition; Neuman-Voß "Trading
  with the Crowd" (2021) — explicit MFG with transient impact and common signals.
  Major-minor formulations (Huang-Jaimungal-Nourian) cover a large liquidator vs a crowd.
  **All of this tractability is purchased with linear-quadratic structure.**
- **Verdict**: the adversarial execution game is solved **only** in the
  linear-impact/quadratic-cost/symmetric-information corner, usually in open-loop
  (deterministic) strategy classes, and even there existence can fail without
  regularization. The general problem is open — see OP3.

---

## 2. What is EMPIRICALLY ROBUST (but not first-principles-derived)

- **The square-root law itself** [EMPIRICAL, exceptionally robust]: I(Q) ≈ Y·σ_T·√(Q/V_T),
  Y = O(1), δ measured in 0.4–0.7 across: equities (many venues/decades; Almgren et al.
  2005; Zarinelli et al. 2015; Bacry et al. 2015; Frazzini-Israel-Moskowitz find flatter,
  more linear fits in AQR's own trades — a real dissenting datapoint), futures (Tóth et
  al. 2011), **options** (Tóth et al. 2016 — in vega/vol-of-vol variables), **Bitcoin**
  (Donier-Bonart 2015, "a million metaorder analysis" — notable because stat-arb is
  largely absent there, undermining "arbitrageur-enforced" explanations), and recent
  "strict universality" claims across stocks with exponent statistically
  indistinguishable from 1/2 (Sato-Kanazawa, arXiv:2411.13965). Approximate independence
  from execution rate/participation (within regimes) is also robust, though the "second
  square-root law" in participation rate (arXiv:2311.18283) refines this.
- **The small-Q crossover** [EMPIRICAL]: impact is linear in Q for small Q / low
  participation, crossing over to √Q (Bucci et al. 2019) — consistent with LLOB and with
  Kyle-regime intuition; any candidate derivation must reproduce *both* regimes.
- **Caveats to honesty-check the law**: over very wide dynamic ranges, logarithmic fits
  can beat power laws (Zarinelli et al. 2015 — "beyond the square root"); measured δ
  varies by venue/dataset/metaorder-identification methodology; metaorder databases carry
  serious conditioning biases (order size correlates with expected alpha and with
  volatility). The law is robust; the *exact* exponent 1/2 as a universal constant is a
  conjecture (C1), not an established fact.
- **Impact decay** [EMPIRICAL, less settled than peak impact]: post-metaorder impact
  decays over hours-to-days toward a plateau, commonly reported near **2/3 of peak**
  (consistent with FGLW fair-pricing prediction) — but other studies find slower/further
  decay toward much lower plateaus at longer horizons (Bucci et al. "slow decay of
  impact"), and the split between **mechanical** (liquidity-dynamics) and
  **informational** (the metaorder was correlated with alpha) permanence is not
  empirically identified. The propagator-model kernel fitted to order-by-order data is a
  power law G(τ) ~ τ^(−γ), γ ≈ 0.4–0.5 for individual market orders — sitting near
  Gatheral's no-arbitrage boundary δ + γ = 1.

---

## 3. What is CONJECTURED

- **C1 — Exact universality of δ = 1/2** [CONJECTURED]: that the impact exponent is a
  universal constant exactly 1/2 (not merely ≈0.5 by coincidence of calibration), across
  asset classes and eras, as an emergent law of diffusive markets. Supported by breadth of
  replication and by the diffusivity arguments; contradicted by nothing decisive; proven
  from micro-foundations by no one.
- **C2 — Self-organization to the no-arbitrage boundary** [CONJECTURED, largely
  unarticulated as a theorem anywhere]: empirically δ + γ ≈ 1, i.e. markets sit on the
  *boundary* of Gatheral's no-dynamic-arbitrage region ("inequalities close to
  equalities"). Conjecture: adaptive arbitrageur activity drives (δ, γ) to the boundary —
  a "marginal efficiency" / self-organized-criticality statement. No model rigorously
  exhibits this convergence dynamics. (Jusselin-Rosenbaum's exponent map is a cousin: it
  ties the impact exponent to volatility roughness, and rough volatility H ≈ 0 is itself
  an empirical input with its own universality mystery.)
- **C3 — Kernel regularity** [CONJECTURED]: that "real" decay kernels are convex,
  nonincreasing, positive-definite (equivalently: no model consistent with data admits
  price manipulation) — the Alfonsi-Schied-Slynko conditions hold empirically at all
  scales. Verified for fitted power-law kernels; not testable at the boundary where
  estimation error lives, and the *nonlinear*-impact analogue of positive-definiteness is
  not even known (part of OP2).
- **C4 — Permanent impact is informational, mechanical impact fully transient**
  [CONJECTURED]: the FGLW 2/3-plateau is a fair-pricing/informational equilibrium effect,
  and purely uninformed flow's impact decays to zero (pure LLOB behavior). No experiment
  or theorem cleanly separates the two; randomized-trading experiments (e.g. by
  practitioners) are small and unpublished or underpowered.

---

## 4. The sharpest open problems

Cross-cutting assessment first, since the prompt asks: **is there a rigorous chain from
order-flow dynamics to the impact law to optimal execution?** No. The chain has three
gaps: (G-a) no rigorous scaling limit from particle-level order flow to a
continuum liquidity model that *then* yields √Q impact as a theorem (each derivation in
§1.3 starts from a mesoscopic postulate); (G-b) the impact models for which L3 control
theory is well-posed (linear transient, convex costs) are precisely **not** the
empirically supported one (concave √-impact), and concave impact generically creates
round-trip profitability / manipulation issues in naive formulations
(Curato-Gatheral-Lillo 2017 had to proceed numerically); (G-c) the game layer is solved
only for the linear models of (G-b). Every layer is separately calibrated to data, and the
calibrations are not mutually consistent (e.g. pure LLOB's zero permanent impact vs the
FGLW plateau). The open problems below each sit in one of these gaps.

**OP1 — A rigorous microstructure-to-square-root theorem.** [Gap G-a; genuinely deep,
partially under-explored.] Formulate a particle-level order-flow model (agents posting,
canceling, diffusing intentions — or a Hawkes-driven measure-valued order book) with *no
exogenous liquidity profile, no exogenous metaorder-size distribution, no imposed
volatility roughness*, and prove that metaorder impact converges, in a hydrodynamic /
scaling limit, to c·√Q with the empirically correct prefactor structure Y·σ√(Q/V) — or
prove it cannot be done without one of those inputs (an "importation theorem": every model
in a stated class needs one empirical exponent as input, formalizing the §1.3 verdict).
Status: hydrodynamic limits of LOB models exist (Horst-Paulsen and successors), LLOB is a
heuristic PDE, Jusselin-Rosenbaum is rigorous but linear-Hawkes-specific. Nobody has
connected these. The negative/importation version may be the tractable one and would
itself be a real result. **Under-explored rather than known-hard.**

**OP2 — Well-posedness of optimal execution under nonlinear transient impact.** [Gap G-b;
concrete, active, workable.] For the propagator model with concave instantaneous impact
f(v) ~ v^δ (δ<1) and power-law kernel G(τ) ~ τ^(−γ): (i) characterize
existence/uniqueness/regularity of optimal execution strategies; (ii) find the exact
analogue of the positive-definiteness / convexity no-manipulation characterization
(Bochner-type theorem) in the nonlinear case; (iii) reconcile with Gatheral's δ + γ ≥ 1
boundary — is the empirical point (1/2, 1/2) inside, on, or outside the well-posed set?
State of the art: Abi Jaber-Bondi-De Carvalho-Neuman-Tuschmann (arXiv:2503.04323) prove
existence/uniqueness for the nonlinear stochastic Fredholm optimality equation **under a
monotonicity condition**, plus existence on countable probability spaces beyond it;
general existence without monotonicity is explicitly open. Curato-Gatheral-Lillo is
numerical only. **This is the most immediately attackable problem on the list.**

**OP3 — The general adversarial execution game.** [Gap G-c; genuinely deep.] The
N-player stochastic differential game of execution — strategic traders with (transient,
possibly nonlinear) impact, asymmetric information (some informed of others' inventories
or targets, as in predatory trading), closed-loop (feedback) strategies — is **not solved
in general**. What exists: linear-quadratic open-loop equilibria (Schied-Zhang, Luo-Schied,
Campbell 2025), stylized predation models (Brunnermeier-Pedersen, Carlin et al.), LQ
mean-field limits, and multi-informed-trader Kyle models (Foster-Viswanathan,
Back-Cao-Willard) solved only in the linear-Gaussian equilibrium class. What is known to
go wrong: without regularization equilibria may not exist at all (Campbell 2025), and
near-frictionless equilibria oscillate pathologically (hot-potato). Sharp sub-questions:
(a) do closed-loop (Markov, inventory-feedback) Nash equilibria exist in the 2-player
linear transient-impact game, and do they differ qualitatively from the known open-loop
ones? (b) is there any equilibrium existence result with *concave* (empirical) impact?
(c) can the non-existence/regularization phenomenon be given an economic characterization
(minimal friction restoring existence — Campbell's block-cost result suggests a general
principle)? **Deep; the LQ boundary appears essential to every known solution, which is
itself the interesting obstruction.**

**OP4 — Impact decay: reconcile the kernels.** [Gaps G-a+G-b jointly; under-explored.]
Three mutually inconsistent quantitative pictures of post-trade decay coexist:
order-level propagator kernels γ ≈ 0.5 near the no-arbitrage boundary; metaorder-level
decay to a ≈2/3 plateau (FGLW fair pricing); LLOB-type decay to zero (with
multi-timescale patches). Sharp problem: build and prove properties of one model
producing all three observations at their respective scales, with an identified
mechanical/informational decomposition (testable: impact of provably uninformed
randomized metaorders); and prove or refute C2 (dynamic convergence of (δ, γ) to the
boundary δ + γ = 1 under adaptive arbitrage). Nobody has formalized C2 at all —
**under-explored, possibly tractable in a stylized adaptive-agent model, and it connects
the empirical layer to the no-arbitrage theorems, which is exactly the missing joint.**

---

## 5. Key references (by section)

*Execution/control:* Bertsimas-Lo (J. Fin. Markets 1998); Almgren-Chriss (J. Risk 2001);
Almgren (Appl. Math. Fin. 2003); Obizhaeva-Wang (J. Fin. Markets 2013);
Schied-Schöneborn (Fin. Stoch. 2009); Schied-Schöneborn-Tehranchi (2010); Lorenz-Almgren
(SIAM J. Fin. Math. 2011); Graewe-Horst-Séré (2018); Ankirchner-Jeanblanc-Kruse (2014);
Guéant, *The Financial Mathematics of Market Liquidity* (2016); Cartea-Jaimungal-Penalva,
*Algorithmic and High-Frequency Trading* (2015); Gatheral-Schied survey (2013).

*No-arbitrage constraints:* Huberman-Stanzl (Econometrica 2004); Gatheral (Quant. Fin.
2010); Alfonsi-Schied-Slynko (SIAM J. Fin. Math. 2012); Gatheral-Schied-Slynko (Math. Fin.
2012); Fruth-Schöneborn-Urusov (2014); Alfonsi-Schied cross-impact (arXiv:1612.07742).

*Square-root law:* Tóth-Lempérière-Deremble-de Lataillade-Kockelkoren-Bouchaud (PRX 2011);
Farmer-Gerig-Lillo-Waelbroeck (arXiv:1102.5457, QF 2013);
Donier-Bonart-Mastromatteo-Bouchaud (QF 2015); Donier-Bonart (Bitcoin, MML 2015); Tóth et
al. options (arXiv:1602.03043); Zarinelli-Treccani-Farmer-Lillo (arXiv:1412.2152); Bucci
et al. crossover (2019, hal-02323405); Jusselin-Rosenbaum (Math. Fin. 2020,
arXiv:1805.07134); Sato-Kanazawa strict universality (arXiv:2411.13965); two square-root
laws (arXiv:2311.18283); "Diffusive in plain sight" (arXiv:2606.07059); unified theory
(arXiv:2601.23172); Bouchaud-Bonart-Donier-Gould, *Trades, Quotes and Prices* (CUP 2018);
Webster, *Handbook of Price Impact Modeling* (2023).

*Games/MFG:* Brunnermeier-Pedersen (J. Fin. 2005); Carlin-Lobo-Viswanathan (J. Fin. 2007);
Schöneborn-Schied (2009); Schied-Zhang (SSRN 2256510 / arXiv:1305.4013); Luo-Schied
(arXiv:1807.03813); Vodret et al. transient-from-permanent game (arXiv:2205.00494);
Campbell et al. N-trader OW game (Math. Fin. 2025, arXiv:2501.09638); Cardaliaguet-Lehalle
(Math. Fin. Econ. 2018); Casgrain-Jaimungal (Math. Fin. 2020); Neuman-Voß
(arXiv:2106.09267); Foster-Viswanathan (1996); Back-Cao-Willard (2000).

*Nonlinear transient impact:* Curato-Gatheral-Lillo (QF 2017); Abi Jaber-Bondi-De
Carvalho-Neuman-Tuschmann (arXiv:2503.04323); Neuman-Voß signal-adaptive (2022);
Gaussian-signal power-law resilience (QF 2021).
