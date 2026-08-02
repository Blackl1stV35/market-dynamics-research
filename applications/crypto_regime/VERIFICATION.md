# Adversarial verification — crypto regime dichotomy first pass

Verifier: independent adversarial pass, 2026-08-02. Target:
`methodology_and_firstpass.md` + `estimate.py` / `structural_fit.py` /
`funding_check.py` / `fetch_data.py` + `results/`. This is the program's first
theory-to-real-markets bridge, so it was checked harder than a proof note,
with priority on multiple-testing / post-hoc-matching risk.

**Overall verdict on the headline claim ("promising enough to continue"):
DOWNGRADED — continue, but two of the three headline numbers do not survive
scrutiny as stated.** Nothing fabricated; implementation correct; data real;
the negative results are genuinely negative; but the whole-sample 99%
rejection is an artifact of an anti-conservative null, and the event table
overstates its own evidential weight.

## 1. Multiple testing / post-hoc matching — MIXED, headline finding

- The full episode lists ARE committed (`results/layer1_episodes.json`):
  BTC 20 / ETH 15 episodes at cv95, BTC 14 / ETH 7 at cv99. The doc's table
  discusses 12; the funding table surfaces 4 more. The ~15 never-discussed
  cv95 episodes were checked one-by-one against market history: all coincide
  with genuine sharp directional moves (Nov-2015 BTC spike, Jan-2017 $1k
  blow-off with peak on the local top 2017-01-04, 2017 bull sub-legs,
  Dec-2018 second capitulation, May-2019 rally, Sep/Dec-2018 ETH legs).
  **No quiet-period false alarms exist — the cherry-picking worry in its
  strong form is absent.** But the event list was not pre-registered, and no
  independent citable source defines it; the table maps detections to
  narratives, not events to outcomes.
- "Peak on the exact top day" (6-7 rows) is **mechanical**: BSADF_t uses data
  through t and necessarily peaks where the run-up is steepest, i.e. at the
  local top. The doc concedes this in prose but still headlines it in the
  table. Evidential weight ≈ 0; drop from any future summary.
- **Selective crash-side scoring (not disclosed): famous crashes are 2/5.**
  Verified from `layer1_btc.csv`/`layer1_eth.csv`: Mar-2020 COVID (BTC max
  BSADF −0.22 vs cv95 0.91), May-2021 (crash days: 0 above cv95), Nov-2022
  FTX (0.03 vs 1.07) produced **no** detection; only Nov-2018 and Jun-2022
  did. The doc counts the 2 hits as sign-symmetry confirmation and never
  tabulates the 3 misses. (Partly principled excuse — 2-3-day crashes cannot
  satisfy the 5-consecutive-day rule — but that is post-hoc and unstated.)
- Base rate: 12.0%/10.7% of all days are above cv95 (verified), so any famous
  date has ~1/8 chance of being covered by luck; the real (and non-novel)
  content is that episodes cluster in parabolic phases — consistent with the
  existing crypto-PSY literature the doc defers cross-checking against.

## 2. GSADF/BSADF implementation and critical values

- Implementation CONFIRMED: prefix-sum ADF t-stats match direct OLS to 4 dp
  (re-derived independently at t = 900/2000/3500); GSADF 3.745/4.700
  reproduce; exceedance shares match the doc; PSY-consistent pointwise
  date-stamping; lag-0 ADF matched between data and null (self-consistent).
- IID-bootstrap null quantiles reproduce (fresh 400-rep run: q95 = 2.99,
  q99 = 3.45 vs reported 3.03/3.31; 0/400 null draws reach BTC's 3.745, so
  under *their* null the 99% claim is solid; N_MC = 200 makes the reported
  q99 noisy by ±~0.2 but not decisively).
- **The null is the weak point (headline downgrade).** The IID bootstrap
  preserves fat tails but destroys volatility clustering — the specific
  crypto feature that inflates explosive-root false positives
  (Harvey–Leybourne–Sollis–Taylor 2016). Under a wild (Rademacher) bootstrap
  — exact volatility path preserved, sign persistence destroyed, the
  standard robust null for this test — 200 reps give: **BTC GSADF 3.745 vs
  wild q95 = 4.64 → no rejection even at 95%; ETH 4.700 vs q95 = 4.61,
  q99 = 6.23 → marginal at 95%, no 99%.** The claim "both reject the
  always-ergodic null at 99%" does not survive. (A 30/90-day block bootstrap
  pushes cvs higher still, but that null is contaminated by the alternative;
  wild is the fair benchmark.)
- Episode level, the signal survives in weakened form: days above wild cv99
  = 2.3% (BTC) / 3.2% (ETH) vs 1% nominal, and 6 of the 12 table rows retain
  ≥5-day wild-cv99 episodes (BTC Dec-2017 — peak still 2017-12-16 — and the
  Dec-2020→Feb-2021 run; ETH 2017 run, Jan-2018, Jan-2021, Mar-2024).
  Failing at wild cv99: BTC Jun-2016, Jun-2019, Apr-2021, Mar-2024, and
  **both cited crash detections** (Nov-2018, Jun-2022); ETH May-2021.
  ETH Dec-2018 (downward, uncited) survives.

## 3. Funding check — statistics correct, near-tautological as evidence

Computations verified (daily carry = 3×8h sum; baseline |funding| ≈ 10%/yr;
block-bootstrap p-values sound; ETH alignment p = 0.09 honestly shown).
But elevated positive funding during steep leveraged run-ups is close to
mechanical for *any* momentum/herding mechanism — it distinguishes "episodes
had crowded directional positioning" from "statistical artifact", which is
worth something, but it cannot distinguish BH fitness-switching from generic
trend-chasing. The doc's "not just a price-pattern tautology" overreaches.
**Verifier value-add:** funding in the *missed-top* windows is low —
Sep→Nov-2021 run-up +22%/+24% ann. (BTC/ETH), Jul→Oct-2025 +7%/+6% vs
+88%/+113% in the detected Jan-Feb-2021 episodes. This is new evidence for
the doc's interpretation (a): the misses look like genuine discrimination
(tops without positioning extremity), not detector power failure. Caveat:
the 2025 comparison is confounded by the secular post-2022 decline in
funding levels; the within-2021 contrast is the clean one.

## 4. The misses — genuinely honest

Reported plainly, quantified, verified (2025 BTC max BSADF 1.03 vs cv95
~1.28-1.33; Sep-Nov-2021 max 0.43, zero days above cv95). The doc explicitly
declines to adjudicate discrimination-vs-power and defines the deciding
experiment. Proper falsifiable framing — no unfalsifiable excuse-making.
Incomplete only in that the crash-side misses (§1 above) are not listed.

## 5. Structural NLS negative result — CONFIRMED sound

Algebra independently verified: φ = g·ψ ⟹ only θ = βg enters the logit,
slope closed-form given θ; EWMA identity x_{t+1} = λx_t + r_{t+1} exact under
RW; at θ̂ = 0 the fit returns ĝ = 2Rλ ≈ 1.996 mechanically — matches null
mean 1.9961 and data 1.998 (range 1.985-2.007). A real identification-failure
diagnosis, not a fitting bug; "ĝ > R² in 100% of windows is vacuous" is
correct and is a genuine caution for BHM-style estimation without cash-flow
fundamentals. Minor gap: the signed-θ diagnostic quoted in the doc (15.3%
negative windows) is not reproducible from the committed script (grid θ ≥ 0).

## 6. Data provenance — CONFIRMED

Spot checks against known history all pass exactly: BTC 2017-12-16 close
$19,103; 2021-04-13 $63,575; 2021-11-08 $67,526; 2024-03-13 $73,072;
2016-06-16 $770; 2019-06-26 $13,094; ETH 2018-01-13 $1,388; 2021-05-11
$4,173; 2021-11-08 $4,808. The 2025 peak ($124,659 on 2025-10-06) is
internally consistent. Fetch code is genuine keyless API pagination with
documented endpoint gotchas; README ranges match file contents; venue splice
(Coinbase→Binance 2017-08-17) disclosed.

## Required for the next round (before any upgrade)

1. Adopt wild-bootstrap critical values as primary; ≥1000 reps; re-state the
   whole-sample result (expect: ETH marginal, BTC negative at 95%).
2. Pre-register the event list from an independent source (published PSY
   datings of BTC/ETH or a citable market-history chronology); score both
   melt-up and crash sides symmetrically, including COVID/May-2021/FTX.
3. Delete "exact top day" from headline claims (mechanical).
4. Keep and extend the funding-conditioning result on the missed tops
   (verified here to be favorable) — it is currently the strongest genuinely
   discriminating evidence in the whole exercise.
