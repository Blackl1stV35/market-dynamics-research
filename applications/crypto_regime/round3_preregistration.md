# Round 3 — PRE-REGISTRATION (written and committed BEFORE any new data is fetched)

Status: PRE-REGISTRATION. 2026-08-04. Branch `applications/crypto-regime-dichotomy`.
Written after reading `methodology_and_firstpass.md` (round 1), `VERIFICATION.md`
(adversarial pass) and `round2_corrections.md` (round 2), and **before** fetching,
plotting, or computing anything on the out-of-sample data defined in §1.

This document is the whole point of round 3. Round 2's own recommendation was:

> "Next round should therefore be a single pre-registered confirmation: fix the
> S-statistic, the event rule, and a one-sided threshold now; score it on new events
> (and/or extend to other perp markets with independent cycles — SOL etc. …) and on a
> crash-tuned episode rule specified in advance. If that fails, this application should
> be closed out as 'negative after correction' without further patching."

Everything below is fixed now. **No statistic, threshold, window, cost, or universe
rule may be changed after the first out-of-sample number is computed.** Any deviation
forced by data availability will be recorded in `round3_confirmatory.md` as a
deviation, with the reason, not silently absorbed.

---

## 0. Why an asset holdout, and why that is the only honest option

Rounds 1–2 used **BTC and ETH only**, on data running to 2026-08-02. Today is
2026-08-04. There is therefore **no new calendar time available** — a
time-holdout replication is impossible (two extra days). The only genuinely
un-inspected data of the right kind is **other perpetual-swap markets**, which
round 2 itself nominated ("extend to other perp markets … SOL etc.").

What this buys, stated precisely, with the limitation stated in the same breath:

- **It is a real holdout in the sense that matters for the failure mode round 2
  diagnosed.** Round 2's two downgrades both came from evaluating a detector against
  materials it helped select. No altcoin price series, funding series, turning point,
  or episode has ever been looked at in this thread. Every design choice below was
  made from BTC/ETH results alone. The altcoin panel cannot have contaminated the
  spec, because the spec is frozen in this file before the panel is downloaded.
- **It is NOT a holdout in the sense of independent market history.** Crypto assets
  co-move with BTC/ETH at ~0.7–0.9 daily correlation, and cycle turning points cluster
  in the same calendar months (Nov-2021, Jun-2022, Mar-2024 …). The out-of-sample
  *series* are new; the underlying *market events* are substantially the same events.
  This is the single biggest caveat on round 3 and it is why §3 pre-specifies a
  cluster-level test in addition to the pooled one, and why no result here will be
  reported as N≈350 independent observations.

Both sentences above will be repeated in the findings note regardless of outcome.

## 1. Out-of-sample universe (fixed rule, no selection step)

**U:** every Binance USDT-margined **PERPETUAL** contract with
`onboardDate <= 2020-12-31`, **excluding** `BTCUSDT` and `ETHUSDT` (used in rounds
1–2) and excluding `DEFIUSDT` (a basket index, not an asset). Contracts with status
`SETTLING` are **kept** if their history is still served, to avoid survivorship bias;
any symbol whose klines or funding history cannot be retrieved is listed by name in
the findings note as a data-availability exclusion.

As of the exchangeInfo snapshot taken while writing this file, that rule names **67
symbols** (70 perps onboarded ≤ 2020-12-31, minus BTC, ETH, DEFI). The list is
enumerated by the fetch script, not hand-curated. **There is no ranking, liquidity
screen, market-cap screen, or any other selection: the rule takes all of them.**

**Price series = the perpetual's own daily klines** (`fapi/v1/klines`, 1d, UTC close),
not spot. Reasons, both fixed in advance: (i) it is the instrument that is actually
tradeable and the instrument the funding rate belongs to, so the economic test in §4
is computed on the real instrument; (ii) it avoids spot-listing survivorship and
spot/perp basis mismatch. Minimum history to enter the analysis: **≥ 1200 daily bars**
(≈3.3 years), enough for the 90-day BSADF burn-in plus the ±121-day event-dating
windows.

**Funding series:** `fapi/v1/fundingRate`, full history from onboarding, 8h cadence,
aggregated to a daily rate as `sum of the day's funding payments` (identical to
rounds 1–2's `daily_funding`).

## 2. Frozen detector (identical to round 2 — no re-tuning is permitted)

| component | frozen value |
|---|---|
| statistic | BSADF (backward sup ADF, PSY 2015), lag order 0, on log close |
| minimum ADF window `w_min` | **90 days** |
| null | **wild (Rademacher) bootstrap**, HLST 2016 scheme: `y*_t = Σ_{j≤t} w_j r_j`, `w_j` IID ±1, on the asset's own daily log returns |
| bootstrap replications | **500 per asset** (round 2 used 1000 on 2 assets; 500 × 67 assets is the compute-feasible choice, declared now; the Monte-Carlo SE of the pointwise q95 will be reported) |
| critical value | **pointwise cv95** (95th percentile of the null BSADF at each t) |
| episode | **≥ 5 consecutive days** with BSADF_t > cv95_t |
| HIT for a turning point | ≥ 1 episode day within **±30 days** of the turn |

Note on real-time validity, checked before freezing: the wild-bootstrap null path
`y*_s = Σ_{j≤s} w_j r_j` uses only returns up to `s`, and `BSADF_t` of that path uses
only `y*_0..y*_t`. Therefore **cv95_t depends only on returns through day t** — the
detector is strictly causal and contains no look-ahead. (Round 1's IID bootstrap,
which resamples from the full-sample return pool, is *not* causal. This is a second,
independent reason the wild null is the right primary.) This matters because §4 trades
the signal.

## 3. Frozen event dating and frozen S-statistic

**Events.** Bry–Boschan turning points with the Pagan–Sossounov (2003) parameters in
the **PS-half** calendar translation exactly as coded in `events_round2.py`: local
extremum window 121d, minimum full cycle 243d, minimum phase 61d, 20%-log-move-in-30d
override. **PS-half only — the PS scale is not run.** Round 2's funding test used
PS-half; that is the frozen choice. The dating algorithm sees only the price series
and never any detector output.

**S-statistic (frozen, exactly round 2's):**

    F = 365 × mean(daily funding rate over [turn − 30d, turn])      (signed, annualised)
    S = +F for peaks (type P),  −F for troughs (type T)             ("toward-sign extremity")

No other funding transform (in particular round 2's percentile version `E`) is used
as a test statistic in round 3. `E` was round 2's robustness variant and it failed
there (p = 0.21); re-running it and quoting whichever of S/E looks better is exactly
the move this round exists to prevent. `E` is not computed.

## 4. The two pre-registered tests, their thresholds, and the decision rule

### TEST A — confirmatory replication (the scientific question)

**A1 (pooled).** One-sided exact Mann–Whitney U on S, H1: S(detector hits) >
S(detector misses), pooled over all events in the out-of-sample universe.
Threshold **α = 0.05, one-sided.**

**A2 (dependence-robust, cluster level).** Because altcoin turning points cluster in
calendar time, A1's nominal N grossly overstates independent information. Cluster
definition, fixed now: single-linkage chaining of all events (any asset, any type)
whose dates are within **45 days** of one another → one cluster. For each cluster
containing ≥1 hit and ≥1 miss, compute `d = mean S(hits) − mean S(misses)`. One-sided
**Wilcoxon signed-rank** test on the `d` values, H1: `d > 0`. Threshold **α = 0.05,
one-sided.**

**TEST A passes iff A1 ≤ 0.05 AND A2 ≤ 0.05.** The conjunction is declared now
precisely so that "run both, report the better one" is impossible. If they disagree,
that disagreement is the result and will be reported as such.

### TEST B — implementability (the practical question)

The signal must be turned into a position, and the position must survive costs. The
rule is derived mechanically from the frozen components above; it introduces exactly
one new number (the funding threshold), fixed here:

**Rule R3-TRADE.** For asset *i*, day *t* is a **short-entry signal** iff, using only
information available at the close of day *t*:
1. day *t* is the 5th or later consecutive day with BSADF_t > cv95_t (a qualifying
   episode is *active*);
2. the episode is bull-side: log price change from episode start to *t* is > 0;
3. trailing-30-day annualised funding `F_t ≥ +0.25`.

Threshold justification, from round-2 (in-sample) numbers only: hit median S = +0.31,
miss median S = +0.01. **+0.25** is fixed now as a round number below the hit median
and far above the miss median. It is not tuned on out-of-sample data and will not be
moved.

Position: **short 1 unit of notional at the close of day t**; hold **H = 30 calendar
days**; exit at the close. One open position per asset at a time (signals during an
open position are ignored). No stops, no sizing rules, no leverage — a minimal rule,
deliberately, so that the measured edge is the signal's and not a risk-overlay's.

**Cost model (fixed now).** Primary: **7 bps taker fee per side + 8 bps slippage per
side = 30 bps round-trip.** Declared sensitivities, reported alongside and *not*
selectable as the headline: 20 bps round-trip (optimistic: 5 bps fee + 5 bps slippage)
and 50 bps round-trip (stressed, appropriate for the illiquid tail of the universe).
Funding is **included as a cash flow**: a short perp *receives* funding when funding is
positive, so realised 8h funding over the hold is added to the short's P&L.

    net_return_per_trade = (P_entry − P_exit)/P_entry  +  Σ realised funding over hold  −  cost

**B1 (absolute edge).** Mean net per-trade return > 0. One-sided p ≤ 0.05 from a
**30-day calendar-block bootstrap** over entry dates (blocks resampled with
replacement; all trades entered inside a block move together, which preserves the
cross-asset dependence that makes the naive N misleading).

**B2 (skill vs. period).** Signal trades beat placebo trades: for each signal trade,
draw a placebo entry day for the *same asset* uniformly within the *same calendar
year*, apply the identical hold and cost model; 2000 placebo panels; one-sided
p ≤ 0.05 that mean(signal net) > mean(placebo net). This separates "the signal works"
from "shorting altcoins in 2022 worked".

**B3 (economic magnitude gate).** Mean net per-trade return **≥ +1.0%** and the
one-sided 95% bootstrap lower bound > 0. Rationale fixed now: the assumed 30 bps cost
is itself uncertain by tens of bps in altcoin perps during exactly the violent episodes
this signal selects; an edge under ~1% per 30-day trade is inside that uncertainty and
is not implementable in the sense the trading-system project (`d:\xauusd_system`)
enforces — that project's own standing verdict is "stay paused" for a strategy that
failed a cost gate, and the same discipline applies here.

**TEST B passes iff B1, B2 and B3 all pass.**

### Overall verdict rule (fixed now)

| outcome | verdict to be reported |
|---|---|
| A passes and B passes | **Real, cost-surviving, implementable edge.** Specify the minimal implementation. |
| A passes, B fails | **Statistically real, not implementable.** Report as a scientific result with an explicit "not tradeable" label. |
| A fails | **Negative after correction — close the thread out.** No further patching, per round 2's own instruction. |

## 5. Pre-declared secondary outputs (reported regardless of outcome; they cannot change the verdict)

- **S1 — whole-sample GSADF.** Wild-bootstrap p-value per asset. Report how many of
  the 67 reject at 5% against the ~3.35 expected by chance at that many tests, plus a
  binomial p on the count. Descriptive only.
- **S2 — crash-tuned episode rule, specified in advance** (round 2 flagged that
  2–3-day crashes structurally cannot satisfy a 5-day rule, and explicitly refused to
  design the fix post hoc): for **troughs only**, episode = **≥ 2 consecutive days**
  above cv95, hit window unchanged at ±30d. Report trough sensitivity under this rule
  vs the luck baseline. This is the pre-registered version of round 2's deferred
  question.
- **S3 — hit rates and luck baseline** on the OOS panel: peaks, troughs, pooled, each
  against the per-asset share-of-days baseline computed the same way as round 2.
- **S4 — decomposition of any Test-B P&L** into (i) price component and (ii) funding
  carry component. Declared now because if a positive net return is mostly carry, the
  BSADF/BH machinery is not what is earning it.
- **S5 — ablation: funding-only rule.** Identical entry/hold/cost, condition (3) only,
  conditions (1)–(2) dropped. If the funding-only rule performs as well as R3-TRADE,
  the explosive-root detector — and with it the whole Brock–Hommes operationalization
  — adds nothing implementable, whatever Test A says. Declared as descriptive, but it
  is the ablation that decides whether the *theory* earns its keep.

## 6. What will be reported

`round3_confirmatory.md`, containing: this spec, every pre-registered number, all
misses, all deviations, the verdict from §4's table, and — if the verdict is anything
other than "real implementable edge" — an explicit recommendation to close the thread.
Scripts and result JSON committed under `applications/crypto_regime/`.

Committed before any out-of-sample data existed on disk. Commit hash of this file is
the timestamp of record.
