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
| 7 | Break-even data span for OU stat-arb (survey area #6) | high tractability | **SOLVED (a),(b); (c) as a sketch; (d) REFUTED-as-posed and restated** — the strongest single result in the programme: an explicit, adversarially verified `1/T` law for the plug-in Bertram policy. Priority for the *oracle-side* closed forms lost to a contemporaneous preprint (see below); the estimation layer is untouched by anyone. **Pre-registered real-data test run 2026-08-06: REFUTING of the OU model's applicability to NYMEX calendar spreads (not of the theorem), with the failure cleanly attributed to mis-specification by a matched-OU control** |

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
5. **Problem 7's mis-specification item — sharpened, and enlarged, by the real-data test.**
   Theorem 4 shows that mis-*estimating* a correctly specified OU spread can only shrink the edge,
   never reverse it, and part (d) shows selection over a larger universe helps rather than hurts.
   That eliminates two of the standard explanations for observed edge decay and leaves
   mis-*specification* carrying most of the weight. The pre-registered real-data test
   (`applications/problem7_statarb_test_results.md`, 2026-08-06) then **narrowed where that weight
   sits, against the repo's own prior expectation**: it was run on four NYMEX front calendar
   spreads with contractual `(+1, −1)` weights — **no hedge ratio anywhere** — and the OU
   specification still failed decisively on three of four. So cointegration-vector error is *not*
   the whole of the open item; the univariate spread dynamics are. The two measurable culprits are
   a band-crossing rate 4–16× below what the matched OU implies (so the ergodic rate never runs
   over a realistic horizon), and an exact OU MLE that returns `ρ̂ ≥ 1` on 50–81 % of the very
   training windows the theorem tells the trader to use.
6. Problem 7's smaller residues, in decreasing tractability: rolling re-estimation (should beat the
   frozen-policy minimax constant); the finite-trading-horizon start-up correction; the exponential
   tail rate `λ` of the demeaned Dickey–Fuller functional analytically (measured 0.239 ± 0.003,
   plain-BM heuristic 1/4); the extreme-value law of the near-unit-root OU MLE (the missing piece
   for a sharp `N*`); uniformity of the `1/T` remainder as `c ↓ 0`.
7. **A real applied test now exists — and has been run.** `applications/problem7_statarb_test_results.md`
   (pre-registered, frozen before any PnL was computed): **REFUTING of the model's applicability,
   not of the theorem**, on NYMEX CL/HO/RB/NG front calendar spreads. Pooled realised rate is
   negative at all 8 training spans while the identical pipeline on matched OU paths is positive in
   999/999 draws, so the failure localises cleanly to the specification. Two by-products worth
   reusing anywhere: `ŝ_MLE/ŝ_sample` (null = 1 under a true OU, measured 1 124–1 608 here) is a
   free pre-trade specification test; and on a martingale placebo the realised rate *improves* with
   training span 66.5 % of the time, so "more data helped" is not by itself evidence of a `1/T`
   estimation-error law. The same test on the xauusd_system data remains open and is now cheap —
   the machinery is in `research/problem7_statarb/p7_realtest_*.py` and is DGP-agnostic. Carry the
   original caveat (the theorem is about the expected long-run rate, not the dispersion of realised
   PnL over a finite horizon) plus the new one: check the band-crossing rate first.
