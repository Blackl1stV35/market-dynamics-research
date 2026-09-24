# Problem 26 -- RL regret for optimal execution under transient (Obizhaeva-Wang-type) impact
# The impact profile is a first-order oracle: Theta(log K) regret in the risk-neutral episodic class,
# a survey premise corrected, a lower bound, and an honestly retracted cost-only claim

*Branch `attempts/problem26-rl-regret-transient-impact-execution` (from `survey/area11-financial-ml-theory`).
Written 2026-09-25, attacking candidate 5 of `papers/market_dynamics_survey_area11.md`
("RL regret/PAC theory for optimal execution under transient impact"). Code and every number quoted
below: `research/problem26_rl_regret_transient_impact_execution/` (`p26_*.py`, `results/*.json`,
`results/*.log`, chart `results/p26_summary_2026-09-25.png`). All numbers below are read from those JSON files, none is
hand-transcribed except the arithmetic in Section 12, which is labelled.*

*Verification status [REFEREE 2026-09-25]: self-verified (Section 10), then independently refereed once (verdict
MINOR_ISSUES, no material findings; Section 0.1). Referee-round edits are tagged `[REFEREE 2026-09-25]`; none changes a
formula, a rate or a number (one, F1, makes an implicit well-posedness hypothesis on the kernel class explicit).*

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is the gap real, or already closed? | **Partly closed; the survey's premise is false.** The survey says no RL algorithm has a proven regret guarantee under non-Markovian impact. Two exist: Park-Van Roy (Oper. Res. 2015; log^2 T, finite sum of exponentials with KNOWN decay rates, infinite horizon) and Neuman-Zhang (Ann. Appl. Probab. 2026; NONPARAMETRIC propagator, episodic, regret O(N^{3/4}) for regular kernels). Neither proves a regret lower bound. (Correction C0.) |
| Residue attacked | (R1) no lower bound anywhere; (R2) is Neuman-Zhang's polynomial price of nonparametric kernel learning intrinsic? (R3) does the answer depend on what the learner observes? |
| The precise claim | **Theorem A** (upper bound): in the risk-neutral episodic class with unknown stationary symmetric kernel, a stochastic-gradient learner that never estimates the kernel has regret `O(log K)`, non-asymptotic bound with explicit constants, exact asymptotic constant, dimension-free when a temporary-impact term is present. **Theorem B** (lower bound): `Omega(log K)` for every learner already for the Obizhaeva-Wang subfamily (only the resilience unknown). Together `Theta(log K)`: Neuman-Zhang's `N^{3/4}` is not the minimax rate of this subclass. [REFEREE 2026-09-25] "This subclass" is the symmetric, risk-neutral, known-`g0`, fixed-grid-size, in-expectation, no-signal class of Section 2; R2 is answered only there (Section 2.2, scope note). |
| Key mechanism | The observed impact PROFILE is half of the cost gradient; the other half is its TIME REVERSAL, because the optimal schedule of every symmetric stationary kernel is palindromic (Lemma 2) [REFEREE 2026-09-25: for kernels with `Gamma` positive definite on `1-perp`, Section 2.1]. So the gradient is available (noisily) from the quotes; no kernel estimation, no Markov augmentation, no ill-posed inverse problem. |
| Proved? | Theorem A: yes, elementary, **no black box** (Section 4). Theorem B: yes, the one-dimensional van Trees inequality is re-proved (Section 5); constants evaluated numerically on a grid (not interval arithmetic). The technique is classical (OGD/SGD for strongly convex objectives; van Trees); the content is the reduction (the gradient oracle) and the explicit constants. |
| Retracted | **Proposition C** (pre-registered: Omega(sqrt K) when only the scalar episode cost is observed) is FALSE as stated: with no noise floor a block trade reveals the impact scale exactly (Correction C1). With a floor it is unproved. |
| Numerics | Exact covariance recursion vs explicit trade-by-trade simulation agree (Section 6, 10). Bayes regret of four learners never falls below the Theorem-B bound (margin 6x for the best learner at K=1e5). |
| Verification | **Self-verified, then independently refereed once** [REFEREE 2026-09-25]. Self-verification: two required adversarial rounds plus four re-checks; eight labelled corrections C0-C7 (Section 14); two flagged anomalies resolved as chance with 20-40x more samples. Referee: verdict MINOR_ISSUES, no material findings, four minor scope/wording findings, all handled by labelled edits (Section 0.1), with an honest list of what the referee did not check. |
| Real data | **None usable.** Only market-wide observational data exist (BTC/ETH 1-minute klines with taker-buy volume, depth-band snapshots); no own-trade experiments, no metaorders. Not faked (Section 11). |
| Where bounds are vacuous | Theorem B's rigorous slope is 1.5%-40% of the heuristic sharp constant and its value stays below 1 (in cost units where the true regret is ~10) for all K <= 1e5 in the tested configurations (Section 5.6). Theorem A's non-asymptotic bound is 3.6-4.5x above the exact regret (typical) and up to 13x in the property test. The parametric-vs-nonparametric constant gap is 4x-900x (Section 7). |
| What is NOT covered | Risk aversion, predictive signals, time-inhomogeneous kernels, unknown `g0`, cost-only feedback, high-probability bounds, a rigorous continuous-time limit. |

---

## 0.1 Independent referee round (2026-09-25) [REFEREE 2026-09-25]

One independent referee reviewed this note (and the code and JSON it cites). Verdict: **MINOR_ISSUES**. The referee reports
it could not refute any stated theorem, rate or numeric. There are **no material findings**; four minor findings, all
scope, well-posedness or wording issues. Every finding and how the note now treats it:

| # | severity | finding (referee) | how the note now treats it |
|---|---|---|---|
| F1 | minor | The class `C(mu0, Lam)` bounds `Gamma` only on the palindromic zero-sum subspace `V`, but the definition of `x*` and Lemma 2 need `Gamma` positive definite on all of `1-perp`. A stationary symmetric kernel can be indefinite on antisymmetric zero-sum directions: for `m = 3`, `d = (1,0,-1)` gives `d' Gamma d = 2(g0 - G(2))`, negative when `G(2) > g0`; then the true minimum is `-infinity` (a price-manipulation kernel) and "every stationary symmetric kernel" is wrong. The OW subfamily of Theorem B is unaffected (`Gamma = lam KMS` is positive definite). | **Accepted; hypothesis made explicit; formulas, rates and numbers of the theorems unchanged.** A well-posedness hypothesis (`Gamma > 0` on `1-perp`, no price manipulation) is now stated with the class (Section 2.1), as assumption A8 (Section 2.3) and under Lemma 2 (Section 4). For kernels without it, regret in Theorem A is measured against the best palindromic schedule, not the true optimum. I re-checked the algebra and the `m = 3` example numerically (`g0 = 1, G(1) = 0.1, G(2) = 1.5`: `d' Gamma d = -1.0` on `(1,0,-1)`, `+8.2` on the palindromic `(1,-2,1)`). |
| F2 | minor | The closed form `kappa <= 1 + 2 lam/(rho eps)` in Theorem A(d) is slightly off: the top symbol of `Gamma = (eps/tau) I + lam KMS(a)` is `eps/tau + lam coth(rho tau/2)` and `coth x > 1/x`. Uniformity in `m` still holds since `coth x <= 1/x + x/3`. | **Accepted; closed form flagged, number left as written.** A tagged remark after Theorem A(d) gives the corrected bound. I re-computed it (`rho = 3, lam = 0.5, eps = 0.05, T = 1, m = 8`: claimed 7.667, corrected 7.745; actual spectral ratio of that `Gamma` is 5.74, so nothing measured is contradicted). The rate, the `ln K` constant and the burn-in structure are unaffected; only the burn-in factor, which scales with `kappa`, is affected, through an additive `O(tau^2)` term in `kappa` (+0.078 at `m = 8` in this example; the referee quoted "about 7.8"). |
| F3 | minor | Scope of the comparison with Neuman-Zhang's `N^{3/4}` (question R2): `Theta(log K)` is shown at fixed grid size `m`, in expectation, with known `g0`, `mu0`, `Lam`, no signal, no risk aversion, no time-inhomogeneity; Neuman-Zhang have a signal, an unknown temporary coefficient and high-probability bounds. The dimension-free constant in A(d) is the only support for a continuum reading and needs a known `eps > 0`. "Not intrinsic" must be read as "not intrinsic for this symmetric, risk-neutral, known-`g0` subclass". | **Accepted; scope sentence added** to Section 0 and to Section 2.2 (after Corollary D). R2 is answered only for that subclass. No claim is made about Neuman-Zhang's full class. |
| F4 | minor | Citation categorisation: Tsaknaki-Lillo-Mazzarisi (arXiv:2307.02375) is listed under "empirical RL with unknown impact", but its title is "Online Learning of Order Flow and Market Impact with Bayesian Change-Point Detection Methods", not an RL execution paper. | **Accepted; tagged note in Section 1.2.** I re-checked the title and the three authors (Tsaknaki, Lillo, Mazzarisi) on the arXiv API. Cosmetic: no claim relies on it. |

**What the referee reports as checked and surviving** (the referee's account; I did not repeat these checks in this
round except where marked above): Lemma 1 for adaptive policies (1e6-path simulation, difference -2.5e-4 +- 8.3e-4);
Lemmas 2-3 and the trace formula by hand and exactly for `m = 3..11`; Theorem A(a),(c) line by line plus a scalar adversarial sweep
(300 random settings, worst per-episode ratio 0.999999997 at `k = 1`, i.e. tight but not violated; worst cumulative ratio 0.69) and
A(b)'s fixed-point constant; full-matrix SGD-R in fresh code (Monte Carlo cumulative regret 2.6177 vs exact recursion 2.6195, -0.07%; bound 4.2x
above the actual regret); the Theorem-B chain (van Trees, `Jp`, fixed point, Cauchy-Schwarz step) and four rows of the Section 5.6 table
reproduced exactly; the OW closed form `x*(a)`; Proposition E(ii); the byline and title of 10 arXiv items plus the Neuman-Zhang and
Park-Van Roy journal records (Crossref); the survey-premise correction C0 (abstract-level support); the summary tables' candour about vacuity, the
retraction of Proposition C and the 4x-900x constant gaps; the real-data section (1,928,160 bars = 1339 days x 1440, consistent with the stated span).

**Not independently checked by the referee (honest list; these remain self-verified only, or unverified):**

1. Neuman-Zhang and Park-Van Roy full texts: only abstracts and Crossref metadata were checked by the referee, not the theorem statements,
   their Remarks 2.12 and 2.20, or their assumptions on what the learner observes (revenue vs price only).
2. Lemma numbers of any cited classical result (van Trees, Hazan et al., Gill-Levit, etc.) (the note says the same in 1.3).
3. Experiments exp4 to exp7 (dimension scaling, failure controls, cost-only, OLS-CE) and the four-learner Bayes simulation in exp3b were not
   re-run by the referee. Only the Theorem-B constants, the SGD-R recursion and the identities were reproduced.
4. Whether the interchange and regularity conditions behind the functional van Trees inequality hold for adaptive randomised learners (the
   note assumes standard regularity, Section 2.4).
5. Whether a matching upper bound with the sharp parametric constant `c_sharp` exists (labelled conjectured), and the minimax nonparametric constant.
6. Literature coverage: the referee's search was arXiv API keyword queries only; journal-only or very recent works with regret lower bounds
   for execution or propagator learning could have been missed.
7. The summary chart PNG.

---

## 1. Survey: the "void" is not a void

Bibliographic details were checked through the arXiv API and Crossref on 2026-09-25 (not from memory). "Read" = I
downloaded the arXiv PDF and read model, theorems and remarks; "abstract only" = abstract only.

### 1.1 Proved in the literature

1. **Park, B. and Van Roy, B., "Adaptive execution: exploration and learning of price impact", Operations Research
   63(5):1058-1076 (2015), DOI 10.1287/opre.2015.1415; arXiv:1207.6423.** (Read.) Infinite horizon, average
   risk-adjusted profit; price change = observed-factor term + permanent impact + a finite sum of exponentially decaying
   transient impacts (the Obizhaeva-Wang state augmentation) + noise. Algorithm CTRACE (regularised,
   confidence-triggered certainty equivalence): finite-time expected regret `O(log^2 T)`. Limits: decay rates `r_m` are
   assumed known (their Assumption 1(c)); single trajectory, with return-predictive factors that excite the system for
   free (no hard liquidation constraint); **no lower bound**. The arXiv text says "Detailed proofs are available upon request".
2. **Neuman, E. and Zhang, Y., "Statistical learning with sublinear regret of propagator models", Annals of Applied
   Probability 36(4):2873-2915 (2026), DOI 10.1214/25-AAP2155; arXiv:2301.05157.** (Read: model, Thms 2.10, 2.16, 2.19,
   Cor. 2.21, Remarks 2.12, 2.20.) Episodic liquidation, unknown nonparametric propagator `G` and temporary coefficient
   `eps`, revenue-risk objective with a signal. Phase-based explore/exploit, Tikhonov-regularised kernel estimation from
   deterministic H^1 exploration strategies. Estimator rate N^{-1/6} (regular kernel), proved order-optimal for that
   estimator and exploration class (Rem. 2.12); performance gap quadratic in model error (Thm 2.16); **regret O(N^{3/4})
   for regular kernels** and a singularity-dependent exponent for power-law kernels (Cor. 2.21). Their Remark 2.20 says the
   bound "underperforms the square-root (or logarithmic) regret of finite-dimensional parametric problems" because of
   infinite-dimensional kernel estimation, and leaves better estimators to future work. **No regret lower bound.** I
   found no text on gradient-based methods or on symmetry of the optimum (text search of the PDF).
3. **Neuman, E., Stockinger, W., Zhang, Y., "An offline learning approach to propagator models", arXiv:2309.02994
   (2023).** (Abstract only.) Offline nonparametric propagator estimation plus a pessimistic plug-in strategy. Not an
   online regret result.

### 1.2 Empirical RL with unknown impact (no guarantees stated in the abstracts; theorems, if any, not read)

Micheli-Monod arXiv:2410.13493; Meng-Voss-Detering-Farolfi-Osher-Menz arXiv:2501.15106; Chen-Ludkovski-Voss, Quant.
Finance 24(1):15-34 (2023); Espana-Hafsi-Lillo-Vittori arXiv:2511.15262; Tsaknaki-Lillo-Mazzarisi arXiv:2307.02375.
[REFEREE 2026-09-25] Categorisation correction: arXiv:2307.02375 is titled "Online Learning of Order Flow and Market
Impact with Bayesian Change-Point Detection Methods" (authors Tsaknaki, Lillo, Mazzarisi, re-checked on the arXiv API); it is
an online-learning paper on order flow and impact, not an RL execution paper, so it does not belong in this list. No claim in
this note relies on it.

### 1.3 Classical background (cited for the model or technique, not re-proved unless stated)

Obizhaeva-Wang, J. Financial Markets 16(1):1-32 (2013); Alfonsi-Fruth-Schied, Quant. Finance 10(2):143-157 (2010);
Alfonsi-Schied-Slynko, SIAM J. Financial Math. 3(1):511-533 (2012); Gatheral-Schied-Slynko, Math. Finance
22(3):445-474 (2012); Gatheral, Quant. Finance 10(7):749-759 (2010); Bouchaud-Gefen-Potters-Wyart, Quant. Finance
4(2):176-190 (2004); Hazan-Agarwal-Kale, Machine Learning 69:169-192 (2007); Agarwal-Bartlett-Ravikumar-Wainwright,
IEEE Trans. Inf. Theory 58(5):3235-3249 (2012); Shamir arXiv:1209.2388; Simchowitz-Foster arXiv:2001.09576; Basei-Guo-Hu-Zhang
arXiv:2006.15316; Keskin-Zeevi, Oper. Res. 62(5):1142-1167 (2014); Broder-Rusmevichientong, Oper. Res. 60(4):965-980 (2012);
den Boer-Zwart, Manag. Sci. 60(3):770-783 (2014); Gill-Levit, Bernoulli 1(1/2):59-79 (1995). **I did not verify lemma
numbers in any of these.** Everything used below is either re-proved here or listed as a black box in Section 2.4.

### 1.4 The residue

(R1) no regret lower bound (so `N^{3/4}` and `log^2 T` are not known to be rate-tight); (R2) whether the polynomial price
of nonparametric kernel learning is intrinsic or an artifact of estimating the kernel (an ill-posed inverse problem),
separating exploration from exploitation, and smooth exploration; (R3) how the answer depends on what the learner
observes (empirical RL papers feed the agent a reward, not the impact path).

---

## 2. Setting, precise claims, assumptions, black boxes

### 2.1 Setting (S)

* Uniform grid: `m >= 3` slices `t = 0..m-1`, slice length `tau`, `T = m tau`. Schedule `x in R^m` (sells positive, buys
  allowed), hard constraint `1'x = X0 > 0` (full liquidation; NOT Neuman-Zhang's soft terminal penalty).
* Episodes `k = 1..K`, each from a clean book (`D_0 = 0`).
* Unaffected price: Gaussian martingale `P_t = P_0 + M_t`, `M_t = sig_tau * sum_{u<t} eps_u` (`M_0 = 0`), `eps_u` iid N(0,1),
  independent of trades and across episodes; `sig_tau^2 = sigma^2 tau`.
* Transient impact: pre-trade quote `q_t = P_t - D_t`, `D_t = sum_{s<t} G(t-s) x_s` (stationary kernel). Obizhaeva-Wang
  (OW): `G(l) = lam a^l`, `a = exp(-rho tau)`, i.e. `D_{t+1} = a (D_t + lam x_t)`.
* Fill price of slice `t`: `q_t - (g0/2) x_t` (`g0 > 0` self-impact/temporary coefficient; pure OW has `g0 = lam`).
* Expected implementation shortfall of a deterministic schedule: `J(x) = (1/2) x' Gamma x`,
  `Gamma = g0 I + L + L'`, `L[t,s] = G(t-s) 1{t>s}`. (Verified by a trade-by-trade accounting simulation, Section 10.)
* Optimum `x* = argmin_{1'x = X0} J`; regret `R_K = sum_k [ E J(x^(k)) - J(x*) ]` (expected shortfall given the past; same
  convention as Neuman-Zhang).
* Class `C(mu0, Lam)`: symmetric-Toeplitz `Gamma` whose restriction to `V` (below) has spectrum in `[mu, Lam]` with
  `mu >= mu0`.
  [REFEREE 2026-09-25] Well-posedness hypothesis (implicit above, now explicit): `Gamma` is also positive definite on the
  whole zero-sum subspace `1-perp` (no price manipulation). The spectral condition on `V` alone does not imply it: for `m = 3`,
  `d = (1,0,-1)` gives `d' Gamma d = 2(g0 - G(2))`, negative when `G(2) > g0`, and then `min J = -infinity`. For such a kernel
  "`x*`" in this note is to be read as the best PALINDROMIC schedule (the minimiser over `x0 + V`), and the regret of
  Theorem A is measured against it, not against the (non-existent) true optimum. The OW subfamily of Theorem B satisfies the
  hypothesis (`Gamma = lam KMS(a)` is positive definite).

Notation: `Jr` = time reversal `(Jr x)_t = x_{m-1-t}`; palindromic means `Jr x = x`; `V = {d : 1'd = 0, Jr d = d}`;
`Pi` = orthogonal projector on `V` (`Pi = (I + Jr)/2 - 11'/m`); `H = Pi Gamma Pi |_V`; `d = dim V = ceil(m/2) - 1`.

### 2.2 The precise claims (final form)

**Theorem A (upper bound, nonparametric, path feedback).** Learner observes the pre-trade quotes `q_0..q_{m-1}` of each
episode and knows `g0`, a lower bound `mu0 <= lambda_min(H)` and an upper bound `Lam >= lambda_max(H)`. Algorithm
**SGD-R** (reflected-profile projected SGD): `x^(1) = TWAP = (X0/m)1`; in episode `k` play `x^(k)`, form
`r_t = -(q_t - q_0)`, `ghat = g0 x^(k) + r + Jr r`, update `x^(k+1) = x^(k) - eta_k Pi ghat`,
`eta_k = 1/(mu0 (k + k0))`, `k0 = ceil(2 Lam/mu0) - 1`. Let `s^2 = tr Cov(2 Pi M)`; for the Gaussian random walk
`s^2 = sig_tau^2 (m^2 - 1)/6` (m odd), `sig_tau^2 (m^2 - 4)/6` (m even). Then for every kernel in the class:

(a) `E R_K <= (1 + t1) R_1 + (e s^2 / (2 mu0)) ln(1 + K/k0)`, `t1 = k0 + 1`, `R_1 = J(x^(1)) - J*`.
(b) `lim_{K->inf} E R_K / ln K = c_SGD := sum_i sigma_i^2 beta_i / (2 mu0 (2 beta_i - 1)) <= s^2/(2 mu0)`,
    `beta_i = h_i/mu0` (`h_i` eigenvalues of `H`), `sigma_i^2` the noise variance in the eigenbasis.
(c) per episode: `E[J(x^(k))] - J* <= R_1 (t1/t_k)^2 + e s^2/(2 mu0 t_k)`, `t_k = k + k0` (PAC form: an epsilon-optimal
    schedule in expectation after `O(s^2/(mu0 eps))` episodes).
(d) if `Gamma >= (eps/tau) I` with `eps` fixed and `mu0 = eps/tau`: `s^2/(2 mu0) <= sigma^2 T^2/(12 eps)` for every `m`
    (dimension-free constant in the `ln K` term; the burn-in factor `1 + t1` depends on `kappa = Lam/mu0`, which for OW plus
    temporary impact is bounded by `1 + 2 lam/(rho eps)` uniformly in `m`, measured 2.1).
    [REFEREE 2026-09-25] Wording correction to the closed form (statement above left as written): for OW plus temporary impact,
    `Gamma = (eps/tau) I + lam KMS(a)`, `a = exp(-rho tau)`, whose top symbol is `eps/tau + lam coth(rho tau/2)`, and
    `coth x > 1/x`. So, relative to `mu0 = eps/tau`, `kappa <= 1 + (lam tau/eps) coth(rho tau/2)`, which slightly exceeds
    `1 + 2 lam/(rho eps)` at finite `tau`. Since `coth x <= 1/x + x/3`, `kappa <= 1 + 2 lam/(rho eps) + lam rho tau^2/(6 eps)`, still uniform in
    `m` (`tau <= T/3`). Example (`rho = 3, lam = 0.5, eps = 0.05, T = 1, m = 8`): closed form 7.667, corrected bound 7.745,
    actual spectral ratio of that `Gamma` 5.74 (nothing measured is contradicted). Affects only the burn-in factor `1 + t1`.
(e) (only needs) `E[xi_k | F_{k-1}] = 0` and `E[xi_k xi_k' | F_{k-1}] <= Sigma_bar` (Loewner): not Gaussianity, not independence
    across episodes, not knowledge of `sigma`; the bounds hold with `s^2 = tr Sigma_bar`.

**Theorem B (lower bound).** OW subfamily with `lam` known and only `a` unknown, prior `pi(a) = (2/ell) cos^2(pi (a - a_c)/ell)`
on `W = [a_c - ell/2, a_c + ell/2] subset (0,1)`. Learner: ANY policy (randomised, adapting within and across
episodes) that sees the quote increments `q_{t+1} - q_t`, `t = 0..m-1` (the martingale noise included). Let
`theta'_min = min_W <dx*/da, v>`, `v = Gamma(a_c) dx*/da(a_c)` be `> 0`; `c' = theta'_min^2/(2 n_max)`,
`n_max = max_W v' Gamma(a)^{-1} v`, `beta = (1+nu) I_bar`, `B = (1 + 1/nu) lam_B (2/mu_min)/sig_tau^2`,
`Jp = 4 pi^2/ell^2` (constants defined in 5.3). The Bayes regret satisfies `S_K >= S_LB(K)`, the smallest `S >= 0` with
`S >= (c'/beta) ln[(Jp + B S + beta (K+1))/(Jp + B S + beta)]`; hence `S_K >= (1 - o(1)) (c'/beta) ln K` and
`sup_{a in W} E_a R_K >= S_LB(K)`.

**Corollary D.** The minimax regret of the risk-neutral episodic class `C(mu0, Lam)` (and of the OW subfamily inside it)
is `Theta(log K)`. Constants differ (Section 7). In particular `O(N^{3/4})` is not the minimax rate of this subclass.
[REFEREE 2026-09-25] Scope of this comparison (research question R2), stated once: `Theta(log K)` is shown for a FIXED grid
size `m` (so every kernel is a finite-dimensional parameter, where a log-regret rate with a non-degenerate information matrix is
the expected outcome, cf. Basei-Guo-Hu-Zhang, cited in 1.3), IN EXPECTATION (Neuman-Zhang prove high-probability bounds), with
known `g0`, `mu0`, `Lam` (their temporary coefficient is unknown), and with no signal, no risk aversion and no
time-inhomogeneity (Proposition E: an over-estimated `mu0` costs a polynomial rate, and SGD-R has linear regret when the
optimum is not palindromic). The only support for a continuum reading is the dimension-free constant of A(d), which needs a
known lower bound `eps > 0` and whose Hilbert-space limit is unwritten (Section 13). So "the `N^{3/4}` price is not intrinsic"
means: not intrinsic for this symmetric, risk-neutral, known-`g0` subclass. Nothing here bounds Neuman-Zhang's full class.

**Proposition C (pre-registered; RETRACTED).** "If the learner sees only the scalar episode shortfall, regret is
`Omega(sqrt K)`." False without a noise floor (Section 8). Not claimed.

### 2.3 Assumptions I added (all; a referee should attack these)

* (A1) Uniform grid, stationary kernel, fixed known horizon; **no signal, no risk aversion**. Neuman-Zhang's class is
  strictly larger; nothing here bounds regret for signals or `phi > 0`.
* (A2) Episodic resets `D_0 = 0`.
* (A3) Unaffected price a martingale independent of trades. Gaussian only for Theorem B and the explicit `s^2` formula;
  Theorem A needs only (e).
* (A4) `g0` known (the fill-vs-quote gap). Unknown `g0` is a remark, not a theorem.
* (A5) `mu0` and `Lam` known. **A wrong `mu0` costs a rate, not just a constant, when it OVERestimates by a factor > 2**
  (Proposition E(ii)).
* (A6) The learner sees all quotes `q_0..q_{m-1}` with no noise other than the martingale.
* (A7) Regret is measured on expected shortfall given the past.
* (A8) [REFEREE 2026-09-25] Well-posedness: `Gamma` is positive definite on all of `1-perp` (no price manipulation), not only
  on `V` (Section 2.1). Without it the true optimum can be `-infinity` and "`x*`" means the best palindromic schedule.

### 2.4 Black boxes

Theorem A: none. Theorem B: none beyond standard regularity of the Gaussian sequential likelihood (differentiation under
the integral; the estimator's second moment is finite or the bound is trivial); the van Trees inequality is re-proved in
5.4. The constants in Theorem B are maxima/minima over a fine grid (801 points) of smooth functions, not interval-arithmetic
bounds. Section 8 (cost-only) and Section 9 (exploratory) contain no theorem.

---

## 3. Pre-registered predictions (fixed in commit 8fbd91c, before any code) and outcomes

| id | prediction | outcome |
|---|---|---|
| P1 | exact expected regret of SGD-R (covariance recursion) = Monte Carlo; slope in ln K = c_SGD | **Confirmed.** 5 kernels (OW a=0.5, a=0.7, OW+temp impact, power-law, oscillating), K=1e5, 300 replicates: slopes of exact cumulative regret 14.10, 25.28, 8.13, 8.50, 10.64 vs c_SGD 14.12, 25.32, 8.14, 8.50, 10.65; max abs z (sim vs exact cumulative) 2.76 over ~40 checkpoints x 5 kernels (chance level, Section 10.4). |
| P2 | reflected gradient unbiased iff x palindromic | **Confirmed.** 20 cases (m = 3,4,5,8,9 x OW, power-law, random PD, oscillating; every coordinate tested), 4e5 samples each: max abs z 1.68 over all coordinates for palindromic x; 16-912 for generic x, and the generic bias matches the predicted `(Jr L - L') x` (max residual z 2.87). Exact-rational check: identities hold exactly (Section 10.1). |
| P3 | no learner below the Theorem-B bound | **Confirmed.** 0 violations for 4 learners x 3 runs; margin of the best learner (Bayes-CE) 5.4x-7x; step-by-step chain check (Section 10.3) min ratio 2.8. |
| P4 | cost-only feedback: log-log slope ~0.5; path feedback log-like | Numerics: dither learner slope 0.50-0.55 (favourable noise); path-feedback learners log-like. **But the pre-registered theorem behind it is false without a floor (C1).** |
| P5 | s^2/(2 mu) ~ sigma^2 T^2/(12 eps), dimension-free with temp impact; grows with m for pure OW | **Confirmed in the corrected form** (inequality `<=`; measured c_SGD is 0.75x the bound): c_SGD = 0.958, 1.163, 1.223, 1.239, 1.243, 1.244 for m = 8,...,256; pure OW: 3.76, 15.3, 59.8, 234, 924, 3670 (x4 per doubling of m). |
| P6 | failure controls fail | **Confirmed.** Time-inhomogeneous kernel: per-episode regret stays 0.0068 (floor for any palindromic iterate 0.0036); risk-averse: 0.0711 (palindromic-confined) / 0.0727 (unconfined, reflected) vs floor 0.0707. |

---

## 4. Theorem A: derivation

**Lemma 1 (regret identity).** For feasible `x` (`1'x = X0`): `J(x) - J(x*) = (1/2)(x - x*)' Gamma (x - x*)`.
*Proof.* `J(x) = J(x*) + (Gamma x*)'(x - x*) + (1/2)(x-x*)'Gamma(x-x*)`; the first-order condition is `Gamma x* = nu 1`
and `1'(x - x*) = 0`. Adaptive within-episode schedules: `E[cost | schedule path] = J(x_realised)` because
`E[sum_t x_t (P_0 - P_t)] = 0` for any predictable schedule with `sum x = X0` (write it as `-sum_u dP_u (X_u)` with
`X_u` adapted; optional-stopping / martingale transform). So a randomised or adaptive learner's regret is
`E (1/2)(x - x*)'Gamma(x - x*)`. ∎

**Lemma 2 (time reversal).** `Jr L Jr = L'`, hence `Jr Gamma Jr = Gamma`. Consequently `x*` is palindromic, and for
palindromic `x`: `L' x = Jr L x`.
*Proof.* `(Jr L Jr)[t,s] = L[m-1-t, m-1-s] = G(s-t) 1{s>t} = L'[t,s]`. If `x*` minimises over the `Jr`-invariant
affine set, so does `Jr x*`; strict convexity gives uniqueness, so `Jr x* = x*`. For `Jr x = x`:
`L' x = Jr L Jr x = Jr L x`. ∎ (Checked exactly in rational arithmetic, `m = 3..9`, and symbolically for `m = 4`.)
[REFEREE 2026-09-25] The uniqueness step ("strict convexity") needs `Gamma` positive definite on `1-perp`, not only on `V`;
this is the well-posedness hypothesis of Section 2.1 / A8. Without it the minimum over `1'x = X0` may not exist, and the
palindromic `x*` used in Lemmas 1 and 3 is the minimiser over `x0 + V`. (By a hand re-reading, not a new experiment: the proofs of
Lemma 3 and Theorem A, and Lemma 1 restricted to palindromic `x`, use only `H` on `V` and `Pi Gamma x* = 0`; Lemma 1 for
non-palindromic adaptive schedules is used only in Theorem B, whose OW subfamily is well posed.)

**Lemma 3 (reflected gradient).** In an episode with palindromic `x`, `r_t := -(q_t - q_0) = (Lx)_t - M_t` (because
`D_0 = 0`, `q_0 = P_0`). So `ghat = g0 x + r + Jr r = Gamma x - (I + Jr) M`, an unbiased estimate of `grad J(x)`, and
`Pi ghat = H e - xi` with `e = x - x* in V`, `xi = Pi (I + Jr) M = 2 Pi M` (since `Pi Jr = Pi`), using `Pi Gamma x* = 0`.
`Cov(M) = sig_tau^2 [min(t,s)]`; `tr(Pi C0 Pi) = (m^2-1)/24` (m odd), `(m^2-4)/24` (m even) with `C0 = [min(t,s)]`, so
`s^2 = 4 sig_tau^2 tr(Pi C0 Pi) = sig_tau^2 (m^2-1)/6` or `(m^2-4)/6` (verified numerically to machine precision).
*Proof of the trace:* `tr(C0 (I+Jr)/2) = m(m-1)/4 + floor((m-1)^2/4)/2` and `1'C0 1/m = (m-1)(2m-1)/6`; subtract. ∎

**Lemma 4 (error recursion).** With `x^(k+1) = x^(k) - eta_k Pi ghat`: `e_{k+1} = (I - eta_k H) e_k + eta_k xi_k`. Take
expectations of `e e'`; in the eigenbasis of `H` the diagonal entries `a_{k,i} = E (u_i' e_k)^2` decouple:
`a_{k+1,i} = (1 - eta_k h_i)^2 a_{k,i} + eta_k^2 sigma_i^2`, and `E R_k = (1/2) sum_i h_i a_{k,i}` (Lemma 1). Under (e) the
same holds with `<=` (the map `E -> (I-eta H) E (I-eta H)` preserves Loewner order).

**Proof of Theorem A(a),(c).** Put `t_k = k + k0`, `eta_k = 1/(mu0 t_k)`, `beta = h_i/mu0 >= 1`, and `t_1 >= 2 Lam/mu0 >= 2 beta`
(so `0 < 1 - beta/t < 1`). Homogeneous part: `prod_{u<k}(1 - beta/t_u)^2 <= (t_1/t_k)^{2 beta}` (use `1 - x <= e^{-x}` and
`sum_{u=1}^{k-1} 1/t_u >= ln(t_k/t_1)`). Noise part: `N_k <= (sigma_i^2/mu0^2) sum_{v<k} (t_{v+1}/t_k)^{2 beta} / t_v^2`, and
`(t_{v+1}/t_v)^{2 beta} <= e^{2 beta/t_v} <= e` (as `t_v >= t_1 >= 2 beta`), and
`sum_{v<k} t_v^{2 beta - 2} <= int_{t_1}^{t_k} x^{2 beta - 2} dx <= t_k^{2 beta - 1}/(2 beta - 1)` (the integrand is increasing
for `beta >= 1`). Hence `N_k <= e sigma_i^2 / (mu0^2 (2 beta - 1) t_k)` and
`(1/2) h_i a_{k,i} <= (1/2) h_i (t_1/t_k)^{2 beta} a_{1,i} + e sigma_i^2 beta / (2 mu0 (2 beta - 1) t_k)`. Sum over `i`, use
`(t_1/t_k)^{2 beta} <= (t_1/t_k)^2`, `beta/(2 beta - 1) <= 1`: this is (c). Summing over `k` with
`sum_k (t_1/t_k)^{2 beta} <= 1 + t_1/(2 beta - 1) <= 1 + t_1` and `sum_{k<=K} 1/t_k <= ln(1 + K/k0)` gives (a). ∎

**Proof of (b).** For a single direction put `b_k = t_k a_k`; then
`b_{k+1} = b_k [1 - (2 beta - 1)/t_k + O(t_k^{-2})] + (sigma^2/mu0^2)(1/t_k + O(t_k^{-2}))`. With `c = sigma^2/(mu0^2(2 beta - 1))`,
`d_k = b_k - c` satisfies `d_{k+1} = d_k [1 - (2 beta - 1)/t_k + O(t_k^{-2})] + O(t_k^{-2})`; since `2 beta - 1 >= 1` and
`sum 1/t = infinity`, `d_k -> 0` (Chung-type lemma; `b_k` bounded by (a)). Then `(1/2) h a_k = (sigma^2 beta / (2 mu0 (2 beta - 1) t_k))(1 + o(1))`
and summing gives the constant. ∎ (Numerics: Section 6.)

**Proof of (d).** `Gamma >= (eps/tau) I` gives `mu >= eps/tau`; `s^2/(2 eps/tau) = 4 sig_tau^2 tr(Pi C0 Pi) tau/(2 eps) <= (sigma^2 tau)(m^2/6) tau/(2 eps) = sigma^2 T^2/(12 eps)`
(using `tr(Pi C0 Pi) <= m^2/24`). ∎

**Remark (why the palindrome matters).** For a non-palindromic `x`, `E ghat - Gamma x = (Jr L - L') x != 0`. The gradient
needs the ADJOINT response `L' x` ("my trade at s also raises the cost of my later trades"), which is not observed; the
time-reversal symmetry of the optimum turns it into the forward response. This is exactly what fails for risk aversion and for
time-inhomogeneous kernels (Section 6.5).

**Remark (non-Markovian is irrelevant here).** Nothing above uses a Markov state augmentation: SGD-R is run on
power-law and oscillating kernels with the same guarantee (Section 6).

---

## 5. Theorem B: derivation

### 5.1 OW closed forms (all checked numerically)
`Gamma(a) = lam KMS(a)`, `KMS[t,s] = a^{|t-s|}`; `KMS^{-1}` is tridiagonal, giving
`x*(a) = X0 (1, (1-a), ..., (1-a), 1) / w`, `w = 2 + (m-2)(1-a)` (first and last block equal, constant interior rate),
`dx*/da = X0 (m-2, -2, ..., -2, m-2)/w^2`. The impact state is constant in the interior under `x*` (`D_t = lam a x_0`).
Increments: `q_{t+1} - q_t = sig_tau eps_t - (D_{t+1} - D_t)`, `D_{t+1} - D_t = (B(a) x)_t`,
`B[t,t] = lam a`, `B[t,s] = -lam (1-a) a^{t-s}` (`s<t`); `dB/da` explicit. Model recursion vs matrix: error 2e-16.

### 5.2 Information structure for adaptive learners
The data likelihood is `prod_t N(y_t; -(B(a) x)_t, sig_tau^2)` with `x_t` predictable (function of past observations and
independent randomisation), so the score is a martingale and the Fisher information of an episode is
`E[x' Bd' Bd x]/sig_tau^2` with `Bd = dB/da` (quadratic in the realised schedule). Summed over episodes it is the total
information; the prior information is `Jp = int pi'^2/pi = 4 pi^2/ell^2`.

### 5.3 The chain
(i) *Tangent functional.* By Cauchy-Schwarz in the `Gamma(a)`-geometry, for any `v` and feasible `x`:
`(1/2)(x - x*)'Gamma(a)(x - x*) >= <x - x*(a), v>^2 / (2 v'Gamma(a)^{-1} v)`. Fix `v = Gamma(a_c) dx*/da(a_c)`; then
`<x - x*(a), v> = psi(x) - theta(a)` with `psi(x) = <x, v>` a linear functional of the played schedule and
`theta(a) = <x*(a), v>`. So `R_k >= (1/(2 n_max)) E (psi(x_k) - theta(a))^2`.
(ii) *Functional van Trees.* For any estimator `T` of `theta(a)` built from the data and a prior vanishing at the endpoints:
`E (T - theta)^2 >= (E theta')^2/(E I_tot + Jp)`. *Proof:* `0 = int d/da[(T - theta) pi p] da = -E theta' + E[(T - theta) d/da log(pi p)]`
(joint expectation; boundary terms vanish); Cauchy-Schwarz; `E[(d log p)(d log pi)] = 0` because the score has mean zero. ∎
Hence `R_k >= c'/(Jp + I_tot(k))`, `c' = (min_W theta')^2/(2 n_max)`.
(iii) *Information is bought with regret.* For `nu > 0`: `x'Bd'Bd x <= (1+nu) x*'Bd'Bd x* + (1 + 1/nu) lam_max(Bd'Bd) ||x - x*||^2`
and `E||x - x*||^2 <= 2 R_j/mu_min` (Lemma 1; `mu_min = lam (1 - a_hi)/(1 + a_hi)`, the symbol infimum, a rigorous
eigenvalue lower bound for the Toeplitz section). So `I_tot(k) <= (1+nu) I_bar k + B S_k`, `S_k = sum_{j<=k} R_j`.
(iv) *Fixed point.* `S_K >= sum_k c'/(Jp + beta k + B S_k) >= (c'/beta) ln[(Jp + B S_K + beta(K+1))/(Jp + B S_K + beta)]`; the right side is
decreasing in `S_K`, so `S_K` is at least the root. If `S_K < C1 ln K` the logarithm is `ln K - O(ln ln K)`; otherwise
`S_K >= C1 ln K` already. Taking `C1 >= c'/beta` gives `S_K >= (1 - o(1)) (c'/beta) ln K`. ∎

### 5.4 The constants are numerical (grid) values
`I_bar = max_W x*'Bd'Bd x*/sig_tau^2`, `lam_B = max_W ||Bd||_op^2`, `n_max`, `theta'_min` on 801 grid points of `W`.
`theta'_min > 0` in every tested window (0.087 to 0.517).

### 5.5 Sharpness and limits
As `ell, nu -> 0` (with `K -> infinity`) `c'/beta -> c_sharp(a_c) := (1/2) t' Gamma t / I_1`, `t = dx*/da`, `I_1 = x*'Bd'Bd x*/sig_tau^2`
(continuity of the constants). `c_sharp` is the heuristic Bayes-regret constant of an efficient certainty-equivalent learner
(`regret_k ~ (1/2) t'Gamma t/(k I_1)`); a matching UPPER bound with this constant for the parametric learner is NOT proved
(numerics only, Section 6.3).

### 5.6 The bound is vacuous in absolute size (stated plainly)
Table (`m = 10`, `lam = 1`, `sig_tau = 1`; cost units where `c_sharp ln K` is ~ 10 at `K = 1e5`):

| window `(a_c, ell, nu)` | slope `c'/beta` | `c'/beta` over `c_sharp` | `S_LB(1e3)` | `S_LB(1e5)` | `S_LB(1e9)` |
|---|---|---|---|---|---|
| (0.7, 0.2, 0.25) | 0.170 | 0.14 | 0.050 | 0.577 | 2.07 |
| (0.7, 0.1, 0.10) | 0.474 | 0.40 | 0.024 | 0.818 | 4.89 |
| (0.7, 0.4, 0.25) | 0.0183 | 0.015 | 0.026 | 0.098 | 0.257 |
| (0.5, 0.2, 0.25) | 0.345 | 0.27 | 0.030 | 0.776 | 3.84 |
| (0.85, 0.1, 0.25) | 0.144 | 0.20 | 0.031 | 0.440 | 1.70 |
| m=20 (0.7, 0.2, 0.25) | 0.288 | 0.12 | 0.037 | 0.689 | 3.11 |

The first version of the bound (nearest-point projection onto the curve, `mu_min` instead of the `Gamma`-geometry) had slope
`c_R/(2 beta) = 2.1e-4` (about 2e-4 of `c_sharp`) and never exceeded 1 up to `K = 1e30`; it is superseded (Correction C4) but
remains in `p26_exp3a_constants.json` (`thmB`). Its *rate* content is the same `Omega(log K)`.

---

## 6. Numerics (all with explicit quote simulation; exact recursion where stated)

### 6.1 SGD-R regret (exp2; `m = 10`, `sig_tau = 1`, `K = 1e5`, 300 replicates)
See P1 above. Ratio of the Theorem-A bound to the exact cumulative regret at `K = 1e5`: 4.34, 4.49, 3.99, 3.64, 3.96.
`kappa = Lam/mu` = 4.09, 6.48, 2.53, 1.62, 3.95; `k0` = 8, 12, 5, 3, 7. Property test of the non-asymptotic bound on 300 random
environments (random positive-symbol Toeplitz kernels, `m in [3,40]`, noise 1e-2..1e1, random palindromic starts,
`mu0 in [0.3,1] mu_V`): **0 violations** of the cumulative bound (bound/actual 1.65 to 13.3, median 4.4) and **0 violations**
of the per-episode bound (worst actual/bound 0.99998 at k = 1, where the noise term is negligible).

### 6.2 Dimension scaling (exp4; T = 1, sigma = 1, rho = 3, lam = 0.5)
With temporary impact `eps = 0.05`: `kappa` 1.7-2.1, `c_SGD/J*` 6.95 -> 9.25 (m = 8 -> 256), `c_SGD` 0.958 -> 1.244, all below
`sigma^2T^2/(12 eps) = 1.667`. Pure OW (`eps = 0`): `kappa` 4.4 -> 4784, `c_SGD` 3.76 -> 3670: **pure OW is ill-posed for
learning in the continuum limit; the discretisation itself becomes the difficulty**. Monte Carlo at m = 64 (3000 episodes, 200
replicates) matches the exact recursion within 1.4 s.e.

### 6.3 Bayes regret of four learners (exp3b; common random numbers; `a ~ cos^2` on [0.6, 0.8], `m = 10`, `lam = 1`)
`sig_tau = 0.1`, `K = 1e5`, 200 replicates (seed 779; seed 778 at K = 2e4 and `sig_tau = 1` at K = 2e4 also in results/):

| learner | slope in ln K (K in [3.3e3, 1e5]) | cumulative regret at K = 1e5 | over the Theorem-B bound |
|---|---|---|---|
| SGD-R (nonparametric) | 0.373 (exact c_SGD 0.366) | 3.149 +- 0.026 | 240x |
| CE-MLE(a), lam known | 0.0107 (heuristic sharp 0.0118) | 0.1095 +- 0.0042 | 8.3x |
| Bayes-CE(a), lam known | 0.0107 | 0.0843 +- 0.0040 | 6.4x |
| CE-MLE(lam, a) | 0.0317 | 0.2673 +- 0.0113 | 20x |

The parametric slopes approach the heuristic sharp constant `E_prior c_sharp = 0.01176` from below (the prior information
`Jp = 987` delays the asymptotic regime to `K >> Jp/I ~ 1e4`). **The nonparametric SGD-R pays a factor ~35 in slope over
the correctly specified 1-parameter learner and ~12 over the 2-parameter learner.**

### 6.4 Constant ordering (exp3a chain; 24 combinations of `m in {6,10,20,40}` and `a in {0.3,...,0.95}`)
`c_sharp (parametric) <= (1/2) tr(H^{-1} Sigma_xi) (SGD preconditioned by the TRUE Hessian) <= c_SGD` held in all 24; the ratio
`c_SGD/c_sharp` ranges 4.2 to 919 (m=6, a=0.95), 8.6-702 (m=10), 27-560 (m=20), 96-563 (m=40). The second inequality is
algebra (`beta^2/(2 beta - 1) >= 1`). The first is only an observed ordering (Correction C3).

### 6.5 Failure controls and step-size necessity (exp5)
(i) Time-inhomogeneous kernel (`lam_s` growing in trade time): SGD-R settles at 0.0068 per episode, above the floor 0.0036 of any
palindromic iterate. (ii) Risk-averse (`phi = 0.15`, known risk term added to the gradient): per-episode regret 0.0711
(palindromic-confined) / 0.0727 (unconfined) vs floor 0.0707. (iii) `mu0 = c * mu`, scalar recursion in the flattest
direction: slope of `a_t` in log-log = -1, -1, -0.92, -0.662, -0.499 for `c = 0.5, 1, 2, 3, 4` (predicted `-min(2 beta, 1)`
= -1, -1, -1 (log correction at beta = 1/2), -0.667, -0.5).

**Proposition E (delimiting the claim; proved).** (i) Any learner confined to palindromic schedules has per-episode regret
at least `min_{x in x0 + V} J(x) - J(x*) > 0` whenever `x*` is not palindromic: linear regret. SGD-R is confined by
construction, so it fails for risk-averse or time-inhomogeneous problems (the optimum is then not palindromic). (ii) With
`mu0 = c mu`, `c > 2`, the homogeneous factor decays like `t^{-2 mu/mu0}` in the flattest direction, so if the initial error
has a component there, `E R_k >= c_1 k^{-2/c}` and the cumulative regret is `Omega(K^{1 - 2/c})`: the assumption that `mu0`
is a valid lower bound is not cosmetic. (iii) For pure OW the constant grows like `m^2` (Section 6.2).

---

## 7. What is and is not learned about the price of not knowing the kernel

Ordering by constant: sharp parametric `c_sharp` (0.0118 at `sig_tau = 0.1`) << OLS certainty-equivalent on the kernel (0.13, exp7)
<= SGD-R `c_SGD` (0.37). The rate `Theta(log K)` is the same for all; the constants differ by 10^1-10^3. The nonparametric
MINIMAX constant is not determined here (between `c_sharp` and `c_SGD`).

---

## 8. Cost-only feedback: the pre-registered Proposition C is false (Correction C1)

Pre-registered: with only the scalar episode shortfall, regret is `Omega(sqrt K)` (an "uninformative optimum": the value of
the objective at the optimum reveals only the product `lam * J~(x*; a)`, so `a` needs exploration whose information and cost
are both quadratic in the deviation). Numerics (exp6, `m = 10`, `lam ~ U[0.7,1.4]`, `a ~ cos^2`, 100 replicates, K = 3e4):

* L1 (dither + profile-MLE, deviation `c k^{-1/4}` along the tangent): with `sig_tau = 0.005`, floor 0.03: log-log slope of
  cumulative regret 0.711 / 0.551 / 0.505 for `c = 0.05 / 0.15 / 0.4` (rmse of a `b sqrt K` fit 0.80 / 0.135 / 0.040 vs 0.88 / 0.39 / 1.10 for
  `A ln K + B`); with zero floor and `c = 0.15`: slope 0.502 (rmse 0.0027 vs 0.165). So this learner is `sqrt K`-like.
  (At `sig_tau = 0.1` the run was noise-swamped: slope 0.93, cumulative regret 36, i.e. still linear at K = 3e4; the
  price-martingale noise is far larger than the impact cost, cf. Section 12.)
* **L2 (block, then certainty equivalence): with ZERO noise floor the first-episode block `(X0, 0, ..., 0)` has cost
  `lam X0^2/2` and zero timing noise, so `lam` is revealed exactly at constant regret cost; afterwards the information about
  `a` at `x*` is nondegenerate and the regret is 0.316 (all of it the block) plus a negligible `log K` tail** (final cumulative
  0.316 at K = 3e4). With a floor of 0.03 the scale is only known to ~10%, the learner locks onto a biased `a` and regret grows
  linearly (cumulative 0.314 after one episode, 1.61 at k = 13575, 3.18 at k = 3e4, i.e. ~1e-4 per episode): the classical incomplete-learning/stall phenomenon (cf. Keskin-Zeevi, Broder-
  Rusmevichientong, den Boer-Zwart, cited, not used).

So the `sqrt K` lower bound is false when a noise-free experiment exists, and with a floor I could not close the proof: the
information-vs-regret lemma (`info <= C * regret`) fails far from the optimum in heteroskedastic noise (information from a far
design grows like `||x||^2` only if timing noise dominates the floor; the regime analysis was not completed). **Status: conjectured
for a positive noise floor, retracted otherwise.**

---

## 9. Exploratory (no theorem): a kernel-estimating learner beyond the palindromic case (exp7)

OLS on the differenced (increment) regression, nonparametric in the `m-1` kernel values, eigenvalue-clipped, plus certainty
equivalence. `m = 10`, OW `a = 0.7`, `sig_tau = 0.1`, 200 replicates, K = 2e4, one seed. Risk-neutral: slope in ln K 0.131
(OLS-CE) vs 0.248 (SGD-R; c_SGD 0.253). **Risk-averse (`phi = 0.15`, optimum not palindromic): OLS-CE slope 0.057, log-log slope 0.07
(log-like), per-episode regret 3e-6 at the end, while SGD-R (reflected) has linear regret (0.0707 per episode).** The Toeplitz
design at the OW-optimal schedule is only polynomially ill-conditioned (`s_min/s_max` 0.05-0.4 for `m <= 40`), so the
adjoint response is identifiable from one design. Consequence: my early conjecture that the non-palindromic case needs
`sqrt K` exploration is not supported (Correction C6); a log-K rate with a kernel-estimating learner is plausible but
unproved, and its analysis needs the positive-definiteness projection and control of the adjoint error.

---

## 10. Adversarial verification (two required rounds by me, plus re-checks)

[REFEREE 2026-09-25] This section is SELF-verification. One independent referee round followed (Section 0.1: MINOR_ISSUES,
no material findings, with an explicit list of what the referee did not check). Nothing below was re-run or altered by the referee round.

Scripts: `p26_adv1_derivation_attack.py`, `p26_adv1b_odd_m_recheck.py`, `p26_adv1c_per_episode_bound.py`,
`p26_adv2_independent_market.py`, `p26_adv2b_accounting_recheck.py`, `p26_adv2c_perepisode_recheck.py`.

### 10.1 Round 1 (fresh notation: `scipy.linalg.toeplitz`, `np.flip`, explicit lag loops, `PCG64DXSM` seeds)
A. Exact rational arithmetic (sympy `Rational`), 28 random PD kernels, `m = 3..9`: `Jr L Jr = L'` exact; optimum palindromic exact;
reflected gradient equals `Gamma x` exactly on palindromic `x`; on generic `x` the discrepancy equals `(Jr L - L')x` exactly and
is nonzero in 28/28 cases. Symbolic (free kernel symbols), `m = 4`: `Jr L Jr = L'`, `Jr Gamma Jr = Gamma`, reflected gradient identity: all True.
B. Property test of the non-asymptotic Theorem-A bound: 300 random environments, 0 violations (see 6.1); per-episode bound 0 violations.
C. Fisher/van Trees bookkeeping on the OW increments model with a fixed design: posterior-mean MSE / `1/(k I_1 + Jp)` = 1.155,
1.095, 1.036 for `k = 50, 500, 5000` (>= 1 as required, -> 1); MLE variance x `k I_1` = 1.015, 1.026, 1.067.
D. SGD-R vs exact recursion on tiny `m` (3, 4, 5) and Student-t(6) noise: consistent within MC error (see 10.4).

### 10.2 Round 2 (independent implementation)
A trade-by-trade simulator with explicit state recursion (OW) or explicit history convolution (power law) and explicit fill
accounting; SGD-R sees only quotes.
1. `E[realised shortfall] = (1/2) x' Gamma x`: OW palindromic z = -2.23, OW generic 1.40, power-law 0.14, 0.14 (single
   400k-sample draws). Re-check (2b): 20 further draws: mean z 0.06, sd 1.20, mean relative error 3.7e-5, max |z| 2.86 (chance).
2. SGD-R from quotes vs exact recursion (OW and power law, 500 replicates, K = 1500): all |z| <= 1.74.
3. Fisher information by Monte-Carlo score variance vs closed form: ratio 0.9949 (s.e. 0.0032).

### 10.3 Step-by-step lower-bound chain on real learner output
For Bayes-CE and SGD-R (600 replicates, K = 4000), with the ACTUAL accumulated Fisher information of each learner's designs:
`R_k >= c'/(Jp + I_tot(k))` holds at every checked `k`; minimum ratio LHS/RHS 2.8 (Bayes-CE), 87 (SGD-R).

### 10.4 Anomalies flagged and resolved (recorded, not silently dropped)
* Round 1 D showed `z = -3.09` (m = 5) with 600 replicates. Re-test (1b): 20000 replicates, 5 values of `m`, 3 seeds each: the 15 final
  z-scores have mean 0.41 and sd 0.90 (odd m: 0.11; even m: 0.86). Chance.
* exp2 showed one per-episode `z = -3.98` (k = 35, OW a = 0.7, 300 replicates). Re-test (2c): 40000 replicates, 6 seeds, 3
  `k` values: 18 z-scores, mean -0.03, sd 0.92. Chance (heavy-tailed small-sample means).
* The first Round-1 run hung on a symbolic 4x4 inverse with `simplify` and was killed; replaced by exact rationals plus the
  premise `Jr Gamma Jr = Gamma` symbolically (not a mathematical error).

---

## 11. Real-data check: not possible; not faked

Inventory (`D:\xauusd_system\data`, `D:\market-dynamics-research\data`): XAUUSD training arrays; FX m1 bid/ask;
crypto: `crypto_bookdepth` (BTC/ETH: 1-minute perpetual klines with `taker_buy` volume, 1,928,160 bars, 0 gaps, 0 duplicates,
1-minute log-return s.d. 6.7e-4, kurtosis 120, largest single bar 0.30% of the sum of squares -- no single observation
dominates; ~3.77M depth-band snapshots at ~30 s cadence over 2023-01-01..2026-08-31 with 3 missing days flagged, whose
field values (e.g. 7.2e7, 1.6e8) look like notional depth per percentage band, not best quotes -- I did not interpret them);
two days of 1-second book-ticker OFI; perp basis, funding, whale transfers, DEX pools. **All are market-wide observational
series.** The claims here concern a learner's OWN randomised/optimised schedules: identification needs own-trade variation and
metaorder identifiers, which do not exist in this environment (same wall as problem 23). Calendar continuity, duplicates and
dominance were checked for the 1-minute series only because they are the only ones I touched; no rolling estimate was built.

---

## 12. Realistic-size arithmetic (assumptions, not data)

Temporary-impact-dominated cost, `J* ~ eps X0^2/(2T)`; `I_tau := eps X0/T` the impact at TWAP speed; `sigma_T = sigma sqrt(T)`;
`q := I_tau/sigma_T`. Then the Theorem-A(d) constant over `J*` is at most `sigma_T^2/(6 I_tau^2) = 1/(6 q^2)`.
Episodes for the per-episode regret to fall to 1% of `J*` (sharp constant; the proved bound needs ~2.7x more):
`q = 0.3, 0.1, 0.03` -> `185, 1.7e3, 1.9e4`. The exp4 example (`q = 0.05` with a substantial transient part) has measured
`c_SGD/J* = 9.25` (transient cost in `J*` and `c_SGD < bound` make it smaller than `1/(6q^2) = 67`). The choice of `q` (10-30x
noise-to-impact per metaorder) is a rule of thumb from the square-root-law literature, not verified here. The parametric
learner is ~10-30x cheaper in episodes when its family is correctly specified and unusable when it is not.

---

## 13. Proved / conjectured / tested-and-failed / open

| item | status |
|---|---|
| Lemmas 1-3 (regret identity; time reversal; reflected gradient; `s^2` closed form) | **Proved**; verified exactly and by simulation |
| Theorem A(a)-(d) | **Proved** (self-contained); property-tested on 300 environments |
| Theorem A(e) (martingale-difference noise, Loewner) | **Proved** in one line (monotonicity of the recursion); only Gaussian and Student-t(6) i.i.d. tested |
| Theorem B (`Omega(log K)`, tangent-functional van Trees, adaptive learners) | **Proved**; constants numerical (grid); chain verified on learner output |
| Corollary D (`Theta(log K)` for the risk-neutral class) | **Proved** given A and B; constants differ by 10^1-10^3 |
| Sharp parametric constant `c_sharp` as a matching upper bound | **Conjectured** (numerics: slope 0.0107 vs 0.0118, approaching from below) |
| SGD-R fails for non-palindromic optimum (risk aversion, time-inhomogeneity) | **Proved** for confined learners (Prop. E(i)); numerics for the reflected-unconfined variant |
| Wrong (too large) `mu0` gives polynomial regret | **Proved** (homogeneous recursion) + scalar numerics |
| Cost-only `Omega(sqrt K)` (Prop. C) | **Tested-and-failed** without a noise floor (block reveals scale); **conjectured** with a floor |
| Kernel-estimating CE learner has log-K regret beyond palindromic | **Conjectured** (one-seed exploratory numerics) |
| Unknown `g0`; signals; high-probability bounds; continuous-time (`L^2`) limit of Theorem A | **Open** (the Hilbert-space SGD argument looks routine when `Gamma >= eps I`, but I did not write it) |
| Minimax nonparametric constant | **Open** (between `c_sharp` and `c_SGD`) |
| Adaptive/estimated `mu0` (parameter-free step size) | **Open** |

---

## 14. Corrections (labelled; nothing silently edited)

* **C0.** The survey's statement that no regret guarantee exists for non-Markovian transient impact is false: Park-Van Roy (2015)
  and Neuman-Zhang (2026). My commit 8fbd91c already records this; the survey file was not edited (out of scope).
* **C1.** Pre-registered Proposition C (Omega(sqrt K) for cost-only feedback) retracted: with no noise floor a block trade reveals
  the impact scale exactly (Section 8). My "information <= C x regret" lemma also fails in heteroskedastic noise far from the optimum.
* **C2.** Pre-registered Theorem B said the lower bound holds "including the impact state itself". Wrong: if the impact state
  (equivalently the unaffected price) were observed noise-free, `a` is identified from one episode. The bound is for quotes with the
  martingale noise (Section 2.2).
* **C3.** I first wrote that `c_sharp <= (1/2) tr(H^{-1} Sigma)` "must hold if the bookkeeping is right". It is not a logical
  necessity (an oracle-Hessian learner is not a legitimate competitor in the learning problem). It is an observed ordering; the docstring
  of `p26_exp3a_constants.py` was corrected.
* **C4.** The first Theorem-B constants were 1e-3 of the truth; replaced by the tangent-functional version (14%-40% of the sharp
  constant at small windows). Both are in the JSON.
* **C5.** Two single-run anomalies (z = -3.09, z = -3.98) were resolved as chance (Section 10.4).
* **C6.** The claim "risk-averse case needs sqrt K exploration" was dropped (Section 9).
* **C7.** exp6 at `sig_tau = 0.1` was noise-swamped; the runs at 0.005 were added and both are reported.
* **Referee-round edits (2026-09-25), tagged `[REFEREE 2026-09-25]` in place, all minor** (Section 0.1): F1 well-posedness
  hypothesis added (2.1, A8, Lemma 2); F2 finite-`tau` correction to the condition-number closed form (after A(d)); F3 scope of the
  Neuman-Zhang comparison (Section 0, 2.2); F4 miscategorised citation arXiv:2307.02375 (1.2). No theorem statement, rate or
  numerical result was changed. F1 makes an implicit hypothesis explicit, so the class the theorems apply to is now stated as the
well-posed one (an honest narrowing of the wording of the class, not of any formula); F2 corrects a closed-form remark; F3 and F4
are scope and citation wording.

---

## 15. Reproduction

From the worktree, with one python process at a time (OMP/MKL/OPENBLAS threads = 1):
`p26_exp1_identities.py`, `p26_exp2_sgd_regret.py 100000 300`, `p26_exp3a_constants.py`, `p26_exp3b_bayes_simulation.py 100000 200 779 0.1`,
`p26_exp4_dimension_scaling.py`, `p26_exp5_failure_controls.py`, `p26_exp6_cost_only.py 30000 100 <floor> <c> 91 <sig_tau>`,
`p26_exp7_ols_ce_beyond_palindromic.py 20000 200 606`, the `p26_adv*` scripts, `p26_chart.py`. Seeds are in the JSON files.
