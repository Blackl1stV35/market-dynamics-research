# Synthesis — results across the surveyed open problems

2026-08-02 (problems 1–6); **updated 2026-08-06** with survey area #6 / problem 7;
**updated 2026-08-09** with survey area #7 / problem 8 (design + gate stage, in progress);
**updated 2026-08-10** with problem 8's second dev-scale gate run and its adversarial verification;
**updated 2026-08-11** with problem 8's third dev-scale run — the first measurement of design
§7.4(d4), the first positive result in the problem — and its adversarial verification;
**updated again 2026-08-11** with problem 8's **fourth** dev-scale run and its verification —
the first *direct*, baseline-free measurement of the directional hypothesis, the discovery that
the comparison arm every prior statistic was measured against is worse than a constant, and the
decision to **stop the hypothesis-testing investigation there**.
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
| 8 | Synthetic-simulation transport displacement as a lead indicator (survey area #7) | applied, empirical | **INCONCLUSIVE by the design's own rule, and STOPPED there — with a measured direct null as the substantive finding. Design frozen-pending, gate stage complete as an investigation, NO OOS number ever computed, total GPU spend ~40 minutes.** Four dev-scale rounds and six adversarial passes. **The DIRECTION hypothesis — the commissioning question — now has a direct, baseline-free measurement for the first time: `ρ(s_dir, Y_{t+h}) = +0.0017`, CI [−0.058, +0.059]; A6-controlled −0.0120, CI [−0.063, +0.043]; every rung of the ablation ladder inside its own CI on Pearson, Spearman and Kendall alike.** It is **not refuted and not supported**: resolution at dev scale is ±0.05, i.e. 2.2× the pre-registered `ρ_floor` of 0.025, so genuine uncertainty survives only in the band `ρ ∈ (0.018, 0.05]` and only at a full protocol scale the design's own gates forbid buying (§7.6(iv) fires for the fourth consecutive run; §7.6(i) is not cleared). Two further findings make the stop decisive rather than merely cautious. **(a) The comparison arm the hypothesis is *defined against* does not work**: arm D's return head has out-of-sample **R² = −0.406** — worse than forecasting a constant, optimal shrinkage −0.005 — while the same network's log-RV head is fine (R² = +0.285), and arm S's *own* location head on identical inputs is properly shrunk (amplitude 0.121× the outcome's, versus arm D's 0.633×). So every `S vs D` statistic in the whole record was measured against a broken baseline, §7.6 clause 3's `ΔR²_OOS > 0` guard is currently **un-protective**, and the one apparently-significant DIR statistic of the run (`ρ(m̂, Y − f^D) = −0.073`) is **96 % an `m̂ ↔ f^D` agreement term** that vanishes to +0.006 when `f^D` is given a free coefficient. **(b) That exposes a specification defect in the design's own primary test** — P1's null `E[(Y − f^D)s] = 0` is the orthogonality condition of an *efficient* forecast, so it is false a priori against an inefficient one: the same *class* of defect §1.1 rejected Giacomini–White for. Amendment **A10** re-states P1 in Chong–Hendry form with the baseline entered freely; P2 (`ΔR²_OOS`) was already immune. The one prior positive DIR-relevant number (an indirect CRPS back-solve giving `ρ ≈ 0.035–0.048`) is **not corroborated** by the direct measurement and was retired by the same pass that produced it. Prior status, all of which stands: The commissioning hypothesis was restated (Proposition 1: a simulator cannot lead its own conditioning set, so the testable residue is *comparative*) and the proposed quantum-classical RBM was replaced by **Arm Q0**, which has been **run and closes the quantum route on the user's own data**: the exactly-enumerated negative phase beats CD-25 by only ~0.47 nats and the capacity ladder is flat, so a better sampler has nothing to buy. G1/G2/positive control **PASS**. Three dev-scale runs and five adversarial passes later, the gate stage has falsified four things before any OOS number exists — a 4× generator under-dispersion (root-caused to the flow's **reference measure**, not to training, and **fixed**: dispersion ratio 0.26 → **0.979**, and 1.0035 once the paired discretisation drift is accounted for, against an analytic prediction of 0.997 made in advance); the design's own claim that the primary signal is "~92 % structurally collinear with a baseline input, and no amount of generator quality removes it" (**arithmetically wrong**; amendment A6, and the control set is now an open design decision); its two *new* gates, both of which pass for a generator that has learned nothing; and, in the third run, **discretisation as the explanation for the fidelity failure** (a common-random-numbers paired check: 4× the ODE steps buys ×1.03 of a needed ×1.68). **The third run also produced the problem's first positive result.** Design §7.4(d4) — CRPS skill against two conditionally uninformative references — passed on both: the generator beats the flow's own reference measure by +1.854 % and the *harder* primary reference (that same null handed the correct pooled fat tail for free) by **+0.787 %, CI [+0.215, +1.305], p = 0.00275**. So `μ̂_t` carries real conditional information. It is **not in the location**: that component is significantly *negative* (−0.572 %, CI [−1.052, −0.137]) — a fifth outcome the pre-registration never enumerated — and the adversarial pass (§M) shows the run does **not** determine whether the pass is carried by conditional scale or shape, because the `R5` reference is mis-scaled by 15.8 % by construction (`W` is not standardised). **`skill_d4` is a property of the GENERATOR, not of the transport signal**, so it does not touch L2/L3 for either family — and at run 4, with the `R5` reference corrected, the split is finally determined: conditional **scale +0.723 %** and conditional **shape +0.703 %**, both significant and roughly equal, with the location channel significantly negative (−0.577 %). The primary skill survives a level-optimised reference (+0.753 %), bounding the train→eval drift objection; the standing sensitivity is that under the *plug-in* ensemble CRPS it would be +0.459 %, p = 0.068, i.e. would not pass. **Final verdict: NO-GO on the 60–120 GPU-h frozen protocol; DIR INCONCLUSIVE and stopped there, with the direct null as the finding and the scientific prior now decisively bearish on direct evidence rather than on accumulated nulls; MAG's only positive is a generator-fidelity result, and the transport statistic's incremental content has never been tested in either family.** |

**Zero refutations across all seven** (problem 8 reached no verdict: its gate stage returned a
design-compliant INCONCLUSIVE, with a measured direct null as the substantive finding, and stopped
there rather than buying a protocol its own gates forbid).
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
  **Added 2026-08-11 — a fidelity criterion that can distinguish "learned the conditional law"
  from "learned the marginal law", which the scale-invariant checks and the calibration checks
  both cannot.** The construction (design amendment A7, `p8_skill.py`) is a CRPS skill score
  against a *ladder* of conditionally uninformative references, all `F_t`-measurable and all free:
  the generative model's own reference measure `N(0, σ̂_t√60)`; and — made primary here, before any
  number existed — that same null **handed the correct pooled marginal shape** estimated on the
  training region. The second is the one that matters: on real BTCUSDT the model beats the first
  by +1.854 % and the second by only **+0.787 %**, so **58 % of the naive headline is nothing but
  having the right unconditional fat tail**, which the harder reference charges for and the
  literal pre-registration did not. The criterion has measured discrimination in both directions
  (a zero-velocity generator scores *negative* against the shape-matched reference; a 256-member
  draw from the reference law itself scores −0.019 % with a CI covering zero). **Any conditional
  generative model whose reference measure is already scaled by an observable — which is most
  financial ones — needs this check, because every scale-invariant and every calibration criterion
  in common use is passed by a model that has learned nothing conditional at all.** Two
  construction warnings, both earned: use the *fair* ensemble CRPS or the criterion's strictness
  becomes a function of the path count; and standardise the empirical shape law before plugging
  model quantities into it, or the location/scale/shape decomposition silently mis-attributes its
  own channels (§M.2). Applied at the fourth round with the second warning fixed, it splits the
  pass cleanly: **conditional scale +0.723 % and conditional shape +0.703 %, both significant and
  roughly equal**, location significantly negative, and the whole thing surviving a
  level-optimised reference (+0.753 %) that bounds the train→eval drift objection.
  **Added 2026-08-11 (fourth round) — a portable negative result about forecast-comparison tests
  themselves.** The standard incremental-content test regresses a baseline's *forecast error* on
  the candidate signal, `E[(Y − f^D)·s] = 0`. That null is the orthogonality condition of an
  **efficient** forecast; against an inefficient `f^D` it is false *a priori* for every
  `F_t`-measurable `s` correlated with `f^D`, and the rejection it produces is uninterpretable —
  structurally the same objection that invalidated Giacomini–White for this design (§1.1) and, as
  far as the searches here found, not stated about the encompassing form. Measured live: a baseline
  with OOS R² = **−0.41** produced a "significantly negative" incremental statistic of which
  **96 %** was the signal↔baseline agreement term, vanishing to zero the moment the baseline was
  given a free coefficient; a *replicated* "the baseline under-fits its own input" finding turned
  out to be **70 %** the baseline's own spurious loading. **The Chong–Hendry / Fair–Shiller form
  (baseline entered freely, `δ̂` reported as a health diagnostic) is the fix, an `ΔR²`-style
  comparison that estimates every coefficient freely is already immune, and the baseline's own R²,
  optimal shrinkage and error-orthogonality belong in every run's output as first-class
  diagnostics.** A companion diagnostic tell, also portable: when a forecaster is worse than a
  constant on a near-unpredictable target, compare its emitted amplitude against another arm on the
  identical information set — here a generative arm's location head sat at 0.12× the outcome's sd
  where the direct forecaster sat at 0.63× — because that separates "the target is unforecastable"
  from "this head has no shrinkage".

## What stayed open, honestly

Full nonlinear resolution of problems 4 and 6, and the localization lemma in problem 1, are
real open mathematics — not because the attempts were weak, but because (per the original
survey's own depth ratings) these were flagged low-probability-of-clean-win going in. That
calibration held. "Still open, here's the exact fence" was the correct outcome for the hardest
targets, and is now a documented, precise fence rather than a vague one.

**Problem 8 is open in a different sense: it was stopped mid-protocol, by design, with a measured
null in hand.** The hypothesis was never tested and must not be, because two of the design's own
pre-registered INCONCLUSIVE triggers are live (§7.6(i) — four of five binding V2 flags fail, plus
`V2b_selection_stable` — and §7.6(iv) — §7.4(b) fails for the fourth consecutive run). That is the
intended behaviour of a gate stage whose whole point is that inconclusiveness is discovered
*before* the answer is seen rather than claimed after it. **What is new at the fourth round is that
"inconclusive" is no longer the *only* thing the stage can say.** The primary signal's directional
content has now been measured **directly and baseline-free** — `ρ(s_dir, Y) = +0.0017`
[−0.058, +0.059], A6-controlled −0.0120 [−0.063, +0.043], with every ablation rung inside its own
CI on Pearson, Spearman and Kendall — so the bearish prior rests on evidence about the signal
rather than on an accumulation of nulls. **The honest fence: uncertainty survives only in
`ρ ∈ (0.018, 0.05]`, at a scale the gates forbid buying.**

**Two findings from the fourth round are worth more than the null itself, because they invalidate
what came before rather than extending it.** First, **the comparison arm the hypothesis is defined
against does not work**: arm D's return head has OOS R² = **−0.406**, worse than a constant, with
an optimal shrinkage of −0.005 — while the same network's log-RV head is fine (+0.285) and arm S's
*own* location head, on identical inputs at identical capacity, is properly shrunk (amplitude
0.121× the outcome's against arm D's 0.633×). So the defect is a free, unanchored quantile head
rather than an unforecastable target, every `S vs D` number ever computed here was measured against
it, and §7.6 clause 3's `ΔR²_OOS > 0` guard is currently **un-protective** — buying the frozen
protocol before this measurement could have manufactured a REJECT out of the baseline's condition
alone. Second, and consequently, **the design's own primary test carries a specification defect**:
P1's null `E[(Y − f^D)s] = 0` is the orthogonality condition of an *efficient* forecast, false a
priori against an inefficient one for every `F_t`-measurable `s` correlated with it — the same
*class* of defect §1.1 rejected Giacomini–White for. It is exactly what produced the round's one
apparently-significant DIR statistic (`ρ(m̂, Y − f^D) = −0.073`, of which 96 % is an `m̂ ↔ f^D`
agreement term, collapsing to +0.006 with `f^D` free). Amendment **A10** re-states P1 in
Chong–Hendry form with the baseline entered freely; P2 was already immune, so **the design has one
sound and one unsound primary statistic, and only the unsound one was ever computed.**

**The open question moved three times, and the third move is the one that produced an answer.**
It was "can this generator produce a *calibrated* conditional law?" — **answered yes** (dispersion
0.26 → 0.979, and 1.0035 once the paired discretisation drift is accounted for, by a root-cause
fix to the flow's reference measure that predicted its own result before the run). It became
"does the generator carry any conditional information at all, now that the reference measure hands
it the marginal law for free?" — and on 2026-08-11 that was **measured for the first time and
answered YES**: design §7.4(d4)'s CRPS skill clears both binding references, including the harder
primary one (the conditionally uninformative null handed the correct pooled fat tail as well),
at **+0.787 %, CI [+0.215, +1.305], `p_le_zero` = 0.00275**, stable across all four bootstrap
block lengths. **That is the first positive result in problem 8.** It is now a third question, and
these three must not be merged:

1. **Where is the conditional content? — ANSWERED at round 4.** *Not* in the location: that
   component is **−0.577 %**, CI [−1.032, −0.173] — a **fifth** outcome the pre-registration never
   enumerated (it foresaw a CI straddling zero, not one excluding it from below). Whether the pass
   was carried by conditional *scale* or *shape* was undetermined at round 3, because the reference
   splitting those channels (`R5 = m̂ + ŝ·W`) had width `sd(W)·ŝ = 1.186·ŝ`, **15.8 % wide** of the
   generator's calibrated scale. With `R5` re-scored at `ŝ/sd(W)`: **conditional scale +0.723 %
   (CI [+0.278, +1.158]) and conditional shape +0.703 % (CI [+0.440, +0.977]) — both significant,
   at roughly equal size**, i.e. about half of what round 3 attributed to scale alone. The
   train→eval level-drift objection is also bounded and answered: R3's own level fitted to the
   evaluation window (optimal `λ = 0.92`) still leaves **+0.753 %, CI [+0.164, +1.306]**, so only
   ~0.10 pp of the headline is level drift. **The one sensitivity that must travel with any quote
   of it:** under the *plug-in* ensemble CRPS the primary is +0.459 %, CI [−0.142, +1.022],
   p = 0.068 — it would **not** pass. The fair estimator is correct and was pre-registered, so the
   pass stands, but 46 % of the headline is the finite-ensemble correction.
2. **Is the ~0.6 ACF amplitude deficit under-fitting or structural?** One branch is now **closed**:
   with common random numbers, the same base draws integrated at 8 and 32 ODE steps move the
   excess ratio by only ×1.008–1.062 where closing the gap needs **×1.68**, so discretisation is
   dead as an explanation. That leaves under-fit (the capacity ladder) against structural to
   marginal-velocity flow matching (a design change — stochastic-volatility or heavier-tailed
   reference measure, or a per-path latent), and §7.4(d4)'s decisive conditional content shifts
   weight toward *structural*: a model under-fit enough to lose 40 % of within-hour volatility
   clustering is an odd model to deliver that. One ~1 GPU-h experiment discriminates (ACF
   amplitude checkpointed at 10/20/40 epochs); it should be bought *after* the scope decision, not
   before.
3. **Does any of this bear on the commissioning question? — MEASURED at round 4, and the answer
   is a null.** `skill_d4` is a property of the **generator**, not of the transport functional, so
   it never spoke to L2/L3 for either family. The transport signal itself now has a direct,
   baseline-free measurement: `ρ(s_dir, Y) = +0.0017` [−0.058, +0.059]; A6-controlled **−0.0120**
   [−0.063, +0.043]; `s⁻` +0.0145, `s_static` +0.0487, `s_shape` −0.0429, `s_loc` +0.0119,
   `m̂` +0.0038 — all inside their own CIs, with Spearman/Kendall/sign-agreement null as well
   (largest |Spearman| 0.031, smallest p 0.090, every sign-agreement within 0.008 of a coin flip).
   The round-3 indirect inference (`ρ ≈ 0.035–0.048`, back-solved from a CRPS penalty under an
   assumed noise model) is **not corroborated** — three independent direct estimators put it at
   0.004–0.017 — though it is **not refuted**, since the direct CI does not exclude it. The label
   stays **INCONCLUSIVE**: resolution ±0.05 is 2.2× `ρ_floor`; §7.6(iv) fires a fourth time and
   §7.6(i) is not cleared; and the comparison arm is broken, so L2/L3 have never been meaningfully
   tested in either direction. **What changed is the ground the bearishness stands on** — direct
   evidence about the signal, not an accumulation of nulls against a baseline.

Also settled at round 4: the A6 control-set decision's one un-measured input. `s_disp` lies
**exactly** in the span of `[z_t, a_t, a_t·z_t]` (residual 1.9 × 10⁻⁸, confirming the algebraic
argument the decision rested on), what survives the full control set is the entropic map's
non-affine remainder `s_shape` rather than trailing-state leakage, and the resolution cost of the
wider control set is **+3 % on `N*`** — not the order-of-magnitude blow-up the decision's own "most
pessimistic reading" allowed for.

Two measurements here generalise beyond problem 8. **(a) `N*`, the sample size an estimator needs,
is a random variable across model training draws** — 340 / 442 / 366 across three draws of an
*identical* procedure whose validation loss agrees to 4 significant figures, because the
calibration gate instruments only one of the three readout coordinates the estimator actually uses.
Any sample-size sweep at a single seed will re-measure training variance and call it a convergence
exponent. **(b) Which resolution binds is a calculation, not a judgement.** Raising the path count
buys only *Monte-Carlo* resolution — it lowers the attenuation λ = 0.821, moving ρ = −0.0120 to
−0.0146 — while what binds is *event-count* resolution, which no amount of sampling supplies. That
is what makes "stop, do not buy the sweep" arithmetic rather than fatigue.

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

**Sharpened again 2026-08-11 by problem 8's third run and its verification. Three more rules,
each earned by a specific mistake in the criterion that finally produced a result:**

8. **A decomposition reference must be standardised, or it silently re-attributes the channels it
   was built to separate.** The CRPS skill criterion split its pass into location / scale / shape
   by substituting the model's own predicted location and scale into a fixed empirical shape law
   `W`. But `W` was the *pooled standardised outcome* with `sd(W) = 1.186`, not 1 — so the
   "location **and scale**" reference actually carried `1.186 ×` the model's scale, sat 15.8 %
   wide of the calibrated width, and moved somewhere between −0.57 % and +0.41 % of CRPS purely on
   that offset, against channel estimates of +0.995 % and +0.359 %. The **binding** comparison was
   untouched, because it never used that reference. **Whenever a reference is formed by plugging a
   model quantity into a slot of an empirical law, check what the resulting law's moments actually
   are — the slot's *name* is not its *meaning*.**
9. **A negative estimate is not the same as no evidence, and the null it should be tested against
   is rarely zero.** The location component came back significantly *negative*, which reads as
   bearish and was reported that way. But substituting *any* independent zero-mean shift into an
   otherwise-correct reference raises CRPS, so the informative null is not "skill = 0" but "skill =
   the penalty a pure-noise shift of the observed magnitude would cost" — computable by simulation
   from two numbers the run already reports. Against **that** null the observed penalty is 2.2–3.3 σ
   *too small*, i.e. the same number that looked like evidence against the hypothesis is weak
   evidence **for** it. **State the uninformative null explicitly and score against it; a
   proper-scoring-rule decomposition has a non-zero null almost everywhere.**
10. **A sample-size requirement measured at one training seed is a measurement of training
    variance.** Two runs of an *identical* procedure on fresh pods — same data, same anchors, same
    epochs, validation loss agreeing to 4 significant figures, calibration to 0.3 % — differed by
    11.7 % in the estimator's Monte-Carlo noise and therefore by **30 %** in the required sample
    size. The reason is a gate-coverage gap: the calibration block instruments only one of the
    three readout coordinates the estimator consumes, so the gate is structurally blind to what
    moved. **Any `n`-sweep must run at least two model seeds and report calibration on every
    coordinate the statistic actually uses, or it will fit an exponent to seed noise.**

**Sharpened again 2026-08-11 by problem 8's fourth run and its verification. Three more rules,
and the first of them is the most portable thing the whole problem produced:**

11. **Measure your baseline before you interpret anything measured against it — and a comparison
    test whose baseline is entered at a forced coefficient of 1 inherits every one of its errors.**
    The design's primary test regressed the baseline's *forecast error* on the signal, i.e.
    `E[(Y − f^D)·s] = 0`. That null is the orthogonality condition of an **efficient** forecast; the
    moment `f^D` is inefficient it is false *a priori* for every `F_t`-measurable `s` correlated
    with `f^D`, and it fails in whichever direction that correlation points. Here the baseline's
    out-of-sample R² was **−0.41** — worse than forecasting a constant, optimal shrinkage −0.005 —
    and the test duly produced a "significantly negative" result of which **96 % was the
    signal↔baseline agreement term**, collapsing to zero the instant the baseline was given a free
    coefficient. Four rounds of `S vs D` statistics, and a replicated "the baseline under-fits its
    own input" finding that turned out to be **70 % the baseline's own spurious loading**, were all
    measured against it. **Report the baseline's own R², shrinkage and error-orthogonality in every
    run as a first-class diagnostic, and prefer the Chong–Hendry / Fair–Shiller encompassing form
    (baseline entered freely, `δ̂` reported) to any differenced form.** Note the asymmetry that made
    this findable: an `ΔR²_OOS`-style comparison that estimates every coefficient freely is immune,
    so a design carrying both statistics has one sound and one unsound test — and it is worth
    checking which one you have actually been computing.
12. **"Worse than a constant" is a diagnosis about regularisation, not about capacity or the
    target.** The tell was that the *same network's* other head was fine (R² +0.285) and that a
    second arm on the identical information set, at identical capacity, emitted a location forecast
    with **0.12×** the outcome's amplitude where the broken one emitted **0.63×**. So it was not
    "the target is unforecastable, every arm looks bad": one arm handled exactly that situation
    correctly, because its architecture anchored it (a generative flow's reference measure pins the
    location when the learned field contributes nothing) and the other had a free head with no
    anchor and fitted noise at full amplitude. **When a forecaster is worse than a constant on a
    near-unpredictable target, look for the missing shrinkage / early stopping / validation
    selection before reaching for the capacity ladder.**
13. **Deciding to stop is a claim, and it should be audited like one.** The test is not whether the
    stop is comfortable but whether the stopping document behaves against its own interest: it kept
    the label at INCONCLUSIVE rather than promoting a measured null to a verdict; it retired its own
    best pro-hypothesis evidence on direct measurement; the items it added to the list were the two
    that *invalidate* prior conclusions; and the purchases it declined were declined on an
    arithmetic argument (path-count resolution cannot move a statistic whose event-count CI is what
    binds) rather than on cost. **A stop that fails any of those four is fatigue wearing a
    verdict's clothes.**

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

6. **Problem 8's gate stage — CLOSED as an investigation. Three free documentation items, then
   conclude. Nothing left needs a GPU.**
   `notes/problem8_synthetic_market_transport/gate_stage_results.md` §P.5.2 / §Q.8 carry the list;
   ROADMAP's gate-stage section carries the reasoning. **No RunPod spend is justified** — the single
   decisive fact is baseline-free and already measured: the transport-specific component of the
   primary signal does not correlate with the outcome. In order:
   **(1)** write **amendment A10** — P1 in Chong–Hendry form with the baseline forecast entered
   freely and `δ̂` reported as a baseline-health diagnostic, the differenced (δ ≡ 1) form reported
   but never binding. Free, and it must be dated *before* any OOS number exists. Record alongside it
   the implementation gap that §N.1.5's A6 control set is in `design.md` but not in `cmd_dev`.
   **(2)** **diagnose arm D's return head** (OOS R² = −0.41) and re-score every `S vs D` statistic
   in the record against a corrected baseline. It cannot rescue DIR — a *working* baseline makes L3
   strictly harder, and the suppression bound says even an implausibly good repaired baseline moves
   the partial correlation to −0.03, inside the CI and the wrong sign — but it is the only
   outstanding item that *invalidates* prior conclusions rather than extending them. Scope
   regularisation/early stopping with the rung, not the rung alone.
   **(3)** carry `skill_d4`'s plug-in CRPS sensitivity with every future quote of its headline
   (+0.459 %, p = 0.068, i.e. it would not pass under that estimator), restoring a standing
   condition the fourth round's write-up dropped.
   **(4)** then **conclude**: DIR **INCONCLUSIVE** by §7.6's own rule with the direct null as the
   substantive finding; MAG's `skill_d4` as the one positive, and a *generator* property; the
   transport functional's incremental content untested in both families and unlikely on this
   evidence. §7.6's INCONCLUSIVE branch is a complete, reportable outcome under the commissioning
   instruction's "no partial complete", precisely because it is evaluable before any OOS number
   exists — which is what four rounds have now done.
   **Explicitly do not buy:** the capacity ladder in full, V0/V1/V4, the V3 re-run, the
   `N ∈ {256, 512, 1024}` sweep, or the 60–120 GPU-h frozen protocol. If the problem is ever
   resumed, what it inherits is: a validated pipeline that runs the full dev configuration in ~9
   minutes, a calibrated generator with demonstrated conditional scale *and* shape content, a
   settled control set whose resolution cost is measured at +3 %, a broken arm D, an unwritten A10,
   a fidelity gap that four rounds could not attribute to discretisation or to capacity, and four of
   five binding V2 flags still failing.
   Re-runnable verification: `p8_verify_section_Q.py` (independent recomputation of the fourth
   round), `p8_verify_section_P.py`, `p8_verify_section_L.py`, `p8_adversarial_verify.py`,
   `p8_review_fixes.py`.
