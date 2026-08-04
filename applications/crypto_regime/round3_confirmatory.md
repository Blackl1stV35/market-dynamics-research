# Crypto regime dichotomy — Round 3: pre-registered confirmatory test

Status: ROUND-3 CONFIRMATORY NOTE. 2026-08-04. Branch
`applications/crypto-regime-dichotomy`. Pre-registration:
`round3_preregistration.md`, committed as `09e6275` **before any
out-of-sample data existed on disk** (`round3_fetch.py` ran afterwards).
Prior rounds: `methodology_and_firstpass.md` (round 1), `VERIFICATION.md`
(adversarial), `round2_corrections.md` (round 2).

---

## Headline

**The mechanism claim replicated. The tradeable claim failed, decisively.**

| pre-registered test | result | verdict |
|---|---|---|
| **TEST A** — funding extremity discriminates detector hits from misses at cycle turning points | A1 pooled MW **p = 1.8 × 10⁻⁵** (AUC 0.666); A2 cluster-level Wilcoxon **p = 0.0156**, 6/6 independent episodes positive | **PASS** |
| **TEST B** — the same signal, traded, survives realistic costs | mean net **−16.4 % per 30-day trade**; B1 p = 0.92, B2 p = 0.104, B3 fail | **FAIL** |

Per the pre-registered decision table (`round3_preregistration.md` §4): *"A
passes, B fails → **Statistically real, not implementable.** Report as a
scientific result with an explicit 'not tradeable' label."*

That is the verdict. And the failure of B is not marginal: costs are
**irrelevant** to it. Round-trip cost moves the mean by 10 bps between the
optimistic and stressed assumptions (−16.27 % vs −16.57 %) while the price
term is −20.9 %. The signal does not lose to fees; it loses to the market, by
two orders of magnitude more than any fee could matter. **7 of 93
pre-registered trades lost more than 100 % of notional** — at 1× on a perp
those are liquidations, not drawdowns.

## 1. What counts as out-of-sample here, and what does not

There is no new calendar time: rounds 1–2 ran to 2026-08-02 and today is
2026-08-04. The holdout is therefore **new assets**, which round 2 itself
nominated. Both halves of the honest statement, as promised in the
pre-registration:

- **It is a real holdout against the failure mode round 2 diagnosed.** Round
  2's two downgrades both came from evaluating a detector against materials it
  helped select. No altcoin series, turning point, episode or funding number
  had ever been looked at in this thread; the entire spec — statistic, null,
  window, threshold, event rule, trade rule, cost model, decision table — was
  frozen and committed before `round3_fetch.py` ran.
- **It is not a holdout of independent market history.** These assets co-move
  with BTC/ETH and their cycles coincide. The clearest quantification is
  internal to the analysis: **471 turning points across 67 assets collapse
  into 7 calendar clusters** (45-day single-linkage). The effective number of
  independent market episodes is ~6–7, not 471. Every p-value below must be
  read against that.

**Panel.** All 67 Binance USDT perpetuals onboarded ≤ 2020-12-31 (excl.
BTC, ETH, and the DEFI basket). No ranking, no liquidity screen, no
selection; `SETTLING` contracts kept to avoid survivorship bias. All 67
fetched successfully — **zero data-availability exclusions, zero deviations
from the universe rule.** 2049–2421 daily bars each, 2019-12-19 → 2026-08-04.

**Deviations from pre-registration:** one, minor. §4 specified an "exact"
Mann–Whitney for A1; at n = 471 the exact permutation distribution is not
computable, so the asymptotic (tie-corrected) version was used. Recorded
here rather than absorbed silently. No other parameter, threshold, statistic
or rule was changed after the first out-of-sample number was computed.

## 2. TEST A — the confirmatory result (PASS)

S = toward-sign annualised funding over [turn − 30d, turn], frozen from round
2. Hits = a ≥5-day BSADF > wild-cv95 episode within ±30d of a PS-half
Bry–Boschan turning point.

| | hits | misses |
|---|---|---|
| n | 59 | 412 |
| mean S | **+0.318** | +0.110 |
| median S | **+0.179** | +0.033 |

**A1 (pooled):** one-sided MW **p = 1.78 × 10⁻⁵**, AUC = 0.666. Passes.
**A2 (cluster-level, dependence-robust):** 6 usable clusters, `d = mean S(hits)
− mean S(misses)` positive in **6 of 6**, one-sided Wilcoxon **p = 0.0156**.
Passes.

| cluster | hits | misses | S(hit) | S(miss) | d |
|---|---|---|---|---|---|
| 2020-08 → 2020-11 | 1 | 12 | +0.495 | +0.037 | +0.458 |
| 2020-12 → 2022-01 | 21 | 69 | +0.648 | +0.407 | +0.240 |
| 2022-03 → 2022-06 | 2 | 22 | +0.040 | −0.063 | +0.103 |
| 2022-08 → 2024-04 | 11 | 170 | +0.246 | +0.121 | +0.125 |
| 2024-11 → 2025-04 | 21 | 66 | +0.100 | +0.096 | **+0.004** |
| 2025-06 → 2026-04 | 3 | 35 | −0.065 | −0.205 | +0.140 |

Round 2's borderline p = 0.053 on 14 events has therefore **replicated
out-of-sample** on an event list ~34× larger, and did so with the statistic,
window and threshold all fixed in advance. That is a genuine positive and the
first thing in this thread to survive a proper pre-registered test.

**Four things that keep it from being more than it is, stated up front:**

1. **A1's p-value is dependence-inflated and should not be quoted.** With ~6–7
   independent episodes, the honest version of Test A is A2: *"in 6 out of 6
   independent market episodes, funding was more extreme at detector hits than
   at detector misses."* That is a sign test with a floor of 2⁻⁶ = 0.0156 —
   **A2 passed at exactly that floor, with no margin.** One negative cluster
   would have given p = 0.109 and failed the round.
2. **Effect size shrank.** Round 2 reported AUC 0.80 on 14 hand-era events;
   out of sample it is 0.666. That is the usual fate of an in-sample effect
   size, and 0.666 is a weak classifier.
3. **One of the six clusters is a null in disguise** (d = +0.004 over the
   entire 2024-11 → 2025-04 episode, on 21 hits and 66 misses — the largest
   hit count in the panel). The sign test counts it; substantively it is zero.
4. **The result is close to mechanical, and it is not Brock–Hommes-specific.**
   BSADF fires on steep run-ups; steep crypto run-ups are financed by crowded
   leveraged longs, who pay funding. "Parabolic price ⇒ extreme funding" is
   nearly definitional for any trend-chasing or herding mechanism. The round-1
   verifier said exactly this ("near-tautological as evidence… cannot
   distinguish BH fitness-switching from generic trend-chasing") and round 3
   confirms the association without touching that objection. Test A confirms a
   co-occurrence, not the BH switching mechanism.

## 3. TEST B — implementability (FAIL)

Rule R3-TRADE, frozen in advance: short at the close of day *t* when *t* is the
≥5th consecutive day above cv95, the episode is bull-side, and trailing-30-day
annualised funding ≥ +0.25; hold 30 days; one position per asset. The
detector is strictly causal (the wild-bootstrap cv at day *t* depends only on
returns through *t* — verified and stated in the pre-registration), so this
is a genuine real-time rule, not a hindsight backtest.

**93 trades, 36 assets, 2020-08-05 → 2024-12-07. 86 % of them in 2021.**

| | value |
|---|---|
| mean price component (short) | **−0.209** |
| mean funding carry received | +0.0484 |
| **mean net, 30 bp round-trip (primary)** | **−0.1637** |
| mean net, 20 bp (optimistic) | −0.1627 |
| mean net, 50 bp (stressed) | −0.1657 |
| median net | −0.0011 |
| win rate | 0.495 |
| std of net | 0.624 |
| trades worse than −100 % (liquidation at 1×) | **7 / 93** |
| worst trade | **−287 %** (FTMUSDT, entry 2021-01-31) |

- **B1 (absolute edge):** block-bootstrap p = 0.9195, one-sided 95 % lower
  bound −0.386. **Fail.**
- **B2 (beats matched-random entry):** signal −0.164 vs asset-and-year-matched
  placebo −0.273, p = 0.104. **Fail** (and note this is the *most* favourable
  number in the whole economic section — see §5).
- **B3 (magnitude gate ≥ +1 %):** mean is −16.4 %. **Fail.**

By year: 2020 n=2 +27.4 %; **2021 n=80 −22.3 %**; 2023 n=4 +13.3 %;
2024 n=7 +21.9 %. The rule is one bet — short altcoins during the 2021 melt-up
— repeated 80 times.

**S4 decomposition.** The only large, stable, positive quantity anywhere in
Test B is the funding carry: **+4.84 % per 30-day hold, ≈ +59 % annualised.**
It is real, but it is not this thread's finding and not this thread's signal.
Harvesting it requires a delta-neutral spot-vs-perp basis structure that was
never studied here, it is the most crowded trade in crypto, and §4 shows the
detector contributes nothing to locating it.

**S5 ablation — the detector does not earn its keep.** Dropping the two BSADF
conditions and keeping only "funding ≥ +25 %" gives 842 trades at mean net
−11.7 %. The full rule is **worse** than the funding-only rule (−16.4 % vs
−11.7 %). Whatever the explosive-root detector adds, it is negative. This is
the ablation that decides whether the Brock–Hommes operationalization has any
implementable content, and the answer is no.

## 4. Pre-declared secondaries

**S1 — whole-sample GSADF (descriptive).** 15 of 67 assets reject at 5 %
against 3.35 expected; median p = 0.243. Lowest: ETC 0.002, YFI 0.004, ZRX
0.006, BNB 0.010. Read honestly this is *not* 15 independent rejections — it
is one market tested 67 times. And the pointwise picture cuts the other way:
the mean share of days above cv95 is **2.9 % against a 5 % nominal**
(median 2.0 %; only 11 of 67 assets exceed 5 %; **10 assets produce zero
qualifying episodes at all**). On a broad panel the average crypto asset is
*less* explosive than its own volatility-matched null. The "crypto is
structurally explosive" reading survives only as a statement about a minority
of assets in a minority of periods.

**S2 — the crash-tuned rule, specified in advance (FAILS).** Round 2 deferred
this deliberately: fast crashes cannot satisfy a 5-day rule, and designing the
fix after seeing the misses would have been post hoc. Pre-registered here as
"troughs, ≥2 consecutive days". Trough hit rate rises 5.8 % → 11.2 %, but the
matched luck baseline for a 2-day rule rises further, 7.9 % → **13.4 %**.
Scored properly the crash rule lands **below** its own baseline (binomial
p = 0.86). *(One mechanical correction, recorded: `round3_tests.py` compared
the 2-day rule against the 5-day baseline; `round3_addenda.py` computes the
matched baseline. No threshold or rule changed.)* **Round 2's deferred
question is now answered, negatively: the crash side is not a tuning problem.**

**S3 — hit rates.** Pooled 59/471 = 12.5 % vs 7.9 % luck. Peaks 46/247 =
**18.6 %**; troughs 13/224 = **5.8 %, below the luck baseline.** The round-2
asymmetry replicates exactly: bull-side above chance, bear-side at or under
chance. The theory's most distinctive claim — sign-symmetric transience,
`|x| → ∞` in both directions — remains refuted, now on 224 out-of-sample
troughs instead of 10.

## 5. Post-hoc checks (cannot change the verdict; reported so the failure is not misread)

- **The mirror trade is not a hidden edge.** Flipping R3-TRADE to long gives
  mean +15.8 % — but the asset-and-year-matched placebo gives **+27.0 %**
  (p = 0.911 that the signal beats it), and the *median* long trade is
  −0.5 %. Buying during a detected parabolic episode was worse than buying
  the same coin on a random day of the same year. The sign flip fails too.
- **Direction of information, quantified.** 30-day forward price return after
  a signal is +20.9 % vs +29.5 % after matched-random entry: the signal marks
  moments **8.6 pp less bullish than typical** (p = 0.161). So there is a
  faint whiff of "local top" information — the right sign, consistent with
  B2's p = 0.104 — but it is not significant, and it is an order of magnitude
  too small to overcome a +21 % base drift. This is the strongest honest
  statement available and it is still not an edge.
- **The tempting cherry-pick, named so it is not made.** Excluding 2021 turns
  the short rule into +20.1 % per trade on 13 trades. Dropping the one period
  that contains 86 % of the sample, after seeing the result, is precisely the
  move rounds 2 and 3 exist to prevent. It is not a result.

## 6. Verdict and recommendation

**Is this a real, cost-surviving, implementable edge? No — and not by a
narrow margin.**

- The *statistical* claim round 2 nominated for confirmation replicated. It
  is worth recording: pre-registered, out-of-sample, dependence-robust,
  6/6 episodes. But its honest strength is a 6-observation sign test at the
  floor, its effect size halved out of sample, and its content — parabolic
  price moves coincide with crowded leveraged positioning — is close to
  mechanical and is not evidence for Brock–Hommes over generic herding.
- The *economic* claim fails at every gate and by a margin that no cost
  assumption, position-sizing rule, or execution improvement could touch. The
  detector is additionally *worse than useless* on top of the funding filter
  (S5), the crash side is below baseline (S2, S3), and the sign flip loses to
  random entry (§5).

**Recommendation: close the application out.** Round 2's instruction was
"close out as negative after correction" if the confirmation failed; the
outcome is slightly subtler — the mechanism confirmation passed and the
implementability question failed — but the practical conclusion is the same
and stronger, because the failure this round is not a power problem. There is
nothing here to trade, the ablation shows the theory-derived component
subtracts value, and a round 4 would be patching. The durable outputs of the
thread are: (i) round 1's methodological finding that with a statistical
fundamental only the explosive boundary is identified, not g's level; (ii)
round 2's demonstration that the IID null over-rejects ~11× and that
pre-registration was worth ~2σ of honesty; (iii) round 3's confirmed but
mechanical funding/parabolicity association, and its clean negative on
tradeability. No further rounds.

**Method lesson for the program, consistent with round 2's:** the two tests
that mattered most were the ones that could only be run because they were
fixed in advance — the crash-tuned rule (S2), which round 2 correctly refused
to design post hoc and which fails once given a matched baseline, and the
ablation (S5), which took a passing statistical result and showed the
theory-derived half of the signal was subtracting value. **A statistically
confirmed mechanism and a tradeable edge are different objects, and this round
is the clean demonstration: Test A passed at p = 1.8 × 10⁻⁵ on the very same
signal whose trading rule lost 16 % a trade.**

## 7. Files

- `round3_preregistration.md` — the frozen spec (commit `09e6275`, before data)
- `round3_fetch.py` — universe rule + panel download → `data/crypto/round3_perp/`
  (+ `manifest.json`)
- `round3_detect.py` — frozen detector (BSADF, 500-rep wild bootstrap, episodes,
  PS-half dating) → `results/round3/<SYM>.csv`, `results/round3_detect.json`
- `round3_tests.py` — Tests A and B + S1–S5 → `results/round3_tests.json`,
  `results/round3_events.csv`, `results/round3_trades.csv`
- `round3_addenda.py` — S2 matched baseline + post-hoc checks →
  `results/round3_addenda.json`
- `round3_report_tables.py` — formats the tables in this note

Reproduction: `python round3_fetch.py && python round3_detect.py &&
python round3_tests.py && python round3_addenda.py` (numpy + pandas + scipy +
requests; seeds fixed; the detector is ~60 min on 10 cores).
