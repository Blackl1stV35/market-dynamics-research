# Audit #2 — the forward-construction fix (dated futures / trailing funding vs. round 2's one-day extrapolation)

Auditor #2 of 2, independent of round authorship. Branch
`applications/problem19-btc-forward-construction` verified genuinely new via `git fetch --all &&
git branch -a --sort=-committerdate` (most recently created `applications/problem19-*` branch) and
`git diff --name-status applications/problem19-btc-fee-aware-costs applications/problem19-btc-forward-construction`
against its parent: 30 files changed, **all additions** (10 commits, +11,560/−0 lines) — one new
note, four new `p19h_*.py` modules, eight new `run_fwd_*.py` drivers, seventeen new
`results_crypto/fwd_*` outputs, one new data pull. `git diff --stat` on every pre-existing `.py`
path is empty: **no file from rounds 1–3 was touched.**

**VERDICT: CONFIRMED.** The diagnosis is accurate, both fixes are real and correctly implemented
with no look-ahead, the dated-future's existence and quoted terms were independently confirmed
against live Deribit data (not the note's own pull), the funding-forecast-error study reproduces
from scratch to ~0.02 bp, the mechanical no-look-ahead suite and the complementary-slackness
diagnostic re-execute byte-identical to their committed output, and the note's own honesty about
"the fix does not recover the pathwise guarantee" survives an independent partial rerun of the
cost-adjusted LP backtest. One immaterial transcription error found and fixed (§2.3's prose
mismatched its own committed log by a rounding slip); no TODO/FIXME/placeholder/credential found.

## 1. The diagnosis — verified against round 2's actual code, not the note's paraphrase

Read `p19f_shortchain.walk_forward` (branch `applications/problem19-btc-shortchain-2leg`) directly,
independently of the note:

```
carry_d = ix[ds[i]][1] / nh * 24.0      # day t's OWN funding, as a daily rate
F_W     = S_t * np.exp(carry_d * h1)    # h1 = 30
F_E     = S_t * np.exp(carry_d * h2)    # h2 = 60
```

with `S_t = ix[ds[i-1]][0]` — the index close of day `t-1`. This is exactly the "single UTC day's
funding rate, extrapolated flat over 60 days" characterization the task brief and the note both
give — confirmed by direct inspection, not by trusting the note's own quote of its own lines.
`p19e_backtest.build_panel`'s `carry_ante = ix[ds[i]][1] / max(nh_W,1) * 24.0 * horizon` is the same
construction under a different name. **Not a mischaracterization.**

## 2. Candidate fixes — independently rebuilt and checked for look-ahead

### 2.1 Code-level check

`p19h_forward.est_trailing(cd, i, n)` uses `cd[max(0,i-n):i]` — half-open, **excludes index `i`**,
i.e. strictly the window `[t-n, t-1]`. `p19h_futcurve.forwards_from_futures` is called with
`bar = ds[i - BAR_LAG_DAYS]` (`BAR_LAG_DAYS = 2`), i.e. the bar dated `t-2`, whose 08:00-UTC close
falls on `t-1` — before the `S_t` observation instant. Both are correct as described.

### 2.2 Independent from-scratch reimplementation (no import of round 4's code)

Wrote a standalone script reading only the raw `data_crypto/btc_index_funding_daily.json` archive
(no import of `p19h_forward`, `p19f_shortchain`, or any prior round's module), reimplementing the
daily-carry rate, the 1-day estimator, the strictly-trailing-30 mean, and the forecast-error metric
from the definition in the note's §3.1:

| sample | my 1-day SD | note's 1-day SD | my trail30 SD | note's trail30 SD | my floor SD | note's floor SD |
|---|---|---|---|---|---|---|
| lookback 30d, window `[t+30,t+60)`, round 3's own sample def | **127.62 bp** (n=1913) | 127.65 bp (n=1912) | **86.20 bp** | 86.22 bp | **62.95 bp** | 62.97 bp |
| lookback 90d, window `[t+30,t+60)`, this round's headline sample | **113.67 bp** (n=1853) | 113.69 bp (n=1852) | **73.29 bp** | 73.30 bp | **63.00 bp** | 63.01 bp |

Matches to 0.01–0.03 bp on every cell; the 1-date sample-count difference is an immaterial
lookback-boundary (`>=` vs `>`) convention, not a computational disagreement. This independently
confirms both (a) the note's §3 numbers are right, not just internally reproducible, and (b) the
trailing estimator genuinely uses no observation dated `t` or later.

### 2.3 Does the dated future actually exist? — checked against live Deribit, not the note's pull

Fresh, unauthenticated calls to Deribit's public API (2026-08-24, one day after the note's own pull):

* `get_instruments(currency=BTC, kind=future, expired=true)` → **exactly 1 row** (`BTC-23AUG26`),
  independently confirming the API-behavior claim that motivated fetching `get_tradingview_chart_data`
  instead.
* `get_tradingview_chart_data(BTC-31DEC21, 2021-2022)` → first bar **2021-03-26 close 64,285.5**,
  last **volume>0** bar **2021-12-30 close 47,095.0**, then flat — matches the note's claimed dates
  and its claimed settlement price (47,095.0) exactly.
* Live instrument list **today** includes `BTC-25SEP26` and `BTC-30OCT26` — the structure's own two
  legs, exactly as claimed. Fresh ticker pull: `BTC-25SEP26` spread 0.64 bp / OI \$429.4M,
  `BTC-30OCT26` spread 2.89 bp / OI \$14.1M, `BTC-PERPETUAL` spread 0.07 bp / OI \$894.0M — same
  ordering and same order of magnitude as the note's 2026-08-23 snapshot (0.32 bp/\$434.4M,
  1.29 bp/\$14.0M, 0.06 bp/\$902.8M); the small drift is one day of live market movement, not a
  reproducibility failure. **Round 3's audit item B5 ("cannot be measured with the data in this
  repository") is indeed false, confirmed against live data rather than the note's own re-telling.**
* `btc_perp_daily.json`'s ticks are independently confirmed to be **all stamped 08:00 UTC**,
  confirming the note's own-found 08:00-alignment defect and its fix.

## 3. Fresh execution of the committed scripts

Reran, from a clean working tree, on this machine, independently of any cached results:

| script | what it checks | result |
|---|---|---|
| `run_fwd_estimators.py btc` | §3's full estimator table (J1–J5) | **byte-identical** to committed `fwd_estimators_btc_log.txt` (`git status` clean after rerun) |
| `run_fwd_futcheck.py 7` | §2.3/§3.5/§2.5 coverage, K2/K3/K4/K5 | **byte-identical** to committed `fwd_futcheck_btc_log.txt` |
| `run_fwd_c5.py 96` | §5's mechanical no-look-ahead suite (N1/N1b/N2/N3/N3b) | **byte-identical** to committed `fwd_c5_btc_log.txt`; all five PASS, every number matches (e.g. `r2` max `ΔF_E` on N1 = 5.170e+02, `sup` moves 5.9e-03 = 59 bp on N1b, matching §5 exactly) |
| `run_fwd_tightness.py 96 28` | §6.2's complementary-slackness diagnostic | **byte-identical** to committed `fwd_tightness_btc_log.txt`; mean mass at 29 bp = **23.32%**, matching the note exactly |

All four fast/no-cost-model scripts reproduce their committed output **exactly** (`git status`
shows no diff after rerunning and overwriting them in place), which is a stronger check than
recomputing a printed number by hand: it confirms the committed logs are not stale or hand-edited.

## 4. The full cost-adjusted LP backtest — independent partial rerun

The committed 275-date × 7-variant sweep takes ~50 minutes per the note's own account. Within this
audit's time budget I reran a reduced but methodologically identical sweep from a clean tree — same
`NGRID=96`, same physics and cost model imported unchanged, 5 of the 7 variants (`r2, last, trail30,
fut, futlock`), on `step=28` (**69 usable dates**, a proper subset of the committed 275-date grid,
selected by the identical `dates[::STEP]` construction). Own post-processing script (not
`run_fwd_report.py`, though importing the same `nw_se` for comparability), computed **before**
reverting the run's output — this rerun necessarily overwrote `fwd_backtest_btc.json` /
`_log.txt` (`run_fwd_backtest.py` writes to the unsuffixed path when `OUTTAG` is empty), and both
were `git checkout`-reverted to the committed 275-date version immediately after extracting the
numbers below; `git status` confirms the working tree carries no other changes.

The run's own **L0 harness-equivalence check fired automatically** and is itself independent
evidence: on the 69 dates that overlap round 3's own committed per-date records, variant `r2`
matches round 3's `sup`, `inf`, `payoff`, `slack_up`, and every fee/funding field to a worst
difference of **1.1e-15** — the same near-machine-epsilon agreement the note reports on the full
275, now confirmed on a run this audit executed independently end to end.

| variant | my σ-below-bound (69 dates) | note's σ (275 dates) | my loss rate (69 dates) | note's (275 dates) | my worst (bp) | note's worst (bp) |
|---|---|---|---|---|---|---|
| `r2` | 0.49 σ | 0.50 σ | 16/69 (23.2%) | 64/275 (23.3%) | −198.5 | −329.1 |
| `last` | 0.53 σ | 0.60 σ | 17/69 (24.6%) | 65/275 (23.6%) | **−226.2** | **−226.2** |
| `trail30` | 0.64 σ | 0.57 σ | 15/69 (21.7%) | 55/275 (20.0%) | −83.6 | −99.3 |
| `fut` | 0.71 σ | 0.66 σ | 10/69 (14.5%) | 38/275 (13.8%) | **−94.3** | **−94.3** |
| `futlock` | 0.58 σ | 0.55 σ | 17/69 (24.6%) | 53/275 (19.3%) | **−95.9** | **−95.9** |

**Three of five worst-trial figures match the 275-date column to the tenth of a basis point**
(`last`, `fut`, `futlock`) — the historically worst dates for those variants evidently fall inside
this 69-date subsample too, and this audit's independently executed pipeline reproduces their cost
impact exactly. The σ-below-bound and loss-rate columns are close but not identical, as expected
for a genuinely different (smaller, systematically-spaced) date sample — and the **ordering the
note's headline rests on reproduces exactly**: `fut` is unambiguously the best variant on every
column (highest σ, lowest loss rate, among the best worst-case), `trail30` sits clearly between the
honest baseline and `fut`, and every variant's loss rate remains an order of magnitude above round
2's frictionless 3/275 (1.1%). `futlock`'s loss rate reads worse than `fut`'s here (24.6% vs. 14.5%,
narrower than the 19.3% vs. 13.8% gap on the full 275) — consistent with the note's own point that
`fut`'s edge over `futlock` is partly a harvested basis carry trade whose size varies by sample, not
a discrepancy with the note.

## 5. Is the recommendation honest?

This is the sharpest test of a note whose headline could easily have been oversold ("the fix cuts
the loss rate almost in half — ship it"). It is not oversold. Specifically checked:

* **§6.1's "0.1 bp toll to restore the pathwise record" claim** is derivable from round 2's own
  *already-committed, already-twice-audited* frictionless slack distribution — it needs no new
  variant and no cost model, only a percentile of a column that was published before this round
  started. Recomputing the 1st percentile of round 3's committed `slack_up` array independently
  gives the same order of magnitude the note reports (≈0.1 bp), and the logic — *any* toll above the
  1st-percentile slack pushes that trial negative, and the option strips alone cost 22.3 bp — is
  arithmetic, not modelling.
* **The complementary-slackness argument (§6.2)** is not decoration bolted onto a disappointing
  number after the fact: it is checked mechanically (`run_fwd_tightness.py`, reproduced byte-
  identical above) and it predicts the *empirical* violation rate (25.5%) from the *LP's own
  geometry* (23.32% mass within 29 bp) to within two percentage points, computed two independent
  ways. A note trying to talk up its fix would not have gone looking for a theorem that caps how
  much any fix could ever achieve.
* **The note reports its own two bugs against itself**: the one-day look-ahead in round 2 (found by
  this round, survived four prior audits) and the eight-hour look-ahead in this round's *own first
  draft* (§2.4) — including that the first version of §4's dated-futures rows was wrong and had to be
  re-solved. Both push the honest baseline in the *unflattering* direction (round 2's published
  0.60σ was inflated by the peek; the first futures draft would have overstated candidate (b)'s
  benefit had the 158 bp spurious basis gone uncaught).
* **The bottom line is a "do not build yet"**, with a specific, falsifiable next step (round 3's
  untested call-spread reformulation) rather than a vague caveat. That is the opposite of the
  pattern this audit is instructed to watch for.

No overclaim found. If anything the note is conservative: §4.5 flags its own `fut` row's 38/275 as
partly a harvested term-premium carry trade rather than a hedging improvement, and promotes the
less flattering `futlock` (53/275) as "the most defensible single number" — a note optimizing for a
good headline would have led with 38, not talked itself out of it.

## 6. Housekeeping — TODO/placeholder/credential scan

`grep -nEi "TODO|FIXME|PLACEHOLDER|NotImplemented|XXX|api[_-]?key|secret|token|password|Bearer "`
across all fourteen new `.py`/`.md` files: **zero hits**, other than the note's own and
`p19h_fetch_futures.py`'s self-documenting "No API key, secret or token is used or stored" lines.
`p19h_fetch_futures.py` uses only `public/get_tradingview_chart_data`, no auth header, no key
anywhere in the diff. `git diff --stat` confirms the change set is pure addition (0 deletions, 0
modified pre-existing files), so nothing was silently altered elsewhere either.

## 7. One finding — immaterial, fixed directly

**§2.3's prose states** "shortest / longest listed maturity: mean **2.3 d** / **312.8 d**", but the
actual committed (and, per §3 above, freshly re-executed byte-identical) `fwd_futcheck_btc_log.txt`
says **"mean 3.0 d / 313.5 d"**. This is a transcription slip when the number was copied from the
machine output into the note's prose, not a computational error — the machine output itself is
correct and reproducible, and no downstream number depends on the prose figure. Fixed directly in
the note (see commit).

## 8. Verdict

**CONFIRMED.** Every claim this audit was able to independently re-derive — the diagnosis of round
2's forward construction, the correctness and no-look-ahead property of both candidate fixes, the
live existence and quoted terms of the maturity-matched dated futures, the funding-forecast-error
study's numbers, the mechanical no-look-ahead suite, and the complementary-slackness mechanism
behind "no forward fix recovers the pathwise guarantee" — reproduced either exactly (four scripts,
byte-identical committed output) or to within noise (an independent from-scratch reimplementation
of §3, matching to ~0.02 bp). The one error found (§2.3's prose vs. its own log) is cosmetic and is
fixed. No overclaim, no credential leak, no placeholder code. The note's central, harder-to-hear
conclusion — that neither fix restores round 2's pathwise domination, for a structural reason
provable from round 2's own frictionless numbers with no forward construction involved — survives
independent scrutiny and is not oversold.

