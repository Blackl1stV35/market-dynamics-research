# Crypto regime dichotomy — Round 2: corrections under adversarial verification

Status: ROUND-2 CORRECTION NOTE. 2026-08-02. Branch
`applications/crypto-regime-dichotomy`. Supersedes the significance claims and
the event table of `methodology_and_firstpass.md` (round 1); the round-1 note
is kept unchanged as the record of what was originally claimed.
Task list source: `VERIFICATION.md` (adversarial pass, 2026-08-02).

Headline up front, before the details:

1. **The round-1 whole-sample 99% rejection is retracted.** Under the fair
   (wild-bootstrap, volatility-preserving) null at 1000 replications: BTC
   GSADF does **not** reject at any conventional level (p = 0.155 ± 0.011 —
   not even 90%); ETH rejects at 95% but not 99% (p = 0.033 ± 0.006). The
   verifier's independent numbers are confirmed. A synthetic-data size check
   shows the round-1 IID null rejects a TRUE (non-explosive, vol-clustered)
   null 57% of the time at nominal 5%; the wild null is near-nominal (8.3%).
2. **On the pre-registered symmetric event list the detector is right-skewed
   and modest:** 7/12 turning points hit on the primary list (58% vs a 30%
   luck baseline; nominal binomial p ≈ 0.04, overstated by BTC–ETH
   dependence), 9/21 on the finer list (43%, p ≈ 0.15). Bull-top sensitivity
   ≈ 55–57%; **bear-bottom sensitivity is 3/10 — exactly the luck
   baseline.** Round 1's "sign-symmetric transience confirmed" is retracted;
   crash-side detection is statistically indistinguishable from chance.
3. **The funding-extremity discrimination idea survives as directional but
   unproven:** detector-hit events show toward-sign funding ≈ +31%
   annualized vs ≈ +1% for misses (AUC 0.80), pre-specified one-sided
   p = 0.053 — but the secular-decline-robust version is far from
   significant (p = 0.21), and the event-level view adds an honest
   complication (BTC Nov-2021 pre-top funding was *not* low).
4. Net: **materially weaker than round 1 claimed.** What remains standing:
   one asset (ETH) significant at 95% under the fair null, above-chance
   bull-side event coverage, and a coherent-but-underpowered positioning
   story. What is gone: both 99% claims, the symmetric-transience
   confirmation, and the round-1 headline event table.

---

## 1. Task 1 — the whole-sample significance claim, rebuilt on the fair null

**What was wrong.** Round 1 computed GSADF critical values under an
IID-bootstrap random-walk null (increments resampled independently from the
asset's own returns). That null preserves fat tails but destroys volatility
clustering. For recursive right-tailed ADF tests this choice is
anti-conservative: under non-stationary/clustered volatility the sup-ADF
statistic is over-sized against an IID null, producing spurious indications of
explosiveness. This is not a technicality but a known, published failure mode:
Harvey, Leybourne, Sollis & Taylor (2016), *J. Empirical Finance* 38, 548–574,
demonstrate exactly this over-sizing for PWY/PSY-type tests and propose the
wild-bootstrap implementation as the fix. (Reference independently verified
this round; their abstract's empirical punchline — "considerably less emphatic
evidence for the presence of explosive bubbles" once the wild bootstrap is
used — is precisely what happens to our round-1 claim below.)

**The corrected primary null.** Wild (Rademacher) bootstrap, HLST scheme:

    y*_t = Σ_{j≤t} w_j·r_j,   w_j IID ±1,

where r_j are the asset's own daily log returns. The realized |r_j| path —
the entire volatility/clustering profile, including every GARCH-like burst —
is preserved *exactly*; only directional sign-persistence (drift, trends,
explosive runs) is destroyed. It is the correct operationalization of the
question actually being asked: *does the price path show directional
explosiveness beyond what this volatility path alone generates?*
N = 1000 replications (round 1 used 200), with Monte Carlo uncertainty
reported on the critical values themselves. Two further nulls are run for
context: a drift-preserving wild variant (`μ + w·(r−μ)`, 400 reps) and the
round-1 IID scheme re-run at 1000 reps. Script: `wild_null.py`; outputs:
`results/round2_significance.json`, `results/round2_null_{asset}.csv`.

**Size verification on synthetic data.** Before trusting any of this, the
anti-conservativeness claim was checked where the truth is known
(`size_check.py`): driftless GARCH(1,1) random walks (t₅ shocks, no
explosiveness — the null is TRUE by construction), each tested at nominal 5%
using both bootstrap schemes on its own increments, exactly as the real
pipeline does.

| empirical size at nominal 5% (60 sims, MC SE ≈ 0.028) | |
|---|---|
| IID-bootstrap cv95 (round 1's null) | **0.567** |
| wild-bootstrap cv95 (round 2 primary) | **0.083** |

The IID scheme rejects a true null more than half the time — an ~11×
over-rejection that fully explains how round 1 got "99%" out of data that the
fair null calls insignificant (BTC) or 95%-marginal (ETH). The wild scheme is
close to nominal (0.083 vs 0.05; ≈ 1.2 MC SEs above, using coarse 60-rep
bootstrap cvs inside the simulation). The verifier's diagnosis is verified,
not just accepted. `results/round2_size_check.json`.

**Corrected whole-sample results.** (± values are Monte Carlo SEs of the
critical values / p-values themselves, from 4000 bootstrap resamples of the
null draws; raw null draws committed as `.npz`.)

| | BTC (GSADF = 3.745) | ETH (GSADF = 4.700) |
|---|---|---|
| **wild** q90 | 4.067 ± 0.071 | 3.860 ± 0.070 |
| **wild** q95 | 4.609 ± 0.116 | 4.357 ± 0.097 |
| **wild** q99 | 5.717 ± 0.189 | 5.880 ± 0.304 |
| **wild** p-value | **0.155 ± 0.011** | **0.033 ± 0.006** |
| wild+drift q95 / p | 4.565 ± 0.202 / 0.170 | 4.489 ± 0.188 / 0.042 |
| IID (1000 reps) q95, q99 / p | 3.212, 3.643 / 0.009 | 3.024, 3.529 / 0.001 |

- **BTC: no rejection.** 3.745 sits below even the wild q90. 154 of 1000
  volatility-preserving sign-scrambles of BTC's own returns produced a
  higher GSADF than the actual price path.
- **ETH: rejects at 95%, fails 99%** (p = 0.033). This is the one
  whole-sample result that survives — with the honest caveats that two
  correlated assets were tested (no multiplicity adjustment would leave ETH
  at ~0.066 Bonferroni) and that the drift-preserving variant gives the same
  verdict (p = 0.042).
- **Verifier cross-check:** their 200-rep wild values (BTC q95 = 4.64; ETH
  q95 = 4.61, q99 = 6.23) are reproduced within joint MC error by this
  independent 1000-rep run (BTC 4.609 ± 0.116; ETH 4.357 ± 0.097,
  5.880 ± 0.304). Same calls on every claim.
- **The retraction is the null, not noise:** the IID scheme re-run at 1000
  reps still "rejects at 99%" both assets — round 1's arithmetic was right;
  its null was wrong.

**Per-day and per-episode picture under the wild null.** Days above the
pointwise wild cv95: BTC 12.4%, ETH 12.4% (5% nominal); above wild cv99:
2.5% / 3.8% (1% nominal). Episodes (≥5 consecutive days): BTC 21 / ETH 23 at
wild cv95, 7 / 7 at wild cv99. Pointwise cv MC noise is small (median SE
±0.06 at cv95). Two honesty notes: (i) with BTC's whole-sample test not
rejecting, BTC's elevated pointwise exceedance cannot be read as significant
explosiveness — pointwise dating below is used *descriptively*, to locate
where the statistic is large, with inference carried by the event-list and
funding tests; (ii) pointwise wild cv95 is not uniformly harsher than IID
cv95 (the wild null lacks drift, lowering typical null t-stats at fixed t
even while vol-bursts raise the null *maximum*), so a few episode calls
actually appear only under the wild null — e.g. a new marginal ETH episode
2021-11-07→15. Episode sets under both nulls are committed.

## 2. Task 2 — pre-registered symmetric event list, honest hit/miss scoring

**What was wrong.** Round 1's event table was assembled post hoc (detections
mapped to narratives), counted 2 crash-side detections as confirming
sign-symmetric transience while never disclosing that 3 equally famous
capitulations (COVID Mar-2020, May-2021, FTX Nov-2022) showed zero detection,
and headlined "BSADF peaks on the exact top day" — a near-mechanical property
of the statistic (it is constructed to be large where the run-up is steepest)
with ≈ 0 independent evidential weight. That row is deleted from all round-2
claims.

**The fix: an algorithmic, citable, symmetric event list.** Cycle turning
points are dated by the Bry–Boschan turning-point algorithm with the
Pagan & Sossounov (2003, *J. Applied Econometrics* 18(1), 23–46) equity
parameters, translated months → calendar days (crypto trades 7d/week):
local-extremum window ±8 months (243d); alternation (highest peak / lowest
trough); minimum full cycle 16 months (487d); minimum phase 4 months (122d)
unless the phase contains a ≥20% log-price move within any 30-day span (PS's
"20% in a month" exception). A single declared variant, **PS-half** (all
calendar parameters halved, threshold untouched), accommodates crypto's
faster cycles and gives the funding test a usable event count. Both parameter
sets were fixed before any scoring; the algorithm sees only the price series,
never any detector output. Script: `events_round2.py`; output:
`results/round2_events.json`.

The dating rule, run blind, lands on exactly the dates market chronology
recognizes:

| | PS (primary) | PS-half adds |
|---|---|---|
| BTC | P 2017-12-16, T 2018-12-15, P 2021-11-08, T 2022-11-21 (FTX), P 2025-10-06 | P 2019-06-26, T 2020-03-12 (COVID "Black Thursday"), P 2024-03-13, T 2024-09-06 |
| ETH | P 2018-01-13, T 2018-12-15, P 2021-11-08, T 2022-06-18 (3AC/stETH), P 2024-03-11, T 2025-04-08, P 2025-08-22 | T 2016-12-05, P 2019-06-26, T 2020-03-12, P 2023-04-16, T 2023-10-12 |

The previously undisclosed capitulations are now in the scored list by
construction: COVID (2020-03-12, both assets, PS-half) and FTX (BTC
2022-11-21, both scales). Note the algorithm's arbitration of 2021: within
one 8-month window the Apr-2021 BTC top is lower than Nov-2021, so Nov-2021
is *the* dated cycle top — the exact event round 1 listed as its big miss is
what the pre-registered list demands the detector find.

**Pre-specified scoring rule.** HIT = ≥1 day of a qualifying episode (≥5
consecutive days with BSADF above the pointwise **wild** cv95) within ±30d of
the turning date. Sensitivities: ±60d, wild cv99, and the round-1 IID cv95
(for comparison with what round 1 would have scored). Sign congruence of the
matching episode (up-move for peaks, down-move for troughs) is reported but
not required. False alarms (episodes near no turning point of either scale)
are counted too.

**Scores.** Primary rule (wild cv95, ±30d); luck baseline = share of
arbitrary dates whose ±30d window contains an episode day: BTC 0.309,
ETH 0.294 (episodes cover ~12% of days and cluster).

| list | hits | peaks | troughs | vs 30% luck (binomial) |
|---|---|---|---|---|
| BTC PS | 2/5 | 1/3 | 1/2 | — |
| ETH PS | 5/7 | 3/4 | 2/3 | — |
| **pooled PS** | **7/12 (58%)** | 4/7 (57%) | 3/5 (60%) | p ≈ 0.039 |
| BTC PS-half | 4/9 | 3/5 | 1/4 | — |
| ETH PS-half | 5/12 | 3/6 | 2/6 | — |
| **pooled PS-half** | **9/21 (43%)** | 6/11 (55%) | **3/10 (30%)** | p ≈ 0.148 |

Per-event detail (hits/misses, every one): BTC hits — P 2017-12-16,
T 2018-12-15 (via the Nov-2018 downward episode), P 2019-06-26, P 2024-03-13.
BTC misses — **T 2020-03-12 (COVID: zero days above wild cv95 on the crash
side, either asset), P 2021-11-08, T 2022-11-21 (FTX), T 2024-09-06,
P 2025-10-06.** ETH hits — P 2018-01-13, T 2018-12-15, P 2021-11-08
(borderline: the new wild-only episode 2021-11-07→15, log move −0.011,
**sign-incongruent** — it is the start of the decline, not the blow-off),
T 2022-06-18, P 2024-03-11. ETH misses — T 2016-12-05, P 2019-06-26,
P 2023-04-16, T 2023-10-12, T 2025-04-08, P 2025-08-22.

Reading, honestly:

- **Bull-tops: above chance but modest.** 55–57% vs 30% luck; nominally
  p ≈ 0.04 on the primary pooled list, but BTC and ETH tops nearly coincide
  in time (Nov-2021, Mar-2024, 2017/18), so the effective independent event
  count is roughly half the nominal N and the true significance is weaker.
- **Bear-bottoms: at chance.** 3/10 on the finer list vs 30% baseline
  (p = 0.62); the only trough hits are Dec-2018 (both assets — the same
  market event) and ETH Jun-2022. COVID, FTX, and every 2023–2025 bottom
  are clean misses. **Round 1's sign-symmetry evidence does not survive
  symmetric scoring.** (Small mitigant, stated not celebrated: fast 2–3-day
  crashes structurally cannot satisfy the pre-specified 5-consecutive-day
  rule; a crash-tuned rule might do better, but designing one now, after
  seeing these misses, would be exactly the post-hoc move this round
  eliminates. Left as a genuinely pre-registerable question for new data.)
- Sign congruence: 6/7 primary-list hits congruent (ETH Nov-2021 the
  exception); congruent-only hit rates are 6/12 and 8/21.
- Under wild cv99 nearly everything dies (pooled PS 3/12, PS-half 3/21).
  Under the round-1 IID cv95 the scores are essentially unchanged (6/12,
  8/21 — the borderline ETH Nov-2021 episode exists only under the wild
  pointwise cv) — the event-level weakness is not an artifact of the
  stricter null; round 1's table looked strong because it was curated, not
  because its null was loose.
- Episodes *not* near any dated turn: BTC 15/21, ETH 16/23. All sit in
  directional sub-cycle legs (2017 bull sub-legs, Dec-2020→May-2021,
  Nov-2015, Jun-2016, May-2019, Dec-2023, Nov-2024 post-election), none in
  quiet ranges — consistent with the verifier's round-1 audit. The honest
  characterization: **the detector flags parabolic phases, which only
  sometimes terminate at cycle turning points.** As a cycle-turn detector it
  is weak; as a parabolic-phase flag it remains coherent.

**Disclosed limitation of the event list.** The May-2021 crash — one of the
three capitulations the verifier flagged — does not qualify as a turning
point under either pre-specified scale: the min-cycle rule removes the
Apr-2021 peak (lower than Nov-2021 within one 8-month cycle), and alternation
then absorbs the Jul-2021 trough (shallower than Mar-2020). Rather than add a
third, post-hoc scale to force it in, it is reported here outside the scored
list: **the detector shows zero cv95 exceedances on the crash side for either
asset even under the round-1 anti-conservative null** (BTC max BSADF 0.80
over May–Jul 2021; ETH crash-side max 0.83, its 18 May-2021 exceedance days
all sit on the *run-up* side, before the May-11 top). Counting May-2021 would
therefore only lower every hit rate reported above. The same disclosure
discipline applies to BTC's Jun-2022 capitulation (absorbed by alternation
into the Nov-2022 FTX trough; no detection there either).

## 3. Task 3 — funding extremity as a pre-specified discriminating variable

**Background.** The verifier's own favorable finding: the two big missed tops
(Sep–Nov-2021, Jul–Oct-2025) had *low* funding extremity (+22–24%, +7% ann.)
vs +88–113% during detected episodes — suggesting the misses are genuine
regime differences (grinding/distribution tops without positioning
extremity), not detector power failures. That was two anecdotes; here it is a
pre-specified test on the full symmetric event list. Script:
`funding_round2.py`; output: `results/round2_funding.json`.

**Design (fixed before computing).** For every PS-half turning point inside
the funding sample: F = annualized mean funding over [turn−30d, turn];
S = F for peaks, −F for troughs (toward-sign extremity — the BH mechanism
`n₂ → 1` predicts crowded longs into parabolic peaks and crowded shorts into
capitulation troughs, so S large iff the positioning mechanism is present);
E = percentile of the event's 30d funding mean within the trailing year's
rolling 30d means, flipped for troughs (secular-decline-robust version — the
verifier's 2025 confound). Tests: (T1) one-sided exact Mann–Whitney, S (and
E) higher for detector hits than misses; (T2) AUC; (T3) Fisher exact on
co-classification by a funding-only rule E ≥ 0.8 — the "does funding add
power" question in falsifiable form: if the misses are funding-quiet, funding
*confirms* the regime reading and cannot rescue them; if the misses are
funding-extreme, they were power failures and funding adds recall the price
test lacks. Both the round-2 (wild) and round-1 (IID) detectors are scored;
pooled BTC+ETH is primary with per-asset breakdowns and an explicit
dependence caveat (BTC/ETH events nearly coincide in time — the pooled N
overstates independent evidence).

**Results.** Funding-era events (N = 14 nominal; ~8 independent market
events after BTC/ETH near-duplication):

| event | S (toward-sign, ann.) | E (vs trailing yr) | wild hit? |
|---|---|---|---|
| BTC T 2020-03-12 (COVID) | **−0.40** | 0.01 | no |
| ETH T 2020-03-12 (COVID) | **−0.60** | n/a | no |
| BTC P 2021-11-08 | +0.32 | 0.60 | no |
| ETH P 2021-11-08 | +0.31 | 0.48 | yes (borderline) |
| ETH T 2022-06-18 | −0.02 | 0.86 | yes |
| BTC T 2022-11-21 (FTX) | +0.02 | 1.00 | no |
| ETH P 2023-04-16 | +0.06 | 0.78 | no |
| ETH T 2023-10-12 | −0.04 | 0.78 | no |
| BTC P 2024-03-13 | +0.34 | 1.00 | yes |
| ETH P 2024-03-11 | +0.31 | 1.00 | yes |
| BTC T 2024-09-06 | −0.00 | 1.00 | no |
| ETH T 2025-04-08 | −0.02 | 0.97 | no |
| ETH P 2025-08-22 | +0.08 | 0.67 | no |
| BTC P 2025-10-06 | +0.06 | 0.48 | no |

- **T1 (primary): S higher for hits — p = 0.053, AUC = 0.80** (hit median
  +0.31, miss median +0.01). Per-asset: BTC p = 0.17 (only 1 hit),
  ETH p = 0.07. Round-1 detector: p = 0.146.
- **T1 secular-robust: E — p = 0.21** (AUC 0.67). The relative-percentile
  version does NOT discriminate, mostly because E ≈ 1 at troughs is
  near-mechanical (funding is always at its most negative near bottoms).
- **T3 co-classification (E ≥ 0.8 vs detector): Fisher p = 0.22** — no
  significant agreement. A funding-only rule would "flag" several
  detector-missed troughs (FTX, 2024-09, 2025-04 all E ≥ 0.97) but at tiny
  absolute magnitudes (|F| ≤ 2% ann.) — so funding does not *rescue* the
  price test's misses, and it also does not formally co-classify.
- **The verifier's window-level contrasts replicate exactly:** detected
  Jan–Feb-2021 windows +85%/+109% ann. (E = 1.00 both) vs missed
  Sep–Nov-2021 run-ups +21%/+20% (E = 0.43/0.35) and 2025 run-ups +7%/+6%
  (E = 0.59/0.51). Corrected-episode-level funding table also committed
  (every 2020-21 melt-up episode +49% to +172%; the one crash-side episode
  with coverage, ETH Jun-2022, −7.5%).
- **Honest complication the anecdotes hid:** in the final 30 days before the
  top, BTC Nov-2021 funding was +32% ann. — indistinguishable from the
  *detected* Mar-2024 peaks (+31/34%). The "grinding tops lack positioning
  extremity" pattern is real over multi-month run-up windows but not in the
  last month before the top. And COVID shows S strongly *negative*
  (positioning crowded the wrong way — longs — into the crash): consistent
  with exogenous-news crashes not being BH-transient episodes, but that
  reading is post-hoc and flagged as such.

**Verdict on Task 3:** directionally supportive of the discrimination
hypothesis (AUC 0.80; every big-S event is a hit or Nov-2021), but one
borderline p = 0.053 on one pre-specified comparison with ~8 independent
events, unstable across the robust variant (p = 0.21) — **suggestive, not
established.** It earns a pre-registered confirmation test on future
events, not a claim.

## 4. Honest overall assessment after the corrections

**What round 1 claimed vs what survives:**

| round-1 claim | round-2 status |
|---|---|
| "Both series reject the always-ergodic null at 99%" | **RETRACTED.** BTC p = 0.155 (no rejection at any level); ETH p = 0.033 (95% only, one of two correlated assets) |
| Event table: ~12 documented events detected, several "on the exact top day" | **REPLACED** by pre-registered symmetric scoring: 58% primary / 43% finer vs 30% luck; "exact top day" deleted as mechanical |
| Crash-side detections "specifically match sign-symmetric transience" | **RETRACTED.** Trough sensitivity 3/10 = luck baseline; COVID and FTX cleanly missed |
| Funding mechanism check "passes strongly" | Downgraded to **suggestive**: hits vs misses AUC 0.80, p = 0.053, not robust to the secular-decline control |

**Is anything left?** Yes, three specific things, none of them the round-1
headline: (i) ETH's whole-sample explosiveness survives the fair null at
95%; (ii) bull-side parabolic phases are flagged above chance and remain
tightly associated with extreme positioning (+49% to +172% ann. funding in
every 2020-21 melt-up episode); (iii) the funding-discrimination hypothesis
— parabolic (BH-transient-like) tops carry positioning extremity that
grinding tops lack — made one correct pre-specified prediction at p ≈ 0.05.
Against this: the theory's most distinctive testable signature here
(sign-symmetric transience — crashes as mirror-image explosive episodes) is
exactly the part that failed symmetric scoring, and the whole-sample
evidence is now one marginal asset.

**Recommendation: continue at reduced priority, one round, with a narrow
pre-registered target.** The honest posture is that this operationalization
currently supports "crypto bull manias are locally explosive, positioning-
crowded episodes (ETH-significant, BTC-not)" — a much smaller claim than
round 1's, and one that mainstream bubble econometrics already makes
without the BH machinery. The BH-specific value now rests entirely on the
funding/positioning discrimination channel (the one thing PSY-style
econometrics does not predict). Next round should therefore be a single
pre-registered confirmation: fix the S-statistic, the event rule, and a
one-sided threshold now; score it on new events (and/or extend to other
perp markets with independent cycles — SOL etc. — mindful that crypto
cross-correlation limits true independence) and on a crash-tuned episode
rule specified in advance. If that fails, this application should be
closed out as "negative after correction" without further patching.

**Method lesson recorded for the program:** both round-2 downgrades came
from the same root — evaluating a detector against materials it helped
select (its own null's episode list; its own hits' event narratives). The
fixes (volatility-preserving null; dating rule blind to the detector) were
cheap and each reversed a headline. Pre-registration is not paperwork; it
was worth 2σ of honesty here.

## 5. Files added this round

- `wild_null.py` — wild/IID/drift-wild bootstrap nulls, 1000 reps, MC-SEs →
  `results/round2_significance.json`, `results/round2_null_{btc,eth}.csv`,
  `results/round2_null_gsadf_{asset}_{null}.npz`
- `size_check.py` — GARCH(1,1) empirical-size verification of the null choice
  → `results/round2_size_check.json`
- `events_round2.py` — Pagan–Sossounov/Bry–Boschan symmetric event dating +
  pre-specified scoring → `results/round2_events.json`
- `funding_round2.py` — funding-extremity discrimination tests →
  `results/round2_funding.json`

Reproduction: `python wild_null.py && python events_round2.py &&
python funding_round2.py && python size_check.py` (numpy + pandas + scipy;
seeds fixed; the wild-null run is ~50 min, the size check ~45 min).

## 6. References

- Harvey, D.I., Leybourne, S.J., Sollis, R. & Taylor, A.M.R. (2016), "Tests
  for explosive financial bubbles in the presence of non-stationary
  volatility", *Journal of Empirical Finance* 38, 548–574.
- Pagan, A.R. & Sossounov, K.A. (2003), "A simple framework for analysing
  bull and bear markets", *Journal of Applied Econometrics* 18(1), 23–46.
- Phillips, P.C.B., Shi, S. & Yu, J. (2015), "Testing for multiple bubbles",
  *International Economic Review* 56(4).
- Bry, G. & Boschan, C. (1971), *Cyclical Analysis of Time Series*, NBER.
