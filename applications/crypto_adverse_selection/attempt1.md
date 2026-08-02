# Crypto perpetual funding as a Kyle-Back adverse-selection price — attempt 1

**Date:** 2026-08-02. **Branch:** `applications/crypto-adverse-selection`. **Status:** attempt
(Part A: theory, not yet adversarially verified by a separate pass; Part B: first-pass
empirical test, pre-registered before computation, result computed once and reported as-is).
Scripts: `data_prep.py`, `nulltest.py`, `size_check.py`, `run_tests.py`. Data reused unmodified
from `data/crypto/` (provenance: `data/crypto/README.md`); no re-fetching was needed.

**Headline, before the details:** the mapping **partially holds** at the level of economic
function (both mechanisms price the risk of standing on the other side of one-sided flow) and
**breaks down** at the level of formal mechanism (no hidden terminal value, no Bayesian
filtering, a periodic transfer payment rather than a transaction-price update, and a
many-anonymous-agent structure that the Kyle-Back single/multi-insider apparatus does not fit
cleanly — with the relevant extension theorem, Back-Cao-Willard 2000, actually predicting
*breakdown* in exactly the crowded regime funding is most extreme in). The theory-motivated
pre-registered hypothesis (H1: funding predicts return **reversal**, not continuation, once
momentum is controlled for) is **NOT supported**: 0 of 8 primary (asset x horizon) cells reach
the pre-registered significance bar, and only 4 of 8 even have the predicted sign. This is
reported as a clean null, not massaged.

---

## Part A — does the Kyle-Back mapping hold?

### A.1 The Kyle-Back object, precisely (recap, see `notes/problem4_kyle_back_uniqueness/attempt1.md`
§1.1 and `papers/microstructure_survey.md` §1.2 for the fully-cited version already in this repo)

One insider observes a private signal about a terminal value `V` (revealed at a fixed horizon
`T`); noise traders submit uninformed flow; a competitive, risk-neutral market maker observes
only the *aggregate* order flow (cannot separate insider from noise) and sets the transaction
**price** as the conditional expectation

    P_t = E[V | F_t],     F_t = cumulative signed order flow up to t.

The mechanism that matters for this application: as flow becomes more informative (a larger
fraction of it is insider-driven, or the insider's signal is sharper), the market maker's
posterior moves further per unit of flow (Kyle's lambda / the price-impact coefficient rises),
and the price move is **permanent** — it is, by construction, the best available estimate of
`V` and is *not* expected to reverse. This permanent/informational character is the
economically load-bearing part of "adverse selection" here, and it is what the
Glosten-Milgrom / Hagströmer-style spread decomposition (the methodology
`D:\HFTExperiment\PATCH_NOTES_PHASE7_05052026.md` adapted for XAUUSD) calls the
**adverse-selection component** of a quoted spread, as distinct from the **inventory**
component (a market maker's temporary price concession to manage unwanted inventory risk,
which *does* revert) and the **order-processing** component (a pure rent). This
permanent-vs-transitory split is the single most important piece of theory this attempt
carries over.

### A.2 The candidate mapping

| Kyle-Back object | proposed funding analog |
|---|---|
| hidden terminal value `V`, revealed at `T` | fair/spot price (assumed to be the perp's fundamental anchor) |
| market maker's posterior `P_t = E[V\|F_t]` | perpetual price `P_perp,t` |
| order flow `F_t` (signed, partly informed) | net crowd positioning (long/short imbalance in the perp) |
| adverse-selection component of the spread | funding rate `f_t` |
| market maker (absorbs flow, prices the risk) | basis arbitrageurs (cash-and-carry traders who take the other side of the crowd and collect/pay funding) |

### A.3 Where it holds

Both mechanisms exist to solve the same *economic problem*: when flow is one-sided, whoever
is on the other side is exposed, and the market needs a price of that exposure or the
one-sided side would face unlimited elastic liquidity for free. Both mechanisms are
*continuously operating, flow-conditioned, and self-correcting* in the loose sense that more
one-sidedness produces a larger charge. In that weak, functional sense the analogy is real —
it is not a coincidence that Hagströmer-style "compensation for one-sided flow" language and
"funding punishes crowding" trading-desk language sound alike.

### A.4 Where it breaks down (four specific, checkable points)

**(1) No hidden value, no filtering problem.** Kyle-Back's entire apparatus — the FBSDE, the
posterior `X_t`, the Kallianpur-Striebel update — exists *because* `V` is unobserved and must
be inferred from flow. Spot price is not a hidden terminal payoff being revealed at some `T`;
it is a public, continuously-observed, independently-tradeable reference updated in real time
on the same public order books the perp trades against. There is no Bayesian filtering
problem for funding to solve, because there is nothing hidden to filter. This is not a minor
technical gap — it removes the entire reason the Kyle-Back machinery (FBSDE well-posedness,
posterior dynamics, the belief-monotonicity/no-bluffing structure characterized in
`notes/problem4_kyle_back_uniqueness/`) exists in the first place.

**(2) Funding is a transfer payment on a rate, not a transaction-price update.** `P_t` in
Kyle-Back *is* the traded price; a change in `P_t` is a change in what the asset transacts at,
and it is permanent because it is the market's best estimate. Funding is layered *on top of*
whatever price the perp already trades at (itself set by the perp's own matching engine /
order book, which has its own, unstudied-here, price-formation microstructure); it is a
periodic (8-hourly) cash flow paid by one side to the other, mechanically computed from the
TWAP of the perp-index premium clamped to a band, explicitly *designed* to be pulled back
toward zero by the arbitrage it incentivizes. In Hagströmer's own permanent/transitory
language: adverse selection is definitionally the **permanent** piece; a mechanism engineered
to self-cancel is definitionally **transitory**. Funding's formal home in that taxonomy is the
**inventory** component (compensation for bearing one-sided, temporary exposure), not the
adverse-selection component — this is the single most important correction this attempt makes
to the framing in the task brief, and it is what motivates the specific (reversal, not
continuation) empirical hypothesis in Part B.

**(3) The funding formula looks at price, not flow.** Even setting aside (1)-(2): Kyle-Back's
market maker filters *order flow* to *set* a price. The funding formula filters an *existing
price gap* (perp TWAP minus index) to set a *rate*. If a Kyle-Back-style informational price
adjustment happens anywhere in this system, it would already be embedded in the perp's own
transaction price (a separate, unstudied question here) — funding is a second-order
correction on top of that, not a first-order pricing rule in its own right.

**(4) Single/few-insider structure does not fit thousands of anonymous leveraged accounts —
and the natural extension predicts breakdown exactly where funding is most extreme.** Kyle
1985/Back 1992 is one insider; the rigorously extended multi-insider case
(`papers/multiagent_statmech_survey.md` §1.1, citing Back, Cao & Willard, *Econometrica* 2000)
proves a **unique linear equilibrium exists iff the insiders' signals are imperfectly
correlated, and no linear equilibrium exists in continuous time when signals are perfectly
correlated** — the competitive "rat race" among informed traders degenerates. A crowded
funding episode is, almost by definition, the regime where thousands of participants are
trading on a *highly correlated* signal (the same momentum/narrative). If anything, the
existing theorem in this exact family says the naive many-insider Kyle-Back extension should
be expected to **break down precisely in the regime this application cares about**, not
generalize into it cleanly. This is a real, citable disconfirmation of the "just add more
insiders" fix, not a hand-wave.

**Better-fitting existing frameworks, both already used elsewhere in this repo.** (a)
Cardaliaguet & Lehalle's mean-field game of controls (`papers/multiagent_statmech_survey.md`
§1.2, arXiv:1610.09904) is structurally closer: many symmetric agents, a cost driven by the
*mean of the crowd's trading rate*, rigorous existence/uniqueness in that class — but their
price-impact mechanism is an **exogenous input**, not derived, so it does not supply a
Kyle-Back-style "price = conditional expectation" derivation either; it is a better template
for *aggregation* (many agents -> one crowd statistic) than for *why* that statistic should be
priced the way it is. (b) Brock-Hommes fitness-switching (Problem 3 in this repo,
`notes/problem3_brock_hommes_ergodicity*`) is a better fit for what an *extreme* funding print
represents: not private information asymmetrically held by one trader, but a population state
variable (fraction of chartist/momentum types `n_2 -> 1`) becoming degenerate — a herding
measure, not an information measure. This is not a new idea invented for this attempt: the
sibling application `applications/crypto_regime/round2_corrections.md` §3 already uses
exactly this framing ("the BH mechanism n_2 -> 1 predicts crowded longs into parabolic
peaks") for the same funding data. This attempt's contribution is making explicit *why* that
framing, not Kyle-Back, is the theoretically appropriate one for aggregate crowding.

### A.5 Verdict

**PARTIALLY HOLDS, with a specific and useful failure mode.** The two mechanisms solve
analogous economic problems (pricing the risk of one-sided flow) but are not the same formal
object. Funding is best formalized as a **basis-arbitrage / crowding-risk cost — the inventory
component of a spread-style decomposition, and closer in spirit to a Cardaliaguet-Lehalle-type
crowd-trading cost or a Brock-Hommes-type herding-extremity statistic — not a Kyle-Back
adverse-selection *price*.** This is not a hedge; it yields a sharp, falsifiable, and
theory-specific empirical prediction, tested in Part B: if funding is genuinely informational
(Kyle-Back-consistent), elevated funding should predict return **continuation**; if funding is
a transitory crowding/inventory cost (this attempt's conclusion), it should predict
**reversal**, and that reversal should be attributable to funding specifically, not to a
generic "big moves mean-revert" effect already captured by trailing momentum.

---

## Part B — pre-registered empirical test

*(This section states the exact spec and success criterion before results appear later in the
same section — the same order these were written in: `run_tests.py`'s hypothesis docstring
was committed, then the script was run once, then this write-up was filled in from its
output. No result in this section informed the design above it.)*

### B.1 Variables (all constructible causally as of end-of-day `t`; no look-ahead)

- `ret_t = ln(close_t) - ln(close_{t-1})` (daily log return, spot).
- `fund_t` = sum of that UTC day's funding-rate prints (~3 x 8h prints; Binance USDT-M
  perpetual, BTCUSDT/ETHUSDT). Positive = longs pay shorts = crowd net long.
- `fund_accel_t` = (7d trailing mean of `fund`, ending `t`) minus (the same, ending `t-7`) —
  a smoothed week-over-week change in funding.
- `mom7_t = ln(close_t) - ln(close_{t-7})` — momentum control.
- `of7_t` = trailing 7-day sum of `sign(ret_tau) * (volume_tau / trailing-63d-median-volume)`
  — an OHLCV-only, causally-normalized order-flow-imbalance-style proxy (the closest feasible
  analog, with only spot OHLCV available, to the signed-volume/VIO construction described in
  `D:\HFTExperiment\PATCH_NOTES_PHASE7_05052026.md` §3.4; explicitly *not* a validated
  adverse-selection estimator, since no trade-level classification is available for crypto
  spot data — flagged as weaker-grounded and used only in the exploratory H2).
- `fwd_ret_h_t = ln(close_{t+h}) - ln(close_t)`, `h in {1,3,7,14}` (pre-registered horizon
  grid; forward, strictly out of sample of every predictor above).

Sample: BTC 2019-09-10..2026-07-19 (2470-2483 usable rows depending on `h`), ETH
2019-11-27..2026-07-19 (2392-2405 rows) — full funding-covered history through the last day
with a complete 14-day forward window as of data pull (2026-08-02). BTC/ETH daily returns
correlate 0.835 and funding correlates 0.869 over the overlap — **the two assets are not
independent evidence**, consistent with the same caveat this repo's sibling application
(`applications/crypto_regime/round2_corrections.md`) already had to apply.

### B.2 Hypotheses, stated before computation

**Primary H1** (the theory-specific prediction from Part A.5): for each asset and horizon,

    fwd_ret_h_t = a + b*fund_t + c*mom7_t + eps_t   (OLS)

- H0: `b = 0`.
- Theory-consistent alternative (crowding/inventory-cost framing, this attempt's Part A
  conclusion): **`b < 0`** — elevated funding predicts subsequent reversal, beyond what
  trailing momentum alone predicts.
- Competing alternative (a genuine Kyle-Back informational/adverse-selection reading): `b >= 0`
  — funding reflects real information, so continuation.
- **Pre-registered success criterion for "H1 supported":** one-sided `p < 0.05` (circular-shift
  null, see B.3) in **>= 5 of the 8** (asset x horizon) primary cells, **and** `sign(b_hat) < 0`
  in **>= 6 of 8** cells. This bar (majority-significant *and* majority-correctly-signed) was
  fixed before the script ran; anything short of it is reported as null/mixed.

**Secondary H1b** (exploratory, no pass/fail gate — addresses the task's literal "level or
acceleration" phrasing): add `fund_accel_t` to the same regression, two-sided test on its
coefficient.

**Secondary/exploratory H2** (addresses "does an adverse-selection-style proxy have
information beyond funding alone"): add `of7_t` to the H1 regression, two-sided test on its
coefficient, and compare its sign to funding's — a continuation-signed (`> 0`), significant
`of7` alongside a null/reversal-signed funding coefficient would be a weak but real
illustration of Part A's claim that price/volume-based order flow (not funding) is the closer
analog to a genuinely informational signal. This is explicitly exploratory: no pre-registered
significance bar, reported honestly regardless of outcome, and not allowed to rescue H1 if H1
fails.

### B.3 Null / significance method, and its validation (Lesson 1 discipline)

Funding is strongly autocorrelated (measured lag-1 autocorrelation 0.80-0.83, lag-7
0.53-0.54) and `h`-day-ahead forward returns overlap for `h>1` (classic Hansen-Hodrick-style
serial correlation). Both are known conditions under which naive OLS inference (and even
Newey-West HAC standard errors, whose usual asymptotics assume the *regressor* itself is not
strongly persistent) can be badly anti-conservative — the predictive-regression analog of the
same over-sizing problem this repo's sibling application found for the GSADF unit-root test
under an IID null (`applications/crypto_regime/round2_corrections.md` Task 1).

**Method used:** hold the response and all controls at their true, jointly-observed alignment;
circularly shift *only* the tested predictor by a random offset (minimum 30-day buffer, so no
replicate can overlap the forward-return window or be a near-identity shift); refit; repeat
2000x. This preserves the tested predictor's own full persistence structure and the response's
own volatility-clustering/serial-dependence structure exactly (it is the *same* realized
series, just misaligned) while destroying only the cross-series temporal alignment under test
— i.e., exactly operationalizes "no true predictive relationship" (`nulltest.py`).

**Validated on synthetic data before trusting it (`size_check.py`), per Lesson 1:** 200
independent synthetic panels, each built from a funding-like AR(1) series (phi=0.92,
*matching or exceeding* real funding's measured persistence) and a return-like GARCH(1,1)-t5
series (`omega,alpha,beta = 0.05,0.10,0.88`, the same calibration reused from
`applications/crypto_regime/size_check.py`) — generated from **independent** RNG streams, so
the null is true by construction. Empirical rejection rate at nominal 5%, one-sided:

| h | circular-shift null | naive OLS (incl. HAC-style reasoning) |
|---|---|---|
| 1 | 5.5% | 5.0% |
| 7 | 5.0% | **27.0%** |
| 14 | 6.0% | **31.5%** |

The circular-shift null is well-calibrated at every tested horizon (within ~1 MC SE of
nominal, SE ~= 1.5%). The naive test is fine at `h=1` (no overlap) and badly anti-conservative
at `h=7,14` (5-6x over-rejection) — precisely the overlapping-window failure mode the method
was chosen to avoid. Naive/HAC p-values are still reported in the results tables below, for
contrast only; **the circular-shift p-value is the one the pre-registered criterion is scored
against.** Full numbers: `results/size_check.json`.

### B.4 Results

**H1 (primary).** Full table: `results/test_results.md` / `results/test_results.json`.

| asset | h | n | b_hat | p (circular-shift, one-sided b<0) | p (naive HAC, two-sided) |
|---|---|---|---|---|---|
| btc | 1 | 2483 | -0.117 | 0.506 | 0.942 |
| btc | 3 | 2481 | -1.088 | 0.433 | 0.789 |
| btc | 7 | 2477 | -9.583 | 0.109 | 0.241 |
| btc | 14 | 2470 | -21.157 | 0.055 | 0.095 |
| eth | 1 | 2405 | +2.241 | 0.972 | 0.183 |
| eth | 3 | 2403 | +5.508 | 0.959 | 0.134 |
| eth | 7 | 2399 | +7.737 | 0.860 | 0.280 |
| eth | 14 | 2392 | +13.310 | 0.844 | 0.292 |

**Pre-registered verdict** (`results/h1_verdict.json`): **0 of 8** cells reach `p<0.05`
one-sided; **4 of 8** even have the predicted (negative) sign. The success criterion
(>=5/8 significant AND >=6/8 correctly signed) is **not met**. **H1 is NOT supported.**

Reading it honestly, not just pass/fail: BTC alone shows a monotonically strengthening,
correctly-signed trend (`p`: 0.51 -> 0.43 -> 0.11 -> 0.055 as `h` grows), and the `h=14` BTC
cell is a genuine near-miss — checked for robustness against the arbitrary 30-day buffer
choice (`buffer in {30,60,90}` gives `p in {0.055-0.075}` across two independent seed draws,
stable, not a buffer artifact) but never crosses 0.05, let alone survives a majority-of-8 or
any multiple-testing adjustment. ETH shows the **opposite** sign at every horizon, nowhere
close to significant. The two assets disagree in direction; the theory-motivated pattern does
not replicate across the two available instruments, which given their 0.87 funding
correlation is itself a fairly strong statement that the effect, if real, is small and
asset-specific rather than a shared crowding phenomenon.

**H1b (funding acceleration, exploratory).** No horizon or asset shows anything close to
significance (all circular-shift `p > 0.30`, most `> 0.6`). Funding's rate of change carries
no detectable incremental information beyond its level in this sample. Null.

**H2 (OHLCV order-flow proxy, exploratory).**

| asset | h | b_hat (of7) | p (circular-shift) | p (naive HAC) | sign vs. funding's b |
|---|---|---|---|---|---|
| btc | 1 | +0.0002 | 0.347 | 0.568 | opposite |
| btc | 3 | +0.0005 | 0.385 | 0.540 | opposite |
| btc | 7 | +0.0005 | 0.725 | 0.795 | opposite |
| btc | 14 | +0.0009 | 0.633 | 0.695 | opposite |
| eth | 1 | +0.0003 | 0.165 | 0.431 | same |
| eth | 3 | +0.0010 | 0.139 | 0.291 | same |
| eth | 7 | +0.0028 | **0.047** | 0.078 | same |
| eth | 14 | +0.0059 | **0.005** | 0.021 | same |

ETH shows a positive (continuation-consistent), strengthening-with-horizon association between
the OHLCV order-flow proxy and forward returns, nominally significant at `h=7,14` and robust
to the buffer choice (`h=14`: `p in {0.0035-0.0075}` across `buffer in {30,60,90}`). This is
directionally the pattern Part A would predict *if* signed volume is behaving more like a
genuine informational (Kyle-Back-style) signal than funding does — but it is (a) present only
in ETH, absent in BTC, (b) not pre-registered as a strict pass/fail test, and (c) one of 8
H2 cells among 24 total tested cells in this attempt; at a full-family Bonferroni threshold
(0.05/24 ~ 0.0021) even the strongest cell (0.0035-0.0075) does not clearly survive. **Reported
as a directionally suggestive, asset-inconsistent, non-confirmatory hint, not a finding** — it
would need its own pre-registered confirmation pass on new data to be taken further, following
this repo's own established discipline for exactly this situation
(`applications/crypto_regime/round2_corrections.md` §4's "next round" recommendation).

### B.5 Honest overall assessment

The theory-specific, pre-registered primary hypothesis (funding predicts reversal, beyond
momentum, consistent with a crowding/inventory-cost reading of funding and inconsistent with a
Kyle-Back informational reading) **failed its own pre-registered bar**. What is left standing:
a BTC-only, borderline, buffer-robust-but-never-significant hint in the predicted direction at
the longest tested horizon, and an ETH-only, marginally-significant-but-not-multiplicity-robust
hint that price/volume order flow (not funding) carries a continuation-consistent signal. Both
are exactly the kind of after-the-fact salvage this repo's own prior work
(`applications/crypto_regime/round2_corrections.md`) warns against over-reading, so neither is
promoted past "worth a dedicated, separately pre-registered follow-up."

This does **not** refute Part A's mechanistic conclusion (funding still looks, on structural
grounds, more like an inventory/crowding cost than a Kyle-Back adverse-selection price) — a
transitory-cost mechanism does not have to produce a *detectable*, linear, momentum-adjusted
reversal in daily close-to-close spot returns at these specific horizons to be real; the effect
could be smaller than this test's power, could show up in the basis directly (which this
attempt could not test — no perp price series was available, only funding; see limitation
below) rather than in spot returns, or could be horizon-mismatched (funding's payment cadence
is 8-hourly; a daily-close-to-close test may be coarser than the mechanism's natural
timescale). But the specific, falsifiable prediction this attempt derived from Part A and
pre-registered **did not survive contact with the data**, and is reported as a null result,
not reframed as a partial win.

### B.6 Limitations, disclosed

- **No perpetual price series.** Only spot OHLCV and the funding rate were available; the
  basis (perp − spot) itself, which funding is a direct transformation of, could not be tested
  directly — only its downstream effect on spot returns, one inferential step removed. A
  genuinely stronger test of Part A's inventory/transitory-vs-permanent claim would test the
  basis's own mean-reversion speed against funding level/acceleration; that requires perp
  price history this attempt does not have and did not fetch (out of scope for a first pass;
  flagged as the natural next-data-acquisition step, likely available keylessly from the same
  Binance endpoints already used for `btc_funding.csv`/`eth_funding.csv`).
- **Only 2, highly correlated assets.** BTC/ETH return correlation 0.835, funding correlation
  0.869 over the shared sample — matches this repo's own recorded caveat pattern (cf.
  `d:\xauusd_system` memory: "USDJPY/GBPJPY returns correlate 0.63, not independent bets") and
  should be read the same way here: 8 primary cells are closer to 4-5 independent pieces of
  evidence than 8.
- **24 total hypothesis cells tested** (8 H1 + 8 H1b + 8 H2) in one attempt; only H1 had a
  pre-registered pass/fail bar specifically to guard against exactly this multiplicity — H1b
  and H2 are reported descriptively, not as confirmed findings, for that reason.
- **Daily resolution only.** Funding's native cadence is 8-hourly; a coarser daily aggregation
  (chosen because that is the resolution the available spot OHLCV supports) may under-power a
  genuinely faster-acting mechanism.

### B.7 Recommendation

Consistent with this repo's discipline (a null result is a valid, expected, reportable
outcome, not a failure to fix until it looks better): **do not iterate on this exact
regression spec.** If this application continues, the next round should be a single new
pre-registration, informed by but not fit to this round's near-misses: (i) fetch perp price
history (keyless, same source family) and test the basis-mean-reversion-speed version of H1
directly, which is the more theory-faithful test this attempt could not run; (ii) if pursuing
the ETH order-flow hint, pre-register it as the sole primary hypothesis on new/held-out data,
not as a secondary read of this round's own exploratory cell. Absent new data, this
application should be reported as **honestly null on its first-pass empirical test**, with
Part A's mechanistic reclassification of funding (inventory/crowding-cost, not Kyle-Back
adverse-selection) standing as the attempt's more durable output than the failed empirical
confirmation.

---

## Files

- `data_prep.py` — builds `results/panel_{btc,eth}.csv` from `data/crypto/` (reused, unmodified).
- `nulltest.py` — circular block-shift significance test (shared utility).
- `size_check.py` — synthetic-null validation, run and inspected before `run_tests.py` was
  trusted -> `results/size_check.json`.
- `run_tests.py` — pre-registered H1/H1b/H2 -> `results/test_results.{json,md}`,
  `results/h1_verdict.json`.
- Reproduction: `python data_prep.py && python size_check.py && python run_tests.py`
  (numpy/pandas/scipy/statsmodels; ~35s total on the environment this was run in).

## References

- Kyle (1985, *Econometrica*); Back (1992, *RFS*) — base model, as characterized in
  `notes/problem4_kyle_back_uniqueness/attempt1.md` §1.1 and `papers/microstructure_survey.md`
  §1.2 (both already fact-checked in this repo).
- Back, Cao & Willard (2000, *Econometrica*) — multi-insider degeneracy under correlated
  signals, as characterized in `papers/multiagent_statmech_survey.md` §1.1.
- Cardaliaguet & Lehalle (2018, *Math. Fin. Econ.*, arXiv:1610.09904) — MFG of controls / trade
  crowding, as characterized in `papers/multiagent_statmech_survey.md` §1.2.
- Brock & Hommes (1997/1998) fitness-switching, as used in this repo's
  `notes/problem3_brock_hommes_ergodicity*` and re-used for funding/crowding in
  `applications/crypto_regime/round2_corrections.md`.
- Hagströmer, Henricsson & Nordén-style bid-ask spread decomposition (order-processing /
  adverse-selection / inventory), as operationalized for XAUUSD in
  `D:\HFTExperiment\PATCH_NOTES_PHASE7_05052026.md` §2.2, §6.2 (methodology adapted here, not
  copied — that decomposition was built for a bid-ask-spread market, not a funding-rate one;
  Part A.4(2) is exactly the argument for why only the *taxonomy* (permanent vs transitory)
  transfers, not the feature construction itself).
- Harvey, Leybourne, Sollis & Taylor (2016, *J. Empirical Finance*) — over-sizing of naive
  bootstrap nulls under volatility clustering; motivates the same discipline applied here to a
  predictive-regression test, as it was applied to a unit-root test in
  `applications/crypto_regime/round2_corrections.md`.
