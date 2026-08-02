# Crypto regime dichotomy — methodology and first-pass empirics

> **SUPERSEDED IN PART — see `round2_corrections.md` (2026-08-02).**
> Adversarial verification (`VERIFICATION.md`) found the whole-sample "99%
> rejection" below to be an artifact of an anti-conservative IID-bootstrap
> null: under the fair wild-bootstrap null (HLST 2016) **BTC does not reject
> at any conventional level (p = 0.155) and ETH rejects at 95% only
> (p = 0.033)**. The §3.1 event table is replaced by pre-registered
> symmetric scoring (58% primary-list hit rate vs a 30% luck baseline;
> bull-tops ~55%, **bear-bottoms 3/10 = chance** — the sign-symmetry claim
> is retracted, and "peak on the exact top day" is deleted as mechanical).
> §3.4's funding check is downgraded to *suggestive* (AUC 0.80, p = 0.053,
> not robust to a secular-decline control). This file is kept unchanged
> below as the record of what round 1 claimed; do not cite its significance
> numbers.

Status: FIRST-PASS EMPIRICAL NOTE (exploratory, pre-adversarial-verification). 2026-08-02.
Branch `applications/crypto-regime-dichotomy`. Theory being applied:
`notes/problem3_stochastic_brock_hommes/attempt1.md` (Theorems A/B — adversarially
verified, see ROADMAP #3): the noisy Brock–Hommes two-type model is geometrically
ergodic when `g < R²` and provably transient (no stationary distribution, structurally
destabilizing) when `g > R²`, for **every** switching intensity β > 0.

This note asks: can that dichotomy be operationalized against real crypto market data,
and does anything resembling its signature appear around known bull/bear cycle events?
It is a methodology + first-look exercise, not a rigorous test. Everything is labeled
honestly; the misses are reported next to the hits.

---

## 1. What the theorem does and does not license empirically

In Model D the deviation from fundamental follows `x_{t+1} = A_{t+1} x_t + ε`,
`A_{t+1} = (g/R)·n_{2,t+1} ∈ (0, g/R)` with `n₂` the chartist share. Three consequences
frame everything below:

1. **The boundary is a root condition.** `g < R² ⟺ g/R < R`: the *maximal* local
   autoregressive root of the deviation process (the all-chartist market) is below the
   gross reference return. Since `n₂ ≤ 1`, an **observed local root above R is a
   sufficient condition (within the model) for `g > R²`** — the transient regime.
2. **At daily frequency `R ≈ 1.0001–1.0003`** (3M T-bill compounded daily), so the
   theoretical boundary is empirically indistinguishable from the *explosive-root
   boundary* "root crosses 1". The theorem, read at daily horizon, predicts that
   structural destabilization manifests as locally explosive price dynamics — which
   connects this exercise directly to the Phillips–Shi–Yu (PSY 2015) explosive-root
   bubble-dating econometrics. **Honest framing: Layer 1 below *is* PSY's BSADF
   statistic.** The added value here is not the econometrics but (a) the structural
   reinterpretation — the BH dichotomy says *why* explosive episodes are a regime and
   not just a pattern (any β > 0 sustains them once `g > R²`), and (b) the mechanism
   cross-checks (Layers 2–3): the theory demands *chartist dominance* during such
   episodes, which crypto uniquely lets us observe via perp funding.
3. **Scope limits.** The theorem is sign-symmetric (`|x| → ∞`, melt-ups AND melt-downs
   both qualify as transience) and contains **no crash/reversion mechanism** — real
   markets exit these episodes; the model says nothing about how. So the classifier can
   at best label "structurally destabilized now"; it is not a top-forecast. Also `g`
   and `R` are parameters of a stylized difference equation; any estimate is joint with
   auxiliary choices (fundamental proxy, horizon, window) made explicit below.

## 2. Operationalization: three layers, chosen and why

There is no single correct way to estimate (g, R); we picked one primary reduced-form
route plus two supporting layers, and calibrated each against a matched null instead of
trusting levels.

**Layer 1 (primary, inference-grade): explosive-root detection on raw log price.**
BSADF (backward sup ADF, lag 0): `BSADF_t = sup_s {ADF t-stat of Δp on (1, p₋₁) over
[s, t]}`, min window 90d. Critical values by Monte Carlo under an **IID-bootstrap
random-walk null** — increments resampled from the asset's own demeaned daily returns
plus its mean (fat tails preserved, serial dependence destroyed), 200 replications,
pointwise 95%/99% quantiles plus whole-sample GSADF quantiles. Rationale for making
this primary: it needs **no fundamental proxy at all**, and per §1.1 the root condition
is the exact observable content of the dichotomy boundary. Implementation verified
against direct OLS (t-stats match to 3 dp) and against a planted explosive segment
(BSADF 80 on plant vs 0.5 on clean RW). `estimate.py`.

**Layer 1a (supplementary, point-estimate): rolling AR(1) of the deviation from a
causal EWMA fundamental.** `F_t = λF_{t−1} + (1−λ)p_t` (half-life 365d),
`x_t = p_t − F_{t−1}`, 90d rolling no-intercept slope vs `R_t` (FRED DGS3MO). Key
identity derived and used throughout: under a pure random-walk null this filter gives
`x_{t+1} = λx_t + r_{t+1}` **exactly**, so the mechanical null slope is `λ = 2^{−1/365}
= 0.9981`, not 1 — a filter cannot fake explosiveness, but near-unit-root sampling
noise (±0.01 at W=90) swamps the λ-to-R gap, so this layer is descriptive only.

**Layer 2 (structural): rolling NLS calibration of Model D itself** on the EWMA
deviation, windows 730d/step 30d. Exact reparametrization found: `φ = g·ψ` is linear in
g, so only `θ = βg` enters the logit and the slope `g/R` has closed-form OLS given θ —
NLS collapses to a 1-D θ-scan (θ scanned in units of 1/sd(ψ); the raw fitness scale
saturates the logit, echoing the theory note's own diagnosis of dollar-fitness
saturation). Both the data and 100 bootstrap-RW null paths are pushed through the
identical pipeline. `structural_fit.py`.

**Layer 3 (mechanism, crypto-unique): perp funding rates as a positioning observable.**
The transient regime requires `n₂ → 1` (chartist dominance). Funding is a direct
market-priced measure of crowded directional positioning. Test: |funding| and
sign-alignment (funding sign × deviation sign) on Layer-1 episode days vs the rest,
circular-block-bootstrap p-values (30d blocks, 2000 reps). `funding_check.py`.

**Data** (all keyless/public; see `data/crypto/README.md`): BTC daily 2015-07→2026-08
(Coinbase then Binance), ETH 2016-06→2026-08, Binance perp funding 2019-09→2026-08,
FRED DGS3MO. Full 2017, 2021, 2022, 2024–26 cycles covered; funding covers 2021+.

## 3. Results

### 3.1 Layer 1 — whole-sample and episode-level

Whole-sample GSADF: **BTC 3.74** vs null q95 = 3.03, q99 = 3.31; **ETH 4.70** vs 2.93 /
3.35. Both series reject the "always-ergodic" (pure random walk, fat-tailed) null at
99%. Days above pointwise cv95: BTC 12.0%, ETH 10.7% (5% nominal); above cv99: 6.0% /
4.7% (1% nominal) — genuinely elevated and, crucially, *clustered*:

Episodes at cv99 (min 5 consecutive days), full lists in `results/layer1_episodes.json`.
Cycle tops below are **data-verified daily-close tops from this dataset**, not memory:

| Documented event (close top, from data) | Detected episode (cv99) | BSADF peak date |
|---|---|---|
| BTC 2017 cycle top **2017-12-16** ($19,103) | 2017-11-25 → 2018-01-15 (52d) | **2017-12-16 — same day** |
| BTC run-up to 2021H1 top | 2020-12-25 → 2021-01-20 + Feb episode | 2021-01-08 (BTC first crossed $40k) |
| BTC 2021H1 top **2021-04-13** ($63,575) | 2021-04-08 → 04-17 (cv95) | **2021-04-13 — same day** |
| BTC 2024 leg top **2024-03-13** ($73,072) | 2024-03-10 → 03-14 | **2024-03-13 — same day** |
| BTC 2016-06 mini-bubble top **2016-06-16** ($770, pre-DAO-hack) | 2016-06-11 → 06-19 | **2016-06-16 — same day** |
| BTC 2019 local top **2019-06-26** ($13,094) | 2019-06-21 → 06-29 (cv95) | **2019-06-26 — same day** |
| ETH 2017 100× run | 2017-03-13 → 04-09, 04-26 → 07-09 (75d) | 2017-03-16 / 2017-06-12 |
| ETH cycle top **2018-01-13** ($1,388) | 2018-01-02 → 01-15 | 2018-01-09 (4d before) |
| ETH 2021H1 top **2021-05-11** ($4,173) | 2021-05-03 → 05-17 | **2021-05-11 — same day** |
| ETH 2024 leg top **2024-03-11** ($4,065) | 2024-03-06 → 03-13 | **2024-03-11 — same day** |
| BTC Nov-2018 capitulation crash | 2018-11-20 → 11-27 | 2018-11-24 (downward explosive) |
| ETH Jun-2022 capitulation (3AC/stETH cascade) | 2022-06-13 → 06-18 | 2022-06-18 (downward explosive) |

Two points about this table, one favorable and one deflating:

- Favorable: every parabolic run-up/blow-off and two famous capitulation cascades are
  detected, and the **downward** detections (Nov 2018, Jun 2022) are *consistent with
  the theory specifically* — transience in the theorem is `|x| → ∞`, sign-symmetric,
  and trend-chasers chase down as well as up. A pure "bubble" narrative would not
  predict crash-side detections; the BH mechanism does.
- Deflating: peak-date coincidence with tops is **contemporaneous, not predictive** —
  the statistic uses data through day t, and it peaks when the run-up is steepest,
  which is mechanically near the top. Lead information is in episode *starts*
  (2017-11-25 = 21d before the 2017 top; 2020-12-16 = months of warning across 2021H1;
  2024-02-28 = 2 weeks), and a proper real-time evaluation (episode-start-only,
  out-of-sample) is future work, not claimed here.

### 3.2 The misses — reported plainly

- **No explosive signature at either Nov-2021 all-time high** (BTC close top
  2021-11-08 $67,526; ETH same day $4,808). BSADF stayed below cv95 through Sep–Nov
  2021 for both assets.
- **No explosive signature anywhere in 2025**, including the run to the dataset's
  all-time high (BTC $124,659 on **2025-10-06**) and the subsequent ~50% drawdown to
  $62.9k by Aug 2026. 2025 max BSADF = 1.03 vs cv95 ≈ 1.33. The Nov-2024 post-election
  surge ($69k→$99k) reached 1.52 briefly but never sustained 5 days above cv95.

Reading: the detector (and hence this operationalization of the dichotomy) fires on
*parabolic* phases, and the two misses are exactly the tops that market history records
as grinding/distributive rather than parabolic. Two live interpretations, undecidable
at first pass: (a) informative — those tops genuinely lacked the trend-chaser-dominance
structure, the market fell from within the "ergodic" regime, and the dichotomy
classifier is correctly distinguishing blow-off tops from distribution tops; (b)
power — daily-frequency BSADF simply lacks sensitivity to slow-motion destabilization.
Distinguishing (a) from (b) needs the funding/positioning lens applied to those windows
specifically and/or higher-frequency data. Not resolved here.

### 3.3 Layer 2 — structural calibration: a diagnosed identification failure plus one null

- **The level of ĝ is not identified against a trailing-EWMA fundamental.** Fitted
  ĝ ≈ 2.00 in every window — and the bootstrap-RW *null* gives ĝ ≈ 1.996 through the
  identical pipeline, exactly the mechanical value `2Rλ` predicted analytically. So
  "ĝ > R² in 100% of windows" is vacuous: it reflects the proxy, not chartism. This is
  a real methodological finding for anyone attempting Boswijk–Hommes–Manzan-style BH
  estimation on assets without a cash-flow fundamental: **with a statistical trend as
  fundamental, only the explosive boundary is identified, not g's level** — and the
  boundary test then coincides with Layer 1.
- Window-average implied root: data 0.99896 vs null mean 0.99797 (q95 0.99966) for BTC
  — above the null mean but inside its 90% band; the full-sample *average* dilutes
  episodes; the episode-level Layer 1 is the powered test.
- **The switching mechanism itself is undetectable in this design**: allowing the AR
  slope to depend on lagged chartist profitability (the BH logit, correct sign β > 0)
  improved in-sample SSE in ~0% of windows — *less* than the same pipeline gains on a
  random walk by overfitting (data ΔSSE/SSE ≈ 0 vs null mean 0.0002, q95 0.0008). A
  signed-θ diagnostic (contrarian direction allowed, outside the model) finds θ̂ = 0 in
  85–91% of windows and *negative* θ in nearly all the rest (BTC: 15.3% negative vs
  0.0% positive), still within overfitting noise. Honest conclusion: at daily
  frequency, fitness-dependent switching adds no measurable one-step predictive
  structure on top of the local root itself — the dichotomy's observable content lives
  in the root, not in recoverable switching dynamics.

### 3.4 Layer 3 — funding: the mechanism check passes strongly

Funding sample 2019-09+ (BTC) / 2019-11+ (ETH); episode = day with BSADF > cv95.

| statistic | BTC | ETH |
|---|---|---|
| episode days / total | 141 / 2519 | 110 / 2441 |
| mean daily \|funding\|, episode vs rest | 0.00176 vs 0.00028 (**6.2×**, p = 0.0005) | 0.00225 vs 0.00035 (**6.5×**, p = 0.0005) |
| sign-alignment (funding × deviation), episode vs rest | 0.97 vs 0.59 (p = 0.011) | 0.89 vs 0.66 (p = 0.09) |

Per-episode annualized funding: every melt-up episode ran **+39% to +172% annualized**
(vs a ~10% unconditional |level|): 2021-01 ETH +172%, 2021-02 BTC +106%, 2024-03 BTC
+51% — longs paying extreme premia to hold trend positions, i.e. the crowded
trend-chasing the model's `n₂ → 1` describes. The single collapse-side episode with
funding coverage (ETH 2022-06-13→19) shows **negative** funding (−7.7% ann.) — crowded
shorts during the downward spiral, again the sign the mechanism predicts. p-values are
circular-block-bootstrap (30d blocks), so episode clustering is accounted for; note
funding covers only 2 of the 4 major cycles, and this is an association, not an
identification of causal direction.

## 4. Honest assessment

**What worked.** (i) A defensible operationalization exists and is cleaner than
expected: the dichotomy boundary `g = R²` maps *exactly* onto the explosive-root
boundary at daily frequency — the theorem's one observable implication is precisely the
thing PSY-type econometrics can estimate, and nothing else about (g, R) is separately
identified without a real fundamental. (ii) On 10 data-verified major run-ups/tops the
transient-regime signature appears, several with BSADF peak on the exact top day, plus
two crash-side detections that specifically match the theory's sign-symmetric
transience. (iii) The crypto-unique mechanism check (funding) confirms
positioning-extremity ~6× with correct signs during flagged episodes — the regime
label is not just a price-pattern tautology.

**What didn't.** (i) Structural estimation of g's level and of the switching dynamics
failed for diagnosed, reproducible reasons (proxy nonidentification; no detectable
fitness-feedback signal at daily frequency) — the model earns its keep only through
the root boundary, not through recoverable microdynamics. (ii) Two of the four biggest
tops (Nov 2021, Oct 2025) show no signature at all; whether that's discrimination or
insufficient power is unresolved. (iii) Everything episode-level is in-sample and
contemporaneous; no predictive claim survives this pass.

**Verdict: promising enough to continue, with a specific next round.** The direction
did not hit an early wall; it produced one genuine methodological result (boundary
yes / levels no), a clean positive qualitative signature on the majority of documented
events, an equally clean pair of misses that define the discriminating experiment, and
a passing mechanism check unavailable in any non-crypto market. Recommended next
(adversarial-verification-grade) round: (1) real-time episode-start-only evaluation
with proper PSY date-stamping theory and comparison against the published crypto-PSY
literature (this pass's episodes should be cross-checked against published GSADF
datings of BTC — agreement expected but unverified); (2) the Nov-2021/2025 power-vs-
discrimination question via funding/open-interest conditioning and intraday data;
(3) sensitivity: EWMA half-life, w_min (90d here vs PSY's ≈154d rule), min-episode
length, USDT-venue vs USD-venue prices; (4) the boundary-case theory (`g = R²` is open
in attempt1.md) is empirically the relevant knife-edge — a near-boundary local theory
(drift, occupation times near unit root) would sharpen what "marginal" episodes like
Nov-2024 mean.

## 5. Files

- `fetch_data.py` — keyless data acquisition (Binance/Coinbase/FRED) → `data/crypto/`
- `estimate.py` — Layer 1: BSADF + MC critical values + rolling AR →
  `results/layer1_{btc,eth}.csv`, `results/layer1_episodes.json`
- `structural_fit.py` — Layer 2: rolling BH NLS + bootstrap null →
  `results/layer2_{btc,eth}.csv`, `results/layer2_summary.json`
- `funding_check.py` — Layer 3: funding cross-check → `results/layer3_funding.json`

Reproduction: `python fetch_data.py && python estimate.py && python structural_fit.py
&& python funding_check.py` (numpy + pandas + requests only; ~10 min total, seeds
fixed).
