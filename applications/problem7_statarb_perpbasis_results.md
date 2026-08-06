# Results — the OU break-even data-span theorem on the crypto perp–spot basis

*Branch `applications/problem7-statarb-perpbasis`. Run 2026-08-06, seed `20260807`.*

**Pre-registration:** `applications/problem7_statarb_perpbasis_preregistration.md`, frozen at
commit `198301a` **before** any profitability quantity existed on any held-out subsample.
**Theorem under test:** `notes/problem7_statistical_arbitrage/attempt1.md` (Theorems 1–4,
Corollaries 5–7), adversarially verified 2026-08-06 — not re-derived and not questioned here.
**Scripts:** `research/problem7_statarb/p7_pb_*.py`, engine `applications/problem7_statarb_perpbasis/pb_engine.py`.
**Raw output:** `applications/problem7_statarb_perpbasis/results/pb_*.json`, `pb_*.log`,
tables in `results/pb_report.md`.
**Prior applied test:** `applications/problem7_statarb_test_results.md` (NYMEX calendar spreads),
adversarially verified and **DOWNGRADED**. This document is organised so that the four defect
classes that downgrade found are each answered with a number, §6.

---

> ## THE HEADLINE, STATED FIRST
>
> **There is no verdict, and there cannot be one.** The pre-registration's §9.2 fixes, in
> advance, that a panel of fewer than three instruments can produce neither CONFIRMING nor
> REFUTING; the frozen gates admitted exactly one instrument (DOGEUSDT at Δ = 15 min), so §9.3
> declared the primary test **NOT RUN** and prescribed a single **exploratory** run that "cannot
> produce CONFIRMING, REFUTING or AMBIGUOUS, and no claim about the theorem's applicability may
> be drawn from it." That is executed here and reported in full.
>
> **Had the panel been large enough, the frozen §9.1 arithmetic would have landed on AMBIGUOUS**
> (§4): 1 of 5 CONFIRMING clauses satisfied, 0 of 4 REFUTING clauses satisfied.
>
> **The exploratory numbers are, on their face, uniformly negative**: `ρ̄(T)` is negative at
> 0/8 spans in the primary arm and in every one of the six cost arms — but it is **not**
> distinguishable from the pre-registered primary placebo in *either* direction (Holm 0/8 both
> tails; N2 `p ∈ [0.33, 0.67]`), which is the same "not significantly worse than a martingale"
> position the first test's verification had to discover after the fact. Here it is reported up
> front.
>
> **The economically informative finding is not the sign — it is the timescale.** Moving the
> execution lag by one 15-minute bar changes gross P&L by **×4.6** (lag 0 → lag 1) and by a
> further **×0.36** (lag 1 → lag 2, negative at long spans). The tradeable reversion in this
> basis lives inside one 15-minute bar. Realised gross per completed reversal is **12.2–15.5 bp**
> against a round-trip cost of **18.6 bp** and against Theorem 4's own path-wise floor of
> `2H = 19.8 bp`. Every completed cycle loses 3–6 bp on average, and that is the entire result.
>
> **[Amended by the adversarial verification, §11.]** The "not distinguishable from the placebo in
> either direction" reading above is withdrawn: it rests on the N2 placebo, which §7.3 of this same
> document shows is not matched on the level's scale, and the run's own scale-repaired placebo
> (N2b, 999 completed draws, committed but never reported here) puts the real result significantly
> *below* it at 7 of 8 spans. N2b is invalid too, for a different reason. **The honest statement is
> that this run contains no valid null and supports no significance claim in either direction.**
> Everything else in this headline is reproduced independently to 2e-19 and stands. See §11.2.
>
> **The design's own admission gate does not survive out of sample.** G3a (≥ 8 expected band
> reversals per evaluation window) reads **39.1** on the screening subsample that admitted
> DOGEUSDT and **2.65** on the held-out subsample that was traded — a factor-3 failure of the
> gate, in the region the pre-registration itself declared uninformative ("below ≈ 2 completed
> reversals per window the pipeline returns a *negative* rate on exact-OU data"). The cause is a
> collapse of the basis's own scale, `s` = 14.11 bp → 5.00 bp → 1.70 bp (screening → held-out →
> final year), against a cost that is contractually fixed at 18.60 bp. **`c = c̃/s` went
> 1.32 → 3.72 → 10.9 between the sample the gate was measured on and the sample it was applied
> to.** This is the same class of defect as the first test's instrument mis-specification —
> found here *by* the pre-registered diagnostics rather than by a later verification pass.

---

## 0. What was run

Exactly the design frozen in §6 of the pre-registration, on DOGEUSDT perp–spot log-basis at
Δ = 15 min, held-out last 60 % (117 347 bars, 2023-03-27 → 2026-07-31),
`T ∈ {672, 1344, 2688, 5376, 10752, 17472, 26208, 35040}` bars = 7/14/28/56/112/182/273/365 days,
`τ = 17 280` bars (180 days), anchor step 672 bars (7 days), **97 anchors** — the pre-registered
count, reproduced exactly. Estimator = window mean and sd (ddof = 1). Policy frozen at the anchor,
1-bar execution lag, terminal position force-liquidated. Primary read-out
`ρ̂ = (price_pnl − cost)/τ / s_screen`, carry excluded.

Nulls and controls, all complete: **N2** 999 increment permutations at all six cost arms
(primary significance null), **N3** 999 single-OU draws, **N4a**/**N4b** 200 each, **V4** 250,
plus two clearly-labelled additions **N3h**/**N4ah** (200 each) matched to the *held-out* scale.
Total 3 048 null jobs, all finished; a separate 999-draw **N2b within-block increment-permutation
placebo** (this sentence originally called it a "batch-means null", which is N1's name — corrected,
and its read-out, absent from §0–§10, is in §11.2). Self-check
(`pb_selfcheck.json`) is clean: 97 anchors as pre-registered, every window inside the held-out
sample, an independent naive-loop backtest agreeing to 6.4e-17 on 64 real cells, screening
constants recomputed from the raw CSVs to 2.6e-5 relative, every batching using every anchor.

### Deviations and process notes, disclosed

* **The session that launched the run crashed mid-flight.** The chained pipeline continued as an
  independent OS process and completed every computation. The null run itself also hit a
  transient `MemoryError` at ~800/3048 jobs and resumed from its JSONL checkpoint (`pb_nulls.log`).
  Checkpointing is by `(kind, rep)` and every replication was computed exactly once, so the draw
  counts are correct — but see the reproducibility defect at §7.4.
* **Two pre-registered arms are vacuous** and are reported as such rather than dropped: arm 8's
  FTX-window exclusion (the held-out sample begins 2023-03-27, so no window touches 2022 H2 —
  0 of 97 anchors dropped) and arm 13's G3a-relaxed panel (relaxing 8 → 5 admits nobody new,
  because the other four names fail G2 or G3b, which this arm does not relax).
* **No null was computed for any robustness arm.** Table 8's sign counts therefore carry no
  p-value of any kind. This matters for the two arms that flip sign (§5.2, §5.3).

---

## 1. The realised rate

`ρ̂(T)` in units of the screening stationary sd per bar, primary cost arm (`c̃` = 18.60 bp,
maker + BNB), `T` in days:

| | 7 | 14 | 28 | 56 | 112 | 182 | 273 | 365 |
|---|---|---|---|---|---|---|---|---|
| **traded (primary)** | −0.000123 | −0.000125 | −0.000122 | −0.000108 | −0.000098 | −0.000108 | −0.000128 | −0.000117 |
| modelled stream | −0.000142 | −0.000147 | −0.000143 | −0.000129 | −0.000118 | −0.000124 | −0.000134 | −0.000123 |
| gross price P&L | +0.000117 | +0.000107 | +0.000099 | +0.000106 | +0.000112 | +0.000110 | +0.000099 | +0.000110 |
| cost | +0.000240 | +0.000232 | +0.000222 | +0.000214 | +0.000210 | +0.000218 | +0.000227 | +0.000226 |
| reversals / window | 2.14 | 2.04 | 1.91 | 1.80 | 1.75 | 1.86 | 1.98 | 1.97 |
| frac. anchors with `ρ̂ > 0` | 0.155 | 0.155 | 0.155 | 0.165 | 0.227 | 0.247 | 0.196 | 0.268 |
| frac. windows with 0 reversals | 0.34 | 0.34 | 0.37 | 0.37 | 0.36 | 0.36 | 0.36 | 0.36 |

The curve is flat. There is no visible `1/T` rise; the whole variation across a 52× range of
training span is 2.7e-5, about one fifth of the level.

**The arithmetic of the result, in one table** (per 180-day evaluation window, primary arm):

| | 7 d | 365 d |
|---|---|---|
| gross (bp) | 28.5 | 26.7 |
| cost (bp) | 58.5 | 55.2 |
| units traded | 6.29 | 5.94 |
| completed reversals | 2.14 | 1.97 |
| **gross per completed reversal (bp)** | **13.3** | **13.6** |
| cost per completed reversal (bp) | 18.60 | 18.60 |
| Theorem 4 path-wise floor `2H` (bp), median | 19.81 | 19.81 |

Theorem 4 guarantees `gross ≥ 2H > c̃` on a *completed half-cycle without execution delay*. The
self-check confirms the geometric half of that everywhere: `min 2H/c̃ = 1.0109` over all 776
(anchor, span) cells, so the band is never narrower than break-even — but only by 1 %. Realised
gross per reversal is 12.2–15.5 bp, i.e. **62–78 % of `2H`**. The missing 22–38 % is the 1-bar
execution lag (declared violation #10: "Theorem 4's path-wise guarantee does not survive the
1-bar execution lag — the lag is what makes prediction (i) a test rather than an identity") plus
incomplete cycles: 34–37 % of evaluation windows never complete a single reversal, yet every
window still pays entry and forced terminal liquidation.

**Every cost arm agrees**, and the traded and modelled read-outs agree in sign at 8/8 in all six:

| arm | `c̃` (bp) | `c` | spans `ρ̂ > 0` | `ρ̂`(7 d) | `ρ̂`(365 d) | slope | N2 `p`(slope<0) | N2 `p`(slope>0) |
|---|---|---|---|---|---|---|---|---|
| **T2_primary** | 18.60 | 1.318 | 0/8 | −0.000123 | −0.000117 | −0.00868 | 0.839 | 0.162 |
| T2_×0.5 | 9.30 | 0.659 | 0/8 | −0.000111 | −0.000014 | −0.06708 | 0.641 | 0.360 |
| T2_×2 | 37.20 | 2.636 | 0/8 | −0.000236 | −0.000235 | −0.00271 | 0.937 | 0.064 |
| T2_×4 | 74.40 | 5.271 | 0/8 | −0.000359 | −0.000321 | −0.02916 | 0.971 | **0.030** |
| T1_taker_measured | 41.45 | 2.937 | 0/8 | −0.000277 | −0.000282 | **+0.00673** | 0.954 | **0.047** |
| quoted_today | 32.90 | 2.331 | 0/8 | −0.000192 | −0.000170 | −0.00622 | 0.925 | 0.076 |

Two arms cross a nominal 5 % threshold on the REFUTING slope clause (§4). Both are §10 robustness
arms, which cannot create a verdict, and neither is corrected for the six-arm multiplicity. They
are reported because they exist, not used.

---

## 2. Prediction by prediction

### (i) Self-protection — "the realised rate is strictly positive at every finite training span"

**Reads as: failed on its face; not significant against the pre-registered primary null.**

| | 7 | 14 | 28 | 56 | 112 | 182 | 273 | 365 |
|---|---|---|---|---|---|---|---|---|
| `ρ̄(T)` | −0.000123 | −0.000125 | −0.000122 | −0.000108 | −0.000098 | −0.000108 | −0.000128 | −0.000117 |
| N2 `p`(placebo ≥ real) | 0.332 | 0.419 | 0.477 | 0.522 | 0.557 | 0.619 | 0.662 | 0.671 |
| Holm (positive direction) | 1.000 × 8 | | | | | | | |
| N2 `p`(placebo ≤ real) | 0.669 | 0.582 | 0.524 | 0.479 | 0.444 | 0.382 | 0.339 | 0.330 |
| Holm (negative direction) | 1.000 × 8 | | | | | | | |
| N1 `n_b = 2` 90 % interval | [−0.00058, +0.00034] | … | | | | | | [−0.00063, +0.00040] |

* Spans with `ρ̄ > 0`: **0/8**. Holm rejections: **0/8 in the positive direction and 0/8 in the
  negative direction.** The N2 p-values straddle ½ and cross it between T = 28 d and T = 56 d:
  at short spans the real result is *better* than the median placebo, at long spans *worse*.
* The N1 `n_b = 2` interval (the construction selected in advance by measured coverage, V2)
  excludes positive values at **0/8** spans. It is enormous — half-width 4.6e-4 against a point
  estimate of 1.2e-4 — because the design has far fewer independent windows than anchors (§7.2).
* **Disclosed sensitivity, not in `pb_report.md`:** the *secondary* `n_b = 3` interval excludes
  positive values at **5/8** spans. That is exactly the threshold the REFUTING branch asks for.
  The pre-registration fixed `n_b = 2` as primary on measured coverage (0.840–0.933 vs nominal
  0.90; `n_b = 3` gave 0.813–0.893), so the frozen answer is 0/8 — but the reader should know
  that this clause of the decision rule is one pre-registered choice away from flipping.
* Placebo calibration is sound: leave-one-out size at nominal 5 % is 0.049 at every span.

**Honest reading.** Prediction (i) is not observed. It is also not refuted at any conventional
level, because the primary null cannot tell this result apart from a martingale in either
direction. And there is a pre-registered reason to expect this exact outcome independently of
the theorem: at 1.75–2.14 reversals per evaluation window the design sits *below* the
pre-registration's own ergodic-rate floor, where "the pipeline reports a NEGATIVE realised rate
on data that is EXACTLY an OU obeying the theorem" (§8, V1/V4). See §3.

### (ii) The rate rises toward the oracle as `1/(κT)`

**Reads as: right sign, no power, and the sign is produced by a mechanism that has nothing to
do with the theorem.**

* **P2a.** OLS of `ρ̂` on `(1, 1/T)` gives slope **−0.00868**. Negative is the theorem's
  direction (`R = Π̃*[1 − 𝒜/(κT)]` ⇒ the coefficient on `1/T` is `−Π̃*𝒜/κ < 0`).
* Against the pre-registered N2 placebo distribution of the same slope: placebo quantiles
  (5/50/95 %) = −0.549 / −0.204 / +0.102, **frac(placebo slope < 0) = 0.850**, and
  `p(slope < 0) = 0.839`. The real slope is *less* negative than 84 % of martingale placebos.
  **Not significant, and not close.**
* **P2b.** SSE ranking picks `inv_T` (6.145e-10) over `inv_sqrtT` (6.243e-10), `inv_T2`
  (6.511e-10), `log_T` (6.779e-10). The pre-registration forbids reading this as evidence: on
  true-OU ground truth at this sample size (V4 at 15 min, 250 paths) `inv_sqrtT` wins 134/250
  and the true `inv_T` only 93/250. A 1.6 % SSE margin over four nested-in-shape forms is noise.
* **V4 at 15 min confirms the test would have had power if the data behaved**: on matched OU,
  `frac(slope < 0) = 1.000`, `â/â_pred` q(5/50/95) = 0.393/0.571/0.756, `R/Π̃*` median rising
  0.740 → 0.946 across the grid.

**Why the sign is uninformative here — the confound the design did not anticipate.** In this
configuration a *negative* slope is manufactured by the cost channel on any series whatsoever.
A longer training window gives a larger `ŝ`, hence a wider Bertram band, hence fewer completed
cycles, hence lower cost per bar, hence a higher net rate — with no reversion required. This is
visible directly in three places:

1. the **N2 placebo's own curve** rises monotonically −0.000272 → +0.000075 across the grid
   (Table 1), which is why 85 % of placebos have a negative slope;
2. the **screening replication** (arm 6) rises −0.001438 → −0.000139, an eightfold improvement,
   with reversals per window falling 23.6 → 2.6 over the same range — cost falling by a factor
   of 9, not gross rising;
3. `N3h`, an **exactly-OU** control, has `frac(slope < 0) = 1.000`, and so does the
   *two-component* control `N4ah` at 0.985.

The pre-registration built P2a as "the sharp test on this instrument" because N4a (screening
scale) has `frac(slope < 0) = 0.110`, i.e. the two-timescale alternative predicts the *opposite*
sign. That separation is real at the screening scale and **disappears at the scale actually
traded**: at the held-out scale both the single-OU and the two-component controls give a negative
slope in ≥ 98.5 % of draws. P2a's discriminating power was a property of the screening subsample,
not of the experiment that was run.

### (iii) The break-even span `κT*(δ) = 𝒜(c)/δ`

**Reads as: not evaluable as pre-registered, and the pre-registered numbers describe parameters
the traded data does not have.**

The frozen constants, computed from the screening subsample with no look-ahead (correct as a
pre-registration, and reproduced exactly): `c = 1.3178`, `a* = 1.4194`, `𝒜 = 2.1718`,
`κT* = 21.72`, `T* = 2 658 bars = 27.7 days`, oracle `Π̃* = 0.002380` per bar.

* **P3b is undefined by construction.** The fitted asymptote `P̂ = −0.000113 < 0`, so
  `â/â_pred` is arithmetic without content. This is exactly the case P3 was reformulated for —
  the first test hit it too, and the reformulation is the reason the reformulated P3a exists.
  `P̂/Π̃* = −0.047`.
* **P3a (primary):** the pointwise ratio to the N3 median is −0.070, −0.064, −0.059, −0.050,
  −0.044, −0.048, −0.057, −0.052; spans inside N3's 5–95 % band: **0/8** (all eight below the
  5th percentile).
* **But N3 is not matched on the feature that decides the outcome.** N3 is simulated at the
  *screening* `(κ_eff, μ, σ)` — `s` = 14.11 bp — and trades **24.1–25.2 reversals per window**
  against the real 1.75–2.14. It is a control for a different instrument. The 0/8 is real but it
  is not attributable. §3 uses N3h/N4ah, which are matched, and reaches a *different and stronger*
  conclusion.
* **The pre-registered `T*` does not describe the data that was traded.** Recomputed at the
  parameters of the sample actually evaluated (`s` = 3.83 bp, `κ_eff` = 0.00411/bar,
  `c` = 4.862): `a*` = 2.852, `𝒜` = **7.934**, `T*(δ = 10 %)` = **201 days**, oracle
  `Π̃*` = 5.62e-5 per bar. At the held-out pooled parameters, `T*` = 152 days. So:
  * the frozen grid (max 365 days) was chosen to bracket a 27.7-day break-even and in fact
    reaches only **1.8× the true break-even span** — the design has essentially no room above
    `T*` at the parameters that obtained;
  * the reported `ρ̄/oracle` of **−0.041 … −0.054** is computed against an oracle 42× too large.
    At the evaluated data's own parameters the same ratios are **−6.5 … −8.4**, and at held-out
    pooled parameters **−1.6 … −2.1**. The realised rate is not a small shortfall from oracle;
    it is several times the entire oracle, in the wrong direction. Both numbers are correct
    answers to different questions; only the second describes what happened.

  Arm 10 (`κ_eff` Bartlett bandwidth ∈ {24, 72, 168, 336} h) shows how soft `T*` is even before
  the scale problem: 5.3 / 13.6 / 27.7 / 47.1 days. `𝒜` is stable (2.1718–2.1723) — the whole
  sensitivity is in `κ_eff`, which is not a well-determined quantity on a two-timescale process
  (`κ_h` flatness 120 at 15 min).

### (iv) ≥ 81.9 % of the shortfall comes from `μ̂`, ≤ 18.1 % from `ŝ`

**Reads as: ordering reversed at every span, not significant, and not interpretable in this
regime.**

| | 7 | 14 | 28 | 56 | 112 | 182 | 273 | 365 |
|---|---|---|---|---|---|---|---|---|
| `Δ_μ` | −2.51e-5 | −2.48e-5 | −2.54e-5 | −3.21e-5 | −3.52e-5 | −2.35e-5 | −3.56e-6 | 0 |
| `Δ_s` | +4.30e-5 | +3.92e-5 | +3.64e-5 | +2.42e-5 | +3.58e-6 | −7.92e-6 | +4.68e-7 | 0 |
| `Δ_μ − Δ_s` | −6.81e-5 | −6.40e-5 | −6.18e-5 | −5.63e-5 | −3.88e-5 | −1.56e-5 | −4.03e-6 | 0 |
| N2 `p`(diff > 0) | 0.607 | 0.635 | 0.644 | 0.653 | 0.632 | 0.604 | 0.583 | 1.000 |

* At the pre-registered primary index (T = 5 376 bars = 56 days) `Δ_μ − Δ_s = −5.63e-5 < 0`
  with N2 `p = 0.653`. The predicted ordering `Δ_μ > Δ_s` **fails**, at every span, and the
  failure is not significant.
* `share_s` is +2.40, +2.72, +3.30, −3.04, −0.11, +0.25, −0.15 against a theoretical 0.141 —
  meaningless, and pre-registered as excluded from the decision rule precisely because V4 shows
  it unidentified at this sample size (q(5/50/95) = −1.98 / +0.20 / +1.10 on matched OU).
* **The T = 365 d column is degenerate, not evidence.** The reference is defined as
  `ρ̂` at `T_max`, so at `T = T_max` both variants coincide with `full` and
  `Δ_μ = Δ_s = 0` identically. The tabulated `p = 1.000` in that column is
  `(1 + 999)/1000` on a comparison of 0 with 0. `pb_report.md` correctly prints `—` for
  `share_s` there but prints the 1.000; it should be read as "no cell".
* **Power is 79.6 %** for this ordering on matched OU at 15 min (V4), below the first test's
  99.7 %, as declared.

**Why this is uninterpretable rather than merely negative.** The decomposition attributes a
*shortfall from an oracle*. Here there is no positive rate to fall short of: the sign of `Δ_s` is
set by the cost channel again. A short-window `ŝ` is smaller, so the band is narrower, so the
policy trades more and pays more — hence `Δ_s > 0` at short T (using the short-window `ŝ` hurts)
and `Δ_μ < 0` at every T (using the short-window `μ̂` with a long-window `ŝ` *helps*, because it
keeps the wide band). Corollary 5's decomposition is a statement about estimation error in a
regime where the policy is profitable. It is being evaluated in a regime where the policy is
cost-dominated and its output is the sign of a cost derivative. **Prediction (iv) is untested
here, not falsified.**

---

## 3. Attribution — mandatory in every branch (§9.1)

| control | what it is | median `ρ̂`(7 d) | median `ρ̂`(365 d) | rev/window | frac draws > 0 (min → max over T) | frac slope < 0 | real inside 5–95 % |
|---|---|---|---|---|---|---|---|
| **real** | DOGEUSDT, held out | −0.000123 | −0.000117 | 1.75–2.14 | 0.155 → 0.268 (anchors) | — | — |
| N3 | single OU, **screening** scale | +0.001753 | +0.002256 | 24.1–25.2 | 1.000 → 1.000 | 1.000 | 0/8 (all below q05) |
| N4a | two-component OU, screening scale | +0.006432 | +0.005696 | 81–121 | 1.000 → 1.000 | 0.110 | 0/8 (all below q05) |
| N4b | OU + iid noise, screening scale | −0.040442 | −0.039704 | 555–561 | 0.000 → 0.000 | 0.810 | 0/8 (all **above** q95) |
| **N3h** | single OU, **held-out** scale | −0.0000205 | +0.0000132 | 2.00–2.36 | 0.000 → 0.835 | 1.000 | 0/8 (all below q05) |
| **N4ah** | two-component, held-out scale | −0.0000369 | −0.0000046 | 4.19–6.11 | 0.000 → 0.410 | 0.985 | 0/8 (all below q05) |

**N3 and N4a are not matched controls for this experiment.** Both are built from the screening
subsample's `(κ, μ, σ)` and both trade an order of magnitude more than the real policy (24 and
97 reversals per window against 1.9). The first test's verification named exactly this failure
mode — "the OU control was not matched on the feature that decided the outcome". It recurs here,
and it was anticipated: N3h and N4ah are clearly labelled additions in `p7_pb_nulls.py` built for
this reason. The right attribution comes from them.

**What N3h says, and it is the single most informative number in the run.** On data that is
*exactly* a single OU, at the held-out scale, at the held-out `κ_eff`, run through the identical
pipeline with the identical band, the identical 1-bar lag and the identical 2.0–2.4 reversals per
window:

* the realised rate is **negative at short spans and positive at long ones**, median
  −2.05e-5 at 7 days rising monotonically to +1.32e-5 at 365 days, crossing zero near T = 28 days;
* `frac(draws > 0)` rises 0.00 → 0.11 → 0.41 → 0.71 → 0.79 → 0.82 → 0.84 → 0.83.

So **the pipeline is not globally broken at this scale**: on exact-OU data it reproduces
prediction (ii)'s rise and satisfies prediction (i) at long spans in ~83 % of draws. The
pre-registration's V1/V4 floor ("below ≈ 2 reversals/window the pipeline returns a negative
rate on exact-OU data") is confirmed as a *short-span* phenomenon at this crossing rate, and it
is *outgrown* by T ≈ 28 days.

**The real data does none of this.** It is flat, it is negative at all eight spans, and it lies
**below N3h's 5th percentile at all eight** — by a factor of 4.3 (at T = 7 d) to 16.1 (at
T = 365 d). It also lies below N4ah's 5th percentile at all eight, 2.2× to 3.6× below the q05.
Neither the single-OU specification nor the two-timescale specification accounts for the gap.

**What does account for it: the reversion is finer than the execution granularity.** Holding
everything else fixed and moving only the execution lag:

| lag | gross (per bar, /`s`) | cost | net | gross/cost |
|---|---|---|---|---|
| 0 | +0.000536 … +0.000567 | 0.000210–0.000240 | **+0.000296 … +0.000340** | 2.23–2.59 |
| **1 (frozen)** | +0.000099 … +0.000117 | identical | −0.000098 … −0.000128 | 0.44–0.53 |
| 2 | +0.000085 → **−0.000081** | identical | −0.000155 … −0.000307 | 0.35 → **−0.36** |

The cost is *bit-identical* across the three (the same signals, the same trades, only shifted),
so this is purely a statement about the price path. **80 % of the gross that a zero-lag backtest
books is gone one 15-minute bar later, and what remains is gone, and reverses, by two.** The
measured loading confirms it: on the held-out sample `β_nolag = −0.0818` (t = −10.07) against
`β_lag1 = −0.00933` (t = −8.34), a ratio of **8.8**, near the top of the range V5 calibrated on
synthetic OU-plus-noise (3.4–10.6, corresponding to noise levels at which a zero-lag backtest
reports 1.27–3.2× the oracle out of pure measurement noise).

N4b — OU + iid noise, the "it is all bounce" extreme — is rejected by the data as the
pre-registration already flagged: it trades 555 times per window and returns −0.040, three orders
of magnitude worse than the real −0.00012, and the real result sits **above** its 95th percentile
at 8/8. The fast structure is not pure bid–ask bounce; it is genuine, it is just too fast.

---

## 4. The decision rule, evaluated mechanically

`pb_primary.json → decision_rule_mechanical`, primary arm, reproduced clause by clause. **This
is an arithmetic exercise that cannot produce a verdict** (§9.2: a panel of fewer than three
instruments produces neither), and it is reported for completeness only.

**CONFIRMING** requires *all* of:

| clause | required | observed | met |
|---|---|---|---|
| P1 rejects (N2, Holm) at ≥ 6 of 8 spans pooled | ≥ 6 | **0** | ✗ |
| …and in a strict majority of panel instruments individually | ≥ 2 of 3+ | 1 instrument exists | ✗ (impossible) |
| P2a pooled slope < 0 with N2 `p < 0.05` | `p < 0.05` | slope −0.00868, `p = 0.839` | ✗ |
| P4 pooled `Δ_μ − Δ_s > 0` with N2 `p < 0.05` | `> 0`, `p < 0.05` | −5.63e-5, `p = 0.653` | ✗ |
| traded and modelled read-outs agree in sign at ≥ 6 of 8 | ≥ 6 | **8/8** | ✓ |

**REFUTING** requires *all* of (or the standalone slope clause):

| clause | required | observed | met |
|---|---|---|---|
| `ρ̄ ≤ 0` with N1 90 % interval excluding positive at ≥ 5 of 8 | ≥ 5 | **0** (`n_b = 2`, the frozen primary) | ✗ |
| …same in a strict majority of instruments | ≥ 2 of 3+ | 1 instrument exists | ✗ (impossible) |
| pooled N2 `p`(placebo ≤ real) `< 0.05` at ≥ 5 of 8 | ≥ 5 | **0** (min `p` = 0.330) | ✗ |
| **or** P2a slope > 0 with N2 `p < 0.05` | | slope −0.00868, `p`(>0) = 0.162 | ✗ |

**1 of 5 CONFIRMING clauses, 0 of 4 REFUTING clauses ⇒ the arithmetic lands on AMBIGUOUS.**
Under §9.2 even that label is unavailable: the outcome is **NO VERDICT**, and the reported result
of the whole exercise remains the pre-registration's own screening finding (§9.3, and §8 below).

Two near-misses, disclosed and not used: the `n_b = 3` N1 interval would satisfy the first
REFUTING clause at 5/8 (§2(i)), and the T1-taker cost arm's positive slope has
N2 `p(slope > 0) = 0.047` (§1). Neither is the pre-registered primary; both are §10 arms; and the
N2 clause of the REFUTING branch — the one the first test never established, and the reason the
rule was written symmetrically — fires at 0/8 in every arm.

---

## 5. Robustness arms (§10) — reported always, cannot upgrade anything

| arm | spans `ρ̂ > 0` | `ρ̂`(first) | `ρ̂`(last) | slope | rev/window |
|---|---|---|---|---|---|
| primary reference | 0/8 | −0.000123 | −0.000117 | −0.0087 | 1.93 |
| **1_freq_1h** | **6/8** | +0.000116 | +0.000211 | +0.0145 | 1.32 |
| 1_freq_5m | 0/8 | −0.000342 | −0.000298 | −0.0806 | 4.66 |
| 2_tau_half | 0/8 | −0.000145 | −0.000131 | −0.0154 | 0.76 |
| 2_tau_double | 0/8 | −0.000113 | −0.000075 | −0.0315 | 4.38 |
| 3_mle_estimator | 0/8 | −0.000123 | −0.000117 | −0.0088 | 1.93 |
| **4_lag0** | **8/8** | +0.000296 | +0.000340 | −0.0299 | 1.93 |
| 4_lag2 | 0/8 | −0.000155 | −0.000307 | +0.0654 | 1.93 |
| 6_screening_replication | 0/8 | −0.001438 | −0.000139 | −0.8503 | 13.33 |
| 7_step_half | 0/8 | −0.000123 | −0.000116 | −0.0096 | 1.91 |
| 7_step_double | 0/8 | −0.000125 | −0.000114 | −0.0106 | 1.94 |
| 8_era_early | 0/8 | −0.000199 | −0.000202 | −0.0160 | 3.15 |
| 8_era_late | 0/8 | −0.000049 | −0.000033 | −0.0015 | 0.74 |
| 8_ftx_excluded | — | vacuous (0 of 97 anchors touch 2022 H2) | | | |
| 9_modelled_stream | 0/8 | −0.000142 | −0.000123 | −0.0144 | — |
| 11_fit_T ≥ 5376 | — | slope **+0.0880**, intercept −0.000119 | | | |
| **12_with_carry, borrow 0** | **7/8** | +0.000084 | +0.000011 | +0.0660 | — |
| 12_with_carry, borrow 2 bp/day | 0/8 | −0.000485 | −0.000602 | +0.1071 | — |
| 13_G3a_relaxed panel | — | vacuous (admits nobody new) | | | |

**Twelve of the fifteen arms that produce a sign count are negative at all eight spans** —
including both estimators, both anchor steps, both evaluation horizons, both eras, the
modelled-stream read-out and the screening-sample replication. Three are positive, and each has a
specific, pre-registered explanation. (Arm 11 produces a slope, not a sign count; arms 8_ftx and
13 are vacuous.)

### 5.1 `12_with_carry` (7/8 positive) — pre-registered as excluded, and the reason is confirmed

Funding is the second income stream §4 of the pre-registration named and V6 demonstrated. On the
held-out sample funding averages **+0.729 bp per 8 h**, is positive 80.1 % of the time, and
correlates **+0.740** with the basis level, so a policy that is short-basis when the basis is
rich collects on both sides. Carry alone is +0.000055 … +0.000222 per bar (0.27–1.10 %/yr as
realised by this policy, which is in the market ~74 % of the time), and it flips the read-out to
positive at 7 of 8 spans. Adding a conservative spot borrow of 2 bp/day flips it back to
negative at 8/8. **This is exactly why carry is excluded from the theorem read-out**: a stream
uncorrelated with the estimation-error law would otherwise decide the sign. The co-primary
economic read-out is reported here and used nowhere else.

### 5.2 `4_lag0` (8/8 positive) — the pre-quantified artifact, confirmed with its mechanism

This is not a puzzle; it is V5's finding reproduced on real data. Cost is **bit-identical** to
the primary (same signals, same trades); gross rises **×4.6**, from 0.000117 to 0.000536.
Trading at the signal bar's own close books the bid–ask bounce and the last-trade non-synchrony
between the perp and spot books as if it were reversion. The pre-registration measured the
susceptibility in advance (`β_nolag/β_lag1` = 3.4–10.6 across the panel; 8.8 on DOGEUSDT's
held-out sample) and calibrated it on synthetic OU-plus-noise, where a zero-lag backtest reports
27–50 % above the oracle at noise 0.3 and **3.0–3.2× the oracle** at noise 0.6. The observed 4.6×
is at the upper end of that calibration. **`4_lag0` is a measurement of microstructure noise, not
of the theorem**, and `4_lag2` closes the argument from the other side: pushing the lag one bar
further makes gross *negative* at the three longest spans.

### 5.3 `1_freq_1h` (6/8 positive) — a design arm the pre-registration rejected, on a statistic with no median

This one needed investigating rather than noting, and it does not survive.

1. **It is the arm the pre-registration threw out.** Gate V-F ran the identical pipeline on the
   N4a two-component control fitted to each instrument's own screening ACF — a series on which
   the theorem is *exactly true* — and found `R/Π̃*` **negative** at Δ = 1 h for four of five
   panel members (DOGEUSDT −0.28 … +0.02) while being solidly positive at 15 min and 5 min.
   Δ = 1 h was **REJECTED as a design** before any held-out number existed. A positive real
   number in an arm whose own ground-truth control returns a negative number is not evidence of
   anything; it is evidence the arm does not measure the quantity.
2. **The median evaluation window does nothing.** The per-anchor median rate is **exactly 0.0 at
   every one of the eight spans**, and only 38–49 % of anchors are non-zero-and-positive. The
   1-hour policy is idle in most windows.
3. **The mean is carried by a handful of anchors.** At T = 7 d the mean is +0.000116 while the
   largest single anchor contributes +0.00275 and the second +0.00264; dropping the top three of
   97 anchors takes the mean to **+0.000039**, a third of its value. At T = 365 d the
   concentration is milder (+0.000211 → +0.000197 excluding the top anchor).
4. **It is even deeper inside the uninformative regime.** Reversals per window are **1.19–1.43**
   at 1 h against 1.75–2.14 at 15 min, i.e. further below the pre-registered floor of ≈ 2, and
   frac-in-market drops to 0.51–0.64.
5. **No null was run for it.** There is no p-value, no interval, and no control at 1 h in this
   run at all. The 6/8 is a raw sign count on 97 overlapping windows of which roughly 4 are
   independent (§7.2).

The one genuinely interesting fact inside the arm: gross/cost at 1 h is 0.91–1.31, hovering at
break-even, against 0.44–0.53 at 15 min. Coarser sampling filters out the transient breaches that
15-minute sampling acts on, so the entries that remain are better. That is consistent with §3's
timescale story and with nothing else — it says the *signal* is contaminated at 15 min, not that
the strategy works at 1 h. Sampling at 5 min, where the same logic predicts more contamination,
is the most negative arm in the table (−0.000342, 4.66 reversals per window). **The three
frequencies line up monotonically with contamination, not with profitability.**

### 5.4 `11_fit_T ≥ 5376` — the slope sign is not robust to dropping three points

Restricting the curve fit to the five longest spans flips the slope from −0.0087 to **+0.0880**
(the REFUTING direction), on the same 97 anchors. With eight points, a flat curve and a
2.7e-5 total range, the fitted slope is not a determined quantity. This is disclosed here because
`pb_report.md`'s Table 8 does not carry arm 11.

### 5.5 The four names that failed a 15-minute gate (**not pre-registered**, information only)

Run because the diagnostics raise a question no DOGEUSDT-only statistic can answer. Labelled
non-pre-registered in `pb_robustness.json` and used for nothing:

| symbol | gate failed | spans `ρ̂ > 0` | rev/window | `s` screen → held out (bp) |
|---|---|---|---|---|
| BNBUSDT | G2 | 0/8 | 1.8–4.1 | 11.45 → 6.61 |
| FILUSDT | G2 | 6/8 | 8.0–41.0 | 12.82 → 19.79 |
| THETAUSDT | G3b | 0/8 | 919–973 | 22.73 → 13.23 |
| KNCUSDT | G2 | 0/8 | 121–311 | 18.42 → 16.36 |

FILUSDT is the only name in the whole exercise whose basis scale *rose* out of sample
(×1.54, and ×2.67 in the final year), and it is the only name with a positive majority of spans
and a healthy crossing rate. THETA and KNC, whose bands collapse and which trade hundreds of
times per window, lose 0.6–4.6 % of a stationary sd per bar. **The variable that orders these
five outcomes is the ratio of the held-out scale to the cost, and nothing else.** That is a
finding about the instrument class, not about the theorem, and it is not pre-registered.

---

## 6. Adversarial verification — the four defect classes from the first test

The first applied test was downgraded on four findings. Each is checked here directly.

### 6.1 "The traded series is not the modelled series" — attenuated, measured, and favourable

A perpetual has no expiry, so no increment is deleted anywhere. `corr(u, Δx) = 0.9991` on the
held-out sample (G4 threshold 0.97). But the two are still not the same series and the difference
is real:

| | screening | held out |
|---|---|---|
| ADF `p`, modelled level (constant) | 4.7e-11 | 5.6e-5 ✓ |
| ADF `p`, cumulated **traded** level (constant) | 1.6e-4 ✓ | **0.890** ✗ |
| ADF `p`, cumulated traded level (const + trend) | 0.014 | **0.368** ✗ |
| total change, modelled (in `s`) | −3.25 | −0.12 |
| total change, traded (in `s`) | −65.5 | −2.94 |
| cumulative wedge (in `s`) | −62.3 | −2.82 |

**The cumulated traded stream does not reject a unit root on the held-out sample** — the same
symptom the first test was downgraded for, at a hundredth of the magnitude. It arises from the
log-vs-simple convexity of the two legs (the differing realised variance of perp and spot), not
from a deleted increment, and it is a slow drift of −2.8 `s` over 117 347 bars, RMS 0.0060 `s`
per bar.

**It cannot explain the negative result, and it points the other way.** The traded read-out
*outperforms* the modelled one at all eight spans (gross +0.000099…+0.000117 vs
+0.000078…+0.000103; the wedge contributes +6.2e-6 to +2.2e-5 per bar, i.e. 6–22 % of gross),
the two agree in sign at 8/8 in every cost arm, and arm 9 (modelled stream) is *more* negative
than the primary at every span. The pre-registered AMBIGUOUS trigger for a traded/modelled sign
disagreement does not fire.

### 6.2 "A pooled statistic silently discarded a third of one instrument's anchors" — checked, absent

* Batching uses `np.array_split`: `n_b = 2 → [49, 48]`, `n_b = 3 → [33, 32, 32]`,
  `n_b = 4 → [25, 24, 24, 24]`, `n_b = 5 → [20, 20, 19, 19, 19]`, total 97 in every case, every
  anchor used, and the N1 centre reproduces `ρ̄` to 8.4e-7 relative.
* There is one instrument, so "pooled" is not an aggregate and cannot hide a per-instrument
  truncation.
* Every anchor window lies inside the held-out sample (`C2`: first anchor 35 040, last evaluated
  bar 116 832 ≤ 117 347).
* Leg alignment dropped 70 perp bars out of 195 578 across the whole sample; **all 70 fall before
  the held-out sample begins**, so zero held-out bars are dropped and no anchor window contains a
  gap (`C8`: held-out contiguity 1.0, 0 gaps).

**What the design does exclude, disclosed by D11:** `T_max` = 35 040 bars = 365 days, so the
first calendar year of the held-out sample is consumed as training for the first anchor and is
**never evaluated**. 69.7 % of held-out bars are evaluated; the evaluated span is
2024-03-26 → 2026-07-26, the **last 2.33 years** — and it is the lowest-basis-volatility era in
the entire sample (`s` = 3.83 bp evaluated vs 6.52 bp in the never-evaluated head vs 14.11 bp in
the screening sample). This is a property of the frozen design, not a bug, but it is the reason
the traded `c` is 4.86 and not the frozen 1.32, and `pb_report.md` does not surface it.

### 6.3 "Reported only one tail of the primary null" — fixed, and it is the load-bearing number

Both tails are computed and both are in Table 3. `p`(placebo ≤ real) has a minimum of 0.330 over
the eight spans and 0/8 Holm rejections. The first test's verification had to compute this after
the fact to discover the result was "not significantly worse than the placebo either". Here it is
pre-registered as a *required* clause of the REFUTING branch, and it is why REFUTING does not
fire. That design change worked exactly as intended.

### 6.4 "The Lemma 2 `ρ̂ ≥ 1` divergence" — checked directly, absent

The first test found the AR(1) fit diverging. Here (`D7`, 776 cells): the specification-test
ratio `ŝ_MLE/ŝ_sample` has overall median **0.99995**, per-span medians 0.99957–0.99999 with
5–95 % ranges inside [0.996, 1.004], and **`frac(ρ̂ ≥ 1) = 0.000` at every span**. The estimator
is well behaved everywhere, and arm 3 confirms it: switching the whole policy to the exact
Gaussian AR(1) MLE changes `ρ̄` in the fifth significant figure (−0.00012343 vs −0.00012307).
**This pathology does not exist in this data.**

---

## 7. What the verification found that was *not* on the first test's list

### 7.1 Table 7's 1081× ratio is a fat-tail artifact, not an unstable OU fit

`heldout_year2` reports observed/OU-implied crossings of **1081.6**, which looks like a
near-zero-denominator artifact from a near-unit-root fit. **It is not.** Checked directly:

| | year 0 | year 1 | year 2 |
|---|---|---|---|
| `s` (bp) | 6.52 | 5.10 | **1.92** |
| `c` | 2.85 | 3.65 | **9.71** |
| `a*` | 2.05 | 2.36 | **5.06** |
| AR(1) `ρ̂` on the level | 0.9241 | 0.9268 | **0.6331** |
| implied half-life (days) | 0.09 | 0.10 | **0.02** |
| `κ_eff` (per bar) | 0.003712 | 0.003872 | **0.009947** |
| `exp(a*²/2)` | 8.21 | 16.2 | **3.64e+05** |
| OU-implied reversals per `τ` | 4.98 | 3.05 | **0.000912** |
| `dx` kurtosis | 265 | 120 | **2065** |
| max `|x − μ|/s` | 18.7 | 12.1 | **56.2** |

Year 2 is the **least** persistent of the three (AR(1) 0.633 against 0.924/0.927) and has the
**highest** `κ_eff`. There is no divergence and no near-unit-root. The denominator is small
because the band sits at **5.06 stationary sd**: `κτ/(√(2π)·e^{a*²/2}D(a*))` with
`e^{a*²/2} = 3.6e5` gives 9.1e-4 expected crossings per 180-day window — a Gaussian OU with these
parameters essentially never reaches its own Bertram band. The **two** crossings that were
observed came from the real series' tails, which reach **56 sd** with increment kurtosis 2 065.

This is declared violation #5 (fat tails, "not corrected") surfacing exactly where the design is
most fragile, and it says something the pre-registration did not: at large `c` the crossing-ratio
gate G3b compares a fat-tailed process's tail excursions to a Gaussian's, and the comparison
degenerates. G3b passes on the held-out sample as a whole (ratio 0.949) only because the pooled
`s` is larger. **The gate is not scale-free and should not be applied at `c > ~3`.**

### 7.2 The design has ~4.7 independent evaluation windows, not 6.8

§6 of the pre-registration states the binding constraint honestly as "117 347 held-out bars / τ =
**6.8** independent evaluation windows". The number that matters is the span actually *evaluated*
(§6.2): 81 792 bars = 852 days, i.e. **4.73** independent windows, of which 4 are disjoint. The
97 anchors are 97 views of ~4.7 pieces of information. This is why the `n_b = 2` N1 interval has
a half-width four times the point estimate, and it is the honest ceiling on everything above.

### 7.3 The N2 increment-permutation placebo is not matched on the level's scale

This is the most important methodological finding in the run, and it is the same defect class as
§6.1 relocated into the *primary significance null*.

N2 rebuilds the series as `x_0 + cumsum(permute(Δx))` with the same permutation applied to `u`.
§7 of the pre-registration claims, correctly, that "the marginal increment law and the `u`–`Δx`
relationship survive and only the temporal ordering — the signal — is destroyed." What it does
not say, and what matters for a **level-band policy**, is that permuting the increments of a
stationary series produces a *random walk*, whose level has nothing like the original scale.
Measured (30 fresh draws, primary arm):

| | real held-out | N2 placebo |
|---|---|---|
| sd of the level (bp) | 5.00 | **148.4** |
| median `ŝ` over training windows, T = 7 d (bp) | 1.50 | **17.9** |
| median `ŝ`, T = 365 d (bp) | 6.20 | **178.5** |
| reversals per window, T = 7 d → 365 d | 2.14 → 1.97 | 3.68 → **0.80** |

The placebo's Bertram band is 12–29× wider than the real one, and its trading intensity *falls*
by a factor of 4.6 across the training grid while the real policy's is flat. Consequently the
placebo's rate curve is a pure cost-decay curve (−0.000272 → +0.000075), which is (a) why 85 % of
placebos have a "theorem-shaped" negative slope, destroying P2a's power, and (b) why the P1
p-values sweep smoothly from 0.33 to 0.67 as the two curves cross — the comparison is between two
different trading intensities, not between signal and no-signal.

Gate V3 validated the placebo's *size* on a random-walk DGP (0.00–0.08 at nominal 5 %) and it
passes here too (leave-one-out size 0.049). But size on a random-walk DGP is a test of the
placebo against itself; it says nothing about whether the placebo is an appropriate comparison
for a *stationary* series traded with a scale-dependent policy. **A permutation null that
preserves the increment law does not preserve the level, and a policy calibrated on the level is
therefore not held fixed under it.** For a future test, the natural repair is a stationary
bootstrap or a phase-randomisation that preserves the marginal *and* the level's variance, or a
sign-flip null applied to the position rather than the price.

### 7.4 The null draws are not reproducible from the recorded seed

`p7_pb_nulls._job` seeds each replication with
`np.random.default_rng([SEED, abs(hash(kind)) % 99991, rep])`. Python's string `hash` is salted
per interpreter unless `PYTHONHASHSEED` is set, and it is not set here: three fresh interpreters
return 34807, 7482 and 30045 for `abs(hash("N2")) % 99991`. Under Windows `spawn` every worker
process gets its own salt, and the run was resumed after a crash, so **the committed draws come
from several different seed streams and cannot be regenerated from `seed = 20260807`.**

* **Validity is unaffected.** Every `(kind, rep)` job ran exactly once, the streams are distinct,
  and a seed collision is vanishingly unlikely, so the draws are still i.i.d. samples from the
  intended null.
* **Two claims are wrong and should be corrected.** The docstring's "the computation is
  deterministic in `(kind, rep)`, so a retry is bit-identical to the first attempt" holds only
  within one process. And the pre-registration's §11 reproducibility claim ("Seeds fixed …
  the exploratory real run will use 20260807") does not hold for the null distributions.
* **Fix:** replace `abs(hash(kind))` with a fixed integer per kind, or seed with
  `np.random.SeedSequence(entropy=SEED, spawn_key=(KIND_ID[kind], rep))`. Until then the null
  JSONs are the artifact of record and must not be regenerated.

### 7.5 `rho_bar_with_carry` in `pb_primary.json` is mislabelled

`p7_pb_main.py` computes `rho_bar_with_carry` from a `run_case` invoked **without**
`with_funding=True`, so `carry_pnl` is identically zero and the field equals `rho_bar` exactly at
every span and every cost arm. The same applies to `D8_episodes.carry_over_s` in
`pb_diagnostics.json`, which is a row of zeros labelled "carry".

Impact is nil for the tables in `pb_report.md` (neither field is printed) and nil for every
theorem test (carry is excluded by construction). The correct carry numbers exist in two places
and are the ones used in §5.1: `pb_robustness.json → arms.12_with_carry` and
`pb_diagnostics.json → D9_carry`, both of which do pass `with_funding=True`. The fields should be
deleted or fixed rather than left to be read as a co-primary economic read-out.

### 7.6 The traded instrument is not the instrument the gates admitted

The frozen gates were measured on the screening 40 %. Re-read on the sample that was actually
traded:

| gate | threshold | screening (frozen, admitted) | held out, pooled | held out, final year † |
|---|---|---|---|---|
| G1 ADF, modelled level | `p < 0.01` | 4.7e-11 ✓ | 5.6e-5 ✓ | — |
| G1 ADF, cumulated traded level | — (not gated) | 1.6e-4 | **0.890** ✗ | — |
| G2 `β_lag1` (HAC `t ≤ −2.5`) | `t ≤ −2.5` | −0.0920 (`t` = −4.09) ✓ | −0.00933 (`t` = −8.34) ✓ | −0.0214 (`t` = **−1.37**) ✗ |
| G3a reversals per `τ` | ≥ 8 | **39.10** ✓ | **2.65** ✗ | 0.99 ✗ |
| G3b observed/OU-implied | ∈ [0.25, 4] | 1.446 ✓ | 0.949 ✓ | **1081.6** ✗ |
| G4 `corr(u, Δx)` | ≥ 0.97 | 0.9950 ✓ | 0.9991 ✓ | — |
| `s` (bp) | — | 14.11 | 5.00 | 1.92 / 1.70 † |
| `c = c̃/s` | — | **1.318** | **3.716** | **9.71 / 10.9** † |

† Two slightly different trailing windows, both from the committed diagnostics and both reported
rather than blended: G3a, G3b and `s` = 1.92 bp come from `D2_crossing_gate.heldout_year2` (the
third 365-day block of the held-out sample, bars 70 080–105 120); G2 and `s` = 1.70 bp come from
the trailing-365-day window used by `D3_G2.heldout_last_year_modelled` and
`D1_summary.s_heldout_last_year_bp`. Neither window changes any conclusion; the point is that
both read the same way.

G2 still passes on `t` out of sample but its **effect size collapses by a factor of 9.9**
(−0.0920 → −0.00933) and it fails outright in the final year. G3a — the gate that produced the
pre-registration's NO-GO and that admitted DOGEUSDT — **fails by a factor of 3 out of sample**.
The scale collapse is visible block by block in D1 (91-day blocks: 29.2 bp in the first, early
2021, falling to 1.46 bp in the last, spring 2026 — monotone apart from a 2023–24 bounce back to
~6 bp) and is not specific to DOGEUSDT: BNB ×0.58,
THETA ×0.58, KNC ×0.89, DOGE ×0.35 — only FIL rose (×1.54).

**This is the first test's defect in its new form.** There it was "the traded series is not the
modelled series". Here the traded series *is* the modelled series (§6.1), but **the traded regime
is not the screened regime**: a gate calibrated at `c = 1.32` was used to admit an instrument
that was then traded at `c = 3.72–10.9`. A stationarity/tradeability screen on a subsample is
only as transferable as the ratio it depends on, and `c = c̃/s` is not stable in this instrument
class. The difference from the first test is that here the pre-registered diagnostics
(`p7_pb_diagnostics.py` D1/D2/D10, written before the run) surface it directly.

---

## 8. What this establishes and what it does not

**It cannot confirm or refute the theorem.** That was fixed in advance (§12) and nothing here
changes it: the theorem is proven mathematics with a matching minimax lower bound.

**It cannot produce a verdict on the theorem's applicability either**, by the pre-registration's
own §9.2, and this document does not draw one. The frozen §9.1 arithmetic, evaluated mechanically,
would have read AMBIGUOUS.

**What it does establish:**

1. **The pre-registration's headline NO-GO stands and is strengthened out of sample.** The crypto
   perp–spot basis is not a viable instrument for testing OP1: 1 of 57 symbols clears the
   band-crossing gate at retail taker fees, 1 of 5 clears the tradeable-reversion gate at the
   frequency where the design is valid, and the one that did clear it **stops clearing it on the
   sample it is traded on** (G3a 39.1 → 2.65). §7.6.
2. **A quantitative statement about the instrument, not the theorem.** Realised gross per
   completed reversal is 12.2–15.5 bp against a 18.60 bp round trip at the cheapest executable
   tier and against Theorem 4's own `2H` = 19.8 bp floor. The margin `2H/c̃` is 1.01–1.51 with a
   minimum of 1.0109 across all 776 cells: **the Bertram band on this basis is at most 1 % wider
   than break-even at its tightest**, so any execution friction at all is fatal. That is a
   property of `c ≈ 1.3–4.9`, and it is the binding constraint the pre-registration identified.
3. **The reversion's timescale, measured.** Gross falls ×4.6 from lag 0 to lag 1 and a further
   ×0.36 to lag 2 with cost held bit-identical. Eighty per cent of what a zero-lag backtest books
   is gone in 15 minutes. **Any perp-basis backtest that trades at the signal bar's own close is
   measuring bid–ask bounce**, and the effect on real data (×4.6) is at the top of the range V5
   predicted from synthetic ground truth (×1.27–×3.2) — an independent confirmation of a
   transferable methodological result.
4. **The ergodic-rate floor is confirmed on a matched control, and it is a short-span
   phenomenon.** At the held-out scale and 2.0–2.4 reversals per window, an exactly-OU control
   (N3h) returns a negative rate at short spans, crosses zero near T = 28 days and is positive in
   83 % of draws by T = 365 days. The floor is real; it is not a permanent disqualification; and
   the real data lies below that control's 5th percentile at all eight spans, so the real result
   is **not** explained by the floor alone.
5. **Neither the single-OU nor the two-timescale specification accounts for the gap.** The real
   curve is below N3h's and N4ah's 5–95 % bands at 8/8. The two-component control was the
   pre-registration's named suspect; it is not sufficient. What remains is the interaction of
   fat tails (increment kurtosis 120–2 065, level excursions to 12–56 sd) with a 1-bar execution
   lag at a band sitting 1.9–7.5 evaluation-window sd from the mean.
6. **Two null-construction results for repo methodology.** (a) The percentile circular block
   bootstrap's structural anti-conservatism for a level statistic on one overlapping-window path
   is now confirmed a third time (V2 coverage 0.573–0.720 against nominal 0.90; the first test
   found 0.64–0.79) and should be treated as settled. (b) **New:** an increment-permutation
   placebo is *not* a matched null for a level-band policy on a stationary series, because it
   produces a random walk with 30× the level scale and therefore a 12–29× wider plug-in band
   (§7.3). This is the single change most likely to give a future test real power.

**What it does not establish:** anything about prediction (iv), which is untested in a
cost-dominated regime (§2(iv)); anything from the 1-hour arm, which is a rejected design with a
median of exactly zero (§5.3); and anything from the positive-carry read-out, which is excluded
by construction and demonstrated to be capable of deciding the sign on its own (§5.1).

**Where this points next.** Unchanged from §12 of the pre-registration, and now with an
out-of-sample number behind it: the binding constraint is `c = c̃/s`, the basis is a few basis
points, and 15 of the 18.6 bp round trip is the **spot** leg. The **cross-venue perpetual–
perpetual basis** keeps every good property (no expiry, no roll, no hedge ratio, continuously
quoted), pays futures fees on both legs (≈ 8 bp round trip at maker) and differences two
independent perp premia, so `s` is larger and `c` is several times smaller. To that,
this run adds three requirements the next test must carry: sample at a spacing that resolves the
component being traded and **prove it with the lag-0/lag-1/lag-2 gross ladder before trusting any
sign**; re-verify every admission gate on the held-out subsample and abort if `c` has moved
materially; and replace the increment-permutation placebo with a null that preserves the level's
scale.

---

## 9. Honest limitations

* **One instrument, ~4.7 independent evaluation windows.** Everything above is a description of
  one symbol over 2024-03 → 2026-07. No claim generalises.
* **T2 assumes maker fills at the band.** Non-fill and adverse selection are not modelled. The
  T1 taker arm is reported for every statistic and is uniformly more negative.
* **The evaluated span is the calmest era in the sample** and was selected by the frozen design's
  arithmetic (`T_max` = 365 days consumes the first held-out year), not by choice. A design with a
  shorter `T_max` would have evaluated a higher-`s` regime; that is a real degree of freedom this
  design did not have and did not exercise.
* **No null exists for any robustness arm**, including both sign-flipping arms.
* **`κ_eff` is not a determined quantity here** (`T*` = 5.3–47.1 days across the four
  pre-registered Bartlett bandwidths), so every statement involving `κ` carries that spread.
* **Multiplicity across cost arms is not corrected.** Two arms cross a nominal 5 % on one clause
  out of six arms × eight spans.
* **§7.4 (seeds) and §7.5 (mislabelled carry fields) are defects in the artifacts**, disclosed
  rather than silently repaired; the null JSONs are the record and were not regenerated.

---

## 10. Artifacts

| file | contents |
|---|---|
| `results/pb_report.md` | the nine generated tables |
| `results/pb_primary.json` | every pre-registered statistic, all six cost arms, all controls, the mechanical decision rule |
| `results/pb_diagnostics.json` | D1–D11: scale by quarter, the crossing gate period by period, G2 period by period, unit-root of traded vs modelled, policy behaviour, band geometry, the Lemma 2 spec test, episodes, carry, the panel-wide scale collapse, design coverage |
| `results/pb_robustness.json` | the thirteen §10 arms plus the four non-pre-registered gate-failing names |
| `results/pb_selfcheck.json` | C1–C8 pre-flight checks |
| `results/pb_null_{N2,N3,N4a,N4b,V4,N3h,N4ah}.json` (+ `.jsonl` checkpoints) | 3 048 null replications |
| `results/pb_null_N2b.json` | the 999-draw **within-block increment-permutation** placebo (§11.2 — §0 and this row originally called it a "batch-means null", which is N1's name and is wrong) |
| `results/pb_adversarial_verification.json` | §11: the independent rebuild, the N2b read-out, the arithmetic audits, the near-miss scan |
| `results/pb_*.log` | run logs, including the `MemoryError` and its checkpointed resume |

Scripts: `research/problem7_statarb/p7_pb_{lib,main,nulls,null_n2b,diagnostics,robustness,report,selfcheck}.py`,
driver `p7_pb_runall.sh`; engine `applications/problem7_statarb_perpbasis/pb_engine.py`
(oracle side imported unchanged from `applications/problem7_statarb/engine.py`, frozen in the
first test). Verification: `research/problem7_statarb/p7_pb_adversarial_verify.py`.

---

*Written after the run, against the frozen pre-registration. The decision rules of §9.1–9.3 were
applied as written and were not reinterpreted after seeing the data; every place where a
different pre-registered choice would have changed a clause is disclosed in place (§2(i), §4,
§5.4).*

---

## 11. Adversarial verification, 2026-08-06 → **DOWNGRADED (narrowly)**

*Independent pass, run after §0–§10 were committed at `a678ee1`. Reproduction script
`research/problem7_statarb/p7_pb_adversarial_verify.py`, output
`results/pb_adversarial_verification.json`. The reproduction half imports **nothing** from
`pb_engine.py` or `p7_pb_lib.py`: it re-reads the raw klines, rebuilds `x = ln F − ln S` and the
exact traded stream `u` from the pre-registration's own formulas, re-types the design constants
from the pre-registration **text**, obtains `a*(c)` by `brentq` on
`c = 2a − 2√2·Dawson(a/√2)` (the committed engine uses a 400 001-point interpolation grid), and
runs a plain-Python-loop backtest.*

**Verdict: the document's conclusion stands; one headline sub-claim does not.**
NO VERDICT, the mechanical AMBIGUOUS arithmetic, every instrument-level finding, and every
pre-registered number are confirmed. What is downgraded is the **significance framing**: the claim
that the result is "not distinguishable from the placebo in *either* direction" rests entirely on a
null the document itself proves mis-specified, and the run's own better-scaled null — computed,
committed, and never reported — points the other way at 7 of 8 spans.

### 11.1 What reproduces

* **The primary read-out reproduces to machine zero.** `max |ρ̄_independent − ρ̄_committed| =
  2.2e-19` across all eight spans. So do the modelled-stream read-out, gross, cost,
  reversals/window, units/window, frac-in-market, frac-anchors-positive, the per-anchor median,
  and the fraction of windows with zero reversals (0.34–0.37). 97 anchors, first at bar 35 040,
  last evaluated bar 116 831 (0-indexed), every window inside the held-out sample.
* **The lag ladder reproduces, and the cost really is bit-identical** across lags 0/1/2 —
  re-verified with independent code, not taken from the self-check. lag-0 net
  +0.000296…+0.000340, lag-1 −0.000098…−0.000128, lag-2 −0.000155…−0.000307.
* **§2(iii)'s recomputation at the traded parameters reproduces exactly**: evaluated span
  `s` = 3.826 bp, `κ_eff` = 0.004112/bar, `c` = 4.8619, `a*` = 2.8523, `𝒜` = 7.9340,
  `T*` = 200.97 days, oracle 5.616e-5; `ρ̄/oracle` = −6.47…−8.41 in the evaluated sd's own units;
  held-out-pooled `T*` = 152.4 days and ratios −1.62…−2.11. The frozen oracle is 42.4× too large.
* **§5.3's dissection of the 1-hour arm reproduces in every particular**: per-anchor median
  exactly 0.0 at all eight spans; 38.1–48.5 % of anchors non-zero-and-positive; the top anchor at
  T = 7 d is +0.002749 and the second +0.002638; dropping the top three of 97 takes the mean from
  +0.0001157 to +0.0000386; 1.19–1.44 reversals/window; frac-in-market 0.511–0.636; gross/cost
  0.906–1.314.
* **§7.1's Table 7 explanation is a real explanation, not a wave-through.** Year 2 is confirmed
  the *least* persistent block (AR(1) 0.633 against 0.924/0.927) with the *highest* `κ_eff`
  (0.00995 vs 0.00371/0.00387), so the 1081× ratio cannot be a near-unit-root artifact; it is
  `a*` = 5.06 ⇒ `exp(a*²/2)` = 3.6e5 ⇒ 9.1e-4 expected Gaussian crossings against 2 observed
  fat-tail crossings.
* **§7.4's seed defect is real.** Four fresh interpreters returned 47046 / 36911 / 96023 / 97231
  for `abs(hash("N2")) % 99991`; `PYTHONHASHSEED` is unset. §7.5 is real: `rho_bar_with_carry`
  equals `rho_bar` to the last digit at all eight spans in all six arms, and
  `D8_episodes.carry_over_s` is a row of exact zeros.
* **§7.3's diagnosis of N2 is real**, re-measured on 30 fresh draws: placebo level sd 185 bp
  (5/50/95 % = 114/181/267) against the real 5.00 bp; median plug-in `ŝ` 16.9 bp at T = 7 d and
  123 bp at T = 365 d against the real 1.50 and 6.20 bp (the real side matches the write-up's
  numbers exactly). The write-up's own 148 bp / 17.9 bp / 178.5 bp came from a different 30 draws
  and sit inside this spread; the level sd of a random walk is itself highly dispersed.
* **No silent exclusion anywhere.** All 4 047 committed null replications are NaN-free and
  Inf-free, so the `np.nanmean` inside `p7_pb_nulls._means` never dropped a cell; no `.jsonl`
  checkpoint contains a duplicate `rep`; every draw count is exactly as pre-registered; batching
  is 49+48 / 33+32+32 / 25+24+24+24 / 20+20+19+19+19, total 97 in every case.
* **The near-unit-root pathology that broke the first test is genuinely absent**:
  `frac(ρ̂_MLE ≥ 1) = 0.000` at every span over 776 cells, median `ŝ_MLE/ŝ_sample` = 0.99995.
* **The rules were frozen and were not touched.** `git diff 198301a..HEAD` on the
  pre-registration is **empty** — §9.1/§9.2/§9.3 are byte-identical to the freeze commit, which
  precedes every result file. The mechanical decision-rule arithmetic in `pb_primary.json`
  matches the frozen §9.1 clause by clause, and the write-up did not stretch it.

### 11.2 The one material finding — an unreported null that reverses a headline sub-claim

`results/pb_null_N2b.json` holds **999 completed draws** of a within-block
increment-permutation placebo (blocks of `τ` = 17 280 bars, `np.array_split`, every increment used
once). Its own docstring says it exists because "a uniform permutation … builds a placebo that is
far more volatile than the real series over the calendar span the design actually evaluates" —
i.e. it is a partial repair of exactly the defect §7.3 identifies. **Its numbers appear nowhere in
§0–§10.** It is named twice, both times mislabelled as "the 999-draw batch-means null" (batch-means
is N1), which is why the omission is easy to miss. Read out here for the first time:

| | 7 | 14 | 28 | 56 | 112 | 182 | 273 | 365 |
|---|---|---|---|---|---|---|---|---|
| N2b placebo mean `ρ̂` | +0.000159 | +0.000235 | +0.000317 | +0.000409 | +0.000502 | +0.000557 | +0.000590 | +0.000609 |
| `p`(placebo ≤ real) | 0.077 | **0.039** | **0.022** | **0.009** | **0.002** | **0.003** | **0.001** | **0.001** |
| Holm (negative direction) | 0.078 | 0.078 | 0.066 | **0.036** | **0.012** | **0.015** | **0.008** | **0.008** |

**7 of 8 spans raw, 5 of 8 after Holm.** The frozen REFUTING branch's third clause is
"pooled N2 `p`(placebo ≤ real) `< 0.05` at ≥ 5 of 8". Under the frozen N2 it fires 0/8, which is
what §4 and §6.3 report and what §6.3 calls the design change that "worked exactly as intended".
Under the run's own scale-repaired placebo it fires at 7/8 (5/8 Holm-corrected), and the secondary
`n_b = 3` N1 interval already fires the branch's first clause at 5/8. Two of the three
non-panel-size REFUTING clauses would then be satisfied.

**This does not change the verdict, and it must not**: N2b is not pre-registered, §9.2 forbids any
verdict on a one-instrument panel, and — decisively — **N2b is not a valid null either.** Verified
directly here: permuting *within* a block preserves that block's increment **sum**, so the placebo
level is pinned to the real level at every block boundary (`max` gap = 0.0 bp at all six interior
boundaries, `n_blocks` = 7). Each evaluation window is therefore a Brownian bridge, and the
placebo acquires mean reversion at exactly the band scale — which is why its rate is strongly
*positive* (+0.00016 → +0.00061) where a no-signal placebo should bleed cost. And it is only
partly repaired on scale: measured over 30 draws, its level sd is **104.9 bp** against the real
5.00 bp, and **65.8 bp inside an evaluation window** against the real 3.02 bp — better than N2's
185 bp, still 20× too wide.

> **The correct statement is stronger and more honest than the one in the headline: this run has
> no valid null.** N2 fails on the level's scale; N2b fails on bridge pinning. "Holm 0/8 in both
> tails" is therefore not evidence that the result is indistinguishable from a no-signal series —
> it is a property of one mis-specified comparison, and swapping in the other mis-specified
> comparison flips the sign of the answer. **No significance claim in either direction is
> supportable from this run**, and §7.3's recommendation for the next test (a null that preserves
> the level's scale) should be read as *mandatory*, with the additional requirement that it must
> not pin the level inside the evaluation window.

### 11.3 Smaller corrections

1. **The headline's "a further ×0.36 (lag 1 → lag 2)" is wrong.** 0.35/−0.36 are the **gross/cost**
   ratios in §3's own table, not a gross multiplier. The measured lag-1→lag-2 gross multiplier is
   0.724 / 0.767 / 0.672 / 0.373 / 0.401 / 0.024 / −0.444 / −0.736 across the eight spans. The
   qualitative claim (gross collapses again and turns negative at long spans) is correct; the
   number is not. Related: the lag-0→lag-1 ratio is **4.59–5.18** across spans, so the quoted
   "×4.6" is the low end, not the typical value.
2. **"Cost per completed reversal = 18.60 bp" (§1) is the definitional cost, not the realised
   one.** The policy trades **2.93–3.14 units per completed reversal**, not 2, because 34–37 % of
   windows complete no reversal yet still pay entry and forced terminal liquidation. Realised cost
   per completed reversal is **27.3–29.2 bp** against gross of 12.2–15.5 bp, so the per-cycle
   deficit is ≈ 14 bp, not the "3–6 bp" the table implies. The sharper and correct summary is the
   one §3 already contains: **the policy pays 1.9–2.3× its gross** (gross/cost 0.437–0.531).
3. **Table 8 is not on a common scale across sampling frequencies.** The three frequency arms are
   per-**bar** rates on 5-, 15- and 60-minute bars, each normalised by a different screening sd
   (14.10 / 14.11 / 12.68 bp). In per-15-minute-bar-equivalent units the 1-hour arm is
   +2.9e-5…+5.3e-5 (four times smaller than tabulated) and the 5-minute arm is
   −0.00089…−0.00103 (three times more negative). Both corrections push in the direction §5.3 and
   §8 already argue for, so no conclusion moves — but the table should carry the conversion.
4. **§2(ii)'s third piece of evidence proves less than it says.** On `N3h` the theorem is
   *exactly true*, so `frac(slope < 0) = 1.000` is the theorem's own prediction — it cannot
   simultaneously be evidence that the negative slope "has nothing to do with the theorem". What
   N3h/N4ah establish is the weaker and still-decisive claim the section's last paragraph makes:
   at the held-out scale the two hypotheses no longer make opposite predictions, so **P2a has no
   discriminating power**. Only the N2-placebo curve and the screening replication support the
   cost-channel attribution.
5. **A third near-miss was not disclosed.** §4 lists two. Under the **frozen primary `n_b = 2`
   batching**, the `T2_×4` cost arm's N1 interval excludes positive values at **5 of 8** spans —
   the REFUTING threshold, on the primary construction rather than the secondary one. It changes
   nothing (that arm's N2 clause is 0/8 and its slope is negative), but it belongs in the list.
   Relatedly, §1's "two arms cross a nominal 5 % threshold on the REFUTING slope clause" is loose:
   `T2_×4`'s slope is −0.029, so it cannot satisfy a clause requiring `slope > 0`; only
   `T1_taker_measured` does. §4 states this correctly.
6. **§5.5's "and nothing else" is false on its own numbers.** Ordering the five names by held-out
   `c = c̃/s` gives FIL 0.94 < KNC 1.14 < THETA 1.41 < BNB 2.82 < DOGE 3.72, while the outcomes are
   FIL +, KNC −0.0156, THETA −0.0428, BNB −0.000064, DOGE −0.00012 — non-monotone by two orders of
   magnitude. The ordering variable is the one the *previous sentence* names: whether the band is
   crossed at a sane rate (THETA and KNC trade 121–945 reversals per window).
7. **`N4ah` is matched on scale but not on the held-out ACF.** Its `(w_f, κ_f, κ_s)` are still the
   **screening** hourly two-component fit divided by 4. Measured here, `κ_h` flatness at 15 min is
   120 on the screening sample, 158 on the held-out sample and 134 on the span actually evaluated,
   so §8 item 5's "neither the single-OU nor the two-timescale specification accounts for the gap"
   is one notch weaker than stated: the two-component control tested was not refitted out of
   sample.
8. **Two roundings go the generous way**: the wedge is 6.3–21.2 % of gross, not "6–22 %"; the real
   curve is 2.2–3.9× below `N4ah`'s q05, not "2.2× to 3.6×".

### 11.4 The failure classes the first test's verification named — checked again, independently

| first test's defect | status here |
|---|---|
| **traded ≠ modelled series** (deleted roll increment) | **absent.** No increment is deleted; `corr(u, Δx) = 0.9991` out of sample; the wedge is +6.3 to +21.2 % of gross and *favourable*, and arm 9 (modelled stream) is more negative at every span. Confirmed independently. The *second-order* version is real and §7.6 catches it: the screened regime (`c` = 1.32) is not the traded regime (`c` = 3.72–10.9), and my recomputation confirms every number in that table. |
| **an aggregate that silently truncates** | **absent in the batching** (`np.array_split`, every anchor, verified) and **absent in the nulls** (no NaN in 4 047 draws, no duplicate reps). **Present in the reporting**, in a new form: an entire completed 999-draw null is omitted from the narrative (§11.2). That is the same failure *class* — a statistic that excludes something without saying so — relocated from the batching into the write-up. |
| **near-unit-root estimator divergence** | **absent.** `frac(ρ̂ ≥ 1) = 0.000`, median `ŝ_MLE/ŝ_sample` = 0.99995, arm 3 moves `ρ̄` in the fifth significant figure. |
| **one tail of the primary null reported** | **fixed** — both tails are pre-registered and both are printed. But §6.3's conclusion that "that design change worked exactly as intended" does not survive §11.2: the clause is only as good as the null it is evaluated against, and this run's null is mis-specified in a way the document itself demonstrates. |

### 11.5 Net

**Real evidence *about the instrument*, and none about the theorem.** The document says so and is
right to. The perp–spot basis NO-GO is confirmed and strengthened out of sample; the 15-minute
timescale of the reversion, the `2H/c̃` = 1.011 minimum margin, the 12.2–15.5 bp gross against a
27–29 bp realised cost per completed reversal, and the `c = c̃/s` non-transferability of the
admission gate are all reproduced and all stand. **The theorem is untouched, as it was designed to
be.** What the run cannot support is any statement of the form "the result is (not) significantly
different from no signal", because it contains no valid null — and the write-up's headline leans on
one. Carry three requirements into the cross-venue perp–perp test, not two: the lag-0/1/2 gross
ladder before trusting any sign; re-verification of every admission gate on the held-out subsample;
and a null that preserves the level's scale **without** pinning the level inside the evaluation
window (a stationary/phase-randomisation bootstrap, or a sign-flip applied to the position rather
than the price).
