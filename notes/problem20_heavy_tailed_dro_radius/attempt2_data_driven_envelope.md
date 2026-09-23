# Problem 20, attempt 2 — a genuinely data-driven envelope via sample-splitting: a real,
# narrow, honestly-bounded positive result, plus a direct confirmation that Theorem B's
# impossibility still bites exactly where it must

*Continuation of `attempts/problem20-heavy-tailed-dro-radius` (same branch as attempt 1).
Attacks the gap attempt 1's Theorem C left open: its deterministic tail envelope
`(α0,c0,T)` had to be fixed *before* seeing the calibration sample — unrealistic, since
nobody hands you a known tail index in advance. Per standing full-autonomous-drive
authorization on this thread, continued without a check-in after attempt 1's own
adversarial-verification round closed clean.*

**Status: a genuine, three-part result again, in the same spirit as attempt 1.** (1) A real,
finite-sample-certified construction (Theorem D) that replaces attempt 1's known envelope with
one estimated via sample-splitting — genuinely data-driven, at the cost of a strict, explicitly
stated restriction (exact Pareto beyond an estimated threshold) that Theorem B (attempt 1)
guarantees is unavoidable in some form. (2) An extensive, honest stress test (Student-t across
`ν∈[1.05,4]`, and a wide `k`/threshold grid) that found the construction never silently
undercovers in that realistic range — instead it **fails safe**, becoming vacuous (infinite
radius, i.e. honestly refusing to certify anything) as the exact-Pareto hypothesis is pushed
further from true. (3) A direct, concrete instantiation of attempt 1's own Theorem B
contamination recipe **on this specific construction**, confirming it genuinely and severely
fails (coverage collapses from 100% to ~1%) once the deviation from its hypothesis is hidden
adversarially rather than naturally — closing the loop between the two attempts. **Two real
implementation bugs were found and fixed during this attempt's own self-testing before any
number below was trusted** — reported in §4.4, not smoothed over.

Code: `research/problem20_heavy_tailed_dro_radius/p20_attempt2_data_driven_envelope.py`.
Every number below is emitted into `results/p20_attempt2_data_driven_envelope.json`; none is
hand-transcribed. Total run time: under 2 minutes (self-checks + all 5 experiments).

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Can Theorem C's known-envelope requirement be replaced by an estimated one via sample-splitting? | **Yes, for a real but strictly narrower sub-class than "regularly varying."** Theorem D below: split the K calibration scores into `K1` (Hill-based tail-index estimation) + `K2` (DKW/Clopper-Pearson certification), never letting the two touch. Proven correct (union-bound combination of three independently-valid, exact finite-sample guarantees) under the hypothesis that the true law is **exactly Pareto beyond a threshold** (the classical Peaks-Over-Threshold/GPD idealization) — not merely asymptotically regularly varying. |
| Does this contradict Theorem B? | **No — it restricts to a strict sub-class, exactly as Theorem B's own scope note (attempt 1, §4) said any escape must.** Theorem B rules out a uniform guarantee over *all* unbounded-support laws, even with a known shape but unconstrained scale. Theorem D's exact-Pareto-beyond-threshold class is a genuine restriction (excludes Student-t, GPD-with-second-order-correction, and every other "merely asymptotically Pareto" law) — not a way around the impossibility, a way to live inside the one hole Theorem B's proof leaves. |
| Is the finite-sample tail-index bound built correctly, avoiding the classical Hill-estimator bias trap under second-order corrections? | **Yes, by sidestepping the trap rather than solving it.** The asymptotic Hill CLT (which needs a second-order regular-variation rate to control bias — the trap named in this round's own brief) is **not used at all**. Instead, an *exact*, finite-sample, non-asymptotic pivotal fact is used: under the exact-Pareto-beyond-threshold hypothesis, `k·α/α̂_Hill ~ Gamma(k,1)` **exactly**, for every finite `k` — no asymptotics, no bias term, no second-order parameter to know or misjudge. The price is that this exactness itself requires the (stronger, stated) exact-Pareto hypothesis — verified against 8000 Monte Carlo replications and a KS-consistent match to `Gamma(k,1)` (§4.1). |
| Does this hold up under realistic (not adversarial) model misspecification — the coordinator's specific ask? | **A genuinely nuanced, informative finding, not a clean yes/no.** Stress-tested against two-sided Student-t at `ν` from 4.0 down to 1.05 (i.e. from mild to severe violation of "exactly Pareto"), and against a `k`/threshold grid from `k=30` (deep in the tail) to `k=1900` (deep in the body, out of 2000 split-1 points): **coverage among non-vacuous (finite-radius) replications stayed at 100% in every single configuration tested** — but the *vacuity* fraction (honest refusal to certify anything, because the Hill lower bound `α_L` fell at or below 1) climbed from 0% (`ν≥2.0`) to **91.9%** (`ν=1.05`). The construction degrades by giving up, not by silently lying. |
| Does that mean it's actually safe more broadly than Theorem B suggests? | **No — directly checked and refuted.** A concrete instantiation of attempt 1's own Theorem B contamination construction, applied to this exact `(radius, threshold)` pair (Pareto(2.5) baseline + a hidden, tiny-probability bump at location `M`, `ε=β/(4(K1+K2))` per Theorem B's own prescription): coverage is **100% at `M=100,10⁴`**, then **collapses to 1.1% at `M=10⁶`** and stays catastrophically low (1–2.5%) through `M=10¹²` — a severe, genuine, silent-undercovering failure, exactly as Theorem B guarantees must eventually occur. Realistic heavy tails (Student-t) don't trigger this; a properly adversarial one does. |
| Is the statistical cost of sample-splitting prohibitive? | **No — modest.** At matched `K2` and threshold `T`, this data-driven construction's radius is only **1.35×** attempt 1's *oracle* (known-envelope) radius using the identical `K2` points. The dominant cost is the `K1` points spent on estimation not appearing in the final certified empirical measure at all, not extra conservativeness in the formula itself. |

---

## 1. Setup: what sample-splitting can and cannot buy back from Theorem B

Attempt 1's Theorem B (proved via a two-point/total-variation contamination argument) shows: no
measurable, data-driven radius can certify a tail-sensitive functional's coverage uniformly over
the class of **all** unbounded-support laws — not even given a *known* tail shape `α0`, if the
*scale* is left free (the contaminating law can always hide an arbitrarily-scaled bump beyond
whatever the sample happens to reveal). The only way past this, stated explicitly in attempt 1's
own §5 framing, is to restrict to a genuinely narrower sub-class where the scale (or whatever
would otherwise be hidden) is *itself* estimable from the same data with a valid finite-sample
guarantee — which requires the class to be structured enough that "no information beyond the
observed range" cannot happen.

**The natural such structure**: assume the tail is not just *asymptotically* Pareto-like
(regularly varying) but **exactly** Pareto beyond some (a priori unknown, to be estimated)
threshold — i.e. the classical Peaks-Over-Threshold / Generalized Pareto idealization, the same
working assumption this project's own closed FX distribution-free tail-risk bridge
(`fx_tail_free_bridge_notes.md`, cited in attempt 1 §2) already used in practice, just without a
finite-sample certificate. Under this assumption, and *only* under it, the entire post-threshold
tail is governed by a single unknown parameter `α`, estimable from the data above the threshold
with an **exact** (not asymptotic) pivotal distribution — the load-bearing fact that makes
sample-splitting work here (§2).

**Sample-splitting protocol.** Split `K = K1+K2` i.i.d. calibration scores into two disjoint,
independent parts:
- **Split 1 (`K1` points)**: used *only* to fit the Hill estimator and get a threshold `T` and a
  valid lower confidence bound `α_L` on the tail index.
- **Split 2 (`K2` points)**: used *only* for Clopper-Pearson exceedance-rate bounds and the
  Massart/DKW bulk bound — and its own empirical measure is what gets certified in the end.

The two splits never touch the same data, so `α_L`'s own estimation randomness and split 2's
certification randomness are **independent**, letting their failure probabilities combine by a
clean union bound rather than requiring any delicate joint analysis.

---

## 2. The two exact finite-sample building blocks

### 2.1 Hill estimator: an *exact*, non-asymptotic pivotal fact (not the asymptotic CLT)

**The trap, named precisely.** The standard asymptotic theory of the Hill estimator (de
Haan–Ferreira, *Extreme Value Theory: An Introduction*; Beirlant et al., *Statistics of
Extremes*) gives `√k(α̂_Hill^{-1}-α^{-1}) → N(\text{bias},α^{-2})` as `k,K1→�∞`, `k/K1→0`, where
the bias term depends on an unknown *second-order* regular-variation rate and vanishes only
under an additional, generally unverifiable rate condition on how fast `k` grows. Using this
CLT's normal quantiles as if bias were zero, at any *fixed, finite* `k`, is a well-documented,
classical pitfall (it is silently assuming the very second-order structure that determines
whether the CLT's own claimed variance is even the right one to use) — precisely the trap this
round's brief named.

**The fix used here: sidestep it, don't solve it.** Under the *exact*-Pareto-beyond-threshold
hypothesis (not just asymptotic regular variation), a genuinely **non-asymptotic, exact**
pivotal fact holds, needing no CLT and no second-order rate:

**Proposition (exact Hill pivot).** *Let `X_1,\dots,X_{K1}` be i.i.d. with `P(|X|>t) =
(u/t)^\alpha` exactly for all `t\ge u` (some threshold `u`), and let `k<K1`. Let
`u := |X|_{(K1-k)}` (the `(k+1)`-th largest `|X_i|`), and*

```
alpha_hat_Hill := 1 / [ (1/k) * sum_{i=0}^{k-1} log( |X|_{(K1-i)} / u ) ].
```

*Then `k·α/α̂_Hill ~ Gamma(k,1)` **exactly**, for every finite `k` — not just as `k→∞`.*

*Proof sketch.* By the order-statistics "renewal" property, conditional on `|X|_{(K1-k)}=u`, the
`k` values above it are distributed exactly as the order statistics of `k` i.i.d. draws from the
law of `|X|` conditioned on `|X|>u`, which — because the assumed survival function beyond `u` is
*exactly* `(u/t)^\alpha` — is again exactly Pareto with the same shape `α` and new scale `u`
(Pareto's self-similarity under conditioning-above-a-threshold, an exact algebraic fact, not an
approximation). For `Y\sim\mathrm{Pareto}(\alpha,u)`, `\log(Y/u)\sim\mathrm{Exponential}(\alpha)`
exactly. So the `k` log-ratios are i.i.d. `\mathrm{Exponential}(\alpha)`, their sum is
`\mathrm{Gamma}(k,\alpha)`, and `\alpha\cdot(\text{sum})\sim\mathrm{Gamma}(k,1)` by the scaling
property of the Gamma distribution. Since this conditional law does not depend on the realized
value of `u`, it is also the *unconditional* law, giving the claim. `∎`

**One-sided confidence bound.** Let `w_\beta(k)` be the `\beta`-quantile of `\mathrm{Gamma}(k,1)/k`
(computable in closed form via any standard Gamma-quantile routine). Then
`\alpha_L := \hat\alpha_\mathrm{Hill}\cdot w_{\beta_1}(k)` satisfies `P(\alpha_L\le\alpha) \ge
1-\beta_1` **exactly** (in fact, exactly `=1-\beta_1` under the idealized model), for any `\beta_1`.

**Numerically confirmed** (`self_check()`, §3 of `p20_attempt2_data_driven_envelope.py`,
`n=8000` Monte Carlo replications, `K1=2000,k=100,\alpha=2.5,\beta_1=0.05`): pivot sample
mean `99.93` (want `k=100`), variance `100.85` (want `100`); empirical coverage of
`\alpha_L\le\alpha` was `0.9507` against a target of `0.95`.

### 2.2 Clopper-Pearson: an exact, finite-sample, fully distribution-free tail-probability bound

Given `N_2 := \#\{i\in\text{split }2: X_i>T\}` out of `K_2` i.i.d. trials, the classical exact
one-sided Clopper–Pearson upper confidence bound (Clopper & Pearson, 1934) —
`\hat p := \mathrm{Beta}^{-1}(1-\beta_2;\,N_2+1,\,K_2-N_2)` — satisfies `P(P(X>T)\le\hat p)\ge
1-\beta_2` **exactly, for every distribution**, no shape assumption needed at all. (This is
structurally the same regularized-incomplete-Beta-function machinery the source paper's own
Lemma 4.3 already uses for its exact CP variant — reused here for a different purpose: bounding
a tail *probability* rather than a quantile *level*.) **Numerically confirmed**: `n=8000`
replications, `p_\mathrm{true}=0.02,K_2=500,\beta_2=0.05`: empirical coverage `0.9696` — correctly
*conservative* (Clopper-Pearson is exact-and-conservative under discreteness, never under-covers).

---

## 3. Theorem D — the combined, sample-split, finite-sample-certified radius

**Model class `𝒫_\mathrm{POT}`**: absolutely continuous laws on ℝ whose survival function
satisfies `P(X>t) = P(X>T)\cdot(T/t)^\alpha` exactly for all `t\ge T`, and symmetrically for the
left tail, for *some* threshold `T` and shape `\alpha>1` (both unknown, to be estimated from the
data — this is the one restriction Theorem B's proof shows is unavoidable in some form).

**Construction.** Split `K=K_1+K_2`. On split 1: compute `\hat\alpha_\mathrm{Hill}`, threshold
`T:=|X|_{(K_1-k)}`, and `\alpha_L:=\hat\alpha_\mathrm{Hill}\cdot w_{\beta_1}(k)` (§2.1). On split
2: `N_\mathrm{right},N_\mathrm{left}` (exceedance counts above `T`/below `-T`), Clopper-Pearson
UCBs `\hat p_\mathrm{right},\hat p_\mathrm{left}` (§2.2, budget `\beta_2` each), and the Massart/DKW
bulk bound `\varepsilon_{K_2}(\beta_3):=\sqrt{\ln(2/\beta_3)/(2K_2)}` (budget `\beta_3`). Define

```
r_K(beta) := 2*T*eps_{K2}(beta3)
           + (1/K2)*sum_{split2}(X_i-T)_+ + (1/K2)*sum_{split2}(-T-X_i)_+     [exact, from split 2]
           + (p_hat_right + p_hat_left) * T / (alpha_L - 1)                    [if alpha_L>1, else +infinity]
```

with `\beta_1+2\beta_2+\beta_3=\beta` (this attempt splits `\beta` into four equal quarters; not
claimed optimal).

**Theorem D.** *For `\mathbb P\in\mathcal P_\mathrm{POT}` with true shape `\alpha`, threshold
`T_0\le T` w.h.p. (see caveat below), `P^K\big(W_1(\hat{\mathbb P}_{K_2},\mathbb P)\le
r_K(\beta)\big)\ge 1-\beta`.*

*Proof.* Exactly attempt 1's Theorem C proof (bulk-via-DKW, tail-via-exact-integral-identities,
applied entirely to split 2's own `K_2`-point empirical measure), with the one change: the
deterministic envelope term is replaced by a **doubly-randomized** bound. Under
`\mathcal P_\mathrm{POT}`, the classical Pareto mean-excess identity gives, *exactly*,
`E[(X-T)_+] = P(X>T)\cdot T/(\alpha-1)` (elementary: `\int_T^\infty P(X>x)dx = P(X>T)\int_T^\infty
(T/x)^\alpha dx = P(X>T)\cdot T^\alpha\cdot T^{1-\alpha}/(\alpha-1)`). Since `T/(x-1)` is a
decreasing function of `x` for `x>1` (immediate from the derivative), and `\alpha_L\le\alpha` on
an event of probability `\ge1-\beta_1` (§2.1), `T/(\alpha_L-1)\ge T/(\alpha-1)` on that event;
combined with `\hat p_\mathrm{right}\ge P(X>T)` on a probability-`\ge1-\beta_2` event (§2.2,
independent of split 1's event and of the DKW event since built from the disjoint split 2),

```
P(X>T)*T/(alpha-1) <= p_hat_right * T/(alpha_L-1),
```

on the intersection of these two (independent) events, probability `\ge(1-\beta_1)(1-\beta_2)\ge
1-\beta_1-\beta_2`. Symmetrically for the left tail (own, independent `\beta_2` budget), and
combined with the DKW bulk event (own, independent `\beta_3` budget, computed from the same
split-2 sample as the Clopper-Pearson counts, but as a *different statistic* of it — the union
bound below does not need these to be independent of *each other*, only each to hold with its
own stated marginal probability). A four-way union bound over the failure events of
`\{\alpha_L>\alpha\},\{\hat p_\mathrm{right}<P(X>T)\},\{\hat p_\mathrm{left}<P(X<-T)\},
\{\sup_x|\hat F_{K_2}-F|>\varepsilon_{K_2}(\beta_3)\}` gives total failure probability
`\le\beta_1+2\beta_2+\beta_3=\beta`, and on the complement, every piece of attempt 1's Theorem C
proof chain goes through with `\alpha_L,\hat p_\mathrm{right},\hat p_\mathrm{left}` in place of
the fixed `\alpha_0,c_0`. `∎`

**Caveat, stated explicitly.** `T` is *itself* a random, data-dependent quantity (the `(k+1)`-th
largest `|X_i|` in split 1) — the exact-Pareto-beyond-`T` hypothesis is therefore implicitly
assumed to hold *at whatever threshold the data happens to produce*, not at a value fixed in
advance the way attempt 1's Theorem C required. This is a real, meaningful, additional piece of
data-drivenness (a strict improvement over Theorem C in this one respect) but also a subtlety:
the model class `\mathcal P_\mathrm{POT}` must hold at *every* threshold `T\ge T_0` for some
`T_0`, not merely at one pre-registered value, else "the threshold happened to land in the
right place" would itself need its own accounting. This attempt's numerical validation (§4)
uses laws that are exactly Pareto everywhere beyond `x_m` (so this is moot for the well-specified
case) and, for the stress tests, laws that are *never* exactly Pareto at *any* threshold (so the
hypothesis is cleanly violated rather than borderline) — the caveat is flagged for completeness,
not because it was found to bite in the experiments run here.

---

## 4. Numerical validation

### 4.1–4.2 Building-block self-checks

Reported above (§2.1, §2.2) — both exact pivotal facts confirmed to within Monte Carlo noise
before being trusted in the main experiments, matching attempt 1's own discipline of validating
machinery before relying on it in a loop.

### 4.3 Experiment 1 — well-specified case (true law IS exactly two-sided Pareto)

`α_true=2.5`, `β=0.1`, `n=1000` replications per configuration:

| `K1` | `K2` | `k` | coverage | margin (`r/W_1`) | mean `α_L` |
|---:|---:|---:|---:|---:|---:|
| 1000 | 1000 | 60 | **1.000** | 6.43 | 1.94 |
| 2000 | 2000 | 100 | **1.000** | 6.73 | 2.05 |
| 4000 | 2000 | 150 | **1.000** | 6.33 | 2.13 |

Clean, valid, no vacuity, and margins comparable to attempt 1's oracle Theorem C construction at
similar scale (there: ~6.5×) — the sample-split version is not materially more conservative
*in this respect* than the oracle once you're inside its hypothesis class.

### 4.4 Experiments 2–3 — the realistic stress test, and two bugs found catching it honestly

**Experiment 2** (Student-t, `K1=K2=2000,k=100,β=0.1,n=800` per `ν`), **Experiment 3** (`ν=2.5`
fixed, `k` swept `30→1900` out of `K1=2000`):

| `ν` | vacuity | coverage among finite | margin (finite) |
|---:|---:|---:|---:|
| 4.0 | 0.0% | 100.0% | 7.26× |
| 3.0 | 0.0% | 100.0% | 7.54× |
| 2.5 | 0.0% | 100.0% | 7.58× |
| 2.0 | 0.0% | 100.0% | 7.51× |
| 1.5 | 3.1% | 100.0% | 10.05× |
| 1.3 | 31.2% | 100.0% | 18.20× |
| 1.2 | 60.3% | 100.0% | 15.46× |
| 1.1 | 87.3% | 100.0% | 9.16× |
| 1.05 | 91.9% | 100.0% | 7.01× |

| `k` (out of `K1=2000`, `ν=2.5` fixed) | mean `T` | vacuity | coverage among finite |
|---:|---:|---:|---:|
| 30 | 6.01 | 0.1% | 100.0% |
| 60–800 | 4.48→1.01 | 0.0% | 100.0% |
| 1500 | 0.36 | **100.0%** | — |
| 1900 | 0.07 | **100.0%** | — |

**The honest finding**: across every `(ν,k)` combination tested — deliberately extended well
past an initial, narrower sweep that itself found no breakdown (per this project's own house
rule against declaring victory on one comfortable range) — the construction **never showed
genuine silent undercoverage**. Instead, as the exact-Pareto hypothesis is pushed further from
true (heavier `ν`, or `k` large enough to push the threshold `T` deep into the body of the
distribution, where Student-t looks nothing like a Pareto tail), the Hill-based `α_L` is
increasingly pushed to or below `1`, and the construction **honestly refuses to certify anything**
(infinite radius) rather than certifying something false. A plausible (not rigorously proven
here) mechanism: Student-t's survival function approaches its asymptotic power-law form from
*above* in a way that tends to make finite-`k` Hill estimates read *heavier* than the asymptotic
truth rather than lighter — i.e., the classical Hill bias this round's brief warned about seems
to point in the *safe* direction for this specific, commonly-used stress distribution, though
this is an empirical observation across the grid tested here, not a theorem, and should not be
generalized past what was actually checked.

**Two real bugs found and fixed during this stress-testing, reported honestly, not smoothed
over**: (1) `TwoSidedStudentT`'s numerical antiderivative `G(a)` originally used a fixed
linear grid out to `±5000`, silently clamped (not erroring) by `np.interp` when queried beyond
it — for `ν` as low as `1.05-1.5`, the max of `K_2\sim2000` draws occasionally exceeded that
range, corrupting a handful of `true_w1` computations into nonsensical (even negative)
Wasserstein-distance values in a first, uncaught pass. Caught only by noticing an impossible
negative `W_1` in the raw output, not by any automated check — fixed by extending the grid to
`10^{13}` via a hybrid linear+geometric spacing and adding an explicit range-guard that now
raises rather than silently clamping. (2) A more serious bug, described in §4.5.

### 4.5 Experiment 5 — a direct instantiation of Theorem B on this specific construction

The natural question after §4.4's surprising robustness: does Theorem B's guaranteed failure
actually show up somewhere concrete, or does this specific construction somehow evade it? Built
`\mathrm{ContaminatedTwoSidedPareto}`: `\mathbb P_M := (1-\varepsilon)\cdot
\mathrm{Pareto}(2.5)+\varepsilon\cdot\mathrm{Uniform}(M,M+1)`, `\varepsilon=\beta/(4(K_1+K_2))`
— exactly attempt 1's own Theorem B recipe (§4 there), now applied concretely to *this*
`(r_K,\hat\alpha)` pair rather than treated abstractly. `K_1=K_2=1000,k=60,n=2000`:

| `M` | coverage (incl. vacuous) | coverage (finite only) | margin (finite) |
|---:|---:|---:|---:|
| `10^2` | 100.0% | 100.0% | 6.44× |
| `10^4` | 100.0% | 100.0% | 2.42× |
| **`10^6`** | **1.1%** | **1.1%** | **0.50×** |
| `10^9` | 1.1% | 0.85% | 0.41× |
| `10^{12}` | 2.45% | 1.17% | 0.49× |

**A genuine, severe, catastrophic collapse** — coverage falls from 100% to ~1% between
`M=10^4` and `M=10^6`, and the margin drops *below 1* (the radius genuinely undershoots the
true `W_1` on the vast majority of replications), exactly the silent, dangerous failure mode
Theorem B guarantees must exist somewhere. This directly confirms: the robustness found in
§4.4 against Student-t is a property of *that specific, non-adversarial* family, not a general
escape from Theorem B — a properly hidden violation (mass placed beyond both splits' observed
range, at a probability too small to reliably detect) defeats this construction exactly as it
must defeat any data-driven construction.

**The second bug, found precisely because this experiment's first (buggy) run did not show
the expected failure.** The original `true_w1_generic` computed the outer-right-tail
contribution as `G_fn(-x_{(K_2)})`, relying on the identity `E[(X-T)_+]=E[(-T-X)_+]` — valid
**only** for laws symmetric about 0 (true of every law in Experiments 1–4, so those results
were never affected). `\mathrm{ContaminatedTwoSidedPareto}` is asymmetric (the bump sits only on
the positive side), so this silently discarded the entire contamination effect, and the first
run of this experiment showed no coverage breakdown even at `M=10^{12}` — a result this note's
own author found suspicious given hand-derived expectations of the true `W_1`'s scale, not
something any automated check caught. Fixed via the general, symmetry-free identity
`E[(X-a)_+]=E[X]-a+E[(a-X)_+]` (needing only the finite mean, always true here since `α>1`
throughout), verified against direct `scipy.integrate.quad` on a small synthetic example
(diff `2.2\times10^{-9}`, `self_check()` §5) and confirmed to be actually discriminating (the
old, buggy formula gives a visibly different, wrong answer — `0.0146` vs. the corrected
`0.4396`— on that same test case, so the check has real power to catch a regression).

### 4.6 Experiment 4 — the cost of sample-splitting

At matched `K_2=2000`, same threshold `T` (taken from the data-driven construction's own split-1
fit), comparing this attempt's radius against attempt 1's *oracle* Theorem C radius (known
`α_0=2.5`, exact `c_0`) using the identical `K_2` points, `K_1=2000,k=100,n=1000`:

| | data-driven | oracle (same `K_2`, known envelope) | ratio |
|---|---:|---:|---:|
| mean radius | 0.545 | 0.403 | **1.354×** |

**A modest, not prohibitive, statistical cost.** The 35% inflation reflects the extra
uncertainty from estimating `(α_L,\hat p)` rather than knowing them; the more substantial
cost of sample-splitting is structural, not reflected in this ratio: the `K_1=2000` points
spent on estimation contribute *nothing* to the final certified empirical measure (which is
built from `K_2` points only), so the *effective* sample size for the actual certification is
halved relative to using all `K=K_1+K_2` points the way attempt 1's oracle construction could.

---

## 5. What is actually proven vs. what remains open

**Proven, rigorously:**
- **Theorem D**: a finite-sample-certified `W_1` radius, built entirely from the calibration
  sample via disjoint sample-splitting (no externally-supplied envelope constants), valid for
  the class `\mathcal P_\mathrm{POT}` of laws exactly Pareto beyond an (estimated) threshold —
  a real, strict restriction, consistent with (not contradicting) Theorem B.
- **The exact Hill-Gamma pivotal fact** (§2.1) and its use as a genuinely non-asymptotic
  (not CLT-based) building block, sidestepping the classical second-order-bias trap by
  construction rather than by correcting for it.
- **A concrete, numerically confirmed instantiation of Theorem B** on this specific
  construction (§4.5), closing the loop between the two attempts.

**Established empirically, with explicitly bounded scope (not proven as a theorem):**
- Across an extensive `(ν,k)` grid, this specific construction never showed silent
  undercoverage under Student-t data — it degrades via increasing, honestly-reported vacuity.
  This is an empirical finding about one specific family and construction, not a proof that
  `\mathcal P_\mathrm{POT}`'s hypothesis can be safely relaxed to "regularly varying" in general
  — Experiment 5 shows definitively that *some* violation of the hypothesis (an adversarially
  hidden one) does break it.
- The modest (1.35×) statistical cost of sample-splitting, at one specific `(K_1,K_2,k)`
  configuration — not swept exhaustively across configurations.

**Explicitly NOT established / left open:**
- No rigorous account of *why* Student-t specifically triggers vacuity rather than
  undercoverage — the hypothesized mechanism (Hill's finite-sample bias direction on Student-t)
  is stated as a plausible, unproven hypothesis, not a theorem.
- The caveat in §3 (the threshold `T` being data-dependent, requiring the model class to hold at
  *every* threshold beyond some `T_0`, not just one pre-registered value) was flagged but not
  stress-tested against a law that is exactly Pareto beyond *some* thresholds but not others.
- No optimization of the four-way `β` budget split (`β_1,β_2,β_2,β_3`, currently equal quarters)
  was attempted — a real, likely-fruitful refinement left for a future round.
- Extension to asymmetric tails (different `α` on each side) was not built — this attempt pools
  `|X|` for a single, shared Hill fit, adequate for the symmetric synthetic laws tested but a
  real restriction for genuinely skewed financial return distributions.
- As in attempt 1: no applied bridge run this round, per this project's standing "crack the
  math first" rule.

---

## 6. Limitations and honest residue

- **The exact-Pareto-beyond-threshold hypothesis is a real, checkable-in-principle but
  practically unverifiable-from-a-single-finite-sample assumption** — exactly the kind of thing
  Theorem B shows cannot be fully escaped. This attempt's contribution is narrowing *which*
  assumption is needed (a semi-parametric tail *shape*, with the *threshold and scale* now
  genuinely estimated) relative to attempt 1's Theorem C (a fully deterministic envelope) — a
  real improvement in *what* must be assumed, not a removal of the need to assume something.
- **The empirical robustness against Student-t (§4.4) is easy to over-read.** It is tempting to
  conclude "this construction is basically fine for realistic heavy tails" — Experiment 5 is
  included specifically to prevent that over-generalization, mirroring attempt 1's own §5.4
  self-correction discipline. The correct reading is narrower: *natural* deviations from the
  exact-Pareto hypothesis (in the one family tested) degrade gracefully; *adversarial* ones do
  not, and cannot, per Theorem B.
- **Both implementation bugs in this attempt (§4.4, §4.5) were caught by manual scrutiny of
  suspicious-looking numbers (a negative Wasserstein distance; a contamination experiment that
  implausibly showed no effect), not by any automated invariant.** This is a real process gap:
  neither `true_w1_generic` nor `TwoSidedStudentT.G` had an automated symmetry/range assertion
  *before* being used in anger. Both now do (the range guard in `G()`, and self-check 5's
  discriminating regression test), but the fact that two non-trivial, silently-wrong-answer bugs
  survived initial implementation into a first full experimental run is itself worth recording
  honestly as a limitation of this round's own process, not just of the mathematics.
- **The `k`/threshold choice embodies an unresolved bias-variance tradeoff**, made explicit but
  not optimized here (§4.4's `k`-sensitivity sweep varies it, but no principled selection rule —
  e.g. an adaptive Hill-plot-style procedure — was built or tested).

---

## 7. Reproduction

```
cd research/problem20_heavy_tailed_dro_radius
python p20_attempt2_data_driven_envelope.py    # self-checks (5) + all 5 experiments, ~2 min
```

Output: `results/p20_attempt2_data_driven_envelope.json`. No external network calls. Depends
only on `numpy` and `scipy` (`scipy.stats`, `scipy.integrate`), same environment as attempt 1's
scripts.
