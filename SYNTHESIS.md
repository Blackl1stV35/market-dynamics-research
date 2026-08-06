# Synthesis — results across the surveyed open problems

2026-08-02 (problems 1–6); **updated 2026-08-06** with survey area #6 / problem 7.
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
| 7 | Break-even data span for OU stat-arb (survey area #6) | high tractability | **SOLVED (a),(b); (c) as a sketch; (d) REFUTED-as-posed and restated** — the strongest single result in the programme: an explicit, adversarially verified `1/T` law for the plug-in Bertram policy. Priority for the *oracle-side* closed forms lost to a contemporaneous preprint (see below); the estimation layer is untouched by anyone. **Two pre-registered real-data tests run 2026-08-06, both adversarially verified the same day, both DOWNGRADED, and NEITHER has tested OP1.** Attempt 1 (NYMEX front calendar spreads): every number reproduces byte-exactly from the frozen seed and there is no look-ahead, but the PnL rule deletes the monthly roll increment, which carries 124 % of HO's, 93 % of RB's and 55 % of NG's measured mean reversion, so the traded series is a unit-root process in all four cases — REFUTING → NO-GO on the instrument. Attempt 2 (crypto perp–spot basis) removed that wedge structurally (no expiry, no roll, no hedge ratio, `corr(u, Δx) = 0.9991`) and failed one level up: the frozen gates admitted **1 of 57** symbols, §9.2 then forbade any verdict on a one-instrument panel, and the exploratory run has ~4.7 independent evaluation windows and **no valid null**. Verification reproduces the primary read-out to **2e-19** with a from-scratch rebuild and downgrades the significance framing only |

**Zero refutations across all seven.** Every verification pass found real content to confirm and real gaps to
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

## What stayed open, honestly

Full nonlinear resolution of problems 4 and 6, and the localization lemma in problem 1, are
real open mathematics — not because the attempts were weak, but because (per the original
survey's own depth ratings) these were flagged low-probability-of-clean-win going in. That
calibration held. "Still open, here's the exact fence" was the correct outcome for the hardest
targets, and is now a documented, precise fence rather than a vague one.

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

**Sharpened a third time 2026-08-06 by problem 7's *second* applied test and its verification.**
Three rules, each earned by a specific defect:

1. **A screening gate is only as transferable as the ratio it depends on.** The perp-basis test
   removed the modelled-vs-traded wedge structurally and then failed one level up: the gate that
   admitted the instrument (≥ 8 band reversals per evaluation window) read **39.1** on the sample it
   was measured on and **2.65** on the sample that was traded, because the basis's own scale
   collapsed 14.11 → 5.00 → 1.70 bp against a contractually fixed 18.60 bp cost. Everything in a
   band policy is a function of `c = c̃/s`, and `c` moved 1.32 → 4.86 between the two subsamples.
   *Rule: re-evaluate every admission gate on the held-out subsample before reading any result, and
   abort if the deciding ratio has moved materially.*
2. **A permutation placebo is not automatically a matched null.** Permuting the increments of a
   *stationary* series produces a random walk whose level sd is 185 bp against the real 5 bp, so a
   *level-band* policy on the placebo trades a 12–29× wider band — which is why the test's P1 and
   P2a had no power in either direction. The repaired within-block version fixes the scale and
   breaks something else: it preserves each block's increment sum, pinning the placebo level to the
   real level at every block boundary, so each evaluation window becomes a Brownian bridge and the
   placebo acquires reversion at exactly the band scale. *Rule: validate a null on the feature the
   policy actually keys on (here, the level), not only on its nominal size under a random walk —
   and check what the null accidentally preserves as well as what it destroys.*
3. **Every null that finished gets reported, whichever way it points.** The second test computed
   999 draws of that block-permutation placebo, committed them, and reported the numbers nowhere;
   under it the result is significantly *worse* than the placebo at 7 of 8 spans (5 of 8 after
   Holm), against 0 of 8 under the null that was reported. The verdict does not change (that null
   is invalid too, and the frozen rule forbids a verdict on a one-instrument panel), but the
   headline claim "not distinguishable from a placebo in *either* direction" does not survive. This
   is the first test's silent-truncation failure relocated from the batching into the write-up.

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
   **Second attempt, same day, also downgraded** (`applications/problem7_statarb_perpbasis_results.md`;
   ROADMAP, perp-basis rows). The crypto perp–spot log-basis was chosen precisely to remove that
   wedge — a perpetual has no expiry, no roll and no re-basing, and one contract is one coin, so
   there is no hedge ratio either — and `corr(u, Δx) = 0.9991` confirms the traded stream *is* the
   modelled stream. It failed one level up. The frozen band-crossing gate admitted **1 of 57**
   symbols at retail taker fees and **1 of 5** at the only sampling frequency the design's own
   matched control validates, so the pre-registration's §9.2 (a panel of fewer than three
   instruments can produce neither verdict) made the primary test **NOT RUN** before any backtest
   was spent — the improvement over attempt 1, which had to burn one to find a defect of the same
   class. The exploratory single-instrument run is uninformative about OP1: ~4.7 independent
   evaluation windows, and no valid null (see the process note above). **Hedge-ratio error still
   remains the sharpest open item — two applied tests have now removed it by construction and
   neither has been able to reach it.** What attempt 2 leaves behind, quantified and transferable:
   the binding constraint is `c = c̃/s`; below ≈ 2 completed band crossings per evaluation window the
   pipeline returns a *negative* rate on data that is exactly an OU obeying the theorem (which
   partly explains attempt 1's own numbers, since it ran at 1.3–5.5); and a one-bar execution lag
   changes gross P&L by a factor of 4.6–5.2 with cost bit-identical, so any backtest that trades at
   the signal bar's own close is measuring bid–ask bounce.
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
8. **A second applied test now exists, has been run, and has been adversarially verified —
   and the programme has learned more from its screening stage than from either backtest.**
   `applications/problem7_statarb_perpbasis_{preregistration,results}.md`, branch
   `applications/problem7-statarb-perpbasis`. The pre-registration built exactly the two gates
   attempt 1's verification asked for — a significantly negative loading of the *PnL-bearing*
   increment on the lagged signal (G2) and a direct band-crossing count (G3) — applied them to all
   57 qualifying Binance USDT-M perp/spot pairs, and they produced the deliverable: **the crypto
   perp–spot basis is not a viable instrument for testing OP1.** One symbol of 57 clears the
   crossing gate at retail taker fees; six clear it hourly at the cheapest executable tier, but
   hourly sampling is invalidated by a two-component control on which the theorem is exactly true;
   at 15 minutes, where that control is satisfied, one of five clears G2. Verification reproduces
   the primary read-out to **2e-19** with a rebuild that imports none of the project code, confirms
   the pre-registration is byte-identical to its freeze commit, and finds the frozen rules were
   applied mechanically — then downgrades the significance framing, because a completed 999-draw
   null was left unreported and says the opposite of the one that was reported (process note 3
   above). **Read attempt 2 as a NO-GO on the crypto perp–spot basis and as three transferable
   methodological results — the ≈ 2-crossings-per-window floor, the execution-lag ladder, and the
   scale-matching requirement on permutation nulls — not as evidence about OP1.** Next instrument,
   pre-registered in advance: the **cross-venue perpetual–perpetual basis**, which keeps every good
   property (no expiry, no roll, no hedge ratio, continuously quoted) while removing the 15 bp spot
   leg that dominates `c = c̃/s`. It must carry four requirements: the lag-0/1/2 gross ladder before
   any sign is trusted; re-verification of every admission gate on the held-out subsample;
   a level-scale-preserving null that does not pin the level inside the evaluation window; and a
   panel of at least three instruments.
