# Problem 26 -- RL regret for optimal execution under transient (Obizhaeva-Wang-type) impact

*Branch `attempts/problem26-rl-regret-transient-impact-execution` (from
`survey/area11-financial-ml-theory`). Started 2026-09-25, attacking candidate 5 of that survey's
ranked shortlist.*

**STATUS OF THIS FILE: WIP commit 1 -- survey and the precise claim, written BEFORE any code was run.**
Sections 4 onward are placeholders that later commits fill in. Nothing below Section 3 has been
verified yet; the pre-registered numerical predictions in Section 3 are fixed here so they cannot be
tuned after the fact.

---

## 1. Survey: the "void" in the survey document is not a void

The area-11 survey (`papers/market_dynamics_survey_area11.md`, table row 5 and the cross-check
table) says: "no RL algorithm has a proven regret/PAC/convergence guarantee once impact is genuinely
non-Markovian" and that "every 2024-2026 paper in this exact sub-area ... supplies only an
empirical deep-RL heuristic with zero guarantees". **That statement is false as written.** Two
papers with genuine regret guarantees exist, one of them for a fully nonparametric non-Markovian
kernel. (Correction to the survey, labelled: C0 in Section 8.)

Bibliographic details below were checked through the arXiv API and Crossref on 2026-09-25 (not from
memory). "Read" means I downloaded the arXiv PDF and read the model, theorem statements and remarks;
"abstract only" means I read only the arXiv abstract.

### 1.1 What is proved in the literature

1. **Park, B. and Van Roy, B., "Adaptive execution: exploration and learning of price impact",
   Operations Research 63(5):1058-1076 (2015), DOI 10.1287/opre.2015.1415; arXiv:1207.6423.**
   (Read.) Infinite-horizon, average risk-adjusted profit. Price change = observed-factor term +
   permanent impact + a finite sum of *exponentially decaying transient* impacts (this is the
   Obizhaeva-Wang state augmentation) + noise. The trader must learn the impact coefficients while
   trading. Their algorithm CTRACE (regularised, confidence-triggered certainty equivalence) has a
   finite-time expected regret bound `O(log^2 T)`. Key limits: the decay rates `r_m` are *assumed
   known* (Assumption 1(c)); the setting is a single infinite-horizon trajectory with
   return-predictive factors that excite the system "for free" (no hard liquidation constraint);
   **no lower bound is given.** The arXiv text states "Detailed proofs are available upon request".

2. **Neuman, E. and Zhang, Y., "Statistical learning with sublinear regret of propagator models",
   Annals of Applied Probability 36(4):2873-2915 (2026), DOI 10.1214/25-AAP2155; arXiv:2301.05157.**
   (Read: model, Theorem 2.10, Theorem 2.16, Theorem 2.19, Corollary 2.21, Remarks 2.12/2.20.)
   Episodic liquidation with an *unknown nonparametric convolution propagator* `G` (Volterra,
   non-Markovian) and unknown linear temporary impact `eps`, revenue-risk objective with a
   predictive signal. Phase-based explore/exploit; kernel estimated by Tikhonov-regularised least
   squares from deterministic (H^1) exploration strategies. Results: estimation rate `N^{-1/6}`
   (regular kernel) and a slower rate for singular power-law kernels, proved order-optimal *for that
   estimator and exploration class* (Remark 2.12); performance gap quadratic in the model error
   (Thm 2.16); **regret `O(N^{3/4})` for a regular kernel** and a kernel-singularity-dependent
   exponent for power-law kernels (Cor. 2.21). The authors state (Remark 2.20) that this
   "underperforms the square-root (or logarithmic) regret" of finite-dimensional parametric
   problems "due to the infinite-dimensional non-parametric kernel estimation", and leave better
   estimators "for future research". **No regret lower bound is proved.**

3. **Neuman, E., Stockinger, W. and Zhang, Y., "An offline learning approach to propagator
   models", arXiv:2309.02994 (2023).** (Abstract only.) Offline (static dataset) nonparametric
   propagator estimation plus a pessimistic plug-in strategy; bound on execution cost. Not an
   online regret result; not read in detail.

### 1.2 Empirical RL-with-unknown-impact papers (no guarantees; abstracts only)

Micheli and Monod, arXiv:2410.13493 (DDPG, non-Markovian decay kernels, 2024);
Meng, Voss, Detering, Farolfi, Osher, Menz, arXiv:2501.15106 (in-context operator networks for
unknown propagator kernels, 2025); Chen, Ludkovski and Voss, Quantitative Finance 24(1):15-34
(2023), arXiv:2204.08581 (NN surrogates, parametric execution); Espana, Hafsi, Lillo, Vittori,
arXiv:2511.15262 (2025); Tsaknaki, Lillo, Mazzarisi, arXiv:2307.02375 (Bayesian online
change-point learning of order flow/impact, 2023). None of these proves a regret or PAC bound as
far as their abstracts state; I did not read their theorems (if any).

### 1.3 The structural background used (classical, cited for the model, not re-proved)

Obizhaeva and Wang, J. Financial Markets 16(1):1-32 (2013); Alfonsi, Fruth and Schied,
Quantitative Finance 10(2):143-157 (2010); Alfonsi, Schied and Slynko, SIAM J. Financial Math.
3(1):511-533 (2012); Gatheral, Schied and Slynko, Math. Finance 22(3):445-474 (2012); Gatheral,
Quantitative Finance 10(7):749-759 (2010); Bouchaud, Gefen, Potters and Wyart, Quantitative
Finance 4(2):176-190 (2004). For the learning-theory side: Hazan, Agarwal and Kale, Machine
Learning 69:169-192 (2007) (logarithmic OCO regret); Agarwal, Bartlett, Ravikumar and Wainwright,
IEEE Trans. Inf. Theory 58(5):3235-3249 (2012) (oracle lower bounds); Shamir, arXiv:1209.2388
(bandit/derivative-free convex optimisation); Simchowitz and Foster, arXiv:2001.09576 (online LQR);
Basei, Guo, Hu and Zhang, arXiv:2006.15316 (episodic continuous-time LQ); Keskin and Zeevi,
Operations Research 62(5):1142-1167 (2014), Broder and Rusmevichientong, Operations Research
60(4):965-980 (2012), den Boer and Zwart, Management Science 60(3):770-783 (2014) (incomplete
learning / uninformative-optimum phenomenon in dynamic pricing); Gill and Levit, Bernoulli
1(1/2):59-79 (1995) (van Trees inequality). **I did not verify lemma numbers in any of these; where
a statement from them is used it is either re-proved in this note or explicitly listed as a black
box in Section 2.**

### 1.4 The residue

The gap is therefore *not* "nothing is known". After Park-Van Roy and Neuman-Zhang the open residue
is:

* (R1) **No regret lower bound** for learning transient impact in the liquidation problem -- so it is
  unknown whether `N^{3/4}` (nonparametric) or `log^2 T` (parametric) are rate-tight.
* (R2) Whether the `N^{3/4}` polynomial price of nonparametric kernel learning is *intrinsic* or an
  artifact of (a) estimating the kernel at all (an ill-posed inverse problem), (b) separating
  exploration from exploitation, (c) smooth exploration strategies.
* (R3) How the answer depends on **what the learner observes** (full price path vs per-slice cost
  vs total cost) -- the empirical RL papers typically feed the agent a reward, not the impact path.

## 2. Setting, precise claims, assumptions, black boxes

### 2.1 Setting (S)

* Uniform grid: `m >= 3` trading slices `t = 0..m-1`, slice length `tau`, horizon `T = m*tau`.
  Trade vector `x in R^m` (sells positive, buys negative allowed), hard constraint `sum_t x_t = X0 > 0`
  (full liquidation, Obizhaeva-Wang style; *not* the soft terminal penalty of Neuman-Zhang).
* Episodes `k = 1..K`, each starting from a clean book (`D_0 = 0`).
* Unaffected price: Gaussian martingale, `P_t = P_0 + M_t`, `M_t = sigma_tau * sum_{u<t} eps_u`,
  `eps_u` iid N(0,1), independent of trades and across episodes.
* Transient impact, stationary symmetric-kernel form: pre-trade quote
  `q_t = P_t - D_t`, `D_t = sum_{s<t} G(t-s) x_s`. Obizhaeva-Wang: `G(l) = lambda * a^l`,
  `a = exp(-rho*tau)`.
* Fill price of slice `t`: `q_t - (g0/2) x_t` (self-impact / temporary coefficient `g0 > 0`).
* Expected implementation shortfall of a deterministic schedule: `J(x) = (1/2) x' Gamma x`,
  `Gamma = g0 I + L_G + L_G'`, `(L_G)_{ts} = G(t-s) 1{t>s}`. Risk-neutral.
* Optimum: `x* = argmin_{1'x = X0} J`; regret `R_K = sum_k [J(x^(k)) - J(x*)]`.
* Class `C(mu, Lam)`: all kernels with `mu I <= Gamma <= Lam I`. Pure Obizhaeva-Wang (`g0 = lambda`,
  `G(l) = lambda a^l`) has `Gamma = lambda * KMS(a)`, `KMS_{ts} = a^{|t-s|}`, spectrum in
  `[lambda(1-a)/(1+a), lambda(1+a)/(1-a)]`.

### 2.2 The precise claims

**Theorem A (upper bound, nonparametric, path feedback).** Suppose the learner observes the
pre-trade quotes `q_0..q_{m-1}` of every episode, knows `g0` and a lower eigenvalue bound `mu`.
Let `J` be the time-reversal `(Jx)_t = x_{m-1-t}` and `V = {d : 1'd = 0, Jd = d}`. The algorithm
*reflected-profile projected SGD* keeps `x^(k)` palindromic with `sum = X0`, forms
`ghat_k = g0 x^(k) + r_k + J r_k`, `r_k(t) = -(q_t^(k) - q_0^(k))`, and updates
`x^(k+1) = x^(k) - eta_k Pi ghat_k` (`Pi` = orthogonal projector on `V`, `eta_k = 1/(mu (k + k0))`).
Then for **every** kernel in `C(mu, Lam)` (no parametric form, no estimation of `G`):
`E[R_K] <= (e * s^2 / (2 mu)) * ln(1 + K/(t0 - 1)) + B_burn`, where `s^2 = tr Cov(Pi (I+J) M)`
and `B_burn` is an explicit burn-in term, `t0 = k0 + 1 >= 2*Lam/mu`; and
`limsup E[R_K]/ln K <= s^2/(2 mu)`. With `g0 = eps/tau` and `T` fixed, `s^2/mu` does not grow with `m`.

**Theorem B (lower bound).** Restrict to the Obizhaeva-Wang subfamily with `lambda` known and only the
resilience factor `a` in a compact interval `[a1, a2] subset (0,1)` unknown. For every learning
algorithm (deterministic or adaptive within episodes, any observation of the price path, including
the impact state itself) and a smooth prior on `a`, the Bayes regret satisfies
`E[R_K] >= c_B ln K - c_B'` with explicit `c_B > 0`. Hence, together with Theorem A, the minimax
regret of the class is `Theta(log K)`, and `N^{3/4}` of Neuman-Zhang is not the rate of the
risk-neutral problem.

**Proposition C (value of the observation, lower bound only).** In the same Obizhaeva-Wang family
with `(lambda, a)` both unknown, if the learner sees only the scalar realised shortfall of each
episode, every algorithm has Bayes regret `>= c_C sqrt(K) - c_C'`. (An `~O(sqrt K)` upper bound is
*not* claimed to be proved here; it is only plausible from dither-and-regress arguments.)

### 2.3 Assumptions I added (all of them; a referee should attack these)

* (A1) Uniform grid, stationary kernel, fixed known horizon; **no signal, no risk aversion**
  (risk-neutral). Neuman-Zhang's setting is strictly more general. The claim is about the
  risk-neutral sub-class only.
* (A2) Episodic resets: `D_0 = 0` at the start of every episode.
* (A3) Unaffected price is a Gaussian martingale independent of trades; variance homoskedastic.
  Gaussianity is used only in the lower bounds; Theorem A needs only zero-mean, finite covariance.
* (A4) `g0` (self-impact / temporary coefficient) is *known*. (A relaxation to estimated `g0` is a
  remark, not a theorem.)
* (A5) A lower spectral bound `mu` of `Gamma` is *known* (sets the step size). A wrong `mu` costs
  a constant, not a rate, but I have not proved the misspecified-`mu` bound.
* (A6) The learner sees pre-trade quotes with no microstructure noise other than the martingale.
* (A7) Regret is measured on *expected* shortfall given the past (same convention as Neuman-Zhang).

### 2.4 Black boxes (to be updated as the write-up proceeds)

* Theorem A: none planned (the SGD recursion for a quadratic is elementary and is proved in full in
  Section 4).
* Theorem B: the van Trees inequality (one-dimensional, sequential-design form) -- to be re-proved
  in Section 5 from Cauchy-Schwarz; Gaussian sequential likelihood structure (standard).
* Proposition C: the matrix (multi-parameter) van Trees inequality, cited to Gill-Levit
  *without* verified lemma number.

## 3. Pre-registered numerical predictions (fixed before any code was run)

* P1. The exact expected regret of SGD-R (deterministic covariance recursion) and its Monte Carlo
  simulation agree to within Monte Carlo error; in `ln K` the regret is linear with slope
  `sum_i sigma_i^2 beta_i / (2 mu (2 beta_i - 1))` (`beta_i = h_i/mu`).
* P2. The reflected gradient `g0 x + r + J r` is unbiased for `Gamma x` iff `x` is palindromic
  (bias of order `||(I - J) L x||` otherwise).
* P3. No algorithm tested (SGD-R, correctly-specified 2-parameter certainty-equivalent MLE,
  1-parameter MLE) has Bayes regret below the Theorem-B lower bound.
* P4. Cost-only feedback: log-log slope of regret vs `K` near 0.5 (0.4-0.6); path feedback: `R_K`
  is linear in `ln K` (log-log slope well below 0.3 at large K).
* P5. The SGD-R constant `s^2/mu` is within a factor 1.5 across `m in {8,...,128}` at fixed `T`,
  `eps` (dimension-free).
* P6 (failure controls, these should make the algorithm FAIL and so delimit the claim):
  time-varying kernel; risk-averse objective (non-palindromic optimum) -- linear regret.

## 4-8. (placeholders -- filled by later commits)

4. Derivations for Theorem A. 5. Derivation for Theorem B and Proposition C. 6. Numerics.
7. Adversarial rounds. 8. Proved / conjectured / tested-and-failed / open table and corrections
(C0 = survey correction, above).
