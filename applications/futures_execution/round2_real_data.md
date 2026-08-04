# Futures-roll application — round 2, on real per-contract curve data

*2026-08-04. Continues `attempt1.md` (NO VALID TEST — Yahoo spliced at expiry, `GC=F`
tracked the spot-month contract). Pre-registration: `preregistration.md` plus
`round2_preregistration.md`, the latter committed (`be54daa`) BEFORE `round2_analysis.py`
was written. Data: `data/futures/eia_nymex/` (+ `data/futures/cftc_cot/`). Results:
`results_round2/`.*

**Headline.** The data problem is SOLVED — free, genuine, per-contract NYMEX settlement
series for the front AND second contract exist and were acquired and verified. On them
the pre-registered test **rejects decisively**: the calendar spread is pushed up during
the index-roll window and reverts afterwards, pooled T1 p ≤ 0.0013 at −3.35 placebo SD,
same sign in 4/4 instruments, absent in the flat prices, and the roll phase is the single
most extreme of 16 calendar phases. Under the pre-registered decision rule this is
**CONFIRMING for the mapping**. It is **not** evidence of a live implementable edge: the
tradeable component is concentrated in 1995–2012, is indistinguishable from zero in
2014–2024, and is negative in 2019–2024. The theory-discriminating prediction (H4, linear
vs square-root impact scaling) is still **unreached** — no free source carries per-leg
volume, and the COT proxy's confidence intervals cover 0, 0.5 and 1 at once.

---

## 1. The data search (this was the point of round 2)

`attempt1.md` §5 named the prerequisite: per-contract daily settlements for front+second
month over ≥ 30 rolls. What was checked, and what happened:

| source | result |
|---|---|
| **(a) CME DataMine / cmegroup.com settlements** | Paid. `datamine.cmegroup.com` unreachable from a script; `cmegroup.com/ftp/settle/` and the `CmeWS/mvc/Settlements/...?tradeDate=` web service both return **HTTP 403** (Akamai bot gate). CME's own FAQ describes only a small rolling window of recent files as free; decades of per-contract history is a DataMine purchase. **FAIL.** |
| **(b) Exchange settlement bulletins** | ICE Report Center / `theice.com` and `ice.com` endpoints return **HTTP 403** (Cloudflare). ICE's historical end-of-day settlement packages are a paid subscription (resold as Nasdaq `MWIS`, options as `OWIS`). **FAIL for bulk history.** |
| **(c) Nasdaq Data Link CHRIS / individual CME contracts** | `data.nasdaq.com/api/v3/datasets/CHRIS/CME_CL1.json` → **HTTP 403** (Incapsula); the dataset landing page **404s**; CHRIS is documented as deprecated and no longer updated. Separately, CHRIS only ever carried *continuous depth-N* series — it never carried individual expired contracts, so it would not have solved the problem even alive. **FAIL.** |
| **(d) other free** | Stooq: JS/anti-bot gate, and continuous series only. Yahoo: expired contract tickers purged (and rate-limited). Barchart: individual expired contracts exist but free daily history is capped at 2 years and the site is bot-gated. TradingCharts: charts only. FirstRateData / Portara / Norgate / Databento: paid (Databento's signup credit could cover GLBX.MDP3 daily OHLCV per contract from 2010 — a viable fallback, but it needs an account). |
| **(d) FOUND — U.S. EIA republication of NYMEX settlements** | **WORKS.** Free, no key, no registration, public domain. |

### What was found

The EIA publishes NYMEX/CME **official daily settlement prices** for the
nearest-to-expiry contract and, as a **separate series**, the second-nearest — for WTI
crude (CL), NY Harbor ULSD (HO), RBOB gasoline (RB) and Henry Hub natural gas (NG).
At any date `t`, `c1[t]` and `c2[t]` are two different, simultaneously trading contracts,
so `c2 − c1` is a genuine calendar spread. Full provenance, URLs and QC in
`data/futures/eia_nymex/README.md`. Coverage:

| inst | span | roll events |
|---|---|---|
| CL | 1985-01-02 .. 2024-04-05 | 471 |
| HO | 1994-02-02 .. 2024-04-05 | 362 |
| RB | 2005-10-03 .. 2024-04-05 | 222 |
| NG | 1994-01-13 .. 2024-04-05 | 363 |

**1418 monthly roll events** — the brief asked for 20–30. The series stops at 2024-04-05
(EIA lost the NYMEX price licence: *"Futures prices after April 5, 2024, are not
available"*). Everything before that remains published.

### Provenance verification (this is the part round 1 got wrong)

1. **Known-value spot checks, all exact.** CL c1 on 2020-04-20 = **−37.63** (the negative
   WTI settlement) while c2 the same day = **20.43**; CL c1 on 2020-04-21 = **10.01**
   (CLK20's final settlement, its last trading day); 2008-07-11 = **145.08** (record
   high); 2016-02-11 = **26.21**. The 2020-04-20 pair alone proves both that these are
   *settlements* (not closes) and that c1/c2 are *different contracts on the same day*.
2. **Handover regression.** Last trading days were computed independently from the CME
   rulebook on each instrument's own trading calendar. On the day after a true LTD, `c1`
   must jump by the calendar spread (it now quotes the old `c2`). Regressing
   `c1[e+1] − c1[e]` on `c2[e] − c1[e]`: slope **1.000 / 0.883 / 1.027 / 0.860**
   (CL/HO/RB/NG) at the computed LTDs vs **−0.002 / −0.164 / 0.004 / 0.058** at control
   days. Two spliced copies of one series cannot produce this.
3. Every change on a handover day is set to NaN, and any window containing a NaN kills
   that event. So — unlike round 1 — no splice can enter a measurement window. This costs
   122 of CL's 472 candidate events; they are dropped and counted, not censored by
   heuristic.

---

## 2. What was tested

`preregistration.md`'s H1–H4 / T1–T4 / placebo null / null gate / decision rule, carried
over verbatim, with the substitutions recorded in `round2_preregistration.md`:

- **Observable:** `b = c2 − c1` (real calendar spread) replaces the round-1 cash-basis
  proxy `log F − log S`. No cash proxy, no synchronicity error, no expense drift, no
  splice heuristic — and it is literally the price of the roll trade.
- **Primary anchor A1** = trading-day-of-month 5, i.e. the S&P GSCI roll window
  (business days 5–9; Bloomberg Commodity Index 6–10). `W` = changes on bdom 5–9,
  `P` = changes on bdom 10–14. Chosen from published index-roll schedules, fixed before
  any statistic was computed. **Secondary anchor A2** = the front's last trading day,
  `W` = {A−6..A−4}, `P` = {A−3..A−1} (the round-1 ES spec, made splice-free).
- **Primary inference is pooled across the four instruments**, with placebo anchors
  moving together so cross-instrument dependence is preserved.
- Direction: index rollers are long the front, so they sell c1 and buy c2 ⇒ the spread is
  pushed **up** in W and decays in P.

### Disclosed deviation (one)

The pre-registered placebo sampler ("uniform over eligible days, ≥ 15 trading days
apart") is **provably infeasible here**: NaN-ing every handover removes ~10 of every ~21
trading days, leaving a pool of ~5100 days when `n × 15 = 5250` are required (measured
figures in `round2_analysis.py:cycle_pools`). It also could not preserve cross-instrument
alignment, because each instrument blacks out a *different* part of the month. Repair:
**exact within-roll-cycle randomisation** — eligible days form one contiguous run per
roll cycle; a replication keeps the same runs and moves each anchor to a uniformly random
position inside its own run, with a shared uniform phase across the four instruments.
This matches the real design's structure exactly, keeps per-instrument event counts
identical to the real ones, preserves volatility clustering (real series, resampled
dates), and is an *exact conditional* test under H0 rather than an approximate one.

### Null-validation gate — PASS (run before any real number)

300 synthetic AR(1)+GARCH(1,1)-t5 spread series per instrument, real anchor calendar,
full T1 pipeline, R = 500. Empirical size at nominal 5%: **CL 6.3%, HO 3.7%, RB 4.7%,
NG 3.3%** — all inside the pre-registered [2%, 9%] gate
(`results_round2/null_validation.json`).

---

## 3. Pre-registered results (`results_round2/results.json`)

### A1 — index roll (PRIMARY), 1284 pooled events

| statistic | value | placebo | p |
|---|---|---|---|
| **T1** `S1 = mean[z^W·z^P]` (H1: push-then-revert) | **−0.3813** | −0.0827 ± 0.0890 (**−3.35 SD**) | **0.0000** (0/4000; 0.0013 on an independent seed — heavy left tail, so read it as **p ≤ 0.0013**) |
| **T2** `S2 = mean[z^P]` (H2: post-window decay) | **−0.2343** | −0.1110 ± 0.0321 | **< 0.00025** |
| mean `z^W` (predicted **positive**) | **+0.1229** | — | descriptive |
| **T3** `S3` era decay (H3) | −0.1453 | — | 0.276 (right sign, not significant) |

Per instrument — **S1 negative in 4/4**:

| | n | S1 | p | S2 | p | mean z^W |
|---|---|---|---|---|---|---|
| CL | 350 | −0.392 | 0.043 | −0.301 | 0.000 | +0.290 |
| HO | 358 | −0.323 | 0.005 | −0.210 | 0.175 | +0.060 |
| RB | 218 | −0.417 | 0.092 | −0.157 | 0.791 | +0.073 |
| NG | 358 | −0.407 | 0.119 | −0.240 | 0.084 | +0.052 |

### Calendar-phase profile (`results_round2/phase_profile.json`)

Same statistic with the anchor at trading-day-of-month j, j = 1..16:

```
 phase   1     2     3     4     5     6     7     8     9    10 ...  16
 S1   -0.06 -0.05 -0.14 -0.18 -0.38 -0.22 -0.20 +0.01 +0.05 +0.03 ... +0.17
```

Phase 5 is **rank 1 of 16** (exact phase-permutation p = 0.062, the floor being 1/16),
and the profile ramps monotonically into phase 5 and decays out of it — a localised
effect at the published roll start, not a window picked out of noise.

### Observable placebo — the effect is spread-specific (`observable_placebo.json`)

Identical machinery, identical events, observable swapped:

| observable | S1 | p | S2 | p |
|---|---|---|---|---|
| front price `c1` | +0.022 | 0.652 | +0.027 | 0.256 |
| second price `c2` | +0.060 | 0.835 | −0.026 | 0.050 |
| **calendar spread `c2−c1`** | **−0.381** | **0.0013** | **−0.234** | **0.0000** |

A generic mid-month calendar or announcement effect would move the flat prices. It does
not. Only the spread — which is exactly what roll flow trades — moves.

### A2 — expiry anchor (SECONDARY), 1404 events

T1 `S1 = −0.063`, p = 0.294 (no push-then-revert). T2 `S2 = −0.236`, p < 0.00025, but
with mean `z^W = −0.156`: the spread simply drifts down through the last six days before
expiry, which is a drift, not the pre-registered push-then-revert. A2 therefore adds
nothing; the signal lives at the index-roll window, not at expiry.

### Robustness (`variants.json`) — labeled, cannot upgrade the verdict

Unwinsorized `S1 = −2.044`, p = 0.025. Unstandardized `S1 = −0.0073`, p = 0.005.
`P` shifted +1 day: `S1 = −0.284`, p = 0.030. (`P` shifted −1 is degenerate — it makes W
and P share a day — and is reported only for completeness.) Era splits at 2010-01-01:
`S3 = −0.272`, p = 0.118; at 2016-01-01: `S3 = +0.028`, p = 0.513.

### T4 (H4) — the theory-discriminating test: STILL UNREACHED

Triggered by the primary rejection, run with the only free roll-size regressor that
exists (CFTC disaggregated COT swap-dealer gross longs, weekly, 2006+):

| | n | ζ | 95% CI | covers 1? | covers 0.5? | covers 0? |
|---|---|---|---|---|---|---|
| CL | 146 | +0.15 | [−1.13, +1.31] | yes | yes | yes |
| HO | 176 | +0.01 | [−0.94, +0.95] | no | yes | yes |
| RB | 194 | −0.63 | [−1.79, +0.49] | no | no | yes |
| NG | 192 | +0.28 | [−0.84, +1.40] | yes | yes | yes |

Every CI covers zero. The regressor is weekly, aggregate and whole-curve; it measures the
size of the index *book*, not the roll actually executed in the window, so attenuation
swamps the signal. **Verdict: uninformative — not evidence for or against ζ ≈ 1.**
Discriminating flow-pinning (linear) from the square-root law still needs per-leg daily
volume/open interest, which no free source carries.

---

## 4. Verdict under the pre-registered decision rule

CONFIRMING required: pooled A1 T1 p < 0.025 ✔ (≤ 0.0013); T2 sign negative ✔ (and
p < 0.00025); same-signed effect in ≥ 3 of 4 instruments ✔ (4/4); phase-null puts j = 5
in the extreme 2/16 ✔ (rank 1/16).

⇒ **CONFIRMING for the mapping.** A futures roll does show the transient-impact
signature the N-player forced-liquidation game requires: a dislocation in the calendar
spread that builds through the scheduled roll window in the direction the rollers trade,
and reverts after. H1 and H2 hold; H3's sign is right but not significant; H4 is
unreached.

This confirms the *necessary* condition and the *directional* condition, both of which
any transient-impact story predicts. It does **not** yet single out this theory.

---

## 5. Economics — is it an implementable edge? **No, not any more.**

Pre-registered trade **leg R**: short 1 calendar spread at the bdom-9 settlement, cover
at the bdom-14 settlement; one contract each of CL, HO, RB, NG per month. Costs fixed in
advance: professional $14 (CL/NG) / $8.20 (HO/RB) per spread round trip, retail $50 /
$26.80. (`results_round2/economics.json`.)

| | mean $/month | 95% CI | hit | ann. Sharpe | total |
|---|---|---|---|---|---|
| full sample, professional costs (449 mo) | **+286** | [+157, +419] | 0.570 | 0.70 | +$128,587 |
| full sample, retail costs | +205 | [+76, +337] | 0.517 | 0.50 | +$92,021 |
| pre-2006 (prof) | +279 | [+164, +403] | 0.574 | **1.05** | +$64,073 |
| 2006–2013 (prof) | +392 | [+56, +734] | 0.615 | 0.82 | +$37,586 |
| 2014–2024 (prof) | +219 | **[−103, +588]** | 0.528 | 0.40 | +$26,929 |
| **2019–2024 (prof)** | **−41** | [−494, +398] | 0.476 | **−0.08** | −$2,609 |
| 2019–2024 (retail) | −140 | [−593, +301] | 0.429 | −0.27 | −$8,805 |

26 of 40 calendar years positive at professional costs; 23 of 40 at retail.
The "front-run the roll" leg F (long the spread bdom 4 → 9) is weaker throughout
(+$128/mo full sample, Sharpe 0.34) and is flat-to-negative after 2006.

Two things must be said against the headline P&L:

1. **Part of it is not roll-specific.** Running the same 5-day short-the-spread trade
   from every entry phase (`pnl_phase_profile.json`) gives −$170 to −$240/mo entering
   bdom 1–4, then +$47 … +$286 … +$397/mo entering bdom 5–14. The *sign flip at bdom 5*
   is the roll signature and is real; but the average across all 16 phases is already
   about +$109/mo, so roughly 40% of leg R's +$286 is an unconditional
   "short-the-front-spread in the back half of the month" pattern that this test does not
   explain and did not pre-register. The roll-specific excess is ≈ +$178/mo.
2. **It has decayed to nothing.** The descriptive era profile
   (`t4_and_eras.json`) tracks the arc precisely:

   | era | n | S1 | p | S2 | p | mean z^W |
   |---|---|---|---|---|---|---|
   | 1985–1994 | 107 | +0.03 | 0.816 | −0.12 | 0.252 | +0.06 |
   | 1995–2004 | 331 | **−0.498** | **0.000** | **−0.479** | **0.000** | **+0.348** |
   | 2005–2012 | 342 | **−0.572** | **0.001** | −0.254 | 0.042 | +0.039 |
   | 2013–2018 | 271 | −0.080 | 0.474 | −0.180 | 0.392 | −0.045 |
   | 2019–2024 | 233 | −0.477 | 0.083 | **+0.029** | 0.596 | +0.153 |

   Nothing before commodity-index investment scaled; strong through 1995–2012; gone from
   2013. In 2019–2024 the push-then-revert product is negative again but the *directional*
   decay (S2) has the wrong sign — i.e. whatever survives is not tradeable, which is
   exactly what the P&L shows.

**Economic verdict.** The pre-registered gate ("net-of-cost mean positive with a
bootstrap CI excluding zero at professional cost") is passed *on the full 1985–2024
sample*. That is a statement about history, not about now. A 40-year average that is
statistically indistinguishable from zero over the last decade and negative over the
last five years is **not an implementable edge**, and this thread does not claim one.
The data also stops at 2024-04-05, so 2024–2026 cannot be checked at all.

This is the H3 / Mode-I reading — an exploitable configuration that self-erodes as
participants adapt — arriving as an *economic* fact even though the pre-registered
statistical test for it (T3) did not reach significance.

---

## 6. Honest accounting

- **The data problem is solved, permanently and for free.** Anyone can reproduce
  `data/futures/eia_nymex/` from nine URLs with no key. This is the first application in
  this repo where the observable is the actual instrument the theory talks about rather
  than a proxy.
- **A valid test was run and it rejected**, on a validated null, with the pre-registration
  committed first and one deviation forced, disclosed and argued.
- **Two independent artifact checks passed** that round 1 failed: the effect is absent in
  the flat prices (so not a calendar/announcement artifact) and no splice can reach a
  measurement window (handover changes are NaN, costing 122 CL events).
- **What is confirmed** is the *necessary* and *directional* content of the mapping (H1,
  H2) — shared with any transient-impact story. **What is not confirmed** is anything
  specific to the N-player OW/Campbell–Nutz structure: H4 remains unreached because no
  free source carries per-leg volume, and the COT proxy is too coarse (all CIs cover 0).
- **What is refuted**: nothing about the theorems, which are proven mathematics and were
  never at stake.
- **No implementable edge is claimed.** Historical edge: yes, and large (Sharpe ~1 in
  1995–2012). Live edge: no evidence; the last five years of available data are negative
  after costs at both cost levels.

### If this thread is picked up again

1. The single highest-value purchase is **per-contract daily volume + open interest** for
   the front and second contract (CME DataMine, or Databento GLBX.MDP3 from 2010 which a
   free signup credit may cover). That is the only thing standing between this test and
   H4 — the one prediction that would distinguish this theory from the square-root law.
   Everything else in the pipeline already works.
2. Extending prices past 2024-04-05 needs a non-EIA source; the same build script accepts
   any `date, c1, c2` CSV.
3. The unconditional "back-half-of-month short spread" component found in
   `pnl_phase_profile.json` is a separate, unexplained regularity and would need its own
   pre-registration — it should not be folded into this thread's claims.
