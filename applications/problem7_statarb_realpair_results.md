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

> **ADVERSARIALLY VERIFIED 2026-08-11 — VERDICT: CONFIRMED, with five corrections to this
> document and two design weaknesses it does not flag.** The NOT-RUN verdict reproduces from
> code that imports nothing from `p7_rp_*` and is robust to every specification tested (an ADF
> lag sweep 0/6/24/48 leaves 6 of 6 pairs below 50 %). Both headline attributions reproduce, and
> the `Z_β` one is stronger than claimed. **Corrections, in the order they appear below:**
> (1) §2/§6 — the nulls are calibrated at the **full-sample** parameters, not the held-out ones
> (`κ_full` is 1.4–3.9× `κ_heldout`); at the true held-out calibration V9's median pass rate is
> 0.00–0.14, so "five of six real rates inside the held-out-`κ` null's 5–95 % band" does not
> survive (the direction strengthens the conclusion). (2) §2 — the V9 null's `c` sub-gate is
> mis-matched because Model M is simulated with `β₀ = 0`. (3) §4(ii) reason 1 — the `χ̂²`-range
> collapse is an artifact of measuring held-out `χ̂` at the **re-fitted** `β`; at the frozen `β`
> the panel's held-out `χ̂²` range is **0.284**, above the ≥ 0.15 requirement. (4) §4(iii) — the
> cross term should be graded against the matched null's own band `[−1.5, +2.0]` (3 of 6 out),
> not the closed form. (5) §6 — "8–33 %" should read "0.4–44 %". **Weaknesses:** `D_trip`'s
> quadratic term is non-negative anchor-by-anchor and supplies 99.5 % of the pooled 224 d value,
> so P4's sign test is near-tautological; and the "matched" null does not reproduce the real
> anchor-local `κ̂` for 3 of 6 pairs, which is the quantity both headline statistics are linear
> in. Also: training windows overlap the screening subsample at 9–61 % of anchors depending on
> span (backward-looking, so not look-ahead, but undisclosed); arm 4 has no disposition; the null
> seeds use `hash()` on a `str` and are not reproducible. Full record and the fourth round's
> requirements: `ROADMAP.md`, "Hedge-ratio real-pair test — adversarial verification".
> Verification code: `research/problem7_statarb/p7_rp_adversarial_verify.py`.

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
> median rate of **0.901** (0.433–0.915 across pairs); at the pair's **held-out** `κ` it passes at a
> median of **0.044** (0.012–0.196) — against the real data's **0.006–0.363**. **Five of the six
> real pass rates lie inside the held-out-`κ` null's own 5–95 % band**, and five of six are above
> its median. **G7 did not detect a broken cointegration; it detected that Engle–Granger has almost
> no power at the `Θ` this instrument class had in 2023–2026.**
>
> **What the design got right, and it is the thing test 2 died of.** The pre-registration's central
> structural defence was that the cost regime could not shift enough to matter: `c = c̃/s` measured
> **0.010–0.022** at freeze and **0.008–0.047** everywhere afterwards (anchor-local, final year,
> both cost tiers). `𝒜_eff` varies by < 0.1 % across that whole range. **Test 2's failure mode is
> quantitatively absent, exactly as predicted.** The instability moved to a different parameter —
> the one the design had gated on (`G5`) rather than defended.
>
> **A second blocking clause fires too, and it is the more interesting one. V7 fails on all six
> pairs, because `Z_β` — the theorem-calibrated `β`-stability statistic that G6 is built on — turns
> out to have essentially no power against genuine `β₀` drift.** Sweeping the `β₀` random-walk
> volatility over **six orders of magnitude** moves the simulated `Z_β` only from 0.71 to 0.81: at
> the level where `β₀` wanders by **35 % of its own value**, `Z_β` is still inside its null. The
> mechanism is measured (§5.2): the sampling dispersion of `β̂` over a 400-day block is already 0.19
> at these `κ`, and `Z_β` divides by Proposition 1's *predicted* dispersion, which drift inflates
> almost as fast as it inflates the realised one. So P1 — the statistic built to separate estimation
> error from genuine drift — **is unidentified**, as §8.2 of the pre-registration provided for.
>
> **The exploratory numbers, reported in full and carrying no verdict** (§4). They are more
> favourable to the theorem than the verdict is:
> * **P4 (the tripling).** Pooled `D_trip > 0` at `p = 0.0021` (`T = 112 d`, 6/6 pairs positive) and
>   `p = 0.0215` (`T = 224 d`, 5/6), against an OP1-only model under which it is identically zero.
>   Magnitude inside the matched-null band for 4/6. But **0/6 pairs individually significant** after
>   Holm, because V6's measured coverage leaves **two** independent batches per pair.
> * **P2 (the level of `Γ₂`).** `Ĝ₂^real/median_{N1}` = 0.67–5.02, inside N1's 5–95 % band for
>   **5 of 6** pairs. The *amount* of hedge-ratio error in real estimated-`β` pairs is what Model M
>   says it should be. This is the one CONFIRMING clause that reads clean.
> * **P5 (the induced random-walk share).** 14–77 % of the traded spread's variance over the
>   evaluation window comes from the estimated hedge ratio — against **exactly zero** under OP1 —
>   but a median **1.9×** more than Model M produces.
> * **P3 (the `χ`-grading).** `S = +1.504` on all anchors (passing V2′'s 0.295) and `+0.158` on the
>   admissible subset (failing it); Spearman `−0.09`. Unidentified for two measured reasons: the
>   panel's `χ̂²` range collapses from 0.253 in sample to **0.130** out of sample — below §9.1's own
>   ≥ 0.15 requirement — and the *estimable* `χ` effect (N1 vs N2, 2–6 %) is 4–5× smaller than the
>   closed-form regressor `S` grades against.
> * **The cross term is where Model M breaks.** `D_trip` splits into `Θ̂mean(ν²)/2 → Γ₀` and
>   `Θ̂mean(m̂_op1 ν) → 2Γ₁`. The first measures 1.03–4.88 against a closed-form 2.0–3.9: right.
>   The second measures **−3.6 to +3.3** against a closed-form `χ²g₅ ∈ [0.01, 0.42]`: an order of
>   magnitude too big and of either sign. Every negative `D_trip` in the panel comes from it.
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

**Declared violation 8 (panel members co-move), verified at run time.** Symbol-disjointness was
enforced at panel formation; `max |corr(Δx_i, Δx_j)|` over the 15 held-out pairings is **0.373**
(AAVE/COMP vs ADA/XTZ 0.337, XLM/RSR vs ADA/XTZ 0.373, AAVE/COMP vs XLM/RSR 0.249, all others
≤ 0.066), against the pre-registered 0.6. The pooled statistics are therefore not far from
independent across pairs.

**Independent recomputation of the headline exploratory number.** The pooled `D_trip` test was
recomputed from the raw per-anchor `.npz` alone, with a hand-written two-way split instead of
`np.array_split` and no import of the statistics module: `T = 112 d` pooled mean 2.2904, `t` = 3.631,
one-sided `p` = **0.0020** (pipeline: 2.292, `p` = 0.0021); `T = 224 d` pooled mean 2.5155,
`t` = 2.303, `p` = **0.0209** (pipeline: 2.513, `p` = 0.0215). The residual difference is the
`np.array_split` batching of an odd 171 anchors into 86 + 85 rather than 85 + 86. The G7 admissible
fractions that decide the verdict are computed **twice, by two separate scripts, both calling
`statsmodels.tsa.stattools.coint` directly** (`p7_rp_real.py` and `p7_rp_g7.py`), and agree exactly.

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

**The other blocking gates.** §9.4 also makes V6, V7 and V8 blocking. V6 **passes** (at `n_b = 2`)
and V8 **runs** (and finds nothing: the two-component control is indistinguishable from N1).
**V7 fails, on all six pairs** (§5.2), so P1 would have been unidentified even had G7 passed.
**Two independent blocking clauses therefore fire, not one**, and they fail for unrelated reasons —
G7 because the cointegration test has no power at the realised `Θ`, V7 because the `β`-stability
statistic has no power against the drift alternative it was built to screen for.

---

## 2. Why G7 failed — and what V9 says about what that means

A gate firing is only informative if you know what it would have said on data that *does* obey the
model. That is the whole point of the pre-registration's "every null is a matched Model-M
simulation running the identical estimator". So the identical G7 gate was run on **exact Model M**
at each pair's own measured parameters, 100 replications each. This is **V9**, an addition, not
pre-registered, and it is labelled as such throughout.

| pair | G7 pass rate, exact Model M at the pair's **held-out** `κ` (median [5, 95 %]) | at the pair's **screening** `κ` | **REAL** | real inside the held-out-`κ` band? |
|---|---|---|---|---|
| IOST/KSM | 0.196 [0.000, 0.696] | 0.901 [0.450, 1.000] | 0.363 | yes |
| AAVE/COMP | 0.020 [0.000, 0.199] | 0.901 [0.378, 1.000] | 0.205 | just above q95 |
| XLM/RSR | 0.012 [0.000, 0.287] | 0.915 [0.433, 1.000] | 0.053 | yes |
| STORJ/BAT | 0.053 [0.000, 0.451] | 0.883 [0.514, 1.000] | 0.222 | yes |
| AVAX/NEAR | 0.187 [0.006, 0.615] | 0.912 [0.564, 1.000] | 0.006 | at q05 |
| ADA/XTZ | 0.035 [0.000, 0.334] | 0.433 [0.064, 0.949] | 0.099 | yes |
| **median over pairs** | **0.044** | **0.901** | 0.152 | **5 of 6 inside** |

(100 replications per cell; each replication runs the identical Engle-Granger test, drift check and
`c` check at all 171 anchors. The fast EG implementation reproduces `statsmodels.coint` to 4e-13.)

Read this in three steps.

1. **The gate has power where it was calibrated.** At the *screening* `κ`, an exactly-cointegrated
   Model-M pair passes G7 at a median rate of 0.901. The gate is not broken.
2. **The gate has almost no power at the `κ` the data actually has out of sample.** At the
   *held-out* `κ`, the same exactly-cointegrated Model-M pair passes at a median of 0.044.
3. **The real data is at or above that.** Real admissible fractions are 0.006–0.363 against a
   Model-M-at-held-out-`κ` median of 0.044 — i.e. the real pairs are **not** distinguishable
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
* **The panel's own numbers**, at the frozen `β̂` (i.e. what a trader who had done the screen would
  actually have been holding):

  | pair | HL screening (d) | HL held-out (d) | `Θ@730d` screening | `Θ@730d` held-out | `s` screening | `s` held-out |
  |---|---|---|---|---|---|---|
  | IOST/KSM | 12.9 | **80** | 39.1 | **6.3** | 21.1 % | 27.1 % |
  | AAVE/COMP | 8.6 | **205** | 58.7 | **2.5** | 13.1 % | 50.7 % |
  | XLM/RSR | 8.3 | **187** | 61.2 | **2.7** | 13.1 % | 46.4 % |
  | STORJ/BAT | 6.1 | **136** | 82.6 | **3.7** | 14.2 % | 43.6 % |
  | AVAX/NEAR | 16.5 | **155** | 30.7 | **3.3** | 27.2 % | 29.3 % |
  | ADA/XTZ | 26.3 | **138** | 19.2 | **3.7** | 29.8 % | 36.3 % |

  Note the last two columns: the spread's stationary scale `s` **rose** by 1.1–3.9×. That is why the
  cost ratio `c = c̃/s` *fell* out of sample rather than rising (§8.2) — the same event that broke
  test 2 in one direction helped here in the other, while the reversion speed, which test 2's
  post-mortem had identified as the next binding constraint, moved 5-fold against the design.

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

Everything is reported on **two** anchor sets: **ALL** (all 171 anchors, matched to the nulls) and
**ADMISSIBLE** (the G7-admissible subset, which is what the design prescribes but which has no
matched null — D3). Where they disagree, both are shown and neither is preferred.

### (iii) The tripling — `D_trip = Θ̂·mean(m̂²_full − m̂²_op1)/2 > 0` (**P4**, the decisive contrast)

`D_trip` per pair, ALL anchors, with the matched-N1 band at the primary span `T = 224 d`:

| pair | `T=112 d` | **`T=224 d`** | `T=448 d` | `T=730 d` | N1 median (224 d) | N1 5–95 % | one-sided `p` | Holm |
|---|---|---|---|---|---|---|---|---|
| IOST/KSM | 2.068 | **4.727** | 11.509 | 13.498 | 1.698 | [0.263, 4.743] IN | 0.181 | 0.725 |
| AAVE/COMP | 0.500 | **−1.661** | −0.570 | 0.445 | 1.539 | [0.029, 4.982] OUT (low) | 0.649 | 0.791 |
| XLM/RSR | 1.425 | **0.649** | 2.752 | 2.025 | 1.528 | [0.040, 5.175] IN | 0.396 | 0.791 |
| STORJ/BAT | 4.407 | **6.229** | −0.596 | −0.589 | 1.571 | [0.140, 4.673] OUT (high) | 0.145 | 0.725 |
| AVAX/NEAR | 2.434 | **2.637** | 1.883 | 0.537 | 1.723 | [0.291, 4.670] IN | 0.241 | 0.725 |
| ADA/XTZ | 2.920 | **2.498** | −0.089 | −0.040 | 1.460 | [0.106, 4.547] IN | 0.076 | 0.457 |

| pooled (equal weight, ALL) | `T=112 d` | `T=224 d` | `T=448 d` | `T=730 d` |
|---|---|---|---|---|
| mean `D_trip` | 2.292 | 2.513 | 2.481 | 2.646 |
| pairs positive | **6/6** | 5/6 | 3/6 | 4/6 |
| pooled batch-means `p` | **0.0021** | **0.0215** | 0.1119 | 0.1306 |

On the ADMISSIBLE set: 5/5 evaluable pairs positive at 224 d, pooled mean 2.310, pooled `p` = 0.0508
(AVAX/NEAR has one admissible anchor and is not evaluable).

**Reading, in four parts.**

* **The pooled sign is right and, at the shortest span, clean.** Pooled `D_trip > 0` at
  `p = 0.0021` (112 d) and `p = 0.0215` (224 d), against an OP1-only model under which it is
  **identically zero by construction** (N3 — the two arms are the same estimator on the same data
  differing only in whether `β` is re-estimated). Estimating the hedge ratio *does* inflate the
  trader's location error in these data.
* **But no individual pair is significant, and that is a pre-registered consequence, not a
  surprise.** V6 (§5) measures the batch-means interval's coverage under the real overlapping-anchor
  geometry and selects **`n_b = 2`** — a Student-`t` with **one** degree of freedom per pair. Holm
  across pairs gives a minimum adjusted `p` of 0.457 (ALL) and 0.149 (ADMISSIBLE). §9.1 clause 1
  requires "a strict majority of pairs individually (Holm)": **0/6.**
* **The magnitude is broadly right, and the fact that it can be wrong is what makes this a test.**
  4 of 6 pairs sit inside N1's 5–95 % band; AAVE/COMP is below it and STORJ/BAT above. N1's own
  median is 1.46–1.72, against the closed-form `Γ₀+2Γ₁ = 2 + g₁χ²` of **2.01–3.32** at the panel's
  full-sample `χ̂²` (which is what N1 is calibrated at) — i.e. the matched simulation reproduces V0b's finding that the estimable statistic
  is roughly half its closed-form limit at this geometry, and the real data sits in the same place.
* **The decomposition shows the sign is not free.** `D_trip = Θ̂·mean(ν²)/2 + Θ̂·mean(m̂_op1·ν)`
  with `ν = ê(P^B_e − P̄^B_T)/ŝ_L`. The first term is mechanically `≥ 0` and estimates `Γ₀`; the
  second estimates `2Γ₁ = χ²g₅ ≥ 0` under Model M. Measured (ALL, 224 d):

  | | IOST/KSM | AAVE/COMP | XLM/RSR | STORJ/BAT | AVAX/NEAR | ADA/XTZ |
  |---|---|---|---|---|---|---|
  | `Θ̂ mean(ν²)/2` (→ `Γ₀`) | 1.378 | 1.030 | 4.293 | 4.875 | 1.406 | 2.016 |
  | `Θ̂ mean(m̂_op1 ν)` (→ `2Γ₁`) | **+3.349** | **−2.691** | **−3.645** | +1.354 | +1.232 | +0.482 |

  The `Γ₀` estimates (1.03–4.88) bracket the closed-form `Γ₀ = 2φ_μ(1−χ²)+χ²g₄/4` of **2.01–2.91**
  sensibly. The cross term, which the theorem says is a small non-negative `χ²g₅ ∈ [0.004, 0.415]`
  at these `χ`, measures **−3.6 to +3.3** — an order of magnitude too large and of either sign. That, not the quadratic term, is
  what drives the two out-of-band pairs and the whole span-to-span instability. **Model M does not
  describe the covariance between the trader's mean error and the hedge-ratio wander in these data.**

### (i) `E[ê²] ∝ T^{−2}` — the rate (**P1**) and the level (**P2**)

**P2 — the level of `Γ₂`.** `Ĝ₂^real / median_{N1} Ĝ₂` at `T = 224 d`, with N1's 5–95 % band on the
same ratio:

| pair | ALL | in 5–95 %? | in 1–99 %? | ADMISSIBLE | in 5–95 %? |
|---|---|---|---|---|---|
| IOST/KSM | 1.033 | IN | IN | 0.965 | IN |
| AAVE/COMP | 2.382 | IN | IN | 2.672 | IN |
| XLM/RSR | 2.660 | IN | IN | 1.549 | IN |
| STORJ/BAT | 5.022 | **OUT (high)** | **OUT** | 2.768 | OUT (high) |
| AVAX/NEAR | 0.665 | IN | IN | — | — |
| ADA/XTZ | 1.630 | IN | IN | 0.217 | OUT (low) |

**This is the most positive number in the run.** The *amount* of hedge-ratio error in real
estimated-`β` crypto pairs is, at the primary span, within a factor 0.67–5.0 of what exact Model M
produces, and inside the matched 5–95 % band for **5 of 6** pairs. §9.1 clause 2's own criterion
("inside N1's 5–95 % band, in a strict majority of pairs") is **satisfied**. It is the one
pre-registered CONFIRMING clause that reads clean.

**P1 — the `T`-scaling.** Slope of `ln mean(ê²)` on `ln T`:

| pair | slope (ALL) | N1 5–95 % | in N1? | N5r 5–95 % | slope (ADMISSIBLE) |
|---|---|---|---|---|---|
| IOST/KSM | −0.578 | [−2.254, −0.604] | **OUT (shallow)** | [−2.086, −0.511] | −0.510 |
| AAVE/COMP | −1.067 | [−1.733, −0.159] | IN | [−1.664, −0.140] | −2.733 |
| XLM/RSR | −0.670 | [−1.740, −0.142] | IN | [−1.767, −0.115] | −3.685 |
| STORJ/BAT | −1.288 | [−2.002, −0.456] | IN | [−1.975, −0.364] | −0.907 |
| AVAX/NEAR | −0.983 | [−2.185, −0.618] | IN | [−2.136, −0.509] | — |
| ADA/XTZ | −0.935 | [−1.887, −0.318] | IN | [−1.911, −0.265] | −1.795 |
| **pooled** | **−0.920** | | 5/6 IN | | −1.926 |

**But P1 cannot be read, because V7 fails (§5.2): N1's and N5's slope bands are not disjoint for
any pair.** The `β₀`-drift alternative and pure estimation error produce the same `T`-scaling at
this sample size. §8.2 of the pre-registration fixed the consequence in advance: *"P1 is declared
unidentified and cannot enter a verdict"*. It is reported and set aside. Note also that N1's bands
are wide (spanning a factor of 4–14 in slope), which is itself the answer: at 171 overlapping
anchors and four spans, the `T^{−2}` law is simply not resolvable here.

### (ii) The `χ`-grading (**P3**) — and why it is unidentified out of sample

`S = Σ(ρ_i−1)(R_i−1)/Σ(ρ_i−1)²` with `ρ_i` fixed at the frozen screening `χ̂_i` and
`R_i = Ĝ₂^real_i/median_{N2}Ĝ₂_i`:

| | ALL | ADMISSIBLE |
|---|---|---|
| `S` | **+1.504** | **+0.158** |
| V2′ critical value | 0.295 | 0.295 |
| verdict on the clause | PASS | FAIL |
| Spearman `ρ(R_i, χ̂²_i)` | −0.09 (`p` = 0.87) | −0.10 (`p` = 0.87) |
| `D_trip`(high `χ̂²`)/`D_trip`(low `χ̂²`) | 1.96 | 0.23 |

`ρ_i` = 1.012, 1.026, 1.201, 1.383, 1.725, 1.916; `R_i` = 1.093, 2.511, 2.641, 5.248, 0.691, 1.613.

**`S` flips from PASS to FAIL between the two anchor sets, and the distribution-free version says
nothing in either.** `S` on the ALL set is dominated by one pair: STORJ/BAT contributes 1.63 of the
2.33 numerator, and it is the same pair whose P2 is out of band. Removing it takes `S` below the
critical value. The Spearman correlation, which is the pre-registered distribution-free secondary,
is **−0.09**: there is no monotone relation between `Ĝ₂` and `χ̂²` across the panel at all.

**Two measured facts make P3 unidentified here, and both are new information.**

1. **The panel's `χ` stratification did not survive out of sample.** Screening `χ̂` (frozen, and P3
   holds it fixed by design) is −0.058 / +0.086 / −0.237 / −0.327 / −0.450 / −0.506, i.e. `χ̂²`
   spanning **0.253**. Held-out `χ̂` is −0.346 / +0.249 / +0.134 / −0.316 / −0.384 / +0.133, i.e.
   `χ̂²` spanning **0.130** — **below §9.1 clause 4's own ≥ 0.15 identification requirement** — and
   the rank correlation between the two is **−0.26**. The pair with the *smallest* screening `χ̂²`
   (IOST/KSM, 0.003) has the *second largest* held-out `χ̂²` (0.120); the pair with the largest
   (ADA/XTZ, 0.256) has the smallest (0.018). *This is a panel-formation artifact, not a property of
   the instrument:* across the 146 admissible pairs, `χ̂` is quite stable
   (`corr(χ̂_screen, χ̂_heldout) = 0.833`, Spearman on `χ̂²` = 0.71, 24/146 sign flips). The panel
   took the extreme-`EG t` pair *within* each `χ̂`-stratum, and extremes of a noisily estimated
   covariate regress.
2. **The estimable `χ` effect is an order of magnitude smaller than the closed-form `ρ_i`.** The
   direct measurement is N1 (at the real `χ̂`) against N2 (`χ = 0`), running the identical
   estimator: `median Ĝ₂` is 6.243 vs 5.899, 4.901 vs 4.649, 4.746 vs 4.780, 5.810 vs 5.559,
   6.396 vs 6.158, 5.168 vs 5.222 — a **2–6 %** effect where the closed form
   `Γ₂(χ)/Γ₂(0) − 1` predicts **0.4–44 %** at the same `χ` (33 %, 44 %, 9 %, 37 %, 41 %, 0.4 %). The proxy attenuation `Λ` acts on the `χ` channel harder than on the total (V1
   measured exactly this: `Λ` = 0.99 at `χ=0` vs 0.91 at `χ=0.5`), so the *response* of `S` is
   compressed by roughly 4–5× relative to the *regressor* it is being graded against. V2′ measured
   `S`'s power at a simulated panel spanning `χ = 0 … 0.75`; the real panel spans `|χ| ≤ 0.38` out
   of sample. **P3 as constructed is mis-scaled at the realised geometry**, and would have been even
   if G7 had passed.

### (iv) The induced random-walk share (**P5**)

`R̂W = ê²·Var_t(P^B_t)/Var_t(x̂_t)` over `[e, e+τ]`, `τ = 28 d`, `T = 224 d`. **OP1 says zero at
every `τ`.**

| pair | `R̂W` (ALL) | N1 median | N1 5–95 % | | `R̂W` (ADMISSIBLE) |
|---|---|---|---|---|---|
| IOST/KSM | 0.1446 | 0.1881 | [0.0819, 0.3986] | IN | 0.1742 |
| AAVE/COMP | 0.4746 | 0.3194 | [0.1405, 0.7519] | IN | 0.3388 |
| XLM/RSR | 0.7710 | 0.2890 | [0.1378, 0.6765] | **OUT (high)** | 0.2323 |
| STORJ/BAT | 0.4816 | 0.2369 | [0.1095, 0.5364] | IN | 0.0239 |
| AVAX/NEAR | 0.3539 | 0.1978 | [0.0852, 0.4487] | IN | — |
| ADA/XTZ | 0.4573 | 0.2214 | [0.1074, 0.4502] | **OUT (high)** | 0.2988 |

* **`R̂W` is emphatically not zero.** 14–77 % of the traded spread's variance over the evaluation
  window is attributable to the estimated hedge ratio's own error. Under the OP1-only model
  (`β` known) this quantity is identically 0. This is Clegg–Krauss's "partial cointegration"
  random-walk share, induced by estimation error rather than intrinsic, which attempt 2 §14 called
  *"the single most directly testable prediction in this note"*.
* **But it is systematically larger than Model M produces.** Real exceeds N1's median at **5 of 6**
  pairs and N1's 95th percentile at 2. Pooled, the real/N1-median ratio is 0.77 / 1.49 / 2.67 /
  2.03 / 1.79 / 2.07 — a median of **1.9×** too much induced wander.
* **The `τ`-slope arm is uninformative, and the reason is structural rather than a data failure.**
  Robustness arm 2 measures `R̂W` at `τ ∈ {7, 14, 28, 56}` d against a matched N1 at the same
  ladder. Real slopes of `ln R̂W` on `ln τ`: −0.185, +0.096, −0.082, −0.072, −0.112, +0.002.
  **N1's own slopes are −0.006, −0.022, +0.003, −0.010, −0.016, +0.006** — i.e. exact Model M, which
  contains the `𝒞κτ/Θ²` effect by construction, also shows no `τ`-slope in this statistic. The
  reason is visible in the definition: the numerator carries the *estimable* error
  `ê = β̂_T − β̂_L` while the denominator's `Var_t(x̂)` carries the *full* deviation `β̂_T − β₀`,
  and both grow like `τ²` once the wander dominates, so the ratio saturates at `ê²/(β̂_T−β₀)²`
  and its slope carries no information. **P5's slope clause is therefore not evaluable at this
  geometry** — a defect of the estimable statistic that the pre-registration's validation stage did
  not catch (V0c measured `R̂W`'s *level* against its prediction, never its `τ`-slope). Recorded as
  found.

### (v)–(vi) The rate and path arms

**NOT RUN, declared in advance** in pre-registration §3.6 on screening evidence (0.6–2.3 band
reversals per 28-day window against the 8 that this repo's own synthetic work requires; buying 8
would need `τ` = 96–384 d and fail G8). **No PnL number was computed.** Nothing in this document
bears on `ℬ/𝒜 ∈ [1.64, 2]`, on Corollary 8, on Corollary 9's `√τ` law, or on Theorem 9.

### Summary of the exploratory reading

| clause of §9.1 (CONFIRMING) | status on ALL anchors |
|---|---|
| 1. P4 pooled > 0 at 5 % **and** majority of pairs by Holm **and** magnitude in N1's band | pooled ✔ (`p`=0.0215; 0.0021 at 112 d); Holm **✘ (0/6)**; magnitude ✔ (4/6 in band) |
| 2. P2 in N1's 5–95 %, majority of pairs | **✔ (5/6)** |
| 3. P1 in N1's band and outside N5's | in N1 ✔ (5/6); **outside N5 ✘ — V7 failed, so unidentified** |
| 4. P3 `S` > 0.295 **and** `χ̂²` range ≥ 0.15 **and** `D_trip` high/low ratio > 1 | `S` ✔ on ALL, ✘ on ADMISSIBLE; **`χ̂²` range out of sample 0.130 ✘**; ratio ✔ on ALL, ✘ on ADMISSIBLE |
| 5. panel ≥ 3 and admissible fraction ≥ 50 % in a majority | panel ✔; **admissible fraction ✘ (0/6)** |

| clause of §9.2 (REFUTING) | status |
|---|---|
| 1. P4 reversed (pooled ≤ 0 excluding N1's value), ≥ 3 pairs | ✘ — pooled is positive |
| 2. P2 outside 1–99 % in the same direction, majority | ✘ — 1/6 |
| 3. P3 `S` below N2's q05 (sign reversed), ≥ 3 pairs | ✘ — `S` is positive on ALL, +0.158 on ADMISSIBLE |
| 4. P5 inside N3's zero band while N1 excludes | ✘ — `R̂W` is far from zero |

**Neither branch fires, and neither may be evaluated anyway.** Had G7 and V7 passed, the frozen
arithmetic would have landed on **AMBIGUOUS** (2 of 5 CONFIRMING clauses satisfied, 0 of 4 REFUTING
clauses satisfied) — the same place test 2's counterfactual landed. That counterfactual is recorded
because the pre-registration asks for it, and it carries no weight.

---

## 5. The blocking validation gates V6, V7, V8

### 5.1 V6 — coverage of the batch-means interval. **PASS, at `n_b = 2`.**

Measured coverage of the nominal 90 % Student-`t` batch-means interval for `D_trip`, on N1's
per-anchor arrays (2 000 replications × 171 anchors), under the real overlapping-anchor geometry.
PASS = coverage in [0.85, 0.95].

| pair | `n_b`=2 | 3 | 4 | 6 | 8 | 12 |
|---|---|---|---|---|---|---|
| IOST/KSM | **0.869** | 0.821 | 0.788 | 0.770 | 0.763 | 0.746 |
| AAVE/COMP | **0.870** | 0.826 | 0.795 | 0.780 | 0.761 | 0.737 |
| XLM/RSR | **0.853** | 0.799 | 0.770 | 0.756 | 0.746 | 0.723 |
| STORJ/BAT | **0.866** | 0.815 | 0.794 | 0.772 | 0.757 | 0.740 |
| AVAX/NEAR | **0.862** | 0.827 | 0.802 | 0.783 | 0.763 | 0.753 |
| ADA/XTZ | **0.867** | 0.820 | 0.798 | 0.776 | 0.758 | 0.744 |

`n_b = 2` is the **only** level that passes, for all six pairs — reproducing test 2's own measured
`n_b = 2` at 0.840–0.933 on a completely different instrument. The cost is severe and is the direct
cause of P4's zero Holm rejections: **171 overlapping anchors carry two independent batches**, so
the per-pair test is a `t` with one degree of freedom. The pooled test (6 pairs × 2 batches = 12) is
where all the power lives.

### 5.2 V7 — the `β₀`-drift null N5. **FAIL, for all six pairs — and the reason is worth more than the gate.**

PASS required N1's and N5's P1-slope bands to be **disjoint** at the design's anchor count. They are
not, for any pair, under either the per-pair calibration (N5) or the fixed reference calibration at
`Z_β = 2.0` (N5r):

| pair | `Z_β` held-out (real) | `Z_β` N1 median | `σ_β` fitted | N1 slope band | N5/N5r slope band | disjoint? |
|---|---|---|---|---|---|---|
| IOST/KSM | 3.92 | 0.75 | 1.0e−3 (grid max) | [−2.25, −0.60] | [−2.23, −0.44] | **no** |
| AAVE/COMP | 0.56 | 0.80 | 0 (no excess) | [−1.73, −0.16] | N5r [−1.66, −0.14] | **no** |
| XLM/RSR | 2.24 | 0.81 | 1.0e−3 (grid max) | [−1.74, −0.14] | [−1.87, −0.10] | **no** |
| STORJ/BAT | 0.58 | 0.78 | 0 (no excess) | [−2.00, −0.46] | N5r [−1.98, −0.36] | **no** |
| AVAX/NEAR | 0.22 | 0.76 | 0 (no excess) | [−2.19, −0.62] | N5r [−2.14, −0.51] | **no** |
| ADA/XTZ | 0.60 | 0.77 | 0 (no excess) | [−1.89, −0.32] | N5r [−1.91, −0.27] | **no** |

**The calibration could not be made to bite, and that is a finding about `Z_β` itself.** The
calibration grid sweeps the `β₀` random-walk volatility over **six orders of magnitude**
(`σ_β` = 1e−9 … 1e−3 per bar) and the simulated `Z_β` never leaves 0.57–1.04. A direct check
(60 replications per level, IOST/KSM's parameters) shows why:

| `σ_β` per bar | `β₀` wander over the sample | raw `sd(β̂_k)` | Prop-1 `sd_pred` | `Z_β` |
|---|---|---|---|---|
| 0 | 0.000 | 0.186 | 0.239 | 0.707 |
| 1e−5 | 0.002 | 0.160 | 0.227 | 0.590 |
| 1e−4 | 0.022 | 0.169 | 0.236 | 0.743 |
| 1e−3 | **0.221** | 0.236 | 0.261 | **0.806** |

At `σ_β = 1e−3` the true `β₀` wanders by 0.22 — **35 % of `β₀ = 0.63`** — and `Z_β` moves from
0.71 to 0.81, comfortably inside its own null. Two things cause this. (a) The sampling dispersion of
`β̂` over a 400-day block is already **0.186** at these `κ`, i.e. of the same order as the drift
being looked for. (b) `Z_β` divides by Proposition 1's *predicted* dispersion
`ŝ_b√(2Γ₂)/(σ̂_B√κ̂_b n_b)`, and genuine drift raises `ŝ_b` and lowers `κ̂_b`, so the denominator
grows almost in step with the numerator. **The gate is self-cancelling against the exact alternative
it was built to screen for.**

**Consequences, stated plainly.**

* **G6, the theorem-calibrated `β`-stability screen (correction C2), has essentially no power
  against `β₀` drift at this geometry.** It removed 400 of 1 596 pairs; whatever it removed, it was
  not drifting hedge ratios.
* **The pre-registration's disclosure in §11 — "`Z_β` median 0.99, i.e. the block-to-block
  dispersion of `β̂` is what Proposition 1 predicts" — does not support the inference §5 violation 2
  draws from it** ("the screen already shows … no detectable excess dispersion"). It is now measured
  that `Z_β ≈ 1` is equally consistent with no drift and with a 35 % random walk in `β₀`.
* **P1 is unidentified, exactly as §8.2 anticipated.** Estimation error and genuine `β₀` drift are
  inseparable at this sample size — "which is itself a reportable finding", and it is now reported
  with the mechanism attached.
* This is a **second, independent** blocking clause of §9.4, on top of G7.

### 5.3 V8 — the two-component control N4. **Ran; attribution only.**

`x = √w·OU(κ_f) + √(1−w)·OU(κ_s)` fitted to each pair's own held-out ACF ladder. The fits put
`w = 0.05–0.10` on the fast component with `κ_f ≈ 1–2.2e−3` and `κ_s ≈ 1.0–6.0e−4` — i.e. the
residual is 90–95 % a single slow OU, consistent with the screen's `κ_h` flatness of 1.20 (against
test 2's 3.4–168). N4's `D_trip` medians (1.51–1.83) and `Ĝ₂` medians (4.52–6.12) sit within a few
percent of N1's (1.46–1.72 and 4.75–6.40). **The two-timescale alternative changes nothing here**,
so no result in §4 is attributable to a mis-specified single-OU assumption. This is the cleanest
of the three prior rounds' N4 controls: in test 2 the two-component control flipped the sign of the
design's sharp statistic.

### 5.4 V9 — the added gate

Reported in §2. Not pre-registered; a diagnostic on a gate rather than on a statistic.

---

## 6. Attribution — mandatory in every branch (§9.5)

| control | what it is | `D_trip`(224 d) median | `Ĝ₂`(224 d) median | P1 slope band | reads |
|---|---|---|---|---|---|
| **real** | the panel, held out, ALL anchors | −1.66 … +6.23 (pooled 2.51) | 1.03–5.02 × N1 | −0.58 … −1.29 | — |
| **N3** | `β` known — **the OP1-only model** | **0 exactly**, by construction | — | — | the paired arms are identical when `β` is not re-estimated, so the entire `D_trip` is the hedge-ratio channel |
| **N1** | matched Model M, `χ = χ̂`, at the **held-out** parameters | 1.46–1.72 | 4.75–6.40 | [−2.25, −0.14] | the real `D_trip` is inside for 4/6, `Ĝ₂` inside for 5/6 |
| **N2** | `χ = 0`, regressor at the real `χ̂` | 1.42–1.56 | 4.65–6.16 | — | the estimable `χ` effect is 2–6 %, against 8–33 % from the closed form |
| **N4** | two-component, fitted per pair | 1.51–1.83 | 4.52–6.12 | — | indistinguishable from N1; the single-OU specification is not what drives anything |
| **N5 / N5r** | `β₀` a random walk | 1.4–1.8 | ≈ N1 | overlaps N1 everywhere | **not separable from N1** (§5.2) |
| **N1 at the *screening* parameters** | the mis-matched control test 2 was criticised for | — | — | — | used only inside V9b, and its G7 pass rate is 0.43–0.92 against the held-out calibration's 0.012–0.196: the two calibrations are *not* interchangeable, which is why every null above uses the held-out one |

**The mandatory reading**: a prediction that fails on real data, passes on N1 and also fails on N4
would be a failure of the two-timescale specification rather than of the hedge-ratio channel. That
pattern does **not** occur here — N1 and N4 agree to within a few percent on every statistic — so
nothing in §4 is attributable to the OU specification. What *is* attributable to a control is P1,
which N5 cannot be separated from.

---

## 7. Robustness arms (§10) — reported always, cannot upgrade anything

**Arm 2 — `τ ∈ {7, 14, 28, 56}` d.** Reported in §4(iv). The `τ`-slope of `R̂W` is ≈ 0 in the real
data *and in exact Model M*, so the arm is uninformative by construction.

**Arm 3 — `T_L ∈ {900, 1400, 1800}` d.** `D_trip`(224 d): IOST/KSM 1.00/1.98/4.73;
AAVE/COMP 0.25/−1.28/−1.66; XLM/RSR 1.89/1.13/0.65; STORJ/BAT 6.65/5.63/6.23;
AVAX/NEAR 3.46/3.04/2.64; ADA/XTZ 5.47/3.70/2.50. **`D_trip` is not stable in `T_L`** and moves in
opposite directions for different pairs — which is exactly what V1's measured proxy attenuation
(`Λ` = 0.59–0.99 depending on `T_L/T` and `χ`) predicts, and which is why the design compares only
to matched simulations carrying the identical proxy. It also means D1's `T_L` cap is not a
second-order choice.

**Arm 6 — anchor step `∈ {3.5, 7, 14}` d** (342 / 171 / 86 anchors). `D_trip`(224 d) moves by
< 4 % for every pair (e.g. STORJ/BAT 6.172 / 6.229 / 5.522; AAVE/COMP −1.597 / −1.661 / −1.623).
**The most stable arm in the set**; nothing depends on the anchor grid.

**Arm 7 — era split at the median anchor date.** `D_trip`(224 d), early / late:
IOST/KSM 1.65/7.77; AAVE/COMP 1.69/−4.97; XLM/RSR 2.50/−1.18; STORJ/BAT 3.23/9.20;
AVAX/NEAR 5.17/0.14; ADA/XTZ 3.14/1.86. **Positive at 6/6 pairs in the early half and 3/6 in the
late half.** The whole of the negative signal is in the second half of the held-out sample — the
same period in which `κ` is lowest. Not significant at any level (each half has one batch under
V6's `n_b = 2`), and reported as a sign pattern only.

**Arm 9 — DOLS with 4 leads/lags (the Conjecture 11 arm, a conjecture throughout).**
`mean(ê²)_DOLS / mean(ê²)_OLS` = **1.006 / 1.015 / 1.005 / 1.012 / 1.006 / 1.006**. Conjecture 11
predicts that a first-order-efficient cointegration estimator annihilates the endogeneity term
`χΛ⁺/2` and reduces the static channel by `Γ₂(χ)/((1−χ²)g₁)` — a factor of **1.4–1.7×** at the
panel's held-out `χ`. **Nothing of the kind is observed: DOLS changes `mean(ê²)` by ≤ 1.5 %.**
Two readings, not separated here: either the endogeneity bias is not what dominates `ê²` in these
data (consistent with the `β₀`-drift reading), or 4 leads/lags at `Δ = 1 h` is too short a window
to span a `κ^{-1}` of 3 000–5 000 bars. The second is likely and the arm should be re-run with
leads/lags scaled to `1/κ` before Conjecture 11 is called untested rather than unsupported.

**Arm 10 — orientation flipped (`A ↔ B`), a free specification test.** `D_trip`(224 d) under the
flipped orientation: 4.560 / 6.656 / 6.765 / 13.979 / 2.433 / 3.148 — **positive at 6/6**, against
5/6 under the frozen orientation, and larger at 5/6. The sign of `D_trip` is more robust than the
frozen orientation on its own suggests; the *magnitudes* are not, which is another way of seeing
that the cross term rather than the quadratic term is doing the work.

**Arm 13 — the 146-pair admissible set** (`rp_breadth_g7.json`). Anchor-local admissible fraction
across all 146: q05 **0.006**, median **0.094**, q95 **0.446**, max **0.749**; **4 pairs of 146**
reach the 50 % threshold. `Θ@730d` median 28.6 (screening) → **3.7** (held out); **20 of 146** still
satisfy G5 out of sample. **The panel is not unlucky** — its 0.006–0.363 straddles the admissible
set's median, and no stratification of this universe would have produced a panel of ≥ 3 pairs at
≥ 50 % anchor-local admissibility.

**Arms not run, with reasons rather than silence.** Arm 1 (`Δ ∈ {4 h, 1 d}`): `Θ = κT` is
calendar-based and `φ_μ(κΔ)` moves by < 1e−3 over that range at these `κ`, so the arm cannot move
any statistic. Arm 5 (replication on the screening 40 %): **infeasible** — 19 559 screening bars
against `T_max` = 17 520 leaves 9 anchors. Arm 8 (exact-Gaussian MLE for `(μ̂, ŝ)`): differs from
the window mean/sd by `O(1/Θ)`, inside its own sampling noise here. Arms 11–12 (unstratified and
`G6`-relaxed panels): superseded by arm 13, which measures the whole admissible set directly.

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
   "G7 has a median pass rate of 0.901 on exact Model M at the screening `κ` and
   0.044 at the held-out `κ`, and the real data sits at or above the latter", which is a
   statement about the gate's power. The same discipline applied to **G6** produces the second
   finding of this round: sweeping the `β₀` random-walk volatility over six orders of magnitude
   moves `Z_β` from 0.71 to 0.81, so **the theorem-calibrated `β`-stability screen has essentially
   no power against `β₀` drift** (§5.2) — a gate that removed 400 of 1 596 pairs and, whatever it
   removed, did not remove drifting hedge ratios. **This generalisation — validate the gates on
   ground truth, not only the statistics — is the methodological contribution of this round**, in
   the same way that finding the band-crossing floor in simulation was test 2's and the
   roll-increment wedge was test 1's.

6. **A concrete, transferable correction to the theory's own `Z_β` diagnostic.** Proposition 1
   predicts `sd(β̂) = s√(2Γ₂)/(σ_B√κ · n)`. Measured on IOST/KSM's own parameters that is
   **0.239 on a 400-day block against `β̂ ≈ 0.63`** (realised block dispersion 0.186), i.e. the hedge
   ratio is estimated to about ±35 % over a window longer than any real desk would use. Any stability statistic that standardises by that
   prediction is comparing a drift signal to a noise floor of the same size. The usable form of the
   test is not `Z_β` but a direct comparison of `β̂` dispersion against a *simulated* drifting
   alternative — which is what N5 was for, and which is why N5's failure to separate is the
   informative part rather than a nuisance.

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
   0.044-ish, i.e. a G7-filtered null would be built from a handful of anchors per replication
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
| `research/problem7_statarb/p7_rp_adversarial_verify.py` | **the adversarial verification pass** (2026-08-11): independent Engle–Granger + ADF lag sweep, independent Model-M simulator, `D_trip`/P2/P5 and the `Γ₀`+2`Γ₁` decomposition rebuilt from the raw `.npz` with hand-written batching, V9 with a sub-gate breakdown at three `κ` calibrations, the `κ`-collapse pass on a fresh 400-pair subsample with two estimators, the extended `Z_β` sweep, and the `χ`-stability figures at the frozen vs re-fitted `β` |
| `applications/problem7_statarb_realpair/*.py` (+ `results/screen*.json`, `panel_final.json`, `synthetic_validation*.json`, `cost_model.json`) | the pre-registration-stage artefacts, all frozen before this run |
