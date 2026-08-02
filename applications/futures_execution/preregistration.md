# Pre-registration — N-player execution theory vs futures roll windows

*2026-08-02. Written AFTER fetching raw data and running basic QC (coverage, missing-day
rates, basis-level plausibility, daily-|Δb| scale) but BEFORE computing any roll-window
statistic, any event-aligned quantity, or any test result. The analysis script will be
written to implement exactly this document; deviations, if forced by bugs/data problems,
will be disclosed in attempt1.md.*

## 1. Theory base and the mapping under test

Proven base (this repo, `notes/problem5_nplayer_execution/attempt1.md`, adversarially
CONFIRMED): in the N-player Obizhaeva–Wang transient-impact execution game with terminal
forced liquidation, (i) **flow-pinning** — the equilibrium trading pattern (blocks and
continuous rate) is pinned as an explicit *linear* function of inventories, independent
of the block-cost function; (ii) the Campbell–Nutz **quadratic** block cost is the unique
convex cost for which equilibrium exists for all inventories; (iii) for non-quadratic
(e.g. real-world proportional/spread-type) costs, existence fails via **Mode I
value-collapse** — a straddling round trip against the crowd's concurrent block earns
profit ∝ crowd dislocation, i.e. the situation is exploitable, not stable.

Mapping under test (the *falsifiable auxiliary hypothesis*, not the theorem): a futures
contract roll is the real-world analogue of the game — many large traders hold
front-month inventory and must fully unwind it by a public, scheduled deadline
(first-notice/expiry), trading in a common window. If the mapping holds at daily
resolution, the model's transient-impact + pinned-flow structure implies observable
signatures in the front-month-vs-cash basis around calendar-scheduled roll windows.

Honest specificity accounting (lesson 2 from the crypto threads): "volume is high near
rolls" is tautological and is NOT tested. The tested predictions are graded:

- **H1 (necessary condition, not unique to this theory):** roll flow creates *transient*
  price dislocation in the basis: a push during the roll window that *reverts* afterwards,
  beyond what matched non-roll windows show. Any transient-impact story predicts this;
  the N-player mapping *requires* it — if absent, the mapping fails.
- **H2 (directional version of H1):** because index/long positioning in ES and GC is
  structurally net-long-heavy and long rollers *buy the next contract* during the window,
  the newly-front contract's basis is pushed UP through the roll window and decays after:
  post-window basis change is negative relative to placebo.
- **H3 (instability/adaptation, Mode-I-specific):** real-world block costs are
  proportional (spread/fees), for which the theory proves no equilibrium exists — the
  configuration is exploitable by straddlers, hence should *self-erode* as participants
  adapt (documented in the literature as the post-2010 decay of the "Goldman roll").
  Prediction: the H1 effect is stronger in the early era than the late era.
- **H4 (shape, the most theory-specific):** flow-pinning is *linear in inventory* and the
  OW/CN structure is linear-quadratic, so event dislocation should scale ~linearly with
  roll size (elasticity ζ ≈ 1), against the square-root law (ζ ≈ 0.5) that dominates the
  empirical meta-order literature. This is the risky, distinguishing prediction; it is
  only interpretable if H1/H2 detect a dislocation at all.

## 2. Data (fetched 2026-08-02, before this document; see `data/futures/README.md`)

- ES: Yahoo `ES=F` continuous e-mini S&P front month vs `^GSPC` cash index; joint daily
  span 2000-09-18..2026-07-31. Basis b_t = log F_t − log S_t.
- GC: Yahoo `GC=F` continuous COMEX gold front month vs 10×`GLD` (spot proxy); joint span
  2004-11-18..2026-07-31. Basis b_t = log F_t − log(10·GLD_t).

Known limitations, accepted in advance: (a) expired individual contracts are not freely
available, so the continuous series *splices* to the next contract mid-roll — handled by
the censor rule below; (b) futures and cash closes are not perfectly synchronous
(≤ ~1h) — this adds endpoint noise, symmetric between real and placebo windows; (c) GLD
carries ~0.4%/yr expense drift — negligible within windows (~0.2bp/day).

## 3. Event calendar (public, computable in advance — no look-ahead)

- ES events: A = expiry = third Friday of Mar/Jun/Sep/Dec (mapped to the latest joint
  trading day ≤ that Friday). CME roll activity concentrates in the 6 trading days before
  A; data vendors switch the continuous series near "roll Thursday" (≈ A−6 trading days).
- GC events: delivery months Feb/Apr/Jun/Aug/Oct/Dec; A = first-notice-day proxy = last
  joint trading day of the preceding month. Roll activity concentrates in the ~5 trading
  days before A; the continuous series switches shortly before A.
- Events require full data on [A−80, A+8] (for windows + standardization); events failing
  this are dropped and counted.

## 4. Windows, censoring, standardization (identical machinery for real and placebo)

Trading-day offsets on each asset's joint calendar; Δb_t = b_t − b_{t−1}.

- ES: late-window build W = changes at offsets {A−4..A−2} (new-front leg, after the
  typical vendor splice); post window P = {A−1..A+4}. Splice-censor zone Z = {A−6..A−2}.
- GC: W = {A−2..A}; P = {A+1..A+5}. Z = {A−5..A}.
- Censor rule: within each event's Z, the single change with the largest |Δb| is excluded
  from any window sum (removes the vendor splice jump, which carries the calendar-spread
  relevel). Identical rule applied at placebo anchors.
- Scale: s_e = RMS of Δb over the 60 joint trading days ending at A−15 (fully
  pre-window). Standardized sums: z^W_e = ΣΔb(W)/(s_e·√k_W), z^P_e = ΣΔb(P)/(s_e·√k_P),
  k = number of uncensored changes. Winsorize z^W, z^P at |z| ≤ 6 (primary; unwinsorized
  reported as robustness).

## 5. Test statistics and null

- **T1 (primary; H1):** S1 = mean_e[z^W_e · z^P_e]. Sign-agnostic push-then-revert ⇒ S1
  more negative than placebo. One-sided placebo p.
- **T2 (secondary; H2):** S2 = mean_e[z^P_e]; predicted negative vs placebo. One-sided.
- **T3 (secondary; H3):** S3 = S1(events before 2016-01-01) − S1(events after); predicted
  negative (stronger early effect). Placebo replications split with the same per-era
  counts. One-sided.
- **T4 (conditional; H4):** only if T1 or T2 rejects at 5% in that asset. OLS of
  log|ΣΔb(P)| on log SIZE_e across events, SIZE_e = Σ volume over W∪P divided by the
  trailing 250-day mean volume ending A−15; events with missing volume dropped (counted).
  Event-resample bootstrap CI (4000). Read-out: ζ ≈ 1 (linear, OW/CN-consistent) vs
  ζ ≈ 0.5 (square-root law). Attenuation from measurement noise acknowledged: a CI
  covering both is AMBIGUOUS, not confirmation of either.

**Placebo null (preserves volatility clustering by construction — real series, resampled
dates):** R = 4000 replications; each draws n_e anchors uniformly without replacement
from eligible days (full window span available; ≥ 8 trading days from every real anchor;
≥ 15 trading days between placebo anchors), then applies the *identical* window/censor/
winsorize/standardize machinery. p = fraction of replications with statistic ≤ real value
(for one-sided "more negative" predictions).

**Null validation before running the real test (lesson 1):** 300 synthetic AR(1)+
GARCH(1,1)-t5 basis series per asset (AR coefficient and unconditional variance matched
to the real basis; GARCH α=0.08, β=0.90), real anchor calendar, full T1 pipeline with
R=500. PASS iff empirical rejection rate at nominal 5% lies in [2%, 9%]. If FAIL, the
null is fixed and re-validated before any real-data result is computed.

## 6. Decision rule (fixed now)

- **CONFIRMING (of the mapping):** T1 p < 0.05 in both assets, or p < 0.01 in one with a
  same-sign point estimate in the other; T2 sign consistent. H4 then adjudicates whether
  the *specific* LQ/flow-pinning structure (ζ≈1) or generic concave impact (ζ≈0.5) fits.
- **REFUTING (of the mapping):** T1 p > 0.20 in both assets with |S1_real − mean placebo|
  < 0.5 placebo SD ⇒ no detectable roll-window transient-impact signature at daily
  resolution; the roll-as-OW-game application gains no support and the thread reports a
  negative result.
- **AMBIGUOUS:** anything else (one-asset marginal significance, era-only effects, etc.).
  Era-only (early) significance + T3 rejection is reported as *partial support for the
  Mode-I exploitation-then-adaptation reading*, explicitly weaker than CONFIRMING.

All computed numbers are reported regardless of outcome. Robustness variants (uncensored;
P shifted ±1 day; unstandardized; unwinsorized; 2020 excluded for GC) are labeled as
such and cannot upgrade the primary verdict.

What outcomes mean: the theorems are proven mathematics and are not at stake; this tests
whether the futures-roll *application* of them has observable content in free daily data.
A negative here means the mapping (at this resolution, with cash-basis observables) is
unsupported — parallel to the honest negative in the crypto-funding application.
