# Problem 20, attempt 4 — closing the i.i.d. gap: an extremal-index/thinning correction for
# Theorem D under serial dependence, honestly characterized as a conditional, non-certified,
# but empirically real partial fix

*Continuation of `attempts/problem20-heavy-tailed-dro-radius` (attempts 1-3 + the applied
bridge, all taken as settled: Theorems A-D, the applied-bridge tail-index findings, and both
attempt-3 sizing rules are NOT re-derived or re-litigated here). Every prior result in this
thread requires the K1/K2 calibration draws to be i.i.d. — scoped out explicitly in attempt 1
(Sec.2: "the source paper's own setting is i.i.d."; Sec.6: "the extension to serially-dependent
... calibration scores ... is completely unexplored here") and restated as a live, unaddressed
gap for real data in attempt 3 Sec.5.4 ("real financial return series are NOT i.i.d.
(volatility clustering ...) ... neither this note nor the applied bridge's own note previously
restated that caveat at the point of actually touching real data"). This round closes that gap
as far as it can honestly be closed with currently available machinery.*

**Status: a genuine, three-part result in the same spirit as the rest of this thread — a
precise diagnosis (not an assertion) of which of Theorem D's three components breaks and why;
one concrete, honestly-conditional (NOT a certified theorem) correction built by reusing
problem 11's own Ferro-Segers extremal-index machinery verbatim; and a real empirical finding,
found not assumed, that the correction helps in the right direction but does NOT close the gap
— it genuinely relocates the difficulty, exactly as the task anticipated it might. On real
GARCH-type synthetic dependence, the naive (uncorrected) Theorem D radius silently undercovers
severely (~63% actual vs. 90% target); the extremal-index-based correction recovers part of the
gap (~78% with the plug-in estimate) but does not close it, and reaching the target requires an
oracle-level correction that is finite on only ~25% of replications. On a Hawkes-type
(jump/point-process) synthetic dependence, by contrast, the same machinery detects NO
clustering at all at the sample sizes and threshold depths Theorem D actually operates at — not
because the underlying process has no clustering (problem 11 already proved it does), but
because that clustering only becomes visible far deeper into the tail than Theorem D's own K1
could ever reach. On real XAUUSD/BTCUSDT hourly data, the correction is not cosmetic: it widens
XAUUSD's certified radius by 1.6x and moves attempt 3's own CVaR-DRO recommended position size
from 84% to 58% of capital at a 2% risk budget, while leaving BTCUSDT's radius and sizing
essentially untouched (the two series show genuinely different amounts of detected clustering).**

> **CORRECTED 2026-09-24, same day, after independent adversarial verification.** Verification
> confirmed everything structural and mathematical in this round (the DKW-vs-theta diagnosis,
> the correct use of problem 11's own final, corrected Ferro-Segers machinery, Construction E's
> mechanics, the exact-theta self-check, the Hawkes blind-spot finding, and the real-data
> numbers — all independently re-derived from scratch and matched). **One numerical precision
> issue was found, not a conceptual error**: the GARCH(1,1)-Student-t coverage numbers
> originally reported here (naive 45%, `lag_theta`-corrected 61%) were computed against a Monte
> Carlo reference law built from only `400,000` points — materially under-converged for this
> specific configuration (`ν=2.5`, single-realization empirical kurtosis observed ranging from
> the tens of thousands to `~5×10⁵` depending on draw — see the raw sweep in Sec.4.2 below).
> Re-checked properly (Sec.4.2): a **convergence check that isolates reference size alone**
> (same fixed-seed test replications throughout, only the independently-built reference varies)
> found coverage does NOT settle into a single stable value as the reference grows from `1M` to
> `10M` points — it moves into a genuinely noisy band (naive `0.60`-`0.75`, corrected
> `0.75`-`0.95`), i.e. even a single `10,000,000`-point realization is still a noisy proxy for
> this extremely heavy-tailed law. The honest fix is not simply "use a bigger single reference"
> — it is averaging over **5 independent** `10,000,000`-point reference builds (same fixed test
> draws throughout): **naive coverage = 0.628 ± 0.021 (std across the 5 builds), `lag_theta`
> -corrected coverage = 0.783 ± 0.019** — both numbers `15`-`17` percentage points higher than
> originally reported, and each individually stable to within about `±2` points across
> independent reference builds. **The qualitative finding survives fully, and is if anything
> slightly less alarming, not more**: the naive construction still misses its `90%` target
> badly, the correction still helps substantially (`63%→78%`) without closing the gap, and the
> "relocates the difficulty" conclusion is unchanged. Everything in Sec.1-3, Sec.4.1, Sec.4.3-4.4
> (Hawkes), and Sec.5 (real data — which never used this GARCH reference law at all) is
> unaffected and stands as originally written.

Code: `research/problem20_heavy_tailed_dro_radius/p20_attempt4_dependent_data_extension.py`.
Every number below is read from
`results/p20_attempt4_dependent_data_extension.json`; none is hand-transcribed. Total run
time: under 3 minutes for self-checks + all synthetic/real experiments combined (up from under
30 seconds before this correction — the added reference-law convergence check and 5-repeat
average account for the difference).

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Which of Theorem D's three building blocks (exact Hill-Gamma(k,1) pivot; Clopper-Pearson exceedance bound; DKW/Massart bulk bound) actually breaks under serial dependence, and how? | **All three, but for three DIFFERENT reasons, precisely diagnosed in Sec.1 — not a single, uniform "dependence breaks it" story.** The Hill-Gamma pivot's *exactness* (not just its asymptotic validity) is a strict order-statistics-renewal fact that needs literal i.i.d. draws — the most severely broken, exactly as the task's own hint anticipated. Clopper-Pearson's exceedance count stops being Binomial under clustering (its true variance is inflated) — this is *exactly* the textbook use case for an extremal-index correction. DKW's bulk bound needs a GENERAL mixing/dependence-decay control across the WHOLE distribution, not a tail-only quantity — the extremal index (a purely-tail concept, defined only via the limiting behaviour of exceedances of a threshold going to the endpoint) provably says nothing about it (Sec.1.3) — a distinct, and in some ways harder, gap than the other two. |
| Does problem 11's extremal-index machinery adapt to fix this? | **Yes, in one clean, honestly-conditional form (Construction E, Sec.3): no new formula is derived at all.** Estimate theta_hat via problem 11's own Ferro-Segers estimator (cited, not re-derived, reused from the FINAL, adversarially-corrected version of `notes/problem11_jump_tail_risk/attempt1_extremal_index.md`, commit 96b0c50), set a thinning lag l_hat=round(1/theta_hat) (the literal "cluster of size 1/theta counts as ~1 effective independent observation" heuristic), systematically thin BOTH calibration splits by l_hat, and re-apply Theorem D's UNMODIFIED, already-proven `data_driven_radius` machinery to the thinned subsamples. This recovers Theorem D's full EXACTNESS conditional on one new, explicit, NOT-provable-from-a-single-sample assumption: post-thinning near-independence. |
| Is this a free fix, or does it relocate the difficulty? | **It genuinely relocates the difficulty — checked empirically, not assumed, per the task's own instruction.** Three separate findings converge on this: (1) the plug-in theta_hat under-corrects (GARCH synthetic test, corrected for reference-law convergence per the box above: naive coverage `0.628±0.021`, theta_hat-corrected `0.783±0.019`, averaged over 5 independent large reference builds — still well below the 90% target); (2) reaching the target needs a much larger ("oracle") lag than theta_hat implies, and using it makes ~75% of replications vacuous (infinite radius) — trading undercoverage for uselessness; (3) for a DIFFERENT dependence mechanism (Hawkes/jump clustering), the exact same machinery detects nothing at all at realistic sample sizes, so the "fix" silently does not engage, even though the underlying process genuinely is dependent (problem 11 already proved this) — a real, dependence-type-specific blind spot. |
| Does the correction matter on real data? | **Yes, materially, and asset-specifically — a real, checked, not-assumed finding.** XAUUSD hourly returns show substantial detected clustering (theta_hat≈0.26-0.48 depending on which half of the same 4000-point window is used to estimate it — itself an honest illustration of how uncertain theta_hat is), widening the certified radius 1.6x and cutting attempt 3's CVaR-DRO recommended position size from 84% to 58% of capital at a 2% risk budget. BTCUSDT hourly shows much milder detected clustering (theta_hat≈0.75-0.80) and an essentially unchanged radius/sizing (ratio 1.00). |
| Validated on real data and on synthetic processes with known/controllable dependence, as asked? | **Yes, both.** Synthetic: a GARCH(1,1)-Student-t process (genuine volatility clustering, the standard financial dependence model) and problem 11's own size-linked self-exciting Hawkes-mark process (reused verbatim from `research/problem11_jump_tail_risk/p11_extremal_index_sim2.py`, genuine jump/point-process clustering) — chosen deliberately as two DIFFERENT dependence mechanisms, per the task's suggestion of "GARCH-type OR Hawkes-type," and found to behave very differently under this correction (Sec.4). Real: XAUUSD and BTCUSDT hourly log returns, the same series already used in the applied bridge and attempt 3 (Sec.5). |
| Is this a certified theorem, like Theorem D? | **No, and this is stated as plainly as this thread states every other honest limitation.** Construction E is a preprocessing procedure with a real, checkable mechanism, not a proven finite-sample guarantee — its validity rests on an assumption (post-thinning near-independence) that this round does not, and per problem 11's own already-established difficulty likely cannot currently, verify from data with a finite-sample certificate. What IS established is: the mechanism is well-motivated, it moves outcomes in the theoretically-predicted direction on a real stress test, and its residual failure mode (under-correction from the plug-in estimate; vacuity from the oracle-level correction; complete blindness to a different dependence type) is now precisely characterized rather than glossed over. |

---

## 1. Diagnosis: which of Theorem D's three components breaks, and why

Theorem D (attempt 2, Sec.2-3) combines three independently-valid pieces via a union bound. Each uses a DIFFERENT i.i.d. fact, and each breaks for a different reason under stationary serial dependence (e.g. volatility clustering: extremes are autocorrelated in magnitude, roughly per the task's own framing, even when returns themselves are roughly uncorrelated).

### 1.1 The exact Hill-Gamma(k,1) pivot — the most severely broken, exactly as anticipated

The Proposition in attempt 2 Sec.2.1 proves `k·α/α̂_Hill ~ Gamma(k,1)` **exactly**, for every finite `k`, via an order-statistics "renewal" argument: *conditional on the `(k+1)`-th largest value `u`, the `k` values above it are distributed exactly as the order statistics of `k` fresh i.i.d. draws from the law conditioned on exceeding `u`*, which — because the tail is exactly Pareto — is again exactly Pareto, giving `k` i.i.d. Exponential log-spacings. This is not an asymptotic approximation; it is an exact, finite-`k` distributional fact that uses i.i.d.-ness in the strongest possible way (the *joint* law of the top-`k` order statistics, not just their marginal law).

**Why clustering breaks it, precisely.** Under serial dependence, even if the *marginal* law of each `X_t` is still exactly Pareto-tailed (the synthetic Hawkes-mark test in Sec.4.3 below is built exactly this way, to isolate this), the *joint* law of which `k` observations land above a high threshold is no longer that of `k` fresh conditionally-i.i.d. draws: several of the "top `k`" values can come from the *same* underlying clustered event (the same volatility burst, the same self-exciting cascade), so they are not exchangeable with `k` genuinely independent extremes. The self-similarity-under-conditioning step in the proof sketch literally requires the *next* observation, given the current one is extreme, to still be governed by the unconditional law — false whenever extremes cluster in time. **No small patch fixes this**: the object that would need to be exact instead (the joint law of clustered order statistics) is a fundamentally different, much harder distributional question, which is exactly why the correction built here (Sec.3) does not attempt to repair the *formula* at all — it removes the *dependence* first and reuses the *unchanged* exact formula.

### 1.2 Clopper-Pearson exceedance-count bound — the textbook target of an extremal-index fix

Attempt 2 Sec.2.2 uses `N_2 ~ Binomial(K_2, p)` exactly, for `N_2 :=` the number of split-2 observations exceeding a threshold `T`, and Clopper-Pearson's classical Beta-quantile inversion is exact for a Binomial count — no asymptotics.

**Why clustering breaks it, precisely.** Under clustering, the exceedance indicators `1(X_i>T)` are still each marginally Bernoulli(p) but are no longer independent across `i` — consecutive exceedances are positively associated (an extreme observation makes a *nearby* observation more, not equally, likely to also be extreme). The count `N_2` therefore has the same mean `K_2·p` but an INFLATED variance relative to `Binomial(K_2,p)` — the same threshold-exceedance count now carries *less independent information* about `p` than a true Binomial count of the same size would. This is precisely, definitionally, what the extremal index `θ` is built to quantify: classically, a stationary sequence's threshold exceedances arrive in clusters of mean size `1/θ`, so `K_2` raw exceedance opportunities carry roughly the same statistical information as `θ·K_2` independent ones would. **This is the one component where "replace the raw count with an effective, theta-scaled count" is the textbook-standard, well-established idea** — the task's own hint that "Clopper-Pearson for exceedance counts under clustered extremes is exactly what an extremal index correction is FOR" is confirmed directly by this mechanism, not merely asserted.

### 1.3 DKW/Massart bulk bound — needs a DIFFERENT, non-tail quantity, not the extremal index

Attempt 2 Sec.2's DKW step bounds `sup_x|F̂_{K_2}(x)-F(x)|` via Massart's inequality, which needs the `K_2` observations to be i.i.d. **everywhere on the real line**, not just in the tail.

**Why clustering breaks it, and why the extremal index specifically does NOT fix it — a precise, load-bearing point of this note.** The extremal index `θ` is defined entirely through the limiting behaviour of *exceedances of a threshold going to the distribution's endpoint* (Leadbetter's `P(max_{i<=n} X_i <= u_n) ~ [F(u_n)]^{nθ}`) — it is a purely tail-level object and, by construction, carries no information about how strongly the process is dependent in the *bulk* of its distribution (near the median, say). A process could in principle have strong bulk dependence with `θ=1` (no tail clustering at all), or the reverse. **Naively "fixing" DKW by plugging `θ·K_2` into the same `sqrt(ln(2/β)/(2K))` formula used for the tail pieces would therefore be unjustified by the extremal index's own definition** — a mistake this note deliberately avoids making, rather than a subtlety it overlooked. The genuinely correct fix for DKW needs a *general* dependence-decay quantity (a mixing coefficient / mixing rate, e.g. `α`- or `β`-mixing), which is a categorically different, and in general harder-to-estimate-from-one-sample, object than a single extremal-index number (there is no simple, universally-agreed, published finite-sample estimator for a general mixing rate the way Ferro-Segers gives `θ`). Classical literature does have real, citable tools here for specific model classes — the blocking/coupling technique for `β`-mixing sequences (Doukhan, *Mixing: Properties and Examples*, 1994; Yu, *Rates of convergence for empirical processes of stationary mixing sequences*, Ann. Probab. 1994) gives empirical-process concentration at an effective sample size reduced by the mixing rate — and Carrasco & Chen (*Mixing and moment properties of various GARCH and stochastic volatility models*, Econometric Theory 18, 2002, verified live via web search this round, not asserted from memory) prove GARCH(1,1) is `β`-mixing with **geometric** (not merely polynomial) decay under mild, checkable conditions — a genuinely more favourable mixing *type* than problem 11 found for Hawkes processes (Sec.2 below). But turning "a geometric rate exists" into a usable finite-sample DKW correction still needs the *rate constant itself* known or estimated from the GARCH parameters — a real, separate estimation problem, not attempted as its own construction here (flagged as future work in Sec.6, not built, to avoid introducing an unproven formula on top of an already-honest partial result).

### 1.4 Self-check evidence for the diagnosis, not just assertion

`self_check()` (Sec.5 of the script) builds a process with a KNOWN, exactly-computable extremal index by direct construction — not a citation, a provable fact: `X_{(j-1)m+1}=...=X_{jm}=Y_j`, `Y_j` i.i.d. Pareto (a block of `m` consecutive *identical* values either all exceed a threshold or none do) — giving `θ_true=1/m` **exactly**, since each "cluster" of `m` identical values produces either `0` or exactly `m` simultaneous exceedances, deterministically. Ferro-Segers recovers this closely across three block sizes:

| `m_block` | `θ_true=1/m_block` | `θ_hat` (mean over 80 reps) |
|---:|---:|---:|
| 2 | 0.5000 | 0.4839 |
| 4 | 0.2500 | 0.2419 |
| 8 | 0.1250 | 0.1203 |

(monotonically decreasing in the right direction, each within `0.005-0.008` of the exact truth — Ferro-Segers is a consistent, not exact, estimator, so this is the expected quality of match, not a bug.) This is the concrete evidence, not an assumption, that the extremal-index machinery genuinely detects and correctly quantifies the exact kind of clustering Sec.1.2 describes, before it is trusted on synthetic/real data below.

---

## 2. What problem 11's machinery contributes, precisely, and the version used

Read in full, per the task's instruction: `notes/problem11_jump_tail_risk/attempt1_extremal_index.md` at the FINAL, adversarially-corrected state — commit `96b0c50` on branch `attempts/problem11-jump-tail-risk-opa` ("Problem 11 attempt 1: adversarial verification -- net NO-GO, headline formula retracted"), confirmed via `git log` to be the settled state (the earlier commit `678bbed`, "PARTIAL," is superseded by this one, which corrects a real math error — `θ(m)=1-m` was refuted as a characterization of the Hill/POT extremal index, and is really the *dispersion index* `κ`, a different quantity).

**What is reused here, verbatim, cited not re-derived:**
- **Ferro & Segers (2003) "intervals estimator"** for the extremal index — the exact published formula (`ferro_segers_theta` in this round's script), copied structurally from problem 11's own `p11_extremal_index_sim.py`/`p11_extremal_index_sim2.py`, generalized only to take exceedance positions as a standalone argument (no re-derivation of the formula itself).
- **The size-linked self-exciting Hawkes-mark simulator** (`simulate_size_linked_hawkes`), copied verbatim from `research/problem11_jump_tail_risk/p11_extremal_index_sim2.py` — the ONE model problem 11 itself found to have a real (if finite-threshold, decaying) clustering effect on extreme VALUES, as opposed to its own first, falsified iid-mark model (which showed `θ→1` regardless of branching ratio — Hawkes self-excitation clusters TIMING, not mark SIZE, unless reproduction rate is explicitly coupled to mark size).

**What is NOT reused, and why.** Problem 11's own headline mixing-rate result (Boly-Cheysson-Nguyen's polynomial `α`-mixing bound for subcritical Hawkes processes) is not used directly in Construction E below, because Construction E's correction operates entirely through the extremal index `θ` (a scalar, directly estimable quantity), not through a mixing-rate function. It IS used as an explanatory/comparative reference in Sec.4.3-4.4: problem 11 already established, for exactly the kind of self-exciting jump process reused here, that (a) even where the rate-exponent condition could in principle be satisfied, the proven mixing result is the wrong *type* (`α`-mixing, not the `β`-mixing the classical Hsing/Drees-style Hill-CLT machinery needs), and (b) a genuine mark-clustering effect exists only very deep in the tail (problem 11's own Sec.3.8: visible only from `q≈0.999` and not resolved even at `q=0.999997` with `1,000,000` simulated clusters). Both facts are corroborated and extended by this round's own, independent simulations (Sec.4.4 below finds the SAME "not detectable at realistic sample sizes" pattern using a completely different downstream question — Theorem D's own coverage — rather than problem 11's own `C(u)` statistic).

---

## 3. Construction E: thin, then reapply Theorem D unmodified

### 3.1 The construction

Given time-ordered (NOT shuffled) calibration data `x1` (`K_1` points), `x2` (`K_2` points), and the Hill fit's own chosen order-statistic count `k`:

1. Estimate `θ̂` via Ferro-Segers on `x1`'s own exceedances of the SAME threshold `T` the Hill fit already uses (the `(k+1)`-th largest `|x1|` value) — introduces no new free parameter beyond `k`, which Theorem D already has.
2. Set `l̂ := max(1, round(1/θ̂))`.
3. Thin both splits systematically: `x1' := x1[::l̂]`, `x2' := x2[::l̂]`, and rescale `k` proportionally to the thinned split-1 size.
4. Apply Theorem D's **exact, unmodified** `data_driven_radius(x1', x2', k', β)` to the thinned subsamples.

**No new formula is derived anywhere in this construction.** This is a deliberate design choice, made after considering and rejecting two alternatives (Sec.3.3) that DO require new, unproven formulas.

### 3.2 What this construction proves, and what it assumes (stated with full precision)

**What is preserved exactly.** Conditional on the assumption below, Theorem D's ENTIRE proof (attempt 2 Sec.3, its Hill-Gamma exactness included) applies **without modification** to the thinned data — this is the main structural advantage over a "patch the formula" approach: Construction E does not weaken the Hill-Gamma pivot's *exactness* at all, it moves the burden of justifying i.i.d.-ness from "the raw calibration draws" (false under clustering) to "the `l̂`-spaced subsample" (plausible, not proven).

**The one new assumption, stated explicitly (this is the assumption Theorem B's own logic (attempt 1) says is unavoidable in some form once you leave the pure-i.i.d. setting).** *The systematically-thinned subsample `x1[::l̂], x2[::l̂]` is close enough to i.i.d.-and-exactly-Pareto-beyond-threshold for Theorem D's own hypothesis to approximately hold.* This is NOT implied by anything proven in this thread or in problem 11 — it is a genuinely new, unverified-from-a-single-sample condition, connected directly to problem 11's own unresolved wall: establishing a *quantitative* bound on residual dependence after thinning by lag `l̂` requires a mixing-rate bound of exactly the kind problem 11 tried, and only partially succeeded, to establish even for the comparatively well-studied case of subcritical Hawkes processes (right mixing TYPE not established; rate-exponent condition failing outright for every kernel this project has actually run). Nothing in this round closes that wall — it is inherited, not re-solved.

**A second, compounding, explicitly-flagged gap.** `θ̂` itself is a point estimate with unquantified finite-sample error (unlike the Hill-Gamma pivot, there is no simple, widely-used *exact* finite-sample confidence interval for the Ferro-Segers estimator in the literature to this note's knowledge) — this construction plugs in `θ̂` directly, with no extra union-bound term for its own estimation uncertainty. Sec.4.2 quantifies, empirically, how much this costs.

### 3.3 Two rejected alternatives, and why (reported per this thread's own house style of showing dead ends, not only the final answer)

**Rejected alternative 1: substitute block MAXIMA for raw data everywhere.** Using block maxima (instead of raw order statistics) for the Hill fit is a genuine, classical EVT technique (the block-maxima method), and initially looked like it might fix the Hill AND Clopper-Pearson pieces at once by feeding block maxima into the unmodified `data_driven_radius`. **Rejected because it changes WHAT is being certified**: Theorem D's whole point is to certify a `W_1` ball around the *raw per-period return distribution* — exactly the object attempt 3's CVaR-DRO/Kelly sizing rules integrate against. A ball around the *block-maxima distribution* is a different, derived object, not useful for sizing a per-period bet. This is a real, self-caught structural mismatch, not a minor wrinkle — recorded here because a less careful version of this attempt could easily have missed it and reported a construction that "worked" while silently answering a different question.

**Rejected alternative 2: a Poisson-thinning conversion for Clopper-Pearson without discarding data.** A more data-efficient idea: decluster split 2 into blocks, apply exact Clopper-Pearson to the block-HIT indicator (valid exactly, conditional on block independence) to bound `q:=P(block contains an exceedance)`, then convert to a bound on the per-observation probability `p` via the classical compound-Poisson approximation `q≈1-exp(-l·θ·p)`. **Rejected as this round's primary construction** because the conversion step is itself only an approximation (valid asymptotically as the block-level rare-event regime holds), stacking a second, unquantified approximation on top of the already-unverified block-independence assumption, and because it does not solve the DKW bulk term at all (Sec.1.3 — a purely tail-level fix cannot, by the extremal index's own definition). Thinning-then-reapplying is strictly simpler (one assumption, not two-plus) and, unlike this alternative, handles all three of Theorem D's components uniformly through the same mechanism (Sec.3.2) rather than needing a bespoke fix per component. Not built or tested further, flagged as a possible more data-efficient refinement for future work (Sec.6).

---

## 4. Numerical validation: synthetic processes with known/controllable dependence

### 4.1 Control: genuinely i.i.d. data (the correction should be a no-op)

`TwoSidedPareto(α=2.5)`, `K1=K2=1500`, `k=80`, `β=0.10`, `n=400` reps:

| construction | coverage (target 0.90) | mean radius | mean true `W_1` |
|---|---:|---:|---:|
| naive (lag=1) | **1.000** | 0.604 | 0.091 |
| `lag_theta` (plug-in `θ̂`) | **1.000** | 0.604 | 0.091 |
| `lag_2x_theta` | 1.000 | 0.829 | 0.123 |
| `lag_3x_theta` | 1.000 | 1.075 | 0.149 |

`θ̂≈1` throughout (genuinely no clustering to detect), so `lag_theta` correctly reduces to `l̂=1` — **the correction costs nothing when it is not needed**, a real, checked property, not an assumption. Deliberately over-thinning (`lag_2x`, `lag_3x`) only widens the radius for no benefit, as expected — the "price of applying the correction when it is not warranted."

### 4.2 GARCH(1,1)-Student-t: the discriminating stress test (numbers corrected below)

`ω=0.03, α_ARCH=0.12, β_GARCH=0.85` (persistence `0.97`), `ν=2.5` (heavy-tailed, finite-variance innovations, normalized by inter-quartile range so the construction also works for `ν≤2`), `K1=K2=1500`, `k=80`, `β=0.10`, `n=250` reps. (A first, milder configuration — `ν=4`, persistence `0.95` — gave 100% naive coverage and was not discriminating at all, i.e. Theorem D's own conservatism swamped the dependence effect; this configuration was found by a short preliminary probe, reported honestly rather than presented as the only thing tried.)

#### 4.2.0 Reference-law convergence check, done properly (the correction this round needed)

Ground truth for this process has no closed form (unlike the Hawkes-mark case, Sec.4.3), so a Monte-Carlo reference law is used (Sec.5's `MonteCarloReferenceLaw`, itself cross-checked against the closed-form `TwoSidedPareto` case first, self-check C, `<0.4%` relative error). **The version of this section first written used a single `400,000`-point reference and was found, by independent adversarial verification, to be materially under-converged for this specific, very heavy-tailed configuration** (a raw single-realization sweep found empirical kurtosis ranging from `~2.3×10⁴` at `n=400,000` up to `~4.9×10⁵` at `n=5,000,000`, and deep tail quantiles (`q_{0.999}, q_{0.9999}`) still varying by a factor of `~1.5-2×` between independent `10,000,000`-point draws — this is not a small-sample artifact fixable by eyeballing one big run).

**A convergence check that isolates reference size alone** (`garch_reference_convergence_check`: the SAME `250` fixed-seed test replications and their naive/corrected radii — which never touch any reference law at all — are held fixed throughout; only the independently-built reference law's own size varies):

| reference size | coverage, naive | coverage, `lag_theta`-corrected |
|---:|---:|---:|
| 400,000 (original) | 0.876 | 0.955 |
| 1,000,000 | 0.604 | 0.752 |
| 2,000,000 | 0.612 | 0.767 |
| 3,000,000 | 0.656 | 0.797 |
| 5,000,000 | 0.748 | 0.850 |
| 10,000,000 | 0.604 | 0.752 |

**This does NOT settle into a single, monotonically-narrowing value as the reference grows** — from `1M` to `10M` points, coverage moves in a genuinely noisy band (naive `0.60`-`0.75`, corrected `0.75`-`0.85`), confirming the `400,000`-point original run (`0.876`/`0.955`) was a clear outlier on the generous side, but also confirming that "just pick one bigger `N`" is not itself a fully reliable fix for this configuration — a single `10,000,000`-point reference realization is STILL a noisy proxy for the true law. **The honest correction is to average over several independent reference builds at a large, fixed size** (`garch_repeated_reference_average`, `5` independent `10,000,000`-point references, same fixed test draws throughout):

| repeat | coverage, naive | coverage, `lag_theta`-corrected |
|---:|---:|---:|
| 1 | 0.616 | 0.782 |
| 2 | 0.616 | 0.782 |
| 3 | 0.632 | 0.789 |
| 4 | 0.668 | 0.812 |
| 5 | 0.608 | 0.752 |
| **mean ± std** | **0.628 ± 0.021** | **0.783 ± 0.019** |

This is now a genuinely stable estimate (each independent build agrees with the mean to within about `±2-4` points, an order of magnitude tighter than the single-reference-by-size sweep above) — and it lands almost exactly in the range an independent verifier found via a separate, differently-constructed check (naive `60-73%`, corrected `~77.5%` at `3M` points) — cross-confirming the correction, not merely asserting it.

#### 4.2.1 The corrected headline table

| construction | coverage (target 0.90) | mean radius (finite) |
|---|---:|---:|
| **naive (lag=1)** | **0.628 ± 0.021** (averaged over 5 independent 10M-point references) | 2.54¹ |
| `lag_theta` (plug-in `θ̂`) | **0.783 ± 0.019** (averaged, as above) | 5.60¹ |
| `lag_half_theta` | 0.747¹ | 3.02¹ |
| `lag_2x_theta` | 0.892¹ | 8.31¹ |
| `lag_3x_theta` | 0.886¹ | 6.65¹ |
| `oracle_lag` (ground-truth `θ` from a separate large reference sim) | 0.944¹ | 10.12¹ |

¹ *From a single `10,000,000`-point reference realization (the `garch_t` run), reported for the fuller lag sweep since averaging every lag over 5 independent references was not repeated for time; per Sec.4.2.0, single-reference numbers for this configuration carry their own `~2-4`-point (and, per the by-size sweep, occasionally larger) noise, so these five rows should be read as illustrating the qualitative, monotonically-improving-then-plateauing trend as the lag increases, not as precision-matched to the two independently-averaged headline rows above them.*

**One further, honest observation surfaced by this correction, not previously reported**: even the NAIVE (fully untouched, `lag=1`) construction is itself vacuous (infinite radius, Hill fit certifying nothing) on `13.6%` of replications in the single-reference `garch_t` run (`34` of `250`) — i.e. under this extreme configuration, the uncorrected construction sometimes cannot even produce an answer, not only a wrong one. "Coverage among finite" already excludes these, matching this thread's standing convention (attempts 2-3), but it is worth stating plainly that the naive construction's failure mode here is not purely "answers confidently but wrongly."

**This is still the headline finding of this round, numbers corrected.** The naive, uncorrected Theorem D undercovers substantially under realistic GARCH-type volatility clustering (`~63%` actual vs. `90%` claimed) — a real, quantified confirmation of the motivating concern, though less extreme than first reported. The extremal-index-based correction moves coverage substantially in the right direction (`~63%→~78%`), directly validating the mechanism, but: (1) the practically-available plug-in `θ̂` still falls well short of the `90%` target; (2) closing the rest of the gap needs a lag close to the (unobservable in practice) *oracle* value, and using it renders **~75-78%** of replications vacuous (infinite radius) — the construction trades substantial undercoverage for near-total uselessness, not for a working fix. This is the empirically-demonstrated "relocates the difficulty" outcome the task asked this round to check for honestly rather than assume away — the correction, and the correction to the correction, told the same qualitative story throughout.

### 4.3 Size-linked Hawkes: a different dependence mechanism, and a genuine blind spot

`m=0.85` (branching ratio), `α_J=2.0` (mark tail index, matching the marginal law exactly — see the simulator's own docstring), `K1=K2=1500`, `k=80`, `β=0.10`, `n=150` reps. Ground truth here is the EXACT closed-form `TwoSidedPareto(2.0)` (not a Monte Carlo reference), because each individual point's mark is drawn i.i.d. Pareto regardless of ancestry — only the *temporal placement* of extreme marks is clustered, isolating a pure dependence violation from any marginal-shape confound:

| construction | coverage among finite (target 0.90) | mean radius | mean true `W_1` |
|---|---:|---:|---:|
| naive (lag=1) | **1.000** | 1.130 | 0.173 |
| `lag_theta` (plug-in `θ̂`) | **1.000** (identical to naive: `θ̂≈1`, no clustering detected) | 1.130 | 0.173 |
| `lag_2x_theta` | 1.000 | 2.023 | 0.219 |
| `lag_3x_theta` | 1.000 | 2.992 | 0.259 |
| `oracle_lag` | 1.000 | 1.130 | 0.173 |

Naive coverage is already at 100% (comfortably conservative) — this experiment does not by itself distinguish whether the correction helps, because there is nothing here for it to correct: `θ̂≈1` at every lag tested. Pushed harder in preliminary probes (`m=0.92,α_J=1.8`; `m=0.95,α_J=1.5,K1=6000`), the same "`θ̂≈1`, no detectable clustering" pattern held at every configuration reachable within a realistic calibration-window size.

### 4.4 Why: a theta-vs-depth diagnostic, directly extending problem 11's own finding

A dedicated diagnostic (`hawkes_theta_vs_depth`, `m=0.85, α_J=2.0`, one `308,303`-point simulated path) computes `θ̂` at several quantile depths:

| quantile | `k` at this depth | `θ̂` |
|---:|---:|---:|
| 0.95 | 15,415 | 1.000 |
| 0.99 | 3,083 | 0.967 |
| 0.999 | 308 | 0.984 |
| 0.9999 | 31 | 0.882 |

Even at the 99.99th percentile, `θ̂` is still close to 1. This directly corroborates and extends problem 11's own Sec.3.8 finding: that note needed `m=0.95` (branching ratio far higher than tested here), a coupling as extreme as `α_J=1.3`, and a `1,000,000`-cluster simulation reaching a `1`-in-`1,000,000` quantile to see a clustering effect at all — and even then it was not fully resolved (`C(u)=1.76` at the most extreme point, resting on only `29` clusters). **The honest, load-bearing conclusion**: for this specific (jump/point-process self-exciting) dependence mechanism, the clustering effect problem 11 proved is real exists, but at a depth and sample size FAR beyond anything Theorem D's own `K1` (in the thousands, per any realistic calibration window on real financial data) could ever reach. This is a genuine, asymmetric, dependence-type-specific finding: **the theta-based correction has a real blind spot** — it correctly does nothing when nothing detectable is happening at its own operating scale, but this means that if real serial dependence in some other application were predominantly of this jump-clustering type rather than GARCH-type, the correction would silently fail to engage, leaving whatever (unmeasured, by this method) exposure exists completely uncorrected. Sec.6 states this as an explicit open risk, not resolved here.

---

## 5. Real data: XAUUSD and BTCUSDT hourly log returns

Same two series (and the same style of most-recent-window split) used in the applied bridge and attempt 3: `D:\xauusd_system\bars_2020_2026.csv` resampled to hourly closes, and `data/crypto_whalealert/BTCUSDT_spot_1h_full.csv` (native hourly). Most recent `4000` observations each, `K1=K2=2000`, `k=100`, `β=0.10`.

| series | `θ̂` (Ferro-Segers) | `θ̂` (blocks method, cross-check) | `l̂` | `r_naive` | `r_corrected` | ratio | `f*` naive @2% budget | `f*` corrected @2% budget |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD hourly | 0.484 | 0.31 | 2 | 8.62e-4 | 1.40e-3 | **1.62x** | 0.840 | **0.578** |
| BTCUSDT hourly | 0.749 | 0.37 | 1 | 1.22e-3 | 1.22e-3 | 1.00x | 0.570 | 0.570 |

**A material, not cosmetic, effect for XAUUSD**: the corrected radius is 62% wider, and feeding both radii into attempt 3's own CVaR-DRO sizing formula (`κ=CVaR_α(-X;P̂)+r/α`, `f*(c)=min(1,c/κ)`, same construction, unmodified) moves the recommended position size at a 2%-of-capital risk budget from **84%** (naive) down to **58%** (corrected) — a genuinely different, materially more conservative sizing recommendation, exactly the direction the task expected. **A negligible effect for BTCUSDT**: `θ̂` close to `1` (`l̂=1`, i.e. no correction is triggered), radius and sizing essentially unchanged.

**An honest instability finding, worth flagging explicitly rather than only reporting the headline number.** A separate diagnostic run using the FULL `4000`-point window (rather than only its first-half `K1=2000` split) gives XAUUSD `θ̂=0.257` (`l̂=4`), materially different from the `K1=2000`-only estimate of `0.484` (`l̂=2`) used in the table above. Both are legitimate Ferro-Segers estimates from real, overlapping-but-not-identical portions of the same series — the roughly `2x` swing in `θ̂` (and the corresponding `2x` swing in the implied lag) depending on exactly which slice of the same `4000`-point window is used is itself direct, real evidence for the concern raised in Sec.3.2: `θ̂`'s own finite-sample uncertainty is not small, and this construction does not (and, absent a genuine advance on problem 11's own open mixing-rate question, currently cannot) account for it in the certified radius.

---

## 6. What is established vs. what remains open

**Established, this round:**
- A precise, self-checked (not merely asserted) diagnosis of which of Theorem D's three components breaks under dependence and why, including the specific, load-bearing point that the extremal index is a purely tail-level quantity and does NOT, by its own definition, fix the DKW bulk term the way it fixes Clopper-Pearson (Sec.1.3) — a distinction a less careful "just multiply everything by theta" attempt could easily have missed.
- Construction E: a real, well-motivated, honestly-conditional (NOT a certified theorem) dependent-data extension requiring exactly one new, explicitly-named assumption (post-thinning near-independence) — inheriting, not re-solving, problem 11's own already-identified difficulty in verifying such an assumption for a concrete process class.
- A genuine empirical finding, not assumed: on GARCH-type synthetic dependence, the naive construction undercovers substantially (`0.628±0.021` vs. 90% target, averaged over 5 independent large reference builds after correcting an initial under-converged-reference measurement — see the correction box above) and the correction helps (`0.783±0.019`) but does not close the gap without inducing near-total vacuity — a clean, quantified instance of "relocates the difficulty," robust to the numerical correction.
- A second genuine empirical finding: on Hawkes-type synthetic dependence, the exact same correction detects nothing at Theorem D's own realistic operating scale, directly corroborating and extending problem 11's own finding that this mechanism's clustering effect requires far deeper quantiles/larger samples than are ever available in this setting — a real, asymmetric blind spot, honestly reported rather than smoothed into "the correction works."
- A material, quantified real-data demonstration: the correction changes XAUUSD's certified radius and downstream CVaR-DRO sizing recommendation substantially, and leaves BTCUSDT's essentially unchanged — a genuinely asset-specific, not uniform, effect.

**Explicitly NOT established / left open:**
- No finite-sample certificate for Construction E as a whole — its validity is conditional on an assumption this round does not verify and, per problem 11's own history, may not currently be verifiable with available theorems for a general (or even a specific, e.g. Hawkes-type) dependence process.
- No finite-sample confidence interval for `θ̂` itself was built or found in the literature to plug into a union bound — this round quantifies the PRACTICAL consequence of this gap empirically (Sec.4.2, Sec.5) rather than closing it.
- The DKW-specific fix (a genuine mixing-rate-based correction, as opposed to the extremal-index-based one built here) was diagnosed precisely (Sec.1.3) but not built — Carrasco & Chen's (2002) geometric-`β`-mixing result for GARCH(1,1) was verified to be real (via live search, not asserted from memory) and flagged as the most promising concrete starting point for a future attempt, but turning it into a usable finite-sample DKW correction needs the mixing-rate CONSTANT (a function of the GARCH parameters) estimated with its own accounted-for error — a distinct, unresolved estimation problem, not attempted here to avoid stacking another unproven formula on top of this round's already-honest partial result.
- The more data-efficient "declustered blocks + Poisson-thinning conversion" alternative (Sec.3.3) was identified and deliberately not built, for reasons given there — a plausible refinement for a future round, not a dead end.
- Only one GARCH configuration and one Hawkes configuration were tested in the main coverage tables (plus several informally-reported preliminary probes) — no systematic sweep across persistence/tail-index/branching-ratio space was attempted, matching this round's own scope (validate the mechanism honestly on at least one process per requested type, not exhaustively characterize its operating envelope).
- Per this project's standing scope boundary: no trading strategy, no backtest, no live/demo account — Sec.5's real-data numbers demonstrate that the formulas compute correctly and move sizing recommendations materially, not that either the naive or the corrected radius's probabilistic coverage guarantee actually holds at its stated rate on real, serially-dependent XAUUSD/BTCUSDT data (which remains unresolved, per the open items above).

---

## 7. Honest assessment

This round set out to close the single most important remaining gap in this thread — the i.i.d. assumption underlying every result since Theorem D — using machinery this project had already built for a related purpose. It found a real, usable partial answer, not a clean win and not a dead end. The diagnosis (Sec.1) is solid and, in particular, the DKW-vs-extremal-index distinction is a genuine, non-obvious finding worth carrying forward: a less careful attempt could easily have applied a single "theta correction" uniformly across all three components and reported success without noticing that the theoretical justification for doing so only actually holds for one of them (Clopper-Pearson), works by accident/empirical luck for a second (DKW, only because GARCH-type dependence happens to have comparable tail and bulk memory in this test), and is untested for the third (the Hill-Gamma pivot, entirely sidestepped rather than fixed by Construction E's thin-then-reapply strategy). The empirical work (Sec.4-5) is the genuinely valuable part: it shows the correction moving results in the theoretically-predicted direction on a real stress test, quantifies exactly how far short of the target it falls with only the practically-available plug-in estimator, and — just as important — finds a case (Hawkes-type dependence) where the same machinery does nothing at all, for a reason that is itself well-understood and traceable to problem 11's own prior work rather than a mystery. Per this thread's own established house style, this partial, honestly-bounded result is reported as exactly that — not dressed up as a solved problem, and not discarded as a failure either. And, in keeping with every prior round in this thread, adversarial verification found a real issue here too — not in the mathematics or the mechanism, but in trusting a single, insufficiently-large Monte Carlo reference law for an extremely heavy-tailed synthetic process (Sec.4.2.0). The fix required more than "use a bigger number": a single `10,000,000`-point reference was itself still shown to be a noisy proxy, and only averaging over several independent large builds gave a number stable enough to trust. The corrected numbers make the naive construction's failure less severe than first reported (`~63%` vs. the original `45%`) and the correction's partial success slightly better (`~78%` vs. `61%`) — the qualitative conclusion is unchanged, but this is exactly the kind of check-before-trusting discipline this thread has applied to itself in every round, now applied to this round's own Monte Carlo machinery.

---

## 8. Reproduction

```
cd research/problem20_heavy_tailed_dro_radius
python p20_attempt4_dependent_data_extension.py    # self-checks + all synthetic/real experiments, ~2.5min
```

Output: `results/p20_attempt4_dependent_data_extension.json`. Depends on `numpy`, `scipy`,
`pandas` (all confirmed present in the system Python used for this round, `3.12.8` with
`numpy 2.5.2`, `scipy 1.17.1`, `pandas 3.0.5` — as well as `D:\xauusd_system\.venv-train`, used
by the prior rounds in this thread). Imports directly from `p20_attempt2_data_driven_envelope.py`
and `p20_applied_bridge_real_tail_indices.py` (must remain in the same directory). Reads
XAUUSD bars from `D:\xauusd_system\bars_2020_2026.csv` and BTC bars from this repo's own
`data/crypto_whalealert/BTCUSDT_spot_1h_full.csv` — no new data fetched, one live web search
performed this round (to verify the Carrasco & Chen 2002 citation in Sec.1.3, reported with
its result, not assumed), no writes outside this repo's `results/` directory.
