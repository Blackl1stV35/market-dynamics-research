# Problem 25, attempt 1 -- CVaR-ERM generalization beyond exponential mixing:
# a matching minimax effective-sample-size law N*(n) = n / a*(n) for beta-mixing classes,
# polynomial mixing gives a POLYNOMIAL (not logarithmic) loss

*Branch `attempts/problem25-cvar-erm-beyond-exponential-mixing`, cut from
`survey/area11-financial-ml-theory` (candidate 6, Robust-ML section 1). Written 2026-09-25.
Status line is at the top of section 0 and is updated as work lands; this file is committed
early and often (WIP commits) so a crash cannot lose it.*

**This is a self-verified draft. An independent referee reads it next. Every assumption I added
is flagged with the tag `[ASSUMPTION-ADDED]`; every step I could not close is tagged `[GAP]`.**

---

## 0. Status and verdict (placeholder until section 9 is filled in at the end)

(see section 9)

---

## 1. Literature survey -- is the gap real?

### 1.1 The anchor paper and exactly what it assumes

The anchor for candidate 6 is **Mulumudi, Manupriya, Aminian, Raj, "On the Generalization and
Robustness in Conditional Value-at-Risk", arXiv:2602.18053 (20 Feb 2026, stat.ML)** (byline
verified through the arXiv API, not from memory). I downloaded the full PDF and read the
statements and the proofs of the dependent-data section (main text Section 3.2, Assumption 2.2,
Theorem 3.4; Appendix B.5), page-image-checked against the text extraction.

What they set up (their notation `lambda` = my `eps`):

* Losses `ell(h,z) >= 0` with a uniform `(1+eps)`-moment bound `E ell^{1+eps} <= M`, `0<eps<=1`.
* CVaR through the Rockafellar-Uryasev (RU) variational form
  `R_a(h) = inf_t { t + E (ell(h,Z)-t)_+ / a }`.
* **Assumption 2.2 (their words): strictly stationary and beta-mixing "with exponentially
  decaying coefficients": beta(k) <= c0 exp(-c1 k).**
* **Theorem 3.4 (their claim): with probability >= 1 - delta - n^{-O(1)},
  `sup_h |R^_a(h) - R_a(h)| <= C a^{-1} M^{1/(1+eps)} ((d log n + log(1/delta)) / (n / log n))^{eps/(1+eps)}`
  and a matching minimax lower bound with the same `n/log n` effective sample size over the
  class of exponentially beta-mixing laws.** They then say "dependence introduces an
  unavoidable logarithmic degradation in the effective sample size ... this loss is
  information-theoretically necessary."

So the exponential-mixing hypothesis is, exactly as the survey said, load-bearing: the
`n / log n` is the block length `a_n ~ log n` forced by making `n beta(a_n) = n^{-O(1)}`
under exponential decay. Nothing is said about polynomial (algebraic) mixing, about
non-summable mixing coefficients, or about what block length is *necessary* rather than merely
sufficient.

### 1.2 What else is known (each byline checked; see section 10 for the verification log)

* **Roy, Balasubramanian, Erdogdu, "On Empirical Risk Minimization with Dependent and
  Heavy-Tailed Data", arXiv:2109.02224 (2021).** ERM (mean risk, not CVaR) under *strictly
  stationary exponentially beta-mixing* data (their Assumption 2.1(a): `beta(k) <= exp(-c k^{r})`);
  heavy tails of the noise/interaction handled by multiplier-process control. Exponential
  mixing again. No polynomial-mixing statement.
* **Shen, Zhang, Zhou, "SGD with Dependent Data: Optimal Estimation, Regret, and Inference",
  arXiv:2601.01371 (Jan 2026).** Uses a physical-dependence framework (Wu) that they state is
  *incomparable* with strong mixing. Not a mixing result; does not address CVaR.
* **Mohri & Rostamizadeh, "Stability Bounds for Stationary phi-mixing and beta-mixing
  Processes", JMLR 11 (2010) 789-814** (byline and Theorem 12 read directly from the JMLR PDF).
  Bounded costs; an explicit *algebraic* beta-mixing case `beta(k) = beta0 k^{-r}`, `r > 1`,
  handled by Yu-type blocking with the block size tuned to the mixing rate (their block size
  scales like `eps^{-1/(r+1)}`). So polynomial mixing *is* treated in the bounded-loss
  stability literature, with the same blocking device; it is an upper bound only, for bounded
  costs, and for bounded costs blocking is known to be loose under summable mixing (Bernstein-type
  inequalities under strong mixing, Merlevede-Peligrad-Rio, give `n^{-1/2}`). Kuznetsov-Mohri
  (Machine Learning 2016, Crossref-verified) extends to non-stationary mixing, again bounded
  losses. Nothing here is heavy-tailed or a lower bound. What is new below is that in the
  *heavy-tailed moment class* the blocking exponent is **sharp** (section 4).
* **Bartkiewicz-Jakubowski-Mikosch-Wintenberger, "Stable limits for sums of dependent infinite
  variance random variables", arXiv:0906.2717.** For a *fixed* regularly varying stationary
  process, clustering of extremes enters the limit through cluster/extremal-index quantities,
  a constant-factor effect, not a power of `n`. This is the *fixed-process* counterpart of
  the *uniform-over-a-mixing-class* statement proved here (see section 6.2).
* **Ferro-Segers 2003 (extremal index / cluster estimation)**, already the machinery of
  problem 11 and problem 20 attempt 4.
* **CVaR concentration:** Kolla-Prashanth-Bhat-Jagannathan (2019, unbounded losses, i.i.d.);
  Holland-Haress (heavy-tailed CVaR/spectral-risk learning, i.i.d., finite-variance). No
  dependent-data content.

### 1.3 arXiv searches for a prior closure of the gap

I ran arXiv-API searches combining {CVaR, expected shortfall, empirical risk minimization,
generalization} with {beta-mixing, algebraic/polynomial mixing, dependent data, long memory,
minimax, effective sample size, heavy-tailed}. The only paper treating CVaR-ERM under dependence
is the anchor itself. I found **no paper giving CVaR (or any tail-functional) generalization
under non-exponential mixing, and none giving a lower bound whose effective sample size is
derived from the mixing coefficients**. (Search coverage is limited to arXiv + Crossref +
web search; a journal-only result could have been missed. `[LIMITATION]`)

**Verdict on "is the gap real?": yes.** Not closed by a recent paper. Two independent
observations sharpen it (both about the anchor's own dependent-data theorem):

1. **(Novel gap.) Nothing beyond exponential mixing.** No rate at all for polynomial mixing.
2. **(A defect in the anchor, found while attacking the gap.)** The anchor's *lower-bound proof*
   for Theorem 3.4 (page 27 of the arXiv v1 PDF) is not a valid proof of a dependence-driven
   lower bound. It cuts the sample into `N ~ n/log n` blocks and says "for minimax lower bounds
   it suffices to work with the independent block model ... Henceforth, we assume we observe
   `N` i.i.d. samples", then applies the i.i.d. Fano argument with `N` samples. But each block
   holds `a_n ~ log n` data points, and for a generic member of the class (including i.i.d.
   data) an estimator sees `n`, not `N`, samples' worth of information; the reduction silently
   treats a block as one i.i.d. draw of the *worst-case* law, without constructing a
   beta-mixing process in the class whose blocks are that worst case. The statement (loss of a
   `log n` factor in the effective sample size) is **true** -- section 4 proves it for a
   two-hypothesis subclass with an explicit cluster construction -- but the argument as
   written establishes nothing about dependence. Separately, the upper-bound proof steps
   (60)-(64) have bookkeeping gaps (the inter-block gap points are dropped between (59)
   and (60); the block variables are given moment bound `B^{1+eps}` in (61), and with that
   moment bound the balancing choice (63) does not yield (64) -- I could not reproduce the
   step). I re-prove the upper bound independently in section 3, so nothing here depends on
   their proof. `[These are statements about the text of v1 of the arXiv preprint; a later
   version may differ.]`

The candidate therefore reduces to a precise question the literature leaves open:

> **What is the minimax effective sample size of CVaR-ERM over stationary beta-mixing laws with
> a `(1+eps)`-moment bound, as a function of the mixing rate -- and is Yu-Berbee blocking
> sharp?**

---

## 2. The precise claim (stated before any code)

### 2.1 Setting

* `(Z_t)_{t in Z}` strictly stationary, values in a measurable space, observed `Z_1..Z_n`.
* Hypothesis class `H`, loss `ell(h,z) >= 0`, uniform moment bound `sup_h E ell(h,Z)^{1+eps} <= M`,
  with **`eps in (0,1)`** (open interval; see 5.4 for `eps = 1`).
* Tail level `alpha in (0,1)`. `R_alpha(h) = inf_{t in R} { t + E (ell(h,Z)-t)_+ / alpha }` and
  `R^_alpha(h)` the same with the empirical measure `P_n`. ERM: `h^ in argmin_h R^_alpha(h)`.
* beta-mixing coefficients `beta(k) = sup_j beta( sigma(Z_s: s<=j), sigma(Z_s: s>=j+k) )`
  (Bradley's absolute-regularity coefficient = total-variation distance between the joint law
  of past and future and the product of marginals).
* `betabar : {1,2,...} -> [0,1]` nonincreasing (the *mixing certificate*). The class
  `P(M, eps, betabar)` = stationary processes with the moment bound and `beta(k) <= betabar(k)`.
* One family of "crossing lengths":
  ```
  a_c(n) := min { a >= 1 : n * betabar(a) <= c * a }            (c > 0)
  ```
  i.e. the block length at which the coupling error `(n/a) betabar(a)` of Yu-Berbee blocking
  falls to `c`. The **upper bound uses `a* := a_{1/8}(n)`** and the **lower bound uses the
  cluster length `m := a_{4/5}(n)`**. Effective sample size `N*(n) := n / a*(n)`.

### 2.2 The claim

**Theorem (matching minimax rate for CVaR-ERM over beta-mixing classes; two-hypothesis,
constant-confidence form).**

Let `eps in (0,1)`, `alpha in (0,1)`, `H` a class of `K` hypotheses (K finite) for the
upper bound and `H = {h_A, h_B}` for the lower bound. Put `rho(N) := M^{1/(1+eps)} N^{-eps/(1+eps)}`.

**(U) Upper bound.** Let `a >= 1`, `n = 2 N a`, `N >= alpha^{-(1+eps)}`. For every process in
`P(M,eps,betabar)`, every `delta in (0,1)`,
```
P( max_{h in H} | R^_alpha(h) - R_alpha(h) |  >  (C_eps / (alpha delta)) rho(N) )  <=  (n/a) betabar(a) + 3 K delta,
C_eps = 2 + 2/(1-eps),
```
hence `R_alpha(h^) - R_alpha(h*) <= 2 max_h |R^ - R|` on the same event. Taking `a = a*(n)`,
`K = 2`, `delta = 1/48`: with probability `>= 3/4`,
`R(h^) - R(h*) <= 96 C_eps rho(n / (2 a*(n))) / alpha`.

**(L) Lower bound.** Let `m := a_{4/5}(n) = min{a : 5 n betabar(a) <= 4a}`, `p0 := 1/(5n)`,
`p_th := 1-(1-th p0)^m` for `th in {1,2}`. Suppose `2 <= m <= 5n/8` and `p_2 <= alpha` (see 4.3 and Correction C1: the first draft required the far stronger `p_2 <= alpha^{1+1/eps}`).
There is a two-hypothesis problem and two laws `P_1, P_2 in P(M,eps,betabar)` such that for
**every** (possibly randomized) learner `h^` based on `Z_1..Z_n`,
```
max_{th in {1,2}}  P_th( R_alpha(h^) - R_alpha(h*_th)  >=  Delta )  >=  1/4,
Delta >= 0.1875 * alpha^{-1} M^{1/(1+eps)} ( m / (5 n) )^{eps/(1+eps)}  =  c * alpha^{-1} rho( 5n/m ).
```

**(M) Consequence (the "matching" statement).** Whenever `a_{1/8}(n) <= C_* a_{4/5}(n)` (true for
exponential and for polynomial `betabar`; false for pathological `betabar` with a cliff
between the two crossings), constant-confidence minimax excess risk is
`Theta( alpha^{-1} M^{1/(1+eps)} (a*(n)/n)^{eps/(1+eps)} )` -- the Yu-Berbee block length `a*`
is *necessary*, not just sufficient.

**Corollaries.**

* **(Exponential)** `betabar(k) = c0 e^{-c1 k}`: `a_{1/8}, a_{4/5} ~ (1/c1) ln n`, `N* ~ c1 n / ln n`. This
  **recovers the anchor's `n/log n` law and, unlike the anchor's proof, proves the lower
  bound** (for the two-hypothesis subclass).
* **(Polynomial)** `betabar(k) = c0 k^{-gamma}`, `gamma > 0`, `c0 in (0,1]`: `a_{1/8}, a_{4/5} ~ (c0 n)^{1/(1+gamma)}` (explicitly `a_c = ceil((c0 n / c)^{1/(1+gamma)})`),
  `N* ~ c0^{-1/(1+gamma)} n^{gamma/(1+gamma)}`, and the minimax rate is
  ```
  alpha^{-1} M^{1/(1+eps)} * ( c0^{1/(1+gamma)} n^{-gamma/(1+gamma)} )^{eps/(1+eps)}
     = alpha^{-1} M^{1/(1+eps)} c0^{eps/((1+gamma)(1+eps))} n^{- gamma eps / ((1+gamma)(1+eps))}.
  ```
  The loss is a **power of n**, not a log. As `gamma -> infinity` the exponent -> `eps/(1+eps)`
  (i.i.d.); as `gamma -> 0` the rate degenerates (no consistency). Non-summable mixing
  (`gamma <= 1`, "long-range dependence in the mixing-coefficient sense") is covered.
* **(m0-dependent)** `betabar(k) = 1{k < m0}`: rate `(m0/n)^{eps/(1+eps)}`, tight.
* **(Slowly mixing)** `betabar(k) = (log k)^{-r}`: `N* ~ (log n)^r`, consistent only logarithmically.

### 2.3 What the claim is NOT (scope, stated up front)

* It is a statement about the **worst case over a class defined by a beta-mixing certificate
  and a moment bound**. For any *fixed* process with a bounded cluster size (extremal index
  `theta > 0`), the actual loss is the constant factor `~1/theta`, not `n^{1/(1+gamma)}`
  (section 6.2). The polynomial loss is the price of *certifying from mixing alone*.
* It is **not** a statement about long memory in the covariance sense (fractional noise with
  Hurst `H > 1/2`): such processes are generally not beta-mixing, and I do not prove anything for
  them (section 7).
* Constant confidence only (probability 3/4 upper / 1/4 lower). The dependence on the confidence
  level `delta -> 0` is **open** (section 8).
* Upper bound proved for a **finite** class (union bound, `K/delta` cost); a VC/pseudo-dimension
  extension is what the anchor claims and I do **not** re-prove here `[GAP, flagged]`.

---

## 3. Proof of (U): the upper bound (self-contained; does not use the anchor's proof)

Notation. Fix one hypothesis; `X_t := ell(h, Z_t) >= 0`, stationary, `E X^{1+eps} <= M`.
`Fbar(s) := P(X > s) <= min(1, M s^{-(1+eps)})` (Markov). `G(t) := t + E(X-t)_+/alpha`,
`R = inf_t G(t)`, `G^(t) := t + P_n (X-t)_+/alpha`, `R^ = inf_t G^(t)`.
`rho := M^{1/(1+eps)} N^{-eps/(1+eps)}`, truncation level **`B := (M N)^{1/(1+eps)}`**,
so that `M B^{-eps} = rho`. Assume `n = 2 N a` and `N >= alpha^{-(1+eps)}` (`[ASSUMPTION-ADDED]`: `n`
divisible by `2a`; a remainder of `< 2a` points is dropped from the *analysis* and costs a
relative `O(a/n)`; the estimator still uses all data).

**Step 0 (location of minimisers).** For `alpha < 1` and `X >= 0`, `G` and `G^` are convex
piecewise linear, decreasing to the left of `0` (slope `1 - 1/alpha < 0`), so minimisers `t0` of
`G` and `t^` of `G^` lie in `[0, infty)`. Markov gives `P(X > (M/alpha)^{1/(1+eps)}) <= alpha`, so
a minimiser `t0` (a `(1-alpha)`-quantile) satisfies `t0 <= (M/alpha)^{1/(1+eps)}`, and
`R <= G(0) = E X / alpha <= M^{1/(1+eps)}/alpha`. Since `N >= alpha^{-(1+eps)}`,
`B >= M^{1/(1+eps)}/alpha >= max(t0, R)`.

**Step 1 (truncation deficit).** For `t <= B`: `(x-t)_+ = (min(x,B) - t)_+ + (x-B)_+`.
`E (X-B)_+ <= E[X 1{X>B}] <= M B^{-eps} = rho`.

**Step 2 (deviation functional).** Put `D := sup_{t in [0,B]} | (P_n - P)(min(X,B) - t)_+ |`. Then
* upper direction: `R^ <= G^(t0)`, so `R^ - R <= (1/alpha)[(P_n-P)(X-t0)_+] <= (D + P_n (X-B)_+)/alpha`
  (using Step 1 at `t0 <= B`);
* lower direction: if `t^ <= B`, `R^ = G^(t^) >= t^ + (1/alpha) P_n (min(X,B) - t^)_+ >= t^ + (1/alpha)[P(min(X,B) - t^)_+ - D]
  >= G(t^) - (D + rho)/alpha >= R - (D+rho)/alpha`; if `t^ > B` then `R^ >= t^ > B >= R`.

**Step 3 (blocking; Yu / Berbee).** Split `1..n` into `2N` consecutive blocks of length `a`; "odd"
blocks `O_1..O_N` and "even" blocks `E_1..E_N`. Within each parity, consecutive blocks are
separated by a gap of exactly `a`. By Berbee's coupling lemma (Berbee 1979; in this form Yu 1994,
Lemma 4.1) there exist blocks `O~_1..O~_N` that are **independent**, each with the law of
`(X_1..X_a)`, and `P(exists j: O_j != O~_j) <= (N-1) beta(a)`; likewise for even blocks. Hence
with probability `>= 1 - 2N beta(a) = 1 - (n/a) beta(a)` all odd and even blocks equal their
coupled copies. Write `P_n = (1/2)(P_odd + P_even)`; then `D <= (D_odd + D_even)/2`.

**Step 4 (the sup-of-integral trick; no log factor, no VC machinery).** For `x >= 0`, `t <= B`:
`(min(x,B) - t)_+ = int_t^B 1{x > s} ds`. Therefore, on the coupled independent blocks,
```
D~_odd = sup_t | int_t^B D_N(s) ds | <= int_0^B |D_N(s)| ds,
D_N(s) := (1/N) sum_j ( W_j(s) - Fbar(s) ),   W_j(s) := (1/a) sum_{i in O~_j} 1{X~_i > s} in [0,1].
```
The `W_j(s)` are i.i.d. across `j` with mean `Fbar(s)` (stationarity) and `Var W_j <= E W_j^2 <= E W_j = Fbar(s)`
(because `0 <= W_j <= 1`). So `E D_N(s)^2 <= Fbar(s)/N`, and by Jensen and Fubini
```
E D~_odd <= int_0^B sqrt( min(1, M s^{-(1+eps)}) / N ) ds
         <= N^{-1/2} [ s0 + M^{1/2} int_{s0}^B s^{-(1+eps)/2} ds ],   s0 := M^{1/(1+eps)}
         <= N^{-1/2} [ M^{1/(1+eps)} + (2/(1-eps)) M^{1/2} B^{(1-eps)/2} ]        (eps < 1)
         =  N^{-1/2} M^{1/(1+eps)} + (2/(1-eps)) M^{1/(1+eps)} N^{-eps/(1+eps)}
         <= (1 + 2/(1-eps)) rho  =: Psi.
```
(Exponent bookkeeping: `M^{1/2} B^{(1-eps)/2} = M^{1/(1+eps)} N^{(1-eps)/(2(1+eps))}`, and
`(1-eps)/(2(1+eps)) - 1/2 = -eps/(1+eps)`; the first term uses `eps/(1+eps) <= 1/2`.) The same holds for
the even blocks. `[This is the step where the heavy-tail exponent enters, and where the block length a
enters ONLY through N = n/(2a): the within-block averaging W_j is used only through 0 <= W_j <= 1, which
is exactly what a worst-case cluster saturates.]`

**Step 5 (Markov, constant confidence).** `P(D~_odd > Psi/delta) <= delta`, same for even, and
`P(P_n (X-B)_+ > rho/delta) <= delta` (mean `<= rho` by stationarity -- no coupling needed).
On the intersection with the coupling event (probability `>= 1 - (n/a)beta(a) - 3 delta`):
`D <= Psi/delta`, `P_n (X-B)_+ <= rho/delta`, hence by Step 2
```
| R^ - R | <= (Psi + rho) / (alpha delta) = C_eps rho / (alpha delta),      C_eps = 2 + 2/(1-eps).
```
**Step 6 (finite class, ERM).** Union bound over `K` hypotheses (each with `delta`): failure
probability `<= (n/a) beta(a) + 3K delta`. `R(h^) - R(h*) = [R(h^) - R^(h^)] + [R^(h^) - R^(h*)]
+ [R^(h*) - R(h*)] <= 2 max_h |R^ - R|`. With `a = a_{1/8}(n)` (so `(n/a) betabar(a) <= 1/8`),
`K = 2`, `delta = 1/48`: failure `<= 1/8 + 1/8 = 1/4`. `QED (U)`.

**What (U) does and does not prove.** It is a fixed/finite-class, constant-confidence statement with
an explicit constant; the `K/delta` (rather than `log(K/delta)`) price is the cost of using Markov
in Step 5. It does **not** prove the anchor's VC/pseudo-dimension version, nor a `log(1/delta)`
dependence. `[GAP, flagged in section 8.]`

---

## 4. Proof of (L): the lower bound (an explicit rare-event-cluster construction)

### 4.1 The mechanism in one paragraph

beta-mixing coefficients measure dependence *at the resolution of event probabilities*: an event of
probability `p` can be perfectly correlated over a stretch of length `m` without violating
`beta(k) <= betabar(k)` as long as `p <~ betabar(m)`. A heavy-tailed class (only a `(1+eps)`-moment
bound) *lives on such events*: the CVaR/mean is carried by atoms of probability `p ~ 1/N`. So a
worst-case member of the class fires its extremes in clusters of length `m ~ betabar^{-1}(p)`,
and the number of *independent* extreme-event opportunities in a sample of size `n` is
`n p / m`, not `n p`. This is exactly Yu-Berbee blocking's block length, now shown *necessary*.

### 4.2 The construction ("moving-window rare-event process")

Fix `m >= 2` and `p0 in (0, 1/(8m)]`. Let `(xi_s)_{s in Z}` be i.i.d. Bernoulli(`th p0`), `th in {1,2}`
(law `P_th`). Define
```
Z_t := 1{ xi_s = 1 for some s in {t-m+1, ..., t} }  in {0,1}.
```
Stationary; `p_th := P(Z_t=1) = 1-(1-th p0)^m`, and `m th p0 (1 - m th p0/2) <= p_th <= m th p0`.
It is **(m-1)-dependent**: `Z_t` depends on `xi_{t-m+1..t}`, so `beta(k)=0` for `k >= m`.

**Claim 4.2 (mixing coefficients).** For `1 <= k <= m-1`: `beta(k) <= 2 (m-k) th p0`.
*Proof.* Past `= (Z_s)_{s<=0} = f(xi_{<=0})`; Future `= (Z_s)_{s>=k} = g(xi_{>= k-m+1})`. The two share
exactly the index set `O = {k-m+1,...,0}`, `|O| = m-k`. Let `xi'_O` be an independent copy of `xi_O` and
`Future' := g(xi'_O, xi_{>0})`. Then `(Past, Future')` has law `P_Past (x) P_Future` (product), while on the
event `{xi_O = 0} cap {xi'_O = 0}` we have `Future' = Future`. Since beta is the total-variation
distance between the joint law and the product law, the coupling inequality gives
`beta(k) <= P(xi_O != 0) + P(xi'_O != 0) <= 2 (m-k) th p0`. `QED`

Hence `P_th in P(M, eps, betabar)` as soon as `2 (m-1) 2 p0 <= betabar(m-1)` (worst case `th=2`, `k` near 1,
`betabar` nonincreasing), i.e. `p0 <= betabar(m-1)/(4(m-1))`, **and** the moment bound holds (4.3).

### 4.3 The two-hypothesis problem and the moment bound

Data are `Z_t = (Y_t, U_t)` where `Y_t` is the moving-window process of 4.2 (I write `Y` for what 4.2 calls `Z`) and
`U_t` is an **auxiliary i.i.d. Uniform(0,1) coordinate independent of `Y`** `[ASSUMPTION-ADDED; needed only to
make h_A cheap in moment, see Correction C1]`. The pair process is stationary and its beta-mixing coefficients equal
those of `Y` (independent i.i.d. coordinate adds nothing to the past/future dependence), so 4.2 applies verbatim.
`H = {h_A, h_B}`: `ell(h_B, z) = b y`, `ell(h_A, z) = c 1{u <= alpha}`.

* **h_B.** Under `P_th`, if `p_th <= alpha` then VaR `= 0` and `R_alpha(h_B) = p_th b / alpha` (minimising
  `t + p_th (b-t)_+/alpha` over `t in [0,b]`: slope `1 - p_th/alpha >= 0`, so `t=0`).
* **h_A.** The loss equals `c` with probability exactly `alpha` (independent of `Y`, hence of `th`), so
  `t + E(X-t)_+/alpha = c` for every `t in [0,c]` and `R_alpha(h_A) = c` under both laws.

Set `b := (M/p_2)^{1/(1+eps)}` and `c := (p_1+p_2) b /(2 alpha)`. Moments: `E ell(h_B)^{1+eps} = p_th b^{1+eps} <= M`
for both `th`; `E ell(h_A)^{1+eps} = alpha c^{1+eps} <= alpha (p_2 b/alpha)^{1+eps} = alpha^{-eps} p_2^{eps} M <= M`
**iff `p_2 <= alpha`**, which is the same condition as the VaR-`0` formula for `h_B`.
Under `th=1` the best hypothesis is `h_B` and choosing `h_A` costs `Delta := (p_2 - p_1) b/(2 alpha)`; under `th=2`
the best is `h_A` and choosing `h_B` costs the same `Delta`. The auxiliary coordinate carries no information
about `th`, so section 4.4 is unchanged (it conditions on nothing: `U` has the same law under both hypotheses).

**Correction C1 (adversarial round 1, my own first draft).** The first draft used a constant loss for `h_A`
(`c^{1+eps} <= M` iff `p_2 <= alpha^{1+1/eps}`), which is a much stronger, purely artefactual restriction (for
`alpha=0.05`, `eps=1/2`, polynomial `gamma=1`, `c0=1` it would push the threshold sample size to
`n >~ 0.2 alpha^{-6} ~ 1e7`, versus `n >~ 0.2 alpha^{-2} ~ 80` under the corrected condition). The round-1 fresh optimiser (below) exposed it: it found the "formula" point
infeasible under the fresh script's own feasibility check while the rate scaling was right. The fix is the
auxiliary-coordinate `h_A` above. The rate, constants (`0.1875`) and proofs are otherwise unchanged.

### 4.4 Indistinguishability (Le Cam)

`(Z_1..Z_n)` is a measurable function of the `n+m-1` variables `xi_{2-m..n}`. By data processing,
`TV(P_1^{(n)}, P_2^{(n)}) <= sqrt( KL/2 )`, `KL <= (n+m-1) * KL(Bern(2 p0) || Bern(p0))` and
`KL(Bern(2a)||Bern(a)) <= chi^2 = a + a^2/(1-a) <= 1.15 a` for `a <= 1/8`. With `m <= n`,
`KL <= 2n * 1.15 p0`, and with **`p0 = 1/(5n)`** this is `<= 0.46`, so `TV <= sqrt(0.23) < 0.48`.
For any test `psi`: `P_1(psi=2) + P_2(psi=1) >= 1 - TV > 0.52`, hence
`max_th P_th(wrong) >= 0.26 >= 1/4`. `[Any learner is a test: it picks h_A or h_B. Randomised learners
are mixtures of tests.]`

### 4.5 Choice of `m` and the size of `Delta`

Mixing constraint (4.2) with `p0 = 1/(5n)`: need `5 n betabar(m-1) >= 4 (m-1)`. Take
**`m := a_{4/5}(n) = min{a : 5 n betabar(a) <= 4a}`**; by minimality the inequality is (strictly)
reversed at `a = m-1`, i.e. `5 n betabar(m-1) > 4(m-1)` `[requires m >= 2]`. The `1/(8m)` cap on `p0`
holds iff `m <= 5n/8`. Then `m p0 = m/(5n) <= 1/8`, so
`p_2 - p_1 = (1-p0)^m - (1-2p0)^m >= m p0 (1 - 2 m p0) >= 0.75 m p0` (mean-value theorem) and
`p_2 <= 2 m p0`. Therefore
```
Delta = (p_2-p_1) b/(2 alpha) >= (0.75 m p0 /(2 alpha)) (M/(2 m p0))^{1/(1+eps)}
      = 0.375 * 2^{-1/(1+eps)} * alpha^{-1} M^{1/(1+eps)} (m p0)^{eps/(1+eps)}
      >= 0.1875 * alpha^{-1} M^{1/(1+eps)} ( m/(5n) )^{eps/(1+eps)}.        QED (L)
```
(Using `2^{-1/(1+eps)} >= 1/2` for `eps in (0,1)`.)

### 4.6 Matching, and the named regimes

* `a_c(n)` is nondecreasing as `c` decreases, so `a_{1/8} >= a_{4/5}`. Both crossings are within a
  constant factor when `betabar` is regularly varying (polynomial) or exponential:
  polynomial `a_c = ceil((c0 n/c)^{1/(1+gamma)})`, ratio `(32/5)^{1/(1+gamma)}`; exponential,
  `a_c = (1/c1) ln(c0 n/(c a_c)) + O(1)`, ratio `-> 1`.
* Then (U) and (L) match up to absolute constants **and up to the `1/delta` and `C_eps` factors**:
  `rate = alpha^{-1} M^{1/(1+eps)} (a*/n)^{eps/(1+eps)}`. Section 2.2 states the corollaries.
* Sanity limits: `m0`-dependent class (`betabar = 1{k<m0}`): `a_{1/8} = a_{4/5} = m0` for `n` large, both
  bounds `(m0/n)^{eps/(1+eps)}` (`alpha^{-1} M^{1/(1+eps)}` times a constant). `m0 = 1`: recovers i.i.d.

---

(sections 5-9 below are written progressively)
