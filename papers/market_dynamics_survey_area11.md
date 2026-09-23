# Survey area #11 — financial machine learning theory, five parallel sub-surveys

*Branch `survey/area11-financial-ml-theory`. Written 2026-09-23, immediately after problem 19
(MOT/SMOT duality) produced its capstone counterexample (attempt 8: an exact one-parameter family
of distinct martingale couplings sharing all marginals, killed by a lookback cost, unique optimizer
at `a=1/2`) and was closed out. This survey is a deliberate pivot in subject matter — away from the
market-microstructure / stochastic-control / optimal-transport core that problems 1–19 all sit in,
toward statistical-learning-theory and ML-theoretic questions (regret bounds, causal identification
for ML estimators, distributionally-robust learning, RL sample complexity, high-dimensional factor
learning) that are financially motivated but use a different mathematical toolkit than anything
this repo has attempted so far.

**Method.** Five independently-researched literature surveys (regret/generalization bounds for
non-stationary heavy-tailed learning; causal ML for microstructure/price-formation identification;
distributionally/adversarially robust ML for tail risk; RL theory for market-making/execution under
partial observability; high-dimensional factor-model learning theory), each producing 2–4 ranked
candidate open problems with citations. This document cross-checks all 17 candidates against
problems 1–19 (see `ROADMAP.md`, `SYNTHESIS.md`, and the `notes/problem*/` and `attempts/problem*`
history) to rule out duplication, flags genuine thematic adjacency where it exists (adjacency is not
grounds for exclusion by itself — only literal duplication of the mathematical question is), and
produces one final ranked shortlist.

**Not yet attempted.** This document is survey-and-rank only. Per explicit instruction this round,
no candidate below has been attempted, scoped into a first theorem, or had any compute/data
committed — that step is gated on a scope-boundary decision from the user (see the closing section).

---

## Cross-check against problems 1–19 (no exact duplicates found)

None of the 17 candidates restate a question this repo has already closed, attempted, or has open
as a named problem. The closest points of contact, checked individually:

| Candidate | Nearest tracked problem(s) | Verdict |
|---|---|---|
| Causal-ML §1: nonlinear simultaneous price↔order-flow identification consistent with the square-root impact law | Problem 1 (horizon-structure, order-flow memory `γ`/impact-decay `β`) and problem 5 (N-player execution equilibrium, convex block costs) | **Adjacent, not duplicate.** Problems 1 and 5 both model price impact but ask dynamical-systems/game-equilibrium questions (horizon crossovers; existence/uniqueness of an equilibrium cost family). This candidate asks a causal-*identification* question (can a well-defined causal impact functional be recovered from observational data under simultaneity) — a different mathematical genus (nonparametric SCM identification vs. deterministic/game-theoretic dynamics). No overlap in proof technique or claim. Flag only: an attempt here could reuse this repo's own impact-decay parametrization (`τ_G`) as a testable restriction class. |
| Causal-ML §3: cyclic/simultaneous extremal SCM tail-causal identification (flash-crash contagion) | Problem 11 (jump-tail-risk, extremal index) and problem 12 (network-cointegration, spillover-centrality no-free-lunch) | **Adjacent, not duplicate.** Problem 11 is a single-asset barrier/tail-dependence sizing question; problem 12 is a no-free-lunch result about whether network centrality carries information about hedge-ratio precision. This candidate is about whether a tail-causal *identification* theory (in the sense of Leimenstoll–Schienle) extends from acyclic to cyclic/simultaneous extremal graphs. Different question, different literature (extremal graphical models vs. barrier/renewal theory and cointegration). **Caution flag, not exclusion**: this repo's two prior attempts in almost this exact territory (problems 11 and 12) both had an initially-claimed positive/tractable result **overturned or heavily corrected** on adversarial re-examination (problem 11's extremal-index math NO-GO after a sign error in `theta=1-m`; problem 12's "common-factor exception" REFUTED after verification, "same pattern as problem 11's error" per this repo's own notes). Anyone attempting this candidate should expect the same failure mode and budget for it. |
| Robust-ML §2/§3: Wasserstein-DRO certified radius for heavy-tailed references; online/adaptive DRO calibration under drift | Problem 19 (MOT/SMOT duality — martingale-constrained optimal transport) and the closed **FX distribution-free tail-risk bridge** project (ported MOT/tail-risk concepts to XAUUSD/USDJPY/GBPJPY, verdict NO GO all symbols, "risk sizing can't fix a negative-expectancy signal") | **Adjacent, not duplicate.** Problem 19's transport theory is *martingale*-constrained (fixed marginals + no-arbitrage), aimed at pricing/hedging duality; this candidate is an *unconstrained*, statistics-side question — how to certify a Wasserstein-ball radius from a finite heavy-tailed sample without a compact-support density-lower-bound hypothesis. Different object (a calibration/coverage guarantee, not a pricing bound), different literature (conformal prediction / DRO vs. Beiglböck–Henry-Labordère-style transport duality). The already-closed FX bridge used transport concepts to size risk on an *already-fixed* trading signal and found the constraint couldn't rescue a bad signal — that is a completely different failure mode from "can a finite-sample radius even be certified," so it does not pre-empt this candidate; it is only relevant as a reason to be honest that a certified radius, even if constructed, does not by itself imply a tradeable edge. |
| RL-theory §1: RL regret/PAC bounds for optimal execution under transient (propagator-model) impact | Problem 1 (impact-decay `β`, horizon crossovers) and problem 5 (N-player execution equilibrium, convex costs, Campbell–Nutz uniqueness) | **Adjacent, not duplicate.** Problems 1 and 5 are deterministic/game-theoretic (a closed-form horizon theorem; an equilibrium-uniqueness theorem for a fixed convex cost family). This candidate is learning-theoretic: no RL algorithm has a proven regret/PAC/convergence guarantee once impact is genuinely non-Markovian (history-dependent through a decay kernel). The mathematical objects that would need to be built (a Markovian state-augmentation for a general decay kernel, or a non-Markovian regret framework) do not exist in problems 1 or 5's proofs and would be new work, though problem 1's `τ_G` impact-decay formalism and problem 5's convex-cost class are natural off-the-shelf restriction classes to instantiate the kernel/cost with. |
| RL-theory §3: hidden-mode MDP / regime-switching bandit regret | Problem 3 (stochastic Brock–Hommes ergodicity/transience dichotomy) | **Adjacent, not duplicate.** Problem 3 studies ergodicity/transience of a *fixed*, fully-specified agent-based pricing dynamic under noise — a stochastic-dynamical-systems question with no learner and no regret concept. This candidate is about a learner's finite-time regret when the regime process itself is an *unknown*, *unobserved* Markov chain — a sequential-decision-theory question. No shared proof machinery. |
| Everything else (Regret §1–§3 except as above; Causal-ML §2, §4; Robust-ML §1; RL-theory §2; Factor-models §1–§4) | — | **No overlap.** None of these topics (heavy-tailed bandit regret with unknown changepoints; general SCM non-identifiability; DML specification-sensitivity for market troughs; CVaR-ERM generalization under mixing; adversarial market-making with action-dependent feedback; weak/time-varying factor-strength asymptotics; PCA-vs-autoencoder sparse recovery; deep/kernel SDF consistency; dynamic GDFM unification) appears anywhere in problems 1–19, which cover microstructure dynamics, rough volatility, agent-based ergodicity, Kyle–Back equilibria, execution games, OU stat-arb estimation theory, synthetic-market transport, quantum computing for finance, jump/tail risk, network cointegration, P/Q roughness, AMM/LVR auction theory, discrete-hedging error, predatory rigidity, multi-curve genericity, noise-robust lead-lag, and MOT/SMOT duality. High-dimensional cross-sectional factor-model theory in particular is an entirely new area for this repo. |

**No candidate is excluded for duplication.** The exclusions below are for tractability/scoping
reasons only.

---

## Ranked shortlist (final, ≤8, best first)

| rank | candidate | feasibility | one-line why it ranks here |
|---|---|---|---|
| **1** | Wasserstein-DRO certified radius for heavy-tailed/unbounded references (Robust-ML §2) | `ready_now` | The single most concretely author-flagged open problem of all 17 ("Two open problems follow... The first is the DRO radius") in a paper from within the last two months, with a named, buildable first move (replace the compact-support density-lower-bound hypothesis) and a direct line into this project's own tail-risk toolkit (extreme-value theory from problem 11, transport intuition from problem 19). |
| 2 | Adversarial-adversary regret gap in action-dependent-feedback market-making (RL-theory §2) | `ready_now` | COLT 2026 (as current as it gets), a bare, named, unclosed technical gap (`Õ(T^{2/3})` upper bound with no matching lower bound, no tightness discussion) with two well-posed attack directions (prove the lower bound, or beat the rate) and a native finance motivation (order-book-realistic feedback, not imported from an adjacent literature). |
| 3 | Nonlinear/autoencoder analogue of the PCA sparse-weak-factor near-sparsity theorem (Factor-models §2) | `ready_now` | Crisp, theorem-shaped, and the omission is explicit and symmetric across both halves of the literature (the linear-PCA paper never touches nonlinear encoders; no autoencoder-asset-pricing paper addresses sparse recovery) — a clean first construction (does the near-upper-triangular rotation argument survive a first-order linearization of the encoder, or does nonlinearity generically destroy it) is directly attemptable without new data infrastructure. |
| 4 | Joint tail-adaptive + regime-adaptive regret for heavy-tailed piecewise-stationary bandits (Regret §1) | `needs_scoping`, grand-challenge-flavored | The deepest and best-grounded candidate found: two 2025–2026 papers are literally complementary halves of the same stated open problem (one solves unknown-regime/known-tails, the other known-regime/unknown-tails, neither attempts the conjunction), one of them proves a real impossibility theorem in the strictly easier sub-case to build from, and the financial motivation (fat-tailed, regime-switching returns) is native to both anchors, not imported — ranked below the three `ready_now` items only because a first concrete theorem still needs real scoping work before it is well-posed. |
| 5 | RL regret/PAC theory for optimal execution under transient (propagator-model) non-Markovian impact (RL-theory §1) | `needs_scoping` | A literature-wide, explicitly-named void (every 2024–2026 paper in this exact sub-area states the Markov assumption fails under transient impact and then supplies only an empirical deep-RL heuristic with zero guarantees) in a problem this repo already has real machinery for (problem 1's impact-decay parametrization, problem 5's convex-cost equilibrium class) — ranked just behind candidate 4 because closing even a restricted case (e.g. exponential-kernel state augmentation with a regret bound) is a substantial, multi-step construction, not a single theorem. |
| 6 | CVaR-ERM generalization beyond exponential mixing to long-range dependence, plus decision-level stability (Robust-ML §1) | `needs_scoping` | The most theorem-shaped gap in the whole set — the exponential-mixing hypothesis is the literal load-bearing assumption of the anchor paper's own main dependent-data theorem and its matching lower bound, and it structurally excludes exactly the long-memory/volatility-clustering dependence that most distinguishes real financial return series from generic sequential data — but extending minimax theory from exponential to polynomial/hyperbolic mixing is a genuinely hard, open-ended statistical-learning-theory problem with no obvious first restriction to attempt. |
| 7 | Identification theory for the nonlinear, simultaneous price↔order-flow system consistent with the square-root impact law (Causal-ML §1) | `needs_scoping` | Real and well-grounded (two 2024/2026 papers on opposite methodological ends — linear SVAR and deep forecasters — both name the identical wall), and unusually well-matched to this repo's own impact-decay formalism from problem 1, but general nonlinear-simultaneous-system identification is a deep, open-ended econometric theory question with no small first case obviously carved out yet. |
| 8 | Weak-factor strength instability: no estimation theory once `alpha_k` is allowed to vary over time (Factor-models §1) | `needs_scoping` | A real, sharp gap between a proof result (constant-`alpha_k` consistency/bias-correction theory) and a contradicting empirical/theoretical finding (formal instability tests on real return panels) that no 2024–2026 paper closes — ranked last of the eight because it is the least crisply pinned down of the shortlisted items (no candidate functional form for time-varying `alpha_k` is proposed anywhere in the literature to attempt first) and because it opens an entirely new area (cross-sectional factor models) with zero existing machinery in this repo to lean on, unlike candidates 4–7. |

### Considered and explicitly deprioritized (not excluded for duplication — for scoping/risk reasons)

- **Causal-ML §3 (cyclic extremal SCM tail-causal identification, flash-crash contagion)** —
  real, `needs_scoping`, grand-challenge-shaped; deprioritized below the shortlist because it sits
  in the exact territory (networks + tails) where this repo's own two prior attempts (problems 11,
  12) both required a full adversarial-correction round before an initially-claimed positive result
  held, and the anchor paper's own heavy-tailed-confounder non-identification result suggests the
  cyclic extension "may be a genuine (not just technical) barrier" — high effort-to-first-result
  risk for a first attempt in a new pivot.
- **Causal-ML §2 (general SCM identifiability of the market causal graph, grand_challenge)** and
  **Causal-ML §4 (DML specification-sensitivity for market-trough triggers)** — real per their own
  citations, but the broadest/least theorem-shaped (§2, "theoretically underclosed" per the authors
  themselves, no proposed restriction class) and the most incremental (§4, a diagnosed symptom with
  no attempted fix) of the causal-ML set.
- **Robust-ML §3 (online/adaptive DRO calibration under regime-shift drift)** — the natural
  follow-on to candidate 1 once a radius is certified in the static case; the paper itself only
  names the goal without a drift model, so a well-posed theorem needs candidate 1 solved first.
- **RL-theory §3 (hidden-mode MDP regret)** — real gap (only asymptotic a.s.-convergence proofs
  exist for latent-regime MDPs; the closest regret result is a 5-year-old bandit special case with
  an unclosed `T^{2/3}` vs `T^{1/2}` exponent gap) but less current and less crisply scoped than
  candidate 2's COLT-2026 gap in the same broad area (regret theory for market-facing sequential
  decisions under hidden structure).
- **Regret §2 (weighted-ERM oracle inequalities under drift for dependent time series)** and
  **Regret §3 (non-stationary linear bandits, dimension gap)** — both real per their citations;
  §2 is a batch generalization-bound question with no crisp target boundary yet conjectured in the
  literature; §3 has, by the survey's own admission, the weakest native financial motivation of the
  17 (the finance angle is imported from adjacent applied-bandit-for-trading papers, not read off
  the anchor paper's own stated motivation).
- **Factor-models §3 (deep/kernel SDF consistency under weak/time-varying factor strength)** and
  **§4 (dynamic GDFM unification with weak factors)** — both `grand_challenge`, both genuinely
  unaddressed intersections per their citations, but neither has "a stated conjecture bridging the
  two literatures" (per §3's own description) — there is no candidate first theorem to point at yet,
  only a named gap between two large bodies of theory.

---

## Top recommendation: candidate 1 — Wasserstein-DRO certified radius for heavy-tailed references

Matches this project's established preference (stated after survey area 10 selected the
discrete-hedging-error problem) for a `ready_now` candidate with a visible attack plan over a
bigger but vaguer `grand_challenge`, for four concrete reasons:

1. **It is the most explicitly author-flagged open problem of all 17**, not an inferred gap — the
   source paper (arXiv:2608.29789, ~Aug 2026) states verbatim in its own conclusion: "Two open
   problems follow. The first is the DRO radius... Data-driven and adaptive radii can help, but
   they require more than the n calibration scores, such as a model for the score distribution or
   repeated problem instances."
2. **The first move is nameable without further scoping work**: Lemma 4.6's hypothesis
   (`inf_{x∈[α,β]} f(x) ≥ m > 0` on a *compact* interval) is exactly the property every realistic
   asset-return/loss distribution violates, and it is the *only* ingredient the paper's certified
   radius uses that needs replacing — a natural first attempt is a regularly-varying-tail or
   generalized-Pareto-based radius (standard heavy-tail machinery this project already has in hand
   from problem 11's extremal-index work), checked for whether it saturates or stays informative
   in the same Definition-4.9 heavy-tailed regime the paper already sets up empirically.
3. **It plugs directly into existing project infrastructure and honesty debt**: this project's
   already-closed FX distribution-free tail-risk bridge used transport-adjacent tail-risk concepts
   and found "risk sizing can't fix a negative-expectancy signal" — a certified heavy-tailed DRO
   radius is a cleaner, more general version of exactly the statistical object that project needed
   and didn't have, and a real result here would be reusable well beyond FX.
4. **Lowest adversarial-correction risk of the top three `ready_now` items.** Candidate 2 (COLT
   2026 market-making regret gap) requires new regret-lower-bound machinery this repo has never
   built before (a different toolkit than anything in problems 1–19). Candidate 3 (autoencoder
   sparse-recovery analogue) is real but is an omission-by-silence in the literature rather than an
   author-named open problem, and this project's own history (problems 11, 12) shows that
   "adjacent-territory, no one has explicitly named the gap" candidates carry a higher rate of an
   initially-plausible result later being overturned than "the authors themselves say this is open"
   candidates like candidate 1.

---

## Scope-boundary questions for the user (per explicit instruction — not proceeding past this
point autonomously)

This survey and ranking is complete and the MOT/SMOT thread (problem 19) is closed. Before any
attempt/build work starts on candidate 1 (or any other shortlisted item), the following boundaries
need a decision, since "develop advanced financial ML models (new/novel)" is broad enough to mean
several different things this project has drawn a hard line between before:

1. **Pure-math theorem-proving track (problems 1–19's own mode) vs. a POC-ready applied build?**
   Standing project memory already records that "a POC-ready edge should shape its own
   instrument/architecture, not be forced into the existing XAUUSD MT5 overlay" — so if this phase
   is meant to produce something deployable, it should NOT default into another `market-dynamics-
   research` theorem (crack-math-first is this repo's default, but was itself scoped as "new research
   directions must survey+prove a real open theorem first, only then run applied/empirical tests" —
   i.e. theory first either way, but the *destination* differs).
2. **Does this pivot stay inside `market-dynamics-research`'s pure-math discipline (survey → attempt
   → adversarial verification → applied bridge only once a theorem is real), or is a faster,
   more ML-engineering-flavored mode wanted** (e.g., actually training the candidate estimator on
   real data early, rather than proving a generalization/regret bound first)? The candidates above
   are stated as open *theorems*; several (e.g. candidate 3, candidate 8) could alternatively be
   attacked empirically first if that is preferred.
3. **Which single candidate (if any) should get the first full attempt?** Top recommendation above
   is candidate 1 (Wasserstein-DRO heavy-tailed radius), but candidates 2–8 are all real and
   independently attemptable if a different flavor is preferred (e.g. candidate 4 for the deepest
   theory, candidate 5 or 7 if staying inside execution/impact — this project's most mature area).
4. **Any instrument/market constraint carried over from prior scoping** (e.g. the standing rejection
   of adding more markets for the XAUUSD overlay, the FX-universe null result, the crypto
   paper-trading pause) that should bound where an eventual applied bridge, if any, is tested?
