# Problem 19, applied bridge — final cleanup: two fixes closed out

Branch `applications/problem19-final-cleanup`, off `applications/problem19-institutional-synthesis`.
This note documents the two fixes scoped for this round and their real, measured before/after
numbers. Data: no new fetch for fix 2; fix 1 reuses the ETH dated-futures pull
(`data_crypto/eth_dated_futures_daily.json`, 291/313 instruments, already committed by the prior
session). Code: `run_inst_signals.py` (fix 2), `run_fwd_backtest.py` / `run_fwd_merge.py` /
`run_fwd_report.py` (fix 1, all pre-parameterized for currency by the prior session). Machine
output: `results_crypto/`.

---

> **VERDICT.** Both fixes are real and both are now fully closed out. **Fix 2's effect is
> negligible, exactly as both auditors' partial checks predicted.** **Fix 1's effect is real but
> materially smaller and more mixed on ETH than the analogous fix was on BTC** — it improves the
> mean loss count modestly (18.8% → 14.5–15.2%) but makes the *worst-case tail* of the
> futures-locked variant dramatically **worse**, not better (−472.7 bp against a −269.3 bp honest
> baseline), the opposite of what the same fix did for BTC (−94 bp against a −226 bp baseline).
> **Neither fix reverses any previously published top-line verdict** — the institutional-synthesis
> round's ETH numbers turn out to have been computed on a forward construction whose headline loss
> rate is statistically indistinguishable from the honest, look-ahead-free one (18.8% either way),
> and the call-spread/G7 reformulation test is BTC-only and untouched by both bugs. But fix 1 does
> add a genuinely new finding that no prior round could have made, because round 4's
> forward-construction fix was BTC-only until this round: **the dated-futures fix's BTC advantage
> does not straightforwardly carry over to ETH, and a future joint-book round should not assume it
> does.**

---

## 1. Fix 2 — `run_inst_signals.py`'s reintroduced funding look-ahead

**Status: complete, independently 2× confirmed bit-for-bit, done in a prior session on this
branch (commit `a23ffb6`). Not re-run here; only a mislabel in the surrounding prose is corrected.**

`run_inst_signals.py`'s `solve()` had regressed to reading `cdd[i]` — day `t`'s own funding, a
look-ahead — instead of `est_last(cdd, i)` (day `t−1`, strictly trailing), the fix round 4 already
applied elsewhere in the pipeline. Both institutional-synthesis audits found this independently.
Full reruns (not copies) of `run_inst_signals.py → run_inst_filter.py futlock fees_funding →
run_inst_viz.py`, on the actual committed pipeline:

| metric | before → after |
|---|---|
| `xa_nu_mean` mean absolute change | **0.4181%** of its own ~506 bp scale (max single-date change **30.7205 bp**) |
| Spearman ρ (`xa_nu_mean` vs pnl) | 0.24459 → 0.24365 |
| skip-70% loss rate (n = 83) | 15.66% → 16.87% |
| worst trial, every other threshold row | unchanged |

Both auditors independently reproduced these numbers from the raw committed data, not from the
commit message. **Conclusion: the defect was real, but it changes nothing in the round's reported
conclusions** — consistent with this thread's precedent for a diagnosed-but-immaterial defect.

**One correction applied this round.** Both auditors flagged that the *first* place this
materiality finding was ever written down —
`deribit_btc_institutional_synthesis_audit1.md` line 72 — mislabels `xa_nu_mean`'s own scale as
"~175 bp" when the real full-panel mean of `xa_nu_mean` is **~506 bp** (506.11 bp, confirmed by
both auditors to within 0.3 bp of each other). ~175 bp is an unrelated, correct number from a
different round and a different quantity (the BTC superhedge slack level in
`deribit_btc_fee_aware_check.md`) that got pattern-matched into the wrong sentence. The 0.42% /
30.72 bp materiality numbers themselves were always correct — only the denominator's label was
wrong. Fixed in `deribit_btc_institutional_synthesis_audit1.md` (commit `062b8a9`); no other
occurrence of the mislabel exists in the tree (the other seven hits found by grep are all in this
round's own two audit notes, correctly *describing* the mislabel, not repeating it). The original
commit message on `a23ffb6` still contains the mislabel and is left as-is — rewriting pushed,
already-audited history is worse than a corrected prose line pointing at it.

## 2. Fix 1 — ETH forward-construction parity

**Status: was 75% complete at the start of this round (parameterization, data pull, and the J/K
rate-error diagnostics all done and 2× audited). This round finished the missing deliverable: the
full-panel `r2`-vs-`futlock` cost-adjusted backtest sweep, its merge, and its headline table.**

### 2.1 What was already done (recap, not re-run)

Round 4 (`deribit_btc_forward_construction_fix.md`) built a BTC-only fix for round 2's forward
construction (one UTC day's perpetual funding, held flat over 60 days, with a one-day look-ahead
baked in) and replaced it with a maturity-matched dated future, read off the price of a traded
instrument rather than forecast. This round's prior session parameterized every script in that
chain for currency, pulled ETH's 291/313 dated-futures instruments from Deribit (same public,
unauthenticated endpoint), and ran the coverage/forecast-error diagnostics:

| | BTC (round 4) | ETH (this round) |
|---|---|---|
| dated-futures instruments found | 294/313 | 291/313 |
| backtest dates with a usable curve | 275/275 (100.0%) | 138/138 (100.0%) |
| dynamic-leg (`[t+30,t+60)`) forecast-error SD, `r2` → `futlock`-curve rate | 109.66 → 69.04 bp | **116.02 → 85.02 bp** |
| relative reduction | **37%** | **27%** |

Both fix-2-round auditors independently reproduced the 27% figure straight from the committed log
files. **This table is a rate-forecast-error diagnostic, not the final cost-adjusted P&L** — §2.3
below is the first time that distinction matters.

### 2.2 What this round finished

The prior session's part 1/4 (dates 0–34, `fwd_backtest_eth_part0.json`) was still sitting
uncommitted in the working tree, product of a run that died to a transient network error partway
through part 2. Checked for sanity before trusting it (0 NaN/inf across
`sup/inf/slack_up/sup_fees/sup_tc/sup_fund_net` for all 7 variants × 35 dates, no duplicate dates,
log ends cleanly) and committed as-is (`8e3fe0e`). Ran the remaining three parts in the same
`96 14 r2,last,trail7,trail30,trail60,fut,futlock <PART> 4 "" eth` batching convention the file
itself already used (matching the BTC round's own chunked-driver pattern, `run_fwd_merge.py`'s
docstring), each verified sane and committed immediately after it finished
(`69801f6`, `efe50f2`, `c891ad4`):

| part | candidate dates | usable | date range | wall time |
|---|---|---|---|---|
| 1/4 | 0–34 | 35 | 2021-03-24 .. 2022-07-13 | 2412 s |
| 2/4 | 35–70 | 36 | 2022-07-27 .. 2023-11-29 | 486 s |
| 3/4 | 71–105 | 35 | 2023-12-13 .. 2025-04-02 | 325 s |
| 4/4 | 106–141 | 32 | 2025-04-16 .. 2026-06-24 | 310 s |

Part 4's 4 dropped candidates are `run_fwd_backtest.py`'s own tail truncation (a date within ~60
days of the panel's end has no complete forward window) — not an error. **35+36+35+32 = 138**,
exactly matching §2.1's independently-reported `138/138` coverage count, which is a real
cross-check that nothing was double-counted or dropped silently.

`run_fwd_merge.py eth` stitched the four parts (`fwd_backtest_eth.json`) and ran the L0
harness-equivalence check against `fee_backtest_eth.json` (round 2/3's own committed ETH
records) — **worst |diff| over 11 fields: 8.266e−16, PASS**, all 138 dates matched. `run_fwd_report.py
eth` then produced the tables below.

### 2.3 M4 — the headline: the superhedge's realised slack, net of costs (138 dates)

`run_fwd_report.py`'s own table format, full merged panel:

| variant | bundle | mean (bp) | **dates < 0** | % | p5 (bp) | worst (bp) |
|---|---|---|---|---|---|---|
| *(frictionless — round 2)* | none | 233.8 | **2/138** | **1.4%** | +1.6 | −326.2 |
| `r2` — round 2's own (1-day peek) | fees only | 203.9 | 27/138 | 19.6% | −26.9 | −356.4 |
| `r2` | **fees + net funding** | 210.5 | **26/138** | **18.8%** | −52.2 | −292.8 |
| `last` (honest baseline, peek removed) | fees only | 204.8 | 25/138 | 18.1% | −26.6 | −327.2 |
| `last` | **fees + net funding** | 223.7 | **26/138** | **18.8%** | −80.0 | **−269.3** |
| `trail7` | fees + net funding | 218.0 | 29/138 | 21.0% | −64.4 | −333.8 |
| `trail30` | fees + net funding | 222.0 | 23/138 | 16.7% | −63.4 | −250.9 |
| `trail60` | fees + net funding | 222.7 | 27/138 | 19.6% | −86.3 | −194.1 |
| **`fut`** — dated futures, perp implementation | fees only | 203.3 | 28/138 | 20.3% | −26.3 | −332.6 |
| **`fut`** | **fees + net funding** | 235.9 | **20/138** | **14.5%** | −35.6 | −274.9 |
| **`futlock`** — dated futures, FUTURES implementation | fees only | 200.8 | 27/138 | 19.6% | −27.7 | −344.8 |
| **`futlock`** | **fees + net funding** | 214.1 | **21/138** | **15.2%** | −32.9 | **−472.7** |

(full 28-row × 4-bundle table in `results_crypto/fwd_report_eth.json`'s `M4`; `M1`'s `fund_net` sd
by variant: `r2` 92.73, `last` 104.23, `trail7` 94.25, `trail30` 92.91, `trail60` 100.11, `fut`
74.86, **`futlock` 46.75** bp — the rate-level improvement §2.1 measured is fully present here too.)

### 2.4 Honest reading — this is where fix 1's effect size stops looking like BTC's

**On the loss-count column, the fix works, and works about as well proportionally as it did for
BTC.** `last` (honest baseline) → `fut`/`futlock`: **18.8% → 14.5–15.2%**, a 19–23% relative
reduction — comparable to BTC's 23.6% → 13.8–19.3% (18–42% relative reduction). Round 2's advice
generalizes on this metric.

**On the tail, it does not, and `futlock` — the variant that won cleanly for BTC — is actively the
worst variant in this table for ETH.** BTC's `futlock` had the *best* worst-case of all seven
variants (−95.9 bp, a 2.36× improvement over its own honest baseline's −226.2 bp; the round's
separately-reported 3.5× figure pairs a different comparison, `r2`'s −329.1 bp against
`fut`/`trail30`'s −94.3/−99.3 bp, not `last`→`futlock`). ETH's `futlock`
has the *worst* worst-case of all seven (−472.7 bp), **75% deeper than its own honest baseline**
(−269.3 bp) and worse than round 2's frictionless baseline's own worst realisation (−326.2 bp).
This is not a rounding artifact or a units mistake — it was checked directly against the raw
per-date records.

**Root cause, traced to one date, and it is a real property of the hedge, not a bug.** The entire
gap is dominated by **2024-02-07**. On that single date the superhedge's own frictionless slack
(`slack_up`, before any cost line) is deeply negative under *every* variant checked — `r2`'s own
implied `slack_up` is −326.1 bp, `futlock`'s is −303.1 bp — i.e. this is a date where the realised
payoff came close to or through the model-free upper bound itself, exactly the kind of
near-contact-set event round 4's own theorem (§4, complementary slackness) says should exist and
should be rare but real. What differs across variants is only the *sign* of the funding line on
that date: `r2` happens to net a −63.6 bp funding *credit* there (partially offsetting the slack
shortfall, purely by chance of which day's rate it peeked at), while `futlock`'s locked dated-future
carries a genuine +127.9 bp funding *cost* on that date (the futures basis ran against the position
that week) — turning an already-bad date into the panel's worst by a wide margin. **A forward
construction that removes forecast noise on average does not remove the sign lottery on the one day
that determines the tail**, and on ETH that lottery landed against `futlock`.

**This also explains why the prior session's own partial spot-check pointed the wrong way, and it
is worth recording as a caution rather than erasing.** Both auditors' 35-date `part0`-only check
(dates 2021-03-24 .. 2022-07-13, the panel's earliest slice) found `futlock` did *not* look worse
than `r2` there — correct, as far as it went, and both auditors explicitly declined to generalize
from it. 2024-02-07 is not in that slice. The full panel reverses the direction. This is the exact
failure mode auditor 2 warned about when declining to extrapolate from 25% of the data, and it is
also exactly why the task instructions for this round said not to assume fix 1 was immaterial just
because fix 2 was.

**M6, for completeness — the cost-widened band tells the same modest-not-dramatic story.**
`futlock`'s frictionless-to-costed band widens ×1.101 against the honest baseline's ×1.084 (i.e.
*wider*, not narrower) — `fut` (the perp-implementation variant, which does not lock the carry) is
the only ETH variant that beats the honest baseline here, at ×1.019.

### 2.5 Does either fix change a previously reported conclusion?

**No previously published verdict is reversed. One new, non-trivial finding is added that no prior
round could have made.**

- **`deribit_btc_institutional_synthesis.md`'s ETH numbers ("1.4% frictionless → 18.8% costed",
  worst ≈ −198/−293 bp for BTC/ETH) were computed on `shortchain_backtest_eth.json` and
  `run_fee_backtest.py`'s ETH path — round 2/3's *original* one-day-forward construction, the same
  one `r2` reproduces here.** This round's own `r2` and honest `last` replications land at
  **18.8%** loss rate and **−292.8 / −269.3 bp** worst-case on the full 138-date panel — matching
  the institutional-synthesis round's published figures almost exactly. **That round's ETH
  headline is independently reconfirmed, not changed, by either fix.**
- **Round 4's forward-construction fix (the `fut`/`futlock` variants) was BTC-only until this
  round — `deribit_btc_institutional_synthesis.md` never used it for ETH at all.** So §2.4's
  finding is not a correction to any earlier claim; it is new information a joint BTC+ETH book
  round would need and did not have before. **The concrete implication: a future round should not
  assume `futlock`'s BTC-validated tail advantage carries over to ETH, and should re-check the
  joint-book tail (§0's institutional-synthesis correlation work) under `futlock` rather than
  under round 2/3's original ETH construction before relying on it.**
- **The call-spread/G7 reformulation test (`deribit_btc_fee_aware_check.md` §8,
  `results_crypto/fee_spread_btc.json`) is BTC-only, uses round 3's original fee model, and
  predates round 4's forward-construction work entirely.** Neither this round's fix 1 nor fix 2
  touches any file or data it depends on. Untouched, unchanged.
- **The institutional-synthesis round's actual binding-constraint verdict — that `sup` sits ~33×
  the quoted bid-ask and there is no counterparty at the frictionless upper bound — is about
  pricing, not about the forward construction or the funding-look-ahead signal, and is untouched by
  both fixes.**

## 3. Reproducibility and provenance

- No new data fetch this round; fix 1 reuses `data_crypto/eth_dated_futures_daily.json` /
  `eth_perp_daily.json`, both already committed by the prior session, same public unauthenticated
  Deribit endpoint as every other pull in this project.
- Every new/changed file this round: `deribit_btc_institutional_synthesis_audit1.md` (mislabel
  fix), `results_crypto/fwd_backtest_eth_part{0,1,2,3}.json` + their logs, `results_crypto/
  fwd_backtest_eth.json` (merged), `results_crypto/fwd_backtest_eth_merge_log.txt`,
  `results_crypto/fwd_report_eth.json` + its log, this note.
- Credential/secret scan (`grep -iE "api[_-]?key|token|passcode|secret|rpa_[a-z0-9]|rvb-|crn"`) run
  against every diff pushed this round: **zero matches** in every case.
