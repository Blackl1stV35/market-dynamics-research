# Synthesis — round 1 results across all 6 open problems

2026-08-02. Full detail and verification chains in `ROADMAP.md` and `notes/*/attempt*.md`.
This file is the compressed executive view.

## Scorecard

| # | Problem | Depth | Outcome |
|---|---|---|---|
| 1 | Horizon-structure theorem | most tractable | **PARTIAL, strong** — no-go theorem + fast-layer formula CONFIRMED; one honest open remainder (a masking counterexample, precisely stated) |
| 2 | Hawkes exponent gap (rough vol) | crisp | **CONFIRMED, with a bonus** — corrected a real citation error in the original survey; empirical reconciliation genuinely computed and matched |
| 3 | Brock-Hommes ergodicity | under-explored | **PARTIAL, strong** — full ergodic/transient dichotomy proven; a genuine folk-belief ("switching+noise→fat tails") proven FALSE for the canonical model |
| 4 | Kyle-Back uniqueness | concrete | **PARTIAL** — frozen-linear theory complete and provably sharp (round 2); OP-A/OP-B still open. *See the 2026-08-06 addendum below: rounds 3–7 have since proven all-horizon rigidity conditional on a decoupling field, and then proven that the field itself ceases to exist at a finite horizon — so the architecture is horizon-capped and OP-A is open beyond it, not false there.* |
| 5 | N-player execution rigidity | genuinely deep | **CONFIRMED** — full convex-cost rigidity theorem, extending a 2026 published result from the quadratic case to the general convex case |
| 6 | Volterra pathwise uniqueness | genuinely deep | **STILL OPEN, as expected** — two new confirmed theorems (one answering a question the source paper posed as open), problem genuinely harder than 1-4 |

**Zero refutations.** Every verification pass found real content to confirm and real gaps to
report; none of the six attempts turned out to be hollow or fabricated. Two attempts (2, 4)
found and fixed real errors made earlier in this same research program (a misread theorem in
the original survey; an incomplete proof in round 1 of problem 4) — the self-correction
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

## What stayed open, honestly

Full nonlinear resolution of problems 4 and 6, and the localization lemma in problem 1, are
real open mathematics — not because the attempts were weak, but because (per the original
survey's own depth ratings) these were flagged low-probability-of-clean-win going in. That
calibration held. "Still open, here's the exact fence" was the correct outcome for the hardest
targets, and is now a documented, precise fence rather than a vague one.

## Addendum 2026-08-06 — Problem 4 after rounds 2–8 (this file otherwise describes round 1)

The Problem 4 row above and "next steps" item 2 below are round-1/round-2 vintage and are now
stale. Seven further attempt→adversarial-verification cycles (rounds 2–8, full record in
`ROADMAP.md` row 4) have moved OP-A to the following state, which is **not** a resolution of
Kyle–Back uniqueness and is not claimed as one:

- **Proven, unconditionally, at the adapted symmetric freeze:** ρ ≥ 1 for the full two-sector
  system at every horizon (round 6, Thm 2.3 — confirmed twice, including an independent PDE
  proof by maximum principle), and rigidity (no multiplicity) at **every horizon at which a
  bounded decoupling field exists** (round 5, Thm 5.3).
- **Proven negatively (round 7, confirmed here):** such a field does **not** exist beyond a
  finite, coefficient-dependent horizon. On explicit coefficients admissible under the
  standing hypotheses — including the no-bluffing sign — the field blows up at T ≈ 3.07
  (Θ = 2, L₁ = 4), and the same construction driven to its optimum reaches T ≈ 0.27 at
  Θ = L₁ = 8. The mechanism is a damped-wave instability of the constraint {ρ < ∞} in which
  the symmetric sector supplies an *undamped* companion to a damped variable; it is a
  transversal crossing of a constraint by a perfectly regular flow, not a PDE singularity.
- **Therefore:** the decoupling-field architecture is horizon-capped as a matter of the
  object, not of the technique — no repair of the existence step can complete it. **Beyond
  that horizon uniqueness is *unaddressed*, not false.** No second equilibrium has been
  constructed at any point in this thread, and none is visible.
- **Two caveats that keep this short of a resolution.** (i) The counterexample lives in the
  *hypothesis class* the architecture is formulated in; nothing characterises which coefficient
  families actually arise from a pair of Kyle–Back equilibria, so a class-level counterexample
  cannot by itself decide the model. (ii) It killed the *Markov* field, and [QZ]'s own abstract
  warns that their unique small-time equilibrium "may not be Markovian" — so excluding a
  non-Markov solution of the Riccati system was a real remaining question, not a formality.
  **Round 8 closed caveat (ii); caveat (i) stands.**
- **Round 8 (attempt 8, verified 2026-08-06): the non-Markov question is settled where it was
  askable, and it settles *against* the architecture.** Composing two lemmas built in earlier
  rounds for unrelated purposes — round 6's "a Riccati field manufactures a solution of the
  linear system with a strictly positive forward flow" and round 5's "for *any* solution of the
  linear system and *any* admissible field the verification process Λ solves a linear BSDE with
  zero terminal value" — gives a four-line proof that **the admissible Riccati solution is
  unique whenever it exists**, with no Markov and no sign hypothesis (Theorem 2.4). Verified
  independently: the identity holds with the forward variable carried as a free symbol, so the
  "no residual forward-variable dependence" step is not an artifact of the note's change of
  unknowns. Consequence: round 7's blow-up is a **non-existence result in every solution class**,
  not merely for Markov fields — the non-Markov class inherits the failure rather than rescuing
  it. Also proven: a Banach fixed point giving a family-uniform existence horizon
  `δ₀ ≥ 1/(2400(Θ+L₁)²)` (honestly *below* [QZ]'s own δ\*, but supplying a *field*, which [QZ]
  do not), and a three-way dichotomy for what failure of the field can mean — one branch of
  which would be genuine multiplicity. **Two verification downgrades:** the round's claim to have
  closed the *asymmetric freeze* does not survive — re-deriving the N=2 difference system at a
  general freeze point shows the extra `b₀ e dB` term is one of four asymmetry channels, not the
  only one, so that residue is restored (a mis-identification inherited from round 4, whose own
  theorem is unaffected); and "unconditional rigidity on `[0,δ₀]`" is PROVEN-modulo one
  BMO-class energy estimate, because the fixed point delivers `Z ∈ BMO` where the uniqueness and
  rigidity theorems want `Z ∈ L^∞`.

Honest one-line status: **OP-A remains open, but the fence has moved from "which lemma is
missing" to "this architecture provably cannot reach global horizons *in any solution class*,
and a different one is needed".** Next-steps item 2 below ("resolving G2 would close OP-A") was
already refuted in round 3 and should be read as superseded. The sharpest live target is now
round 8's §5 dichotomy: decide whether the τ\* crossing is a conjugate point (in the
finite-dimensional analogue it always is, which would make round 7's theorem a *multiplicity*
theorem in disguise) or an explosion of the forward flow (which carries no information about
equilibrium uniqueness). The note labels it OPEN and gives evidence in both directions.

## Process note

Every attempt leaned on very recent (2025-2026) arXiv preprints. Every one of those citations
was independently fetched and checked against its actual content before any downstream math
was trusted — this caught zero fabrications, but did catch several real paraphrase/attribution
errors, which were corrected rather than ignored. This citation-first discipline should carry
forward to any future round.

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
