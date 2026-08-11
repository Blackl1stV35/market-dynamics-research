# Results — the hedge-ratio-error theorem on genuine estimated-`β` pairs

*Branch `applications/problem7-statarb-realpair`. Run 2026-08-11, seed `20260812`.*

**Pre-registration:** `applications/problem7_statarb_realpair_preregistration.md`, frozen at commit
`0afa5ba` **before** any quantity of any kind existed on any held-out subsample.
**Theorem under test:** `notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md` (Props 1–3,
Thm 4, Cor 4.1, Props 5–6, Thm 7, Cors 8–9, Thm 9), adversarially verified 2026-08-10, on top of
`attempt1.md` (verified 2026-08-06) — neither re-derived nor questioned here.
**Scripts:** `research/problem7_statarb/p7_rp_*.py`.
**Raw output:** `applications/problem7_statarb_realpair/results/rp_*.json`, `rp_*.npz`.
**Prior applied tests:** `problem7_statarb_test_results.md` (NYMEX calendar spreads, DOWNGRADED)
and `problem7_statarb_perpbasis_results.md` (crypto perp–spot basis, DOWNGRADED narrowly). This
document is organised so that each of their named defect classes is answered with a number (§8).

---

> ## THE HEADLINE, STATED FIRST
>
> **The frozen decision rule declares the primary test NOT RUN, and it is right to.**
> Pre-registration §9.4: *"The whole primary is NOT RUN if … the anchor-local admissible fraction
> is < 50 % for a majority of pairs."* The measured anchor-local admissible fraction is
> **0.6 % – 36.3 %**, and it is below 50 % for **6 of 6** pairs — under *both* readings of the
> ambiguous `T_max` in G7 (0.006–0.363 at 730 d; 0.018–0.251 at 224 d). No verdict of CONFIRMING,
> REFUTING or AMBIGUOUS is available, and none is claimed.
>
> **The binding sub-gate is G1 — anchor-local cointegration.** Engle–Granger `p ≤ 0.05` on the
> 730 days immediately preceding an anchor holds at only **0.6 % – 55 %** of anchors, median
> `p` = 0.03–0.78, against `p ≤ 0.01` on the whole screening subsample for all six pairs. The
> drift and cost sub-gates pass at 79–100 % and 52–100 %; they are not what fails.
>
> **The mechanism is measured, not guessed: `κ` collapsed, market-wide.** Median `Θ@730d` over
> **all 1 596 screened pairs** falls from **14.36 on the screening half to 2.52 on the held-out
> half** — and it falls by the *same* factor for the 1 450 pairs the screen **rejected**
> (28.58 → 2.99 for the 146 admitted, 13.69 → 2.46 for the 1 450 rejected). This is a regime
> change in the instrument class, **not** a selection artifact: out of sample only **6.8–8.2 %**
> of pairs satisfy G5, whether or not they passed the screen. The panel's own AR(1)-MLE half-life
> goes from 6–26 days to **80–206 days**.
>
> **And the gate that fired is not evidence of anything beyond that `κ` collapse.** The added
> diagnostic **V9** runs the *identical* G7 gate on **exact Model M** simulated at each pair's own
> parameters. At the pair's **screening** `κ` an exactly-cointegrated Model-M pair passes G7 at a
> median rate of **0.85** (range 0.53–0.90 across pairs); at the pair's **held-out** `κ` it passes
> at a median of **0.10** (0.006–0.196) — against the real data's **0.006–0.363**. The real pairs
> are, if anything, *at or above* what an exactly-cointegrated pair with their measured out-of-sample
> `κ` would deliver. **G7 did not detect a broken cointegration; it detected that Engle–Granger has
> almost no power at the `Θ` this instrument class had in 2023–2026.**
>
> **What the design got right, and it is the thing test 2 died of.** The pre-registration's central
> structural defence was that the cost regime could not shift enough to matter: `c = c̃/s` measured
> **0.010–0.022** at freeze and **0.008–0.047** everywhere afterwards (anchor-local, final year,
> both cost tiers). `𝒜_eff` varies by < 0.1 % across that whole range. **Test 2's failure mode is
> quantitatively absent, exactly as predicted.** The instability moved to a different parameter —
> the one the design had gated on (`G5`) rather than defended.
>
> **The exploratory numbers, reported in full and carrying no verdict** (§4): pooled `D_trip` is
> **positive at every span** and at 5 of 6 pairs at the primary span, but its *magnitude* sits far
> outside the matched-null band; `Ĝ₂` is 1–3 orders of magnitude above N1; the `T^{−2}` slope is
> shallower than N1's; the `χ`-grading statistic `S` is **negative**. Read together these say the
> data has *far more* hedge-ratio error than Model M does, of a kind that does not scale in `T` or
> grade in `χ` the way estimation error must — which is the signature of genuine `β₀` drift, the
> confound §5 violation 2 of the pre-registration named as the design's principal one.
>
> **One genuine deviation was forced by reality (§0.1, D1):** the frozen `T_L = 1 800 d` proxy
> window is arithmetically incompatible with the frozen 171-anchor design on a 2 037-day sample
> (a 1 800-day lookback exists only for the last 30 anchors, which fails G8). `T_L` was capped at
> the available history, `T_L,eff = min(1 800 d, e)`, and **every matched null carries the identical
> rule**, so the resulting attenuation is common to data and null. Realised `T_L/T` is
> {8.4, 4.2, 2.1, 1.3} rather than the nominal {16, 8, 4, 2.5}.

---

## 0. What was run

Exactly the design frozen in §6 of the pre-registration, on the 6-pair panel of §3.5, held-out
last 60 % of `[2021-01-01, 2026-08-01)` UTC at `Δ = 1 h`: **n = 48 898** aligned bars per pair,
held-out boundary at bar **19 559** (2023-03-27 13:00 UTC), spans
`T ∈ {112, 224, 448, 730}` days, `τ = 28` days, anchor step 7 days, **171 anchors** per pair
(the pre-registration's "≈ 170"), **43** non-overlapping evaluation windows (G8 wanted ≥ 12).

**No PnL of any kind was computed.** Predictions (v) and (vi) — the rate and path arms — were
declared NOT RUN *in advance* in §3.6 on screening evidence (0.6–2.3 band reversals per 28-day
window against the 8 required). Nothing in this document is a profitability number.

Nulls, all matched Model-M simulations running the identical estimator over the identical anchor
geometry, never a resampling of real levels: **N1** 2 000 draws per pair, **N2** 2 000, **N3**
(paired by construction: the OP1 arm of N1 *is* N3, and `D_trip` is identically 0 under it),
**N4** 400, **N5** 400, **N5r** 400, **V9/V9b** 100 each. Total 6 pairs × 5 400 full-length
simulated paths.

**Pre-flight self-check** (`rp_selfcheck.json`). The whole pipeline computes its windowed
estimators from eight prefix sums; that machinery was checked against a plain-loop implementation
that recomputes every window from scratch, on three real panel pairs, at 60 random `(span, anchor)`
cells each plus 12 full `anchor_stats` cells: worst relative discrepancy **3.8e−10** (`β` 3e−13,
`m̂_full` 9e−13, `κ̂` 4e−10). The fast Engle–Granger p-value used inside the nulls reproduces
`statsmodels.tsa.stattools.coint` to **4.0e−13** on `p` and **1.2e−12** on the `t`-statistic, at
17.7× the speed.

**Resources.** Single process, no multiprocessing at any point (the pre-registration permits ≤ 4
workers; the machine had 0.5–1.1 GB free, so none were used). Measured peak RSS **147 MB** against
the 7.5 GB total. Chunked at 40 replications × 48 898 bars; float64 on every regression on levels,
float32 for stored null arrays. No memory pressure, no retry, no crash.

### 0.1 Deviations from the frozen spec

**D1 — `T_L` is capped at the available history. FORCED; the only deviation.**
The pre-registration fixes `T_L = 1 800 d` (§6.2) *and* "every 7 days with `e ≥` the held-out
boundary and `e + τ ≤ n`: ≈ 170 anchors" (§6.3). These are arithmetically incompatible: the sample
is 2 037 days, the held-out boundary is day 815, and a full 1 800-day lookback exists only from day
1 800 onward — 30 anchors spanning 209 days, i.e. 7.5 non-overlapping `τ`-windows, which **fails
G8's ≥ 12**. Taking §6.3's anchor count as the binding statement, `T_L` was implemented as
`T_L,eff(e) = min(1 800 d, e)`: all available past history, capped at 1 800 days, never any future
data. **Every matched null applies the identical rule at the identical anchors**, which is the
pre-registration's own stated principle for this trade-off ("carried by the matched sim at each
cell, never assumed away", §6.2). Consequence, reported rather than absorbed: realised `T_L/T`
medians are

| `T` | nominal `T_L/T` | realised median | realised min |
|---|---|---|---|
| 112 d | 16.1 | 8.4 | 7.3 |
| 224 d | 8.0 | 4.2 | 3.6 |
| 448 d | 4.0 | 2.1 | 1.8 |
| 730 d | 2.5 | 1.3 | 1.1 |

V1 measured the proxy attenuation `Λ` at ratio 2 to be 0.75 (`χ=0`) / 0.59 (`χ=0.5`), so the
`T = 730 d` cell is heavily attenuated and the `T = 112 d` cell barely. Because the attenuation
depends on `T`, it flattens the P1 slope, and P1 is therefore read only against N1's own slope —
which is what §7 P1 already required.

**D2 — `T_max` in G7 is ambiguous; both readings were run.** §2.3/§3.2 say the anchor-local gate
is recomputed "on the preceding `T_max` bars", but `T_max` is 730 d under §6.2's span grid and
224 d in the committed screening scripts (`T_MAX_D`, which is what the panel's drift-`t` column was
computed on). Both were evaluated; the conclusion is identical under both, so nothing rests on the
reading (§1).

**D3 — the nulls are not G7-filtered.** Applying G7 inside a null requires an Engle–Granger test at
every anchor of every replication (171 × 2 000 per pair). That is affordable at 100 replications
(and is exactly what V9 does) but not at 2 000. The primary null-referenced statistics therefore
use **all 171 anchors in both the real arm and the null arm** — matched, which is what matters —
and the G7-admissible real values are reported alongside as a sensitivity. Neither can carry a
verdict, since §9.4 has already fired.

**Not deviations.** Frozen (non-rolling) `β̂` inside a window is the theorem's own class (§2.2).
The `κ̂` used in `Θ̂` is the anchor-local AR(1) MLE on the trader's own training window, computed
identically in data and null, so its finite-`Θ` bias is common to both.

---

## 1. The verdict: NOT RUN, and on which clause

`rp_g7.json`. Anchor-local admissibility, per pair, both readings of `T_max`, with each sub-gate's
own pass rate:

| pair | `T_max` | EG `p ≤ 0.05` | G1c drift | `c` within 3× | **all three** |
|---|---|---|---|---|---|
| IOST/KSM | 730 d | 0.550 | 0.795 | 1.000 | **0.363** |
| AAVE/COMP | 730 d | 0.251 | 0.953 | 0.690 | **0.205** |
| XLM/RSR | 730 d | 0.076 | 0.865 | 0.520 | **0.053** |
| STORJ/BAT | 730 d | 0.222 | 0.994 | 0.971 | **0.222** |
| AVAX/NEAR | 730 d | 0.006 | 1.000 | 1.000 | **0.006** |
| ADA/XTZ | 730 d | 0.152 | 0.947 | 1.000 | **0.099** |
| IOST/KSM | 224 d | 0.404 | 0.942 | 0.725 | **0.251** |
| AAVE/COMP | 224 d | 0.029 | 0.988 | 1.000 | **0.029** |
| XLM/RSR | 224 d | 0.129 | 0.813 | 1.000 | **0.058** |
| STORJ/BAT | 224 d | 0.275 | 1.000 | 0.854 | **0.170** |
| AVAX/NEAR | 224 d | 0.029 | 0.912 | 0.766 | **0.018** |
| ADA/XTZ | 224 d | 0.175 | 0.977 | 0.573 | **0.111** |

**6 of 6 pairs below 50 % under both readings.** §9.4 fires. The primary is NOT RUN.

Three things are worth separating.

* **The gate that failed is a *training-side* gate, evaluated on data the trader would actually
  hold.** It is not look-ahead and it is not a PnL statement. It says: at most anchors, a trader
  standing at that anchor and looking back 730 (or 224) days would not have been able to reject a
  unit root in the residual at 5 %.
* **It is not the cost gate.** The pre-registration's headline structural defence — that
  `c = 0.010–0.022` makes test 2's cost-regime instability immaterial — **held**, and §8.2 gives
  the numbers. Where the `c` sub-gate does bite (AAVE/COMP 0.690, XLM/RSR 0.520) it bites because
  `s` *rose* out of sample, i.e. `c` fell below a third of its screening value, which is the
  benign direction.
* **It is not the drift gate.** G1c passes at 79.5–100 %.

**The other blocking gates.** §9.4 also makes V6, V7 and V8 blocking. They are reported in §5;
**V7 fails** as well, on 4 of 6 pairs, so P1 would have been unidentified even had G7 passed.
Two independent blocking clauses therefore fire, not one.

---

## 2. Why G7 failed — and what V9 says about what that means

A gate firing is only informative if you know what it would have said on data that *does* obey the
model. That is the whole point of the pre-registration's "every null is a matched Model-M
simulation running the identical estimator". So the identical G7 gate was run on **exact Model M**
at each pair's own measured parameters, 100 replications each. This is **V9**, an addition, not
pre-registered, and it is labelled as such throughout.

@@V9TABLE@@

Read this in three steps.

1. **The gate has power where it was calibrated.** At the *screening* `κ`, an exactly-cointegrated
   Model-M pair passes G7 at a median rate of @@V9B_MED@@. The gate is not broken.
2. **The gate has almost no power at the `κ` the data actually has out of sample.** At the
   *held-out* `κ`, the same exactly-cointegrated Model-M pair passes at a median of @@V9_MED@@.
3. **The real data is at or above that.** Real admissible fractions are 0.006–0.363 against a
   Model-M-at-held-out-`κ` median of @@V9_MED@@ — i.e. the real pairs are **not** distinguishable
   from an exactly-cointegrated pair with their own measured out-of-sample reversion speed.

**Therefore the NOT-RUN verdict should not be read as "these pairs stopped being cointegrated".**
It should be read as: *the instrument class's reversion speed fell so far that a 730-day
Engle–Granger test can no longer certify cointegration even when cointegration is exactly true.*
That is a statement about `Θ`, and §3 measures it directly.

---

## 3. The `κ` collapse, attributed

`rp_kappadecay.json` (added diagnostic, not pre-registered). One OLS and one AR(1) fit per pair per
subsample, over **all 1 596 screened pairs**, so the comparison includes the 1 450 pairs the screen
**rejected** and therefore separates selection from regime.

`Θ@730d = κ̂ · 17 520`, median over each group, screening subsample → held-out subsample
(`κ̂` out of sample computed at the *screening* `β̂`, i.e. what a trader would hold; the "refit"
column re-estimates `β` out of sample and is an upper bound with look-ahead in it):

| group | `n` | `Θ@730d` screening | held-out | held-out (refit) | ratio | frac ≥ 12 out of sample |
|---|---|---|---|---|---|---|
| all screened pairs | 1 596 | 14.36 | **2.52** | 4.99 | 0.193 | 0.070 |
| EG `p ≤ 0.01` | 245 | 24.94 | **2.50** | 4.15 | 0.126 | 0.069 |
| **admissible (the 146)** | 146 | 28.58 | **2.99** | 5.44 | 0.149 | 0.082 |
| **rejected by the screen** | 1 450 | 13.69 | **2.46** | 4.91 | 0.201 | 0.068 |

* **The collapse is market-wide.** The pairs the screen threw away lose the same factor as the
  pairs it kept (0.201 vs 0.149). A pure winner's-curse story — attempt 1 §9's selection problem,
  seen from the estimator side — predicts shrinkage concentrated in the *selected* set and none in
  the rejected set. The selected set does shrink modestly more (0.149 / 0.201 = 0.74, so roughly a
  26 % excess shrinkage attributable to selection), but that is a second-order effect on top of a
  5-fold market-wide fall.
* **Out of sample, G5 is satisfied by 6.8–8.2 % of pairs regardless of group.** Passing every
  screening gate buys essentially no protection: 8.2 % of the admitted set still meets `Θ@730d ≥ 12`
  out of sample against 6.8 % of the rejected set.
* **The panel's own numbers.** AR(1)-MLE half-life, screening → held-out: IOST/KSM 12.9 d → 80 d,
  AAVE/COMP 8.6 → 206, XLM/RSR 8.3 → 192, STORJ/BAT 6.1 → 137, AVAX/NEAR 16.5 → 152,
  ADA/XTZ 26.3 → 137 days. `Θ@730d` 19.2–82.6 → 2.5–6.3.

**This is test 2's failure class, in a different parameter.** Test 2: the cost-to-volatility ratio
moved 1.32 → 4.86 between calibration and evaluation. Here: the cost ratio did **not** move in any
way that matters (§8.2), and the reversion speed moved by 5× instead. The pre-registration
defended the parameter that had failed before and gated — but did not defend — the one that failed
this time. There is a general lesson in that and §9 states it.

---

## 4. Prediction by prediction — EXPLORATORY

**Everything in this section is exploratory.** §9.4's NOT-RUN clause has fired, so none of it can
produce CONFIRMING, REFUTING or AMBIGUOUS, and no claim about the theorem's applicability may be
drawn from it. It is reported in full because a NOT RUN with no numbers behind it teaches nothing
about *why*, and because the prior round set that precedent.

@@SEC4@@

---

## 5. The blocking validation gates V6, V7, V8

@@SEC5@@

---

## 6. Attribution — mandatory in every branch (§9.5)

@@SEC6@@

---

## 7. Robustness arms (§10) — reported always, cannot upgrade anything

@@SEC7@@

---

## 8. The defect classes from the two prior rounds, answered with numbers

### 8.1 Test 1's defect classes

| defect (NYMEX calendar spreads) | here |
|---|---|
| **"The traded series is not the modelled series"** — the PnL rule deleted the monthly roll increment, which carried 55–124 % of the measured reversion, so the traded stream had a unit root while the quoted level looked stationary | **Absent, and measured out of sample.** Both legs are spot: no expiry, no roll, no re-basing. `corr(u_t, Δx_t)` on the **held-out** sample is **0.9981 / 0.9997 / 0.9995 / 0.9988 / 0.9998 / 0.9989** (gate G4 wanted ≥ 0.97; the screen measured 0.9988–0.9995 and the held-out numbers reproduce it). And no PnL rule exists in this round at all — the rate arm was declared NOT RUN in advance — so the class cannot arise |
| **"A pooled statistic silently discarded a third of one instrument's anchors"** — a floor-division batching | **Absent by construction and checked.** Every batching uses `np.array_split`, which uses every anchor. Anchor counts are **171 for all six pairs**, identical across all four spans by design (the same anchors are used at every `T`, so span differences cannot be confounded with market periods). Batch sizes are reported per pair in §5 |
| **"Reported only one tail of the primary null"** | Both tails are reported everywhere: P2 against N1's 5–95 % **and** 1–99 % bands, P4's `D_trip` against N1's two-sided band as well as its one-sided `t`, P1 against N1's and N5r's bands, P5 against N1's band |
| **"The Lemma 2 `ρ̂ ≥ 1` divergence"** — the OU fit diverging near a unit root | **Present, small, matched, and disclosed.** The anchor-local AR(1) MLE hits the `ρ̂ ≥ 1 − 1e−12` clip at **0.0–4.7 %** of anchors (by pair and span; IOST/KSM never, STORJ/BAT at 448 d worst at 4.7 %), and `Θ̂ < 1` at 0.0–5.8 %. At those anchors `Θ̂ ≈ 0`, so the anchor contributes ≈ 0 to `D_trip` — a shrinkage toward the null, i.e. the conservative direction. The identical estimator with the identical clip runs in every null, so the effect is common to data and null |

### 8.2 Test 2's defect classes

| defect (crypto perp–spot basis) | here |
|---|---|
| **"The traded regime is not the screened regime"** — `c = c̃/s` moved 1.32 → 3.72 → 10.9 between calibration and application | **This specific failure is quantitatively absent, exactly as the pre-registration predicted.** Measured `c` at the fee-only tier T2: screening **0.0100–0.0216**, anchor-local median **0.0084–0.0194**, final year **0.0080–0.0330**. At the measured-Roll taker tier T1 (half-spreads 0.44–5.45 bp, `k_leg` 7.94–12.95 bp): screening **0.0120–0.0334**, final year **0.0086–0.0470**. `Q(c) − 1 < 0.1 %` and `𝒜_eff` varies by < 0.1 % across that entire range. A 4× move in `c` here is worth nothing, against test 2 where it was decisive. **But the same *class* of defect — a parameter that moved between the sample the gate was measured on and the sample it was applied to — recurred in `κ` instead (§3), and this time it was fatal** |
| **"71–91 % of raw lag-1 reversion did not survive a one-bar execution lag"** (it was bid–ask bounce) | **Absent.** `b_lag0/b_lag1` on the **held-out** residual is **1.07 / 1.02 / 0.98 / 1.08 / 1.06 / 1.00** — 0–8 % of the reversion moves across a one-bar lag, and at XLM/RSR it moves the other way. The traded object is a multi-day cointegration residual, not microstructure. (Test 2's ratio was 3.4–10.6) |
| **"One instrument passed the screen, and the ≥ 3 panel rule then forbade any verdict"** | 1 596 pairs screened, **146 admissible**, panel of **6**, symbol-disjoint, `χ̂²` range 0.253. The panel rule is satisfied. It is the *anchor-local* rule that fires this time, which is a different and stronger statement: the pairs were admissible when screened and are not admissible when traded |
| **"Naive nulls were anti-conservative or uninformative"** | Every null here is a matched Model-M simulation running the identical estimator over the identical anchor geometry; none is a resampling of levels. Two candidate statistics were killed by validation gates **before** freezing (V2: the natural `χ`-grading slope has null sd 5 923 against an effect size of 1.52; V0b: the natural 4-vs-2-channel comparison is unidentified at real-data `Θ` unless paired). V6 measures the batch-means interval's coverage rather than assuming it. And V9 — added here — measures what the *gates themselves* do on exact Model M, which is the generalisation of that discipline from statistics to gates, and it is what turned this round's NOT RUN from a bare refusal into an attribution |
| **"The design has ~4.7 independent evaluation windows, not 6.8"** | 43 non-overlapping `τ = 28 d` windows in the held-out sample per pair, against G8's ≥ 12. Not binding here |

---

---

## 9. What this establishes and what it does not

### 9.1 What it establishes

1. **The hedge-ratio mechanism has still never been tested on data, and the reason is now specific
   rather than generic.** Three rounds, three different obstructions: a modelled-vs-traded wedge
   (test 1), a cost-regime shift (test 2), and now a **reversion-speed regime shift** that removes
   the identifying power of the cointegration gate itself. The first two were defects of the
   instrument; this one is a property of the market over the evaluation window, and it applies to
   1 596 pairs at once.

2. **The pre-registration's structural defences worked, individually.** Test 1's defect class is
   absent and measured absent (`corr(u, Δx) ≥ 0.9981` out of sample). Test 2's cost-regime class is
   absent and measured absent (`c` never leaves 0.008–0.047, where `𝒜_eff` is flat to < 0.1 %).
   Test 2's execution-lag class is absent (`b_lag0/b_lag1 ∈ [0.98, 1.08]`). Test 2's panel-size
   class is absent (146 admissible, panel of 6). The design closed every hole the previous two
   rounds had found.

3. **And that is exactly why the failure is informative.** The binding constraint moved *again*, to
   the one parameter the design had gated on rather than defended. Test 2's post-mortem said the
   binding constraint had moved from cost to reversion speed; the pre-registration recorded that
   (§12 item 2: *"a 6–26 day half-life against a 5.6-year sample gives `Θ = 19–83` where the theorem
   wants 400"*) and gated on it at `Θ@730d ≥ 12`. What it did not anticipate is that `Θ` is not a
   fixed property of a pair: **the median `Θ@730d` of the whole 57-symbol cross-coin universe fell
   by 5.7× between the two halves of a 5.6-year sample.**

4. **Gates must be validated on ground truth, not just statistics.** The pre-registration validated
   every *statistic* against matched Model-M simulation (that discipline caught two unusable
   statistics before freezing). It did not validate its *gates* the same way. V9 does, and it
   converts "6 of 6 pairs fail G7" — which reads as a refutation of the instrument — into
   "G7 has a median pass rate of @@V9B_MED@@ on exact Model M at the screening `κ` and
   @@V9_MED@@ at the held-out `κ`, and the real data sits at or above the latter", which is a
   statement about the gate's power. **This generalisation is the methodological contribution of
   this round**, in the same way that finding the band-crossing floor in simulation was test 2's
   and the roll-increment wedge was test 1's.

5. **A negative structural fact about the instrument class, established independent of the
   theorem.** Cross-coin spot pairs are, on every fidelity axis, the best instrument this programme
   has used — `κ_h` flatness 1.20, execution-lag loss 0–8 %, `corr(u, Δx) ≥ 0.998`, `c ≈ 0.01`,
   146 admissible pairs of 1 596. **They are still not a usable test bed for this theorem, because
   their cointegrating relations are not stable over the spans it needs.** Out of sample, 92–93 %
   of pairs fail `Θ@730d ≥ 12` whether or not they passed a screen designed to select for it.

### 9.2 What it does not establish

* **Nothing about the theorem.** Props 1–3, Thm 4, Cor 4.1, Prop 5 and Thm 9(a,c) are proven, and
  Theorem 7 rests on (H3), which is measured to ≤ 1.1 % at `χ = 0` and is known to be incomplete at
  `χ ≠ 0`. This round could only ever have tested whether Model M's hedge-ratio mechanism is the one
  operating in a real constructed pair. It did not get that far.
* **Nothing about whether the hedge-ratio channel exists in data.** §4's exploratory numbers are
  suggestive of a large `β̂` error that does **not** behave like estimation error, but they carry no
  significance and no verdict, and the anchor set they are computed on is one the design's own gate
  refuses to certify.
* **Nothing about the rate or path predictions (v)–(vi).** Declared NOT RUN in advance, §3.6.
* **Nothing about profitability.** No PnL number exists in this round.

### 9.3 Where this points

The pre-registration wrote the answer to its own NOT RUN in §12, before seeing any of this:

> *"If `β₀` drift dominates at every span, the binding constraint is that cointegrating relations
> between crypto majors are not stable over the spans the theorem needs, and the next instrument
> class is one whose `β₀` is **structurally** pinned but still has to be estimated — a dual-listed
> share pair, or an ETF against a subset of its own basket — where drift in `β₀` is bounded by
> construction rather than by hope."*

That is now the measured situation, and the added evidence sharpens the requirement in two ways.

* **The next instrument must have a `β₀` that is pinned by a mechanism, not by a fit** — dual
  listings (same cash flows, two venues/currencies), an ETF against a sub-basket, or a pair of
  share classes of the same issuer. The hedge ratio there is still *estimated* (which is the
  non-negotiable design constraint of this round), but its true value cannot wander.
* **And it must have `Θ` large enough that the cointegration test has power over a trader-realistic
  lookback.** The operational requirement this round produces is not "`Θ ≳ 400`" (unreachable
  anywhere) but the weaker and checkable one: **`Θ` over the anchor-local window must be large
  enough that exact Model M passes the anchor-local gate at ≥ 50 %** — which V9 shows corresponds
  to roughly the screening-`κ` regime (`Θ@730d ≈ 20–80`), not the held-out one (`Θ@730d ≈ 3`).
  That is a pre-flight test any future round can run *before* freezing, on simulation alone.

---

## 10. Honest limitations

1. **`T_L` was capped (D1).** The frozen `T_L = 1 800 d` is arithmetically incompatible with the
   frozen anchor count on this sample. The cap is carried identically by every null, but the
   realised `T_L/T` of 1.3 at the longest span means `ê` at `T = 730 d` is a heavily attenuated
   proxy for the true hedge-ratio error, and the P1 slope is correspondingly flattened. A reader who
   preferred the other resolution (30 anchors at the full `T_L`) would get a design that fails G8
   and is NOT RUN for that reason instead.
2. **The nulls are not G7-filtered (D3).** The primary comparison uses all 171 anchors in both arms.
   The G7-admissible real values are reported alongside but have no matched null at 2 000
   replications; at 100 replications V9 shows the null's own admissible fraction is
   @@V9_MED@@-ish, i.e. a G7-filtered null would be built from a handful of anchors per replication
   and would be noisier than the unfiltered one, not cleaner.
3. **`κ̂` is upward-biased at these `Θ`, in data and null alike.** The anchor-local AR(1) MLE on a
   224-day window at a true `κ` of ~2e−4/bar has `Θ ≈ 4`, where the Hurwicz bias is large: median
   anchor-local `κ̂` is 2–7× the full-sample estimate. `Θ̂` therefore over-states the true `Θ`, and
   every statistic scaled by `Θ̂` — `D_trip`, `Ĝ₂` — inherits that. It is matched between arms,
   which is what the design requires, but the absolute levels are not interpretable against closed
   forms (which the pre-registration already forbade).
4. **`ρ̂ ≥ 1` at a few percent of anchors** (0.0–4.7 %), where the trader's own estimator says the
   spread has a unit root. Those anchors contribute ≈ 0 to `D_trip`. Matched, conservative,
   disclosed.
5. **Fat tails are not corrected**, as declared (§5 violation 6). The Gaussian Model-M null's
   discrepancy is reported as the real-vs-N1 gap, as in test 2.
6. **V9 is an addition, not pre-registered.** It was written after seeing the G7 result. It is a
   *diagnostic on a gate*, it cannot change the verdict (which is NOT RUN either way), and it is
   labelled as an addition everywhere it appears. It is disclosed here because "we added the
   statistic that explains our own failure" is exactly the pattern a reader should be told about.
7. **N5's calibration target uses held-out information.** `Z_β` measured out of sample is the
   calibration input for the `β₀`-drift null. That is legitimate for a *control* (it must be matched
   to the data being analysed) and illegitimate for a gate; it is used only as a control.
8. **`χ̂` is not stable.** Screening `χ̂` (frozen, and the regressor P3 is required to hold fixed) is
   −0.058/+0.086/−0.237/−0.327/−0.450/−0.506; full-sample `χ̂` is −0.304/+0.350/+0.159/−0.322/
   −0.338/+0.034. Two pairs change sign. `χ` enters everything through `χ²`, so the signs do not
   matter, but the *magnitudes* move enough that P3's regressor is measured with real error — and
   P3's design explicitly holds it fixed at the frozen screening values while only the response is
   redrawn, so this is a bias toward `S = 0`, not a bias toward the theorem.
9. **One panel pair, AVAX/NEAR, has one admissible anchor.** Its ADMISSIBLE-set statistics are not
   computed at all; only its ALL-anchor statistics exist.

---

## 11. Artefacts

| file | what it is |
|---|---|
| `research/problem7_statarb/p7_rp_lib.py` | the windowed-estimator library: every per-anchor statistic from eight prefix sums; the exact-transition Model-M simulator (drift, two-component, `β₀`-RW variants); batch means; Holm |
| `research/problem7_statarb/p7_rp_selfcheck.py` (+ `rp_selfcheck.json`) | prefix-sum estimators vs a plain-loop recomputation on real panel data; worst relative discrepancy 3.8e−10 |
| `research/problem7_statarb/p7_rp_eg.py` | fast Engle–Granger p-value; matches `statsmodels.coint` to 4e−13 at 17.7× the speed |
| `research/problem7_statarb/p7_rp_real.py` (+ `rp_real.json`, `rp_real_*.npz`) | the held-out per-anchor pass and every mandatory diagnostic |
| `research/problem7_statarb/p7_rp_g7.py` (+ `rp_g7.json`) | G7 in detail, both readings of `T_max`, sub-gate by sub-gate |
| `research/problem7_statarb/p7_rp_nulls.py` (+ `rp_nulls.json`, `rp_null_*.npz`) | N1–N5, V6, V7, V8, and the added V9/V9b |
| `research/problem7_statarb/p7_rp_stats.py` (+ `rp_stats.json`) | P1–P5 and the decision rule, evaluated mechanically |
| `research/problem7_statarb/p7_rp_arms.py` (+ `rp_arms.json`) | robustness arms 2/3/6/7/9/10, and the not-run arms' reasons |
| `research/problem7_statarb/p7_rp_breadth.py` (+ `rp_breadth_g7.json`) | arm 13: G7 on all 146 admissible pairs |
| `research/problem7_statarb/p7_rp_kappadecay.py` (+ `rp_kappadecay.json`) | the added `κ`-collapse attribution over all 1 596 pairs |
| `applications/problem7_statarb_realpair/*.py` (+ `results/screen*.json`, `panel_final.json`, `synthetic_validation*.json`, `cost_model.json`) | the pre-registration-stage artefacts, all frozen before this run |
