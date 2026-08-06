# Results — testing the OU break-even data-span theorem on real data

*Branch `applications/problem7-statarb-test`. Run 2026-08-06, seed `20260807`.*

**Pre-registration:** `applications/problem7_statarb_test_preregistration.md`, frozen at commit
`5ef1c7c` **before** any profitability quantity was computed on any subsample.
**Theorem under test:** `notes/problem7_statistical_arbitrage/attempt1.md` (Theorems 1–4,
Corollaries 5–7), adversarially verified 2026-08-06 — not re-derived and not questioned here.
**Scripts:** `research/problem7_statarb/p7_realtest_*.py`.
**Raw output:** `applications/problem7_statarb/results/*.json`, `*.npz`, `*.log`.

> **ADVERSARIALLY VERIFIED 2026-08-06 — VERDICT: DOWNGRADED.** Every number in this document
> reproduces, including from code that shares nothing with the run (§10 below), and the
> committed null draws are bit-identical to a re-run from the frozen seed. But three findings
> materially weaken the headline and one of them reverses the central attribution:
> **(A)** the series that generates PnL is *not* the series the stationarity gate was applied
> to, and it fails to reject a unit root in all four instruments — the monthly contract-handover
> increment that the primary PnL rule **deletes** carries 124 % of HO's, 93 % of RB's and 55 %
> of NG's measured mean reversion (and only 7 % of CL's, the one instrument that makes money),
> so the failure is not attributable to "the univariate spread dynamics";
> **(B)** the pre-registered REFUTING criterion fires only because the N1 batch construction
> silently discards the most recent third of CL's anchors — with every anchor used it fires at
> 0 of 8, and the mechanically correct verdict becomes **AMBIGUOUS**;
> **(C)** against the pre-registration's own *primary* null the result is not significantly
> below the martingale placebo either (pooled p = 0.16–0.23), and 91 % of the pooled statistic
> is one instrument. Full detail, and what survives untouched, in **§10**. Independent rebuild:
> `research/problem7_statarb/p7_realtest_adversarial_verify.py`.

---

## 0. What was run

Exactly the frozen design: `b = c2 − c1` for CL, HO, RB, NG (EIA/NYMEX daily settlements),
held-out last 60 % of each series, `T ∈ {40,63,100,160,250,400,630,1000}` trading days,
`τ = 504`, anchors every 21 days, **564 pooled anchors** (CL 211, HO 145, NG 146, RB 62 — the
pre-registered counts, reproduced exactly). Estimator = window mean and sd. Policy frozen at the
anchor. Handover: `Δb` zeroed, roll cost charged. Terminal position force-liquidated. Costs from
the published §6 table. N2 = 999 stratified increment permutations at all four cost arms;
N3 = 999 parametric-OU paths; N1 = non-overlapping batch-means Student-`t`.

The §6 cost table reproduced to every printed digit (`c` = 0.0531 / 0.0973 / 0.0317 / 0.0125,
`𝒜` = 1.087 / 1.134 / 1.061 / 1.032, predicted `T*(10 %)` = 484 / 355 / 124 / 210 days,
predicted `share_s` = 0.020 / 0.030 / 0.014 / 0.008).

### Pre-flight verification (`p7_realtest_selfcheck.py`, `p7_realtest_crosscheck.py`)

| check | result |
|---|---|
| screening constants (`s`, `κ_eff`, `κ_lag1`, all four Bartlett bandwidths) read from the committed `screen3_results.json`, never re-typed | exact match; `s` and half-lives agree with the pre-registration table to ≤ 1.4e-3 relative |
| anchor counts | CL 211, HO 145, NG 146, RB 62 → **564**, as pre-registered |
| `run_grid_custom('moment','carry')` vs the frozen `engine.run_grid(fit_moment)` | **bit-identical** (max abs diff 0.00e+00) |
| N2 stratified permutation preserves the handover and non-handover increment multisets | True / True |
| centring the series (numerical conditioning for the O(1) prefix-sum fits) | no-op: max relative difference vs the raw series **7.1e-16** |
| **independent re-implementation**: naive Python-loop backtest + `erfi`-based root for `a*`, on 384 real (anchor, span) cells | max band difference **1.9e-13**, max PnL difference **2.3e-14** |
| Theorem 4 self-protection `2H > c̃` | held in **every** cell checked; realised `H/c̃` ranges 2.7–16.2 |
| AR(1)-with-handover-exclusion prefix fit vs direct OLS (robustness arm 9.2) | max `|ρ̂| ` difference **1.6e-12** |

The cross-check matters because the entire result turns on the sign of a backtest. A
from-scratch loop implementation, written from the pre-registration text and sharing no code with
`engine.py`, reproduces it to 2e-14.

### Deviations from the frozen spec, and why

Six, all forced, all disclosed here rather than absorbed.

* **D1 — N1's frozen block is undefined for RB.** §8b fixes N1 at "block = 72 anchors, `n_b = 2`
  per instrument", and §7 assumes "8 batches for the pooled statistic". But §4's own anchor counts
  give RB **62** anchors, so `62 // 72 = 0` batches: the frozen construction does not exist for
  RB, and the pooled statistic would have 6 batches from three instruments, not 8 from four. Both
  are reported. The headline N1 uses `block = min(72, n_anchors // 2)` per instrument (CL/HO/NG →
  72; RB → 31), which delivers exactly `n_b = 2` everywhere and the intended 8 pooled batches —
  the construction §8b validated (two non-overlapping halves) applied to the sample that exists.
  The frozen block-72 and secondary block-48 variants are in `primary_results.json` under
  `N1.block72` / `N1.block48`. **The verdict is the same under both** (§3(i)).
* **D2 — how to batch a median-of-ratios.** §7 says P3's pooled statistic is the median of the
  four `â/â_pred` ratios and that its N1 90 % CI decides the test, but does not say how a median
  of ratios is batched. Implemented as: one `â/â_pred` per (instrument, batch) → 8 values →
  `mean ± t_{0.95,7}·se`. The point estimate remains the frozen median of the four full-sample
  ratios. Flagged: a *level*-validated construction applied to a ratio-of-fits, which §8b
  explicitly did not validate.
* **D3 — N2 permutations are drawn per instrument.** §7's N2 text is per-instrument ("the
  instrument's entire series is rebuilt"), and instruments have different lengths and calendars,
  so a jointly-aligned permutation is not defined. Consequence: the *pooled* N2 null does not
  carry cross-sectional dependence and is therefore anti-conservative for the pooled statistic.
  Mitigation is the structural one §7 already used for N1 — the decision rule requires ≥ 3 of 4
  instruments individually, where the permutation null is exactly right.
* **D4 — N3 at the primary cost arm only.** N3 is attribution, not significance; N2 was run at
  all four arms as specified.
* **D5 — cost for the `log(c2/c1)` robustness arm.** §6 gives `c̃` in dollars only. Used
  `c̃_log = c̃ / (screening-period mean of c1)` — one exchange price increment expressed in log
  units at the screening-period price level. A fixed constant, no look-ahead.
* **D6 — "2020 excluded" arm.** Implemented as dropping every anchor whose 504-day evaluation
  window contains any 2020 date.

Nothing else changed. No statistic was altered after seeing a result; `p7_realtest_restats.py`
recomputes every number from the saved null draws, so the committed JSON is the output of the
committed code.

---

## 1. Verdict

**REFUTING**, on the first of the two pre-registered refutation branches — and, in the
pre-registration's own words (§7, §11), *"of the applicability, not the theorem"*.

Pooled `ρ̄(T) ≤ 0` at **8 of 8** training spans, with the N1 90 % interval excluding positive
values at **8 of 8** (criterion: ≥ 5 of 8). This holds under the frozen block-72 construction
(CL/HO/NG; upper limits −0.0005 to −0.0019) *and* under the D1 halves construction that gives all
four instruments `n_b = 2` (upper limits −0.0007 to −0.0020). Three of the four instruments lose
money at every span; only CL makes any.

The pre-registration's attribution machinery then does its job. The *identical* pipeline run on
parametric-OU paths matched to the *same four instruments* (N3, 999 draws) is positive at every
span in **999/999** draws and reproduces the shape of the pre-registration's independently
computed synthetic V1 curve. So `τ = 504`, the forced terminal liquidation, the overlapping
anchors, the monthly handover accounting, the published cost model and the estimator are all
exonerated **by construction, not by argument**. What is left is the OU specification.

---

## 2. The realised rate

`ρ̂(T)` = mean over anchors of `PnL/τ`, divided by the instrument's *screening-period* stationary
sd (a fixed constant, no look-ahead) — units are stationary sd per trading day.

| series | 40 | 63 | 100 | 160 | 250 | 400 | 630 | 1000 |
|---|---|---|---|---|---|---|---|---|
| CL | +0.00063 | +0.00107 | +0.00191 | +0.00181 | +0.00183 | +0.00161 | +0.00267 | +0.00450 |
| HO | −0.01989 | −0.01967 | −0.01990 | −0.02034 | −0.02083 | −0.02163 | −0.02265 | −0.02307 |
| RB | −0.00213 | −0.00191 | −0.00164 | −0.00264 | −0.00385 | −0.00386 | −0.00359 | −0.00391 |
| NG | −0.00181 | −0.00202 | −0.00207 | −0.00227 | −0.00250 | −0.00239 | −0.00248 | −0.00275 |
| **pooled** | **−0.00580** | **−0.00563** | **−0.00542** | **−0.00586** | **−0.00633** | **−0.00657** | **−0.00651** | **−0.00631** |
| N3 OU median | +0.02419 | +0.02530 | +0.02645 | +0.02751 | +0.02849 | +0.02931 | +0.02976 | +0.03014 |
| N3 OU 5 % | +0.02196 | +0.02282 | +0.02394 | +0.02484 | +0.02546 | +0.02616 | +0.02656 | +0.02687 |
| N2 placebo mean | −0.00084 | −0.00077 | −0.00068 | −0.00053 | −0.00026 | +0.00013 | +0.00075 | +0.00152 |

Two rows are worth reading twice. **N3 OU median** is what this exact pipeline produces when the
spread really is an OU calibrated to that instrument: positive everywhere, rising in `T`.
**pooled** is what it produces on the real spread: negative everywhere, and not rising. The real
curve sits at **−0.16 to −0.19 × the oracle rate**; the N3 curve at **+0.69 to +0.86 ×**.

The pooled figure is dominated by HO, whose screening sd is small relative to its realised loss.
Re-scaling each instrument by its *held-out* sd instead (descriptive only — the held-out period is
1.0–2.5× more volatile) changes the pooling weights but not a single sign: pooled becomes
−0.00286 … −0.00340 across the grid.

---

## 3. Prediction by prediction

### (i) Self-protection — the realised rate is strictly positive at every finite span

**FAILS on the data; PASSES on the OU control.**

| series | `T` with `ρ̂ > 0` | N2 Holm rejections /8 | raw N2 p at `T` = 40 / 250 / 1000 |
|---|---|---|---|
| CL | 8/8 | 0/8 | 0.479 / 0.479 / 0.514 |
| HO | 0/8 | 0/8 | 0.974 / 0.970 / 0.983 |
| RB | 0/8 | 0/8 | 0.684 / 0.811 / 0.781 |
| NG | 0/8 | 0/8 | 0.734 / 0.787 / 0.812 |
| **pooled** | **0/8** | **0/8** | 0.782 / 0.810 / 0.842 |

The placebo's own size, measured leave-one-out on the same 999 permutations, is **0.049** against
a nominal 0.05 at every span — the null is correctly calibrated, so the non-rejections are real
non-rejections. Per-instrument N1 intervals exclude positive values at all 8 spans for HO; CL, RB
and NG have intervals straddling zero (`n_b = 2`, wide by construction, as pre-registered).

The mechanism the theorem guarantees is present and was verified directly: `2H > c̃` held in every
one of the 384 cross-checked (anchor, span) cells, with `H/c̃` between **2.7 and 16.2**. The
plug-in band never closes inside the round-trip cost. It simply does not matter, because **the
losses are not cost losses**. Gross, pre-cost PnL per 504-day window at `T = 1000`:

| inst | gross | total cost | trades/yr | frac. of time in market |
|---|---|---|---|---|
| CL | **+1.5370** | 0.4098 | 1.4 | 0.981 |
| HO | **−0.2273** | 0.0300 | 0.7 | 0.958 |
| RB | **−0.0985** | 0.0351 | 1.9 | 0.965 |
| NG | **−0.2432** | 0.0481 | 2.7 | 0.988 |

Gross PnL is negative at *every* span for HO, RB and NG. **A trader paying zero cost loses on
three of the four instruments.** That eliminates Remark 4.1 (planning with an under-estimated
`c̃`) as well — the only mechanism in the theory that can flip the sign of the edge rather than
merely shrink it.

### (ii) The rate rises toward the oracle as `1/(κT)`

**FAILS**, but *not* significantly enough to trigger the second REFUTING branch.

| series | slope | intercept `P̂` | `â` (d) | N2 p(slope < 0) | SSE winner |
|---|---|---|---|---|---|
| CL | −0.09999 | +0.002832 | 35.3 | 0.512 | `−ln T` |
| HO | +0.11794 | −0.021972 | 5.4 | 0.769 | `−ln T` |
| RB | +0.08822 | −0.003670 | 24.0 | 0.791 | `−ln T` |
| NG | +0.03317 | −0.002559 | 13.0 | 0.699 | `−ln T` |
| **pooled** | **+0.03483** | **−0.006342** | 5.5 | 0.718 | `−ln T` |

The pooled slope is **positive** — more training data makes the realised rate *worse* — and it is
negative only for CL. Under true OU the slope is negative in **999/999** N3 draws (and 400/400 in
the pre-registration's V4), so the direction carries information.

It does not trigger the REFUTING branch because the N2 placebo p for a *positive* slope is
**0.283**. That is the pre-registration being right about its own null. **On the
increment-permuted placebo — same increment law, no mean reversion at all — the fitted slope is
negative in 66.5 % of runs** (5/50/95 % quantiles −0.407 / −0.062 / +0.290). The reason is
Lemma 9's: on a martingale spread `E[PnL] = −(c̃/2)E[units]`, and a longer training window
inflates `ŝ` (a random walk's sample sd grows with the window), which widens the band, which cuts
the trade count, which shrinks the bleed. The placebo mean rate in §2 shows exactly this: −0.00084
at `T = 40` rising to +0.00152 at `T = 1000`. **So "realised rate improves with training span" is
not diagnostic of mean reversion.** Tested against zero instead of against the placebo, this
finding would have been read backwards.

P2b decides nothing, as pre-registered. `−ln T` wins on the real pooled curve (SSE ratios: `1/T`
1.52, `1/√T` 1.16, `1/T²` 2.12). Under *true OU at this sample size* the N3 winner counts are
`1/√T` 516, `−ln T` 334, `1/T` 140, `1/T²` 9 out of 999 — the real winner is squarely inside the
true-OU envelope, and `1/T²` (the one outcome §7 designated as evidence) did not occur.

### (iii) The break-even span `κT*(δ) = 𝒜(c)/δ`

**VACUOUS as posed, not failed.** `â = −β̂/P̂` is a break-even span only when the fitted asymptote
`P̂` is positive. It is negative for HO, RB and NG, so the ratio `â/â_pred` is arithmetic without
content there.

| inst | `c` | `𝒜(c)` | `κ_eff` | `â_pred` (d) | `â` (d) | ratio | `P̂`/oracle |
|---|---|---|---|---|---|---|---|
| CL | 0.0531 | 1.087 | 0.0224 | 48.4 | 35.3 | 0.729 | **+0.174** |
| HO | 0.0973 | 1.134 | 0.0319 | 35.5 | 5.4 | 0.151 | **−0.995** |
| RB | 0.0317 | 1.061 | 0.0856 | 12.4 | 24.0 | 1.940 | **−0.057** |
| NG | 0.0125 | 1.032 | 0.0491 | 21.0 | 13.0 | 0.616 | **−0.068** |

The pooled median ratio (0.673) formally sits at the edge of the pre-registered band [0.33, 0.66]
and its N1 interval, **[−9.25, +2.38]**, formally intersects it — but that interval is a
ratio-of-fits at `n_b = 8` and is uninformative by inspection. The `κ_eff`-bandwidth arm moves the
same pooled median across **0.589 / 0.673 / 0.824 / 1.117** (bandwidths 500/250/126/63), a range
that spans the whole band. **P3 is recorded as uninformative.** The pre-registration anticipated
non-independence from P2a but not the decisive problem: a *negative* asymptote.

The honest version of the same comparison is the last column: the fitted asymptote as a fraction
of the oracle rate. The theorem says it should approach +1 from below. It is +0.17 for CL and
between −0.06 and −1.00 for the rest.

### (iv) At least 81.9 % of the shortfall comes from `μ̂`, at most 18.1 % from `ŝ`

**FAILS on the data; PASSES on the OU control** — and this is the most interesting failure.

| series | `Δ_μ(100)` | `Δ_s(100)` | `Δ_μ − Δ_s` | N2 p(diff > 0) |
|---|---|---|---|---|
| CL | +0.00136 | +0.00070 | +0.00066 | 0.601 |
| HO | −0.00252 | −0.00135 | −0.00117 | 0.662 |
| RB | −0.00214 | +0.00014 | −0.00228 | 0.766 |
| NG | −0.00049 | +0.00022 | −0.00071 | 0.670 |
| **pooled** | **−0.00095** | **−0.00007** | **−0.00087** | **0.717** |

Pooled `Δ_μ − Δ_s` is **negative**, against **999/1000** of N3 draws positive and the
pre-registration's V4b power of 99.7 %. Averaged over `T ∈ {63,100,160}` it is −0.00079 (p =
0.714). The N1 interval on the difference is [−0.00199, +0.00003].

But look at `Δ_μ` itself: it is *negative* for HO, RB and NG, and negative at every `T < 400`
pooled. `Δ_μ(T) = R̂(ref) − R̂(μ̂ from T)` is a *shortfall* only if using more data helps. Here,
estimating the spread's **mean** from 100 days beats estimating it from 1000 days.

That is not an estimation-variance effect; it is the signature of a **drifting level**. It is also
the empirical shadow of attempt1's own open item 3 — a trader who re-estimates on a rolling window
sits outside the frozen-policy minimax class of §8 and should do strictly better. On these
instruments "strictly better" is the difference between losing and losing less.

`share_s` = 0.070 against a theoretical 0.020; per §8/V4 it is unidentified at this sample size
and is excluded from the decision rule, as pre-registered.

---

## 4. Decision rule, evaluated mechanically

```
CONFIRMING requires all of:
  P1 pooled Holm rejections >= 6/8 ......................... False  (0/8)
  P1 rejects in >= 3 of 4 instruments ...................... False  (0/4)
  P2a pooled slope < 0 with N2 p < 0.05 .................... False  (+0.0348, p = 0.718)
  P4 pooled diff > 0 with N2 p < 0.05 ...................... False  (-0.00087, p = 0.717)

REFUTING requires either:
  rho_bar <= 0 with N1 excluding positive at >= 5/8 ........ TRUE   (8/8 and 8/8)
  P2a pooled slope > 0 with N2 p < 0.05 .................... False  (p = 0.283)

VERDICT: REFUTING
```

---

## 5. Attribution — mandatory in every branch (§7)

### 5.1 The OU control passes everything the data fails

| | 40 | 100 | 250 | 1000 |
|---|---|---|---|---|
| N3 median `ρ̄` / oracle | 0.691 | 0.755 | 0.814 | 0.861 |
| pre-registration V1 (synthetic) | 0.663 | 0.782 | 0.876 | 0.942 |
| **real `ρ̄` / oracle** | **−0.166** | **−0.155** | **−0.181** | **−0.180** |

| inst | N3 5 % / 50 % / 95 % at `T = 1000` | real | oracle |
|---|---|---|---|
| CL | +0.01005 / +0.01313 / +0.01652 | +0.00450 | 0.01629 |
| HO | +0.01293 / +0.01727 / +0.02197 | **−0.02307** | 0.02207 |
| RB | +0.04564 / +0.05632 / +0.06906 | **−0.00391** | 0.06390 |
| NG | +0.02811 / +0.03376 / +0.03952 | **−0.00275** | 0.03779 |

The N3 band is not a formality: it is the same estimator, the same `τ`, the same anchors, the same
handover calendar and roll costs, the same published `c̃`, on a series that differs from the real
one *only* in being an actual OU. It reproduces the shape of the pre-registration's independently
computed synthetic V1 curve, running a few points below it at the longer spans — as it should,
since N3 also pays the monthly roll cost that the synthetic V1 did not. For HO, RB and NG the real
value is not merely below the 5 % quantile of the OU band, it is on the other side of zero.

**A prediction that fails on real data and succeeds on N3 is a failure of the OU specification** —
that is the pre-registration's own attribution rule, written before the data were touched.

The OU band's positivity does not depend on which reversion speed it is matched to (200 paths
each, pooled median `ρ̄`):

| `κ` used | `ρ̄(T=40)` | `ρ̄(T=1000)` | frac. of draws positive (min over `T`) |
|---|---|---|---|
| `κ_lag1` | +0.0334 | +0.0412 | 1.000 |
| `κ_eff` bw 63 | +0.0291 | +0.0362 | 1.000 |
| `κ_eff` bw 126 | +0.0219 | +0.0279 | 1.000 |
| `κ_eff` bw 250 (pre-registered) | +0.0242 | +0.0301 | 1.000 |
| `κ_eff` bw 500 | +0.0207 | +0.0264 | 1.000 |

This matters because `κ_eff` for RB (0.0856/day) is inflated by the annual seasonality the
pre-registration deliberately declined to remove (declared violation #2; RB's month-dummy `R²` is
0.69 on the screening sample and 0.75 on the hold-out), while its `κ_lag1` is 0.0423. The
conclusion is the same either way.

### 5.2 The mechanism: the band is crossed an order of magnitude too rarely

| inst | `a*` | OU reversals per `τ` (`κ_eff`) | OU reversals per `τ` (`κ_lag1`) | **observed** | ratio (eff / lag1) |
|---|---|---|---|---|---|
| CL | 0.436 | 10.0 | 44.3 | **2.7** | 0.273 / 0.062 |
| HO | 0.537 | 11.4 | 17.7 | **1.3** | 0.116 / 0.074 |
| RB | 0.366 | 46.0 | 22.8 | **3.7** | 0.081 / 0.163 |
| NG | 0.267 | 36.5 | 49.3 | **5.5** | 0.150 / 0.111 |

This is the sharpest single diagnostic in the test. The theorem's `R` is an **ergodic long-run
rate**, assembled from many completed half-cycles. An OU with these instruments' matched reversion
speed would cross the Bertram band 10–49 times per 504-day evaluation window (Lemma 1:
`E[cycle] = 2√(2π)G(a*)/κ`). The real spreads cross it **1.3 to 5.5 times** — a ratio of
0.06–0.27, whichever `κ` is used. The policy is consequently in the market 96–99 % of the time
holding an essentially static position, flipping 0.7–2.7 times a year, so realised PnL is
dominated by the *level drift* of the spread over two years rather than by the cycle the theorem
describes. It is the unfinished trade that decides the result — and pricing that unfinished trade
is exactly what the pre-registration's forced-liquidation rule was introduced to do, precisely so
that prediction (i) would not be vacuous.

The underlying structure was measured *in advance*, on the screening sample, and it is the
two-timescale problem. `κ_h := −ln ACF(h)/h`, screening sample:

| inst | `h`=1 | 2 | 5 | 10 | 21 | 42 | 63 | flatness |
|---|---|---|---|---|---|---|---|---|
| CL | 0.0998 | 0.0777 | 0.0491 | 0.0297 | 0.0197 | 0.0169 | 0.0160 | 6.23 |
| HO | 0.0497 | 0.0442 | 0.0362 | 0.0318 | 0.0218 | 0.0198 | 0.0215 | 2.51 |
| RB | 0.0475 | 0.0458 | 0.0431 | 0.0433 | 0.0454 | 0.0348 | 0.0401 | **1.36** |
| NG | 0.0665 | 0.0585 | 0.0492 | 0.0449 | 0.0328 | 0.0424 | — | 2.03 |

An OU has one `κ`. The band half-width is sized from the **full-sample sd**, i.e. from the slow
component; the fast component supplies the lag-1 reversion that makes the ADF test reject at
`p ≤ 1e-4`. So a decisive stationarity rejection on the level coexists with near-random-walk
behaviour *at the scale where the policy actually trades*. RB is the instructive case: its `κ_h`
is genuinely flat (1.36 screening, 1.48 hold-out — the best of the four, and it stayed flat out of
sample), and it still loses.

### 5.3 The OU MLE itself says these spreads are not mean-reverting at the required span

Theorem 1 (`s`-sufficiency) and Lemma 2 together say the choice between the sample sd and the
exact Gaussian AR(1) MLE is immaterial: *"the sample variance has exactly the same first-order
variance as the MLE at every `Δ`, so the theorem is insensitive to which of the two the trader
uses."* Robustness arm 9.2 swaps one for the other, and on these instruments it changes the sign
of the pooled result — so the premise is worth measuring. Verified against a direct OLS to `1e-12`
before being believed:

| inst | `T` | median `ŝ_MLE/ŝ_sample` | frac. of windows with `ρ̂ ≥ 1` | `ρ̂` 5 / 50 / 95 % |
|---|---|---|---|---|
| CL | 100 | 1.31 | 0.213 | 0.838 / 0.962 / 1.084 |
| CL | 1000 | **1 124** | **0.502** | 0.275 / **1.0001** / 1.012 |
| HO | 100 | 1.25 | 0.248 | 0.842 / 0.956 / 1.078 |
| HO | 1000 | **1 608** | **0.814** | 0.975 / **1.0155** / 1.065 |
| RB | 100 | 0.89 | 0.306 | 0.945 / 0.985 / 1.141 |
| RB | 1000 | 2.08 | 0.065 | 0.987 / 0.997 / 1.004 |
| NG | 100 | 1.24 | 0.288 | 0.908 / 0.980 / 1.028 |
| NG | 1000 | 1.41 | 0.096 | 0.955 / 0.990 / 1.007 |

**On half of CL's and four fifths of HO's 1000-day training windows, the exact Gaussian OU MLE
returns `ρ̂ ≥ 1` — an explosive fit.** The implied `ŝ = v̂_inn/√(1−ρ̂²)` then blows up by three
orders of magnitude, the plug-in band `ŝ·a*(c̃/ŝ)` becomes effectively infinite, and the arm-9.2
"profit" is the policy declining to trade at all.

That is not a confirmation of anything; it is the sharpest available statement of the failure. The
estimator the theorem is built around, applied to exactly the training windows the theorem tells
the trader to use, reports **no mean reversion**. It coexists with an ADF rejection at `p ≤ 1e-4`
on the screening sample because the two measure different things: the ADF statistic uses
1 858–3 943 observations *including* the monthly handover jumps, while `ρ̂` here is a 1 000-day
regression with handover pairs dropped — the estimate a position holder would actually form.

### 5.4 The fidelity ranking has no predictive power here

Pre-registered ranking (most OU-faithful first): **NG ≺ HO ≺ CL ≺ RB**.

| rank | inst | `κ` flatness (screen / hold-out) | `ρ̂(T=1000)` | `â/â_pred` |
|---|---|---|---|---|
| 1 | NG | 2.03 / 1.79 | −0.00275 | 0.616 |
| 2 | HO | 2.51 / 3.57 | −0.02307 | 0.151 |
| 3 | CL | 6.23 / 19.30 | **+0.00450** | 0.729 |
| 4 | RB | 1.36 / 1.48 | −0.00391 | 1.940 |

CL — ranked third, with the *worst* `κ`-flatness of the four in both samples — is the only
instrument that makes money, has the only negative slope, and the only positive fitted asymptote.
With `n = 4` this read-out has no power; it is reported because it was pre-registered, and it is
not interpreted.

### 5.5 Is it one episode or a persistent bleed?

| inst | mean `ρ̂` | median `ρ̂` | frac. anchors > 0 | mean excl. worst 10 % | share of total from worst 5 | worst window start |
|---|---|---|---|---|---|---|
| CL | +0.00450 | +0.00490 | 0.61 | +0.01013 | −0.34 | 2007-02-01 |
| HO | −0.02307 | −0.00960 | **0.17** | −0.01774 | +0.12 | 2020-11-18 |
| RB | −0.00391 | −0.00356 | 0.35 | −0.00291 | +0.28 | 2021-07-01 |
| NG | −0.00275 | −0.00047 | 0.42 | −0.00121 | +0.24 | 2020-11-18 |

HO's loss is broad-based: the median anchor loses, only **17 %** of its 145 anchors are positive,
and trimming the worst 10 % of anchors still leaves −0.0177. NG's is concentrated in 2020–2022
(its median anchor is near zero). CL's profit is broad across 2009–2022 — its *worst* years are
2004–2008 — and its single best window starts 2020-04-01, the negative-settlement blow-out, whose
collapse back is a genuine, large mean-reversion capture.

---

## 6. Robustness arms (§9) — reported always, cannot upgrade the verdict

| arm | `T` with `ρ̄>0` | slope | `ρ̄(40)` | `ρ̄(1000)` |
|---|---|---|---|---|
| primary reference | 0/8 | +0.0348 | −0.00580 | −0.00631 |
| 9.1 `τ = 252` | 0/8 | +0.0152 | −0.00563 | −0.00556 |
| 9.1 `τ = 756` | 0/8 | +0.0370 | −0.00504 | −0.00564 |
| **9.2 AR(1) MLE estimator** | **4/8** | **−0.3135** | −0.00301 | **+0.00426** |
| 9.3 forced liquidation at roll | 0/8 | +0.0021 | −0.00640 | −0.00579 |
| 9.4 cost 0.5× | 0/8 | +0.0359 | −0.00496 | −0.00553 |
| 9.4 cost 2× | 0/8 | +0.0270 | −0.00744 | −0.00773 |
| 9.4 cost 4× | 0/8 | −0.0052 | −0.01057 | −0.00986 |
| **9.5 screening-sample replication** | **6/8** | +0.0735 | +0.00118 | +0.00003 |
| 9.6 anchor step 5 | 0/8 | +0.0382 | −0.00583 | −0.00637 |
| 9.6 anchor step 63 | 0/8 | +0.0454 | −0.00556 | −0.00630 |
| 9.7 era: early half | 0/8 | +0.0572 | −0.00569 | −0.00654 |
| 9.7 era: late half | 0/8 | +0.0123 | −0.00590 | −0.00605 |
| 9.7 2020 windows excluded | 0/8 | +0.0405 | −0.00811 | −0.00842 |
| 9.8 `log(c2/c1)` (HO/RB/NG) | 0/8 | +0.0855 | −0.00225 | −0.00441 |
| 9.10 fit restricted to `T ≥ 100` | 0/8 | +0.1211 | (same curve) | (same curve) |

**Fourteen of sixteen arms keep the sign, including every arm that could plausibly have rescued
it**: both evaluation horizons, both anchor steps, both eras, 2020 excluded (which makes it
*worse*, −0.0081 → −0.0084), all three alternative cost levels, the forced-liquidation roll rule
and the log-ratio spread. Two arms deserve their own paragraph.

**9.2, the AR(1) MLE estimator, flips the pooled sign at long spans** (`ρ̄(1000) = +0.0043`, slope
−0.31). §5.3 explains why, and it is not a rescue: on the majority of long training windows the
MLE returns `ρ̂ ≥ 1`, the band goes to infinity and the policy stops trading. The "profit" is
+0.0043 against a pooled oracle of 0.0350, i.e. 12 % of the oracle, achieved by not participating.
Under a true OU, Lemma 2 says this arm and the primary estimator must agree; that they differ by
three orders of magnitude in `ŝ` is itself the finding.

**9.5, the screening-sample replication, is positive but not significant — except for NG.** Pooled
`ρ̄` is +0.0012 falling to +0.0000; N2 gives 0/8 Holm rejections pooled and the slope p is 0.907.
Per instrument on that earlier era: CL +0.0087→+0.0075 (0/8 rejections), HO −0.0113→−0.0135, RB
−0.0107→−0.0150, **NG +0.0181→+0.0211 with 8/8 Holm rejections and a negative slope (−0.107)**. So
there is one instrument, in one era, that behaves the way the theorem predicts — positive at every
span, significantly so against the placebo, and rising in `T`. It is a genuine partial
corroboration and it is recorded as such. Per §4 of the pre-registration it corroborates but
cannot upgrade the primary verdict, and NG's own held-out era is negative at all 8 spans.

---

## 7. What this does and does not establish

**It does not touch the theorem.** The theorem concerns a correctly specified OU spread; nothing
here contradicts it, and the OU control confirms that this pipeline reproduces it on OU data
calibrated to these very instruments. The pre-registration said this in advance (§11) and it is
worth repeating because the headline is a refutation.

**What it does establish:**

1. **Corollary 6's attribution logic is confirmed as an empirical instrument.** The corollary says
   a dead edge cannot be explained by costs, nor by plug-in estimation error on a correctly
   specified OU. Here the edge is dead; costs are eliminated by measurement (gross PnL negative on
   three instruments); estimation error is eliminated by measurement (N3 positive in 999/999
   draws); Remark 4.1 is eliminated for the same reason as costs. Mis-specification carries the
   entire weight. This is the first time the repo's attribution chain has been run end-to-end
   against real prices, and it worked exactly as designed.

2. **It strictly enlarges the programme's "sharpest open item".** `SYNTHESIS.md` next-step 5 names
   hedge-ratio (cointegration-vector) error as the outstanding mis-specification, and attempt1
   §10.5 calls it *"the sharpest open item in the whole programme"*. This test was designed to
   have **no hedge ratio anywhere** — contractual `(+1, −1)` weights on two contracts of one
   underlying — and the OU specification failed anyway, decisively, on three of four instruments.
   **A theory of `η`-error alone would not have saved this trade.** The open item is the univariate
   spread dynamics themselves: two timescales, a drifting level, an MLE that returns `ρ̂ ≥ 1` on
   the required window, and an ergodic rate that never gets to run.

3. **It supplies a pre-trade diagnostic the theory currently lacks.** Before applying
   `κT* ≈ 1/δ`, compute the ratio of the OU-implied band-crossing rate `κτ/(√(2π)·G(a*(c)))` to
   the realised one. Here it is 0.06–0.27, and the theorem's long-run rate is meaningless at those
   values. A spread can pass ADF at `p ≤ 1e-4`, have a flat `κ_h`, carry no hedge ratio at all,
   and still fail this test — RB does all four.

4. **It promotes attempt1 §10.4 (finite trading horizon) from acknowledged-open to first-order.**
   The pre-registration computed `κ_eff·τ = 11–43` and treated the horizon as comfortably long. In
   *e-folding* terms it is. In *band crossings* — the unit that actually matters for an ergodic
   threshold policy — it is 1.3 to 5.5. The two measures come apart precisely when the process is
   not a single OU, which is the case of interest.

5. **Lemma 2's estimator equivalence is a free specification test and should be used as one.**
   Under a true OU the sample sd and the exact AR(1) MLE agree to first order, so
   `ŝ_MLE/ŝ_sample` has a known null of 1. On these windows its median is 1 124 (CL) and 1 608
   (HO) at `T = 1000`. That ratio costs nothing to compute, needs no extra data, and would have
   condemned two of these four instruments before a single backtest was run. It is a by-product of
   the theorem that the theorem's own write-up does not flag as a diagnostic.

6. **A methodological result independent of the verdict** (§3(ii)): on an increment-permuted
   martingale placebo, the plug-in policy's realised rate *improves* with training span in 66.5 %
   of runs, because a longer window inflates `ŝ`, widens the band and cuts the cost bleed. "More
   data helped" is therefore not evidence of a `1/T` estimation-error law. Any future test of
   prediction (ii) must use this null rather than a test against zero.

---

## 8. Honest limitations

* Four instruments, three of them points on one petroleum curve. The pre-registration's own
  estimate of ~35 effectively independent 2-year windows (not 564) stands.
* **D3**: the pooled N2 p-values are anti-conservative because permutations are independent across
  instruments. Immaterial here — nothing was rejected in the direction that would have needed a
  tighter null — but it would have mattered for a CONFIRMING outcome.
* The screening/hold-out split is chronological, so the failure is partly confounded with a regime
  change (held-out sd is 2.48× and 2.45× the screening sd for CL and HO). The era-split arm (both
  halves negative) and the replication arm (§6) are the checks, and the replication arm shows one
  instrument behaving as predicted in the earlier era.
* P3 is *uninformative*, not failed. A future design should test the asymptote `P̂` against the
  oracle rate directly rather than the ratio `â/â_pred`, which is undefined when `P̂ < 0`.
* CL is a genuine within-test counterexample and is not explained away here.
* This is one asset class. Nothing here says the theorem's model fails on equity-residual or
  microstructure spreads, where the reversion timescale and the trading horizon are far better
  matched — and where, per §5.2, the diagnostic that failed would plausibly pass. Amaral's
  microstructure setting, in which the same closed forms appear, has `κ` measured in minutes and
  horizons in days; that is the regime where this test would be worth repeating.

---

## 9. Artefacts

| file | contents |
|---|---|
| `research/problem7_statarb/p7_realtest_lib.py` | data layer, cost model, N1/N2/N3 builders, the two robustness-arm estimators |
| `research/problem7_statarb/p7_realtest_selfcheck.py` | pre-flight checks C1–C6 (constants, anchor counts, engine equivalence, permutation stratification, centring no-op) |
| `research/problem7_statarb/p7_realtest_crosscheck.py` | independent naive-loop backtest + `erfi`-based `a*`, 384 real cells |
| `research/problem7_statarb/p7_realtest_main.py` | the primary run: P1–P4, four cost arms, N1/N2/N3 |
| `research/problem7_statarb/p7_realtest_restats.py` | recomputes every statistic from the saved null draws |
| `research/problem7_statarb/p7_realtest_robustness.py` | the ten §9 arms |
| `research/problem7_statarb/p7_realtest_diagnostics.py` | PnL decomposition, post-hoc hold-out OU diagnostics, band-crossing rates, the Lemma 2 divergence |
| `research/problem7_statarb/p7_realtest_episodes.py` | anchor-level and by-year loss attribution |
| `research/problem7_statarb/p7_realtest_n3_sensitivity.py` | OU band under four reversion-speed matches |
| `research/problem7_statarb/p7_realtest_report.py` | renders the committed JSON as the tables above |
| `research/problem7_statarb/p7_realtest_adversarial_verify.py` | **the adversarial verification pass of §10** — independent rebuild (no `engine.py`, quadrature `a*`, loop backtest), the modelled-vs-traded series decomposition, the N1 batching audit, the negative-direction placebo p, byte-reproducibility of the null draws, and the roll-reverting control DGP |
| `research/problem7_statarb/p7_realtest_adversarial_verify_doc.py` | asserts every number quoted in §10 against the committed JSON (the §10 analogue of `p7_realtest_verify_doc.py`) — passes |
| `applications/problem7_statarb/results/*.json`, `*.npz`, `*.log` | every number in this document, including the ones that do not support the theory |
| `applications/problem7_statarb/results/adversarial_verification.json`, `.log` | every number in §10 |

*The post-hoc hold-out diagnostics in `diagnostics.json` (`DB`, `DE`) were computed **after** the
primary statistics were frozen, and are labelled as such in the script. They inform the
attribution; none of them enters the decision rule.*

---

## 10. Adversarial verification (2026-08-06) — **DOWNGRADED**

*Added by the verification pass, after the run above was committed at `14284c2`. The original text
of §§0–9 is not edited; this section stands beside it.
Script: `research/problem7_statarb/p7_realtest_adversarial_verify.py`
(+ `results/adversarial_verification.{json,log}`).*

### 10.1 What reproduces (everything)

The reproduction half of the verification script imports nothing from `engine.py` or
`p7_realtest_lib.py`: it re-reads the four CSVs, re-types the §6 cost model and the §3 screening
constants **from the pre-registration text**, obtains `a*(c)` by direct quadrature of
`∫₀^a e^{u²/2}du` plus bisection (neither `dawsn` nor `erfi`), and runs a plain Python-loop
backtest written from §5. It is a *third* independent implementation, after
`p7_realtest_crosscheck.py`'s.

| checked | result |
|---|---|
| the whole `ρ̂(T)` table of §2, four instruments × 8 spans, and the pooled row | reproduced to every printed digit |
| anchor counts 211/145/62/146 = 564 | exact |
| gross PnL, total cost, trades/yr, fraction of time in market (§3(i)) | exact |
| observed reversals per `τ` (2.7/1.3/3.7/5.5) and the OU-predicted 10.0/44.3, 11.4/17.7, 46.0/22.8, 36.5/49.3 | exact |
| `a*(c)` = 0.436/0.537/0.366/0.267 and the whole §6 cost table | exact |
| §5.3 Lemma-2 divergence: median `ŝ_MLE/ŝ_sample` 1 124 / 1 608, `frac(ρ̂ ≥ 1)` 0.502 / 0.814, all quantiles | exact |
| N2 `frac(slope < 0) = 0.6647`, quantiles −0.407/−0.062/+0.290; N3 `frac(ρ̄ > 0) = 1.000`, `frac(slope < 0) = 1.000`; pooled slope +0.03483, p 0.283 / 0.718 | exact |
| P1/P3/P4 statistics, placebo size 0.049, N3 SSE-winner counts, the 16-arm robustness table | exact |
| `p7_realtest_verify_doc.py` | passes |
| **byte-reproducibility**: N2 and N3 replications 0 and 5 re-run from the frozen seed `20260807` | `max abs(recomputed − committed) = 0.000e+00` |

**No look-ahead was found.** Screening constants (`s`, `κ_eff`) come from the chronologically first
40 %; the T-grid choice used them and is disclosed; the handover flag is calendar-known. The
`get_sample` centring is a genuine no-op — the independent rebuild uses the **uncentred raw** series
and returns identical numbers. **The cost model is conservative, not optimistic**: HO/RB are charged
the $0.001/gal EIA publication grid, ten times the $0.0001/gal contract tick. **The null validation
was real**, not assumed: §8's V0–V4 ran on synthetic ground truth before any PnL existed, and V2
caught and rejected a genuinely anti-conservative interval (percentile block bootstrap, coverage
0.64–0.79 against nominal 0.90) rather than shipping it.

### 10.2 Downgrade A — the traded series is not the modelled series, and it is a unit-root process

This is the one that reverses the attribution.

§3 gated the instrument on an ADF test of the level `b = c2 − c1`. But §5's primary handover rule
**sets `Δb` to zero on handover days**, so the series that actually produces PnL is
`g_t = b₀ + Σ Δb·1{not handover}`. On the held-out sample `g` **fails to reject a unit root in all
four instruments**:

| | CL | HO | RB | NG |
|---|---|---|---|---|
| ADF p, **modelled** level `b` | 4.6e-12 | 2.3e-06 | 3.7e-08 | 9.1e-15 |
| ADF p, **traded** series `g` | **0.216** | **0.923** | **0.734** | **0.132** |
| total change of `b` over the hold-out | +0.39 | −0.02 | −0.24 | +0.03 |
| total change of `g` over the hold-out | **−14.40** | **−1.40** | **−0.82** | **−6.15** |

The level is stationary; the tradeable stream is a random walk with a large drift, equal and
opposite to the cumulative roll jump. Decomposing the conditional mean
`E[Δb_t | b_{t−1}] = α_c + β_c(b_{t−1} − μ)` by day type (held-out sample):

The day-weighted reversion splits as `(n_h β_h + n_nh β_nh)/n`, and only the second term reaches
PnL:

| | `β` non-handover (t) | `β` handover (t) | share carried by the roll | reversion **delivered to PnL** | `ρ̂(T=1000)` |
|---|---|---|---|---|---|
| CL | **−0.3446** (−33.5) | −0.526 (−16.0) | 0.071 | **+0.93** | **+0.0045** |
| NG | −0.0192 (−6.2) | −0.476 (−8.5) | 0.553 | **+0.45** | −0.0027 |
| RB | −0.0026 (−0.95) | −0.636 (−9.4) | 0.925 | **+0.075** | −0.0039 |
| HO | **+0.0053 (+1.30)** | −0.545 (−27.5) | 1.237 | **−0.24** | **−0.0231** |

For HO the tradeable increment has **no reversion at all** (the point estimate is positive); for RB
it is indistinguishable from zero. The ordering of that column is exactly the ordering of the
realised result across all four instruments. Only CL — which keeps 93 % of its reversion in
tradeable increments — makes money.

*Two readings of `β_handover ≈ −0.5`, and it does not matter which is right.* Either the level
genuinely reverts at the roll, or `b` carries a pair-specific component that is re-drawn each month,
which mechanically induces a negative coefficient of size `Var(pair-specific)/Var(b)` when the
*next* pair's spread is regressed on *this* pair's level. On the second reading the ADF rejection on
`b` is itself substantially a re-basing artifact. Both readings give the same operative conclusion:
**that reversion is not available to a position holder**, and the §3 gate did not distinguish them.
(The regressor is demeaned by the full-sample mean, which is fine for a diagnostic and would not be
for a strategy.)

**Why the N3 control cannot exonerate the handover rule.** A pure OU puts ≈ 4.8 % of its increment
variance on handover days (measured 0.041–0.052). The real spreads put **3.9 / 38.5 / 77.8 /
58.1 %** there (CL/HO/RB/NG). More important than the share is the *kind*: in N3 the handover days
carry ordinary innovations; in the data they carry the reversion. N3 deletes ~5 % of its own signal
where the live run deletes 124 % of HO's, 93 % of RB's and 55 % of NG's (7 % of CL's). The missing
control is a DGP that is exactly
stationary and rejects a unit root but whose reversion sits where the PnL rule deletes it. Fitting
each instrument's own two-channel conditional mean above and running the identical pipeline, 200
draws:

| median `ρ̄` | `T=40` | `T=1000` | `frac` of draws > 0 |
|---|---|---|---|
| N3 as executed, HO | +0.0127 | +0.0173 | 1.000 |
| **roll-reverting control, HO** | **−0.0124** | **−0.0145** | **0.045–0.085** |
| real, HO | −0.0199 | −0.0231 | — |

That control rejects a unit root at a median ADF `p = 1.4e-15` and matches HO's level sd to 20 %.
Swapping *only* the location of the reversion — nothing else in the pipeline, the calibration, or
the cost model — moves the control from `+0.0173` to `−0.0145`, i.e. across **77–79 %** of the
distance to the observed value, and from 100 % of draws positive to 4.5–8.5 %. (Reported in full, including where it does not work: for RB the same control lands near 0 rather
than −0.0039; for NG it over-shoots to +0.012…+0.015; for CL it over-shoots wildly, to ≈ +0.58,
because CL's fitted `β_non-handover = −0.345` — a 2-day half-life, driven largely by the April-2020
episode — makes a linear DGP with that slope enormously profitable. A linear two-channel
conditional mean is a crude model of a real spread and this is not a claim that the DGP *is* the
data. The claim is narrower and sufficient: the feature N3 omits is decisive, and HO — the
instrument that supplies 91 % of the pooled statistic — is reproduced by it.)

**Two consequences.**

1. **§5's justification for the whole design does not hold.** The pre-registration says the forced
   terminal liquidation is "what makes prediction (i) non-vacuous", because "every *completed*
   half-cycle is deterministically profitable for **any** price path whatever, since both fills lie
   outside the band (`gross ≥ 2H > c̃`)". Under the handover rule that is **false**: a completed
   half-cycle earns `2H` *minus* whatever part of the move arrived on a deleted day. Measured
   directly, the deleted term is larger in magnitude than the entire result for every instrument —
   per 504-day window 1.15–2.73 (CL), 0.28–0.30 (HO), 0.42–0.68 (RB), 0.79–0.94 (NG), against gross
   PnL of +0.70…+1.54, −0.18…−0.23, −0.03…−0.10, −0.14…−0.24. Theorem 4's mechanism was verified on
   the *band* — `2H > c̃` holds in every cell of the full run (the quoted `H/c̃ ∈ [2.7, 16.2]` is
   the range over the 384 cross-checked cells; over the whole run it is 0.93–56.3, minimum
   `2H/c̃ = 1.86`) — but Theorem 4's *PnL* guarantee never applied to what was measured.
2. **§3's own soundness argument was falsifiable on the screening sample, and is false.** §3
   concludes "the handover is a Lévy-type innovation, **not** a drifting mean — which is what makes
   the PnL rule in §5 sound", from the *unconditional* mean of the jump (t ≤ 1.82). The moment that
   matters is the *conditional* one, and on the screening sample it is decisive: `β_handover` =
   −0.565 / −0.544 / −0.616 / −0.225 with t = −17.5 / −17.5 / −8.5 / −5.3, against
   `β_non-handover` = −0.042 / +0.010 / +0.006 / −0.054. A Lévy-type innovation would have the two
   equal. This was computable inside the pre-registration's own screening allowance, before the
   grid was frozen.

### 10.3 Downgrade B — the REFUTING criterion fires on a batching truncation

The REFUTING branch is "pooled `ρ̄(T) ≤ 0` **with the N1 90 % CI excluding positive values** at
≥ 5 of 8 spans". N1 is a non-overlapping batch-means Student-`t` with `block = min(72, n//2)`,
`n_b = n // block`. For CL, `n = 211` gives `block = 72`, `n_b = 2` — **144 anchors used, 67
silently discarded**, and those 67 are the *most recent* third:

| | anchors | used | dropped | dates dropped | mean `ρ̂` dropped (T=40 / 1000) | mean `ρ̂` kept |
|---|---|---|---|---|---|---|
| CL | 211 | 144 | **67** | 2016-10-05 … 2022-04-04 | **+0.0174 / +0.0220** | −0.0072 / −0.0036 |
| HO | 145 | 144 | 1 | | | |
| NG | 146 | 144 | 2 | | | |
| RB | 62 | 62 | 0 | | | |

CL is a *losing* instrument over 2004–2016 and a strongly winning one over 2016–2022; the batching
keeps the first and drops the second. The interval is consequently centred on **−0.0077**, not on
the pooled statistic `ρ̄ = −0.0058` the criterion is about. Recomputed with batches that use
**every** anchor:

| N1 construction | centre (T=40) | 90 % CI upper (T=40) | spans excluding positive |
|---|---|---|---|
| as implemented (`halves_D1`) | −0.00769 | −0.00087 | **8 / 8** |
| all anchors, 2 batches/inst | −0.00581 | **+0.00140** | **0 / 8** |
| all anchors, 3 batches/inst | −0.00578 | +0.00112 | **0 / 8** |
| all anchors, 4 batches/inst | −0.00578 | +0.00095 | **0 / 8** |
| all anchors, 5 batches/inst | −0.00580 | +0.00070 | **0 / 8** |

The literal frozen `block = 72` variant truncates identically (and additionally drops RB), which is
why §0's "the verdict is the same under both" is true but not reassuring: both share the
truncation. **The execution is faithful to the literal frozen rule** — §8b does say "block = 72
anchors, `n_b = 2` per instrument", and `211 // 72 = 2`. Two things follow anyway. First, §0's
description of the D1 construction as "the construction §8b validated (**two non-overlapping
halves**) applied to the sample that exists" is inaccurate for CL: two halves of 211 are 105 and
106, not two blocks of 72 out of 211. Second, and decisively, **the REFUTING label is an artifact of
which anchors the frozen batching happens to discard, not a property of the statistic it is meant to
bound.** Under any batching that uses all the anchors, neither REFUTING branch fires (N1 0/8; P2a
`p = 0.283`) and CONFIRMING still fails on all four of its criteria — **i.e. the verdict is
AMBIGUOUS**, the outcome §7 designates for "anything else".

A related flaw in the frozen document, not in its execution: §7 states "**Primary significance null
is N2 for every test**; N1 supplies interval estimates and is secondary", and then writes the
REFUTING branch in terms of N1. A secondary interval decided the headline.

### 10.4 Downgrade C — one instrument, and not significantly worse than the placebo

**(a) The pooled statistic is HO.** `ρ̂` is scaled by each instrument's *screening-period* sd, and
the hold-out period is 2.48× / 2.45× / 1.17× / 1.02× more volatile than the screening period for
CL/HO/RB/NG. HO therefore supplies **91.4 %** of the pooled `ρ̄`. §2 does report the hold-out-sd
rescaling (pooled −0.00286…−0.00340, reproduced exactly), under which HO still supplies **69.2 %**.
The REFUTING branch, unlike the CONFIRMING branch, carries no "≥ 3 of 4 instruments" requirement.

**(b) The result is not significantly negative against the primary null.** The write-up reports
`p(placebo ≥ real)` (0.78–0.84, "not significantly positive"). The quantity a refutation needs is
the other side, and it is not reported:

| `p(placebo ≤ real)` | T=40 | T=100 | T=250 | T=1000 |
|---|---|---|---|---|
| **pooled** | 0.219 | 0.234 | 0.191 | **0.159** |
| CL | 0.522 | 0.540 | 0.522 | 0.487 |
| HO | **0.027** | **0.029** | **0.031** | **0.018** |
| RB | 0.317 | 0.382 | 0.190 | 0.220 |
| NG | 0.267 | 0.241 | 0.214 | 0.189 |

Against the pre-registration's own primary null the pooled realised rate is **indistinguishable
from an increment-permuted series with no mean reversion at all, in either direction**. Only HO is
significantly worse than its own placebo.

### 10.5 Minor

* **Undisclosed micro-deviation (D7).** §5 specifies that the primary estimator's `κ̂` be computed
  "from the lag-1 autocorrelation over **non-handover pairs only**"; `engine.fit_window_moment` uses
  all pairs. Immaterial — by Theorem 1 the policy never touches `κ̂`, and no reported statistic uses
  this `κ̂` — but it belongs in the deviation list.
* **One inert screening leak.** `screen.py` computes `mean_abs_dspread_handover` /
  `_other` over the **whole** series rather than the first 40 %, contrary to §3's "no diagnostic
  below was computed on [the held-out 60 %]". Neither quantity appears in the pre-registration's
  §3 table, in any decision, or anywhere downstream (`grep` finds no other reference), so nothing
  rests on it — but the discipline statement is not literally true. Every other screening statistic
  checked does slice to `[:sn]`.
* **Screening scripts confirmed PnL-free**, as §3 claims: they compute `a*(c)`, `𝒜` and `T*`
  (deterministic oracle-side functions of the published cost, no data), and no backtest.

### 10.6 What survives untouched

* **The engineering.** Three independent implementations agree to 2e-14; the committed JSON is
  byte-reproducible from the frozen seed; the doc-verification script passes; no look-ahead; a
  conservative published cost model; a synthetic-ground-truth null validation run *before* the data,
  which found and fixed a real coverage failure.
* **The methodological by-product of §3(ii)** — on an increment-permuted martingale placebo the
  fitted slope is negative in **66.5 %** of runs, so "more data helped" is not evidence of a `1/T`
  estimation-error law. Reproduced exactly (0.6647). Untouched by everything above, and the most
  transferable result in the document.
* **The `ŝ_MLE/ŝ_sample` specification test** (§7 point 5) and the **band-crossing-rate gate**
  (§7 point 3). Both reproduce exactly, and both would in fact have caught the failure identified
  in §10.2 — the band-crossing ratio of 0.06–0.27 is the same fact seen from the trading side.
* **The economics, for this instrument class.** With a conservative cost model, three of four NYMEX
  front calendar spreads lose money *before* costs under a plug-in Bertram band: net −$10 806 (HO),
  −$5 610 (RB), −$2 913 (NG) and +$1 127 (CL) per contract per 504-day window at `T = 1000`.

### 10.7 What does not survive

* **"The failure localises to the OU specification; the pipeline is exonerated by construction."**
  It is not exonerated: the one pipeline element that mattered was never varied in the control
  (§10.2). The failure localises to a *rolled-futures artifact* — the quoted level's mean reversion
  is largely a monthly re-basing no position holder can capture — not to "the univariate spread
  dynamics".
* **"The open item is strictly larger than `η`-error" (§7 point 2, `SYNTHESIS.md` next-step 5).**
  This does not follow. The test removed the hedge-ratio confound and then introduced a different,
  undeclared confound of the same type: a wedge between the modelled series and the traded series.
  **Hedge-ratio error remains the sharpest open item; this test did not bear on it.**
* **"Corollary 6's attribution logic is CONFIRMED as an empirical instrument."** The chain ran but
  landed on the wrong term, because one of its eliminating controls was not matched on the feature
  that decided the outcome. The correct, weaker statement: Corollary 6 is only as sharp as the
  *matching* of the control.

### 10.8 What a genuine test of OP1 would need

1. **Gate on the tradeable increment, not the quoted level.** Regress the *PnL-bearing* increment on
   the lagged signal and require a significantly negative loading. All four instruments here fail
   that gate; three fail it already on the screening sample.
2. **Gate on band crossings, not e-foldings** — §7 point 3's own diagnostic. Here the realised count
   is 4–16× short of `κτ/(√(2π)G(a*(c)))`, so the ergodic rate never runs.
3. **An instrument with no re-basing.** A continuously quoted single series — a microstructure
   mid-price gap (Amaral's regime, `κ` in minutes, horizons in days), or a spot instrument — so that
   the modelled and traded series coincide by construction. Rolled futures spreads are structurally
   unsuitable and that exclusion should be pre-registered next time.
4. **Enough independent windows to reject with.** ~35 effectively independent 2-year windows across
   four correlated markets is not enough for a level statistic — which is exactly why the interval
   construction ended up deciding the verdict.
5. **A per-instrument requirement in the REFUTING branch**, symmetric with CONFIRMING's "≥ 3 of 4",
   so a single instrument cannot carry 91 % of a pooled decision.
