# Problem 25, attempt 1 -- CVaR-ERM generalization beyond exponential mixing:
# a matching minimax effective-sample-size law N*(n) = n / a*(n) for beta-mixing classes,
# polynomial mixing gives a POLYNOMIAL (not logarithmic) loss

*Branch `attempts/problem25-cvar-erm-beyond-exponential-mixing`, cut from
`survey/area11-financial-ml-theory` (candidate 6, Robust-ML section 1). Written 2026-09-25.
Status line is at the top of section 0 and is updated as work lands; this file is committed
early and often (WIP commits) so a crash cannot lose it.*

**[REFEREE 2026-09-25] Verification status: self-verified in two rounds by the author, then independently
refereed once (2026-09-25). The referee found NO error in any stated theorem, rate or conclusion, and reported five
minor findings; all five are now stated in this note (see "Independent referee round" after section 0). Every
assumption I added is flagged with the tag `[ASSUMPTION-ADDED]`; every step I could not close is tagged `[GAP]`;
every edit made after the referee round is tagged `[REFEREE 2026-09-25]`.**

---

## 0. Status and verdict

**Status: complete first attempt. Self-verified in two adversarial rounds by me (one wrong-assumption correction found
and fixed), then independently refereed once (2026-09-25) with only minor findings, all now stated in this note.
Not stalled.** `[REFEREE 2026-09-25]` The referee found no error in any stated theorem, rate or conclusion; the five
minor findings (upper bound numerically vacuous, conditions of the matching, Berbee/Yu lemma number unverified, anchor
defect only partly confirmed, real-data section descriptive) are listed in the next section.

* **Gap:** real. No paper I could find treats CVaR (or any tail functional) generalization beyond exponential mixing;
  the anchor (arXiv:2602.18053) assumes exponential beta-mixing, and its dependent-data lower-bound *proof* (arXiv v1)
  does not establish a dependence-driven bound. `[REFEREE 2026-09-25]` (This defect is CONFIRMED for the lower bound;
  a defect in the anchor's upper-bound proof is only PLAUSIBLE, see section 1.3.)
* **Claim proved:** over stationary beta-mixing classes with a `(1+eps)` moment bound, the minimax effective sample size of
  CVaR-ERM is `N*(n) = n / a*(n)`, where `a*` is the block length at which `n betabar(a) ~ a` (upper bound by Yu-Berbee
  blocking with a log-free integral argument, matching lower bound by an explicit rare-event cluster construction).
  Exponential mixing: `n/ln n` (anchor's claim, now with a valid lower-bound proof). **Polynomial mixing `betabar = c0 k^-gamma`:
  `N* ~ n^{gamma/(1+gamma)}`, rate `n^{-gamma eps/((1+gamma)(1+eps))}` -- a power of `n`, not a log.**
* **Scope:** two-hypothesis lower bound / finite-class upper bound, constant confidence, `eps in (0,1)`; worst case over the
  class (a fixed process with bounded clusters loses only `~1/theta`). Long memory in the covariance sense, alpha-mixing
  upper bounds, VC classes, `delta -> 0` are open. `[REFEREE 2026-09-25]` The "matching" of (U) and (L) holds only in the
  joint regime `N >= alpha^{-(1+eps)}` and `p_2 <= alpha` (`m/n <~ alpha`), up to `C_eps`, the `1/delta` price and the
  3/4-versus-1/4 confidence; (L) is proved for `K = 2` hypotheses only. The upper bound (U) is **numerically vacuous** at
  realistic sample sizes (see the referee section): only its exponent, not its guarantee, is meaningful.
* **Numerics** (after the proofs): exact enumeration, exact-likelihood Bayes error (~0.42 vs floor 0.26), slopes matching the
  theory to 0.01 (three polynomial rates plus i.i.d.), a second admissible family, a multi-scale adversary, exponential-mixing
  log-loss, boundary `eps`.
* **Real data (XAUUSD/BTC hourly):** CVaR_5% sampling variance is inflated 4-40x with no plateau up to 2000-hour blocks, while
  the extremal-index cluster size is ~2 -- a caution for problem 20's sizing rule (dependence scale that matters for a
  tail *mean* is much longer than the exceedance-cluster scale). `[REFEREE 2026-09-25]` Descriptive only: the variance
  ratio cannot separate long memory from non-stationarity, and the reading for problem 20 is a heuristic, not a
  consequence of the mixing theorem (section 5.4).

---

## Independent referee round (2026-09-25)

**What the referee found, plainly.** An independent referee (a separate reviewer with fresh notation and fresh code,
not the author) re-derived (U), (L), (M), the polynomial and exponential corollaries and Claim 4.2 by hand and found
**no error in any stated theorem, rate or conclusion**: no wrong sign, no exponent slip, no failed step. Verdict:
*minor issues only*. Independent code (a fresh exact enumeration of the beta coefficients, a Poisson calculation of the
Bayes-error floor, a fresh stationary bootstrap on XAUUSD) agreed with the note. The five minor findings below are
statements about **how strongly the note may speak**, not corrections to any proof. **No theorem, proof, rate,
constant, code or numerical result was changed in response to them**; only wording, scope statements and caveats were
added, each tagged `[REFEREE 2026-09-25]`.

Verification status after this round: **self-verified in two rounds, then independently refereed once with only
minor findings, all now stated in the note.**

### R.1 The five minor findings and how the note now treats each

1. **(U) is numerically vacuous at realistic sample sizes.** With `delta = 1/48`, `K = 2` and `C_eps = 6` (at
   `eps = 0.5`), the guaranteed excess risk `96 C_eps rho(N) / alpha` exceeds the trivial scale
   `M^{1/(1+eps)} / alpha` (which already bounds the excess risk, since `R <= E X / alpha` by Step 0) until
   `N ~ 2e8`. For `gamma = 1`, `c0 = 1`, `a* = ceil((8n)^{1/2})`, the referee's ratio (guarantee over trivial scale) is
   221 at `n = 1e4`, 103 at `1e6`, 47.6 at `1e8`, 22.1 at `1e10`, 10.3 at `1e12`; the side condition
   `N >= alpha^{-1.5}` also fails at `n = 1e4` for `alpha = 0.05`. `[REFEREE 2026-09-25]` Extending the same
   formula (I recomputed it), the ratio is still 4.8 at `n = 1e14` and reaches 1 only near `n ~ 1e18`
   (the referee's summary wording "n around 1e14 or more" is true but understates this). **Consequence: only the
   exponent of (U), not its guarantee, is meaningful.** The note already called the constants "loose" (`U/Q75` of
   about 350-500 in 5.3); the correct reading is stronger: the stated bound is uninformative at every practical `n`.
   This says nothing against (U) as a theorem; it is a statement about its usefulness.
2. **The "matching Theta" in (M) hides conditions that the corollaries do not state jointly.** (U) needs
   `N >= alpha^{-(1+eps)}`, i.e. `a*/n <~ alpha^{1+eps}/2`. (L) needs `p_2 <= alpha`, i.e. (sufficient) `2m/(5n) <= alpha`,
   `m/n <~ alpha`. The two bounds match **only where both hold**, and only up to `C_eps` (which blows up as
   `eps -> 1`), the `1/delta = 48` price, and the 3/4-versus-1/4 constant confidence. The lower bound is proved only
   for `K = 2` hypotheses; the upper bound only for finite `K` with a `K/delta` price; so **no "minimax over all finite
   classes" statement follows.** The note stated each piece separately, but its summary table row read as an
   unconditional Theta. `[REFEREE 2026-09-25]` Now stated in 2.2 (M), 2.3, 4.6 and the section-9 table.
3. **Berbee's coupling lemma is a black box.** It is taken from Yu (1994, Ann. Probab., DOI 10.1214/aop/1176988849) as
   "Lemma 4.1". The referee confirmed Yu's byline and DOI and that Berbee wrote *Random Walks with Stationary Increments
   and Renewal Theory* (Crossref review records), but **the lemma number and exact text were NOT verified against the
   paper.** The coupling bound `(N-1) beta(a)` for `N` blocks separated by gaps of `a` is the standard form, so the
   mathematics is not in doubt; the residual risk is a citation pointer only. (The referee also checked the index
   convention: separation `a+1` gives `beta(a+1) <= betabar(a)` since `betabar` is nonincreasing, and
   `2N beta(a) = (n/a) beta(a)`.) `[REFEREE 2026-09-25]` Flagged at Step 3, in item 5 of section 8, and in 10.4.
4. **The anchor-defect claim is CONFIRMED for the lower bound, only PLAUSIBLE for the upper bound.**
   *Lower bound, confirmed:* in the arXiv v1 PDF (the only version the arXiv API lists, checked 2026-09-25) the proof
   partitions into blocks, applies Berbee coupling, and then says "any estimator based on the original data induces an
   estimator based on the blocks ... Henceforth, we assume we observe `N` i.i.d. samples". **That reduction goes the wrong
   way**: an estimator on blocks is a special case of an estimator on the data, so a lower bound for block-estimators does
   not bound full-data estimators. *Upper bound, plausible only:* the referee's text extraction of steps (60)-(64) is
   garbled; a rough re-balancing with a `B`-scaled envelope, `C B (D/N)^{eps/(1+eps)} + M B^{-eps}`, gives exponent
   `eps^2/(1+eps)^2` rather than the printed `eps/(1+eps)`, which is consistent with a gap but **not conclusive**, and it
   was not reproduced against the paper's Theorem 3.2 / Lemma G.9. Nothing in this note depends on the anchor's proof
   (U is re-proved independently). `[REFEREE 2026-09-25]` Section 1.3, section 8 item 7 and the section-9 table now carry the split status.
5. **The real-data section over-reads a descriptive variance-inflation ratio.** The referee reproduced the XAUUSD
   stationary-bootstrap variance-inflation factor with independent code (`n = 38,127`, weekend filler dropped, fresh seed,
   300 resamples): VIF 3.9 at `ell = 24`, 12.6 at 168, 20.5 at 500, versus the author's 3.9 / 12.3 / 24, consistent within
   Monte-Carlo noise. But the ratio **cannot separate long-range dependence from non-stationarity** (COVID 2020, volatility
   regimes), and it is biased downward once there are fewer than about 100 blocks. The "consequence for problem 20"
   (`CVaR^` uncertain by 5-11 percent, not 1-2 percent) is a **heuristic reading** of that ratio; it is **not implied by
   the mixing theorem**, which is a worst-case statement over a class. `[REFEREE 2026-09-25]` Reworded in 5.4 and 6.2.

### R.2 What the referee re-derived and found correct (independent of the author)

* (U) Steps 0-6 by hand: truncation level `B = (MN)^{1/(1+eps)}`, minimiser location, both directions of Step 2, the
  identity `(min(x,B)-t)_+ = int_t^B 1{x>s} ds`, Jensen and Fubini with `Var W <= Fbar`, all exponent bookkeeping, the
  constants `C_eps = 2 + 2/(1-eps)` and `Psi`, and the union bound giving failure probability `1/4` at `delta = 1/48`,
  `K = 2`, `(n/a) betabar(a) <= 1/8`.
* Claim 4.2 (`beta(k) <= 2(m-k) th p0`): the coupling proof is valid and also covers the pair process `(Y,U)`; the
  admissibility condition covers every `k < m` by monotonicity of `betabar`. Exact enumeration through a different code
  path (window TV over joint versus product patterns; `m = 3, 4`, `q in {0.1, 0.02, 0.005}`) never exceeded `2(m-k)q`; the
  ratio is 0.48-0.64 at `q = 0.1` and 0.966-0.979 at `q = 0.005` (sharpness of the constant 2 supported).
* (L): the Le Cam arithmetic (`chi^2` bound, `TV < 0.48`, error `>= 0.26`), the RU minimisations for `h_B` and `h_A`,
  both moment conditions, `p_2 - p_1 >= 0.75 m p0`, the final constant `0.1875`, and the auxiliary-uniform fix C1.
* Bayes-error floor: actual Bayes error about 0.43 (a Poisson hand model gives 0.4258; author's exact-likelihood 0.415-0.435),
  above the proof's 0.26, so the rare-event mechanism is real.
* Corollaries (polynomial, exponential, `m0`-dependent, alpha-mixing transfer of the lower bound) re-derived; consistent with
  the classical fact (Davydov, Bradley counterexamples) that two moments plus fast mixing do not give a CLT, and the i.i.d.
  limit recovers the known `n^{-eps/(1+eps)}` CVaR rate with `(1+eps)` moments.
* Literature gap: arXiv-API searches over CVaR, expected shortfall, spectral risk, beta-mixing, polynomial mixing,
  heavy-tailed, minimax, effective sample size and dependent data returned only the anchor (2602.18053) as a
  CVaR-under-dependence paper; no prior polynomial-mixing CVaR-ERM result and no dependence-driven lower bound found.

### R.3 Not independently checked (the referee's own list)

* The numerics in `check2`, `check3`, `check4` and `adv1`/`adv2` were **not re-run** by the referee, apart from the fresh
  exact beta enumeration and the real-data VIF rerun. In particular the log-log slopes and the 220-config multi-scale
  adversary were **not reproduced**.
* The referee **could not read Yu (1994) Lemma 4.1 or Berbee (1979) directly**. Mohri-Rostamizadeh (JMLR 2010),
  Kuznetsov-Mohri, Roy et al. 2109.02224, Shen et al. 2601.01371 and Bartkiewicz et al. 0906.2717 were **not re-read**.
* The **BTC half of the real-data check was not reproduced** (only XAUUSD).
* The literature search was **arXiv API only** (no Google Scholar, no journal databases): a journal-only prior result
  cannot be excluded.
* The anchor's Theorem 3.2 and Lemma G.9 were **not read**, so the claim that steps (60)-(64) cannot be reproduced rests on
  garbled text extraction.
* Other citations in section 10.4 were not re-checked beyond the anchor byline (arXiv API), Yu 1994 (Crossref) and the
  Berbee 1979 book (Crossref reviews).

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
2. **(A defect in the anchor, found while attacking the gap.)** `[REFEREE 2026-09-25]` Status split: the defect in the
   anchor's *lower-bound proof* is **CONFIRMED** by the independent referee (the reduction "assume we observe `N` i.i.d.
   samples" goes the wrong way: an estimator on blocks is a special case of an estimator on the data, so a bound for
   block-estimators does not bound full-data estimators). The defect claimed in the *upper-bound proof* (steps (60)-(64),
   last part of this item) is only **PLAUSIBLE**: it rests on arXiv v1 text extraction that was not reproduced against the
   paper's Theorem 3.2 / Lemma G.9 (a rough re-balancing is consistent with a gap but not conclusive). The anchor's
   *statements* are not claimed false. The anchor's *lower-bound proof*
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
  with **`eps in (0,1)`** (open interval; `eps = 1` is not covered, see section 7).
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

> `[REFEREE 2026-09-25]` **Read the "Theta" in (M) with these conditions attached.** The matching holds **only where
> both** (U)'s condition `N >= alpha^{-(1+eps)}` (i.e. `a*/n <~ alpha^{1+eps}/2`) **and** (L)'s condition `p_2 <= alpha`
> (`m/n <~ alpha`; sufficient: `2m/(5n) <= alpha`) hold, and then **only up to** `C_eps = 2 + 2/(1-eps)` (which blows up
> as `eps -> 1`), the `1/delta = 48` price, and the 3/4-versus-1/4 constant confidence. The lower bound (L) is proved for
> `K = 2` hypotheses; the upper bound (U) is proved for finite `K` with a `K/delta` price. Hence **no "minimax over all
> finite classes" statement follows**, and the "Theta" is a statement about the exponent (and the block length `a*`), not
> about constants. Separately, (U) is numerically vacuous at realistic `n` (see "Independent referee round", R.1 item 1).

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

`[REFEREE 2026-09-25]` Every "minimax rate" / "Theta" above is a rate **in the joint regime of (M)** (both side
conditions hold), **up to** `C_eps`, `1/delta` and the constant confidence, and is proved for `K = 2` (lower) / finite `K`
(upper). It is a statement about exponents and effective sample sizes, not a usable finite-`n` guarantee.

### 2.3 What the claim is NOT (scope, stated up front)

* It is a statement about the **worst case over a class defined by a beta-mixing certificate
  and a moment bound**. For any *fixed* process with a bounded cluster size (extremal index
  `theta > 0`), the actual loss is the constant factor `~1/theta`, not `n^{1/(1+gamma)}`
  (section 6.2). The polynomial loss is the price of *certifying from mixing alone*.
* It is **not** a statement about long memory in the covariance sense (fractional noise with
  Hurst `H > 1/2`): I did not establish (or find a verified citation for) whether such processes are
  beta-mixing at any rate, so nothing is claimed for them (section 7).
* Constant confidence only (probability 3/4 upper / 1/4 lower). The dependence on the confidence
  level `delta -> 0` is **open** (section 8).
* Upper bound proved for a **finite** class (union bound, `K/delta` cost); a VC/pseudo-dimension
  extension is what the anchor claims and I do **not** re-prove here `[GAP, flagged]`.
* `[REFEREE 2026-09-25]` The lower bound is proved for **`K = 2`** hypotheses only, and (U) for finite `K`, so no statement
  "minimax over all finite classes" follows; the (U)/(L) matching is in the joint regime of (M) only (see 2.2); and (U) is
  **numerically vacuous** at realistic sample sizes (the guaranteed excess risk exceeds the trivial scale
  `M^{1/(1+eps)}/alpha` until `N ~ 2e8`), so only the **exponent** of (U), not its guarantee, is meaningful.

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
`[REFEREE 2026-09-25]` **Berbee's coupling lemma is used as a black box.** The pointer "Yu 1994, Lemma 4.1" was NOT
verified against the paper (lemma number and exact text unchecked; Yu's byline and DOI 10.1214/aop/1176988849 were
verified by the referee via Crossref). The coupling bound `(N-1) beta(a)` for `N` blocks separated by gaps of `a` is the
standard form and the referee checked the index bookkeeping, so the mathematics is not in doubt; the residual risk is a
citation pointer only.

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

`[REFEREE 2026-09-25]` **(U) is numerically vacuous at realistic sample sizes.** The excess risk of any learner is
already bounded by the trivial scale `M^{1/(1+eps)}/alpha` (Step 0: `R <= E X/alpha`), and the guarantee
`96 C_eps rho(N)/alpha` (`delta = 1/48`, `K = 2`, `C_eps = 6` at `eps = 0.5`) exceeds that trivial scale until
`N ~ 2e8` (`N` solves `96 C_eps N^{-eps/(1+eps)} = 1`). For `gamma = 1`, `c0 = 1` (`a* = ceil((8n)^{1/2})`) the ratio of the
guarantee to the trivial scale is 221 at `n = 1e4`, 103 at `1e6`, 47.6 at `1e8`, 22.1 at `1e10`, 10.3 at `1e12` (referee's
table), 4.8 at `1e14`, reaching 1 near `n ~ 1e18` (my extension of the same formula). The side condition
`N >= alpha^{-(1+eps)}` also fails at `n = 1e4` for `alpha = 0.05`. **Only the exponent of (U), not its guarantee, is
meaningful.** This does not change the theorem; it limits what it may be used for.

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
  `[REFEREE 2026-09-25]` This matching is **only in the joint regime** where both `N >= alpha^{-(1+eps)}` (for (U)) and
  `p_2 <= alpha`, i.e. `m/n <~ alpha` (for (L)) hold; `C_eps` blows up as `eps -> 1`; (L) is `K = 2` and (U) is finite `K`
  with the `K/delta` price (see the note under (M) in 2.2).
* Sanity limits: `m0`-dependent class (`betabar = 1{k<m0}`): `a_{1/8} = a_{4/5} = m0` for `n` large, both
  bounds `(m0/n)^{eps/(1+eps)}` (`alpha^{-1} M^{1/(1+eps)}` times a constant). `m0 = 1`: recovers i.i.d.

---

## 5. Numerics (run only AFTER sections 2-4 were written and committed)

All code is in `research/problem25_cvar_erm_beyond_exponential_mixing/`, every number below is read from
`results/*.json`. One python process at a time, `OMP/MKL/OPENBLAS_NUM_THREADS=1`, BelowNormal priority, RAM
checked (>= 600 MB free) before each run; the largest job used well under 200 MB. Summary figure:
`p25_summary_2026-09-25.png`.

### 5.1 Exact (enumeration) checks of the construction -- `p25_check1_construction_exact.py`

* **1a (Claim 4.2).** Window-TV (a lower bound on the true beta) never exceeds the analytic bound
  `2(m-k)q` in 15 exact cells (m = 3,4; windows of 6; q from 0.02 to 0.2). Ratios 0.33-0.92. No violation.
  (Round 2/E below shows the ratio tends to **1** as `q -> 0`: the constant 2 is sharp.)
* **1b (section 4.4).** Exact `TV(P_1^(n), P_2^(n))` for n = 14, 16 (all `2^(n+m-1)` configurations): 0.23-0.33,
  each `<=` the Pinsker bound from the exact KL of `Z` `<=` the Pinsker bound from the KL of `xi`
  (chain verified in all four cells). The cluster-process TV lies **between** the i.i.d. TV at `n` samples
  (0.36-0.53) and at `n/m` samples (0.17-0.27), as the effective-sample-size story predicts.
* **1c (sections 4.3/4.5).** Direct numerical minimisation of the RU objective equals `p b/alpha` (six random
  cells). Over a grid of 360 cells (`gamma in {.5,1,2,3}`, `c0 in {1,.3}`, `n` from 1e3 to 1e12,
  `eps in {.2,.5,.9}`, `alpha in {.05,.1,.25}`; all satisfy the corrected assumptions): the mixing
  constraint at every `k`, both moment constraints, and `Delta >= 0.1875 alpha^-1 M^{1/(1+eps)} (m/(5n))^{eps/(1+eps)}`
  hold in every cell; minimum `Delta/bound = 1.47`.
* **1d (matching, claim (M)).** `a_{1/8}/a_{4/5}`: exponential `betabar` -> 1 (1.06 at `n = 1e15`), polynomial
  equals `(32/5)^{1/(1+gamma)}` exactly (2.53 for `gamma=1`, 1.86 for `gamma=2`, 4.4 for `gamma=.25`). Bounded, as needed.

### 5.2 Exact Bayes-optimal test against the Le Cam floor -- `p25_check2_bayes_error_schedule.py`

The proof bounds the two-point error through Pinsker (`TV < 0.48`, error `>= 0.26`). Here the **exact-likelihood-ratio
test** is run (forward filter on the hidden "age since last trigger" state; the filter is verified against full
enumeration, max abs difference `3.3e-17`) with Monte-Carlo error, along the proof's schedule `m = a_{4/5}(n)`,
`p0 = 1/(5n)`, for `gamma in {0.5, 1, 2}` and `n` up to `1e9`:

* cluster-process Bayes error **0.415-0.435 in all 14 cells** (about 20 MC standard errors above the 0.26 floor);
* i.i.d. process with the same marginals: 0.27 -> 0.0 as `n` grows. So the same marginal tail events are
  learnable from i.i.d. data and NOT learnable from the clustered process at the same `n`.
* **5.2b (n_eff = n/m).** Fixed `(p0, m)`: cluster-process Bayes error at `n` equals i.i.d. Bayes error at `n/m`
  within Monte-Carlo noise (e.g. `(0.002, 10)`: 0.334 vs 0.336, 0.235 vs 0.236, 0.114 vs 0.121, 0.020 vs 0.022;
  `(0.0005, 60)`: 0.409 vs 0.416, 0.359 vs 0.368, 0.292 vs 0.281, 0.150 vs 0.156), while i.i.d. at `n` is
  3.5x to more than 1000x smaller.

### 5.3 The minimax exponent, by simulation -- `p25_check4_minimax_exponent_simulation.py`, `p25_check3_*.py`

The worst case (over trigger probability `q` and cluster length `m <= m_max(q)`, `m_max` from the EXACT
constraint of Claim 4.2) of the 75%-quantile of the ERM estimation error `|R^ - R|` for the moment-saturating
two-point loss, `n = 1e3 ... 1e8`, `eps = 1/2`, `alpha = 0.1`, `M = 1`, `c0 = 1`:

| family | empirical log-log slope | predicted `-gamma eps/((1+gamma)(1+eps))` |
|---|---|---|
| i.i.d. (m = 1) | -0.333 | -0.333 |
| polynomial gamma = 2 | -0.221 | -0.222 |
| polynomial gamma = 1 | -0.166 | -0.167 |
| polynomial gamma = 0.5 | -0.101 | -0.111 (pre-asymptotic: cluster length is ~n^{2/3}) |

* **3a (upper-bound lemma, Step 4).** `E sup_t |...|` on i.i.d. moment-saturating Pareto samples
  (`eps in {.2,.5,.8}`, `N = 1e2..1e5`; the sup over `t` computed exactly, including interior maxima): ratio to `Psi` is
  0.016-0.039 (bound holds with > 25x slack) and the ratio to `rho` is flat in `N` (0.10-0.21), i.e. the exponent is right.
* **3b (sandwich).** In all 18 `(gamma, n)` cells, `Delta_lower <= grid-Q75 <= U_upper (delta = 1/48)`. The two ratios
  settle to constants as `n` grows: `Q75/Delta -> 9.9 (gamma=.5), 11.1 (gamma=1), 11.9 (gamma=2)`;
  `U/Q75 -> 503, 407, 343`. So the exponents match; the **constants are loose** (dominated by `1/delta = 48` and
  `C_eps`), which is a statement about the proof, not the rate. `[REFEREE 2026-09-25]` "Loose" understates it: the
  stated bound (U) is numerically **vacuous** at realistic `n` (its guarantee exceeds the trivial scale until
  `N ~ 2e8`, see section 3 and the referee section), so only the exponent is meaningful. The referee did **not** re-run
  these simulations (`check2`-`check4`, `adv1`/`adv2`); they remain self-verified only.

### 5.4 One real-data check tied to problem 20 -- `p25_real_data_check.py`

Data: hourly XAUUSD (from `D:\xauusd_system\bars_2020_2026.csv`, weekend filler bars dropped exactly as in problem 20's
applied bridge; n = 38,127 hourly returns) and hourly BTCUSDT spot (`data/crypto_whalealert`, n = 70,058). Empirical CVaR
at alpha = 5% of hourly losses, its bootstrap standard error under (i) the i.i.d. bootstrap and (ii) the Politis-Romano
stationary bootstrap with mean block length `ell` (600 resamples per setting; two independent runs differ by up to
~10% in VIF, so read the numbers to that precision).

| | CVaR_5% | SE_iid (relative) | VIF at ell = 24 / 72 / 168 / 500 / 1000 / 2000 | Ferro-Segers cluster size `1/theta` (q = .95/.975/.99) |
|---|---|---|---|---|
| XAUUSD | 0.00568 | 1.7% | 3.9 / 8.4 / 12.3 / 24 / 32 / 41 | 1.7 / 2.0 / 2.3 |
| BTCUSDT | 0.01623 | 1.3% | 3.7 / 5.5 / 9.7 / 17 / 24 / 27 | 2.2 / 2.3 / 2.6 |

Findings (descriptive; **not** a mixing estimate -- a mixing coefficient is not identifiable from one path):

1. The extremal-index cluster size is ~2, but the variance of the 5%-tail mean is inflated by a factor that keeps growing
   with the block length (no plateau up to `ell = 2000`; beyond ~500 the bootstrap has fewer than ~75 blocks, so SE is
   biased *down*, i.e. the true VIF is if anything larger). Data-implied `n_eff = n/VIF <= 1,600 (XAUUSD) / 4,200 (BTC)`
   at `ell = 500`, and `<= 920 / 2,600` at `ell = 2000`. The relative SE of `CVaR^` becomes ~8-11% (XAUUSD) and
   ~5-7% (BTC), versus 1.3-1.7% under the i.i.d. bootstrap.
2. The mixing certificate `betabar = k^-gamma, c0 = 1` would certify `N* = 35 (gamma=1) / 280 (gamma=2)` for XAUUSD and
   `47 / 420` for BTC. The real data sit in between the extremal-index picture (`n_eff ~ n/2`) and the certificate
   -- as they must, since the certificate is a worst case over a class.
3. **Consequence for problem 20.** Attempt 4's extremal-index thinning (cluster size ~2) targets the clustering of
   *threshold exceedances*, which is the right object for a Hill/Pareto tail fit. It says nothing about the much slower
   dependence (volatility regimes) that governs the sampling error of a 5%-tail *mean*, which is what the sizing rule's
   `CVaR_alpha(-X; P^)` term is. On this heuristic reading of the variance ratio, the `CVaR^` term in `kappa` is
   plausibly uncertain by 5-11%, not 1-2%, before the radius `r/alpha` is even added. Whether this is long memory or
   non-stationarity (COVID-2020, BTC regimes) cannot be
   separated on one path; both make an i.i.d.-calibrated interval over-confident. I did **not** recompute the full
   sizing rule with a dependent-data radius.

`[REFEREE 2026-09-25]` **Status of this whole subsection: descriptive only.** The independent referee reproduced the
XAUUSD stationary-bootstrap VIF (VIF 3.9 / 12.6 / 20.5 at `ell = 24 / 168 / 500` against the author's 3.9 / 12.3 / 24,
consistent within Monte-Carlo noise; `n = 38,127`, weekend filler dropped, fresh seed, 300 resamples) but did **not**
reproduce the BTC half. The VIF (i) cannot separate long-range dependence from non-stationarity, and (ii) is biased
downward once there are fewer than about 100 blocks. The "Consequence for problem 20" (finding 3: `CVaR^` uncertain by
5-11%) is a **heuristic reading of the variance ratio, not a consequence of the mixing theorem** (which is a worst-case
statement over a class and says nothing about the realised path), and it does not by itself change problem 20's sizing rule.

---

## 6. What the result means (and does not)

**6.1 Relative to the anchor.** Same Yu-Berbee blocking device, different bookkeeping: the block length is the
crossing point `a*(n)` of `n betabar(a)` and `a`, and the loss in effective sample size is `a*`, not always `log n`.
The two consequences that were not in the literature I found: (i) polynomial mixing gives `N* ~ n^{gamma/(1+gamma)}`,
and (ii) **this is sharp**, including the exponential case where the anchor's lower-bound *statement* is right but
its proof does not establish it.

**6.2 Worst case vs fixed process (the honest limitation).** The clustered worst case has cluster length
`m ~ betabar^{-1}(1/N)`, i.e. it grows with `n`. A *fixed* process (fixed GARCH, fixed extremal index) has clusters of
bounded size, and its cost is a constant factor `~1/theta` (Bartkiewicz et al. for stable limits; problem 20 attempt 4
for the DRO radius). The polynomial loss is thus **the price of certifying from a mixing rate alone**, not a claim that
real return series lose a power of `n`. The theorem also explains *why* an extremal-index correction cannot be derived
from mixing: it needs a cluster-size hypothesis that no beta-mixing rate implies. Section 5.4 adds the complementary
empirical caution: the cluster size at the threshold scale (~2) understates the dependence that governs a 5%-tail mean.
`[REFEREE 2026-09-25]` That caution is a **descriptive, heuristic** reading of a bootstrap variance ratio (it cannot
separate long memory from non-stationarity), not something the mixing theorem implies.

**6.3 m0-dependent and "structured" classes.** For `betabar = 1{k < m0}` the rate is `(m0/n)^{eps/(1+eps)}`, tight:
if a domain argument bounds cluster length by `m0`, blocking with `a = m0` is optimal. What is needed for problem 20 is
a *scale-appropriate* `m0` (regime persistence), not the exceedance-cluster size.

---

## 7. What is not covered

* **Long memory in the covariance sense** (fractional noise, ARFIMA `d > 0`, long-memory stochastic volatility):
  I did not establish, and did not find a verified citation for, whether such processes are beta-mixing at any rate.
  Nothing here is claimed for them. (Non-summable *mixing coefficients*, `gamma <= 1`, ARE covered.)
* **alpha-mixing / rho-mixing / phi-mixing.** The lower-bound processes have `alpha(k) <= beta(k)/2` (Bradley 2005:
  `2 alpha <= beta`), so the lower bound transfers verbatim to alpha-mixing classes with `alphabar = betabar/2`.
  The *upper* bound uses Berbee's beta-coupling and does not transfer; for alpha-mixing, Bradley-type couplings
  lose more. Open. Conjecture (unproven): under phi-mixing the cluster construction is inadmissible
  (`phi(k) ~ 1` for `k < m`) and no polynomial loss arises.
* **Hypothesis classes beyond finite `K`** (VC/pseudo-dimension, the anchor's `d log n`), **`delta -> 0`** (`log(1/delta)`
  dependence), **`eps = 1`** (`C_eps` blows up; probably a log factor), **unknown `betabar`** (adaptivity), and the
  **"decision-level stability"** half of candidate 6: none attempted here.

## 8. Open items and flagged gaps (for the referee)

1. `[GAP]` (U) is proved for finite classes with `K/delta` price (Markov). A `log(K/delta)` / VC extension is
   plausible (Step 4's integral trick is class-free; a symmetrisation over blocks should carry the VC term) but I did not do it.
2. `[GAP]` Confidence-level dependence. For failure probability `delta`, blocking needs `(n/a) betabar(a) <= delta`
   (polynomial: `a ~ (n/delta)^{1/(1+gamma)}`, a `delta^{-1/(1+gamma)}` price) whereas the Le Cam route gives only
   `log(1/delta)`. Whether the gap is real is open.
3. `[GAP]` The `n` divisible by `2a` and `N >= alpha^{-(1+eps)}` conditions (`[ASSUMPTION-ADDED]`) are analysis
   conveniences; the remainder term was not carried through explicitly.
4. `[ASSUMPTION-ADDED]` Auxiliary uniform coordinate `U` in the lower-bound data (section 4.3). Removing it needs a
   different `h_A`; the price is only the stronger condition `p_2 <= alpha^{1+1/eps}`.
5. `[ASSUMPTION-ADDED]` Berbee's coupling lemma is used as a black box in the form standard in Yu (1994); I did not
   re-read the exact lemma number (`[UNVERIFIED: lemma number; Berbee 1979 book byline not independently checked]`).
   `[REFEREE 2026-09-25]` The referee confirmed Yu's byline and DOI and the existence/byline of Berbee's 1979 book (Crossref
   review records), but **could not read Yu (1994) Lemma 4.1 or Berbee (1979)**: the lemma number and exact text remain
   **unverified against the paper**. The coupling bound is the standard form (mathematics not in doubt); citation pointer only.
6. `[LIMITATION]` Literature coverage: arXiv API, Crossref, a web search. A journal-only prior result on
   polynomial-mixing tail-functional lower bounds could exist. `[REFEREE 2026-09-25]` The referee's own search was
   **arXiv API only** (no Google Scholar, no journal databases), so a journal-only prior result cannot be excluded there either.
7. The anchor's defects (section 1.3) are statements about arXiv v1 as I read it (text and page images).
   `[REFEREE 2026-09-25]` Status split: **CONFIRMED** for the lower-bound proof (the block reduction goes the wrong way);
   only **PLAUSIBLE** for the upper-bound proof (steps (60)-(64); not conclusive, not reproduced against the paper's
   Theorem 3.2 / Lemma G.9).
8. `[REFEREE 2026-09-25]` **Not independently checked** by the referee: the numerics of `check2`, `check3`, `check4`,
   `adv1`/`adv2` (log-log slopes, 220-config multi-scale adversary) were not re-run; the BTC half of the real-data check was
   not reproduced; Mohri-Rostamizadeh, Kuznetsov-Mohri, Roy et al., Shen et al. and Bartkiewicz et al. were not re-read. Full
   list in "Independent referee round", R.3.

---

## 9. Verdict and proved / conjectured / tested / open table

**Verdict: a real, precise, partly-novel result -- not a stall.** The gap is real and open in the literature I could
search. Attacking it produced (a) a self-contained upper bound with no VC machinery and no log factor, (b) an explicit
matching lower-bound construction, which together determine the constant-confidence minimax rate of CVaR-ERM over
beta-mixing classes as a function of the mixing rate, (c) the polynomial law `N* ~ n^{gamma/(1+gamma)}`, (d) a valid
proof of the anchor's exponential-mixing `n/log n` lower-bound *statement* (two-hypothesis) whose original proof does
not establish it, and (e) a real-data observation about the scale of dependence that matters for problem 20's sizing rule.
Novelty is moderate: the upper-bound device is classical; the sharpness/lower bound and its crossing-length
formulation, and the diagnosis of the anchor's proof, are what I did not find elsewhere.
`[REFEREE 2026-09-25]` **Verification status: self-verified in two rounds, then independently refereed once with only
minor findings, all now stated in this note.** The referee found no error in any stated theorem, rate or conclusion.
Qualifiers the verdict must carry: (a) (U) is numerically vacuous at realistic `n`, so only its exponent is meaningful;
(b) the matching (M) holds only in the joint regime of 2.2, up to `C_eps`, `1/delta` and the constant confidence, with
(L) proved for `K = 2` and (U) for finite `K`; (c) Berbee's lemma is a black box from Yu (1994) with the lemma number
unverified; (d) the anchor's lower-bound proof defect is confirmed, its upper-bound proof defect only plausible; (e) the
real-data part (item (e) above) is descriptive and its problem-20 reading is heuristic.

| Claim | Status |
|---|---|
| (U) `\|R^-R\| <= C_eps rho(N)/(alpha delta)` w.p. `1 - (n/a)betabar(a) - 3K delta`, finite class, `eps<1`, `N>=alpha^{-(1+eps)}` | **Proved** (section 3), numerics consistent (5.3). `[REFEREE 2026-09-25]` Re-derived by the referee, no error; **numerically vacuous at realistic `n`** (guarantee exceeds the trivial scale until `N ~ 2e8`), only the exponent is meaningful; Berbee/Yu Lemma 4.1 pointer unverified (black box) |
| (L) two-hypothesis lower bound `Delta >= 0.1875 alpha^{-1} M^{1/(1+eps)} (m/5n)^{eps/(1+eps)}`, prob `>=1/4`, any learner | **Proved** (section 4); exact enumerations + exact-LR Bayes error (5.1, 5.2). `[REFEREE 2026-09-25]` Re-derived by the referee, no error; proved for `K = 2` hypotheses only, and needs `p_2 <= alpha` (`m/n <~ alpha`) |
| (M) matching up to constants when `a_{1/8} <= C a_{4/5}` | **Proved** for exponential and polynomial `betabar` (1d). `[REFEREE 2026-09-25]` **Conditional, not an unconditional Theta:** holds only where both `N >= alpha^{-(1+eps)}` and `p_2 <= alpha` (`m/n <~ alpha`) hold, up to `C_eps` (blows up as `eps -> 1`), the `1/delta = 48` price and the 3/4-versus-1/4 constant confidence; (L) is `K = 2` and (U) is finite `K`, so no "minimax over all finite classes" statement |
| Polynomial: `N* ~ c0^{-1/(1+gamma)} n^{gamma/(1+gamma)}`, rate `n^{-gamma eps/((1+gamma)(1+eps))}` | **Proved** (corollary) + slopes reproduced (5.3). `[REFEREE 2026-09-25]` Re-derived by the referee; same joint-regime and constants caveats as (M); the simulated slopes were not re-run by the referee |
| Exponential: `N* ~ n/ln n` recovered, lower bound valid | **Proved** (two-hypothesis); anchor's own lower-bound proof **not valid as written** (`[REFEREE 2026-09-25]` **CONFIRMED** by the referee: the block reduction goes the wrong way) |
| Anchor's upper-bound proof (steps (60)-(64)) is defective | `[REFEREE 2026-09-25]` **Only PLAUSIBLE**, not confirmed: arXiv v1 text extraction, not reproduced against Theorem 3.2 / Lemma G.9; nothing here depends on it (U is re-proved) |
| Berbee's coupling lemma as cited (Yu 1994, Lemma 4.1) | `[REFEREE 2026-09-25]` **Black box, lemma number and exact text NOT verified** (byline and DOI verified); standard form, mathematics not in doubt |
| Constant 2 in `beta(k) <= 2(m-k)q` sharp | **Tested** (ratio -> 1) |
| alpha-mixing lower bound transfer | **Proved** (one line, uses `2 alpha <= beta`) |
| alpha-mixing *upper* bound; VC classes; `delta -> 0`; `eps = 1`; unknown `betabar`; decision stability | **Open** (section 8) |
| phi-mixing avoids the polynomial loss | **Conjectured**, unproved |
| Long-memory (covariance) processes | **Not addressed** |
| Real returns lose a power of `n` | **Not claimed; contradicted in spirit** -- worst case only (6.2) |
| Real 5%-tail-mean variance is inflated 4-40x, growing with block length, while extremal-index cluster size is ~2 | **Tested, descriptive** (5.4); long memory vs non-stationarity not separable. `[REFEREE 2026-09-25]` XAUUSD VIF reproduced by the referee (BTC not); the "CVaR-hat uncertain by 5-11% for problem 20" reading is a **heuristic, not implied by the mixing theorem** |
| Multi-scale mixtures beat single-scale worst case by only a constant (~1.3x in a 220-config random search) | **Tested**, not exhaustive |

---

## 10. Verification log, corrections, citations

### 10.1 Round 1 (adversarial; fresh notation, code, seeds) -- `p25_adv1_fresh_rederivation.py`

Attacks: (A) every exponent identity re-derived symbolically (sympy) and numerically at 20 random exact-rational
parameter draws: residual exactly 0; (B) a **second lower-bound route** (Hellinger instead of KL+Pinsker) gives
`TV <~ 0.19` (Bayes-error floor 0.40-0.41) and is consistent with the exact-LR Bayes error 0.415-0.435 (valid, sharper than the
proof's 0.26); (C) a **fresh optimiser** over `(m, p0)` with the exact mixing constraint at every `k` and the Hellinger
constraint: after Correction C1 it returns `Delta_opt/Delta_formula in [1.5, 1.97]` in all 12 cells (bounded ratio: the
closed form has the right scaling); (D) a **different admissible family** (two-state Markov cluster process, exact
`beta(k) = 2 pi0 pi1 lambda^k`): worst-case slopes -0.168 (gamma=1) and -0.223 (gamma=2), i.e. NOT shallower than
predicted, and its worst case sits at 0.87-0.95 of the moving-window family; (E) the constant 2 in the mixing bound is
sharp (ratio 0.979 at `q = .005`, 0.996 at `q = .001`).

### 10.2 Round 2 (hostile stress) -- `p25_adv2_stress.py`

(F) Exponential mixing: `Q75 / n^{-1/3}` grows like `(ln n)^{0.37}` (predicted 0.333; i.i.d. control 0.0):
the log loss is real and not larger. (G) Multi-scale two-component adversary (220 random configs, budget-split beta):
best 2.40 vs single-scale 1.85 at `n = 1e5, gamma = 1`, factor 1.3. (H) Boundary `eps`: slopes -0.0442 (eps = 0.1,
predicted -0.0455) and -0.2362 (eps = 0.9, predicted -0.2368).

### 10.3 Corrections (labelled, none silent)

* **C1 (own first draft, found by round 1).** `h_A` was a constant loss, forcing `p_2 <= alpha^{1+1/eps}`; replaced by
  `h_A = c 1{U <= alpha}` with an auxiliary independent uniform coordinate, requiring only `p_2 <= alpha` (section 4.3);
  `check1` and the theorem statement were updated and re-run (360 cells all valid after the fix; before it, 146 of 360
  cells had been skipped as violating the assumption).
* **C2 (own suspicion retracted).** Early on I suspected the anchor's exponential-mixing lower bound *statement* (`n/log n`
  for fixed `c0, c1`) was false, reasoning that fixed constants only permit `O(1)` clusters. That reasoning ignored that
  beta only sees events at probability level `p ~ 1/N`; clusters of length `(1/c1) ln(1/p)` are admissible. The statement is
  true; only its proof is defective (section 1.3). Retracted before any write-up.
* **C3 (own recall error).** I first wrote from memory that Mohri-Rostamizadeh's algebraic-mixing bound has effective sample
  size `n^{r/(r+1)}`; reading the JMLR paper (Theorem 12) showed their block size scales as `eps^{-1/(r+1)}` in a stability
  bound; section 1.2 was rewritten accordingly.
* **C4 (own code error, caught before the reported run).** The first version of the exact `sup_t` in `check3` evaluated only
  knots; `emp - pop` is concave between knots (empirical piece linear, population piece convex), so interior maxima were
  added.
* **C5 (numeric discipline).** The real-data bootstrap was first run with `ell <= 500` (VIF appeared to be still rising) and
  extended to 2000 rather than interpreted; two runs differ by up to ~10% in VIF (Monte-Carlo noise), stated in 5.4.
* **C6 (draft hygiene).** Section 2's first crossing-length definitions (`m*(n) - 1`) were confusing; replaced by the
  single family `a_c(n)`.

### 10.4 Citation log (bylines checked live, not from memory)

arXiv API: Mulumudi-Manupriya-Aminian-Raj 2602.18053; Roy-Balasubramanian-Erdogdu 2109.02224; Shen-Zhang-Zhou 2601.01371;
Bartkiewicz-Jakubowski-Mikosch-Wintenberger 0906.2717; Holland-Haress 2006.02001 (title "Learning with CVaR-based feedback
under potentially heavy tails"; the anchor cites it as 2021/2022 -- the arXiv v1 is June 2020). Crossref: Yu, Ann. Probab. 1994
(10.1214/aop/1176988849); Bradley, Probab. Surveys 2005 (10.1214/154957805100000104); Merlevede-Peligrad-Rio, PTRF 2010
(10.1007/s00440-010-0304-9); Kolla-Prashanth-Bhat-Jagannathan, Oper. Res. Lett. 2019 (10.1016/j.orl.2018.11.005);
Rockafellar-Uryasev, J. Risk 2000 (10.21314/jor.2000.038); Ferro-Segers, JRSS-B 2003 (10.1111/1467-9868.00401);
Politis-Romano, JASA 1994 (10.1080/01621459.1994.10476870); Kuznetsov-Mohri, Mach. Learn. 2016 (10.1007/s10994-016-5588-2).
Read directly from the JMLR PDF: Mohri-Rostamizadeh, JMLR 11 (2010) 789-814. **Not independently verified:** Berbee (1979)
(cited only as the coupling lemma's origin; used via Yu 1994).
`[REFEREE 2026-09-25]` The referee confirmed the anchor's byline (arXiv API; only v1 exists), Yu 1994 (Crossref) and the
existence/byline of Berbee's 1979 book (Crossref review records). **Still unverified against the paper:** Yu (1994)
Lemma 4.1 (lemma number and exact statement). The other citations above were not re-checked by the referee.

### 10.5 Housekeeping

Worktree `D:/mdr-p25`, branch `attempts/problem25-cvar-erm-beyond-exponential-mixing`; not merged, no PR, no live capital, no
cloud. `ROADMAP.md` / `SYNTHESIS.md` were **not** updated (shared files; left for the coordinator). Worktree left in place.
`[REFEREE 2026-09-25]` After the referee-round documentation commit the worktree `D:/mdr-p25` was removed (the branch is
retained); still not merged, no PR, `ROADMAP.md` / `SYNTHESIS.md` still untouched.

### 10.6 Round 3: independent referee (2026-09-25)

`[REFEREE 2026-09-25]` One independent referee round (fresh notation, fresh code, fresh seeds; the referee did not modify
the branch). Result: **no error found in any stated theorem, rate or conclusion; five minor findings**, all stated in the
section "Independent referee round" after section 0 (with the referee's re-derived items in R.2 and its not-checked list in
R.3). This round changed **only documentation**: no theorem, proof, rate, constant, code file or numerical result was edited;
the additions are tagged `[REFEREE 2026-09-25]` throughout. Verification status: **self-verified in two rounds, then
independently refereed once with only minor findings, all now stated in the note.**
