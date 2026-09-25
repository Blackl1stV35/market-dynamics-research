# Problem 20, attempt 2 — a genuinely data-driven envelope via sample-splitting: a real,
# narrow, honestly-bounded positive result, plus a direct confirmation that Theorem B's
# impossibility still bites exactly where it must

*Continuation of `attempts/problem20-heavy-tailed-dro-radius` (same branch as attempt 1).
Attacks the gap attempt 1's Theorem C left open: its deterministic tail envelope
`(α0,c0,T)` had to be fixed *before* seeing the calibration sample — unrealistic, since
nobody hands you a known tail index in advance. Per standing full-autonomous-drive
authorization on this thread, continued without a check-in after attempt 1's own
adversarial-verification round closed clean.*

**Status: a genuine, three-part result again, in the same spirit as attempt 1 — but with a
significant correction to part (2), found by independent adversarial verification AFTER this
note was first written, reported here in full rather than smoothed over.** (1) A real,
finite-sample-certified construction (Theorem D) that replaces attempt 1's known envelope with
one estimated via sample-splitting — genuinely data-driven, at the cost of a strict, explicitly
stated restriction (exact Pareto beyond an estimated threshold) that Theorem B (attempt 1)
guarantees is unavoidable in some form. This part stands unchanged. (2) A stress test
(Student-t across a wide `ν` range and a wide `k`/threshold grid) — **originally reported as
finding the construction never silently undercovers, degrading only via honest vacuity; this
claim was WRONG, caused by a third implementation bug, and is retracted below (§4.4).** The
corrected finding is genuinely nuanced: coverage holds cleanly for `ν≳1.1`, but there IS a real,
silent-undercoverage region near `ν≈1.0–1.05` that the original (bugged) run's smaller sample
size masked. (3) A direct, concrete instantiation of attempt 1's own Theorem B contamination
recipe **on this specific construction**, confirming it genuinely and severely fails (coverage
collapses from 100% to ~1%) once the deviation from its hypothesis is hidden adversarially
rather than naturally — closing the loop between the two attempts; this part is unaffected by
the bug and stands unchanged. **Three real implementation bugs (not two) were found and fixed
during this attempt's own and an independent verifier's testing before any number below was
trusted** — all three reported in §4.4/§4.5, not smoothed over.

Code: `research/problem20_heavy_tailed_dro_radius/p20_attempt2_data_driven_envelope.py`.
Every number below is emitted into `results/p20_attempt2_data_driven_envelope.json`; none is
hand-transcribed. Total run time: under 3 minutes (self-checks + all 5 experiments, after the
third-bug fix raised Experiment 2's sample size and grid size).

---

> **Independent referee round (2026-09-25) — findings that touch this note.** Verification status, stated exactly: self-verified,
> then adversarially verified once by a same-thread verifier (the "independent adversarial verification" mentioned in this note),
> then **independently refereed twice** (2026-09-25; round 1 verdict MATERIAL_ISSUES on the thread as a whole, round 2 verdict MINOR_ISSUES). The round-1 referee re-derived Theorem D's
> algebra (exact Hill pivot, one-sided `alpha_L`, Clopper-Pearson use, mean-excess identity, the four-way budget) and found it sound apart
> from the gap below, and reproduced Theorem D's coverage on exact two-sided Pareto(2.5) with independent code (coverage 1.000, margins
> about 7x). The full finding list, the author's recomputations, the corrections log and the list of what nobody has checked are in the
> section "Independent referee round (2026-09-25)" of `attempt4_dependent_data_extension.md`. For THIS note:
>
> | finding | treatment here |
> |---|---|
> | 5 (minor): the guarantee leaves `P(T < T_0)` unbudgeted, and the class needs a common `alpha` | Confirmed. Theorem D is **restated below (section 3) with an extra term and a common-alpha condition; this narrows the stated class.** Only the Hill pivot and the mean-excess identity need `T >= T_0`; Clopper-Pearson and DKW do not. |
> | 8 (minor): "silent undercoverage" near `nu` = 1.0 to 1.05 is a statement conditional on a finite radius | Confirmed. Unconditional table added after the corrected sweep in 4.4 (vacuous counted as covered: 99.5% / 98.2% / 98.2% at `nu` = 1.05 / 1.02 / 1.01). |
>
> **Not independently checked for this note:** re-runs of the Student-t sweep and of the Theorem-B contamination table (Experiment 5) were
> not repeated by the referee or the author (the author re-read the sweep's JSON to compute the unconditional figures only); the 1.35x
> sample-splitting cost (Experiment 4); the exactness of the Gamma-pivot simulation beyond attempt 2's own 8000-replication self-check.
>
> **[REFEREE-2 2026-09-25] Round 2.** A second independent referee (verdict MINOR_ISSUES) re-derived the restated Theorem D in fresh
> notation (conditional on `T >= T_0` the top `k` exceedances are i.i.d. Pareto(`alpha`, `T`), so the Gamma pivot is exact; Clopper-Pearson
> is conditional on split 1; DKW is unconditional; the four-way union bound sums to `beta`; a common `alpha` is needed because `|X|` is
> otherwise a mixture) and computed `P(T < T_0)` exactly (4.2e-11 / 3.65e-5 / 0.530 / 0.746, matching the values stated in the restatement).
> It also checked the conditional-on-finite-radius table for arithmetic consistency (98.2% and 1.83% at `nu` = 1.02, against 107 finite
> radii of 3000 and 48.6% coverage). It did **not** re-run the Student-t sweep or the contamination experiments, and it only grepped this
> note's section 0. No new finding touches this note; the stale exact-`1-beta` wording it found lives in attempt 3 (R2-1) and is labelled
> there. **The round-2 edits have not been re-refereed.** Full list: attempt 4, A.9.

## 0. Verdict, stated first

| question | answer |
|---|---|
| Can Theorem C's known-envelope requirement be replaced by an estimated one via sample-splitting? | **Yes, for a real but strictly narrower sub-class than "regularly varying."** Theorem D below: split the K calibration scores into `K1` (Hill-based tail-index estimation) + `K2` (DKW/Clopper-Pearson certification), never letting the two touch. Proven correct (union-bound combination of three independently-valid, exact finite-sample guarantees) under the hypothesis that the true law is **exactly Pareto beyond a threshold** (the classical Peaks-Over-Threshold/GPD idealization) — not merely asymptotically regularly varying. |
| Does this contradict Theorem B? | **No — it restricts to a strict sub-class, exactly as Theorem B's own scope note (attempt 1, §4) said any escape must.** Theorem B rules out a uniform guarantee over *all* unbounded-support laws, even with a known shape but unconstrained scale. Theorem D's exact-Pareto-beyond-threshold class is a genuine restriction (excludes Student-t, GPD-with-second-order-correction, and every other "merely asymptotically Pareto" law) — not a way around the impossibility, a way to live inside the one hole Theorem B's proof leaves. |
| Is the finite-sample tail-index bound built correctly, avoiding the classical Hill-estimator bias trap under second-order corrections? | **Yes, by sidestepping the trap rather than solving it.** The asymptotic Hill CLT (which needs a second-order regular-variation rate to control bias — the trap named in this round's own brief) is **not used at all**. Instead, an *exact*, finite-sample, non-asymptotic pivotal fact is used: under the exact-Pareto-beyond-threshold hypothesis, `k·α/α̂_Hill ~ Gamma(k,1)` **exactly**, for every finite `k` — no asymptotics, no bias term, no second-order parameter to know or misjudge. The price is that this exactness itself requires the (stronger, stated) exact-Pareto hypothesis — verified against 8000 Monte Carlo replications and a KS-consistent match to `Gamma(k,1)` (§4.1). |
| Does this hold up under realistic (not adversarial) model misspecification — the coordinator's specific ask? | **RETRACTED AND CORRECTED (§4.4) — see the note below the table.** ~~Coverage among non-vacuous replications stayed at 100% in every configuration tested; the construction degrades by giving up (vacuity), not by silently lying.~~ That claim was an artifact of a third implementation bug plus too small a sample size at the boundary. **Corrected finding**: coverage holds cleanly (100% among finite replications) for `ν` down to about `1.1`–`1.2`; by `ν=1.05` it is borderline (~92.5%, based on few non-vacuous replications); by `ν=1.02` and `ν=1.01` it **collapses to 48.6% and 23.6%** respectively — a genuine, silent, dangerous undercoverage failure inside the "realistic," non-adversarial Student-t family itself, not only under Theorem B's deliberate contamination. |
| Does that mean it's actually safe more broadly than Theorem B suggests? | **No — directly checked and refuted, twice over.** A concrete instantiation of attempt 1's own Theorem B contamination construction, applied to this exact `(radius, threshold)` pair (Pareto(2.5) baseline + a hidden, tiny-probability bump at location `M`, `ε=β/(4(K1+K2))` per Theorem B's own prescription): coverage is **100% at `M=100,10⁴`**, then **collapses to ~1% at `M=10⁶`** and stays catastrophically low through `M=10¹²`. And (once the third bug above was fixed) the realistic, non-adversarial Student-t family *also* shows genuine silent undercoverage of its own near `ν≈1.0–1.05` — so both the adversarial route (Theorem B, at any `ν`) and, it turns out, a purely natural route (Student-t specifically near `ν→1`) defeat this construction outside a bounded core region. |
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

> **Theorem D, restated 2026-09-25 (independent referee, finding 5) — this NARROWS the stated class and WEAKENS the stated guarantee.**
> Let `𝒫_POT(T_0, α)` be the laws for which `P(X>t) = c_R (T_0/t)^α` and `P(X<-t) = c_L (T_0/t)^α` for all `t ≥ T_0`, with a **common**
> `α > 1` on both sides (so that `|X|` is exactly Pareto(`α`) beyond `T_0`; with different shapes per side `|X|` is a mixture and the
> pooled Hill fit is not exact), and put `q_0 := P(|X| ≥ T_0)`. Then
>
> `P^K( W_1(P_hat_{K_2}, P) ≤ r_K(β) ) ≥ 1 − β − P(T < T_0) = 1 − β − P(Bin(K_1, q_0) ≤ k)`,
>
> where `T` is the `(k+1)`-th largest `|X|` in split 1 (`T ≥ T_0` iff at least `k+1` of the `K_1` draws have `|X| ≥ T_0`). The extra
> term is **not** covered by the four-way budget. It is 0 when `|X| ≥ T_0` almost surely (laws Pareto from their lower support bound, as
> in every synthetic law used in this thread), but for `K_1 = 1500`, `k = 80` it is 4e-11 at `q_0 = 10%`, 3.7e-5 at 8%, **0.53 at
> `q_0 = k/K_1 = 5.3%` and 0.75 at 5%**, where the bound is vacuous. *Proof of the change:* conditional on `T ≥ T_0` the exact pivot
> holds, so `P(α_L > α) ≤ β_1 + P(T < T_0)`; the Clopper-Pearson bound (conditional on split 1) and the DKW bound hold for every `T`
> and every law; the mean-excess identity is used only on `T ≥ T_0`; a union bound gives the claim. (The proof above also speaks of
> "independent" events; the union bound does not need independence, only each event's own marginal probability.) The original
> statement above is left in place.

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

**Caveat, stated explicitly (quantified 2026-09-25 in the restated theorem above).** `T` is *itself* a random, data-dependent quantity (the `(k+1)`-th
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

### 4.4 Experiments 2–3 — the realistic stress test: a retraction, a third bug, and the corrected picture

**This section originally reported a claim that was wrong. Quoted in full, then retracted, per
this project's own standing discipline (attempt 1 §5.4) of not silently deleting a superseded
finding:**

> *"The honest finding: across every (ν,k) combination tested ... the construction never showed
> genuine silent undercoverage. Instead ... the construction honestly refuses to certify
> anything (infinite radius) rather than certifying something false."*

**This was FALSE, caused by a third implementation bug, found by independent adversarial
verification after this note was otherwise complete.** `TwoSidedStudentT.G(a)`'s numerical
antiderivative was built via `cumulative_trapezoid(...,initial=0.0)`, implicitly treating
`G(-\text{outer\_bound})\approx0` for `outer\_bound=10^{13}`. The docstring at the time claimed
this residual is *"astronomically small for `ν>1`"* — **true at `ν=2.5` (the only value
`self_check()` actually validated) but false approaching `ν=1`**: the true residual is
`C_\nu\cdot\text{outer\_bound}^{1-\nu}/(\nu-1)` (derived and verified below, §self-check 1a/1b),
which **diverges as `ν\to1`** (the `1/(\nu-1)` factor grows far faster than
`\text{outer\_bound}^{1-\nu}\to1` can shrink it) — at `ν=1.05` the true residual at
`\text{outer\_bound}=10^{13}` is `\approx1.4`, at `ν=1.01` it is `\approx47` — not remotely
negligible. This silently biased every `true_w1_generic` call on this law **low**, inflating
apparent coverage exactly in the `ν\to1` boundary region the retracted claim relied on, *and* the
original `n=800` replications were too few to reliably resolve the (already-thin, high-vacuity)
finite-replication coverage near that boundary even before the bug — a **second, compounding**
reason the original run looked clean.

**The fix**: `S(x)\sim C_\nu x^{-\nu}` as `x\to\infty` has a fully explicit closed form,
`C_\nu=\Gamma(\tfrac{\nu+1}2)\nu^{(\nu-1)/2}/(\Gamma(\tfrac\nu2)\sqrt{\nu\pi})`, derived from the
`t`-density's own asymptotic tail and verified (`self_check()` 1a) to match
`\text{scipy.stats.t.sf}(x,\nu)\cdot x^\nu` to `<10^{-5}` relative error for every `ν` in
`\{4,2.5,1.5,1.2,1.05,1.02,1.01\}` at `x\in\{10^8,10^{10}\}`; the resulting tail-integral formula
`\int_B^\infty S(x)dx\approx C_\nu B^{1-\nu}/(\nu-1)` was independently verified against direct
`scipy.integrate.quad(S,B,\infty)` to `<2\times10^{-4}` relative accuracy at `B=100` and
`\sim10^{-7}$–$10^{-9}` at `B=2000` (`self_check()` 1b), for every one of those same `ν` values —
not just the one value (`ν=2.5`) the original self-check happened to use. `G(a)` now uses this
closed form directly (no interpolation, no grid-range limit at all) for `|a|\ge` the inner grid's
half-width, and as the *correct* anchor (not `0`) for the interpolation table's own cumulative
sum in between (`self_check()` 1c verifies the fixed `G` end-to-end against `scipy.quad`,
including specifically at `ν=1.05,1.01` and at points beyond the inner grid, diffs `<10^{-6}`
relative).

**The corrected sweep** (Experiment 2, `K1=K2=2000,k=100,β=0.1`, `n=3000` per `ν` — raised from
`800`, per the verifier's own finding that `800` was itself part of the problem near the
boundary; `ν` grid extended to `1.02,1.01`):

| `ν` | vacuity | `n` finite | coverage among finite | margin (finite) |
|---:|---:|---:|---:|---:|
| 4.0 | 0.0% | 3000 | 100.0% | 7.32× |
| 3.0 | 0.0% | 3000 | 100.0% | 7.39× |
| 2.5 | 0.0% | 3000 | 100.0% | 7.54× |
| 2.0 | 0.0% | 3000 | 100.0% | 7.17× |
| 1.5 | 2.4% | 2927 | 100.0% | 9.46× |
| 1.3 | 30.0% | 2100 | 100.0% | 27.11× |
| 1.2 | 59.1% | 1228 | 100.0% | 13.03× |
| 1.1 | 84.6% | 463 | 99.57% | 20.06× |
| **1.05** | 93.8% | 187 | **92.51%** | 6.40× |
| **1.02** | 96.4% | 107 | **48.60%** | 2.56× |
| **1.01** | 97.6% | 72 | **23.61%** | 1.03× |

> **CLARIFIED 2026-09-25 (referee finding 8; computed from the same JSON, `results/p20_referee_round_dro_kelly_and_minor.json`).** The
> "coverage among finite" column is conditional on the construction issuing a finite radius, which happens in only 2% to 4% of replications
> at the bottom of the table. Theorem D's own statement counts a vacuous (infinite) radius as covering, and Theorem D promises nothing outside
> its hypothesis (Student-t is outside it). Under that convention:
>
> | `ν` | coverage, vacuous counted as covered | false-certificate rate (finite radius and `W_1 > r`, over all 3000 replications) |
> |---:|---:|---:|
> | 1.2 | 100.0% | 0.00% |
> | 1.1 | 99.93% | 0.07% |
> | 1.05 | 99.53% | 0.47% |
> | 1.02 | 98.17% | 1.83% |
> | 1.01 | 98.17% | 1.83% |
>
> So the failure is real as a *confident-wrong-answer* statistic (of the certificates issued near `ν` = 1.02, about half are wrong), but
> "silent undercoverage" below means undercoverage conditional on a finite radius, not a violated unconditional guarantee.

**Experiment 3** (`k`-sensitivity, `ν=2.5` fixed, unaffected by this bug — `ν=2.5`'s residual was
always negligible — re-run as a regression check, unchanged): coverage among finite stays 100%
for `k=30` through `k=800`; fully vacuous (100%) at `k=1500,1900`. Consistent with before.

**The corrected, honest characterization**: coverage holds cleanly (100% among finite
replications, comfortably meeting the 90% target) for `ν` down to roughly `1.1`–`1.2`. By
`ν=1.05` it is borderline — `92.51%` against a `90%` target, but from only `187` non-vacuous
replications out of `3000` (normal-approximation `95\%` CI `\approx[88.7\%,96.3\%]` — genuinely
uncertain, not a confident pass). By `ν=1.02` and `ν=1.01`, coverage among the (now rare —
`3.6\%,2.4\%` of
replications) finite-radius cases **collapses to `48.6\%` and `23.6\%`** — a real, severe,
silent-undercoverage failure, not vacuity: the construction confidently reports a finite radius
that is simply too small, most of the time, in this regime. **There is a genuine silent-failure
region near `ν\approx1.0$–$1.05`** that neither refuses to certify (as the retracted claim said)
nor achieves its target coverage — the construction is not safe there, full stop.

**A pattern worth naming explicitly, per the verifier's own request.** This is the *third* time
in this single round of work that a "we tested it and it holds" claim did not hold up because
the test wasn't pushed far enough: first, an initial `ν` sweep stopping at `1.5` found no
breakdown and was extended on this project's own house rule; second, the resulting wider sweep's
own numerical machinery had a latent bug that specifically hid what a genuinely wider,
larger-sample test would have found. Both self-correction and the eventual catch came from
pushing further and from independent scrutiny, not from the first pass being right. The
takeaway is not "this specific bug is fixed now" so much as "a clean-looking sweep in this kind
of tail-estimation work should be treated as provisional until stressed at the actual numerical
boundary (small `n`-among-finite, extreme parameter values) where the underlying estimator's own
assumptions are most strained" — worth carrying into whatever comes after this thread.

**Three real bugs found and fixed in this attempt, reported honestly, not smoothed over**: (1)
`TwoSidedStudentT`'s numerical antiderivative `G(a)` originally used a fixed linear grid out to
`±5000`, silently clamped (not erroring) by `np.interp` when queried beyond it — for `ν` as low
as `1.05-1.5`, the max of `K_2\sim2000` draws occasionally exceeded that range, corrupting a
handful of `true_w1` computations into nonsensical (even negative) Wasserstein-distance values in
a first, uncaught pass. Caught only by noticing an impossible negative `W_1` in the raw output,
not by any automated check — an intermediate fix extended the grid to `10^{13}` via a hybrid
linear+geometric spacing with a range-guard. (2) A more serious bug, described in §4.5. (3) The
mis-anchored `G(a)` baseline described in full just above — found only by independent
adversarial verification, not by this attempt's own testing, after (1) and (2) had already been
fixed and the note otherwise finalized.

### 4.5 Experiment 5 — a direct instantiation of Theorem B on this specific construction

The motivating question when this experiment was first designed (before the §4.4 retraction):
does Theorem B's guaranteed failure actually show up somewhere concrete, or does this specific
construction somehow evade it? (After the retraction, §4.4 already answers a version of this on
its own — Student-t near `ν\to1` genuinely fails too — but this experiment is independently
valuable: it isolates the *adversarial* failure mode specifically, at a fixed, moderate,
well-inside-the-hypothesis `α=2.5`, rather than relying on pushing a natural family to its own
edge.) Built `\mathrm{ContaminatedTwoSidedPareto}`: `\mathbb P_M := (1-\varepsilon)\cdot
\mathrm{Pareto}(2.5)+\varepsilon\cdot\mathrm{Uniform}(M,M+1)`, `\varepsilon=\beta/(4(K_1+K_2))`
— exactly attempt 1's own Theorem B recipe (§4 there), now applied concretely to *this*
`(r_K,\hat\alpha)` pair rather than treated abstractly. Uses the closed-form `TwoSidedPareto.G`
throughout, not `TwoSidedStudentT` — confirmed unaffected by the §4.4 bug and re-run as a
regression check after that fix; numbers below are from the post-fix re-run.
`K_1=K_2=1000,k=60,n=2000`:

| `M` | coverage (incl. vacuous) | coverage (finite only) | margin (finite) |
|---:|---:|---:|---:|
| `10^2` | 100.0% | 100.0% | 6.28× |
| `10^4` | 100.0% | 100.0% | 2.33× |
| **`10^6`** | **0.95%** | **0.95%** | **0.47×** |
| `10^9` | 1.30% | 1.10% | 0.47× |
| `10^{12}` | 3.15% | 1.48% | 0.55× |

**A genuine, severe, catastrophic collapse** — coverage falls from 100% to ~1% between
`M=10^4` and `M=10^6`, and the margin drops *below 1* (the radius genuinely undershoots the
true `W_1` on the vast majority of replications), exactly the silent, dangerous failure mode
Theorem B guarantees must exist somewhere. Combined with the corrected §4.4, this construction is
now known to fail via **two independent routes**: a natural one (Student-t specifically near
`ν\to1`, no adversary needed) and an adversarial one (Theorem B's hidden-mass contamination, at
any `ν` including deep inside the well-specified `α=2.5` case) — the "robustness" once claimed
for the natural route did not hold up, and was never claimed for the adversarial route.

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
| mean radius | 0.543 | 0.402 | **1.350×** |

**A modest, not prohibitive, statistical cost.** The 35% inflation reflects the extra
uncertainty from estimating `(α_L,\hat p)` rather than knowing them; the more substantial
cost of sample-splitting is structural, not reflected in this ratio: the `K_1=2000` points
spent on estimation contribute *nothing* to the final certified empirical measure (which is
built from `K_2` points only), so the *effective* sample size for the actual certification is
halved relative to using all `K=K_1+K_2` points the way attempt 1's oracle construction could.

---

## 5. What is actually proven vs. what remains open

**Proven, rigorously:**
- **Theorem D** [restated 2026-09-25 with an extra `P(T < T_0)` term and a common-alpha condition, see section 3]: a finite-sample-certified `W_1` radius, built entirely from the calibration
  sample via disjoint sample-splitting (no externally-supplied envelope constants), valid for
  the class `\mathcal P_\mathrm{POT}` of laws exactly Pareto beyond an (estimated) threshold —
  a real, strict restriction, consistent with (not contradicting) Theorem B.
- **The exact Hill-Gamma pivotal fact** (§2.1) and its use as a genuinely non-asymptotic
  (not CLT-based) building block, sidestepping the classical second-order-bias trap by
  construction rather than by correcting for it.
- **A concrete, numerically confirmed instantiation of Theorem B** on this specific
  construction (§4.5), closing the loop between the two attempts.

**Established empirically, with explicitly bounded scope (not proven as a theorem):**
- Across the corrected `(ν,k)` grid (§4.4, `n=3000` near the boundary), this specific
  construction holds cleanly (100% coverage among finite-radius replications) for `ν` down to
  roughly `1.1`–`1.2`, and shows **genuine, severe, silent undercoverage** (not vacuity) by
  `ν=1.02$–$1.01` — a real, non-adversarial failure mode inside the Student-t family itself, not
  only via Theorem B's deliberate contamination. This directly supersedes an earlier, wrong
  version of this bullet (retracted in §4.4) that claimed the construction never silently
  undercovers under Student-t and instead always "fails safe" via vacuity.
- Experiment 5 (§4.5) separately and independently confirms Theorem B's adversarial failure mode
  is real for this specific construction, at a fixed, well-inside-hypothesis `α=2.5` — a second,
  distinct route to failure alongside the Student-t-near-`ν=1` one above.
- The modest (1.35×) statistical cost of sample-splitting, at one specific `(K_1,K_2,k)`
  configuration — not swept exhaustively across configurations.

**Explicitly NOT established / left open:**
- **No characterization of the exact `ν` (or more generally, second-order-parameter) boundary
  between "holds cleanly" and "silently fails"** — the corrected grid brackets it between `ν=1.1`
  (clean) and `ν=1.05` (borderline, wide uncertainty from only 187 non-vacuous replications) and
  `ν=1.02` (already severely failing), but no finer sweep or theoretical account of *why* the
  transition happens exactly there was attempted.
- No rigorous account of *why* Student-t triggers vacuity rather than undercoverage for
  `ν\gtrsim1.2` but flips to undercoverage rather than vacuity nearer `ν=1` — an open question
  about the interaction between the Hill estimator's own finite-sample behavior and how close
  `α_L` sits to the `α_L>1` cutoff used by the envelope formula.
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
- **An earlier version of this note claimed the construction "fails safe" (vacuity, not silent
  undercoverage) under any realistic Student-t deviation from its hypothesis — this was WRONG
  (§4.4) and is retracted, not just softened.** The corrected picture is genuinely mixed: clean
  through `ν\gtrsim1.1$–$1.2`, a real silent-undercoverage failure region near `ν\approx1.0$–
  $1.05`. The general lesson — that a semi-parametric construction like this one can look robust
  to "natural" misspecification right up until it doesn't, with no visible warning sign in the
  coverage number itself until the sample size at the boundary is large enough to resolve it — is
  arguably more important than the specific `ν` values found here, and should be treated as the
  default expectation for constructions of this kind, not a one-off surprise.
- **Three (not two) implementation bugs in this attempt, and the pattern behind them, worth
  naming explicitly.** All three were caught by manual scrutiny of a suspicious-looking result
  (a negative Wasserstein distance; a contamination experiment that implausibly showed no effect;
  and, for the third, only by an *independent* verifier re-deriving the relevant tail constant
  from scratch rather than trusting a comment that had only ever been checked at one value of
  `ν`) — **not by any automated invariant catching it first**, and the third was not caught by
  this attempt's own process at all. This is a real, recurring process gap across this round: a
  numerical claim validated at a single, convenient parameter value (`ν=2.5`) was silently
  extrapolated to a regime (`ν\to1`) where the same claim's own justification (*"astronomically
  small"*) no longer held, and this happened even after two earlier bugs in the same file had
  already been found and fixed. `self_check()` now validates the tail-constant formula and the
  resulting `G()` across the *entire* `ν` range actually used in the experiments, not one value —
  the general fix is "validate self-checks across the full parameter grid a claim will be used
  on," not "add one more specific guard."
- **The `k`/threshold choice embodies an unresolved bias-variance tradeoff**, made explicit but
  not optimized here (§4.4's `k`-sensitivity sweep varies it, but no principled selection rule —
  e.g. an adaptive Hill-plot-style procedure — was built or tested).

---

## 7. Reproduction

```
cd research/problem20_heavy_tailed_dro_radius
python p20_attempt2_data_driven_envelope.py    # self-checks (7 sub-checks) + all 5 experiments, ~3 min
```

Output: `results/p20_attempt2_data_driven_envelope.json`. No external network calls. Depends
only on `numpy` and `scipy` (`scipy.stats`, `scipy.integrate`, `scipy.special`), same environment
as attempt 1's scripts.
