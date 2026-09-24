# Synthesis — results across the surveyed open problems

2026-08-02 (problems 1–6); **updated 2026-08-06** with survey area #6 / problem 7; **updated 2026-08-10** with problem 7 attempt 2 (hedge-ratio error) and its adversarial verification; **updated 2026-08-11** with problem 7's **third** applied test (the first on a genuine estimated-`β` pair) and its adversarial verification.
2026-08-02 (problems 1–6); **updated 2026-08-06** with survey area #6 / problem 7;
**updated 2026-08-09** with survey area #7 / problem 8 (design + gate stage, in progress);
**updated 2026-08-10** with problem 8's second dev-scale gate run and its adversarial verification;
**updated 2026-08-11** with problem 8's third dev-scale run — the first measurement of design
§7.4(d4), the first positive result in the problem — and its adversarial verification;
**updated again 2026-08-11** with problem 8's **fourth** dev-scale run and its verification —
the first *direct*, baseline-free measurement of the directional hypothesis, the discovery that
the comparison arm every prior statistic was measured against is worse than a constant, and the
decision to **stop the hypothesis-testing investigation there**.
**updated 2026-09-25** with problems 20-27 (FinML autonomous drive, survey area #11): see the section "Problems 20-27 (FinML autonomous drive), consolidated 2026-09-25" at the end of this file. Problems 9-19 have no entry in this file.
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
| 7 | Break-even data span for OU stat-arb (survey area #6) | high tractability | **SOLVED (a),(b); (c) as a sketch; (d) REFUTED-as-posed and restated** — the strongest single result in the programme: an explicit, adversarially verified `1/T` law for the plug-in Bertram policy. Priority for the *oracle-side* closed forms lost to a contemporaneous preprint (see below); the estimation layer is untouched by anyone. **Pre-registered real-data test run 2026-08-06 and then adversarially verified the same day: every number reproduces (byte-exactly from the frozen seed) and there is no look-ahead, but the verdict is DOWNGRADED from REFUTING to a NO-GO on the instrument — the PnL rule deletes the monthly roll increment, which carries 124 % of HO's, 93 % of RB's and 55 % of NG's measured mean reversion, so the traded series is a unit-root process in all four cases and the test could not bear on OP1's applicability**. **Attempt 2 (2026-08-07/10, branch `problem7-statarb-hedgeratio`) closes the programme's own sharpest open item, hedge-ratio error, and was adversarially verified 2026-08-10: CONFIRMED at `χ = 0` at every level, with one DOWNGRADE (the `χ ≠ 0` rate theorem omits a channel linear in `β̂`'s error) and no refutation.** **Third applied test 2026-08-11 (branch `applications/problem7-statarb-realpair`) — the first ever on a genuinely *estimated* hedge ratio: verdict NOT RUN on a pre-registered clause, adversarially verified the same day and CONFIRMED (the verdict reproduces from independent code and is robust to every specification tested), with five write-up corrections. Neither theorem has yet been confirmed or refuted on data, and no live edge is supported.** |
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
- **Problem 7, attempt 2 (2026-08-10): the same theory for the *cointegrating vector*, which is
  the mis-specification the whole programme kept pointing at.** Engle–Granger hedge-ratio error
  enters at **two orders at once**. Super-consistency (`|β̂ − β₀| = O_p(1/T)`) is *exactly*
  cancelled by the `I(1)` regressor's `O_p(σ_B√T)` displacement at the moment trading starts, so
  there is a **static** channel at the *same* `1/T` order as attempt 1's, and it is
  **1.64–2× the entire attempt-1 shortfall at every cost level** (up to `11×` for correlated
  legs); and a **new `κτ/Θ²` dynamic** channel with no attempt-1 analogue, which depends on the
  *trading* horizon rather than the training span. It all collapses back into attempt 1's own
  shape, `R = Π̃*[1 − 𝒜_eff/(κT)]` with `𝒜_eff = 𝒜 + ℬ + 𝒞·(τ/T)` — one curvature number times
  four additive variance channels — carried by universal Brownian constants
  (`g₁ = 10.7583`, `g₂ = 2` exactly, `g₃ = 197.129`) tied together by an exact identity
  `g₄/4 + g₅ = g₂ + g₁`. Two consequences worth carrying: **Engle–Granger exactly triples the
  location-error variance** at orthogonal legs (`6/Θ` against `2/Θ`), so attempt 1's
  "`μ` not `κ`" inversion is *reinforced* (the location channel's share rises from `≥81.9%` to
  `≥93.1%`); and **self-protection survives in sign but not in rate** — cumulative PnL
  `→ +∞` a.s. for *every* training draw, yet the rate decays like `τ^{−1/2}` and the interim
  drawdown is a.s. unbounded, which reconciles attempt 1's Theorem 4 with Holy–Cerny's
  "unbounded losses" warning as statements about *different quantities*. The adversarial pass
  re-derived every step by hand, proved the one Monte-Carlo-only algebraic step symbolically,
  rebuilt every number with code that imports nothing from the attempt, and found one real gap:
  at `χ ≠ 0` the adiabatic hypothesis omits a channel that is **linear** in the hedge-ratio
  error (measured at `230σ`), in the unfavourable direction.
- **Problem 7, applied round 3 (2026-08-11): validate the *gates* on ground truth, not only the
  statistics.** The third pre-registered test — Binance spot×spot cross-coin pairs, `β` by
  Engle–Granger, 1 596 pairs screened, panel of 6, and the first round in this programme whose
  hedge ratio is actually *estimated* — returned **NOT RUN** on its own frozen clause and then
  explained why with two measurements that are worth more than the verdict. (i) **`κ` collapsed
  market-wide**: median `Θ@730d` over all 1 596 screened pairs fell 14.36 → 2.52 between the two
  halves of a 5.6-year sample, by the *same* factor for the 1 450 pairs the screen rejected as for
  the 146 it admitted — so this is a regime change in the instrument class, not a winner's curse,
  and out of sample 92–93 % of pairs fail the reversion-speed gate regardless of screening.
  (ii) **Two of the design's own gates were then run on exact Model M and found blind**: the
  anchor-local cointegration gate passes at 0.90 on an exactly-cointegrated pair at the screening
  `κ` and at ≤ 0.14 at the realised one (so "6 of 6 pairs fail" is a statement about the gate's
  power, not the pairs), and the theorem-calibrated `β`-stability statistic `Z_β` moves only
  0.82 → 0.99 as a `β₀` random walk is swept from zero to **five times `β₀`'s own size**. The
  generalisable products are a **checkable pre-flight condition** — freeze a design only if exact
  Model M passes its own anchor-local gate at ≥ 50 % in simulation — and a **correction to the
  theory's own diagnostic**: Proposition 1's predicted `sd(β̂)` is ≈ 0.24 on a 400-day block
  against `β̂ ≈ 0.63`, so any statistic standardised by it is comparing a drift signal to a noise
  floor of the same size.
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

**And, after three applied rounds, problem 7's empirical side stayed open too — which is the
programme's most instructive negative.** The theory is settled: OP1 and the hedge-ratio extension
are proven and adversarially verified. **Neither has ever been confirmed or refuted on data.**
Test 1 (NYMEX calendar spreads) failed at the *instrument* — the traded series was not the modelled
series, because the reversion lived inside a monthly roll no position holder can hold through.
Test 2 (crypto perp–spot basis) failed at the *regime* — the cost-to-volatility ratio moved
1.32 → 4.86 between calibration and evaluation, and one instrument passed the screen. Test 3
(cross-coin spot pairs, the first with a genuinely estimated hedge ratio) closed both of those
holes and *measured them absent*, then failed at the one parameter it had gated on rather than
defended: reversion speed, which fell 5.7× across the whole 57-symbol universe between the sample
halves. Three rounds, three strictly more sophisticated obstructions, each one correctly predicted
by the previous round's post-mortem and each one displaced by the next.

The honest reading of the exploratory numbers in round 3, after adversarial verification, is that
they are **not** evidence for the hedge-ratio mechanism: the headline significance test
(`D_trip > 0`) is non-negative by construction and 99.5 % of its pooled value comes from that
non-negative term; the one clean clause is graded inside a factor-7.7 band against a null
mis-calibrated in `κ` for half the panel; and the two quantities that are *not*
construction-guaranteed both point away from the model — the induced random-walk share is 14–77 %
where the theorem says a few percent, and the cross channel `χ²g₅ ≥ 0` measures −3.6 to +3.3.
**No live, implementable statistical-arbitrage edge is supported by anything in this programme**,
and round 3 computed no PnL number at all, by design and in advance.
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

**Sharpened again 2026-08-11 by problem 7's third applied test: validate the *gates* on ground
truth, not only the statistics — and check whether your test statistic can fail.** That round
validated every *statistic* against matched simulation before freezing, which caught two unusable
ones. It did not do the same for its *gates*, and both blocking gates turned out to be blind:
the anchor-local cointegration gate passes at 0.90 on an exactly-cointegrated series at the
calibration `κ` and at ≤ 0.14 at the realised one, and the `β`-stability gate is insensitive to a
`β₀` random walk five times `β₀`'s own size. A gate that fires tells you nothing until you know
what it would have said on data that obeys the model. **The adversarial pass added a second rule of
the same family**: before reading a rejected null as evidence, check whether the statistic could
have gone the other way — that round's headline test (`D_trip > 0`, pooled `p = 0.0021`) is
non-negative anchor-by-anchor by construction, and 99.5 % of its pooled value comes from the
non-negative term. Rule going forward: for every primary statistic, state the configuration of the
data that would make it fail, and confirm that configuration is reachable.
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
5. **Problem 7's mis-specification item — hedge-ratio error — is THEORY-COMPLETE, the third
   applied test has now been RUN on a genuine estimated-`β` pair, and it did not get far enough
   to test the mechanism. A fourth is needed, and its requirements are now specific.**

   *Round 3 (2026-08-11, `applications/problem7_statarb_realpair_results.md`; verified the same
   day, CONFIRMED).* Binance spot×spot cross-coin pairs, `β` by Engle–Granger, 1 596 pairs
   screened on the first 40 %, 146 admissible, symbol-disjoint panel of 6 stratified on `χ̂²`.
   Verdict **NOT RUN** on the frozen anchor-local-admissibility clause and, independently, on the
   `β₀`-drift-null clause. Attributed: `κ` collapsed market-wide (median `Θ@730d` 14.36 → 2.52
   over all 1 596 pairs, same factor for rejected as for admitted), so the cointegration gate lost
   its power rather than detecting broken cointegration; and `Z_β`, the gate meant to screen for
   drifting hedge ratios, is blind to a `β₀` random walk five times `β₀`'s own size. The rate and
   path arms were declared NOT RUN *in advance* on screening evidence (0.6–2.3 band reversals per
   28-day window against the 8 required) and **no PnL number was computed**.

   **What a fourth round needs, in dependency order** (this supersedes the bullets below, which
   are kept because their reasoning still stands and rounds 2–3 confirmed most of it):
   * an instrument whose `β₀` is **structurally pinned but still estimated** — dual-listed shares,
     two share classes of one issuer, an ETF against a sub-basket. Crypto majors' cointegrating
     relations are measurably not stable over the spans the theorem needs;
   * **`Θ` over a trader-realistic anchor-local lookback large enough that exact Model M passes
     that lookback's own cointegration gate at ≥ 50 %** — checkable in simulation before freezing,
     and the cheapest single lesson of round 3;
   * nulls calibrated at **held-out** parameters, carrying a non-zero `β₀`, and *verified to
     reproduce the real anchor-local `κ̂`* — round 3's nulls were calibrated on the full sample and
     under-reproduce the realised anchor-local `κ̂` for 3 of 6 pairs, and both headline statistics
     are linear in it;
   * a primary statistic that is **not non-negative by construction**: the signed, `χ`-specific
     cross channel `Θ̂·mean(m̂_op1 ν) → χ²g₅` is the natural candidate, and it is the one round 3's
     panel already fails;
   * training windows disjoint from the selection sample at **every** span in the grid (round 3's
     longest span overlaps the screening subsample at 61 % of anchors);
   * and only then a PnL arm, which is where `ℬ/𝒜 ∈ [1.64, 2]`, Corollary 8, Corollary 9's `√τ`
     law and Theorem 9 actually live.

   *The round-2-era design notes, retained — rounds 2 and 3 bore most of them out:*
   Attempt 2 (`notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md`, adversarially
   verified 2026-08-10) quantifies the item that the two paragraphs below identify as the
   outstanding one. It is no longer open as *theory*; it is open as *evidence*. The two applied
   tests so far both failed **upstream** of the theorem and, decisively, **neither of them had a
   hedge ratio at all** — NYMEX calendar spreads carry contractual `(+1, −1)` weights, and the
   crypto perp–spot basis is a weight-one difference. So the one mis-specification the theory now
   describes has never been in the sample. A third test should be designed around it:
   * **Use a constructed pair, and record `χ`** — the correlation between the spread's own
     innovations and the second leg's returns is directly estimable and is the *only* parameter
     that carries the whole `χ²` amplification (`ℬ/𝒜` goes `1.9 → 4.4 → 8.3` as `χ` goes
     `0 → 0.5 → 0.8`). Everything depends on `χ²`, so the sign of `χ` is a free falsification
     check.
   * **The cheapest decisive experiment is Conjecture 11**: run the identical pipeline twice,
     once with OLS `β̂` and once with FM-OLS or DOLS. The theory predicts the *static* penalty
     falls by `3.13×` at `χ = 0.5` and `12.34×` at `χ = 0.8`, and the *dynamic* one by `2.53×`
     and `9.14×`. It is a change of estimator, it costs nothing, and the prediction is signed and
     magnitude-specific.
   * **Measure the induced random-walk share, not just the PnL.** Under hedge-ratio error the
     traded object is a *partially cointegrated* series (Clegg & Krauss 2018, `partialCI`):
     mean-reverting component plus a random walk whose variance grows as `e²σ_B²t`. Theorem 7
     predicts `E[e²σ_B²τ/s²] = 2Γ₂κτ/Θ²` — typically a **few percent** at `Θ ≈ 100, τ ≈ T`. If
     the measured random-walk share is that small, hedge-ratio error is the story; if it is
     tens of percent, the pair was never cointegrated and the theorem does not apply. **That is
     the pre-trade discriminator the first two tests lacked** — both of them could only report
     "the OU specification failed" without being able to say why.
   * **Expect `τ^{−1/2}`, not a sign flip.** Theorem 9(a) says cumulative PnL `→ +∞` a.s. for
     every training draw, so a *negative* long-horizon realised PnL is evidence **against** the
     model, not evidence for hedge-ratio error. The positive signatures to look for are: a
     realised rate decaying like `τ^{−1/2}` (fit `A√τ + B` against `aτ + b`; in simulation the
     two are separated `1.0%` vs `12%`), a traversal count following
     `E[N] ≈ ρ*w_eff√(2τ/π)/(|e|σ_B)` — *falling* as `|e|` rises, verified over a 4× range —
     and a worst-drawdown growing as a power of `τ`. Note that a traversal count far below the
     matched-OU prediction was **already measured** in the first applied test (4–16× low) and
     attributed to specification failure; attempt 2 supplies a quantitative alternative
     explanation for exactly that symptom, and the two are distinguishable by their `τ`-scaling.
   * **Include a rolling-re-estimation arm.** `κτ_max = δ₂Θ²/𝒞` is an explicit re-hedge trigger
     (at `Θ ≈ 100` it says: trade the frozen hedge ratio for about as long as you trained it).
     The frozen arm should decay like `τ^{−1/2}` and the rolling arm should not — a
     within-experiment control that needs no external benchmark.
   * **Keep the two gates the earlier tests failed**: (i) the PnL-bearing increment must load
     significantly negatively on the lagged signal (the NYMEX failure), and (ii) `c = c̃/s` must
     be measured on the **held-out** sample, not the screening sample (the perp-basis failure,
     where `c` went `1.32 → 3.72 → 10.9` between the two).

   *The original framing of this item, retained because the reasoning still stands:*
   **Problem 7's mis-specification item — still hedge-ratio error, after a detour.**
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
6. Problem 7's smaller residues, in decreasing tractability: **the correlated-wander channel**
   (the band-crossing rate of an OU plus a *correlated* slow wander, to first order in the
   wander's volatility — this is the gap the 2026-08-10 verification pass opened in attempt 2's
   `χ ≠ 0` case, it is unfavourable, and it is a one-dimensional first-passage perturbation
   problem with no estimation theory in it); **Conjecture 11** (does FM-OLS/DOLS really remove the
   entire `χ²` penalty, and is `2Q(1−χ²)` then minimax?); a minimax lower bound for the
   hedge-ratio channel (the Engle–Granger two-step is almost certainly *not* first-order minimax
   here); rolling re-estimation (should beat the frozen-policy minimax constant, and attempt 2's
   `κτ/Θ²` term now supplies the explicit re-estimation trigger); the finite-trading-horizon
   start-up correction (attempt 1's open item 4, which attempt 2's §11.6 shows is amplified by
   hedge-ratio error); a proof of the adiabatic hypothesis (H3) by homogenisation; the
   `Δ`-dependence of the `χ²` channel; the exponential tail rate `λ` of the demeaned
   Dickey–Fuller functional analytically (measured 0.239 ± 0.003, plain-BM heuristic 1/4); the
   extreme-value law of the near-unit-root OU MLE (the missing piece for a sharp `N*`);
   uniformity of the `1/T` remainder as `c ↓ 0`; `k > 1` cointegration (the constants should
   become traces of matrix Brownian functionals, with `g₂ = 2` presumably becoming `2k`).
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

## Problems 20-27 (FinML autonomous drive), consolidated 2026-09-25

*Added 2026-09-25 on branch `docs/ledger-problems-20-27` (cut from `survey/area11-financial-ml-theory` @ `9df8346`). Append-only: nothing above this heading was rewritten; the only insertion elsewhere is one entry in the "updated ..." list at the top of the file.*

**What this section is.** The shared-file update that the individual attempt notes for problems 20-27 left undone. Problem 25's note says so in its own §10.5 ("`ROADMAP.md` / `SYNTHESIS.md` were **not** updated (shared files; left for the coordinator)"). **Every statement below is taken from the committed note on the named branch, read at that branch's tip with `git show`. Nothing was re-run, no citation was re-checked, and no number was recomputed for this section.** Where a note carries an independent-referee section, its verdict is reported at the strength the note itself gives it.

**Scope of the ledger, stated once.** Until now `ROADMAP.md` and `SYNTHESIS.md` recorded problems 1-8 only (the two files are identical on `main`, `survey/area11-financial-ml-theory` and `attempts/problem27-heavy-tailed-regime-adaptive-bandit-regret` by `git diff`, and have the same line counts, 1440 and 680, on the problem 20 and 21 branches). Problems 9-19 have branches (`attempts/problem10-*` ... `attempts/problem19-*`, `applications/problem19-*`) but no entry in either file; this update does not backfill them and did not read their notes. **The eight problem branches below exist only as local branches of `D:\market-dynamics-research`: `git branch -r --contains` returns nothing for any of them as of 2026-09-25, none is merged, none has a PR.**

**Where the eight problems came from.** The area-11 survey (`papers/market_dynamics_survey_area11.md`, 2026-09-23) shortlisted 8 of 17 candidates. Each note states which candidate it attacks; the mapping is rank 1 → problem 20, rank 2 → 21, rank 3 → 22, rank 4 → 27, rank 5 → 26, rank 6 → 25, rank 7 → 23, rank 8 → 24. The problem numbers therefore do **not** follow the survey's ranking for ranks 4-8.

**No result below is a tradeable signal, and none claims to be.** These are estimation, identification, regret and risk-certification results, most of them worst-case statements over a class, none of them tested for profit. The only applied numbers are descriptive readings of real series or evaluations of formulas on real series (see the data column and cross-problem item (c)). Problem 20's DRO-Kelly rule returned a certified bet of approximately zero on all 6 real series tested (certified worst-case log-growth at its optimum slightly negative, −1e-7 to −5e-7). The note says this "independently reconfirms" the programme's standing "no demonstrated edge" finding by another route; **read it more narrowly than that (wording corrected after independent verification):** it is a worst-case certification failure at the Theorem-D radius, computed on real series that violate Theorem D's i.i.d. assumption (the note says the coverage guarantee is unverified on real, serially dependent data), and it is not a test of whether an edge exists. It is not evidence for an edge either, and the note itself says a sizing rule answers "how much", not "whether". Nothing here supports a live or paper deployment.

Vocabulary used in the table. **Self-verified** = the author's own scripts or re-derivations, including rounds a note calls "adversarial" or "independent" when the same agent ran them. **Referee** = a separate reviewer recorded in the note as such. **Proved** = a proof is written in the note (its referee status is in the verification column); **conjectured**, **retracted**, **open** are the notes' own labels.

| # | Question (survey rank) | Branch @ final commit | Headline result | Verification status | Data wall / real-data outcome | Named open residue |
|---|---|---|---|---|---|---|
| 20 | Can a finite-sample, data-driven Wasserstein-DRO radius be certified for heavy-tailed / unbounded reference laws? (rank 1; source arXiv:2608.29789, whose Lemma 4.6 needs compact support and a density lower bound) | `attempts/problem20-heavy-tailed-dro-radius` @ `bcf3b7b` (4 attempts + applied-bridge step 1, 5 notes) | **Proved:** Thm A (W_∞ between the empirical and true law is +∞ for every unbounded-support law, every sample); Thm B (no measurable, a.s.-finite data-driven radius can cover a tail-sensitive functional uniformly over unbounded-support laws, even with known tail shape and free scale; two-point contamination, a classical technique, though the note says this specific DRO-radius form is not, to its knowledge, written out elsewhere); Thm C (a certified W_1 radius exists if a tail envelope (α0, c0, T) is fixed in advance, not fitted; radius exponent −(α0−1)/(2α0), fitted −0.2997 vs −0.3); Thm D (sample-split, exact-Pareto-beyond-threshold class, exact Hill-Gamma pivot; 1.35× the oracle radius); attempt 3: a CVaR-DRO sizing rule κ = CVaR_α(−X; P̂) + r/α with its guarantee inherited exactly from Thm D's event (no extra union bound), and a corrected DRO-Kelly rule. **Not a theorem:** Construction E (extremal-index thinning for dependent data; rests on an unverified post-thinning independence assumption): on GARCH-t it moves coverage from 0.628 ± 0.021 to 0.783 ± 0.019 against a 0.90 target, reaching target only with an oracle lag that makes 75-78% of radii infinite, and it detects nothing under Hawkes-type clustering (θ̂ ≈ 1). **Retracted / corrected in-branch:** "more robust than required" (attempt 1; coverage is 0.894 at α_data = 1.2 and 0.024 at 1.1); "fails safe via vacuity" (attempt 2; silent undercoverage 92.5% / 48.6% / 23.6% at ν = 1.05 / 1.02 / 1.01, after a third code bug); "BTC 2-week crash core is in the dangerous zone" (bridge; did not survive a window-perturbation check); GARCH coverage 45% / 61% → 63% / 78% (attempt 4; under-converged reference law); attempt 3's first DRO-Kelly derivation (self-caught). | **Independent adversarial verification is recorded in every note** (attempts 1-4 and two rounds on the bridge) and **found something each time**: an understated-W_1 code bug (12-14% at α = 1.5) and the overstated robustness claim; a third bug and the "fails safe" retraction; the missing real-data i.i.d. caveat; the under-converged Monte Carlo reference; the BTC reading. Attempt 1's callout says Thms A and B were "fully confirmed" and Thm C's proof "confirmed sound". **The verifiers' own reports are not in the branch; only the correction callouts inside the notes survive.** Plus several self-catches. | No missing-data wall; the wall is the i.i.d. assumption. Real series (XAUUSD / USDJPY / GBPJPY bars from `xauusd_system`; BTC / ETH from this repo's `data/crypto_whalealert`) were used only descriptively or to evaluate formulas. Bridge: 48 of 54 asset × frequency × period × side combinations sit comfortably in the safe tail-index zone (calm markets, ν ≈ 2.5-4.5); crypto crisis point estimates fell to ≈ 1.3-2.1 and narrower crisis windows flipped 6 of 12 tested combinations to "borderline" at the primary k; **no confirmed instance of a dangerous-zone (≈ 1.0-1.1) population tail index.** Attempt 3: CVaR-DRO sizes of 8-85% of capital; DRO-Kelly's certified optimum ≈ 0 with slightly negative certified worst-case growth (−1e-7 to −5e-7) on all 6 series. Attempt 4: XAUUSD radius ×1.62 (size 84% → 58% at a 2% budget), BTCUSDT ×1.00; XAUUSD θ̂ swings 0.484 ↔ 0.257 by slice. **The 1−β coverage guarantee was never established on real data.** | Coverage certificate under dependence (a mixing-rate DKW correction was diagnosed, with Carrasco-Chen's GARCH β-mixing flagged by the note as the starting point, not built; no finite-sample interval for θ̂ found); the Hawkes-type blind spot; why silent failure sets in near ν ≈ 1.0-1.05; asymmetric tails; α0 ≤ 1; the source paper's second open problem (calibration-to-test shift budget) untouched. |
| 21 | Is the Õ(T^{2/3}) oblivious-adversary regret of Explore-Then-Perturb tight for market making with order-book observation? (rank 2; Maran-Restelli, COLT 2026, arXiv:2605.19584) | `attempts/problem21-adversarial-market-making-tp23` @ `12c2231` | **Proved (elementary):** Thm CR-1 (every round, trade or no-trade, yields an exact 1(V_t ≤ x) sample for every grid point x inside that round's quote band; a three-case identity generalising the paper's Prop 1) and Cor CR-1′. Read off the paper's own Appendix D: ETP's T^{2/3} is an explore-then-commit balance (κ against T/√κ), an observation about its proof, not a refutation of tightness. **Empirical only:** CR-ETP (continual refinement) has fitted log-log slope 0.20-0.50 vs ETP's 0.59-0.67 on constant / periodic oblivious sequences (6-12 seeds, T ≤ 80,000, two Beta laws) but is **not better on the other two instances tested**: on a one-shot ramp its slope is worse (0.86 vs 0.74, with erratic regret at large T), and on `block8` (Beta(2,2)) its fitted slope is also worse (0.736 vs ETP's 0.671), though its absolute regret is still lower at every tested T there (6 seeds only). (The 0.20-0.50 range is the note's body table; the note's status paragraph quotes a narrower "≈ 0.39-0.50" for CR-ETP against "≈ 0.64-0.67" for ETP.) **No regret bound is proved for CR-ETP**, and "CR-ETP-safe is never worse than ETP" is unproved. **Not proved:** any Ω(T^{2/3}) lower bound for the full oblivious class (a Kleinberg-style sketch reproduces the exponent; two steps are named open; the construction was never simulated). Tightness is left open. Framing corrected in `12c2231`: gap 1 is an absence in the paper, not an author-flagged open problem (gap 2, the adaptive adversary, is author-flagged and untouched). | **Self-checked only.** The note records no adversarial round and no referee. Its checks are a calibration of its ETP implementation against Thm 5's rate (Beta(2,2) slopes 0.666-0.675 on three instances; ramp reads 0.762) and a regret-sign sanity check. | No applied bridge was run; the note cites the "crack the math first" rule and does **not** claim a data wall. Synthetic valuation laws only. | A matching lower bound (needs a testing bound under mixed censored / exact feedback, and the forcing argument under the perturbed law); a proof for CR-ETP-safe (a time-varying F̂_t breaks ETP's telescoping step); a formal recurrence measure interpolating constant and ramp (the note's own "most natural next step"); the adaptive-adversary case. |
| 22 | Does Wei-Zhang's PCA near-sparsity-preservation for sparse weak factor models (arXiv:2305.05934) have an autoencoder analogue? (rank 3) | `attempts/problem22-nonlinear-factor-sparsity` @ `52eb108` | **Proved (elementary):** Thm 1 (the reconstruction loss of any autoencoder with an affine bottleneck interface is exactly invariant under a GL(r) family of reparametrisations, at every parameter point and every dataset, including the shared-network Gu-Kelly-Xiu architecture); Cor 1 (an explicit N-independent member of the orbit with non-vanishing strong-into-weak contamination at exactly the same loss); Lemma 2 (zero gradient along the orbit); Thm 3 (why PCA escapes: a synthesis of Wei-Zhang's own Props 3.1-3.2, not claimed new); Lemma 4′ (whitening only narrows GL(r) to O(r)). The note says the two ingredient facts (factor rotation indeterminacy; hidden-layer reparametrisation) are each well known; the new content is the bridge and the explicit construction. **Numerics (one DGP, r = 2, ζ = 0.3, σ_e = 0.4; 5 seeds per N):** median contamination PCA 0.213 → 0.120 → 0.088 vs autoencoder 0.71 → 0.79 → 0.82 at N = 200 / 500 / 1500. **Retracted (self-caught by its own Exp 3):** Proposition 4 (whitening + linear decoder reduces to PCA; it conflated uniqueness of the best rank-r subspace with uniqueness of the factorisation); original Conjecture 5 superseded. The DGP is linear; "a fortiori for a nonlinear DGP" is stated, not re-proved. | **Self-verified, plus one independent verification whose recorded scope is sourcing:** it found the paper credited to the wrong authors (Uematsu-Yamagata; the authors are Wei and Zhang) and questioned the provenance of the Shen-Xiu slide deck (the note re-checked it: live on a co-author's server but orphaned and not re-discoverable, so it downgraded its own confidence in that source); maths unaffected; fixed in `52eb108`. The note does not record an independent re-derivation of Thm 1, Cor 1 or Lemma 4′ by a separate reviewer. **Wording caution:** the note itself uses "independently" for its own checks (Lemma 4′ "independently re-verified numerically to machine precision"; Lemma 4′ "independently and rigorously proves" the exact O(r) symmetry; Cor 1 "verified to machine precision numerically"); these are the author's own scripts and proofs run outside the main experiment scripts, not a separate reviewer, so they are counted here as self-verification. The only separate-reviewer verification recorded is the sourcing one above. | No data used; no applied bridge attempted (pure-maths phase). | Whether an explicit diagonalisation-forcing mechanism (a penalty on off-diagonal loading Gram entries, or PCA-initialised fine-tuning) restores near-sparsity preservation, and up to how much decoder nonlinearity: not attempted. The applied analogue (seed-dependence of loading read-outs in real conditional autoencoders) not attempted. |
| 23 | Does covariance / heteroskedasticity identification of the simultaneous price ↔ order-flow system see the curvature of a nonlinear impact function, or only its local slope? (rank 7) | `attempts/problem23-nonlinear-price-orderflow-identification` @ `49821cd` | **Proved, as a local small-shock expansion at one reference point f0 ≠ 0:** Lemma 1 (well-posedness under L_φ·L_ψ < 1), Thm A (local slopes identified: Rigobon's result extended), Thm B (with symmetric shocks the O(h³) coefficient of the regime covariances is identically independent of the curvature (p, q), for any finite number of regimes), Cor C (curvature identified from two skewed regimes under a rank condition). **Scope, in the note's own numerics:** this is blindness at the leading order where curvature could first appear; curvature does enter at O(h⁴) (difference / h⁴ between −10.9 and −12.0, stable over a factor of about 8 in h), whose closed form was **not derived**; no global identification claim. Numerics: leading term within 0.65%; skewed-shock curvature term within ≈ 7-11% (bracketed by two extrapolation orders); recovery demo gives (p̂, q̂) = (−1.175, 0.572) against (−1.8, 0.9), about 35% error (a second, more contrasted attempt ≈ 52%, diagnosed as bias not noise). | **Self-verified only.** The note calls its three rounds "independent"; they are its own scripts (sympy from-scratch re-derivation, exact-system Monte Carlo, a bonus recovery demo). Two numerical-machinery errors were self-caught (divergent Picard iteration; an ill-conditioned fit with 88% error). **No referee report is committed.** | **Data wall:** no signed trade / volume, no LOB depth and no tick-level order flow exist in `D:\xauusd_system\data` or `D:\market-dynamics-research\data`. No real-data test; synthetic only. | Local-to-global (whether local expansions at many f0 can test the exponent 1/2); the kink at f = 0; where regime skewness comes from in practice and whether real skewness is large enough (needs the missing data); the closed form of the O(h⁴) term; tighter recovery numerics. |
| 24 | Is there an estimation theory for a continuously drifting strength α_k(t) of a latent (PCA) weak factor? (rank 8) | `attempts/problem24-timevarying-weak-factor-strength` @ `71891ad` | **Proved:** Prop 1 (bias lemma, sharp on a cusp), Prop 2 (exact bias law; first order s·h at fixed h as d → ∞; step function: the estimator is dominated by the stronger side, 0.775 not the naive midpoint 0.70), Prop 3 (the 1/log d floor: (α, C ≡ 1) and (α + κ0/log d, C ≡ e^{−κ0}) generate the identical data law, so levels are identified only to ≈ 1/log d; the note says this is Chen-Lam's own remark made uniform in u0). **Thm L1 (a local-window estimator attains Chen-Lam's O_p(1/log d) at every interior time) is "proved by adaptation" of Chen-Lam's Thm 1, under localised high-level assumptions plus an explicit extra condition (R) the note says their proof uses implicitly.** Smoothness of α(·) buys only a polylog in T, not a better rate. **Conjectured:** the local rate condition is unnecessary in the fixed-Q design; contrasts are identified more finely than levels. **Retracted:** the real-data reading ("second factor ≈ 0.8 across mid-2022 to late-2023"), a data-gap artefact (see verification). Four first-draft theory errors (e.g. the log d does not cancel in the symmetric-window bias) were caught by its own verification rounds. | Three self rounds (same agent), then an **independent referee, who found what all three missed**: an inner join of dates over 169 symbols silently deleted 334 calendar days, so one "daily" return spanned 311 days and carried 87.4% of a direction's whole-sample sum of squares (two smaller gap rows also spurious). The note confirmed it with fresh code and retracted. **The referee did not, as far as the note records, re-derive L1; L1 is not independently refereed.** The correction's own re-check was by the same agent as the note. | Real panel: 663 Binance USDT spot pairs, daily (169 / 164 symbols after filters); no equity or FX-universe panel exists in the environment. On corrected gap-free panels: no plateau near 0.8, window-rank-2 strength 0.056-0.513 (164-symbol panel, 51 windows) and 0.071-0.461 (169-symbol panel), partly a common level movement, several windows single-day driven; **no claim of time variation is made; descriptive only, not a test of the theorem.** log d = 5.10 for the 164-symbol panel, so 1/log d ≈ 0.2. | A lower bound for the sampling component; drifting loading directions Q(u); crossing strength paths; the faster known-constant regime; bandwidth choice and inference; a latent-factor analogue of Massacci's stability test; an independent check of L1. |
| 25 | Does CVaR-ERM generalisation survive beyond exponential mixing? (rank 6; anchor arXiv:2602.18053 assumes exponential β-mixing) | `attempts/problem25-cvar-erm-beyond-exponential-mixing` @ `b46d0c0` | **Proved, over stationary β-mixing classes with a (1+ε)-moment bound, ε in (0,1):** (U) an upper bound by Yu-Berbee blocking (self-contained, finite class); (L) a two-hypothesis lower bound from an explicit rare-event-cluster construction; (M) they match **only in the joint regime** N ≥ α^{−(1+ε)} and m/n ≲ α, up to C_ε, the 1/δ = 48 price and constant confidence (L is for K = 2, U for finite K, so no "minimax over all finite classes"). Consequences: effective sample size N*(n) = n/a*(n); exponential mixing gives the anchor's n/ln n **with a valid two-hypothesis lower-bound proof**; polynomial β̄(k) = c0·k^{−γ} gives N* ~ n^{γ/(1+γ)} and rate n^{−γε/((1+γ)(1+ε))}, **a power of n, not a log**. Worst case over the class only: a fixed process with bounded clusters loses about 1/θ. Not covered: covariance long memory, α-mixing upper bound, VC classes, δ → 0, ε = 1, decision-level stability. The φ-mixing conjecture is unproved. | Two self rounds (one wrong-assumption correction), then **an independent referee: no error in any stated theorem, rate or conclusion; five minor findings**, folded in as wording and scope only: (U) is numerically vacuous at realistic n; the matching's joint conditions; Yu (1994) Lemma 4.1's number and text unverified against the paper; the anchor's **lower-bound** proof defect **confirmed** (its block reduction goes the wrong way) but its **upper-bound** defect only **plausible**; the real-data section descriptive. The referee did not re-run check2-4 / adv1-2 and did not reproduce the BTC half of the real-data check. | Real hourly XAUUSD (n = 38,127) and BTCUSDT (n = 70,058): the variance of the 5%-tail mean is inflated ≈ 4-40× under the stationary bootstrap with no plateau up to 2,000-hour blocks, while the extremal-index cluster size is ≈ 2. **Descriptive only**; it cannot separate long memory from non-stationarity; the referee reproduced the XAUUSD half. The note's reading that problem 20's CVaR term is uncertain by 5-11% is a heuristic, **not implied by the theorem**. | α-mixing upper bound; VC / pseudo-dimension classes; δ → 0 and unknown β̄; ε = 1; covariance long memory (is it β-mixing at any rate?); decision-level stability (the other half of the survey candidate); the φ-mixing conjecture; confirming the anchor's upper-bound defect; Yu's lemma number. |
| 26 | Regret / PAC theory for RL optimal execution under transient (Obizhaeva-Wang-type) impact (rank 5). **Survey premise false.** | `attempts/problem26-rl-regret-transient-impact-execution` @ `66728e3` | **Proved, in a specified subclass** (episodic, risk-neutral, stationary symmetric kernel, known g0 / μ0 / Λ, fixed grid size m, in expectation, no signal, no risk aversion; well-posedness "Γ positive definite on the zero-sum subspace" made explicit after referee finding F1): Thm A (SGD-R, a reflected-profile projected SGD that never estimates the kernel, has E R_K = O(log K), non-asymptotic with explicit constants and an exact asymptotic constant; a dimension-free ln K constant when a known temporary-impact floor ε > 0 exists); Thm B (Ω(log K) for every learner already on the Obizhaeva-Wang subfamily, by van Trees; constants numerical on a grid) ⇒ **Θ(log K) in that subclass; Neuman-Zhang's N^{3/4} is not the minimax rate of this subclass. This says nothing about their full class.** **Retracted:** pre-registered Prop C (Ω(√K) with cost-only feedback) is false without a noise floor (a block trade reveals the scale exactly); conjectured only with a floor. Exploratory OLS-CE beyond the palindromic case: one seed, conjectured. **Survey premise:** the survey said no RL algorithm has a proven regret guarantee under non-Markovian impact; two exist, Park-Van Roy (Oper. Res. 2015; log²T, known decay rates, infinite horizon) and Neuman-Zhang (Ann. Appl. Probab. 2026; nonparametric propagator, episodic, O(N^{3/4})); neither proves a lower bound. | Self-verified (two rounds, re-checks, eight labelled corrections C0-C7), then **an independent referee: MINOR_ISSUES, no material finding.** F1: a hidden hypothesis: a stationary symmetric kernel can be indefinite on antisymmetric zero-sum directions (then the minimum is −∞), so "every stationary symmetric kernel" was wrong as written (now explicit; formulas unchanged); F2: a closed-form condition-number bound slightly off; F3: scope of the N^{3/4} comparison; F4: a miscategorised citation. **The referee checked only abstracts and Crossref records for Neuman-Zhang and Park-Van Roy**, so the premise correction is author-read and referee-checked at abstract level; exp3b and exp4-7 were not re-run. | **Data wall:** none usable. Only market-wide observational series exist (1-minute BTC / ETH klines with taker-buy volume, depth-band snapshots); the claims concern a learner's own randomised schedules, which need own-trade variation and metaorder identifiers that do not exist here (the note: "same wall as problem 23"). Not faked. | Unknown g0; signals; risk aversion and time-inhomogeneity (SGD-R has linear regret when the optimum is not palindromic; a kernel-estimating learner is conjectured to fix it); high-probability bounds; a continuous-time limit; cost-only Ω(√K) with a floor; the nonparametric minimax constant (between c_sharp and c_SGD); adaptive μ0. |
| 27 | Minimax regret for heavy-tailed piecewise-stationary bandits with unknown moment scale / index and unknown switches (rank 4) | `attempts/problem27-heavy-tailed-regime-adaptive-bandit-regret` @ `c3f28d1` | **K = 2, in expectation, raw-moment class. Proved:** Thm 1(a) F ≥ min{T/64, c_a·T^{(1+ε)/(1+2ε)}}, valid even if the switch times are known; Thm 1(b) F ≥ (3/16)(Υ+1)^{ε/(1+ε)}·T^{1/(1+ε)}; Thm 2 (restarted median-of-means explore-then-commit; one black box, Bubeck-Cesa-Bianchi-Lugosi's Lemma 2): F* ≤ C(Υ+1)^{ε/(1+3ε)}·T^{(1+2ε)/(1+3ε)}·(log factor) for known ε, and (Υ+1)^{2ε/(3+5ε)}·T^{(3+3ε)/(3+5ε)} for unknown ε. At Υ = 0 the bounds match up to a log. **The note says Thm 1(a) and 1(b) re-prove known results (Genalti-Metelli; Genalti et al. 2025) and Thm 2 is a routine restart reduction; only the explicit joint (unknown ε, unknown scale) piecewise-stationary rate is, to its knowledge, unstated in the literature, "not deep".** **The sandwich is not closed** (exponent gap ≤ 0.167 at ε = 1, ≤ 0.100 at ε = 0.5): whether joint adaptation costs more than either alone is **not decided**. Conjecture 5 (the additive rate) is unproved; the hidden-tail lower-bound constructions tried give only the max of the two bounds. **Retracted:** "joint adaptation provably costs more"; "change detection with false-alarm control is impossible under unknown scale"; "the restart price is a heavy-tail phenomenon". **Survey premise:** checked and found **true in essence** (the note's C0 wording; its summary table says "true as far as my searches reach" and "real for bandits, with qualifications; not closed": 15 arXiv-API keyword queries, 50 hits, none found to be a bandit regret theory with unknown tail parameters and change points jointly; a journal-only prior result is not excluded), **but with five qualifications recorded in the note (its correction C0):** (i) Genalti et al. 2505.20051 does not "solve" its half (known (ε, v), an epoch-length assumption, Δ_min); (ii) Genalti-Metelli 2607.29460 has no regime at all, so "known-regime" is a mislabel; (iii) its impossibility holds without truncated non-positivity; (iv) the online-convex-optimisation analogue of the conjunction **is** solved (Aggarwal 2607.27073, full-information gradient feedback), so the open question is specifically bandit feedback; (v) heavy-tailed non-stationary bandits with known variation budget exist for ε = 1 (Wei-Srivastava 2021). | Two self rounds (a real bug in its own analytic experiment caught by Monte Carlo) plus a literature-refutation search, then **an independent referee: MINOR_ISSUES, no material finding**, four minor: the Corollary's T-range dropped Thm 1(a)'s min guard (now T ≥ 2^{4+1/ε}); the XAUUSD real-data headline depended on one partial year (below); the barrier certificate covers only a common-p family, so Conjecture 5 is genuinely open; Thm 2's bound is vacuous at realistic T. The referee did not re-run the Monte Carlo, pooling DP or LP, did not re-derive the Bubeck et al. lemma, and read the closest prior papers at abstract level only. | Real hourly XAUUSD and BTCUSDT: a **descriptive** check that scale and tail index drift across calendar years, not a regret test (returns are dependent and are not bandit rewards). **Referee narrowing:** the XAUUSD "2.5× scale drift" and its heterogeneity test (Q = 16.8, p = 0.010) depend on 2026, a partial year (Jan-Jun); on the six full years the ratio is 1.47 and Q = 7.49 (p = 0.19, not significant). BTCUSDT is unaffected (2.16×; full-year Q = 21.8, p = 0.0013). The chart's panel title was not regenerated. | A scale-free change detector with a regret proof; a matching bound inside the exponent gap; heterogeneous-scale hard families (Conjecture 5 stays open); an unknown-ε lower bound with switches; K > 2; dependent rewards; the truncated-non-positivity subclass; high-probability bounds. |

**Where to read each row** (paths on the named branch): 20 `notes/problem20_heavy_tailed_dro_radius/{attempt1_impossibility_and_conditional_construction, attempt2_data_driven_envelope, applied_bridge_step1_real_tail_indices, attempt3_robust_sizing_rule, attempt4_dependent_data_extension}.md`; 21 `notes/problem21_adversarial_market_making_tp23/attempt1_burnin_is_a_design_choice.md`; 22 `notes/problem22_nonlinear_factor_sparsity/attempt1_gauge_symmetry_impossibility.md`; 23 `notes/problem23_nonlinear_price_orderflow_identification/attempt1_symmetric_shock_curvature_blindness.md`; 24 `notes/problem24_timevarying_weak_factor_strength/attempt1_local_window_strength_estimator_log_rate_floor.md`; 25 `notes/problem25_cvar_erm_beyond_exponential_mixing/attempt1_polynomial_mixing_minimax_effective_sample_size.md`; 26 `notes/problem26_rl_regret_transient_impact_execution/attempt1_reflected_profile_gradient.md`; 27 `notes/problem27_heavy_tailed_regime_adaptive_bandit_regret/attempt1_unknown_scale_regime_switching_sandwich.md`. Code and JSON results are under `research/problem2N_*/`.

### Cross-problem findings (2026-09-25)

**(a) Independent review caught what self-verification missed, and the survey's premises did not all survive.**

- *Problem 24 is the clear case.* Three self-verification rounds (all aimed at the theory and the simulations) passed; an independent referee then found that the real-data reading, which the note had described as "the qualitative pattern that motivated this problem", was a single-observation artefact of a data-construction bug (a date inner-join over symbols with trading-history holes). The note's own lesson: a plateau that is identical across windows is the fingerprint of one observation. The same round shows the limit of a referee: L1's adaptation was not re-derived, so it remains unrefereed.
- *Problem 20:* every attempt's independent verification found something (code bugs that understated W_1, two retracted robustness claims, an under-converged Monte Carlo reference, one reading that failed a window-perturbation check). *Problem 22:* independent verification found a byline error and a weakly sourced slide deck. *Problems 26 and 27:* the referees could not refute any theorem or rate and reported no material finding, but they did find small misstatements and unstated scope: 26's F1 (a hidden hypothesis that made "every stationary symmetric kernel" false as written) and F2 (a closed-form condition-number bound slightly off, affecting only the burn-in factor); 27's Corollary, which as written was not implied below T = 2^{4+1/ε}, and the dependence of the XAUUSD headline on a partial year. *Problem 25:* no error; five minor findings, one of which is that its upper bound is numerically vacuous. **Problems 21 and 23 have no independent review at all**, and problem 21 records no adversarial round of its own either; 23's "three independent rounds" were its own scripts.
- *Survey premises.* **Problem 26: the premise was false.** The survey said no RL algorithm has a proven regret guarantee once impact is non-Markovian; Park-Van Roy (2015) and Neuman-Zhang (2026) both exist, so the residue became "no lower bound anywhere". **Problem 27: the premise held in essence, as far as the author's arXiv keyword searches reach, with five qualifications** (listed in the table: the survey's "solves" is too strong for the first paper; "known-regime" is a mislabel for a paper with no regime; the second paper's impossibility holds without truncated non-positivity; the online-convex-optimisation analogue of the conjunction is solved; heavy-tailed non-stationary bandits with known variation budget exist for ε = 1). Two smaller checks: for problem 20 the note's §1 says that the framing it attributes to "the survey (and this note's own task brief)", "the hypothesis fails for heavy-tailed distributions", understated the gap (Lemma 4.6 needs compact support with a density lower bound, so even Gaussian and Exponential references are excluded; the paper's own Table 3 says so). **Attribution, corrected after independent verification:** that phrase is the note's paraphrase, not a sentence of the survey file, which titles the candidate "heavy-tailed/unbounded references" and names the compact-support density-lower-bound hypothesis as the thing to replace; the note's own verdict is that the survey's characterisation of the gap is "confirmed ... and sharpened", so this is a sharpening, not a contradiction. And the survey's expectation that candidate 1 had the "lowest adversarial-correction risk" of the top three is not borne out by the record (see the ROADMAP correction notes; problem 21's low count reflects the absence of any verification round, not clean results). For problem 21 the survey's description was right; the attempt's own first draft mislabelled gap 1 as author-flagged and corrected it.
- *Caveat on the premise corrections.* For 26 and 27 the attempt authors read the closest prior papers (26: model, theorems and remarks of both; 27: the joint-question papers in full, others at abstract level), but their referees confirmed at abstract / metadata level only. This ledger's own process note says priority-bearing citations should be read beyond the abstract; here the premise corrections are therefore **author-read, referee-checked at abstract level**.

**(b) The recurring "observationally equivalent" structure in 22, 23 and 24, and where it stops.** Each of the three contains a result of the shape "the observable cannot distinguish two parameter values that differ in the quantity of interest", and each names what breaks the tie. **22:** every point of a GL(r) orbit has exactly the same reconstruction loss, for every dataset, while loading sparsity is not gauge-invariant; PCA escapes because its own eigendecomposition normalisation pins the gauge (Thm 3, Lemma 2); whitening leaves an O(r) residual (Lemma 4′). **23:** two systems with the same local slopes and different curvature have identical regime covariances through the O(h³) coefficient when shocks are symmetric; skewed regimes break the tie (Cor C). **24:** (α, C ≡ 1) and (α + κ0/log d, C ≡ e^{−κ0}) give the same data law, so levels are identified only to about 1/log d at every time; the note says this is Chen-Lam's own argument, extended, and conjectures (does not show) that contrasts escape it when C is constant. **What the notes do not support:** a common theorem, or a claim that the three are one mechanism. The equivalences differ in kind (22 exact for every dataset and parameter value; 23 a small-shock expansion at one reference point, with curvature entering at the next order O(h⁴); 24 exact for the data law within a model class and already known for the constant-strength case), and problem 22's own note says problem 20's machinery does not transfer to it (a gauge symmetry of a loss, not a statistical radius). The **two-point indistinguishability device** also underlies problem 20's Thm B, problem 25's (L) and problem 27's Thm 1 (and problem 21's unfinished sketch), as each note records; that is a shared technique, not a shared result.

**(c) Applied bridges blocked by missing data, and real-data checks that were only descriptive.**

- *Blocked by a data wall (per the notes):* **problem 23**, no signed trade / volume, LOB depth or tick-level order flow (synthetic verification only); **problem 26**, no own-trade variation or metaorder identifiers, only market-wide observational series ("same wall as problem 23"); **problem 24** could use only one large-N panel (crypto daily spot; the note found no equity or FX-universe panel by a directory listing and name search, not an exhaustive filesystem search). Problems 21 and 22 ran no applied bridge, by the standing pure-maths / "crack the math first" instruction recorded in each note, not because of a wall.
- *Real-data checks that were descriptive only:* **24** (after retraction), **25** (bootstrap variance inflation; cannot separate long memory from non-stationarity), **27** (year-to-year scale and tail-index drift; not a regret test; XAUUSD headline rests on a partial year), **20** (tail-index positions and formula evaluations; the coverage guarantee is unverified on real data because Theorem D needs i.i.d. draws). **No theorem of problems 20-27 was confirmed or refuted on real data.** Compare problem 7 in this ledger, whose theorems are proved and equally untested on data.

**(d) Results that are vacuous or coarse at realistic sample sizes, so only their exponents are informative.** **25:** the upper bound (U) exceeds the trivial scale until N ≈ 2e8 (ratio 4.8 at n = 1e14 and reaching 1 near n ≈ 1e18, by the author's own extension of the referee's figures); only the exponent is meaningful. **27:** Thm 2's explicit bound falls below the trivial 2sT only for T > 2.9e10 (ε = 1) and 1.6e12 (ε = 0.5, known); the lower-bound constants are valid at every T in the min form but 7-9× below the exact values. **26:** Thm B's rigorous slope is 1.5%-40% of the heuristic sharp constant and its value stays below 1 (in units where the true regret is ≈ 10) for all K ≤ 1e5 in the tested configurations; Thm A's bound is 3.6-4.5× above the exact regret typically (13× in a property test); the parametric and nonparametric constants differ by 4×-900×. So only the rate Θ(log K) is informative. **24:** at d = 164, 1/log d ≈ 0.2, comparable to the whole range of the estimates (0.06-0.51), and the window condition needs T ≳ d^γ(log d)^{1/β}. **20:** Thm D's radius is infinite (vacuous) on 59% / 85% / 94% of replications at ν = 1.2 / 1.1 / 1.05, and Thm C's radius exceeds the true W_1 by ≈ 2.5-6.5× in attempt 1's configurations where the envelope holds (Thm D costs 1.35× on top of the oracle radius), while once the envelope is violated the ratio falls below 1 and coverage collapses. **22 and 23** have no sample-size guarantee to be vacuous (an exact identity; a small-shock expansion), and **21**'s slopes (T ≤ 80,000, 6-12 seeds) are indicative, not precision estimates.

**(e) What the batch produced, by kind, and what it did not.** *Impossibility / indistinguishability results:* 20 Thms A-B, 22 Thm 1 / Cor 1, 23 Thm B (at its local scope), 24 Prop 3, 25 (L), 27 Thm 1. *Conditional or constructive certificates:* 20 Thms C-D and the sizing composition, 25 (U), 26 Thm A, 27 Thm 2, 24 L1 (unrefereed). *Rate laws:* 25 (in the exponent sense), 26 (in its subclass), 27 (with a gap). *Not achieved:* a closed joint-adaptation rate (27); a lower bound for the full oblivious class (21); an independently refereed L1 (24); a certified coverage guarantee under dependence (20); any application tested on data. **No tradeable signal exists in any of it.**

### Corrections after an independent verification pass (2026-09-25)

*A separate verifier checked this section against the committed notes and found no material mismatch and five minor ones, all checked again here against the notes and all found valid. The wording above was corrected in place (this section is new on this branch; nothing in the base file was touched). Each correction is marked "corrected after independent verification" or shown in the row it concerns:* (1) the "heavy-tailed" framing of problem 20 is the note's paraphrase of the survey and its task brief, not a verbatim survey sentence (scope: cross-problem (a) and the ROADMAP correction note); (2) problem 20's DRO-Kelly result is a worst-case certification failure on inputs that violate the i.i.d. assumption, not a test for an edge (scope statement); (3) problem 27's "true in essence" premise verdict is bounded by the author's arXiv keyword searches, stated now in the row as well as in the verification-debt paragraph of `ROADMAP.md`; (4) problem 21's CR-ETP does worse than ETP on the fitted slope of `block8` as well as of the ramp, and the note's two slope ranges (0.20-0.50 body, 0.39-0.50 status paragraph) are both recorded; (5) problem 22's notes call some of the author's own checks "independent", which this ledger counts as self-verification. **Still not audited by the verifier or by this pass:** the full proofs, the numbers listed in the verifier's not-checked list (for example problem 26 and 27 constants and vacuity thresholds), citation existence, and the committed scripts and JSON. Problem 22's branch was cut from `f5aa87d`, not from `9df8346` like the other seven (checked by `git merge-base` against the survey branch); this ledger makes no claim about the ancestry of the eight problem branches.
