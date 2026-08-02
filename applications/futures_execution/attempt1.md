# Futures-roll application of the N-player execution theory — attempt 1

*2026-08-02. Application thread of `notes/problem5_nplayer_execution/attempt1.md`
(flow-pinning + Campbell–Nutz cost rigidity, adversarially CONFIRMED). Pre-registration:
`preregistration.md` (committed 87a2772 BEFORE any event-window computation). Scripts:
`fetch_data.py`, `analysis.py`, `diagnose_splice.py`. Raw data: `data/futures/`.
Results JSON: `results/`.*

**Headline: the pre-registered test is INVALIDATED by a data-integrity failure discovered
post-hoc, not by the theory failing and not by the theory succeeding. The mechanically
computed primary outcome would read "CONFIRMING" (ES p < 0.00025), but a diagnostic
proves that number measures vendor splice conventions and cash-futures carry mechanics,
not execution impact. Verdict: NO VALID TEST of the mapping was obtained from free daily
continuous-series data; one labeled-exploratory signal (post-expiry decay of new-front
richness, p ≈ 0.004, in the pre-registered direction of H2) is suggestive but cannot be
claimed. The theory-specific discriminating test (H4, linear vs square-root impact
scaling) was never validly reached.**

## 1. What was tested (fixed in advance)

Mapping under test: a futures roll ≈ the N-player Obizhaeva–Wang forced-liquidation game
(many large traders, real price impact, public scheduled deadline). Graded predictions
(pre-registered §1): H1 transient push-then-revert in the front-vs-cash basis around
calendar-scheduled roll windows (necessary condition); H2 directional post-roll decay;
H3 era decay (Mode-I exploitation-then-adaptation); H4 dislocation ~linear in roll size
(ζ ≈ 1, flow-pinning/LQ) vs the square-root law (ζ ≈ 0.5) — the only prediction specific
to THIS theory rather than to generic transient-impact stories.

Data: Yahoo keyless daily bars — `ES=F` vs `^GSPC` (2000–2026, 102 events) and `GC=F` vs
10×`GLD` (2004–2026, 128 events). Expired individual contracts are purged from every
free source checked (Yahoo; Stooq is behind an anti-bot gate), so no historical
front+second curve data exists freely — accepted in advance as limitation (a), handled
by a splice-censor rule built on the assumption that vendors switch the continuous
series near the institutional roll (ES: expiry−6 to −5 trading days).

Method: placebo-date null (real series, resampled dates — preserves volatility
clustering by construction), R = 4000; winsorized standardized window sums; the null was
validated on synthetic AR(1)+GARCH(1,1)-t5 ground truth BEFORE the real run (empirical
size 5.3% / 6.0% at nominal 5%, gate PASS — `results/null_validation.json`). Lesson 1
from the crypto threads applied from the start.

## 2. Pre-registered results, exactly as specified (`results/results.json`)

| statistic | ES | GC |
|---|---|---|
| T1 primary S1 (push×revert product) | **−0.309** vs placebo −0.010±0.047, p < 0.00025 | −0.022 vs placebo −0.021±0.056, p = 0.489 |
| T2 S2 (directional decay, predicted <0) | **+0.169, p = 1.000 (wrong direction, extreme)** | +0.016, p = 0.587 |
| T3 S3 (era decay, predicted early>late) | +0.577, p = 1.000 (LATE era stronger — opposite) | +0.157, p = 0.914 |
| T4 (triggered by T1) | ζ = −0.04, CI [−0.57, 0.43] | not triggered |

Under the pre-registered decision rule this mechanically reads CONFIRMING (T1 p < 0.01
in one asset, same-sign point estimate in the other). It is not.

## 3. Post-hoc data-integrity diagnostic — why §2 is an artifact

Three internal red flags (T2 extreme in the WRONG direction; T3 opposite to H3 with the
effect concentrated 2016+; T4 ζ ≈ 0 nonsensical) prompted an event-aligned profile of
mean Δbasis and volume by trading-day offset (`diagnose_splice.py`). Findings:

- **ES:** Yahoo switches ES=F AT expiry (offset 0), not at the institutional roll:
  volume collapses into offset −1 then jumps back at 0, where mean Δb spikes +18bp
  (pre-2016) / **+31bp (2016+)** — the calendar-spread splice jump, matching the
  2022–2026 funding-carry ≈ 50–75bp/quarter averaged with near-zero 2016–2021 carry.
  So the pre-registered P window {−1..+4} contains the splice, and the censor zone
  {−6..−2} never touches it. Mechanism of the fake reversal: the OLD contract's basis
  converges deterministically to ~0 into expiry (W-drift = −carry-decay), the splice
  then jumps by the FULL next-quarter carry with the opposite sign (positive carry:
  W down, P up; negative carry: W up, P down) — an offset-locked anticorrelation
  proportional to carry², in either carry regime, with zero execution impact needed. It
  also explains T2 (+, splice-dominated), T3 (biggest |carry| era = 2022–2026), and its
  survival in the uncensored/unwinsorized/p_shift+1 variants.
- **GC:** Yahoo GC=F tracks the **spot-month contract including non-active months**:
  mid-month volume 2–1,200 contracts (the active gold front trades ~10⁵/day), spiking
  only at month-end switches. The series consists of thin stale prints in contracts the
  gold roll never touches. The GC null result is therefore UNINFORMATIVE about the roll
  (not evidence of absence). `data/futures/README.md` carries the correction.

Conclusion: the pre-registered test is INVALID — the auxiliary assumption "vendor
splice sits near the institutional roll and can be censored in Z" is false for ES, and
the "front-month" premise is false for GC. Per the repo's discipline the mechanical
CONFIRMING is retracted; the honest verdict for the pre-registered test is
**AMBIGUOUS/NO-VALID-TEST (invalidated by data integrity), nothing about the theory**.

## 4. Labeled exploratory follow-ups (post-hoc, NON-confirmatory — `results/exploratory_es.json`)

Splice-free window redesigns, ES only (GC unfit):

- `ES_oldfront_only` (W = {−6..−4}, P = {−3..−1}, single contract): S1 = −0.277 vs
  placebo −0.118±0.080, p = 0.0395. NOT interpretable as impact reversal even
  exploratorily: expiry pins the old-front basis to ~0, so ANY window fluctuation must
  mechanically revert by expiry — an end-pinning negative-product bias that placebo
  windows (no pinning) do not share.
- `ES_skip_splice` (W = {−4..−2} old front; P = {+2..+4} new front, splice days 0/+1
  dropped): S1 = −0.015, p = 0.28 (no cross-leg reversal), but **S2 = −0.157,
  p = 0.0037** — the new front's basis DECAYS over the 3 days after expiry relative to
  placebo, exactly H2's pre-registered direction (roll buying leaves the new front rich
  at expiry; richness decays). Both raw carry-decay rates and placebo days share the
  same average per-day carry decay, so this is not obviously the carry artifact again —
  but the window was chosen after seeing the data, so its p-value cannot be taken at
  face value. Status: SUGGESTIVE ONLY; would need pre-registered confirmation on data
  that can separate carry from impact (i.e. real curve data).

## 5. Honest accounting

- Confirmed nothing; refuted nothing about the theory. The mapping received no valid
  test at this data resolution.
- What failed was identified precisely: free continuous-series daily data puts vendor
  artifacts (splice-at-expiry; spot-month tracking) exactly inside the measurement
  window of any roll test, and free sources do not carry expired per-contract data. The
  crypto-thread lessons (validated null, pre-registration, placebo symmetry) worked as
  designed — the null gate passed and the pre-registration is what makes the §2→§3
  retraction clean rather than a quiet re-spec.
- H4 — the ONLY prediction that discriminates this theory from generic
  transient-impact/square-root-law stories — was never validly reached.
- Prerequisites for a real attempt 2 (in order of value): (i) per-contract daily
  settlements for front+second month spanning ≥ 30 rolls (CME DataMine historical
  settlements are licensed/paid; Nasdaq Data Link's free CHRIS depth-2 continuous series
  was discontinued; if any free/cheap source of the calendar spread itself emerges, the
  whole design in `preregistration.md` transfers verbatim with b := calendar spread and
  no splice problem); (ii) that data would carry per-leg volume + open interest, giving
  a real roll-size measure for H4's ζ test; (iii) intraday data would be better still
  but is not required.
- Recommendation: PARK this application until curve data is available; do not iterate
  further on cash-basis proxies — the two artifacts found here are structural to that
  proxy, not fixable by window tuning. The exploratory §4 signal is the one concrete
  reason to revisit rather than abandon.
