# Results — LVR capture-division gap test: CONFIRMING per the frozen rule, but the frozen rule is barely tested here

*Branch `applications/problem14-lvr-bridge`. Pre-registration: `applications/problem14_lvr_bridge/preregistration.md`,
frozen 2026-08-14, **AS AMENDED** — Amendment 1 (~01:53 UTC, extends §2's window from 30 real days
to 6 real calendar months and replaces `V-BOOT` with `V-BOOT2`, resolving `V-BOOT`'s panel-size
FAIL) and Amendment 2 (~02:13 UTC, live re-validation of `V-EVENT`/`V-RELAY`/`V-DECODE` at the
amended 181-day scale — real qualifying-event count found to be 168, not the 25.75 Amendment 1
extrapolated). Theory under test: `notes/problem14_lvr_capture_division/attempt1.md`
(`attempts/problem14-lvr-capture-division` branch, adversarially verified, not re-derived here).
Script: `applications/problem14_lvr_bridge/gap_test.py`. Full machine output:
`applications/problem14_lvr_bridge/results/gap_test_results.json`.*

---

> **VERDICT: CONFIRMING** (preregistration.md §10.1, AS AMENDED, all four conditions satisfied on
> real data). The primary statistic, `T` — the block-bootstrap mean of `Resid(e) := observed_share(e)
> − (1 − 1/N_proxy(e))` over the real 38-event clean panel — has point estimate **11,750.32** and a
> 95% block-bootstrap CI of **[88.22, 43,645.03]**, comfortably clearing the pre-registered
> `≥ −0.05` floor. The companion full-panel `T_all` (n=50) agrees in sign (point **8,994.61**, CI
> `[112.37, 31,977.88]`). Pre-flight (`V-EVENT`, `V-RELAY`, `V-BOOT2`) all PASS. By the letter of
> the frozen decision rule, this is an unambiguous CONFIRMING result.
>
> **But read past the headline before treating that as support for the theory.** The single number
> that matters most in this document is not `T` — it is `CoverageRate = 2.6%` (§9.3, context-only):
> on the real clean panel, `observed_share(e)` falls inside the theory's own full swept-`α`
> envelope `[P_agg(N,1.001), P_agg(N,10^4)]` for exactly **1 of 38** events. The theory predicts a
> *share* — a number the closed form `P_agg(N,α)` guarantees is `< 1` for any finite `α` — and the
> real `observed_share(e)` values have median **17.8** and range up to **435,437**. `T` clears the
> `−0.05` floor not because the theory's division prediction is being confirmed, but because
> `Resid(e)` is essentially always a large *positive* number by construction of this real panel's
> `V0_hat` denominators, most of which are tiny or exactly zero (31 of the 84 capped events, 37%,
> have `V0_hat_usd = 0` — the "no textbook arbitrage opportunity" case, §4 below) while
> `Paid_proposer(e)` is a whole-block quantity that is essentially never small. This is
> preregistration.md's own already-disclosed §6 whole-block-conflation bias, empirically shown here
> to operate at *saturating*, not marginal, strength. A disclosed robustness arm (§12 arm 2, using
> the pool's own local peak price instead of Binance as `V0_hat`'s reference) flips `T`'s point
> estimate to **negative** (`−0.366`) and pushes `T_all`'s CI upper bound to **+0.021** — the
> closest this whole design comes to a REFUTING signal anywhere, on a construction choice this
> document itself flagged in advance as a genuine, unresolved venue-basis judgment call. Per §13,
> no robustness arm may change the verdict — it stays CONFIRMING — but no honest reading of this
> panel treats that verdict as evidence that real MEV-Boost proposer payments are consistent with
> `attempt1.md`'s priority-auction division formula. It is evidence that a `−0.05`-wide floor is a
> vanishingly weak bar against a `10²`-to-`10⁵`-scale statistic.

---

## 0. What this script computed, in outline

`gap_test.py` reads the two real, already-committed panels — `results/events_panel.json` (S3+S4:
`block`, `V0_hat_usd`, `arb_direction`, from `detect_events.py`/`build_v0_hat.py`) and
`results/mev_panel.json` (S5+S6: `N_proxy`, `Paid_proposer`, `gas_frac`, from
`build_n_proxy.py`/`build_paid_proposer.py`) — joins them on the real on-chain `block` number,
computes `observed_share`/`LowerBound`/`Resid` per event, runs the S9.1 primary statistic and its
V-BOOT2-calibrated block bootstrap, the S9.2 companion `T_all`, the S9.3 context-only diagnostics,
applies the frozen S10 decision rule, and runs all five S12 robustness arms — three of them
(2, 3, 4) on already-fetched data, two (1, 5) requiring real, new on-chain/relay data collection
for blocks this project's committed panels had never downloaded before (the 84 real events S3's
frozen 100-event cap dropped, a 37-block band failing the frozen 0.15% revert filter but passing a
loosened 0.25% one, and — for the loosened `θ_move=0.3%` sub-arm only — a fresh live rescan of the
full real 181-day window). **Join reconciliation**: `events_panel.json` and `mev_panel.json`
resolve to the exact same 84 blocks (`reconciliation.exact_match: true` in the JSON output) — both
are built from the same S3-capped, ascending-block-number list, so no honest-disagreement
resolution between the two panels was needed.

---

## 1. Two necessary, disclosed construction decisions the pre-registration's text does not spell out

Both are argued, not asserted, to be conservative — neither was a free choice available to help
either verdict.

### 1.1 `V0_hat(e) = 0` makes `observed_share` undefined, not extreme

`build_v0_hat.py`'s real run found **31 of the 84 capped events (37%)** in the `arb_direction ==
"no_trade_band"` case: `P(prev)` was already within the pool's own 0.05% fee of the real Binance
close at the event's own timestamp, so `attempt1.md §3.1`'s closed form (cited, not re-derived)
returns exactly `0` — no "textbook" CPMM arbitrage opportunity existed at that instant, even though
S3's mechanical rule still flagged the block as a same-block dislocation-and-reversion "event" from
its own intra-block price swing. This is *exactly* the false-positive risk preregistration.md
§3/§11 point 4 already named in advance ("ordinary volatile trading that happens to round-trip
within a block without being genuine cross-venue arbitrage") — this run is the first place that
risk shows up as a concrete number (37%, not a rare edge case).

**Decision**: events with `V0_hat_usd == 0` are excluded from both the full and clean panels used
for `Resid`/`T`/`T_all`, the same way "no relay match" and "no `Paid_proposer` match" are already
excluded. **Why this is the conservative choice**: leaving them in with `observed_share` treated as
`+∞` (since `Paid_proposer(e) > 0` for essentially every real block) would make `Resid(e) = +∞`,
trivially satisfying the CONFIRMING null for every such event — a pure data-artifact inflation of
`T`, not evidence. Excluding them removes an upward, CONFIRMING-favoring artifact.

### 1.2 A 95% CI, computed with V-BOOT2's own validated 90%-nominal machinery

§10.1/§10.2's text asks for a "95% block-bootstrap CI"; §8.4/`V-BOOT2`'s own calibration validated
coverage of a **nominal-90%** CI (the 5th/95th percentile, `preflight_checks.
_circular_block_bootstrap_ci_days`'s own hardcoded convention). `gap_test.py`'s
`circular_block_bootstrap_ci()` is a literal, disclosed parametrization of that same validated
function — identical circular-block-over-calendar-days resampling, identical chosen block length
(1 calendar day, V-BOOT2's own "minimum candidate that passes"), identical 5,000-rep count — that
reports an arbitrary percentile pair instead of a hardcoded one. Both the S10-mandated 95% CI and
the V-BOOT2-calibrated 90% CI are computed and reported side by side in every table below.

**A third, honest caveat on top of both of the above, discovered only after seeing the real data
(reported here, not smoothed over)**: `V-BOOT2`'s synthetic calibration DGP assumed `Resid(e)` was
approximately Gaussian, share-scaled noise (`σ_day=0.06`, `σ_idio=0.12`, chosen explicitly
"comparable in scale to S9.1's own 0.05 effect-size floor," per `preflight_checks.py`'s own
comment). The **real** `Resid(e)` distribution is nothing like that: extreme right-skewed, heavy
right-tailed, with a single event (block 25384387, §2.3 below) contributing more to `T`'s point
estimate than the other 37 clean-panel events combined. Percentile-based block-bootstrap CIs are
well known to behave poorly on heavy-tailed, mean-dominated-by-outliers data — `V-BOOT2`'s own
`[0.85,0.95]` coverage validation, run on a *qualitatively different* (light-tailed, correctly
share-scaled) synthetic distribution, is **not** a guarantee that the reported CI achieves its
nominal coverage on this real, heavy-tailed panel. This is disclosed as a genuine, unresolved
limitation of the block-bootstrap machinery as applied here, not merely of the panel's economics.

---

## 2. Primary statistic (§9.1): `Resid`, `T`, and why it is dominated by a handful of events

### 2.1 Panel construction and the full attrition chain (§10.5's mandatory table)

| stage | n | note |
|---|---:|---|
| real qualifying events, 181-day window, frozen rule | 168 | `vevent2_results.json`, Amendment 2 §B2 |
| after S3's frozen 100-event cap (`k=2`) | 84 | `detect_events.py` |
| has real `N_proxy` (≥1 relay match) | 84 | `build_n_proxy.py` |
| has real `Paid_proposer` (block-hash-matched winning bid) | 80 | 4 events: no relay's record matched the real block hash |
| **full panel** (`N_proxy` ∧ `Paid_proposer`) | 80 | S5/S6 |
| **clean panel** (full ∧ `gas_frac ≥ 0.10`) | 63 | S6 |
| full panel, `V0_hat_usd > 0` (this doc's §1.1 filter) | **50** | 30 of 80 excluded, no-trade-band |
| clean panel, `V0_hat_usd > 0` | **38** | 25 of 63 excluded, no-trade-band |

Both final panels clear S10's admissibility floors (clean `≥8`, full `≥15`) with wide margin.

### 2.2 `V0_hat` distribution over the 84 capped events (`events_panel.json`)

`min $0.00` · `p10 $0.00` · `p25 $0.00` · `median $1.95` · `mean $81.15` · `p75 $37.47` ·
`p90 $158.40` · `max $2,065.94` — direction split: 32 buy, 21 sell, **31 no-trade-band**. Half the
real qualifying events have a theory-defined "prize" of under two dollars; a third have a prize of
exactly zero.

### 2.3 `T` (clean panel, n=38) and the extreme skew

```
T point estimate (sample mean of Resid):   11,750.3157
95% CI (block bootstrap, S10's literal text):   [88.2156, 43,645.0309]
90% CI (V-BOOT2's own calibrated level):        [103.2182, 36,404.5745]
median Resid (context, not the frozen statistic):     16.8316
median observed_share (context):                      17.8064
```

Five events dominate the mean:

| block | `V0_hat_usd` | `Paid_proposer_usd` | `observed_share` |
|---:|---:|---:|---:|
| 25384387 | $0.000116 | $50.66 | **435,437** |
| 25239342 | $1.02 | $6,947.25 | 6,795 |
| 24710121 | $2.36 | $2,562.97 | 1,086 |
| 25252133 | $0.73 | $692.24 | 944 |
| 25078931 | $8.78 | $4,267.66 | 486 |

Block 25384387 alone (`V0_hat_usd = $0.0001163` — a genuine, continuous output of `attempt1.md`
§3.1's own closed form as the pool's pre-block price approaches the no-trade-band edge, not a data
bug: independently self-checked to `9.4e-17` relative error, `events_panel.json`) contributes more
to the 38-event mean than the other 37 events combined. Only **4 of 38** clean-panel events have
`observed_share < 1` (the range a genuine "share" should occupy); **17 of 38** have
`observed_share < 10`; the rest sprawl up to `4.35 × 10^5`.

---

## 3. Companion `T_all` (§9.2) and the disclosed bias-direction argument

```
T_all point estimate (full panel, n=50):    8,994.6090
95% CI:                                     [112.3672, 31,977.8751]
90% CI (V-BOOT2 level):                     [139.0397, 27,659.7071]
```

`T` and `T_all` agree in sign (both strongly positive) — S10.1(2)'s sign-agreement condition is
satisfied trivially, not informatively. §9.2's own asymmetry argument ("a REFUTING result via
`T_all` is treated as stronger evidence, since S6's bias runs upward") never gets to matter here:
neither statistic comes anywhere near the `−0.05` floor from below. **The place that argument's
spirit *does* show up is a robustness arm, not the primary/companion pair**: under arm 2's
alternative, peak-referenced `V0_hat` (§6.2 below), `T_all`'s CI upper bound is `+0.0206` —
barely, but genuinely, still non-negative, so §10.2(2)'s literal REFUTING trigger (`< 0`) is not
met even there. This is disclosed precisely because it is the single closest approach to a
REFUTING boundary anywhere in this document, on a construction this pre-registration itself flagged
as a real, unresolved judgment call (§4, §11 point 3 of the original document) — not because it
changes anything about the frozen verdict.

---

## 4. Context-only diagnostics (§9.3)

### 4.1 `CoverageRate` — the sharpest single number in this document

**1 of 38 clean-panel events (2.6%)** has `observed_share(e)` inside the full swept-`α` envelope
`[P_agg(N_proxy,1.001), P_agg(N_proxy,10^4)]`. This was pre-registered as expected to be
near-vacuous *at the upper edge only* (`P_agg(N,10^4) ≈ 1` for any real `N_proxy` — confirmed:
minimum real `N_proxy = 21` in the clean panel gives `P_agg(21, 10^4) = 0.999999791`). What was
**not** pre-registered, because no real number existed yet, is that the *lower* edge would also
fail almost everywhere — not because `observed_share` is too small (the theory's actual failure
mode of concern, §1.3 of the original document), but because it is overwhelmingly **too large**,
routinely exceeding even the near-1 upper edge by one to five orders of magnitude. A quantity the
theory's own formula guarantees stays under 1 is, in this real panel, almost never under 1.

A context sweep across the full 25-point `α` grid confirms this is not an edge-of-band artifact —
the "fraction of clean-panel events with `observed_share ≤ P_agg(N,α)`" plateaus at **10.5%** by
`α ≈ 10` and never rises above it, all the way to `α = 10^4`:

| `α` | frac. `observed_share ≤ P_agg(N,α)` | mean `P_agg(N,α)` over panel |
|---:|---:|---:|
| 1.001 | 7.9% | 0.9729 |
| 10.01 | 10.5% | 0.9827 |
| 100.05 | 10.5% | 0.9980 |
| 1000.25 | 10.5% | 0.99997 |
| 10,000 | 10.5% | 1.0000 |

Roughly 90% of clean-panel events would fail this comparison **regardless of which `α` the real
(unobservable) MEV searchers actually hold** — the theory's `α`-dependence is not the binding
constraint; the *scale mismatch* between `observed_share` and any bounded "share" is.

### 4.2 `rho_N` — reported, not diagnostic (per the pre-registration's own framing)

Spearman correlation(`N_proxy`, `observed_share`) on the clean panel: **ρ = −0.188** (p = 0.258,
n = 38) — a weak, statistically insignificant negative association. Per §9.3's own pre-specified
framing, this has no signed prediction under the theory (`P_agg` is non-monotone in `N`) and is
reported for completeness, not as evidence toward any verdict.

---

## 5. Decision (§10)

**CONFIRMING.** All four §10.1 conditions hold on the real numbers above:

1. Clean-panel `T`'s 95% CI lower bound (`88.2156`) `≥ −0.05`. ✓
2. `T`/`T_all` sign agreement (both positive). ✓
3. Panel size: clean `38 ≥ 8`, full `50 ≥ 15`. ✓
4. `V-EVENT`, `V-RELAY`, `V-DECODE`, `V-BOOT2` all PASS (`preflight_results_v2.json`). ✓

**A disclosed precedence decision, stated explicitly** (`gap_test.py`'s own `PRECEDENCE_NOTE`):
§10 lists CONFIRMING before REFUTING before AMBIGUOUS but does not literally state an evaluation
order for a real CI that could satisfy both a CONFIRMING and a REFUTING condition at once (a real
possibility given §9.2's own disclosed bias asymmetry between the two panels). This script checks
REFUTING conditions **first** and lets a REFUTING trigger override an otherwise-satisfied
CONFIRMING read, since §9.2's "stronger, not weaker evidence" framing only has force as an
override. It did not matter for this run — no REFUTING condition triggered under either panel —
but the precedence choice is recorded here so it is auditable rather than implicit.

Per §10.1's own text, quoted: *"A CONFIRMING verdict here means: the data is not inconsistent with
the theory's own `α`-independent floor... It does **not** mean the exact `P_agg(N,α)` formula is
confirmed for any specific, true `α`."* Section 6-7 below take that caveat further than the
pre-registration's own text anticipated, because the real data's own scale (§2.3, §4.1) makes the
floor being cleared almost contentless.

---

## 6. Robustness arms (§12) — reported for context; none may upgrade the verdict (§13)

### 6.1 Arm 1 — `θ_move`/`θ_revert` sensitivity

Four combinations swept (one holding `θ_revert` at its frozen 0.15% while `θ_move` moves; one
holding `θ_move` at its frozen 0.5% while `θ_revert` moves; `θ_move=0.3%` required a fresh live
rescan of the full real 181-day window, since candidates below the frozen 0.5% gate were never
recorded — 1,296 real candidate blocks found, 499 really qualifying at the loosened threshold).

| combo | real n qualifying | kept after cap | n clean | `T` point | `T` 95% CI |
|---|---:|---:|---:|---:|---|
| `θ_move=1.0%`, `θ_revert=0.15%` (frozen) | 47 | 47 | 18 | 25,410.95 | [110.95, 112,225.43] |
| `θ_move=0.5%` (frozen), `θ_revert=0.10%` | 123 | 62 | 28 | 1,021.47 | [67.22, 3,352.03] |
| `θ_move=0.5%` (frozen), `θ_revert=0.25%` | 205 | 69 | 34 | 98.90 | [51.28, 157.60] |
| `θ_move=0.3%`, `θ_revert=0.15%` (frozen), **live rescan** | 499 | 100 | 33 | 33,299.84 | [329.28, 93,967.43] |

Every combination stays trivially CONFIRMING-consistent — the theta thresholds control *which*
blocks are captured, not the fundamental `V0_hat`-vs-`Paid_proposer` scale mismatch driving §2-4.
The `θ_revert=0.25%` loosened combo has the smallest `T` (98.9, still `≫ −0.05`) — consistent with
diluting the extreme near-zero-`V0_hat` outliers across a larger, more typical panel, the same
mechanism arm 4 (§6.4) shows more directly.

*(A real, disclosed correctness note: this arm's first pass had two implementation defects — a
non-reproducible Python `hash()`-based bootstrap seed on the three free combos, and a lookup bug
in the `θ_move=0.3%` live combo that wrongly excluded original kept-84-panel blocks from its own
final panel. Both are fixed in `gap_test.py`; this arm was re-run with the fix before being
recorded here — see the `arm1_bugfix_note` field in `gap_test_results.json` for the full account.)*

### 6.2 Arm 2 — reference-price sensitivity: the closest thing to a REFUTING signal in this document

`V0_hat` recomputed using the pool's own local intra-block peak price `P(b_peak)` instead of the
Binance close as `P_ext` (S4/S11's own disclosed venue-basis judgment call). `Paid_proposer`'s
USD conversion is unchanged (still Binance — a deliberate, disclosed choice: this arm isolates
`V0_hat`'s own reference-price sensitivity, not a wholesale re-derivation of the USD accounting).

```
n_full=80, n_clean=63 (ZERO no-trade-band cases under this reference -- by construction, P(b_peak)
is the block's own most extreme deviation, so it is essentially always outside the fee band)

T (clean):     point = -0.3659   95% CI = [-0.7367, +0.2446]
T_all (full):  point = -0.4494   95% CI = [-0.7572, +0.0206]
```

This single substitution moves the point estimate from `+11,750` to `−0.37` and brings both CIs
into an economically sensible `O(1)` range for the first time in this document — because using
the block's own local peak as the "prize" reference measures something much closer in scale to
"how large was this price move" (using the pool's own liquidity) rather than "how large was the
residual cross-venue mispricing after Binance is netted out," which is frequently near-zero. Under
this construction `T_all`'s CI upper bound (`+0.0206`) sits barely above the literal REFUTING
threshold (`<0`) — the single closest approach anywhere in this analysis. **This does not change
the verdict** (§13) and is not offered as a "better" number — S4 itself frames the Binance-vs-local
choice as a genuine, disclosed, unresolved venue-basis question, not a mistake to be corrected
after the fact. It is reported because a result this sensitive to a disclosed, defensible
alternative construction is core, honest context for reading the primary CONFIRMING verdict.

### 6.3 Arm 3 — relay-set sensitivity (Flashbots + Ultra Sound only, not the full 6-relay union)

```
n_full=47, n_clean=36 (3 events had zero builders among just these 2 relays)
T (clean):     point = 12,371.59   95% CI = [72.64, 48,830.23]
T_all (full):  point = 9,544.53    95% CI = [96.22, 33,666.02]
```

Materially unchanged from the primary (`11,750.32` / `[88.22, 43,645.03]`) — expected, since
`LowerBound(N) = 1 − 1/N` is nearly flat once `N` is already large (real `N_proxy` here ranges
21–57 even on 2 relays), so `N_proxy`'s own construction is not what is driving this result either
way.

### 6.4 Arm 4 — `gas_frac` clean-panel threshold sensitivity

| threshold | n clean | `T` point | `T` 95% CI |
|---:|---:|---:|---|
| 0.05 | 48 | 9,308.78 | [73.66, 32,388.59] |
| 0.10 (primary) | 38 | 11,750.32 | [88.22, 43,645.03] |
| 0.20 | 23 | 19,391.93 | [129.64, 69,062.43] |
| 0.30 | 12 | 264.52 | [70.89, 491.58] |

Non-monotone and still always trivially CONFIRMING — tightening the attribution-density bar
(intended to mitigate §6's whole-block conflation) does not fix the underlying scale mismatch,
because that mismatch lives in `V0_hat`'s denominator, not in how much of the block's gas the
identified event's own transactions used.

### 6.5 Arm 5 — event-cap sensitivity (full uncapped 168-event population)

```
84 of 84 cap-dropped events successfully fetched (V0_hat/N_proxy/Paid_proposer/gas_frac, real data)
n_uncapped_full=102, n_uncapped_clean=71

T_uncapped:      point = 13,557.49   95% CI = [196.17, 41,013.29]
T_all_uncapped:  point = 10,087.74   95% CI = [517.67, 27,012.99]
```

Consistent with the primary capped result (`11,750.32` / `8,994.61`) — S3's deterministic
"every-2nd" downsampling did not materially move the result in either direction.

---

## 7. Why CONFIRMING here should not be read as support for the theory

Put together, §2–§6 tell one coherent, real story, not five unrelated numbers:

1. **The theory predicts a bounded share; the real, whole-block-conflated `Paid_proposer` divided
   by a real, frequently-near-zero `V0_hat` is not scale-compatible with "a share" at all.** Median
   `observed_share = 17.8`; only 4 of 38 clean-panel events are even under 1.
2. **`CoverageRate = 2.6%`, plateauing at ~10.5% across the *entire* `α` grid**, shows this is not
   an `α`-uncertainty problem the theory's own sweep was designed to bound — it is a scale problem
   the theory's `[0,1)`-valued formula was never going to produce for these particular denominators.
3. **The `−0.05` effect-size floor, calibrated (§8.4) against a share-scaled synthetic noise model,
   is four to nine orders of magnitude smaller than the real statistic's own scale.** Once
   `V0_hat` can be arbitrarily close to zero (31/84 events are exactly zero and excluded; the
   smallest surviving nonzero value is `$0.0001163`) while `Paid_proposer` cannot, `Resid` is
   mechanically almost always a large positive number, and *any* floor this narrow clears itself.
4. **Arm 2 shows this is a real, disclosed construction sensitivity, not a foregone conclusion of
   the theory being right.** A single, pre-flagged, defensible reference-price choice takes the
   sign negative and pushes the biased-upward `T_all` to the edge of REFUTING.
5. **§1.2's bootstrap-calibration caveat compounds this**: the block-bootstrap CI's own validated
   coverage properties were established on a qualitatively different (light-tailed, correctly
   scaled) synthetic distribution than the one actually observed.

None of this overturns the mechanical CONFIRMING verdict — S13 is explicit that context diagnostics
and robustness arms cannot do that, and this document does not attempt it. It substantially narrows
what that verdict is evidence *for*: not that real MEV-Boost proposer payments divide a contested
prize consistently with `attempt1.md`'s priority-auction formula, but that a `≥ −0.05` bar is not a
meaningful test once `V0_hat` can be sub-cent and `Paid_proposer` cannot.

---

## 8. Identifying-power limits (carried forward from preregistration.md §11, updated with what the real data now shows)

1. **`N_proxy` builder-undercount argument (§11.1)**: still unverified in direction, as
   pre-registered. Arm 3 (§6.3) shows it is also close to irrelevant *in practice* here — `T`
   barely moves under a 2-relay vs. 6-relay `N_proxy`, because `LowerBound(N) = 1−1/N` is nearly
   flat at these real `N` values (21–57) regardless of which relay subset produces them. The
   theory's own division prediction is not being meaningfully stress-tested through `N_proxy` at
   all in this real panel — the whole signal comes from `V0_hat`'s denominator.
2. **`α` has no empirical grounding (§11.2), and this real panel shows the sweep it was replaced
   with is close to uninformative here too**: §4.1's plateau (10.5% coverage from `α≈10` to
   `α=10^4`) means sweeping `α` does not change which events "pass" — the panel's own
   `observed_share` values are simply off the theory's `[0,1)` scale for the vast majority of
   events, independent of `α`.
3. **Whole-block conflation (§6/§11.3) is the dominant, not marginal, force in this real data.**
   The pre-registration flagged this as a real risk requiring mitigation (the `gas_frac` filter);
   the real numbers show the filter (arm 4, §6.4) does not resolve it, because the conflation
   shows up in `V0_hat`'s own near-zero denominators, a channel the `gas_frac` filter was never
   designed to address.
4. **The mechanical event rule's false-positive risk (§11.4) is now a measured 37% rate**
   (31 of 84 capped events are `no_trade_band` — flagged as a same-block dislocation by S3's
   intra-block-move test, but with no real cross-venue arbitrage opportunity at the block's own
   pre-dislocation moment). This is a real, large number, not the "will include some" the original
   text hedged with.
5. **What a REFUTING result would and would not tell us (§11.5) did not need to be exercised here
   — this design produced CONFIRMING, not REFUTING** — but §11.5's underlying point (that this
   design cannot cleanly separate "wrong model class" from "biased proxy" from "unmodeled real-world
   friction") applies with equal force to *why a CONFIRMING result should not be over-read*: the
   near-vacuous `CoverageRate` and the reference-price sensitivity (arm 2) are exactly the kind of
   signal that could reflect a genuinely wrong model class (MEV-Boost's real continuous-auction
   mechanics vs. the theory's static SPSB/English/FPSB idealization), a biased `V0_hat`/venue-basis
   construction, or both — this design has no way to isolate which, in either verdict direction.
6. **Generalization (§11.6)**: unchanged — one pool, one 181-day window, one mechanical pipeline.

---

## 9. What this can and cannot establish

* It **cannot** touch `attempt1.md`'s Theorem 1 or the `P_agg` closed form as mathematics — proven
  results inside a stated model class, untouched by anything here.
* It **does** establish, for the first time on real Ethereum/MEV-Boost data with the pre-specified
  event rule, `N` proxy, and prize-size construction, that the frozen S10 decision rule returns
  CONFIRMING — a real, reproducible, mechanical fact about this specific pipeline's output on this
  specific real panel.
* It **does** establish, honestly and with real numbers (not merely asserted), that this specific
  CONFIRMING result carries very little of the evidentiary weight a reader might assume "CONFIRMING"
  implies: `CoverageRate=2.6%` and the arm-2 reference-price flip are real findings that qualify,
  not just caveat, the headline.
* It **cannot** test the theory's exact, point-valued `P_agg(N,α)` prediction for the real
  (unknown) `α`, and could not even if `CoverageRate` had come back high, since `v_min` remains
  entirely unmeasurable (unchanged from the original document's §1.1/§15).
* It **cannot**, on this or any verdict from this design, distinguish a wrong model class from a
  biased proxy from unmodeled real-world auction mechanics (§11.5/§8 above).
* It **cannot** generalize beyond one pool, one 181-day window, and this specific mechanical
  pipeline.

---

## 10. Reproduction

```
cd applications/problem14_lvr_bridge
python gap_test.py
```

Requires `results/events_panel.json`, `results/mev_panel.json`, `results/vevent2_results.json`,
and `results/preflight_results_v2.json` to already exist (all committed). The primary statistic,
S9.3 diagnostics, decision, and robustness arms 2/4 (local) and arm 3 (small live fetch, ~9s) run
in well under a minute. Robustness arms 1 and 5 perform real, additional live data collection —
the batch fetch of the 84 cap-dropped + 37 revert-loosened blocks' `V0_hat`/`N_proxy`/
`Paid_proposer`/`gas_frac` (~175s, cached to `results/gap_test_extra_blocks_cache.json`) and a full
live rescan of the real 181-day window at `θ_move=0.3%` (~260s, cached to
`results/gap_test_arm1_move0.3pct_rescan_cache.json`) — a full from-scratch run takes roughly 9
minutes; a re-run with both caches warm (as committed) completes in well under a minute, since
every real quantity fetched is disk-cached and reused rather than re-fetched (Ethereum swap-event
logs for already-finalized blocks are immutable historical data — a repeat fetch of the same real
block range can only reproduce the same answer).
