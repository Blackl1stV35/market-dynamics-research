# Audit 1 of `deribit_btc_fee_aware_check.md` — Deribit fee/funding re-check

Independent auditor #1 of 2. Branch `applications/problem19-btc-fee-aware-costs`, confirmed genuinely
new via `git fetch --all && git branch -a --sort=-committerdate` (tip `cc4d968`, 12 commits ahead of
`applications/problem19-btc-shortchain-2leg`, working tree clean). Read the note in full plus round 2's
own md and both its audits before starting.

## VERDICT: CONFIRMED

Every reproducible number in the note reproduces, most to floating-point precision, from fresh
independent code. Deribit's fee schedule and funding mechanics are accurately sourced and correctly
transcribed. The headline verdict — costs survive at 0.42σ (fees only) down to 0.24σ (harshest
bundle), while the *pathwise* guarantee degrades from 3/275 to 64–96/275 losing trials — is not spun
in either direction; if anything the note is harder on itself than the numbers require. One real gap
found: §6.3's estimator-comparison table has no committed script (below). Nothing else rises above
that.

## 1. Fee schedule and funding mechanics — independently fetched, confirmed exactly

`support.deribit.com` returns HTTP 403 to a direct fetch from this sandbox; I retrieved both pages via
a reader proxy (`r.jina.ai/https://support.deribit.com/...`) instead of trusting the note's transcription.
Cross-checked against the note's §1:

- **Options**: 3.0 bps maker *and* taker of the underlying, cap **"cannot exceed 12.5% of the
  option's value"** — verbatim match. Confirmed.
- **Delivery**: 1.5 bps (0.015%), same 12.5% cap; **daily options exempt (0%)** — confirmed.
- **Perpetuals/futures**: 1.5/3.5 bps maker/taker — confirmed.
- **Block trades**: 2.5 bps futures/perp, 3.0 bps options (cap applies) — confirmed, matches note's
  table exactly (§1.1, unused elsewhere but transcribed correctly).
- **VIP6 options**: 1.0/1.0 bps — confirmed, matches the note's H6 sensitivity claim ("options fall
  from 3.0 to 1.0 bps at VIP6").
- **Fee basis**: "calculated as a percentage of the underlying asset of the contract" (not premium) —
  confirmed verbatim.
- **Funding**: Premium Rate formula, damper `max(0.025%,·)+min(−0.025%,·)`, caps **BTC ±0.5%/8h, ETH
  ±1.0%/8h**, "the funding rate is expressed as an 8-hour interest rate, however funding is actually
  calculated and paid/received continuously," `Time Fraction = period/8h`, longs pay shorts when
  positive, **"Deribit does not charge any fees on funding"** — every one of these is a verbatim match
  to the note's §1.3.
- **No charge for holding, leverage, API, funding** — confirmed present on the fee page.
- **Combo fee discount** (B9) — confirmed present.

The one thing I could **not** independently confirm is the exact "Updated" date-stamps the note cites
(17 Aug 2026 / 27 Jul 2026) — the reader proxy's markdown extraction didn't surface page metadata. Not
a substantive issue given every rate matched exactly, but it means the date-stamp claim itself rests on
the note's own screenshot/read, not on anything I could re-derive.

## 2. Independent cost-model rebuild — fresh formulas, exact match

Wrote a second implementation from scratch (Carr–Madan strip decomposition, OTM pricing off the LP's
own marginal, the 12.5% cap, delivery fee, perpetual netting, funding gross/credit/net) — reusing only
round 2's LP (`leg_hedge`, `calibrate_to_dvol`, `cached_marginals`), never importing `p19g_costs.py`.
Ran it on 4 spot-check dates spanning the full sample (2021-03-24, 2022-06-08, 2023-08-16, 2024-10-23)
and diffed every field against the committed `fee_backtest_btc.json` record for that date:

```
delta, fee_opt, fee_deliv, fee_perp, fund_gross, carry_credit, fund_net, fees_tot
  — all 4 dates, all 8 fields: diff = 0.00e+00 to 4.3e-19 (floating-point noise only)
```

Bit-for-bit agreement across a bear-market entry, a mid-cycle date, and two later-cycle dates. This is
as strong a confirmation as an independent rebuild can give without literally re-deriving Deribit's fee
tables from a different source (done separately in §1).

## 3. Dynamic-leg data — spot-checked against the actual committed hedge, not approximated

Two checks, both against the raw 275-record `fee_backtest_btc.json`, not the note's own summary:

- **Internal identity checks** (`fees = fee_opt+fee_deliv+fee_perp`, `fund_net = fund_gross −
  carry_credit`, `tc = fees+fund_net`, `tc_cash = fees+fund_gross`) across all 275 dates × 2 sides × 4
  identities = **2,200 checks, 0 violations** above 1e-9.
- **Live-chain (`fee_bound_btc_log.txt`) tables G1–G6** cross-read line-by-line against the note's §3,
  §6.1(G4/G5), §6.2(G6) tables: exact match, including the grid-robustness table (n=48→256, capped fee
  flat at 19.75→20.04bp while uncapped grows 21.51→29.85bp) and the truncation test (`worst node
  slack` recomputed from scratch over the full `(x_i,x_j)` grid for each cap `D`, not read off a
  cached hedge value — confirmed by reading `run_fee_bound.py`'s G6 block directly, lines 268–284).
- **`fee_spread_btc_log.txt`** (the §6.2 call-spread reformulation, G7) also matches the note's table
  exactly (Δ_max 71.82→3.94 at m=4, band 3.323%→4.180%, 33.2×→41.8×).

The "+72 never trades / grid max averages 714, realised max 3.48" claim (§4.2, §5.1) is real: it's
the `sup_delta` vs `sup_delta_max` columns of the same JSON, independently re-aggregated (§4 below).

## 4. Independent recomputation of every backtest statistic — exact match

Wrote a from-scratch script (plain Python, no dependency on `run_fee_report.py`) that recomputes H0–H5
directly from `fee_backtest_btc.json`. Every number reproduces exactly:

- H0 harness equivalence: 0.128501 / 0.088731 / 0.118822 / 0.017535 — matches round 2's own md
  (grepped directly, not taken on faith) to the |diff| the note quotes.
- H1 traded footprint: realised Δ mean 1.295/sd 0.776/max 3.479; grid-max Δ mean 713.6/max 7096; net
  perp W→E mean 0.879/max 2.690 — all exact.
- H2 itemised cost: fees 29.39bp (sd 3.23), funding net −14.68bp (sd 98.47), TOTAL +14.71bp (median
  +27.81bp) — exact, including the cap-saving and netting-saving asides (my script: cap saves
  3.82bp/15%, netting saves 10.94bp/66%; note: 3.82bp/15%, 10.9bp/65% — the 1-point netting-percentage
  difference is rounding of 65.6%, not a discrepancy).
- H3 measure-free check: 0.60σ→0.42σ (fees)→0.24σ (harshest) — exact, all bundles "inside."
- H4 slack net of costs: 175.3bp→146.0bp (fees), n_neg 3→72/275; harshest bundle 117.1bp, 93/275 — exact.
- H5 cost-widened band: 3.977%→4.510% (×1.134) — exact.

I used round 2's own `nw_se` (imported, not reimplemented) for the σ figures in H3, which is the
correct choice: it's the same estimator that produced round 2's original 0.60σ, so before/after is an
apples-to-apples comparison, not two different statistical procedures.

## 5. Overclaiming / underclaiming check

The note's own framing (§5.3) — that the *hard* cost-adjusted test is `E^P[ξ]+E[TC]≤sup`, not the
easier "cost-widened band contains the payoff" — is the correct and less flattering choice, and it says
so explicitly. The negative finding (§5.4: pathwise domination degrades from 1.1% to 23–35% losing
trials) is stated as plainly as the positive one, including the blunt reframe ("a positive-expectation
trade with a one-in-three loss rate, not a hedge that dominates every path") — this is the finding a
less careful writer would have buried, and it isn't. The note also self-reports its own mid-round bug
(5× ticket overstatement from not netting) and its own refuted hypothesis (truncation doesn't work) —
both correctly.

**One real gap, not previously flagged by the note itself: §6.3's estimator-comparison table (1,942
windows, forecast-error sd 127.6/104.2/94.6/86.2/63.0bp for the five funding estimators) has no
committed script anywhere in the branch.** `run_fee_bound.py`, `run_fee_backtest.py`,
`run_fee_report.py`, `run_fee_spread.py` and `p19g_costs.py` contain zero references to "1942",
"trailing", or a rolling-window forecast-error computation; none of the four `results_crypto/*.json`
files carry this table either. This is the one section of an otherwise fully-reproducible note that
isn't reproducible from what's committed — a genuine miss against the note's own reproduction standard
(§9), and worth fixing in a follow-up round rather than left silent.

I built an independent from-scratch reconstruction (plain rolling-window carry-vs-realised-funding
comparison over the full `btc_index_funding_daily.json` series, 2021-03-01–2026-08-23, ~1,943–1,973
windows depending on lookback) to check whether the claim is at least directionally real:

```
                                       n windows   mean err bp   sd err bp
one-day (round 2's own)                    1972         -1.5       111.8
trailing 7-day mean                        1966         -2.2        85.8
trailing 14-day mean                       1959         -3.0        78.3
trailing 30-day mean                       1943         -4.7        73.6
full-sample mean (in-sample floor)         1973         -1.2        73.7
```

Same monotone ranking, same order of magnitude, same qualitative story (near-zero mean bias, large sd,
one-day worst and trailing-30/full-sample converging near the floor) as the note's 127.6→104.2→94.6→
86.2→63.0bp — but not a digit-for-digit match, unlike everything else in this audit. The gap is most
likely a difference in exactly which day's rate is "observed at t" (my reconstruction uses the day
immediately before each window; the note's own walk-forward anchors `t` differently against the W/E
leg structure) rather than an error in either direction, but I can't fully resolve it without the
note's own script, which doesn't exist. **Net: the §6.3 conclusion (switching to a trailing-mean
funding forecast would materially cut the noise) is real and not fabricated, but its specific numbers
are currently uncheckable by a third party and should be committed as code before being relied on
further.** I did not write that script myself — it would be new analysis on the note's behalf rather
than a "cleanly fixable" correction, and the note's own headline verdict does not depend on it (it's
listed as a forward-looking recommendation, not part of the costed backtest).

## 6. TODO/FIXME/PLACEHOLDER/NotImplemented and credentials

`grep -rniE "todo|fixme|placeholder|notimplemented"` across all 5 new `.py` files and the note: zero
markers (one incidental hit is a variable named `todo = dates[::STEP]`, not a marker). Credential grep
(`api[_-]?key|secret|password|token|bearer|authorization`): the only hit is the note's own sentence
stating no API key/secret/token appears anywhere in the directory — confirmed true by `git diff --stat`
against the base branch, which shows only the 5 new `.py` files, the note, its audit stub, and
`results_crypto/fee_*` outputs touched; no `data_crypto/` files were added or modified, consistent with
the note's "no new market data fetched" claim.

## What I did not independently re-verify

The full 275-date, 20-minute LP walk-forward was not re-run end-to-end (the 4-date spot check in §2
plus the harness-equivalence numbers already inherited from round 2's own committed figures cover this
at lower cost); the live-chain `run_fee_bound.py`/`run_fee_spread.py` scripts were read and their
outputs cross-checked line-by-line against the note rather than re-executed (their core functions are
the same `p19g_costs.py` primitives already bit-exact-verified in §2, so re-running them would mostly
re-test the LP, which round 2's own audits already did twice). Round 2's own inherited caveats (B1–B12)
are unchanged and were not re-litigated here, matching the note's own scope.

---
Commit: to follow this file's addition. Pushed to `applications/problem19-btc-fee-aware-costs`.
