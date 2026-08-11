# Synthesis — results across the surveyed open problems

2026-08-02 (problems 1–6); **updated 2026-08-06** with survey area #6 / problem 7; **updated 2026-08-10** with problem 7 attempt 2 (hedge-ratio error) and its adversarial verification; **updated 2026-08-11** with problem 7's **third and fourth** applied tests — the first on a genuine estimated-`β` pair, and the first on a *structurally pinned* one — and their adversarial verifications.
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
| 7 | Break-even data span for OU stat-arb (survey area #6) | high tractability | **SOLVED (a),(b); (c) as a sketch; (d) REFUTED-as-posed and restated** — the strongest single result in the programme: an explicit, adversarially verified `1/T` law for the plug-in Bertram policy. Priority for the *oracle-side* closed forms lost to a contemporaneous preprint (see below); the estimation layer is untouched by anyone. **Pre-registered real-data test run 2026-08-06 and then adversarially verified the same day: every number reproduces (byte-exactly from the frozen seed) and there is no look-ahead, but the verdict is DOWNGRADED from REFUTING to a NO-GO on the instrument — the PnL rule deletes the monthly roll increment, which carries 124 % of HO's, 93 % of RB's and 55 % of NG's measured mean reversion, so the traded series is a unit-root process in all four cases and the test could not bear on OP1's applicability**. **Attempt 2 (2026-08-07/10, branch `problem7-statarb-hedgeratio`) closes the programme's own sharpest open item, hedge-ratio error, and was adversarially verified 2026-08-10: CONFIRMED at `χ = 0` at every level, with one DOWNGRADE (the `χ ≠ 0` rate theorem omits a channel linear in `β̂`'s error) and no refutation.** **Third applied test 2026-08-11 (branch `applications/problem7-statarb-realpair`) — the first ever on a genuinely *estimated* hedge ratio: verdict NOT RUN on a pre-registered clause, adversarially verified the same day and CONFIRMED, with five write-up corrections.** **Fourth applied test 2026-08-11 (branch `applications/problem7-statarb-pinnedpair`) — the first on a *structurally pinned* `β₀` (US dual-class share pairs and same-benchmark ETF pairs, where the log-price cointegrating vector is exactly `(1,−1)` by charter or by creation/redemption, yet `β` is still estimated): verdict **NOT RUN decided at the pre-freeze power-check stage itself**, before any held-out quantity existed — adversarially verified CONFIRMED with one DOWNGRADE. After four rounds the hedge-ratio theorem has been confirmed 0 times, refuted 0 times and actually tested 0 times; no live edge is supported, not even partially, and rounds 3 and 4 computed no PnL number at all.** |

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

## What stayed open, honestly

Full nonlinear resolution of problems 4 and 6, and the localization lemma in problem 1, are
real open mathematics — not because the attempts were weak, but because (per the original
survey's own depth ratings) these were flagged low-probability-of-clean-win going in. That
calibration held. "Still open, here's the exact fence" was the correct outcome for the hardest
targets, and is now a documented, precise fence rather than a vague one.

**And, after FOUR applied rounds, problem 7's empirical side stayed open too — which is the
programme's most instructive negative.** The theory is settled: OP1 and the hedge-ratio extension
are proven and adversarially verified. **Neither has ever been confirmed or refuted on data, and
the hedge-ratio theorem has never actually been tested.**

Round 1 (NYMEX calendar spreads) failed at the *instrument* — the traded series was not the
modelled series, because the reversion lived inside a monthly roll no position holder can hold
through. Round 2 (crypto perp–spot basis) failed at the *regime* — the cost-to-volatility ratio
moved 1.32 → 4.86 between calibration and evaluation, and one instrument passed the screen.
Round 3 (cross-coin spot pairs, the first with a genuinely estimated hedge ratio) closed both of
those holes and *measured them absent*, then failed at the one parameter it had gated on rather
than defended: reversion speed, which fell 5.7× across the whole 57-symbol universe between the
sample halves. Round 4 (US structurally pinned pairs — two share classes of one issuer, or two
ETFs on one index, where `β₀ = 1` by charter or by the creation/redemption mechanism and cannot
drift) closed *that* too, by construction, and ran round 3's prescribed **pre-flight power check
before freezing**. It stopped there, on simulation evidence alone, with no held-out number ever
computed.

**What round 4 found is the sharpest statement the programme has produced**, and it is a property
of an entire instrument class rather than of one instrument choice: across all 32 US pinned pairs,
reversion speed and single-OU fidelity are in **direct, monotonic conflict**. Every liquid pair
fast enough for the theorem (`Θ = κT ≥ 13`) carries an 11–44 % i.i.d. closing-print-noise share;
every pair whose spread really is one Ornstein–Uhlenbeck process is too slow, by an order of
magnitude. **Fast reversion in a structurally pinned spread is measured to be closing-print noise,
not mean reversion** — and the same arbitrage bound that pins `β₀` is what keeps the spread inside
that noise floor, so the tension looks generic. Two supporting facts, both new and both
independent of any theorem: the cointegration gate's power is a function of `Θ` **alone**, flat
across a 64× change in observation count (so "sample intraday" is dead as a repair, at the level of
the gate this time), and the round's two blocking conditions — gate power and statistic power —
are **coupled through the training span `T` and trade off against each other**, so that no `T`
satisfies both, and neither does the fidelity relaxation the round refused in writing.

The honest reading of the exploratory numbers in round 3, after adversarial verification, is that
they are **not** evidence for the hedge-ratio mechanism: the headline significance test
(`D_trip > 0`) is non-negative by construction and 99.5 % of its pooled value comes from that
non-negative term; the one clean clause is graded inside a factor-7.7 band against a null
mis-calibrated in `κ` for half the panel; and the two quantities that are *not*
construction-guaranteed both point away from the model — the induced random-walk share is 14–77 %
where the theorem says a few percent, and the cross channel `χ²g₅ ≥ 0` measures −3.6 to +3.3.
**No live, implementable statistical-arbitrage edge is supported by anything in this programme**,
and rounds 3 and 4 computed no PnL number at all, by design and in advance.

**The four-round conclusion, stated plainly.** This is not a refutation — nothing measured in four
rounds contradicts either theorem, and both remain proven and verified. It is a *measured
identifiability obstruction*: the theorem's effect is `O(1/Θ)`, `Θ` must be bought with calendar
span and provably cannot be bought with frequency, and the publicly tradable instruments that
would supply the span either do not mean-revert fast enough or are not really one OU when they do.
Four rounds converted "we have not tested it" into a specific, quantitative statement of why it is
hard to test — and each round's failure arrived strictly earlier than the last, round 4's for the
price of a screening pass, before its own freeze.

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
5. **Problem 7's mis-specification item — hedge-ratio error — is THEORY-COMPLETE and, after
   FOUR applied rounds, still never tested. Round 4 (`applications/problem7_statarb_pinnedpair_results.md`,
   verified CONFIRMED with one DOWNGRADE) removed round 3's stated obstruction completely — a
   `β₀` pinned by charter that cannot drift, an exact `ê`, a signed non-tautological primary,
   disjoint windows at every span — and stopped one stage EARLIER, at its own pre-freeze power
   check, because across the entire US pinned-pair universe reversion speed and single-OU
   fidelity are in direct conflict and its two blocking clauses are coupled through `T` so that
   no training span satisfies both. **A round 5 must first exhibit, on simulation alone and before
   freezing, one instrument that clears the gate at ≥ 50 % AND gives the signed primary ≥ 0.80
   power at the SAME `T`, with noise share ≤ 10 % and `|χ| ≳ 0.3` on ≥ 3 symbol-disjoint
   members. If no such instrument can be exhibited, the honest status of the hedge-ratio theorem
   is a proven result with a measured, documented identifiability obstruction — which is what
   these four rounds have established.** The two untried directions: a genuine dual-listed company
   (CUK does not resolve on the free endpoint; a paid source would settle it in an afternoon) and
   longer *calendar* spans — more years, not finer bars, since frequency provably cannot buy `Θ`.**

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
