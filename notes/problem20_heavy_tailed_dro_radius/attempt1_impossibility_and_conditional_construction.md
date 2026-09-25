# Problem 20 — A finite-sample, data-driven Wasserstein-DRO radius for heavy-tailed /
# unbounded reference distributions: an impossibility theorem, a matching conditional
# construction, and where problem 11's machinery does (and doesn't) help

*Branch `attempts/problem20-heavy-tailed-dro-radius` (from `survey/area11-financial-ml-theory`).
Written 2026-09-23, attacking `papers/market_dynamics_survey_area11.md`'s top-ranked candidate:
Long, Zhao, Mestres, Lindemann, Atanasov & Cortés, "A Unified Perspective on Conformal
Prediction and Wasserstein Distributionally Robust Optimization for Uncertainty
Quantification," arXiv:2608.29789 (fetched and read in full, not abstract-only — see §1),
Lemma 4.6's compact-support density-lower-bound hypothesis and the paper's own Section-7
open problem: "The value that certifies coverage depends on unknown properties of the
distribution... Data-driven and adaptive radii can help, but they require more than the K
calibration scores."*

**Status: a genuine, three-part result — one clean impossibility theorem sharper than the
survey's own framing (Theorem A), one general no-free-lunch theorem that directly and
rigorously confirms the paper's informally-stated open problem (Theorem B, the load-bearing
result of this note), and one honestly-scoped conditional positive construction (Theorem C)
that is numerically validated but does NOT fully satisfy the "no unverifiable constants"
part of the task as originally posed. No forcing: the headline finding is a proof that the
task's literal ask (fully data-driven, no extra assumption, non-vacuous) is impossible, not
a disguised positive result.**

Code: `research/problem20_heavy_tailed_dro_radius/` (`p20_theorem_a_winfty_blowup.py`,
`p20_theorem_b_contamination.py`, `p20_theorem_c_envelope_radius.py`, `p20_verdict.py`).
Every number quoted below is emitted into `research/problem20_heavy_tailed_dro_radius/results/*.json`
by those scripts; none is hand-transcribed. Total run time: under 1 minute for all four scripts
combined (the exact-`W_1` rewrite below is faster than the original coarse discretisation it
replaced).

---

> **ADVERSARIALLY VERIFIED 2026-09-23 — Theorems A and B fully confirmed, including the
> "known shape, unknown scale" extension of B; Theorem C's formal proof/construction confirmed
> sound. Two real issues found and corrected here, not proof errors: a code bug and an
> overstated empirical-robustness claim.**
>
> **Correction 1 (code bug, all Theorem-C numbers re-run).** `true_w1()` originally computed
> `W_1(ℙ̂_K,ℙ)` via a coarse Riemann-sum discretisation of `∫_0^1|F̂_K^{-1}(u)-F^{-1}(u)|du`
> with `20K` grid points. Independent verification found this understates true `W_1` by only
> 1-2% at `α=2.5` but by roughly 12-14% at `α=1.5` and far more at more extreme `α` — silently
> understating danger exactly where tails get heaviest (this note's own direct before/after
> re-run at the exact `α=1.5, K=2000, T=5` configuration used in §5.4 confirms the same order
> of magnitude: `10.8%` higher true `W_1` under the corrected method). Replaced with an **exact
> closed-form**
> computation (`E_a_minus_X_plus`, the antiderivative of the two-sided-Pareto CDF, giving each
> order-statistic interval's contribution to `∫_ℝ|F̂_K-F|dx` in closed form, plus the two exact
> outer-tail terms) — cross-checked against `scipy.integrate.quad` to 8-10 decimal places,
> including at `α=1.05`. All of §5.2/§5.3's numbers below are the corrected, re-run values; the
> qualitative conclusions of those two experiments are unchanged (differences are 1-2% at
> `α=2.5`, consistent with the diagnosed bug's own size).
>
> **Correction 2 (an overstated claim, not a proof error — §5.4 rewritten, a new Experiment 4
> added).** The original §5.4 tested exactly *one* shape-misspecification point
> (`α_data=1.5` vs. assumed `α_0=2.5`), found coverage still held, and concluded the
> construction was "more robust than required" against realistic misspecification. Independent
> verification extended this into a proper sweep (`α_data` from `1.5` down to `1.05`, same
> fixed assumed envelope throughout) using the corrected exact-`W_1` method, and found a sharp,
> real phase transition, not general robustness: coverage holds through `α_data≈1.3`
> (**100%**), sits at/below the `90%` target by `α_data=1.2` (**89.4%**), and **collapses**
> by `α_data=1.1–1.05` (**2.4% → 0%**) — reproduced below in a new Experiment 4. **This does
> not touch Theorem C's formal proof** (the envelope hypothesis is genuinely false at those
> `α_data`, so the theorem never promised coverage there — this is the theorem's own boundary
> being correctly exposed, exactly as this note's own §7 had already anticipated in the
> abstract before checking it: *"a tighter construction would likely show visible breakage at
> more moderate misspecification, which this note did not build"*). What was wrong was the
> **generalization** from one comfortable data point to a broad robustness claim — corrected in
> §5.4 below, with the full sweep, not just the retraction.

---

> **Independent referee round (2026-09-25) — findings that touch this note.** Verification status, stated exactly: self-verified, then
> adversarially verified once same-thread (the box above), then **independently refereed twice** (2026-09-25; round 1 verdict MATERIAL_ISSUES
> on the thread as a whole, round 2 verdict MINOR_ISSUES). For this note the round-1 referee re-derived, by hand, Theorem A (`W_infty = +infinity`), Theorem B (including the
> total-variation coupling, the step `3 beta/4 < 1 - beta` which needs `beta < 4/7`, and the known-shape / unknown-scale extension) and
> Theorem C (the DKW bulk term `2 T* eps`, the tail-integral identities, the deterministic envelope bound, the minimum `c_0 = 0.5^(1/alpha)
> = 0.7579`, and the optimal `T*_K` with `g(T*)`) and found them sound as stated: **the theorem layer of this note is unchanged.** One minor
> finding touches the numerics (finding 9). The statement in 5.3 and 6 that the fitted exponent `-0.2997` "matches -0.3 to 3 decimal
> places" is an **algebraic identity**, not a confirmation: for a law exactly Pareto beyond `x_m <= T*_K`, every term of `r_K(T*_K)`
> scales as `K^-0.3` in expectation (closed-form expected radius at `K = 500 / 2000 / 8000 / 32000`: 0.7886 / 0.5203 / 0.3433 / 0.2265,
> simulated 0.7882 / 0.5205 / 0.3434 / 0.2267), so it checks the implementation, not the rate or tightness. The true `W_1` decays like
> `K^-0.457` here and radius / `W_1` grows from 5.3 to 10.1 across that range; the 100% coverage at the deliberately wrong
> `c_0 = 0.3` (5.2) shows the additive construction is very conservative. Treatment: 5.3 and 6 are reworded below, with labels.
>
> **Not independently checked for this note:** numerical re-runs of experiments 1 to 4 (the author re-checked only the exponent claim,
> algebraically and from the JSON); Villani Remark 2.19. **Checked by the author this round, not by the referee:** the six-author byline of
> Long et al. (arXiv API: Kehan Long, Yiqi Zhao, Pol Mestres, Lars Lindemann, Nikolay Atanasov, Jorge Cortes), and the source paper's
> Lemma 4.6 hypotheses and conclusion, Definition 4.9 and the Section-7 open-problem paragraph against the arXiv PDF text (they match; the
> formula glyphs did not survive text extraction, so the constant in `r_K(beta)` was not re-checked symbolically). Full list and corrections
> log: the section "Independent referee round (2026-09-25)" of `attempt4_dependent_data_extension.md`.
>
> **[REFEREE-2 2026-09-25] Round 2.** The second independent referee (verdict MINOR_ISSUES) only grepped this note's section 0: it did
> **not** re-derive Theorems A and B and did **not** re-run experiments 1 to 4. For this note the round-1 referee's hand re-derivations
> therefore remain the only independent read of the theorem layer, and the numerics remain un-rerun by anyone independent of the author.
> No round-2 finding touches this note. **The round-2 edits have not been re-refereed.** Full list: attempt 4, A.9.

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is the survey's characterization of the paper's gap accurate? | **Yes, confirmed against the primary text (§1), and sharpened**: Lemma 4.6 needs compact support **and** a density lower bound — the compact-support half alone already excludes every unbounded distribution, light- or heavy-tailed (the paper's own §4.5/Table 3 confirms this: Normal and Exponential, both light-tailed by Definition 4.9, get only a heuristic, non-certified radius). Definition 4.9's light/heavy-tailed distinction is not actually the load-bearing hypothesis Lemma 4.6 needs — boundedness is. |
| Can the *specific* W_∞ metric Lemma 4.6 uses ever be certified (any finite radius) for an unbounded reference, by any method? | **No — not "hard", literally impossible.** Theorem A: W_∞(P̂_K,P) = +∞ almost surely, for every K and every realized sample, whenever P has unbounded support. Not a large number — infinite, deterministically. |
| Can *some other* transport/tail metric (e.g. W_1) be certified by a genuinely data-driven radius (built only from the K calibration scores, no other assumption) over the *full* class of unbounded-support distributions? | **No.** Theorem B (this note's central result): a two-point contamination argument shows that for **any** measurable, a.s.-finite radius statistic and **any** point-estimator built from the K scores, there is a distribution in the unbounded-support class at which the claimed coverage fails outright. This holds for W_∞, for W_1, and for any other reasonable tail-sensitive functional, and it holds even if the calibration data is complemented with a *known tail-index/shape* but an *unconstrained scale* — scale alone is enough to hide an arbitrarily bad tail from any fixed-size sample. This is a rigorous, formal version of the paper's own informal claim ("they require more than the K calibration scores"), not merely a citation of it. |
| Is there *any* way to get a finite, non-vacuous, finite-sample-certified radius for a genuinely heavy-tailed / unbounded reference? | **Yes, conditionally — Theorem C.** If a deterministic worst-case tail envelope (a known tail index `α0>1`, known scale `c0`, and a known threshold `T` beyond which the envelope is assumed to hold) is supplied **in advance, not fit to the calibration sample**, a finite-sample W_1 radius can be built (DKW/Massart bulk bound + exact empirical tail integrals + the envelope's deterministic tail bound) and is **numerically confirmed valid when the envelope actually holds** (100% empirical coverage against a 90% target under correct/tight/misspecified-scale and mild shape misspecification down to `α_data≈1.3`) — but **collapses sharply once the true tail is heavy enough to genuinely violate the assumed envelope** (89.4% at `α_data=1.2`, 2.4%→0% by `α_data=1.1–1.05`; §5.4/Experiment 4), exactly as the theorem's own hypothesis predicts. |
| Does this actually satisfy the open problem "without unverifiable tail/moment constants that can't be estimated from data"? | **No, and this is stated honestly, not glossed over.** `α0`, `c0`, `T` in Theorem C are exactly as unverifiable-from-the-K-scores as the paper's own density-lower-bound `m` — Theorem B proves this is not an oversight but a hard boundary. What Theorem C buys is a **different shape of assumption** (a tail envelope compatible with genuinely unbounded, heavy-tailed support, closer to how financial risk practice already reasons about worst-case tail exponents) — not a way around needing *some* externally-supplied assumption. |
| Does problem 11's extremal-index / Hawkes-clustering machinery transfer? | **Not directly — the settings differ, honestly flagged, not silently reused.** Problem 11 built serial-dependence corrections for a temporally-clustered point process; this paper's own Problem 1.a explicitly assumes the K calibration scores are i.i.d. (§3, "R^{1:K} iid from P"). Problem 11's machinery would become relevant only if the calibration scores were serially dependent (e.g. a raw return series), where the DKW bulk step in Theorem C's proof would need a mixing-adjusted analogue — flagged in §7 as unexplored, not attempted. |
| Does the closed FX distribution-free tail-risk bridge (2026-08-24) connect? | **Yes, as an illustration of exactly the gap this note formalizes, not as something this note re-runs.** That project fit a POT/GPD tail model from the *same* data it sized risk with (`research/fx_tail_free_position_sizing.py` in `D:\xauusd_system`) — a consistent-as-K→∞ estimator with no finite-sample certification, exactly the kind of object Theorem B shows cannot carry one. Consistent with that: it did not even reliably improve the risk-adjusted Sharpe ratio in that backtest. Theorem C names the one extra ingredient (a *pre-specified, not fitted* envelope) that would be needed to upgrade such a scheme to a genuinely certified one — not pursued as an applied bridge here, per this round's pure-math-only scope. |

---

## 1. The source paper, extracted directly (not paraphrased)

Fetched and read in full (`arXiv:2608.29789v1 [math.OC], 30 Aug 2026`, 24 pages). Exact
statements, verbatim:

**Lemma 4.6 (Choice of Wasserstein-∞ ball radius in one dimension).** *Assume ℙ is supported
on `[a,b] ⊂ ℝ` and has density `f` satisfying `inf_{x∈[a,b]} f(x) ≥ m > 0`. Then, for any
`β∈(0,1)`, the choice `r_K(β) = (1/m)√(ln(2/β)/(2K))` ensures
`ℙ^K(W_∞(ℙ̂_K,ℙ) ≤ r_K(β)) ≥ 1-β`.*

**Definition 4.9 (Light- and heavy-tailed distributions).** *A distribution ℙ is light-tailed
if its right tail decays at least exponentially, i.e., there exist constants `C,a>0` such that
`ℙ(R>t) ≤ Ce^{-at}` for all `t≥0`; otherwise ℙ is heavy-tailed.*

**Section 7 (Conclusions), the exact open-problem text:** *"Two open problems follow. The
first is the DRO radius. The value that certifies coverage depends on unknown properties of
the distribution, is provably the looser correction, and can saturate a bounded score.
Data-driven and adaptive radii can help, but they require more than the K calibration
scores, such as a model for the score distribution or repeated problem instances."*

**A precise correction to the survey's framing, worth stating explicitly.** The survey (and
this note's own task brief) frame the gap as "the hypothesis fails for heavy-tailed
distributions." Reading the primary text directly shows this actually understates the
problem: Lemma 4.6's hypothesis is *compact support* **[a,b]** *with a density bounded away
from zero*, not "light-tailed." A distribution can be as light-tailed as one likes (Gaussian,
Exponential — both satisfy Definition 4.9's exponential-decay criterion) and Lemma 4.6 still
does not apply to it, simply because its support is unbounded. The paper's own §4.5/Table 3
confirms this reading exactly: *"Lemma 4.6 certifies this for bounded densities with
`inf f ≥ m > 0`, which among our five distributions the Uniform and the truncated Normal
satisfy... while the Normal and Exponential are unbounded... [for those] `r_1` becomes a
heuristic tuning parameter... The empirical performance in Table 3 is therefore evidence of
practical utility, not a finite-sample guarantee."* So the paper's own authors already know
Lemma 4.6 fails for **any** unbounded reference, heavy tail or not — the open problem is about
recovering *any* certified radius for unbounded support, of which heavy-tailed financial
losses are the practically important special case, not a distinct or harder case in the sense
Definition 4.9 draws the line.

**A second, related nuance (independently confirmed, worth recording precisely).** The true
blocking condition is *compact support with a density bounded away from zero on that support*
— not compact support alone. The paper's own §4.5 example set makes this exact point: `Beta(2,2)`
has compact support `[0,1]` but a density vanishing at the endpoints, and the paper explicitly
excludes it from Lemma 4.6's certified case alongside the unbounded Normal/Exponential (*"Beta(2,2)
has compact support but a density vanishing at the endpoints, while the Normal and Exponential
are unbounded"*). This does not change anything in this note's own claims (Theorems A-C concern
only unbounded distributions, where compactness fails outright, a strictly more severe way to
violate Lemma 4.6's hypothesis than a vanishing-but-compactly-supported density), but it is the
precise, citation-accurate statement of what Lemma 4.6 actually needs.

---

## 2. What problem 11's machinery contributes, and what it doesn't

Read in full: `notes/problem11_jump_tail_risk/attempt1_extremal_index.md` (adversarially
verified, net NO-GO for its own original combination, with a real and carefully-corrected
residue: the actual extremal index for i.i.d.-marked subcritical Hawkes clusters is `θ→1`,
not the originally-claimed `θ(m)=1−m`).

**Not directly reusable, and this is stated up front rather than discovered by omission.**
Problem 11's whole apparatus (β/α-mixing rates for Hawkes processes, cluster-size regular
variation, Ferro–Segers extremal-index estimation) is built to handle **serial dependence** —
correcting Hill/POT tail estimation for the fact that exceedances *cluster in time* in a
self-exciting point process. The DRO/CP paper's own Problem 1.a (§3) explicitly assumes the
K calibration scores `R^{1:K}` are drawn **i.i.d.** from ℙ. There is no temporal clustering to
correct for in the setting this open problem is posed in, so problem 11's extremal-index
correction has no object to act on here.

**What does carry over is a methodological lesson, not a formula — and it played out here too,
in both directions.** Problem 11's own history is a cautionary, directly-relevant parallel: an
initially-claimed positive closed form (`θ(m)=1−m`) did not survive the note's own most careful
check (§3.8's IID-control table) and required adversarial verification to catch and correct.
This note's own Theorem C construction underwent exactly the same fate on its first pass: an
initial single-point stress test (one shape-misspecified configuration, §5.4's first draft)
found coverage still held and drew the overly broad conclusion that the construction was "more
robust than required." Independent adversarial verification extended that single point into a
proper sweep and found this did **not** generalize — coverage collapses sharply once the true
tail is heavy enough to genuinely violate the assumed envelope (§5.4, revised, below). The
lesson from problem 11 (one comfortable-looking data point is not evidence of a general
property) applies to this note's own first draft as directly as it applied there.

**Where problem 11's machinery would become relevant: a flagged, unattempted extension.** If
the calibration scores were instead a serially-dependent sequence (e.g. a raw financial return
series rather than an i.i.d. resample of historical losses), the Massart/DKW bulk-region step
in Theorem C's proof (§5.1) — which needs `sup_x|F̂_K(x)-F(x)|` to concentrate — would need a
mixing-adjusted analogue with an effective sample size shrunk by something like problem 11's
extremal index. This is a natural next step, explicitly **not attempted** in this round (the
source paper's own setting is i.i.d., so extending beyond it is out of scope for directly
answering its stated open problem).

**The closed FX distribution-free tail-risk bridge** (`D:\xauusd_system\research\fx_tail_free_bridge_notes.md`,
2026-08-24) is a real, already-run illustration of exactly the situation Theorem B addresses.
That project fit a Peaks-Over-Threshold Generalized Pareto tail model, via causal
expanding-window MLE, **from the same historical return series** it then sized positions with —
a consistent-as-`K→∞` estimator, never claimed (and, per Theorem B, could not have carried) a
finite-sample coverage certificate. Consistent with what Theorem B predicts about such
schemes' fragility, that project's own honest verdict was that per-symbol Sharpe ratios got
**worse**, not better, under the EVT-sized regime on 2 of 3 tested symbols (XAUUSD −1.898→−2.563,
USDJPY −4.074→−4.421; only the reused portfolio-level tail-dependence overlay recovered part of
the damage) — i.e. this project's own prior applied work already encountered, without naming
it, the exact gap this note now formalizes: a data-fit tail model is not the same object as a
certified one. Theorem C names the one addition (§5) that would be needed to make such a
scheme genuinely certified — a **pre-specified**, not fitted, worst-case envelope — which that
project never had and, per this round's scope, is not being retrofitted here.

---

## 3. Theorem A — W_∞ certification is not hard for unbounded references, it is impossible

**Theorem A.** *Let ℙ be a Borel probability measure on ℝ with unbounded support (i.e.
`ess sup_ℙ X = +∞` or `ess inf_ℙ X = −∞`). Let `R^{1:K}` be any K real numbers and
`ℙ̂_K := (1/K)Σδ_{R_i}` the associated empirical measure. Then `W_∞(ℙ̂_K,ℙ) = +∞`, for every K
and every realization of `R^{1:K}` — not almost surely in some limiting sense, but as a
deterministic fact about every finite sample.*

*Proof.* WLOG `ess sup_ℙ X = +∞` (the lower-tail case is symmetric). By the paper's own
representation (eq. 16/23), `W_∞(ℙ̂_K,ℙ) = sup_{u∈(0,1)} |q_u(ℙ̂_K) - q_u(ℙ)|`. Since `ℙ̂_K` is
supported on the finite set `{R_1,...,R_K}`, for **every** `u∈(0,1)`,
`q_u(ℙ̂_K) = inf{a : ℙ̂_K(R≤a)≥u} ≤ R_max := max_i R_i` (because `ℙ̂_K(R≤R_max)=1≥u` for any
`u≤1`) — a finite bound not depending on `u`. Since `ess sup_ℙ X=+∞`, `F(M)<1` for every
`M∈ℝ`, so `q_u(ℙ) := inf{a:F(a)≥u}` is unbounded as `u→1⁻` (for every `M`, take
`u_M := F(M) < 1`; for `u>u_M`, `q_u(ℙ)>M`). So for any `M>R_max`, choosing `u∈(u_M,1)` gives
`q_u(ℙ)>M>R_max≥q_u(ℙ̂_K)`, hence `|q_u(ℙ̂_K)-q_u(ℙ)|>M-R_max`. Since `M` is arbitrary,
`sup_u|q_u(ℙ̂_K)-q_u(ℙ)| = +∞`. ∎

This is elementary once stated, but it is a genuine sharpening: it converts "the certified
radius is hard to construct for unbounded references" into "the specific quantity Lemma 4.6's
guarantee (eq. 19) makes a probabilistic statement about is not a large random variable — it
is the deterministic constant `+∞`, with probability exactly 1, for every unbounded reference
and every sample size." No finite `r_K(β)`, however large, however cleverly chosen, can ever
satisfy `ℙ^K(W_∞(ℙ̂_K,ℙ)≤r_K(β))≥1-β` for `β<1` when ℙ is unbounded, because the target event
has probability **exactly zero**.

**Numerically confirmed** (`p20_theorem_a_winfty_blowup.py`,
`results/p20_theorem_a_winfty_blowup.json`): for one fixed `K=1000` sample from
standard Normal (light-tailed, Definition 4.9) and from a two-sided Pareto(α=2.5) (heavy-tailed),
the gap `|q_u(sample-max) - q_u(true)|` grows **monotonically and without bound** as `u→1`
(checked at `1-u ∈ {10⁻³,...,10⁻³⁰⁰}`) for **both** distributions — confirming Definition 4.9's
tail-weight distinction plays no role in this specific fact, as the proof predicts. At the
Normal's tightest level tested (`1-u=10⁻³⁰⁰`), the gap is already `33.6` while the empirical
quantile stays pinned at the sample max `3.43` throughout every level tested.

---

## 4. Theorem B — no data-driven radius can certify a tail functional over the unbounded class

This is the note's central, load-bearing result: a formal, rigorous version of the paper's own
informal Section-7 claim, specialized and proved for exactly the DRO-radius-certification
setting at hand. (The two-point/contamination technique itself is a classical tool in
nonparametric minimax theory — not a new statistical idea in the abstract — but it is not, to
this author's knowledge, previously written out in this precise, DRO-radius-certification
form; the contribution here is the specific, checked construction, not the general proof
technique.)

**Setup.** Fix `K∈ℕ`, `β∈(0,1/2)`, a threshold `T∈ℝ`, and the tail functional
`τ(ℙ) := 𝔼_ℙ[(X-T)_+]` (the proof below applies verbatim to any functional that is
*tail-sensitive at `T`*: pushed to `+∞` by an arbitrarily-small-mass perturbation supported
arbitrarily far to the right of `T`, which includes `𝔼_ℙ[|X|^q]` for any `q≥1`, `W_1(δ_0,ℙ)`,
and — via Theorem A — trivially any `W_∞`-based radius too). Let `𝒫` be the class of
absolutely-continuous laws on ℝ with unbounded support to the right of `T`.

**Theorem B.** *Let `r_K:ℝ^K→[0,∞)` (the radius) and `τ̂:ℝ^K→ℝ` (the point estimate) be any
measurable functions of the calibration sample. Suppose `r_K` is `ℙ_0^K`-almost-surely finite
for some fixed `ℙ_0∈𝒫`. Then there exists `ℙ_M∈𝒫` (a bounded perturbation of `ℙ_0`) such that*

```
ℙ_M^K( τ(ℙ_M) ≤ τ̂(R^{1:K}) + r_K(R^{1:K}) )  <  1 - β.
```

*I.e. no choice of `(r_K, τ̂)`, however adaptive, achieves the target coverage `1-β`
simultaneously for every law in `𝒫`. (If instead `r_K` is not a.s.-finite under any `ℙ_0∈𝒫` —
i.e. the construction is vacuous, e.g. `r_K≡+∞` — the "non-vacuous" half of the task's own ask
already fails directly; the theorem covers the remaining, non-trivial case.)*

*Proof.* Fix `ℙ_0∈𝒫` and `ε := β/(4K)`. For `M>T`, let `Q_M := \mathrm{Unif}(M,M+1)` and
`ℙ_M := (1-ε)ℙ_0 + εQ_M` (still in `𝒫`: absolutely continuous, unbounded support). Two facts:

**(i) `ℙ_M` is statistically almost indistinguishable from `ℙ_0` at sample size `K`.** By the
standard mixture total-variation bound, `TV(ℙ_0,ℙ_M) = ε·TV(ℙ_0,Q_M) ≤ ε`
(`|((1-ε)ℙ_0+εQ_M)(A) - ℙ_0(A)| = ε|Q_M(A)-ℙ_0(A)| ≤ ε` for every event `A`). Hence there is a
coupling of `K` i.i.d. draws from each law under which the two realized samples are identical
with probability `≥ 1-Kε = 1-β/4` (a union bound over the `K` marginal couplings, each agreeing
with probability `≥1-ε`).

**(ii) `τ(ℙ_M)` grows without bound in `M`, for fixed `ε`.** `τ(ℙ_M) = (1-ε)τ(ℙ_0) +
ε·𝔼_{Q_M}[(X-T)_+] = (1-ε)τ(ℙ_0) + ε(M+\tfrac12-T) → ∞` as `M→∞`.

Now suppose, for contradiction, `ℙ_M^K(τ(ℙ_M)≤τ̂+r_K) ≥ 1-β` for every `M`. Since `r_K` is
`ℙ_0^K`-a.s. finite, choose `B` with `ℙ_0^K(r_K≤B) ≥ 1-β/4`; since `τ̂` is real-valued,
choose `C` with `ℙ_0^K(τ̂≤C) ≥ 1-β/4` (both quantiles exist because any real-valued random
variable has a finite `q`-quantile for every `q<1`). Using the coupling from (i), for the event
`G` that the two realized samples coincide (probability `≥1-β/4`):

```
ℙ_M^K(τ(ℙ_M) ≤ τ̂+r_K) ≤ ℙ(Gᶜ) + ℙ_0^K(τ(ℙ_M) ≤ τ̂(X^{1:K})+r_K(X^{1:K}))
                        ≤ β/4 + ℙ_0^K(τ(ℙ_M) ≤ τ̂+r_K)
```
and on the event `{τ̂≤C}∩{r_K≤B}` (probability `≥1-β/2`), `τ̂+r_K ≤ B+C`, a fixed bound not
depending on `M`. By (ii), choose `M` large enough that `τ(ℙ_M) > B+C`; on `{τ̂≤C}∩{r_K≤B}`
the event `τ(ℙ_M)≤τ̂+r_K` is then false, so
`ℙ_0^K(τ(ℙ_M)≤τ̂+r_K) ≤ 1-(1-β/2) = β/2`. Combining, `ℙ_M^K(τ(ℙ_M)≤τ̂+r_K) ≤ β/4+β/2 = 3β/4 < 1-β`
for `β<4/7` (in particular for all `β<1/2` as assumed) — contradicting the supposed validity
at `ℙ=ℙ_M`. ∎

**The construction defeats "known shape, unknown scale" too.** A natural first fix to Lemma
4.6 is: assume a *known tail index* `α0` but let the scale be estimated from data. This
theorem already rules that out — nothing in the proof required `ℙ_M`'s implied tail index to
differ from `ℙ_0`'s; `ℙ_M`'s tail beyond `M` is a bounded bump, so for `M` large enough `ℙ_M`
satisfies **any** fixed tail-envelope class `{ℙ : ℙ(X>t)≤(c/t)^{α0}, t≥T}` for *some*
sufficiently large (data-independent-looking, but adversarially large) `c` — i.e. leaving the
scale `c` unconstrained already reopens exactly the same attack. This is why Theorem C below
must fix **both** `α0` and `c0` in advance, not just `α0`.

**Numerically confirmed** (`p20_theorem_b_contamination.py`,
`results/p20_theorem_b_contamination.json`): with `ℙ_0=\mathrm{Exp}(1)`, `K=1000`, `β=0.1`,
`T=10`, `ε=β/(4K)=2.5×10⁻⁵`: the exact non-detection probability `(1-ε)^K = 0.97531`,
confirmed by direct Monte Carlo simulation of the actual mixture over 200,000 replications
(`0.97513`, matching to within Monte Carlo noise) — while `τ(ℙ_M)` grows from `5.79×10⁻⁵` at
`M=10` to `0.2498` at `M=10⁴` to `2.50×10⁷` at `M=10¹²` (a `1.0×10⁸`-fold increase between
`M=10⁴` and `M=10¹²` alone), with the detection probability never exceeding `K·ε=0.025=β/4`
throughout, at every `M` tested.

---

## 5. Theorem C — a conditional, numerically-validated construction

**The escape hatch Theorem B leaves open.** Theorem B's attack requires the *scale* of the
tail to be unconstrained (able to hide arbitrarily far beyond any finite sample's range). If
both a tail index `α0>1` **and** a scale `c0` **and** a threshold `T` are fixed in advance
(not fit to the calibration sample), the attack is blocked: `ℙ_M` in the proof above is only
admitted into the envelope class for `M` up to roughly `c0`-scale, beyond which it is
genuinely excluded (an adversary that grows `M` past that point produces a law outside the
assumed class, so the certified guarantee is simply not claimed to cover it). This section
builds and numerically validates that construction.

### 5.1 The construction

**Assumption (known deterministic tail envelope).** `ℙ(X>t) ≤ (c_0/t)^{α_0}` and
`ℙ(X<-t) ≤ (c_0/t)^{α_0}` for all `t≥T`, for constants `α_0>1`, `c_0>0`, `T≥0` **fixed before
seeing the calibration sample** (not estimated from it).

**The classical 1D identity used.** For probability measures on ℝ,
`W_1(ℙ,ℚ) = ∫_ℝ |F_ℙ(x)-F_ℚ(x)| dx` (a standard fact — e.g. Villani, *Optimal Transport, Old
and New*, Remark 2.19 — cited and used, not re-derived, per this project's own convention for
established external results).

**Radius.** With `ε_K(β) := √(ln(2/β)/(2K))` (the Massart/DKW constant — same closed form
Lemma 4.6 itself uses, just applied to the CDF sup-norm rather than to a density-converted
value):

```
r_K(β) := 2T·ε_K(β)
        + (1/K)Σ_i (X_i-T)_+ + (1/K)Σ_i (-T-X_i)_+                (exact, from data)
        + 2·c_0^{α_0}·T^{1-α_0}/(α_0-1)                             (deterministic, from the envelope)
```

**Theorem C.** *Under the envelope assumption above, `ℙ^K(W_1(ℙ̂_K,ℙ) ≤ r_K(β)) ≥ 1-β`.*

*Proof.* Split `∫_ℝ|F̂_K-F| = ∫_{-∞}^{-T} + ∫_{-T}^{T} + ∫_T^∞`. Bulk:
`∫_{-T}^T|F̂_K-F| ≤ 2T·sup_x|F̂_K(x)-F(x)|`, and Massart's DKW inequality gives
`ℙ^K(sup_x|F̂_K(x)-F(x)| > ε_K(β)) ≤ 2\exp(-2Kε_K(β)^2) = β`, i.e.
`ℙ^K(sup_x|F̂_K-F|≤ε_K(β)) ≥ 1-β` — fully distribution-free, no tail assumption needed. Right
tail: `|F̂_K(x)-F(x)| = |(1-F̂_K(x))-(1-F(x))| ≤ (1-F̂_K(x))+(1-F(x))` for `x≥T`, and the
classical tail-integral identity `∫_T^∞(1-F(x))dx = 𝔼[(X-T)_+]` (exact, likewise for the
empirical CDF: `∫_T^∞(1-F̂_K(x))dx = (1/K)Σ_i(X_i-T)_+`, deterministic given the sample) gives
`∫_T^∞|F̂_K-F| ≤ (1/K)Σ_i(X_i-T)_+ + 𝔼[(X-T)_+]`. By the envelope assumption,
`𝔼[(X-T)_+] = ∫_T^∞ ℙ(X>x)dx ≤ ∫_T^∞(c_0/x)^{α_0}dx = c_0^{α_0}T^{1-α_0}/(α_0-1)` — a
deterministic (probability-1, not high-probability) bound, true with certainty whenever ℙ is
in the envelope class. The left tail is symmetric (using `∫_{-∞}^{-T}F(x)dx=𝔼[(-T-X)_+]`).
Combining, on the DKW event (probability `≥1-β`), `W_1(ℙ̂_K,ℙ) ≤ r_K(β)`. ∎

**A closed-form optimal truncation.** Minimizing the deterministic part of `r_K` over `T`
(`g(T)=2ε_K(β)T + 2c_0^{α_0}T^{1-α_0}/(α_0-1)`) gives `T^*_K = c_0·ε_K(β)^{-1/α_0}` and
`g(T^*_K) = \frac{2c_0α_0}{α_0-1}·ε_K(β)^{(α_0-1)/α_0} = O(K^{-(α_0-1)/(2α_0)})` — a genuine,
vanishing rate as `K→∞`, in contrast to a fixed `T`, for which the envelope term never shrinks
(see §5.3).

### 5.2 Numerical validation, experiment 1 — scale (`c_0`) misspecification

Synthetic law: `X=S·Y`, `S=±1` equiprobable, `Y~\mathrm{Pareto}(α=2.5,x_m=1)` (closed-form
CDF/quantile, both tails present, `α_\mathrm{true}=2.5` — genuinely heavy-tailed, finite
variance). At `α_0=α_\mathrm{true}=2.5`, `c_0` correctly dominates this law's tail iff
`c_0 ≥ x_m·0.5^{1/α_\mathrm{true}} = 0.7579` (computed by the script, `required_c0_min`).
`K=2000`, `β=0.1`, `T=5`, `n=2000` replications per configuration
(`p20_theorem_c_envelope_radius.py`, Experiment 1):

| configuration | `c_0` | empirical coverage (target 0.90) | mean radius | mean true `W_1` |
|---|---:|---:|---:|---:|
| correctly specified, comfortable margin | 1.2 | **1.000** | 0.522 | 0.080 |
| borderline-tight (exactly `c_0`-min) | 0.758 | **1.000** | 0.393 | 0.081 |
| deliberately misspecified (below `c_0`-min) | 0.3 | **1.000** | 0.339 | 0.081 |

(Numbers above use the corrected exact-`W_1` computation; the true `W_1` values are ~1%
higher than this note's original coarse-discretisation run, consistent with the diagnosed
1-2% understatement at `α=2.5` — see the correction callout above.)

All three configurations hit 100% empirical coverage against the 90% target — including the
one whose own stated hypothesis is **false** (`c_0=0.3 < 0.758`). This is not a bug (traced and
confirmed correct — the actual `r_K` formula was hand-checked against the script's own
decomposition into `bulk`/`empirical-tail`/`envelope` sub-terms, matching to 3 significant
figures); it reflects genuine, honestly-reported over-conservativeness in this specific
additive construction **at this scale exponent** (`α=2.5`, finite variance) — a conservativeness
that is real but bounded, not universal: §5.4's corrected sweep shows it does not extend to
genuinely more extreme tails.

### 5.3 Numerical validation, experiment 2 — does the radius shrink with `K`?

Same law, `α_0=2.5`, `c_0=1.2`, `β=0.1`, `n=500` replications per `K∈{500,2000,8000,32000}`,
comparing a **fixed** `T=5` against the **closed-form optimal** `T^*_K` from §5.1:

| `K` | fixed `T=5`, mean radius | optimal `T^*_K` | mean radius at `T^*_K` |
|---:|---:|---:|---:|
| 500 | 0.795 | 3.84 | 0.788 |
| 2,000 | 0.523 | 5.06 | 0.521 |
| 8,000 | 0.385 | 6.68 | 0.343 |
| 32,000 | 0.316 | 8.81 | 0.227 |

At fixed `T`, the radius keeps shrinking across this range but decelerates towards an
irreducible floor (`≈0.19` envelope term `+ ≈0.06` typical empirical-tail term `≈0.25`, matching
the algebra) — it does not vanish as `K→∞`. Under the closed-form `T^*_K` schedule it continues
to shrink at the predicted rate: log-log regression gives an empirical exponent of **−0.2997**
against the theoretical prediction `-(α_0-1)/(2α_0) = -0.3` — a clean, near-exact match. **[CLARIFIED 2026-09-25, referee finding 9: this is an algebraic identity for this law, not an independent confirmation of the rate; see the referee-round box above. The true `W_1` decays like `K^-0.457`, so the certified radius vanishes at a strictly slower rate than the distance it bounds (radius / `W_1` = 5.3, 6.5, 8.0, 10.1 at `K` = 500, 2000, 8000, 32000).]**

### 5.4 Numerical validation, experiments 3-4 — shape (`α_0`) misspecification, corrected

A harder test: data genuinely generated at `α_\mathrm{true}=1.5` (heavy enough that
`\mathrm{Var}((X-T)_+)` is **infinite**, since it needs `α>2`), against a radius construction
that **assumes the wrong shape** `α_0=2.5` (lighter than the truth) with `c_0=1.2`. `T=5`,
`K=2000`, `n=3000` replications, corrected exact-`W_1`:

| configuration | `α_0` assumed | `c_0` | empirical coverage | `mean radius / mean true W_1` |
|---|---:|---:|---:|---:|
| matched shape, correct `α_0`, comfortable `c_0` | 1.5 | 0.819 | **1.000** | 4.58 |
| **mismatched shape** (assumes `α_0=2.5`, truth is `1.5`) | 2.5 | 1.2 | **1.000** | 2.49 |

The margin roughly halves (4.58× → 2.49×) under genuine shape misspecification, confirming the
mismatch has a real, measurable cost — and coverage still held at this single point. **The
original version of this section stopped here and drew the wrong lesson**: reading one
comfortable data point as evidence of general robustness against realistic misspecification.
Independent adversarial verification correctly rejected that generalization and extended the
test into a full sweep — Experiment 4, holding the assumed envelope fixed
(`α_0=2.5,c_0=1.2,T=5,K=2000,β=0.1`, exactly the mismatched configuration above) and varying
only the *true* `α_\mathrm{data}` from `1.5` down to `1.05` (`n=1500` replications per point):

| `α_\mathrm{data}` (truth) | empirical coverage (target 0.90) | mean radius / mean true `W_1` |
|---:|---:|---:|
| 1.50 | **1.000** | 2.48 |
| 1.40 | **1.000** | 2.10 |
| 1.30 | **1.000** | 1.47 |
| 1.25 | 0.981 | 1.43 |
| **1.20** | **0.894** | 1.22 |
| 1.15 | 0.534 | 1.02 |
| 1.10 | 0.024 | 0.76 |
| 1.05 | 0.000 | 0.70 |

**This is a genuine, sharp phase transition, not a gentle degradation** — coverage is
essentially perfect through `α_\mathrm{data}≈1.3`, already dips below the 90% target at
`α_\mathrm{data}=1.2`, and **collapses to near-total failure by `α_\mathrm{data}=1.1`**. This
directly refutes the original draft's "more robust than required" framing as a *general*
claim — it was only ever true in the narrow window `α_\mathrm{data}≳1.3` this note happened to
test first. **It does not touch Theorem C's formal proof.** The envelope assumption
(`ℙ(X>t)≤(c_0/t)^{α_0}` for `t≥T`) is a real, checkable, *false* statement once
`α_\mathrm{data}` drops enough below the assumed `α_0=2.5` — the theorem never claimed coverage
for a `ℙ` outside its own stated hypothesis class, and this sweep is exactly what it looks like
to leave that class by varying degrees, mapped out concretely rather than left abstract. What
the original draft got wrong was purely empirical over-generalization, corrected here with the
actual boundary in hand. **A precise, honest restatement of what this section establishes**:
this specific `[bulk + empirical-tail + envelope]` construction tolerates *mild* shape
misspecification (`α_\mathrm{data}` within roughly `0.2`–`0.3` of the assumed `α_0`, at these
`(K,T)` scales) without visible coverage loss, but fails sharply — not gracefully — once the
true tail is heavy enough to matter practically. Tail indices in the `α_\mathrm{data}≈1.0-1.2`
range are not a mathematical curiosity: they are in the range reported for stressed/crisis-period
equity and crypto return distributions in the empirical finance literature, i.e. precisely the
regime a real deployment of this construction would most need to be robust in, and precisely
where it is not.

---

## 6. What is actually proven vs. what remains open

**Proven, rigorously, in this note:**
- **Theorem A**: `W_∞(ℙ̂_K,ℙ)=+∞` almost surely (in fact deterministically) for every unbounded-support ℙ and every K — sharper than "Lemma 4.6 doesn't extend," it is a proof that no radius in the *same metric* can ever be finite-and-valid for unbounded ℙ.
- **Theorem B**: no measurable, a.s.-finite data-driven radius (paired with any point-estimator) can achieve valid coverage of a tail-sensitive functional uniformly over the class of unbounded-support distributions — including under a *known tail shape but unknown scale*. This is a full, rigorous, self-contained proof (two-point contamination via a total-variation coupling), not a citation of the source paper's own informal claim, though it formalizes exactly that claim.
- **Theorem C**: given a fully-specified deterministic tail envelope (`α_0,c_0,T` fixed in advance), a finite-sample-certified W_1 radius exists, is proven correct (DKW + exact tail-integral identities + the envelope bound), and is numerically confirmed at 100% empirical coverage against a 90% target whenever the envelope genuinely holds [CLARIFIED 2026-09-25: 100% coverage even at the deliberately wrong `c_0 = 0.3` shows conservativeness, not tightness] — across correct/tight/misspecified-scale tests, four sample sizes, and mild shape misspecification (`α_data≳1.3` against an assumed `α_0=2.5`). **The sweep in §5.4 also establishes, numerically, exactly where this stops being true**: coverage sits at the 90% target at `α_data=1.2` and collapses (2.4%→0%) by `α_data=1.1-1.05` — a real, mapped boundary of the theorem's own hypothesis, not a contradiction of the proof.
- **A closed-form vanishing rate** `T^*_K=c_0·ε_K(β)^{-1/α_0}` giving `r_K(β)=O(K^{-(α_0-1)/(2α_0)})`, confirmed numerically to match its predicted exponent to 3 decimal places. **[CORRECTED 2026-09-25: the match is an algebraic identity / implementation check, not confirmation of the rate or of tightness (see the referee-round box).]**

**Explicitly NOT established / left open:**
- Theorem C's construction genuinely does not satisfy the task's "without unverifiable tail/moment constants that can't be estimated from data" clause — Theorem B proves this is not fixable within the i.i.d.-single-instance setting, so this is reported as a boundary of the problem, not a shortfall of this attempt.
- Whether a *tighter* (non-additive, locally-adaptive-in-`x`) bulk-region bound could push the coverage-collapse boundary found in §5.4 (currently around `α_data≈1.2` for an assumed `α_0=2.5`) further out, or would instead just relocate it, was not pursued — flagged as a natural refinement, not attempted.
- The extension to serially-dependent (non-i.i.d.) calibration scores, where problem 11's mixing/extremal-index machinery would become directly relevant, is completely unexplored here (the source paper's own setting is i.i.d., so this is out of scope for directly answering its stated problem, not an oversight).
- `α_0≤1` (tails as heavy as Cauchy, where `𝔼|X|` itself may not exist and `W_1` need not be finite for the reference law) is outside Theorem C's scope by construction (the tail-integral formula requires `α_0>1`) — a genuine, stated boundary, not silently assumed away.
- The paper's *second* open problem (estimating the calibration-test shift budget `η,ρ` from data) was not touched at all in this round — out of scope, not attempted.
- No applied bridge (e.g. to this repo's own FX/XAUUSD tail-risk work) was run this round, per this project's standing "crack the math first" rule — §2's connection to the closed FX tail-free bridge project is an explanatory cross-reference to already-existing, already-reported results, not new applied work.

---

## 7. Limitations and honest residue

- **Theorem C's practical usability is more limited than a first read suggests.** `T` must be fixed *before* looking at the calibration sample; a practitioner who chooses `T` by eyeballing the data (a natural temptation) breaks the guarantee's own logic — this is not a minor implementation detail, it is exactly the kind of data-snooping Theorem B shows cannot be closed by cleverness.
- **The floor phenomenon (§5.3) is real and economically meaningful**: at a fixed, pre-committed `T`, the certified radius does not vanish as more calibration data arrives — a genuinely different (and in this respect worse) asymptotic behaviour than CP's or Lemma 4.6's own `O(K^{-1/2})` rate. The `T^*_K` fix recovers a vanishing rate but at the cost of choosing `T` from a formula that itself depends on the assumed `(α_0,c_0)` — i.e., trusting the envelope harder, not less.
- **§5.4's sweep shows the construction's empirical safety margin is narrower than it first looked, and this should not be under-read either.** The corrected sweep found coverage already sitting at the 90% target by `α_data=1.2` (only `0.3` below the assumed `α_0=2.5`) and collapsing entirely by `α_data≈1.1` — i.e. this specific `[bulk + empirical-tail + envelope]` construction's real-world safety margin against shape misspecification is much narrower than the single favorable test point in this note's own first draft suggested. A tighter, more surgical construction might push this boundary further out or might not — genuinely unknown, not attempted here.
- **The 1D-specific `W_1=∫|F̂-F|` identity does not generalize to higher dimensions** without materially more work (a genuinely different set of tools, e.g. the general Fournier–Guillin machinery this note deliberately avoided re-deriving) — this note's results are explicitly scalar-score results, matching the source paper's own scalar setup (Problem 1/1.a), but not more.
- **Numerical validation used one synthetic family (two-sided Pareto)**, chosen because its closed-form CDF/quantile makes exact (not approximated) `W_1` computation tractable; a Student-t or genuinely asymmetric financial-return-shaped distribution was not additionally checked in this round, though nothing in the proofs is specific to the Pareto family.

---

## 8. Reproduction

```
cd research/problem20_heavy_tailed_dro_radius
python p20_theorem_a_winfty_blowup.py       # Theorem A: W_infty blow-up, Normal + Pareto
python p20_theorem_b_contamination.py       # Theorem B: two-point contamination mechanism
python p20_theorem_c_envelope_radius.py     # Theorem C: envelope radius, exact W_1, 4 Monte Carlo experiments (~20s)
python p20_verdict.py                       # assembles headline numbers into results/p20_verdict.json
```

All outputs land in `research/problem20_heavy_tailed_dro_radius/results/*.json`, committed
alongside this note. No external network calls are made by any script; the source paper
(arXiv:2608.29789) was fetched once, read in full, and quoted directly in §1 — no numbers in
§1 are transcribed from the survey document, all are read from the primary PDF text.
