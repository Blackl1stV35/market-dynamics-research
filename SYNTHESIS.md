# Synthesis — results across the surveyed open problems

2026-08-02 (problems 1–6); **updated 2026-08-06** with survey area #6 / problem 7;
**updated 2026-08-09** with survey area #7 / problem 8 (design + gate stage, in progress);
**updated 2026-08-10** with problem 8's second dev-scale gate run and its adversarial verification.
Full detail and verification chains in `ROADMAP.md` and `notes/*/attempt*.md`.
This file is the compressed executive view.

## Scorecard

| # | Problem | Depth | Outcome |
|---|---|---|---|
| 1 | Horizon-structure theorem | most tractable | **PARTIAL, strong** — no-go theorem + fast-layer formula CONFIRMED; one honest open remainder (a masking counterexample, precisely stated) |
| 2 | Hawkes exponent gap (rough vol) | crisp | **CONFIRMED, with a bonus** — corrected a real citation error in the original survey; empirical reconciliation genuinely computed and matched |
| 3 | Brock-Hommes ergodicity | under-explored | **PARTIAL, strong** — full ergodic/transient dichotomy proven; a genuine folk-belief ("switching+noise→fat tails") proven FALSE for the canonical model |
| 4 | Kyle-Back uniqueness | concrete | **PARTIAL** — frozen-linear theory now complete and provably sharp (round 2); real nonlinear problem (OP-A/OP-B) still open, with the exact remaining fence identified |
| 5 | N-player execution rigidity | genuinely deep | **CONFIRMED** — full convex-cost rigidity theorem, extending a 2026 published result from the quadratic case to the general convex case |
| 6 | Volterra pathwise uniqueness | genuinely deep | **STILL OPEN, as expected** — two new confirmed theorems (one answering a question the source paper posed as open), problem genuinely harder than 1-4 |
| 7 | Break-even data span for OU stat-arb (survey area #6) | high tractability | **SOLVED (a),(b); (c) as a sketch; (d) REFUTED-as-posed and restated** — the strongest single result in the programme: an explicit, adversarially verified `1/T` law for the plug-in Bertram policy. Priority for the *oracle-side* closed forms lost to a contemporaneous preprint (see below); the estimation layer is untouched by anyone. **Pre-registered real-data test run 2026-08-06 and then adversarially verified the same day: every number reproduces (byte-exactly from the frozen seed) and there is no look-ahead, but the verdict is DOWNGRADED from REFUTING to a NO-GO on the instrument — the PnL rule deletes the monthly roll increment, which carries 124 % of HO's, 93 % of RB's and 55 % of NG's measured mean reversion, so the traded series is a unit-root process in all four cases and the test could not bear on OP1's applicability** |
| 8 | Synthetic-simulation transport displacement as a lead indicator (survey area #7) | applied, empirical | **IN PROGRESS — design frozen-pending, gate stage live, NO OOS number computed, total GPU spend ~20 minutes.** The commissioning hypothesis was restated (Proposition 1: a simulator cannot lead its own conditioning set, so the testable residue is *comparative*) and the proposed quantum-classical RBM was replaced by **Arm Q0**, which has been **run and closes the quantum route on the user's own data**: the exactly-enumerated negative phase beats CD-25 by only ~0.47 nats and the capacity ladder is flat, so a better sampler has nothing to buy. G1/G2/positive control **PASS**. Two dev-scale runs and four adversarial passes later, the gate stage has falsified *three* things before any OOS number exists — a 4× generator under-dispersion (root-caused to the flow's **reference measure**, not to training, and **fixed**: dispersion ratio 0.26 → **0.979**, against an analytic prediction of 0.997 made in advance); the design's own claim that the primary signal is "~92 % structurally collinear with a baseline input, and no amount of generator quality removes it" (**arithmetically wrong** — it held a varying quantity constant; measured `r² = 0.14`, and the control set is now an open design decision, amendment A6); and its two *new* gates, both of which pass for a generator that has learned nothing. The second run's own verdict: **`fidelity.pass = false`** (§7.4(b) at 1 of 10 lags, both legs agreeing) and **V2c not cleared** (λ⊥ 0.835 vs 0.868). The generator is decisively **not** the zero-velocity null — it sits +11.9 CI half-widths above the iid floor at lag 1 and reproduces the market's within-hour clustering with the right decay shape at ~0.6× amplitude — but whether it conditions informatively on `F_t` is **still untested** — the one criterion that would answer it (§7.4(d4), CRPS skill against the reference measure) was specified and unbuilt for three sections, and is **now built** (2026-08-11, amendment A7) but not yet run. **Current verdict: NO-GO on the 60–120 GPU-h frozen protocol; FIX-FIRST.** |

**Zero refutations across all seven** (problem 8 is still in its gate stage and has no verdict).
Every verification pass found real content to confirm and real gaps to
report; none of the seven attempts turned out to be hollow or fabricated. Three attempts (2, 4, 7)
found and fixed real errors made earlier in this same research program (a misread theorem in
the original survey; an incomplete proof in round 1 of problem 4; three of the statistical-arbitrage
survey's own expectations about the *shape* of the OP1 answer) — the self-correction
worked as designed, not just the initial-attempt machinery.

## What's genuinely new here (novel, checked, citable)

- **Problem 1**: an explicit formula for the first reversal→momentum horizon flip in terms of
  measurable order-flow/impact cutoffs (τ_m, τ_G), plus a proof that pure scale-free
  microstructure models can *never* produce a horizon flip at all — the flips necessarily come
  from a scale the scaling-regime literature discards.
- **Problem 3**: proof that the popular claim "Brock-Hommes-style switching plus noise
  produces fat tails" is **false** for the canonical dollar-fitness specification — a clean
  negative result correcting the field's folk understanding — plus a genuine Kesten-Goldie
  tail-index theorem (mostly proven) once the fitness function is modified in a motivated way.
- **Problem 4**: a complete, sharp characterization of when the linearized Kyle-Back
  uniqueness argument can and cannot be extended to longer horizons — proven rigid under the
  economically meaningful sign condition, and proven (via explicit construction) to fail
  exactly when that condition is violated, which happens to require an equilibrium type
  (bluffing) nobody has ever exhibited.
- **Problem 5**: proof that Campbell-Nutz's 2026 quadratic block-cost fix for N-player
  execution-game non-existence is not just *a* fix, it's the *unique* fix among all convex
  block costs — a real extension of a paper published this year.
- **Problem 6**: two new theorems about the boundary structure of rough volatility's square-root
  process (the boundary zero-set contains no interval; it's a positive-measure fat-Cantor set
  when it occurs), one of which directly answers a question the source paper's own conclusion
  posed as open.
- **Problem 7**: the first estimation-error theory for an optimal mean-reversion trading policy.
  A plug-in Bertram trader who has seen a training span `T` earns
  `R = Π̃*·[1 − 𝒜(c,κΔ)/(κT)] + O(T⁻²)`, with `𝒜 = Q(c)[¼Ψ′(c)²φ_s + φ_μ]` fully elementary,
  matched by a first-order minimax lower bound with the same constant. Three structural
  consequences, all verified twice with independent code and all *opposite* to what the survey
  expected: the notorious upward bias of `κ̂` costs **nothing** at order `1/T` (the trader sits at
  the peak, so the envelope theorem kills every first-order term); the binding parameter is the
  long-run **mean**, not the reversion speed (the `ŝ` channel is ≤18.1% of the shortfall at every
  cost level); and enlarging a pairs search universe **helps** rather than hurts until `N` is
  exponentially large in `κT`. Plus `2A − c = 2ρD(a*(ĉ)) > 0` almost surely — the plug-in band can
  never close inside the round-trip cost, so no amount of estimation error on a correctly specified
  OU spread can flip the sign of the edge.
- **Problem 8** (design-stage, and these stand independently of how the empirical test ends):
  **Proposition 2** — the empirical *path* measure is `AW`-inconsistent (its conditional laws are
  Diracs, so `AW_p(μ̂_n, μ)` is bounded away from 0 uniformly in `n`), proven here in two lines,
  which invalidates the obvious implementation of any path-law transport signal and forces the
  *smoothed* adapted Wasserstein distance. **Arm Q0** — the exact-negative-phase control that the
  quantum-RBM literature appears never to have run at the scale where it is computable: on real
  BTCUSDT block readouts, exact enumeration beats CD-25 by ~0.47 nats while the capacity ladder is
  flat, so the premise every quantum-assisted-RBM proposal rests on does not bind here. And a
  correction to this repo's own survey: the "89 % Wasserstein improvement" quantum lead is **~44 %**,
  its classical baseline's tuning is undisclosed, and it is not a Boltzmann machine.
  **Added 2026-08-10, and reusable outside this problem:** a closed-form account of why a
  *white* reference measure makes conditional flow matching on a cumulative-return path
  catastrophically under-dispersed at a small ODE step count, and why it is not a training failure.
  For Gaussian base and target the interpolant covariance `Σ_τ = (1−τ)²I + τ²Σ` commutes with `Σ`,
  so the flow diagonalises in `Σ`'s eigenbasis and every eigendirection is an independent scalar ODE
  with exact gain `√λ`; the velocity's log-derivative peaks at ≈ `√λ/2` over a window of width
  ≈ `1/√λ`, which uniform steps jump straight over. At this design's measured eigen-sd spread
  (0.57 → 44.9) that predicts a **perfectly trained** model attaining only **0.276** of target
  dispersion at Euler-8, rising to 0.885 at Euler-128 — versus **0.997** at Heun-8 against a
  Brownian base in the increment coordinate. Both the prediction and the diagnosis were confirmed
  on the real generator: measured 0.26 before the change and **0.979** after, with the step-count
  signature collapsing from 26 % to 4 %. **Any conditional generative model whose target has a
  strongly anisotropic covariance and whose sampler uses few steps is exposed to this, and the
  scale-invariant fidelity checks in common use cannot see it.**

## What stayed open, honestly

Full nonlinear resolution of problems 4 and 6, and the localization lemma in problem 1, are
real open mathematics — not because the attempts were weak, but because (per the original
survey's own depth ratings) these were flagged low-probability-of-clean-win going in. That
calibration held. "Still open, here's the exact fence" was the correct outcome for the hardest
targets, and is now a documented, precise fence rather than a vague one.

**Problem 8 is open in a different sense: it is mid-protocol by design.** The hypothesis has not
been tested and must not be, because two of the design's own pre-registered INCONCLUSIVE triggers
are currently live (§7.6(i) and §7.6(iv)). That is the intended behaviour of a gate stage whose
whole point is that inconclusiveness is discovered *before* the answer is seen rather than claimed
after it.

**The open question has moved twice, and it is now sharper than the commissioning question.**
It was "can this generator produce a *calibrated* conditional law?" — **answered yes** (dispersion
0.26 → 0.979, by a root-cause fix to the flow's reference measure that predicted its own result
before the run). It then became "does the generator carry any conditional information at all, now
that the reference measure hands it the marginal law for free?" — **answered no-it-is-not-the-null**,
but only in the one dimension the fidelity gate can see: within-block volatility memory, +11.9 CI
half-widths above the iid floor at lag 1, right decay shape, **~0.6× the market's amplitude at
nine of ten lags**. It is now two questions, and they should not be merged:

1. **Is the ~0.6 amplitude deficit under-fitting or structural?** Under-fitting has an obvious
   lever (the capacity ladder, which §3.3 requires and which has never been run). Structural has a
   principled candidate — a marginal-velocity flow-matching model averages over conditional futures
   and thereby damps realised path-level clustering — and if that is the explanation, the fix is a
   design change (stochastic-volatility or heavier-tailed reference measure, or a per-path latent),
   not a parameter. Two nearly free experiments discriminate before the 12 GPU-h ladder: re-measure
   the ACF at 4× ODE steps (the calibration block already draws those paths), and checkpoint the
   ACF amplitude across training epochs.
2. **Does `μ̂_t` vary informatively with `F_t` at all?** Within-block volatility memory does not
   answer this — a generator that learned one *unconditional* within-block ARCH shape would score
   identically. The criterion that answers it is CRPS skill against the reference measure
   (§7.4(d4)) — **built 2026-08-11** (`p8_skill.py`, design amendment A7, `gate_stage_results.md`
   §K.1), CPU-only, and scored against a *harder* primary reference than §G.3 specified: the
   training-region marginal shape at the trailing scale, i.e. the zero-velocity null with the fat
   tail handed to it as well. It has not yet been run on the generator.

Until (2) is answered, a V2c pass is ≥89 % a statement about a trailing-state interaction that
needs no simulation to compute, and the transport signal is still mostly measuring the design's
own construction rather than the market.

## Process note

Every attempt leaned on very recent (2025-2026) arXiv preprints. Every one of those citations
was independently fetched and checked against its actual content before any downstream math
was trusted — this caught zero fabrications, but did catch several real paraphrase/attribution
errors, which were corrected rather than ignored. This citation-first discipline should carry
forward to any future round.

**Sharpened 2026-08-06 by problem 7: reading a paper's abstract is not reading the paper.** The
OP1 attempt cited Amaral (arXiv:2608.00885, 1 Aug 2026) from its abstract and concluded that his
threshold equation was only the large-cost asymptote of the exact one. His **Appendix B** — found
by the verification pass, not the attempt — contains the exact first-order condition
`c = 2a − 2D(a)` and the exact rate identity `Π* = √(2/π)e^{−a*²/2}` verbatim, and he says in his
own introduction that the main-text band equation is the asymptote of it. Consequence: the priority
question the statistical-arbitrage survey left open for its three "re-derived, not claimed" closed
forms is now settled — **all three are in the literature independently, and priority should not be
claimed for any of them.** No theorem in problem 7 depends on this (Amaral has no estimation theory
at all), but the write-up was wrong about what the cited paper contains. Rule going forward: for any
citation that bears on a *priority* claim, fetch and read the appendices, not just the abstract.

**Sharpened again 2026-08-06 by the verification of problem 7's applied test: a control exonerates
only the features it actually varies.** The test's matched-OU control was used to clear `τ`, the
anchors, the costs, the estimator *and the contract-handover accounting* "by construction". It
could not clear the last of those, because a pure OU puts ~5 % of its increment variance on
handover days while the real spreads put 39–78 % there — and, more importantly, because in the
control those days carry innovations whereas in the data they carry the reversion. Rule going
forward: before writing "exonerated by construction", list every pipeline element the claim covers
and check, element by element, that the control actually differs from the data in that dimension.
Corollary: **always test the series that generates PnL, not the series you fitted the model to** —
here they differ by one deleted increment per month, and that difference is the whole result.

**Sharpened again 2026-08-09 by the adversarial verification of problem 8's dev-scale gate run.
Three rules, each earned by a specific near-miss:**

1. **A gate that cannot fail is not a gate — check what the `pass` field is actually made of.**
   The fidelity gate reported `pass: true` while its `pass` was literally
   `pass_kurt and pass_memorisation`: design §7.4's criterion (b) was computed, printed, and never
   tested. Implementing it fails at 0 of 10 lags. Grep every `pass` expression against the criteria
   the design lists, and treat a computed-but-unused statistic as a defect, not a diagnostic.
2. **Comparing two numbers means checking they came from the same estimator.** The same gate put a
   within-path 60-sample demeaned ACF (0.134) next to a full-series ACF (0.442) and the gap looked
   like a catastrophic generator failure. Measured like-for-like the market's value is 0.071 and the
   generator has *too much* clustering, not too little. The first interpretation pass caught this —
   and then over-corrected into declaring the gate cleared. **Both errors are the same error:
   trusting a comparison without owning the estimator on both sides.**
3. **A precision gate can be passed *because* of the defect it should have caught.** Problem 8's V2
   stop condition measures whether Monte-Carlo noise leaves enough resolution to detect a
   floor-sized effect. It passed at `λ = 0.996` — but only because the generator's conditional law
   is ~3.9× too narrow, which shrinks the sampling noise faster than it shrinks the signal. At a
   calibrated generator the same gate fails at `λ ≈ 0.46`. The tell was available and was
   explained away: V2's own Gaussian toy, operating near the calibrated dispersion, had already
   failed at `λ = 0.634`, and that failure was written off as "an artefact of the toy". **When a
   synthetic control fails and the real data passes the same check, the burden is on the real
   result, not on the control.** Related, and general enough to reuse: **fidelity checks built only
   from scale-invariant statistics cannot see a calibration error** — kurtosis of standardised
   returns, variance-normalised ACFs and per-path-normalised nearest-neighbour distances are all
   blind to a conditional law being uniformly too narrow, which was the defect that mattered.

**Sharpened again 2026-08-10 by problem 8's fix stage and its second run. Four more rules, each
earned by a specific mistake made *while fixing* the previous mistakes:**

4. **Fixing a defect can move the failure from loud to silent — check what the *repaired* null
   model now scores.** The under-dispersion fix replaced a white reference measure with a Brownian
   one at the trailing scale, which is already almost the target's unconditional law. Under the old
   base, a generator that learned nothing produced an obviously broken blob; under the new one it
   produces a plausible, correctly-scaled, conditionally-uninformative market. Scoring the
   **zero-velocity null** — the model whose learned velocity field is identically zero, so its
   output *is* the reference measure — showed that both of the gates the fix stage had just added
   pass for it. **Whenever a fix makes the model's prior closer to the data, re-score every gate
   against the do-nothing model, not against the old defect.**
5. **Benchmark a statistic against the moment it actually has to match.** A ratio-of-dispersions
   statistic was benchmarked against the **median** of an empirical ratio, and the median was then
   held **constant**. The moment that binds is the **rms**, and the quantity set to zero (the
   ratio's own sd, 0.57) was the one that drove every downstream conclusion. That single
   substitution produced a published "~92 % structural collinearity, no amount of generator quality
   removes it" claim that is false (measured: 14 %), a projection that the study would need
   12–15× its sampling budget, and a pre-registration whose two headline predictions pointed the
   wrong way. **Two independent derivations were available and both give rms** — variance
   decomposition, and how Monte-Carlo noise pools across events.
6. **A pre-registration derived from an assumed law is not a pre-registration of the measurement.**
   The same quantity was projected twice from a *modelled* dispersion law and missed twice, by
   roughly 10× in opposite directions (3,000–3,800; then 30–120; measured 342). The prediction that
   did land — the analytic ODE-discretisation table, 0.997 predicted against 0.979 attained — was
   derived from the integrator's own arithmetic and needed no assumed law at all. **Pre-register
   from things you have measured or can derive exactly; where you must model, pre-register the
   model as the thing under test and say so.**
7. **"The generator is not the null" and "the generator is conditional" are different claims, and
   a volatility-memory check only supports the first.** A within-block `|r|` autocorrelation well
   above the iid floor proves the learned velocity field encodes temporal structure. It does *not*
   prove `μ̂_t` varies with `F_t` — a single unconditional within-block shape scores identically.
   The distinguishing criterion (skill against the reference measure) had been specified and was
   still unbuilt when the run happened, so half the blocking question went unanswered for want of a
   CPU-cheap check. **When a gate suite is redesigned around a new null, build the criterion that
   discriminates *that* null before spending the GPU-hour, not after.**

## Natural next steps (not started, listed for whoever picks this up)

1. Problem 1's masking counterexample → the missing two-sided Tauberian lemma.
2. Problem 4's Gap G2 (no-bluffing propagation) — now precisely the fence between rigidity and
   resonance; resolving it either way (propagation theorem, or an explicit bluffing-equilibrium
   branch) would close OP-A.
3. Problem 6's Cherny-Kurtz transfer for Volterra SVEs, or the MMP-style excursion-splicing
   route flagged as tractable.
4. Problem 1's validation bridge to xauusd_system's measured crossover horizons needs
   per-instrument τ_m (sign-autocorrelation cutoff) measurements that don't currently exist in
   either repo.
5. **Problem 7's mis-specification item — still hedge-ratio error, after a detour.**
   Theorem 4 shows that mis-*estimating* a correctly specified OU spread can only shrink the edge,
   never reverse it, and part (d) shows selection over a larger universe helps rather than hurts.
   That eliminates two of the standard explanations for observed edge decay and leaves
   mis-*specification* carrying most of the weight. The pre-registered real-data test
   (`applications/problem7_statarb_test_results.md`, 2026-08-06) was run on four NYMEX front
   calendar spreads with contractual `(+1, −1)` weights — no hedge ratio anywhere — and reported
   that the OU specification failed anyway, concluding that the open item was therefore *larger*
   than `η`-error. **The adversarial verification the same day withdrew that conclusion** (ROADMAP,
   OP1 real-data verification row): the test's PnL rule zeroes the increment on contract-handover
   days, and that increment is where essentially all of these spreads' measured mean reversion
   lives (`β` on non-handover days is +0.005 for HO and −0.003 for RB, against −0.55 and −0.64 on
   handover days), so the series that generates PnL fails to reject a unit root in all four
   instruments (ADF p = 0.13–0.92) even though the modelled level rejects at p ≤ 1e-4. The test
   removed one modelled-vs-traded wedge and introduced another. **Hedge-ratio (cointegration-vector)
   error therefore remains the sharpest open item.** What the test did leave behind, unaffected: a
   band-crossing rate 4–16× below what the matched OU implies (so the ergodic rate never runs over
   a realistic horizon), and an exact OU MLE that returns `ρ̂ ≥ 1` on 50–81 % of the very training
   windows the theorem tells the trader to use.
6. Problem 7's smaller residues, in decreasing tractability: rolling re-estimation (should beat the
   frozen-policy minimax constant); the finite-trading-horizon start-up correction; the exponential
   tail rate `λ` of the demeaned Dickey–Fuller functional analytically (measured 0.239 ± 0.003,
   plain-BM heuristic 1/4); the extreme-value law of the near-unit-root OU MLE (the missing piece
   for a sharp `N*`); uniformity of the `1/T` remainder as `c ↓ 0`.
7. **A real applied test now exists, has been run, and has been adversarially verified.**
   `applications/problem7_statarb_test_results.md` (pre-registered, frozen before any PnL was
   computed) reported **REFUTING of the model's applicability** on NYMEX CL/HO/RB/NG front calendar
   spreads. The verification pass (§10 of that file;
   `research/problem7_statarb/p7_realtest_adversarial_verify.py`) reproduces every number —
   including the committed null draws byte-exactly from the frozen seed — finds no look-ahead and a
   conservative cost model, and confirms the pre-data synthetic null validation was genuine. It
   then **downgrades the verdict on three grounds**: (a) the PnL rule deletes the contract-handover
   increment, which carries 124 % of HO's, 93 % of RB's and 55 % of NG's mean reversion (7 % of
   CL's — and CL is the one instrument that makes money), so the traded series is a
   unit-root process (ADF p = 0.13–0.92) and the matched-OU control could not exonerate the one
   pipeline element that mattered — a control that differs from a pure OU *only* in where the
   reversion sits reproduces the loss; (b) the pre-registered REFUTING criterion fires only because
   the batch-means construction silently discards the most recent (and profitable) third of CL's
   anchors (execution was faithful to the literal frozen rule, but the rule floor-divides) — under
   any batching that uses every anchor it fires 0 of 8, making the verdict AMBIGUOUS; and
   (c) one instrument supplies 91 % of the pooled statistic and the pooled result is not
   significantly below the martingale placebo (p = 0.16–0.23). **Read it as a NO-GO on rolled
   futures calendar spreads — which it robustly is, three of four losing money before costs — not
   as evidence about OP1.** Two by-products survive untouched and are worth reusing anywhere:
   `ŝ_MLE/ŝ_sample` (null = 1 under a true OU, measured 1 124–1 608 here) as a free pre-trade
   specification test; and the finding that on a martingale placebo the realised rate *improves*
   with training span 66.5 % of the time, so "more data helped" is not by itself evidence of a
   `1/T` estimation-error law. The same test on the xauusd_system data remains open and is now
   cheap — the machinery in `research/problem7_statarb/p7_realtest_*.py` is DGP-agnostic — but run
   it only on a **continuously quoted** series with no re-basing, and gate first on (i) a
   significantly negative loading of the *PnL-bearing* increment on the lagged signal and (ii) a
   band-crossing count within ~2× of `κτ/(√(2π)G(a*(c)))`. Carry the original caveat too: the
   theorem is about the expected long-run rate, not the dispersion of realised PnL over a finite
   horizon.

6. **Problem 8's gate stage — calibration is fixed; the blocker is now generator *skill*, and one
   design decision.** `notes/problem8_synthetic_market_transport/gate_stage_results.md` §I.7 lists
   the queue; ROADMAP's gate-stage section carries the costed version. In order:
   **(1)** the **A6 control-set decision** — control DIR on `[z_t, a_t, a_t·z_t]`, or promote
   `s_shape` to the DIR read-out, or declare the state × vol interaction in scope. This is a
   commissioning decision, not a fix, it has now been deferred through three sections, and it
   determines what the DIR family is even measuring; it needs `dev_signals.npz`, which is
   **still uncommitted for the third time**. `s_shape` clearing V2c at `N = 256` (λ⊥ 0.946) while
   `s_dir` does not is a real new argument for option (b), against which `s_shape` is also the
   weakest DIR arm in the diagnostic.
   **(2)** implement **§7.4(d4)** (CRPS/log-score skill against the reference measure) — CPU-cheap,
   specified twice, unbuilt, and it is the only proposed criterion that tests conditional content.
   **(3)** two nearly free discriminators on the ~0.6 ACF amplitude deficit before the 12 GPU-h
   ladder: re-measure §7.4(b) at 4× ODE steps from paths the calibration block already draws, and
   checkpoint the ACF amplitude at 10/20/40 epochs.
   **(4)** fix the **V2b selection instability** (it silently re-selected `bins` 16 → 12 between
   runs, 9× worse bias, moving the MAG estimator) and either check or regenerate `gate_v2.json`'s
   four `false` verdict flags. **(5)** measure `N` at {256, 512, 1024} rather than acting on the
   projected 342. **(6)** then the capacity ladder, V0, V1, V4, V3.
   Re-runnable verification: `p8_adversarial_verify.py` and `p8_review_fixes.py`.
   **Do not rent the 4090 for the frozen protocol until §7.6(i) and §7.6(iv) are genuinely cleared**
   — the pipeline is validated and ran the full dev configuration in 11.3 minutes, so the cloud
   step is a solved problem waiting on the science, not the other way round.
