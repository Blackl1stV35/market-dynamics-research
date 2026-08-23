# Audit 1 of `deribit_btc_forward_construction_fix.md` — the forward-construction fix

Independent auditor #1 of 2. Branch `applications/problem19-btc-forward-construction`, confirmed
genuinely new via `git fetch --all && git branch -a --sort=-committerdate` (tip at the time of this
audit: `7808889`, ~12 commits ahead of its parent `applications/problem19-btc-fee-aware-costs`,
`git diff --stat` against the parent showing 30 files changed, all additions, no round-1/2/3 file
touched). Read the note in full (all 1315 lines), plus round 2's and round 3's own notes and all
four of their prior audits, before starting.

## VERDICT: CONFIRMED

Every reproducible claim I attempted to independently verify, reproduced — most bit-for-bit, from
fresh code and fresh executions, not from reading the note's own tables. The diagnosis is accurate,
both candidate fixes are correctly implemented with no look-ahead, the dated future's existence and
live terms were confirmed against a fresh, independent Deribit API call (not the note's own pull),
the mechanical no-look-ahead suite and a spot-check re-solve of the full backtest reproduce
byte-identical to committed output, and the aggregate statistics that drive the headline verdict
reproduce essentially exactly from fresh aggregation code run on the raw committed per-date JSON.
The round's own honesty about *not* recovering the pathwise guarantee holds up; if anything the note
underclaims rather than overclaims. One cosmetic logging bug found and fixed directly (below);
nothing else rises above that.

## 1. The diagnosis — verified against round 2's actual code

Read `p19f_shortchain.walk_forward` lines 265–271 directly on branch
`applications/problem19-btc-shortchain-2leg`, independent of the note's own quotation of it:

```
S_t     = ix[ds[i - 1]][0]              # index close of day t-1 = 00:00 UTC of day t
nh      = max(ix[ds[i]][2], 1)
carry_d = ix[ds[i]][1] / nh * 24.0      # day t's OWN funding, as a daily rate
F_W     = S_t * np.exp(carry_d * h1)    # h1 = 30
F_E     = S_t * np.exp(carry_d * h2)    # h2 = 60
```

`p19e_fetch_funding.py`'s own `field_order` confirms `ix[d] = (index_close, sum_interest_1h,
n_hourly_records)`. So `carry_d` is exactly one UTC day's realised funding, held flat over 30 and 60
days, and it is day `t`'s own record while `S_t` is dated `t-1` — the one-day look-ahead is real and
exactly as characterized. **Not a mischaracterization.**

## 2. Candidate fixes — read directly, then exercised

`p19h_forward.est_trailing(cd, i, n)` uses `cd[lo:hi]` with `hi = i` (exclusive of day `t`), so it
uses no observation dated `t` or later — confirmed by reading the slice bounds, not by trusting the
docstring. `p19h_futcurve.py`'s bar-offset arithmetic (`bar = ds[i - BAR_LAG_DAYS]`, and
`barW = ds[i + H1D - 1 - (BAR_LAG_DAYS - 1)]` in `run_fwd_backtest.py`) I traced by hand against the
index convention `S_t = ix[ds[i-1]]`, `S_W = ix[ds[i+H1D-1]]`: both offsets correctly reduce to "the
bar whose 08:00-UTC close falls one calendar day before the reference instant," which is the
relationship the note claims. No off-by-one found.

**(a) Dated future exists at a comparable maturity — confirmed directly against real data, not the
note's cache.** A fresh, independent call (this session, 2026-08-24, one day after the note's own
pull) to `get_instruments(currency=BTC, kind=future, expired=false)` lists `BTC-25SEP26` and
`BTC-30OCT26` as live instruments. A fresh `ticker` call on both:

| instrument | bid | ask | spread | OI |
|---|---|---|---|---|
| BTC-25SEP26 | 77,650.0 | 77,662.5 | 1.61 bp | \$429.4M |
| BTC-30OCT26 | 77,962.5 | 77,985.0 | 2.89 bp | \$14.1M |
| BTC-PERPETUAL | 77,379.0 | 77,379.5 | 0.06 bp | \$894.0M |

Spreads and OI are the same order of magnitude as the note's own snapshot (0.32/1.29 bp,
\$434M/\$14.0M) taken a day earlier — the small difference is ordinary one-day quote movement, not a
discrepancy. The qualitative claim — maturity-matched, two-sided, liquid dated futures genuinely
exist at the structure's own expiries — is independently confirmed, not merely repeated.

Also independently re-fetched `BTC-31DEC21`'s full historical daily chart directly from
`get_tradingview_chart_data` (not from the committed `btc_dated_futures_daily.json`): first bar
2021-03-26, close 64,285.5 — bit-identical to the committed record — and the raw API response
includes one extra bar dated 2021-12-31 at volume 0 (the post-expiry flatline the note describes),
correctly filtered out by `p19h_fetch_futures.py`'s `if v <= 0.0: continue`. This also independently
confirms the note's central §2.4 finding: every tick in the chart response is stamped exactly 08:00
UTC, confirming the 08:00-alignment claim from a fresh pull rather than the note's own account of it.

**(b) The trailing average uses only data available as of the trial's own start date — confirmed.**
Beyond the code read above, I re-ran `run_fwd_c5.py 96` **twice**, fresh: the first attempt got
silently auto-backgrounded by the harness mid-run and its captured output was empty (a harness
artifact, not a code defect — worth flagging since it cost real time diagnosing); the second,
run synchronously to completion, reproduced the note's full §5 table digit-for-digit, including the
diagnostic pair that matters most: corrupting day `t` alone moves `r2`'s `F_W`/`F_E` by \$252/\$517
and its `sup` by `5.891e-03` (**59 bp**) and moves every honest estimator (`last`, `trail7/30/60`,
`fut`) by exactly `0.000e+00`; corrupting day `t-1` moves every trailing estimator and leaves `r2`
and `fut` untouched. `git diff` against the committed `fwd_c5_btc.json` after this fresh run: **empty
— byte-identical.**

## 3. Independent re-solve of the walk-forward LP layer

Re-ran `run_fwd_backtest.py 96 273 trail30,fut,futlock` — a step size chosen as a multiple of 7 so
the sampled dates are a genuine subset of the committed 275-date panel, yielding 8 dates spanning the
full sample (2021-03-24 → 2026-06-17). Compared `sup`, `inf`, `F_W`, `F_E`, `sup_fees`,
`sup_fund_net`, `sup_tc`, `inf_fees`, `inf_fund_net` for all three variants against the committed
`fwd_backtest_btc.json` at the same dates: **216 field comparisons, max |diff| = 0.0.** (The two
result files this touched were restored to their committed state with `git checkout --` immediately
after, so the working tree carries no side effect from this check.)

## 4. Independent recomputation of the aggregate statistics from raw data

Wrote fresh Python (not `run_fwd_report.py`) that loads the committed 275-date
`fwd_backtest_btc.json` directly and recomputes every headline table from the raw per-date records,
reusing only `p19e_backtest.nw_se` (round 2's own Newey–West estimator, already independently
re-verified twice by round 3's audits) so that the σ figures are computed with the same estimator the
note uses, not a different one:

- **§4.4 (measure-free σ below `sup`), all 7 variants × 4 cost bundles = 28 cells**: every cell
  matches the note's table exactly (e.g. `r2`: 0.42/0.50/0.41/0.24σ; `fut`: 0.49/0.66/0.56/0.39σ;
  `futlock`: 0.46/0.55/0.44/0.27σ — all exact).
- **§4.5 (the headline loss-count table)**: every count and every worst-case figure reproduces
  exactly — `r2` fees+funding 64/275 (23.3%), worst −329.1 bp; `last` 65/275 (23.6%), worst −226.2;
  `trail30` 55/275 (20.0%), worst −99.3; `fut` 38/275 (13.8%), worst −94.3; `futlock` 53/275 (19.3%),
  worst −95.9. All exact.
- **§6.1 (frictionless slack distribution and the tolerance curve)**: mean/median/p25/p10/p5/p1/min
  for `r2` and the toll-vs-violations table (0→3/275, 29→70/275, 100→130/275) all reproduce exactly.
- **§4.2 (`fund_net` mean/sd)**: means match exactly; sd figures differ from the note's by a
  consistent ~0.18%, fully explained by `ddof=0` (my population sd) vs. the note's apparent
  `ddof=1` (sample sd) — `98.29 × √(275/274) = 98.47`, matching the note's r2 figure precisely. Not a
  discrepancy in the data.

I also re-ran `run_fwd_tightness.py 96 28` fresh: the §6.2 P1 table (mean mass row `3.48% / 5.10% /
7.96% / 13.91% / 23.32% / 42.68%`, range `3.40–3.57%` at the 0.1 bp threshold) reproduced exactly.

## 5. One defect found and fixed

`run_fwd_tightness.py`'s own console header printed `{len(dates)} dates` using the **candidate** date
count (71) computed before the per-date `continue` filters, while only 69 dates actually survive into
`recs` and the `MEAN over dates` row. The note's own prose correctly states "69 dates" (it evidently
used the true, filtered count), but the script's log banner was internally inconsistent with its own
output. This never affected any reported number — verified by re-running after the fix and diffing:
`fwd_tightness_btc.json` is **byte-identical** (empty `git diff`); only the log's header/summary text
changed to report both the candidate count and the usable count. Fixed directly, re-run, committed.

## 6. Cross-references checked against source

Round 3's audit item B5 ("Deribit publishes no free historical dated-futures basis... cannot be
measured with the data in this repository") — verified verbatim in `deribit_btc_fee_aware_check.md`
line 849; not a strawman. Round 2's C1 node-slack figure ("−1.7e−15") — verified against round 2's
own C1 table (`−1.72e−15` on the sup side); accurately cited.

## 7. TODO / credentials

`grep -rniE "todo|fixme|placeholder|notimplemented|xxx"` across all new `p19h_*.py`, `run_fwd_*.py`,
and the note: only hits are the harmless `todo = dates[::STEP]` loop-variable pattern already flagged
in prior rounds' audits, not a marker. Credential grep: only hits are the note's and
`p19h_fetch_futures.py`'s own sentences affirming no key/secret/token is used or stored — consistent
with the endpoints used (`get_instruments`, `get_tradingview_chart_data`, `get_funding_rate_history`)
all being genuinely public and unauthenticated, confirmed by my own fresh unauthenticated calls above.

## 8. Overall honesty check

The note's own headline is harder on itself than the numbers strictly require: it leads with "neither
recovers the pathwise guarantee," proves the ceiling on any forward fix independently of running one
(§6.1's tolerance-curve argument, which does not touch the forward construction at all), derives the
complementary-slackness mechanism for *why* rather than stopping at the empirical finding, and closes
with "do not build the bot yet" plus a specific, falsifiable next test rather than declaring the
question closed. It also surfaces its own defect (the 08:00 bug) and a genuine ambiguity (`fut`'s
38/275 partly reflecting an embedded basis carry trade, with `futlock`'s 53/275 flagged as "the most
defensible single number") rather than reporting only the more flattering `fut` row. I found no
instance of overclaiming; if anything §4.4's "costs no longer meaningfully weaken round 2's
measure-free result" undersells slightly, since the honest `futlock` row (0.55σ) is still below the
frictionless 0.60σ it is being compared against favorably.

## What I did not independently redo

The full 275-date × 7-variant sweep (~50 minutes per the note, and a repeat of the exact multi-process
memory contention the note's own §9 warns this laptop suffered) was not re-run end to end; instead I
re-solved a genuinely independent 8-date subset (§3) and cross-checked every aggregate statistic
against the full committed per-date file with fresh code (§4), which together cover both "is the
per-date LP layer right" and "is the aggregation layer right" without the memory risk. I did not
re-derive the Carr–Madan option-strip costing or the perpetual/futures ticket-netting arithmetic from
scratch (round 3's own two audits already did this twice on the byte-identical, unmodified
`p19g_costs.py`, and this round changes nothing in that file). I did not independently verify the
294/313 futures-instrument fetch count beyond the two spot checks in §2 and §6.

---
Commit: this file, plus the `run_fwd_tightness.py` logging fix and its regenerated log, on
`applications/problem19-btc-forward-construction`.
