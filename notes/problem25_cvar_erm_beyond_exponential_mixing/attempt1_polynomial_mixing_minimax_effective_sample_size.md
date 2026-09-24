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
* **Mohri-Rostamizadeh / Kuznetsov-Mohri line (bounded losses, beta/phi-mixing, Rademacher
  and stability bounds via Yu-type blocking)**; for algebraic mixing their blocking argument
  gives an effective sample size `n^{r/(r+1)}`. This is a bounded-loss *upper* bound obtained by
  the same blocking device; the survey found no lower bound matching it, and for bounded losses
  it is known to be loose (Bernstein-type inequalities for strongly mixing sequences, e.g.
  Merlevede-Peligrad-Rio, give `n^{-1/2}` under summable mixing). What is new below is that for
  the *heavy-tailed moment-class* the same blocking exponent is **sharp**.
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
`p_th := 1-(1-th p0)^m` for `th in {1,2}`. Suppose `2 <= m <= 5n/8` and `p_2 <= alpha^{1+1/eps}`.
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

(sections 3-9 below are written progressively)
