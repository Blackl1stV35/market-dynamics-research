# Results — testing the OU break-even data-span theorem on real data

*Branch `applications/problem7-statarb-test`. Run 2026-08-06, seed `20260807`.*

**Pre-registration:** `applications/problem7_statarb_test_preregistration.md`, frozen at commit
`5ef1c7c` **before** any profitability quantity was computed on any subsample.
**Theorem under test:** `notes/problem7_statistical_arbitrage/attempt1.md` (Theorems 1–4,
Corollaries 5–7), adversarially verified 2026-08-06 — not re-derived and not questioned here.
**Scripts:** `research/problem7_statarb/p7_realtest_*.py`.
**Raw output:** `applications/problem7_statarb/results/*.json`, `*.npz`, `*.log`.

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
| `applications/problem7_statarb/results/*.json`, `*.npz`, `*.log` | every number in this document, including the ones that do not support the theory |

*The post-hoc hold-out diagnostics in `diagnostics.json` (`DB`, `DE`) were computed **after** the
primary statistics were frozen, and are labelled as such in the script. They inform the
attribution; none of them enters the decision rule.*
