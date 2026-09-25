# Survey area #12 — frontier paradigms of today's financial landscape (four sub-surveys, ranked)

*Branch `survey/area12-frontier-financial-paradigms`, cut from `docs/ledger-problems-20-27` @ `2414530`.
Written 2026-09-25 by the ranking agent. Survey-and-rank only: no candidate below has been attempted, and
no repo other than this worktree was written to.*

**Round framing (from the user, and how it is used).** The user asked for a round that looks at the frontier
paradigms of today's financial landscape (AI-native markets, on-chain and tokenized venues, prediction markets
and perpetual-futures mechanics, the post-2020 macro regime), and holds the personal belief that older advanced
models are outdated for the current paradigm. That belief is treated here only as motivation. No candidate below
assumes classical models fail on new markets, and no evidence was hunted to confirm that story. Where a candidate
touches "does the old model still hold", the question is stated so that either answer is a result. Several of the
shortlisted questions (rank 5, 6, 7) could easily end with "the classical statement holds up to a logarithm", and
two (rank 1, 8) are about whether the newer models are themselves well posed. The survey agents' own reading
agrees: agent B reports that in the on-chain area recent papers mostly *extend* classical results (Shiller-type
perpetual pricing, LVR) rather than overturn them.

---

## 1. Scope and method

**Four sub-surveys** (run by separate agents, 39 candidates returned in total):

| Sub-survey | Area | Candidates |
|---|---|---|
| A | AI-native markets and foundation models: learning-agent markets, algorithmic collusion and monoculture, performative feedback, transformer / foundation-model learnability, evaluation leakage | 10 (A1-A10) |
| B | On-chain and tokenized finance: perpetual funding and clamp theory, perp-DEX pools and ADL, stablecoin runs and synthetic dollars, tokenized RWA / gold and closed-market perps, AMM fees and CEX-DEX tracking, MEV / PBS / builder auctions, oracle manipulation | 10 (B1-B10) |
| C | New market microstructure: prediction markets, ADL mechanics, oracle-settled ultra-short contracts, 0DTE dealer gamma, FX last-look, timing games, value of order-flow information | 9 (C1-C9) |
| D | Post-2020 macro regime: term-premium theory, regime and structural-break inference with few regimes, cross-asset hedge / correlation change, reserve diversification, scheduled-announcement risk | 10 (D1-D10) |

The candidate labels A1-D10 follow the order of the survey agents' JSON. They are used in this document only as
cross-references (the mapping is in section 5).

**The ranking step (this document)** did five things.

1. *Dedupe and merge* across the four areas (section 5).
2. *Ledger cross-check.* Read `SYNTHESIS.md` (scorecard, the consolidated 20-27 section, both referee sweeps) and
   grepped `SYNTHESIS.md` and `ROADMAP.md` on `docs/ledger-problems-20-27` for 30 topic keywords (prediction market,
   deleveraging, clamp, stablecoin, quickest detection, tail dependence, Vayanos, jump model, Viterbi, monoculture,
   collusion, last look, 0DTE, sunspot, random feature, transformer, change point, funding, perpetual, ...). The
   hits were unrelated uses ("oracle" in the DRO radius rows, "Kelly" in the DRO-Kelly rule of problem 20,
   "perpetual" in problem 7, change-point mentions in the problem 24 and 27 rows).
   Because problems 9-19 have no ledger entry, also read the head of the notes for problems 11, 14 and 18, the
   candidate tables of the area 9, 10 and 11 surveys (`papers/market_dynamics_survey_area{9,10,11}.md`), and grepped
   the notes of the problem 7-19 branches for the same keywords. Result: no candidate duplicates any of problems 1-27
   (adjacencies are listed per candidate). Two adjacencies deserve a flag: rank 4 and 7 sit in the AMM / LVR territory
   that problem 14 (LVR capture division) worked in, but ask different questions; rank 5 uses the discrete Kyle model
   next to the Kyle-Back family (problems 1-6) but asks about an estimator, not an equilibrium.
3. *Independent verification of the premises of the shortlist* (lesson from the last rounds: survey premises were
   wrong twice). For every shortlisted candidate the theorem statements, assumptions and stated limitations of the
   closest papers were read in raw text (arXiv HTML converted to text, or PDF text extracted with `pdftotext` /
   PyMuPDF), not from abstracts, unless the candidate's own section says otherwise.
4. *Byline verification.* Every arXiv id cited in this document (66 distinct ids, checked with a script that
   extracts them from this file) was re-checked against `export.arxiv.org/api/query` on 2026-09-25 (the first pass
   was a working list of 84 ids in batches of 30, the second pass the 66 ids that actually appear here; every id
   resolved, and titles and authors match the survey agents' listings). Non-arXiv references were checked against
   Crossref (DOIs are given where verified). One byline recalled from memory during the ranking was wrong and was
   corrected by the Crossref check (the TWAP-oracle-attack paper is by Mackinga, Nadahalli and Wattenhofer), and the
   check supplied the exact title of the 2015 Bücher-Jäschke-Wied test ("Nonparametric tests for constant tail
   dependence with an application to energy and finance", J. Econometrics). A few references are marked "not
   API-verified" where only a search listing was available.
5. *Independent re-computation of the cheap numerical claims* that a ranking depends on (all tiny, all local; none
   is a proof): see section 1.2.

### 1.1 Premise-status vocabulary

* **VERIFIED_FROM_THEOREM_STATEMENTS**: the theorem / assumption / limitation text that the gap claim rests on was
  read in raw text by the ranking agent, and the claim matches it.
* **PARTLY_VERIFIED**: the gap claim rests partly on abstract-level reading, on a source that could not be read
  (paywall, 403), or on a prior-art search that could not be made conclusive. What is unverified is stated per
  candidate.
* **UNVERIFIED**: only a survey agent's second-hand summary. No shortlisted candidate is in this class.

"Gap claim holds" means: the source papers contain no theorem or numerical result answering the stated question, and
a keyword search of the arXiv API and the web found no paper that does. Neither search is exhaustive (SSRN, NBER and
journal-only work is only partly reachable), and a follow-up may exist.

### 1.2 What the ranking agent re-ran

| Check | Result |
|---|---|
| Rank 2: the N-independence lemma and the sign of dρ_c/dN for the shared-model game (own code, 99-point θ grid, root-find in ρ) | Additive payoffs Π(H;l)=2r−rl/(N−1), Π(L;l)=2+r−rl/(N−1), r=1.5: ρ_c = 0.7887 for N=2,3,6,11, equal to (1+√((2−r)/r))/2 = 0.7887 (Cao-Hu's closed form at N=2). Three logit-share parametrisations (two price points, outside option) with L dominant and all-H Pareto-superior: ρ_c increases with N in one (0.701 → 0.757 for N=5 → 40), decreases in two (0.948 → 0.915 for N=20 → 40; 0.954 → 0.901 for N=3 → 40). So the sign is not universal. |
| Rank 5: discrete Kyle (1985) N-auction equilibrium, own shooting solution of Kyle's difference system (Σ_0 = σ_u = 1) | R_N = Ω̂_N/Ω_N: 1.0463, 1.0265, 1.0149 at N = 100, 200, 400; (R_N−1)·N/ln N = 1.004, 0.999, 0.996. So R_N ≈ 1 + (ln N)/N, not 1 + O(1/N). |
| Rank 6: CUSUM delay versus threshold, exact AR(1) log-likelihood ratio, 3,000 paths per point, thresholds 4 to 128 | Log-log slopes of mean delay against threshold: 0.54, 0.51, 0.51, 0.47, 0.50 for ρ: 0.9 → 1 (stationary to unit root); 1.12, 1.08, 1.03, 1.02, 1.01 for 0.9 → 0.5 (stationary to stationary). Square-root law versus linear law, as conjectured. |
| Rank 3: XAUUSD M1 closures (`bars_2020_2026.csv`, 3,382,560 rows; about a third are flat filler) | 383 flat runs of at least 2 h, of which 329 last at least 40 h; median 49.0 h; 14 exceed 60 h; 208 start on or after 2023-01-01. Agent B reported 338 breaks (a different threshold). |
| Rank 1: counterexample to Theorem 10 of the uniform-loss AMM paper (section 3, rank 1) | 30-digit `mpmath` check at seven test points: residual of the boundary-value problem at most 5e-32, relative-loss ratio exactly 0.16 versus 0.25 for the reference solution. Not referee-checked. |

### 1.3 Limits of this survey

Preprints from 2026 are unrefereed and several are at version 1. The web tools return summaries; wherever a quotation
is given below it was read in the paper's own text unless marked otherwise. SSRN, NBER and journal pages were often
unreachable (403). A follow-up paper that a keyword search cannot see could pre-empt any candidate. Section 7 lists
the unverified parts candidate by candidate.

---

## 2. Ranked shortlist

Tractability vocabulary: `ready_now` (a first proof attempt can start today), `hard_but_plausible`,
`grand_challenge`. Data feasibility is judged against the data listed in the round brief only (free and public,
7.3 GB laptop): none / partial / good.

| Rank | Candidate (survey ids) | Area | Question in one line | Premise status | Tractability | Local-data feasibility | Overlap with problems 1-27 |
|---|---|---|---|---|---|---|---|
| 1 | Uniform-loss AMM for prediction markets: boundary theory, and the K-outcome extension (C1, B8) | Prediction markets | What is the correct minimax / uniqueness theorem for the uniformity problem `G²V''+βV=0` when `G~p` at the boundary (the printed Thm 10 has a checked counterexample for `G=p(1-p)`), and what is the K-outcome (simplex) analogue? | VERIFIED (plus own checked counterexample, unrefereed) | ready_now (1-D part), hard_but_plausible (K outcomes) | none for the AMM; pseudo-bucket ladders from BTC/ETH bars test only model misspecification | none |
| 2 | N sellers or dealers sharing one AI model: critical output fidelity `ρ_c(N)` (A1) | AI-native markets | Does fragmentation raise or lower the fidelity threshold above which a shared, retrained model sustains a supra-competitive equilibrium, for `N≥2`? | VERIFIED | ready_now | none | none (adjacent 3, 21) |
| 3 | Closed-window price discovery for a 24/7 gold-type instrument (B1) | Tokenized / 24-7 | (A) Do kinks of a clamp/median oracle rule identify the peer-versus-anchor split that an affine rule cannot? (B) What is the no-arbitrage band of a 24/7 token when its hedge leg is closed? | VERIFIED (source paper); part B is our own sketch | hard_but_plausible | partial (XAUUSD closures local; token or perp series not local) | method kin with 23 |
| 4 | LVR analogue for oracle-priced perpetual demand-lending pools (GMX / JLP / HLP type), and the corrected hedging statement (B2) | Perp DEX pools | What is the exact adverse-selection loss rate of an oracle-priced pool with discount `F(q)`, and how does it correct the delta-hedging claim? | VERIFIED | ready_now (after fixing the model) | partial (GMX v2 pool data local, not opened; staleness unobservable) | none (problem 14 is a different mechanism) |
| 5 | Discretisation bias of the covariation estimator of the value of information in the N-auction Kyle model (C3) | Order-flow information | Is the bias `R_N-1` of order `1/N` (as asserted) or `(ln N)/N` (as the numerics show), and what changes for persistent informed flow? | PARTLY_VERIFIED (claim read; rate confirmed numerically by independent code; no proof) | ready_now | partial (BTC/ETH minute bars with taker-buy volume) | adjacent 1-6 (not duplicate) |
| 6 | Delay law for quickest detection of loss of mean reversion (stationary to unit root) (D2) | Macro / stat-arb regime | Is the minimax detection delay of order `√(log γ)/δ`, attained by CUSUM / Shiryaev-Roberts, with a random limit constant? | PARTLY_VERIFIED | ready_now | partial (simulation; local FX / XAUUSD / crypto spreads) | sequel to 7; adjacent 12, 27 |
| 7 | Stationary tails and extremal index of block-scale AMM tracking error under heavy-tailed innovations (B3) | AMM / CEX-DEX | What are the stationary tail, ergodicity rate and extremal index of the chain, and is the block-level correction probability identifiable from clustering of gaps? | VERIFIED (assumption restriction, not an author-flagged open problem) | ready_now | partial to good (cross-chain gap series, TVL, minute bars) | kin 11, 20; adjacent 14 |
| 8 | Preferred-habitat term-structure model: existence and uniqueness beyond the published sufficient conditions (D3) | Rates / QE-QT | Does an affine equilibrium exist for all risk aversion, correlated shocks and `K≥2` demand factors, and is it unique? | VERIFIED | hard_but_plausible | none needed (numerical continuation in minutes) | none |
| 9 | Ex-ante leverage choice under auto-deleveraging rules (C2, with B6) | Perp exchanges | Is there an equilibrium in leverage under water-filling versus pro-rata ADL, and what are the necessary and sufficient conditions for threshold rules in the multi-factor case? | VERIFIED (C2); PARTLY (B6: one appendix unread) | hard_but_plausible | none for equilibria; minute bars to size the 2025-10-10 shock | none |
| 10 | Bifurcation classification for learning-agent price dynamics with Hölder-singular (square-root) impact (A3) | AI-native markets | Is "square-root impact is necessary for cycles" a theorem, a regularisation artefact, or false? | PARTLY_VERIFIED (internal inconsistency of the source verified; its ODE claims are heuristics) | hard_but_plausible | partial, and it may falsify the premise | adjacent 23, 3, 26 |
| 11 | Max-min oracle weights for CPMM-based price oracles beyond small distortions (B7) | Oracle security | What are the exact max-min weights, and the threshold `r*` at which liquidity weights stop being optimal? | VERIFIED | ready_now | partial (Uniswap v3 TVL profiles, not opened) | none |
| 12 | Settlement-window design against manipulation of oracle-settled ultra-short binary contracts (C4) | Prediction markets | How does the minimum manipulation cost under propagator impact depend on the averaging window, and what is the optimal window for a given horizon? | PARTLY_VERIFIED | ready_now | partial (transient-kernel shape at lags of at least one minute) | tool kin 26, 5, 16 |

Just below the cut (reserve, section 4): A6, B4, B5, C5, C7, D1 (reduced), D7, and the A2/A8 dealer-learning cluster.

---

## 3. The shortlisted candidates

Each section gives: the precise question (stated so a proof attempt can begin), the source papers, the gap
evidence (with what the ranking agent read), tools, local data, overlap, risks, and a first step.

### Rank 1. Uniform-loss AMM for prediction markets (C1 + B8)

**Precise question.** Setting of Moallemi-Robinson-Zhu (arXiv 2607.17428v2): a separable win-martingale, that is a
bounded diffusion `P` with `P_T∈{0,1}`, which in informational time `τ(t)=∫h^{-2}` is `dQ_τ=G(Q_τ)dB_τ`, with
`G` continuous on `[0,1]`, `G(0)=G(1)=0`, `G>0` inside, locally Lipschitz, and (Assumption 3(iii))
`liminf G(p)/p>0`, `liminf G(p)/(1-p)>0`. An AMM with concave pool-value function `V` has relative LVR
`-½V''G²/(h²V)`. It is *uniform* if `G²V''+βV=0` on `(0,1)` with `V(0)=V(1)=0`, `V>0` (their Definition 9).

* **(i) Correct minimax statement.** Their Theorem 10 as printed: for every `V∈C[0,1]∩C²(0,1)` with `V(0)=V(1)=0`,
  `V>0`, `sup_p(-V''G²/V) ≥ β`, with equality iff `V` is a positive multiple of the solution `V*`. Their Theorem 11
  gives existence of an eigenpair and says "existence, not uniqueness ... some volatility profiles can have a family
  of admissible eigenpairs ... we leave these characterizations outside the scope of this paper". Identify the right
  competitor class (finite Dirichlet energy? finite reserves `V∈C¹[0,1]`? endpoint growth), decide whether the
  infimum of the sup-ratio is attained, and state the theorem that is true.
* **(ii) Classification.** For all `G` in the Assumption-3 class, decide when the positive solution is unique and
  describe the family when it is not, via the indicial roots at the endpoints (limit-point / limit-circle, the
  Hardy constant `1/4`).
* **(iii) K outcomes.** Let `P_t` live in the open simplex, `dP=h^{-1}S(P)dW` with degenerate diffusion matrix
  `A=SS^T` on faces (Kimura / Wright-Fisher type), `V` concave on the simplex, relative LVR `-tr(A∇²V)/(2h²V)`.
  Fix boundary data (candidate: face consistency, `V` restricts to the (K-1)-outcome uniform pool), then prove
  existence, uniqueness up to scale and the minimax property for `-tr(A∇²V)=βV`. Test case: `A_ij=p_i(δ_ij-p_j)`
  gives `V=1-Σp_i²` with `-tr(A∇²V)=2V` (by hand, agent C; K=2 recovers `V=2p(1-p)`, `β=2`).
* **(iv) Ordered buckets.** K contracts on price buckets of one diffusing underlying: `P_t` lies on a 1-D curve
  driven by one Brownian motion (rank-1 `A`); reduce uniformity to a Sturm-Liouville problem in the underlying
  and compare with the whole-simplex version.

**What the ranking agent found (own derivation, not refereed).** For `G(p)=p(1-p)`, the paper's own "logistic /
log-odds" example (it satisfies Assumption 3), use the coordinate `x=ln(p/(1-p))`. Then
`p²(1-p)²V_pp = V_xx + tanh(x/2)V_x`, and with `V=U/cosh(x/2)` the boundary-value problem becomes
`U''=(1/4-β)U`. Hence for every `β∈(0,1/4)`, `V_β(p)=cosh(kx)/cosh(x/2)`, `k=√(1/4-β)`, is a positive solution,
continuous on `[0,1]`, vanishing at both endpoints (`V_β≈p^{1/2-k}`), with `-V''G²/V≡β` identically; and `β=1/4`
gives `V*=√(p(1-p))`, which is the critical (Friedrichs-type) solution of their Theorem 11 construction, with
`β*=sup{λ:Q_λ≥0}=1/4` (my derivation: the ground-state transform gives `β*≥1/4`, and the sharp Hardy constant near
the endpoints gives `β*≤1/4`). A 30-digit numerical check with `k=0.3` (`β=0.16`) gives residual at most `5e-32` and ratio exactly `0.16`
at all seven test points, against `0.25` for `√(p(1-p))`. So the printed Theorem 10 cannot hold for `β=1/4` and
these `V_β`: the competitor has sup-ratio `0.16<0.25`, and the infimum over the printed class is `0` (`k→1/2`),
not attained. In the printed proof (Appendix B.6) the step `∫(-V'')V=∫V'²` needs `VV'→0` at the endpoints, and
`V_βV_β'~p^{-2k}` does not vanish. Also, in the proof of Theorem 11 (Appendix B.5, PDF text) the model-case equation
`-V''=(c/p²)V` is said to have solutions `p^{(1±√(1+4c))/2}`; substituting `V=p^s` gives `s(s-1)=-c`, that is
`s=(1±√(1-4c))/2`, which is real only for `c≤1/4` and then has both roots positive. I read this as a sign slip. It is
exactly the regime where "V(0)=0" no longer selects the principal solution and the family of eigenpairs appears.
The authors may intend a finite-reserve class; in that case the reference solution `√(p(1-p))` for `G~p` lies outside
it, and the question in (i)-(ii) stands.

**Sources.** arXiv 2607.17428v2 (Ciamac C. Moallemi, Dan Robinson, Brian Zhu; Assumption 3, Def. 9, Thm 10, 11,
13, 14, Appendix B.5-B.6 and the conclusion read in raw text; byline API-verified). Moallemi-Robinson, "pm-AMM: A
Uniform AMM for Prediction Markets", Paradigm blog, 2024-11-05 (binary only; not re-fetched by the ranking agent, read
by agent C). arXiv 2609.20017 (Chengqi Zang, Gabriel P. Andrade, Tomoyuki Nakajima; read in text: multi-outcome
markets are treated via the LMSR cost function, and they cite the equivalence between a constant-function AMM on the
simplex and a cost-function market, Frongillo et al. 2023, not re-checked). Tools: arXiv 1110.0032 (Epstein, Mazzeo;
Kimura operators), arXiv 1508.01482 (Epstein, Wilkening; Kimura eigenfunctions). Sibling papers in the same
win-martingale cluster: arXiv 2608.12291 and 2607.20373 (Campbell, Engelund), arXiv 2412.01995 (Backhoff, Wang, Zhang),
arXiv 2607.12365 (Brigo, Vrins).

**Gap evidence (read).** (a) "The theorem asserts existence, not uniqueness ... we leave these characterizations
outside the scope of this paper." (b) Conclusion: "Future directions include ... extending the theory to multi-outcome
and combinatorial markets." (c) Assumption 3(iii) admits `G~p`. (d) Four arXiv-API queries and one web search found no
multi-outcome uniform-LVR paper and no follow-up (Zang et al. is a different object).

**Local data.** None for prediction markets. BTC/ETH minute bars plus DVOL or realised volatility can build
pseudo-bucket ladders `Φ`-digital style and test how a uniform invariant behaves on real (jumpy) paths. That tests
misspecification of the win-martingale model, not demand or adverse selection.

**Overlap.** None with 1-27 (problem 14 concerns who captures LVR in a CFMM). Problem 19 is adjacent only through the
Bass / win-martingale literature.

**Risks.** The authors may already have corrected the theorem (v3); parts (i)-(ii) may be a short note; the K-outcome
extension needs modelling decisions the source does not fix (boundary data on faces, pool value and LVR on the
simplex); existing industry implementations may use a heuristic multi-outcome invariant.

**First step.** Re-derive the log-odds family independently in sympy; then write the corrected theorem for the class
`G~g·p^{γ/2}` via the indicial roots (Euler equation), then the K=3 Kimura case.

### Rank 2. N sellers or dealers sharing one AI model (A1)

**Precise question.** Cao-Hu (arXiv 2601.01279v3), Section 3: a latent mode `M∈{H,L}`, `P(M=H)=θ`; each of `N`
sellers independently receives the recommendation matching `M` with probability `ρ∈(1/2,1]` (else the opposite) and
adopts it. Payoffs `Π(a;l)` depend on the own price level `a` and the number `l` of the other `N-1` sellers at `L`.
For `N=2`: `Π(H;0)=2r, Π(H;1)=r, Π(L;0)=2+r, Π(L;1)=2` with `1<r<2` (Table 1), so `L` strictly dominates and `(H,H)`
is Pareto-superior. The model retrains `θ` by stochastic approximation on an inverse-probability-weighted estimate of
`Δ(θ)=E[Π|S=H,θ]-E[Π|S=L,θ]`. Their Props 4.2-4.3 (v3 numbering; large-batch limit, `N=2`): an interior stable
propensity coexisting with `θ=0` exists iff `ρ>ρ_c(r)=(1+√((2-r)/r))/2`. Prove or disprove for `N≥2`:

* **(a)** for the additively separable family `Π(H;l)=2r-rl/(N-1)`, `Π(L;l)=2+r-rl/(N-1)`, `Δ_N=Δ_2` (because
  `E[l|S]=(N-1)P(other at L|S)` does not depend on `N`), hence `ρ_c` is `N`-independent and any `N`-dependence comes
  from payoff nonlinearity. **Confirmed numerically by the ranking agent** (section 1.2).
* **(b)** for nonlinear families (logit shares with an outside option) compute `Δ_N` by the binomial mixture over
  the mode, derive the closed-form analogue of the interior-equilibrium condition, and characterise the sign of
  `dρ_c/dN` by a curvature property of `Π` in `l`. **The ranking agent's numerics show the sign is not universal**
  (increasing in one parametrisation, decreasing in two), so the theorem must be a characterisation, not a direction.
* **(c)** the `N→∞` limit (the number of `H` sellers concentrates at `ρN` or `(1-ρ)N`, so `Δ_∞` depends on the payoff
  response to the market-average action);
* **(d)** whether the finite-batch results (Prop 4.5, and the batch-size result quoted around Prop 4.7) survive with
  `N` and batch size `b`.

Financial reading (interpretation, not in the paper): `N` market makers delegating quoting to one foundation model,
`H` = wide half-spread, `L` = tight, retraining on realised P&L.

**Sources.** arXiv 2601.01279v3 (Shengyu Cao, Ming Hu; Table 1, Props 4.2, 4.3, 4.5 and the limitations paragraph
read; byline API-verified). arXiv 2606.01275v1 (Noam Nisan, Emmanuel Zerah; Thm 1: external-regret learners can
sustain arbitrarily high collusive prices via coarse correlated equilibria; Thm 2 and Cor 3: domination-avoiding
learners cannot collude; a different mechanism, independent learners, whereas here sellers adopt one retrained model's
recommendation). arXiv 2412.15707v3 (Bichler, Durmann, Oberlechner; abstract level).

**Gap evidence (read, verbatim).** "Extending the analysis to N sellers introduces two opposing forces ... A central
research question can be how the critical fidelity threshold ρ_c varies with N: Does market fragmentation protect
against or amplify AI-induced supracompetitive pricing?" Their second flagged question (context-dependent
recommendations: converge to a common policy or stay heterogeneous) is also open. Three arXiv-API queries and one web
search found only the paper itself, no N-seller follow-up.

**Tools.** Stochastic approximation and the ODE method, binomial mixtures and exchangeability, monotone comparative
statics of a scalar drift, saddle-node analysis.

**Local data.** None. Nothing local shows whether quotes come from a shared model.

**Overlap.** None with 1-27; adjacent to problem 3 (agent switching) and problem 21 (single market maker).

**Risks.** Family-specific; the `N`-player payoff is a modelling choice (Table 1 is a reduced two-price payoff adapted
from Banchio-Mantegazza); the dealer reading is an interpretation; my operationalisation of `ρ_c` (smallest `ρ` with
`max_θ Δ_N ≥ 0`) reproduces the closed form at `N=2` but the paper's drift for nonlinear payoffs may carry weights.

**First step.** Prove lemma (a); then derive `Δ_N(θ;ρ)` for a two-parameter nonlinear family in closed form.

### Rank 3. Closed-window price discovery for a 24/7 gold-type instrument (B1)

**Precise question.** Notation of Seo et al. (arXiv 2608.09188): venue marks `m∈R^V`, anchors `z`, index
`i=Wm+Bz+η`, `dm=-K(m-i)dt+ΣdE` with `K` diagonal positive, fixed point `m*=(I-W)^{-1}(Bz+η)`, reopen gap
`G_o=1(h'z+ν_o)-m^-`. Their Thms 4.1-4.2 show `(W,B)` is not identified from paths of `(m,z)` when the index rule is
affine with constant coefficients (Assumption 1) and regime labels are known.

* **(A) Nonlinear identification.** Replace the affine rule by a monotone piecewise-linear rule whose active branch is
  *not* observed: `i_j=clamp(Σ_k W_jk m_k+B_j z, l_j(z), u_j(z))` or a median of a disclosed input list mixing peer
  marks and anchors, with sub-stochastic peer weights (a sup-norm contraction, so the fixed point exists and is
  unique). The reduced form `m=R(z)` is piecewise affine. Decide whether the kink set of `R` identifies the peer /
  anchor partition (conjecture: generically yes, because kink hyperplanes generated by anchor-only inputs are fixed
  in `z`-space while peer-dependent kinks move with `m`); state the genericity or rank condition; exhibit a family
  where an equivalence class survives. A first counterexample is easy to see (ranking agent's observation): with one
  venue, one anchor and anchor-only clamp bounds, `R(z)=clamp(κz, lz, uz)` with `κ=b/(1-w)` identifies `κ, l, u`
  but not `(w,b)` separately. Note that Theorem 4.2's reparametrisation `K_2=K_1(I-W_1)(I-W_2)^{-1}` acts on a
  linear drift; two rules give the same drift `-K(m-i(m,z))` iff `i_2=(I-M)m+M i_1` with `M=K_2^{-1}K_1`, and
  this appears (unchecked) to leave the clamp / median class unless `M` is trivial, which is the reason to expect
  generic identification.
* **(B) Band with a closed hedge.** For a 24/7 token (PAXG / XAUT type) with mint / redeem costs `c_m, c_r` whose
  hedge instrument is closed for a window of length `τ` (about 49 h, Friday close to Sunday reopen, in the local
  XAUUSD file), characterise the no-arbitrage band when the arbitrageur cannot hedge (risky arbitrage with a
  position limit or risk aversion `λ`). Conjecture (agent B's sketch, unchecked): half-width of order
  `c+λσ√τ` instead of `c`; give the law of the token-minus-spot deviation at reopen and the attenuation bias of the
  regression of the reopen gap on the closed-window token return, as a function of oracle noise and the number of
  closures. First target: `N=2` venues with one clamp for (A).

**Sources.** arXiv 2608.09188v1 (Donghwa Seo, Doohwi Cha, Seunghan Son, Juyeong Lee, Minjae Lee, Minsuk Sung; title
"When Cross-Venue Agreement Is Not Price Discovery: Disclosure Frontiers for 24/7 Equity-Perpetual Oracles"; model,
Assumption 1, Thms 4.1, 4.2, 4.5 and Section 8 read in text; the empirical universe is four US equities, and the
words gold, commodity and XAU do not occur). arXiv 2609.05433v1 (Aditya Gupta, Nick Polson; Props 1-3 read: perpetual
price as a present value, subordination, capped-funding band `|F-S| ≤ ḡ/κ`). arXiv 2310.11771v2 (Damien Ackerer,
Julien Hugonnier, Urban Jermann; Math. Finance, Crossref-verified by agent B). arXiv 2212.06888v7 (Songrun He, Asaf
Manela, Omri Ross, Victor von Wachter).

**Gap evidence (read).** (1) Assumption 1: "A change in median selection, clamp, fallback, or stale-feed filter
starts a new regime g' with its own (W',B',K') and enters as a separate observation rather than as nonlinearity
within g." (2) Limitations: the diagnostics "cannot observe stale-feed or active-branch labels". (3) Theorem 4.5 is a
static decomposition with a scalar reopen noise and no closure-length randomness. (4) Ackerer-Hugonnier-Jermann,
conclusion: "it would be fruitful to adapt the pricing formulae of this paper to other asset classes such as equities
and commodities." The gap is a documented scope omission, not an author-flagged open problem; the source's authors
would say nonlinearity is handled by regime labels, and (A) asks exactly the unlabelled case.

**Local data.** XAUUSD M1: ≈330-380 closure runs (section 1.2), median 49 h, nearly deterministic length; agent B's
reopen-gap figures (median 6.1 bp, sd 36.7 bp) were not recomputed. BTC/ETH 1-minute perps (24/7) serve as a
common-factor placebo. Not local: any tokenized-gold or gold-perp series (a small free download of exchange klines
would be needed). (A) cannot be tested on any local data; it is a pure identification theorem.

**Overlap.** None on topic. Method kin with problem 23 (does a kink or curvature identify what a linear reduced form
cannot).

**Risks.** (A) may be false generically or reduce to known identification of piecewise-affine reduced forms; (B) is
plausibly a limits-to-arbitrage result in disguise and the `√τ` scaling is a sketch; single-preprint source with a
self-declared small sample.

### Rank 4. LVR analogue for oracle-priced perpetual demand-lending pools (B2)

**Precise question.** Model of Chitra et al. (arXiv 2502.06028): pool reserves `R∈R^n_+`, oracle prices `p`, discount
`F(p,w*,R,δ)` applied to trades `δ`, loan fee `f`; the pool value after a trade is `V_new=V_old/(1+F)+fℓ`.

* **(i) Multi-period adverse selection.** Let the reference price be a diffusion or Merton jump-diffusion, the oracle
  stale by `Δ` (or refreshed at Poisson times), and an informed trader who sees the next oracle price trade size `q` at
  the stale price against the pool, paying `F(q)=cq^e` per unit. Derive the pool's exact instantaneous loss rate
  `ℓ(σ,Δ,c,e,f,jump law)`, the fee-implied break-even volatility, and the dynamic version in which each trade moves the
  pool weights and hence the next discount. Sketch (agent B, unchecked): the myopic single-event profit is
  `sup_q[q·dP-cq^{1+e}] ∝ |dP|^{(1+e)/e}`; for `e=1` the rate is proportional to `σ²P²/c` independent of `Δ` (the
  exact analogue of `LVR=-(σ²P²/2)V''`), while for `e≠1` it scales like `σ^{(1+e)/e}Δ^{((1+e)/(2e))-1}`.
* **(ii) Corrected hedging claim.** Their Claim 4.1 (the delta-hedged pool has a Sharpe ratio at least that of the
  unhedged pool under fee and covariance conditions) omits the adverse-selection drift of (i); restate it with the loss
  rate included and find the break-even fee.
* **(iii) Target-weight mechanism.** Jiang-Wen prove the hypothesis of Claim 3.4 (`∇_pF ≥ 8fR/(p·R)`, `F≤1`)
  self-contradictory and that no numeraire-invariant mechanism lowers delta uniformly; they leave open "in what price
  range does the reduction of volatility become possible". Quantify the cost of level-dependent discounts (agent B's
  ray-integration remark: `F(p_2)-F(p_1) ≥ 8f ln(p_2·R/p_1·R)`, so with `0≤F≤1` the admissible range is a factor
  `e^{1/(8f)}`, practically large; weight-only discounts are degree-0 homogeneous in `p`, where Euler's identity
  kills the claim at every point; both unchecked).

**Sources.** arXiv 2502.06028v2 (Tarun Chitra, Theo Diamandis, Nathan Sheng, Luke Sterle, Kamil Yusubov; Claims
3.1-3.4, 4.1, conclusion and appendix read); arXiv 2604.16467v1 (Ruichao Jiang, Long Wen; Thms 1-2 and the closing
sentence read); arXiv 2310.09413v3 (Nadkarni, Hu, Rana, Jin, Kulkarni, Viswanath; ZeroSwap is oracle-free); arXiv
2208.06046v6 (Milionis, Moallemi, Roughgarden, Zhang; the LVR reference).

**Gap evidence (read, verbatim).** Conclusion: "formalizing multi-period PDLP arbitrage could inform the design of
dynamic fees and discounting mechanisms. Such multi-period models exist for CFMMs (e.g. via the quantification of
loss-versus-rebalancing)." Appendix B: "We leave it for future work to connect the dynamic pricing model with the
cost of delta hedging." Main text: weight update rules "could be designed to be no-regret ... We leave formalizing this
connection to future work." Jiang-Wen, last sentence: "One further work is to waive the strong requirement that the
reduction be uniform in p and study in what price range does the reduction of volatility become possible." The arXiv
API returns only these two papers for "perpetual demand lending"; searches on GMX, JLP, HLP found no other theory.

**Local data.** GMX v2 pool data are in the round's data list but were not analysed. Feasible descriptive check:
daily GM-pool P&L net of fees against realised variance from the BTC/ETH minute bars, to see whether the `σ²/c` slope
of (i) is visible; oracle staleness `Δ` is not observable locally, so only the volatility slope can be tested. The
repo's paused naive-hedge paper test (delta-hedged GM-pool position) is the empirical motivation, not a duplicate.

**Overlap.** Problem 14 is the CFMM LVR split between searcher and proposer under a priority auction; problem 21 is a
learning problem. No overlap.

**Risks.** The model definition is part of the work (staleness law, `F=cq^e`); the sketch ignores open-interest caps
and pool-state feedback and may change constants once the dynamic state is added; production pools use low-latency
oracles so stale-oracle arbitrage may be small; (iii) is niche.

**First step.** Fix a one-event model, compute the exact profit for `F(q)=cq^e`, and check that `e=1` gives the
`σ²/c` scaling.

### Rank 5. Discretisation bias of the covariation estimator of the value of information (C3)

**Precise question.** Kadan-Manela (arXiv 2605.11180v2) estimate the aggregate value of information as
`Ω̂=E Σ ΔP_n ΔY_n` (price change times signed order flow) and prove `Ω=E∫dP dY` under competitive market making and
orthogonal informed trading. In discrete time (their eqs. 16-20, `ΔP_n=λ_nΔY_n`, `E[ΔZ_nΔX_n]=0`),
`Ω̂-Ω=E Σ λ_n(ΔX_n)²≥0`. In the N-auction Kyle (1985) model (`v~N(p_0,Σ_0)`, noise variance `σ_u²/N` per auction),
let `R_N=Ω̂_N/Ω_N`.

* **(a)** Determine the exact asymptotics of `R_N-1`. Ranking-agent numerics (own shooting solution of Kyle's
  difference system, section 1.2) give `R_N-1 ≈ (ln N)/N` with leading coefficient 1 in these units (`Σ_0=σ_u=1`),
  not the `O(1/N)` the authors assert informally; agent C's own fit is `0.92(ln N)/N+0.38/N`. Heuristic reason: in
  continuous-time Kyle the informed intensity `β_t~1/(1-t)` explodes at the horizon, so per-step `(ΔX_n)²` is not
  `O(dt²)` at the last auctions and the integral `∫dt/(1-t)` truncates at `1-t~dt`. Prove `R_N=1+(ln N)/N+O(1/N)`
  and the general `(Σ_0,σ_u)` dependence.
* **(b)** With informed cumulative flow of Hölder / Hurst exponent `H_X` (persistent metaorders) derive the bias rate
  (heuristic: `N^{1-2H_X}`).
* **(c)** Delimit when the upper-bound property survives if price changes are not exactly linear in order flow.

**Sources.** arXiv 2605.11180v2 (Ohad Kadan, Asaf Manela; Prop 1, Section 4.2.10 read in PDF text). arXiv 2607.15057v2
(Jin Choi, Kasper Larsen; discrete-time Kyle models with multiple insiders: existence and convergence, no rate found;
abstract level). arXiv 2307.09392v2 (Umut Cetin, Kasper Larsen). Kyle (1985) and Back (1992) as the base models.

**Gap evidence (read, verbatim).** "Moreover, the 'error term' in (19) vanishes as the time step shrinks. In
Kyle-style models, informed trading increments ΔX_n are of order Δt (smooth), so (ΔX_n)² is of order (Δt)², which
becomes negligible relative to ΔP_nΔY_n (of order Δt) as Δt→0." A per-step heuristic with no rate and no uniformity
in `n`; the aggregate error decays only like `(ln N)/N` in the linear Gaussian recursion. No paper found on the bias of
this estimator.

**Local data.** Crypto only: BTC/ETH 1-minute perpetual bars with taker-buy volume (signed-flow proxy). Compute
`Ω̂(Δ)` per day at `Δ∈{1,5,15,60}` minutes; under smooth informed trading it should be `Δ`-invariant, and a
systematic drift is a model-free signature of latency, persistence or non-orthogonality. Caveats: taker-buy column
semantics not established (see problem 23's note), perp not spot, no way to split informed from noise. XAUUSD and FX
have no signed flow.

**Overlap.** Adjacent to the Kyle-Back family (problems 1-6): different question (estimator bias, not equilibrium
uniqueness). Same crypto flow data as problem 23, whose real-data scoping found the nonlinear-impact identification
not usable; this candidate needs no small-shock linearisation.

**Risks.** At `N~1440` one-minute auctions per day `(ln N)/N≈0.5%`, so this is a lemma more than a finding; the
numerics cover only the linear Gaussian recursion; the identity needs competitive market makers.

**First step.** Reduce Kyle's system to a scalar recursion in `Σ_n` and apply Euler-Maclaurin with the log
singularity at `t=1` (continuous solution: `λ=√Σ_0/σ_u` constant and `β_t=σ_u/(√Σ_0(1-t))`, which explodes at the
horizon).

### Rank 6. Delay law for quickest detection of loss of mean reversion (D2)

**Precise question.** Pre-change `y_t=ρ_0y_{t-1}+ε_t`, `ε~N(0,σ²)`, `|ρ_0|<1` known; post-change `ρ=1`
(continuous-time analogue: OU with `β_0>0` changing to Brownian motion). For stopping times with average run length
`E_∞[τ]≥γ`, let `WADD` be Lorden's (or Pollak's) worst-case delay. The log-likelihood ratio from the change point
grows *quadratically*: `LLR_n≈(δ²/2)n²∫_0^1W_s²ds+δn∫W dW` with `δ=1-ρ_0`, unlike the linear growth `nI` of the
classical theory. Conjecture: `inf_τ WADD(τ)` is of exact order `√(log γ)/δ` (not `log γ/I`), CUSUM and
Shiryaev-Roberts attain it to first order, and the delay converges in law to `√(2 log γ)/δ·T_1` with
`T_1=inf{t:∫_0^tW²ds≥1}` (a random constant; the law of `T_1` follows from the Cameron-Martin formula
`E exp(-λ∫_0^tW²)=cosh(√(2λ)t)^{-1/2}`).

* **(i)** Prove the lower bound (a change of measure adapted from Lai 1998 / Pergamenchtchikov-Tartakovsky to a random
  quadratic normalisation) and the matching upper bound.
* **(ii)** Contrast with stationary-to-stationary change (delay `~log γ/I`).
* **(iii)** Extend to composite and near-unit-root post-change `ρ_1∈[1-c/n,1]`, explosive post-change (exponential
  LLR, delay `~log log γ`), and a cointegrating regression with `β` estimated on a calibration window of length `m`.
* **(iv)** Give the non-asymptotic crossover: the quadratic regime holds only once `δn≫1`, so for realistic `γ` the
  linear and quadratic terms are of the same order.

**Sources.** arXiv 1510.02903v2 (Serguei M. Pergamenchtchikov, Alexander G. Tartakovsky; Theorems 2-3 assume the
uniform complete convergence condition (A2) "for some 0 < I < ∞"; Remark 3 records that Lai's conditions (4.22) and
(4.23) are also linear-normalised; read in PDF text). arXiv 1510.03827v2 (Tartakovsky). Lai (1998), IEEE Trans. Inf.
Theory, DOI 10.1109/18.737522 (Crossref-verified; paywalled, not read). arXiv 2104.04186v1 (Xie, Zou, Xie,
Veeravalli). arXiv 2003.12182v1 (Trapani, Whitehouse). arXiv 2310.08789v1 (Sun, Zou; abstract level: disturbance
detection in AR models, it is unclear which AR classes are covered). Glover and Peskir, Math. Oper. Res. 2024, DOI
10.1287/moor.2021.0186 (as listed by agent D; Bayesian continuous-time OU disorder problem; not re-read here).

**Gap evidence (read).** The standard first-order optimality theorems need `n^{-1}LLR→I` with `0<I<∞`; for
stationary-to-unit-root `n^{-1}LLR` diverges. Monitoring papers report delay only by simulation. One web search and
two arXiv queries found no paper on a delay law for `I(0)→I(1)`.

**What the ranking agent re-ran.** Independent CUSUM simulation, section 1.2: slope `≈0.5` versus `≈1`.

**Local data.** Simulation is the main check. Applied, descriptive only: monitor spreads of local pairs (XAUUSD with
EURUSD / USDJPY; BTC with ETH on the minute perps), or the XAUUSD residual on a real-yield proxy if FRED is reachable
(agent D's test of the FRED endpoint returned no response).

**Overlap.** Natural sequel to problem 7 (break-even data span for OU stat-arb: estimation of the parameters; this is
detection of their loss). Adjacent to 12 and 27 through the change-detection toolbox only.

**Risks.** The `ψ(n)`-normalised framework of Tartakovsky's 2019/2020 book could not be accessed, and it may already
contain a non-linear-normalisation theory (the main pre-emption risk); the random limit constant makes the lower bound
delicate; the finite-sample regime may dominate practice; the result would be a benchmark, not a tradable detector.

**First step.** Derive the limit law of the delay via Cameron-Martin, then adapt Lai's change-of-measure argument.

### Rank 7. Stationary tails and extremal index of block-scale AMM tracking error (B3)

**Precise question.** Chain of Li-Dahmani-Cai (arXiv 2605.06060): `x_{n+1}=Ψ(x_n,M_n)+w_{n+1}`, `|Ψ(x,M)|≤|x|`,
dead-zone cap `γ̄`, and the large-error correction condition `P(C_n≥λ*(|x_n|-γ̄)|x_n)≥p*` for `|x_n|≥x*`. Let the
innovations be i.i.d., symmetric, with a positive density and regularly varying tails
`P(|w|>t)=t^{-a}L(t)`, `a>1` (so `E e^{η|w|}=∞`, excluded by their Assumption 2).

* **(i)** Prove `V`-geometric ergodicity for `V=1+|x|^m`, `m<a` (polynomial rates), and that the invariant law has
  moments of order `<a` only.
* **(ii)** Prove exact tail asymptotics `π(|x|>t)~κP(|w|>t)`, with `κ=1/(1-E[A^a])` in the multiplicative-correction
  case (Goldie-Grübel / Grey type) and `κ` of order `1/p` in the full-correction-to-band case.
* **(iii)** Show the extremal index of `(x_n)` equals `p` in the full-correction case (mean cluster length `1/p`) and
  give the general formula, so that `p` (the block-level probability that arbitrage corrects the gap) is identifiable
  from a Ferro-Segers / runs estimator, with a CLT under the chain's dependence.
* **(iv)** Replace the unbounded CPMM profit functional by the finite-reserve version and give the single-big-jump
  asymptotics of the stationary expected arbitrage profit per unit TVL.

**Sources.** arXiv 2605.06060v1 (Peihao Li, Nadia Dahmani, Wenqi Cai; Assumptions 1-3, Props 1-3, Thm 1 read).
arXiv 2604.15973v1 (Bence Ladóczk [arXiv metadata spelling], Miklós Rásonyi, János Tapolcai; not re-read by the
ranking agent; a search snippet says its stationary law is computed for arbitrary noise by function iteration, which
may cover part of (i)-(ii)). arXiv 2608.30321v1 (Nils Bundi; finite-activity jumps with an exponential-moment
condition).

**Gap evidence (read, verbatim).** Assumption 2: "The innovations {w_n} are independent and identically distributed,
admit a continuous density f on R that is strictly positive everywhere, and satisfy E[e^{η|w_1|}]<∞ for some η>0."
Theorem 1 concludes `∫e^{α|x|}π(dx)<∞`, which cannot hold for power-law innovations. This is a restriction of the
stated theorems, not an author-flagged open problem.

**Sanity simulations (agent B, not re-run).** Multiplicative-correction chain, `p=0.3`, `λ=0.5`, Student-t `ν=3`:
tail ratio 8.3 → 4.9 → 4.5 at `t=10,20,40` against a predicted `3.81`; runs-estimated extremal index 0.34 for
`p=0.3` and 0.62 for `p=0.6`.

**Local data.** Cross-chain DEX price-gap data (arbitrum / base / optimism folders under `data/crosschain_dex_gap`)
is a partly corrected gap series; BTC/ETH minute bars give innovation tails; Uniswap v3 LP data give TVL for (iv). A
sampling-frequency mismatch with a 12 s block must be handled, and the cross-chain gap is not a CEX-DEX gap.

**Overlap.** Machinery kin with problem 11 and problem 20 attempt 4 (Ferro-Segers extremal index); domain kin with
problem 14; different question.

**Risks.** Likely a routine corollary of known heavy-tailed Markov chain theory (polynomial ergodicity, single-big-jump
principle), so novelty rests on (iii)-(iv) and the identification of `p`; real innovations and correction success are
dependent (arbitrageurs react to the same news), which breaks the independence used in (ii).

### Rank 8. Preferred-habitat model: existence and uniqueness beyond the published sufficient conditions (D3)

**Precise question.** In Vayanos-Vila the equilibrium yield curve is affine in `(r_t,β_t)` (short rate and demand
factor(s)); the loadings `A(τ)` solve linear ODEs whose coefficient matrix `M=aΣ∫α(τ)A(τ)A(τ)'dτ` itself depends on
`A`, so an equilibrium is a fixed point of a nonlinear map (for `K=1`: four scalar equations, NBER Proposition 4; for
`K` factors, `(K+1)²` equations, Lemma 3). Theorem 1 (Econometrica 89(1), as reconstructed from the extracted PDF
text, symbols were lost) proves existence only for: one demand factor, diagonal `(Γ,Σ)`, `α(τ)=αe^{-δ_ατ}`,
`θ(τ)=θ(e^{-δ_ατ}-e^{-δ_θτ})` with `δ_θ` large, and either `κ_β` close to zero or
`δ_α(δ_α+κ_r)(δ_α+κ_β)>2aθσ_rσ_β` (small risk aversion `a`). Questions: (1) existence for all `a>0` in that class
(Lemma A.2 gives closed forms only for `a` near 0 or ∞); (2) non-diagonal `(Γ,Σ)` and `K≥2`; (3) uniqueness of the
affine equilibrium, and non-existence or multiplicity regions if they occur (a numerical continuation in `a` from
`a=0` would show whether branches fold); (4) a QE / QT regime extension with Markov-switching demand or supply.

**Sources.** Vayanos and Vila, Econometrica 89(1) 2021, DOI 10.3982/ecta17440 (Crossref-verified; Theorem 1 read in
the Econometric Society PDF), and NBER w15487 (2009 version, read: no existence theorem, "a system of four scalar
non-linear equations"); Corrigendum, Econometrica 91(3) 2023, DOI 10.3982/ecta21596 (Crossref-verified); Hayashi,
Research in Economics 72(2) 2018, DOI 10.1016/j.rie.2018.04.003 (Crossref-verified; numerical algorithms, abstract
level); Gourinchas, Ray, Vayanos, NBER w29875 (agent D read the March 2022 draft: existence again requires diagonal
`(Γ,Σ)`; not re-read here); Kekre, Lenel, Mainardi, NBER w32324 (not re-read).

**Gap evidence (read).** Theorem 1 (quoted in the row above); "closed-form solutions can be derived in the polar cases
where arbitrageur risk aversion is very low (a~0) or very high (a~∞)" (NBER version). The solution concept is an
affine conjecture, so uniqueness among all equilibria is not addressed. An arXiv-API search on the model names
returned nothing relevant, and one web search found only Hayashi.

**Tools.** Laplace-transform reduction to a finite-dimensional fixed-point problem, Brouwer / Leray-Schauder degree
with a priori bounds, Gram-matrix structure of `M`, Lyapunov / Riccati equations, implicit-function continuation.

**Local data.** None needed. The `K=1` numerical continuation over `(a,κ_β,σ ratios)` takes minutes; a calibration to
Treasury yields needs a free FRED download (endpoint not confirmed reachable).

**Overlap.** None with 1-27 (methodologically closest is problem 4's fixed-point uniqueness). Framed neutrally: it
asks when the newer model is well posed, not whether classical models are obsolete.

**Risks.** The a priori bounds are the crux (`M` grows with `a`, `A(τ)` may grow exponentially); the answer may be
"solutions fail to exist or fold for large `a`", also a theorem; supplementary-material relaxations of Theorem 1 were
not seen.

### Rank 9. Ex-ante leverage choice under auto-deleveraging (C2, with B6)

**Precise question.** Single asset, isolated margin, mark price `p_τ` at ADL time, `n` solvent accounts with
positions `q_i`, equity `E_i`, leverage `l_i=p_τq_i/E_i`; a required buy-back `Q`; rule `R` in {water-filling
`x_i=(q_i-E_i/(p_τt*))_+` with `Σx_i=Q` (Campbell et al. Thm 2.4), pro-rata on profit, queue}. Ex ante each trader
picks side and leverage `l_i∈[0,L̄]` taking `R` as given; nature draws a shock; accounts beyond their liquidation buffer
create the shortfall, so `Q` and the ADL set are endogenous to the leverage profile. (Q1) Existence and uniqueness of a
symmetric or mean-field equilibrium in leverage for each rule. (Q2) Under water-filling, does the equilibrium leverage
distribution bunch just below `t*` (their Remark: water-filling "indirectly incentivizes account aggregation"), and does
the distribution-free optimality of the minimax-leverage policy survive endogenous leverage? (Q3, cross margin) Their
appendix gives a counterexample (B.5) and sufficient conditions (B.6) for more than one factor: find necessary and
sufficient conditions on the factor-loading structure for a threshold rule in some scalar or vector factor leverage.
Sibling (B6): a two-round problem with AR(1) shocks `Z_{t+2}=ρZ_{t+1}+ε` and leverage-dependent kernels, where the
one-step-optimal risk-aware pro-rata rule (RAP) may not be optimal. Chitra's Section 7.3 ("Limitations of One-Step
Optimality") and Appendix F.1 give only an *example* (two winners, an AR(1) shock, account 1's exposure acting as a
hedge) in which pro-rata has a smaller two-step deficit than RAP; a characterisation as a function of `ρ` and the
leverage profile is the open part.

**Sources.** arXiv 2603.15963v2 (Steven Campbell, Natascha Hey, Ciamac C. Moallemi, Marcel Nutz; read in text: the
static formulation, the exogenous `(p_τ,Q)`, the Sybil channel of Theorem 2.9, and the account-aggregation remark).
arXiv 2512.01112v3 (Tarun Chitra; about 300k characters, read by keyword and by the passages named here: Section 3.5
and Appendix C define "moral hazard" as an exchange-side trade-off between solvency and haircutting the top winner,
with regular-variation scaling; Section 8 frames the exchange as a Stackelberg leader and traders as generic
followers ("adjusting liquidity or closing positions"), and the only formal follower example, Appendix G.3
Proposition G.6, is liquidity withdrawal in a two-round game, not leverage choice; Appendix J, the trilemma proof,
was not read). arXiv 2602.15182v1 (Chitra, Thogiti, Trujillo Ramirez, Xu; abstract level).

**Gap evidence (read).** Campbell et al.: "The formulation in (5) is static: the allocation x is chosen once at the
trigger time τ ...", and the trigger price and aggregate reduction are "exogenously given inputs". The words strategic
and moral hazard do not occur. Chitra: "Inherently, ADL creates moral hazard — that is, losing traders have an
incentive to take on more risk in anticipation of being socialized by winning traders": asserted, not modelled as a
leverage equilibrium. An arXiv-API search for auto-deleveraging returns only these ADL papers (plus one slippage-risk
paper).

**Local data.** No account-level leverage or ADL data. BTC/ETH minute bars cover the 2025-10-10 crash and can size a
calibrated toy shock; funding rates and 30 s depth can bound impact.

**Overlap.** None with 1-27 (adjacent to problem 21 only as a game on a crypto venue).

**Risks.** The payoff specification (bankruptcy price, insurance fund, risk aversion) drives the equilibrium, so
results may be model-fragile; Chitra's appendices may already contain part of the two-round question; nothing can be
validated on data.

### Rank 10. Bifurcation classification with Hölder-singular impact (A3)

**Precise question.** Zhou-Chen-Wei (arXiv 2607.05141) reduce an agent-based model with a learning institutional agent
to a planar system `ẋ=I(D_net)+I_wash-μx`, `q̇=k_Q u`, `u=u_max tanh[g_q(q_t-q)+g_x x]`, with
`I(D)=λ sgn(D)|D/V_0|^δ` at `δ=1/2` and equilibrium exactly at the singular point `D_net=0`. They regularise `I` at a
noise floor `ε`, define the "Hopf boundary" `C_c` by `tr J=0`, and report an amplitude exponent `0.48` "consistent with
the standard Hopf 1/2". For `I_δ=λ sgn(D)|D|^δ`, `δ∈(0,1]`: (a) show that as `ε→0` the singular equilibrium is
unstable for every capital `C` when `g_x·a>0`, so `C_c` has no regularisation-free meaning, and that solutions leaving
a repelling Hölder-singular equilibrium are non-unique; (b) classify the emergent oscillation (classical Hopf, amplitude
`~distance^{1/2}`; relaxation / canard type with an amplitude jump; or a homogeneous-degree limit cycle with amplitude
`~gain^{1/(1-δ)}`), since these give different exponents and the reported exponent with its 95% interval
`[0.17,0.64]` does not discriminate; (c) with additive noise `σ`, statistical linearisation gives an effective gain of
order `λσ^{δ-1}`; prove a stochastic-bifurcation statement; (d) settle the claim about linear impact (below).

**Verified in the source text.** The abstract and conclusion say linear impact "eliminates the Hopf bifurcation
entirely and renders the retail market unconditionally stable", while Section III says linear impact "produces a
β-independent gain that readily overwhelms damping, making the retail market unstable at moderate β". The paper states
no formal theorems; the necessity claim is an argument by comparison of effective damping with a regularised gain.

**Sources.** arXiv 2607.05141v1 (Yang Zhou, Jianwen Chen, Ruipeng Wei; read in text). arXiv 2608.16155v1 (Nagarajan,
Ashok; REFLEX, the smooth Cournot-type stability bound; not re-read). arXiv 2005.12013 (Li, Chen; non-smooth
equilibrium of planar fields, abstract level) and arXiv 2006.07085 (Steinherr Zazo, Rademacher; piecewise-smooth
Lyapunov coefficients, abstract level); closest ODE theory found treats piecewise-smooth fields, not fractional-power
singularities (limited search).

**Local data (agent A's quick run, not re-run).** BTCUSDT minute bars 2023-2026, binned signed flow: log-log slope of
`E[sign·ret]` on `|flow|` about 0.72 (buy) and 0.80 (sell), mid-bin profile close to linear, so aggregated one-minute
impact is not a clean square root and looks finite-slope near zero. If so, the singularity at zero flow that the
mathematics needs may not exist in real one-minute data. This bears on relevance, not on the well-posedness of the
mathematical question.

**Overlap.** Adjacent to problem 23 (square-root versus linear impact, but that is identification), problem 3
(Brock-Hommes dynamics) and problem 26 (transient-impact execution); different object.

**Risks.** The source is a reduced skeleton of an ABM; the noise-regularised problem may reduce to a standard
stochastic Hopf after statistical linearisation, leaving only the exponent question.

### Rank 11. Max-min oracle weights for CPMM-based price oracles (B7)

**Precise question.** Müller-Moumeni-Messaoudi (arXiv 2606.03548): pools `i=1..N` start at a common price with quote
reserves `y_i`; an attacker moving the weighted-mean oracle by a factor `r` pays
`F_N(w;r)=min_{s>0}Σy_i(s_i+1/s_i-2)` subject to `Σw_is_i²=r`; the designer picks `w` in the simplex. Known:
liquidity weights are locally max-min optimal as `r→1` (Thm 3.1), exactly optimal for weighted medians (Thm 3.2), and
an explicit counterexample shows they need not be optimal for large `r`. Open: solve `max_wF_N(w;r)` for all `r≥1`,
first for `N=2`. With `t=s²` the per-pool cost `g(t)=√t+1/√t-2` has `g''=¼t^{-5/2}(3-t)`, convex up to `t=3` and
concave beyond, so the attacker's problem is a knapsack with an S-shaped separable cost and the optimum concentrates on
one pool beyond the inflection (agent B's sketch, unchecked); find the threshold `r*(y_2/y_1)`, the exact `w*(r,y)`,
and the extension to `N` pools and multi-hop CPMM graphs.

**Sources.** arXiv 2606.03548v1 (Sebastian Müller, Nordine Moumeni, Adel Messaoudi; Thms 3.1-3.2 and both
future-work sentences read: "We leave a full max-min characterization ... to future work", and extension to general
CPMM graphs "is left for future work").

**Local data.** Uniswap v3 LP data (USDC/WETH 5 and 30 bp, USDT/WETH, WBTC pairs, USDC/USDT 1 bp) give real TVL
profiles `y_i`; concentrated liquidity makes CPMM `y_i` only a virtual-reserve approximation. Not opened.

**Overlap.** None. **Risks.** A finite problem that may reduce to case analysis; low relevance to gold and FX.

### Rank 12. Settlement-window design for oracle-settled ultra-short contracts (C4)

**Precise question.** Mid price `S_t=S_0+σW_t+∫_0^tG(t-s)u_sds` (propagator impact, `G≥0` non-increasing), a manipulator
controlling the rate `u` with cost `C(u)=½∫∫u_sG(|t-s|)u_tdsdt`, and a binary contract paying `1{A_w>K}` with
`A_w=(1/w)∫_{T-w}^TS_tdt`. (a) Solve `min_uC(u)` subject to shifting `E[A_w]` by `δ`: the cost is `δ²/(2c_G(w))`,
with `c_G(w)` a Hilbert-space quadratic form; give closed forms for exponential kernels (Wiener-Hopf) and scaling laws
for `G(t)=t^{-γ}`. (b) Prove or refute the folklore quoted in the source that a time-weighted oracle "raises the
manipulation cost roughly in proportion to the averaging window": for permanent impact the minimum cost of shifting
`A_w` does not depend on `w` (push before the window), while for transient impact with decay rate `ρ` it grows with `w`
only up to `w~1/ρ` (heuristic). (c) Insert `c_G(w)` into the pricing game of Dai-Jia-Yu (Prop 4) in place of the fixed
band and find the window `w*` minimising manipulator rent plus price-discovery loss.

**Sources.** arXiv 2606.31675v1 (David Dai, Ruizhe Jia, Shihao Yu; the TWAP remark read in text; the word TWAP does
not occur; the contract settles on a Chainlink cross-venue average, not a time average). Aspembitova and Bentley,
Entropy 25(1):60, DOI 10.3390/e25010060 (Crossref-verified; MDPI full text unreadable). arXiv 2606.03548v1 (Müller
et al.; AMM oracles only). Prior art on TWAP-oracle cost for AMM oracles: Mackinga, Nadahalli, Wattenhofer, "TWAP
Oracle Attacks: Easier Done than Said?", IEEE ICBC 2022, DOI 10.1109/icbc54727.2022.9805499 (Crossref-verified byline;
not read). That line of work is for AMM oracles, not order-book propagator impact with a binary payoff, but it lowers
the novelty of the folklore statement in (b).

**Local data.** BTC/ETH minute bars with taker-buy volume support estimating the transient-kernel shape at lags of at
least one minute; depth snapshots (about 30 s) give a static impact scale; the final 10-50 seconds in which the
source finds the push are not resolvable, so the window dependence would be extrapolated.

**Overlap.** Tool kin with problem 26 (transient impact; here a deterministic cost problem, not learning) and problems
5 and 16.

**Risks.** Propagator-plus-binary-payoff is not linear-quadratic, so (c) may need numerics; Chainlink's median-of-VWAP
is not a pure TWAP; part (b) may already follow from the AMM-oracle literature.

---

## 4. Reserve: just below the cut

| Candidate | Why it is not in the top 12 |
|---|---|
| A6, random-feature ("virtue of complexity") forecasters with persistent, heteroskedastic predictors (Kelly-Malamud-Zhou Theorem 7 beyond serially independent signals) | Premise PARTLY_VERIFIED (Kelly-Malamud-Zhou and Nagel read by agent A; the correlated-sample ridge part may already follow from arXiv 2408.04607, Atanasov et al.); technically heavy (RMT with dependent columns and stochastic volatility); cheap local check exists (XAUUSD and BTC daily, random Fourier features). First in line if the round wants an "AI-forecasting" item. |
| B4, clamped-funding perpetual pricing with stochastic rates | The uniqueness statement is reported (by agent B) as verified only by an algorithm in Hugonnier-Jermann (SSRN 5481866, full text not read); strong local support (31% of 6,117 eight-hour Binance BTC prints sit exactly at the interest pin 0.0001, non-stationary across years) but the gap may already be closed. |
| B5, ruin and depeg of a funding-backed synthetic dollar | Gaussian Lundberg exponent for integrated OU is close to classical (integrated-OU hitting problems), prefactor and the reflexive-supply part are hard; the reserve buffer question is live (local funding lag-1 autocorrelation 0.84 BTC, Newey-West variance 32x the iid value). |
| C5, optimal stopping of win-martingales with absorption in finite time (Campbell-Engelund open case) | Verified, explicit author-flagged open case, but no local data and indirect relevance; a fast-moving cluster (scoop risk in the two months since 2608.12291). |
| C7, timing games with heterogeneous costs (Mazorra-Schlegel-Mamageishvili, arXiv 2602.22032) | Verified from theorem statements (authors flag heterogeneity and asymmetric equilibria as open); no local data on spam or failed transactions; low relevance to gold and FX. |
| D7, statistical jump models as penalised Viterbi training (bias, consistency, penalty scaling) | PARTLY_VERIFIED: Lember-Koloydenko (arXiv 0709.2317) document bias of Viterbi training for mixtures; no bias theory for jump models found, but coverage of recent statistics literature is incomplete (a 2026 information-criterion paper for sparse jump models exists). |
| D1 reduced: smooth or multiple changes of the coefficient of tail dependence `η` under serial dependence | The headline gap in agent D's version is **pre-empted**: Hoga, Biometrika 2018, DOI 10.1093/biomet/asy030, "A structural break test for extremal dependence in β-mixing random vectors", covers asymptotically dependent or independent components with self-normalisation and reports a break in `η` for S&P 500 and DAX (abstract read via web fetch). Residual: gradual change (Drees, arXiv 2201.06389v4, covers independent data only), multiple breaks, the effect of GARCH filtering on size, and the rolling-window folklore that Murphy-Barltrop et al. (arXiv 2509.22501v1) call unreliable. |
| A2 + A8, dealer quote games: domination-avoiding versus foresighted learners; operator-valued retraining modulus (REFLEX) | Bichler et al. (arXiv 2412.15707) may absorb part (a) (abstract level); the operator modulus may be a computation more than a theorem (performative RL already gives convergence of regularised retraining in finite MDPs); no local data. Kept as a merged reserve cluster. |

---

## 5. Dropped and merged (all 39 candidates accounted for)

**Merged.**

* B8 (uniqueness of uniform-loss eigenpairs, and predictable jumps) into rank 1: same paper (arXiv 2607.17428), same
  object; B8's question is part (ii) of rank 1.
* B6 (multi-round ADL under correlated shocks and impact) into rank 9: the exchange-side sibling of C2, both about
  the Chitra / Campbell-Hey-Moallemi-Nutz ADL papers.
* A2 and A8 into one reserve cluster (dealer learning; see section 4).

**Dropped: duplicate or too close to an existing problem.** None of the 39 duplicates problems 1-27. Survey-level dead
ends recorded by the agents that overlap the ledger and were not listed as candidates: market-making regret (problem
21; arXiv 2411.13993 Cesa-Bianchi et al., 2409.02025 Cao-Šiška-Szpruch-Treetanthiploet, 2605.19584 Maran-Restelli),
correlated-signal Kyle economies with AI monoculture (arXiv 2604.03272, Meng-Chen; agent A's report that it builds a
correlated-signal Kyle economy overlapping the Kyle-Back programme is abstract level and was not re-read), LVR under
jump-diffusion and block times (arXiv 2608.30321, Bundi, plus
problem 14), N-player Almgren-Chriss learning (problems 5, 16, 26).

**Dropped: premise pre-empted or falsified.**

* D1: see the reduced entry in section 4 (Hoga 2018 covers the abrupt-break test under β-mixing including asymptotic
  independence).

**Dropped: modelling-choice heavy, low leverage, or novelty modest (one line each).**

* A4 (Foscari et al., multi-maker persistent overpricing, arXiv 2510.15995): verified premise but the overpricing is a
  mark-to-market effect in a closed two-agent economy that outside investors probably remove; aggregating impact across
  makers is a modelling choice.
* A5 (Easley-Kolumbus-Tardos, price dynamics of a learning population, arXiv 2502.08597): no theorem for the price
  process in the paper; with i.i.d. states the first-order autocovariance vanishes, so any momentum is second order and
  classical evolutionary-finance results may already fix the sign.
* A7 (in-context change-point learning by transformers, arXiv 2604.16988): width lower bounds for softmax attention are
  delicate, nothing to compute, premise abstract-level in part.
* A9 (Rodriguez Dominguez, convention selection, arXiv 2608.18299): grand challenge; a 50-page operator model with no
  concrete low-dimensional instance fixed.
* A10 (identification of pretraining leakage in one forecast series, arXiv 2608.02985): largely textbook nonparametric
  statistics (regression discontinuity, partial identification), premise abstract-level.
* B9 (uniqueness of the order-flow-auction Nash equilibrium for `M≥3` builders, arXiv 2502.12026): verified but
  Ethereum block-building infrastructure, low relevance to gold, FX or crypto price formation; uniqueness may fail.
* B10 (free-entry scaling of solver / builder competition under regularly varying values, arXiv 2403.02525): premise
  partly verified, extreme-value exercise of limited depth, low relevance.
* C6 (variance-budget identification for win-martingale price paths, arXiv 2607.08199): a small step beyond
  Augenblick-Rabin (QJE 2021, DOI 10.1093/qje/qjaa043) once noise and tick rounding are added.
* C8 (well-posedness and adiabatic error bounds for FX last-look market making, arXiv 2603.07752): the source states no
  theorem, so there is no claim to sharpen; likely follows from standard HJB theory; no data.
* C9 (0DTE dealer-hedging feedback, pole of the implicit-volatility diffusion, arXiv 2511.22766): UNVERIFIED and the
  hedging-feedback and pinning literature is old and mathematical (Avellaneda-Lipkin, Quantitative Finance 2003, DOI
  10.1088/1469-7688/3/6/301; Avellaneda-Kasyan-Lipkin, Comm. Pure Appl. Math. 2012, DOI 10.1002/cpa.21404), so the
  expiring-gain variant may be known.
* D4 (when is aggregation lossless for regime detection, arXiv 2606.08398): the linear Gaussian `K=2` answer is
  elementary once posed; the persistent-chain error-exponent part is substantive but the source's variance-switching
  case was not read.
* D5 (number of Markov regimes with Student-t emissions and multivariate data, arXiv 1801.06862, 2411.08188): heavy
  (two degenerate directions at the null); Q2 largely a computation from an existing local-alternative theorem.
* D6 (unknown intervention time with smooth post-intervention evolution in cointegrated systems, arXiv 2608.03773):
  heavy joint limit theory for a sup over `τ` and kernel estimators, an admitted extension rather than a sharply stated
  question.
* D8 (detectability of reserve-currency composition shifts, arXiv 2206.13751, 2608.24468): standard Fisher-information
  and Kalman calculations once formulated; gap is an informal identification remark only.
* D9 (identification of scheduled-event jump laws from a discrete expiry grid, arXiv 2606.12872): the bracket and
  deconvolution facts are probably standard in event-volatility work; the source is an 8-page unrefereed note; no
  local option surfaces.
* D10 (information-criterion consistency and bootstrapped sequential tests for the number of breaks under autocorrelated
  errors, arXiv 2507.22204): generic, not specific to the post-2020 regime; premise read through a summariser.

---

## 6. Search coverage by area

**Common protocol.** Window mainly 2024-01 to 2026-09-25 with older anchors; arXiv API keyword queries (newest
first) plus web search plus reading of arXiv abstract pages; theorem-level reading in raw text (PyMuPDF or HTML
conversion) for the anchor papers; bylines through the arXiv API and Crossref.

* **A (AI-native markets).** About 40 arXiv-API keyword queries (algorithmic collusion and market making, TSFM
  theory and in-context learning, look-ahead and contamination, monoculture and correlated errors, performative
  feedback, market selection, square-root impact dynamics, MEV-boost, no-regret auctions, model collapse, virtue of
  complexity), about 14 web searches, about 25 abstract pages, Crossref for non-arXiv items. Full text read for
  Nisan-Zerah, Cao-Hu, Zhou et al., REFLEX, Foscari et al., Easley et al., Dudley et al., Rodriguez Dominguez, Qiu-Han,
  Kelly-Malamud-Zhou, Nagel, Cont-Xiong. Everything else abstract level. Not API-verified: Assayag-Barzykin-Cont-Xiong
  and Kogan-Ross-Wang-Westerfield (listing only). Limits: SSRN and NBER not fully searchable.
* **B (on-chain and tokenized).** About 55 arXiv queries or id lookups, 16 web searches, about 14 fetches; text of
  about 25 papers searched. Subareas: perpetual funding and clamp, perp-DEX pools and ADL, stablecoin runs and
  synthetic dollars, tokenized RWA / gold and closed-market perps, AMM fees and concentrated liquidity, MEV / PBS /
  intents, oracle manipulation and liquidations, prediction-market AMMs. Thin or missing: on-chain lending market
  design (3 queries), cross-chain settlement theory (2 queries), Hugonnier-Jermann full text, anything after
  2026-09-24. Local numerics: Binance BTC/ETH 8h funding (6,117 prints each), XAUUSD closure counts, two tiny
  simulations. Agent B's honest reading: recent on-chain papers mostly extend classical results.
* **C (new microstructure).** About 45 arXiv queries (several returned zero hits, possibly query-syntax artefacts),
  about 15 web searches, 16 HTML papers via a summarising fetch and 10 PDFs re-read as raw text (Campbell et al.,
  Chitra, Kadan-Manela, Mazorra et al., Moallemi et al., Dai et al., Xi et al., Barzykin, Bandi et al.,
  Campbell-Engelund). Not reachable: MDPI, SSRN, NBER items on 0DTE, PFOF and overnight trading. Thin or empty on
  arXiv for 2025-26: private credit theory, tokenised collateral, CCP margin, retail / PFOF theory, 24-hour equity
  trading. One local computation (Kyle recursion).
* **D (post-2020 macro regime).** About 30 web searches, about 45 arXiv listing queries across econ.EM, q-fin.*,
  stat.ME, math.PR; Crossref for about 40 bylines; about 30 full-text PDFs read locally. Not accessible: publisher
  pages (403), so Bücher-Jäschke-Wied 2015, Can-Einmahl-Laeven 2023, Horváth-Liu-Rice-Wang 2020 were abstract-level
  only for agent D (**Hoga 2018 is listed by agent D among the unread theorem statements**, which is how D1's premise
  slipped through). A FRED
  download test returned no response. The ledger grep covered SYNTHESIS.md and ROADMAP.md keywords but the full ledger
  was not read by agent D.
* **Ranking step (this document).** Ledger reading and keyword grep as in section 1; area 9, 10, 11 survey tables;
  notes of problems 11, 14, 18; every arXiv id in this file re-checked against the API (66 ids, see section 1); text
  re-read for Cao-Hu, Nisan-Zerah, Seo et al., Gupta-Polson, Ackerer et al., Chitra et al. (PDLP), Jiang-Wen, Li et
  al., Murphy-Barltrop et al., Hu-Hou, MOPED, Drees, Vayanos-Vila (two versions), Campbell et al. (ADL), Chitra (ADL),
  Moallemi et al. (HTML and PDF), Zang et al., Zhou et al., Kadan-Manela, Müller et al., Dai et al.,
  Pergamenchtchikov-Tartakovsky; prior-art searches specific to ranks 1, 2, 4, 5, 6, 7, 8, 9 and D1, D7; five
  re-computations (section 1.2). Not done:
  any theorem-level reading of Hugonnier-Jermann, Lai (1998), Tartakovsky's books, Hoga (2018) beyond its abstract,
  Chitra's Appendix J, and Frongillo et al. (2023).

---

## 7. Unverified premises: read this before acting on any candidate

1. **Every source paper dated 2026 is an unrefereed preprint**, several at version 1. Results that look like
   errors in them (the rank 1 counterexample, the rank 10 inconsistency) may already be corrected in a later version.
2. **The rank 1 counterexample and the sign-slip remark are the ranking agent's own derivation.** They were checked by
   hand and to 30 digits at seven points, but not by a second reader, and the intended competitor class of the
   authors is unknown. Treat them as a checked lead, not a finding.
3. **Numerical checks in section 1.2 are not proofs.** Rank 5's `(ln N)/N` rate comes from one solver on the linear
   Gaussian recursion; rank 6's exponent from Monte Carlo at 3,000 paths per point; rank 2's sign pattern from three
   hand-picked payoff families and my operationalisation of `ρ_c`.
4. **Rank 6 (D2)** is exposed to pre-emption by Tartakovsky's 2019/2020 book (a possible non-linear-normalisation
   framework) and by Lai (1998), neither read. The linear-normalisation conditions were verified only in the two
   papers named above.
5. **Rank 7 (B3)** may be a routine corollary of known heavy-tailed Markov chain theory, and arXiv 2604.15973 (which
   claims arbitrary noise laws for the stationary distribution) was not re-read.
6. **Rank 3 (B1), part (B),** and **rank 4 (B2), part (i),** rest on back-of-envelope sketches by agent B that were
   not checked (the `c+λσ√τ` band; the `σ²P²/c` rate). Their questions are well posed, their conjectured answers are
   not verified.
7. **Rank 9 (C2/B6):** Chitra's arXiv 2512.01112 was read by keyword only (about 300k characters); Appendix J and other
   appendices may contain a leverage-choice or multi-round result.
8. **Rank 10 (A3):** the source has no theorems; my "verified" refers only to the internal inconsistency between abstract
   and Section III. The local one-minute impact check (agent A) suggests the assumed singularity may not exist.
9. **Rank 12 (C4):** the folklore in (b) may already be justified in Aspembitova-Bentley (unread) or in the TWAP-oracle
   literature (Mackinga et al., unread).
10. **Prior-art searches are keyword searches** (arXiv API and web), 3-4 queries per candidate for the top ranks. A
    follow-up paper can be invisible to them; D1's Hoga (2018) is the example of a candidate premise that was wrong
    for exactly this reason.
11. **Data statements are feasibility judgements against the round brief's list**, not tests. GMX v2, MEV-boost,
    cross-chain gap and Uniswap v3 files were located by the agents but not analysed; the FRED endpoint could not be
    reached in agent D's test; no tokenized-gold or gold-perp series is local.
12. **A few bylines are not API-verified:** Assayag-Barzykin-Cont-Xiong (Crossref returns the first author's given
    name in lower case, "hanna"; treat as unverified), Kogan-Ross-Wang-Westerfield (listing only), Frongillo et al.
    2023 (cited through Zang et al.), Kelly-Malamud-Zhou and Nagel (Crossref, NBER working papers checked; journal
    versions not opened).
13. **Nothing here is a trading edge.** All twelve are questions about identification, well-posedness, rates or
    design; none was framed to produce a signal, and none should be read as evidence that any classical model is
    obsolete.
