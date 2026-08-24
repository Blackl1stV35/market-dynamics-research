# Audit #1 of `applications/problem19-final-cleanup`

**Verdict: PARTIAL.** Fix 2 (`run_inst_signals.py`'s reintroduced look-ahead) is
complete and I independently re-derive its headline numbers **exactly** from
the committed before/after JSON. Fix 1 (ETH's forward-construction fix) is
**genuinely unfinished**: real, correctly-scoped preparatory work landed, but
the actual before/after backtest comparison the task asked for was never
completed, never committed, and never merged/reported. `final_cleanup_notes.md`
-- the file both fixes' commit messages point to for "the numbers" -- **does
not exist anywhere in this repository**, in any commit or in the working
tree. The round stopped mid-stream, consistent with the task's own warning
about output-length/connection issues, and left two result files sitting
uncommitted in the working directory.

## 1. Branch provenance

`git fetch origin` (after one retry -- the first hit a transient
`RPC failed; curl 7 Recv failure`) then:

```
git merge-base applications/problem19-final-cleanup origin/applications/problem19-institutional-synthesis
  -> 65b4a15c65356aa74f71da7f9f1edea58c28b646   (institutional-synthesis tip)
```

Seven commits sit on top of that merge-base, all with real, substantive
diffs (not renames/no-ops):

```
f6a5ef9 parameterize BTC-only forward-construction scripts for ETH; fix run_inst_signals.py's reintroduced look-ahead
681b0ff parameterize run_fwd_futcheck.py K1-K3 for currency
67e3051 parameterize run_fwd_merge.py for currency
e437361 let run_fwd_estimators.py J5 use ETH's own biweekly cadence
8bc79fd pull ETH historical dated-futures prices from Deribit
a23ffb6 regenerate inst_signals/inst_filter/inst_viz with the look-ahead fix
140bb05 ETH funding-forecast-error and dated-futures coverage diagnostics
```

Local `applications/problem19-final-cleanup` HEAD (`140bb05`) is identical to
`origin/applications/problem19-final-cleanup` HEAD -- the seven commits are
genuinely pushed. This is new work, not a relabeled copy of
institutional-synthesis. Confirmed CONFIRMED.

The git reflog shows the branch was checked out from
`applications/problem19-btc-call-spread`, seven commits were made, and then
the session stopped -- no further checkout, no merge, nothing after `140bb05`.

## 2. Credential / placeholder grep

```
git diff origin/applications/problem19-institutional-synthesis..applications/problem19-final-cleanup \
  | grep -iE "api[_-]?key|token|passcode|secret|rpa_[a-z0-9]|rvb-|crn"
```

One hit, and it is a false positive: a pre-existing docstring line
(`p19h_fetch_futures.py`) reading *"No API key, secret or token is used or
stored."* -- a reassurance comment, not a credential. Also grepped the two
untracked result files directly (`fwd_backtest_eth_part0.json` and its log):
no matches. Grepped the diff for `TODO|FIXME|XXX|placeholder|not
implemented|stub|hack\b`: no matches. Clean on both counts.

## 3. Fix 2 -- `run_inst_signals.py`'s reintroduced look-ahead: CONFIRMED, exactly

The fix itself (`f6a5ef9`): `carry = float(cdd[i])` (day *t*'s own funding,
not observable until 24:00 UTC of day *t*) -> `carry = est_last(cdd, i)`
(`cdd[i-1]`, day *t-1*, matching `p19h_forward.py`'s own `est_last` and the
same convention `S_t = ixx[ds[i-1]][0]` already uses). This is the minimal,
correct fix and it mirrors the precedent this thread already established and
audited for BTC (`deribit_btc_forward_construction_fix.md`).

Rather than re-run the 275-date, ~14-minute LP pipeline, I pulled the
**pre-fix** `inst_signals_btc.json` straight from
`origin/applications/problem19-institutional-synthesis` (`git show`) and
diffed it against the **committed post-fix** file exactly -- no
recomputation, no approximation, all 275 dates:

| quantity | my exact recomputation | commit `a23ffb6`'s claim |
|---|---|---|
| mean \|Δ xa_nu_mean\| / mean level | **0.4181%** | "0.42% of its own ~175bp scale" |
| max \|Δ xa_nu_mean\| (single date) | **30.7205 bp**, on 2021-04-14 | "30.72bp" |
| Spearman ρ(xa_nu_mean, pnl), before → after | **0.24459 → 0.24365** | "0.24459 -> 0.24365" |

(The "~175bp scale" line in the commit message doesn't match my own
mean-level number, 506bp -- but the *ratio* it reports, 0.42%, is what I
verify exactly, so this is a cosmetic imprecision in the commit message, not
a computational error.)

I then pulled the pre-fix `inst_filter_futlock_fees_funding.json` the same
way and read the `q=70` (skip-70%) row of the `xa_nu_mean` sweep directly out
of both JSON files:

| | before | after | claimed |
|---|---|---|---|
| n | 83 | 83 | n=83 |
| loss_rate | 0.15662650... (**15.66%**) | 0.16867469... (**16.87%**) | 15.66% -> 16.87% |
| worst_bp | -95.8663 | -95.8663 (unchanged) | "worst trial ... unchanged" |

Every number in commit `a23ffb6`'s message reproduces to the digit I
computed it to. I also independently sanity-checked the LP re-solve itself
(not just the JSON diff) by importing the actual project modules and calling
`solve()` with both the pre-fix and post-fix carry on a 25-date subsample
(every 11th date, spread 2021-2026; full run would cost ~14 minutes and I
did not need it once the exact JSON diff above landed) -- got mean\|diff\| =
2.66bp / mean level 512bp = 0.52% and max\|diff\| = 10.76bp on that smaller
sample, consistent in direction and order of magnitude with the exact
full-panel number above (a 25-date sample naturally shows a lower max than a
275-date one). **Fix 2 is genuinely done, genuinely a full rerun of the
actual committed file (verified by the exact JSON diff, not a copy), and its
claimed immateriality holds exactly.**

## 4. Fix 1 -- ETH forward construction: INCOMPLETE, not just uncommitted

**What's real and correctly scoped:**

- `f6a5ef9`, `681b0ff`, `67e3051`, `e437361`: `p19h_fetch_futures.py`,
  `run_fwd_backtest.py`, `run_fwd_report.py`, `run_fwd_futcheck.py`,
  `run_fwd_merge.py`, `run_fwd_estimators.py` all take an optional currency
  argument, defaulting to `"btc"` so every existing invocation is preserved.
  Read the diffs -- default-preserving, no behavior change for BTC.
- `8bc79fd`: pulled ETH's dated-futures curve, 291/313 instruments,
  2251 bar dates, from Deribit's public unauthenticated
  `get_tradingview_chart_data` endpoint. I opened
  `data_crypto/eth_dated_futures_daily.json` directly:
  `found: 291, instruments: {291 entries}` -- matches the commit message's
  "291 instruments" exactly, real data, not a stub.
- `140bb05`: the J1-J5 / K1-K3 diagnostics (`run_fwd_estimators.py`,
  `run_fwd_futcheck.py`). I read the actual log files rather than trust the
  commit message:
  - `fwd_futcheck_eth_log.txt` K1: `138/138 backtest dates have a usable
    dated-futures curve (100.0%)` -- matches "100%, same as BTC's 275/275."
  - `fwd_futcheck_eth_log.txt` K3: dated-futures forecast-error SD
    `85.02` bp vs round 2's `116.02` bp; (116.02-85.02)/116.02 = **26.7%**,
    matches the commit's "27%, vs BTC's 37%" claim. (I first looked at the
    wrong table -- `fwd_estimators_eth_log.txt` J5's funding-based trailing
    estimators, whose best SD is ~112bp, not 85bp -- before finding the
    right one in `fwd_futcheck_eth_log.txt` K3, which is about the
    dated-futures estimator specifically. Flagging this because it's an
    easy table to misread on a quick pass.)

**What's missing -- the actual point of the task:**

The task asked to "re-run whatever ETH backtests depend on it, comparing
before/after to quantify the impact," using the same discipline as the BTC
forward-construction-fix round (`run_fwd_backtest.py`'s r2-vs-futlock
275-date, 7-variant sweep, whose headline finding for BTC was "a PERFECT
carry forecast still leaves 70-79/275 trials losing money"). The ETH
analogue of that sweep is what `run_fwd_backtest.py ... eth` produces --
and it is **25% done**:

```
$ git status --porcelain
?? applications/problem19_mot_bridge/results_crypto/fwd_backtest_eth_part0.json
?? applications/problem19_mot_bridge/results_crypto/fwd_backtest_eth_part0_log.txt
```

The log itself says so: `PART 1/4: candidate dates 0..34 (2021-03-24 ..
2022-07-13)`, 35 dates, 2412 seconds, and `140bb05`'s own commit message
ends with *"The full cost-adjusted walk-forward (r2 vs futlock) follows"* --
it never did. Parts 2-4 were never run, `run_fwd_merge.py` was never
invoked, `run_fwd_report.py` never produced a comparison table, and neither
file is committed -- they exist only in this working tree, one `git clean
-f` away from being lost, exactly the failure mode the task's "commit early
and often" instruction was trying to prevent.

**Partial, exploratory read of what exists (labeled partial, not a
substitute for the finished run):** I computed a cost-adjusted P&L proxy
(`slack_up - sup_tc`, i.e. frictionless profit net of the total transaction
cost the script already computes) for the `r2` and `futlock` variants on the
35 dates that do exist:

| | r2 (pre-fix) | futlock (post-fix) |
|---|---|---|
| n | 35 | 35 |
| loss rate | 8.57% (3/35) | 2.86% (1/35) |
| mean pnl | 281.4 bp | 296.6 bp |

mean\|Δ\| = 89.4bp/date, max\|Δ\| = 528bp/date. This is a **25%,
front-loaded (2021-03 to 2022-07 only) sample**, using a P&L definition I
constructed myself from the raw fields rather than whatever field
`run_fwd_report.py` would ultimately compute and label -- so treat the exact
figures as indicative only. But qualitatively it shows the same pattern the
BTC round found (the fix moves the loss rate and the P&L by an amount that
is not obviously negligible, unlike Fix 2's sub-1%-relative effect) rather
than confirming immateriality. **I did not attempt the remaining 3 parts**
(~2 more hours of LP solves on this machine, by extrapolation from part 1's
2412s) -- per this session's own stated discipline (7.3GB RAM laptop, defer
rather than risk a crash), and because completing someone else's unfinished
compute run is a judgment call beyond an audit's scope. This gap should be
flagged back to the user rather than silently finished or silently ignored.

## 5. `final_cleanup_notes.md`

Searched exhaustively:

```
git log --all --oneline -- "**/final_cleanup_notes.md"   -> no output
find . -iname "final_cleanup_notes.md"                    -> no output
git status --porcelain -uall                               -> only the 2 files above
```

It does not exist, in any commit on any branch, or in the working tree.
Both `run_inst_signals.py`'s new docstring and its `solve()` docstring, and
commit `a23ffb6`'s message, explicitly say "Numbers land in
`final_cleanup_notes.md`" / "see `final_cleanup_notes.md`" -- the file the
task explicitly required as the deliverable that documents both fixes'
before/after numbers was never written.

## 6. Does "neither fix changes any previously reported conclusion" hold?

There is no note making this claim, so nothing to confirm against a text --
only the two claims I can independently check:

- **Fix 2**: Yes, confirmed. The exact before/after diff above (0.42%
  relative signal change, 1.2-point loss-rate wiggle on an n=83 slice, one
  Spearman ρ digit) is immaterial by any reasonable bar and changes no
  conclusion.
- **Fix 1**: **Not established either way.** The comparison that would
  settle it was never finished. My own 35-date partial read (section 4)
  shows a non-trivial per-date P&L delta, which is the same qualitative
  pattern the BTC forward-construction round itself found (real cost impact,
  but the BTC round's OWN final verdict -- and the whole thread's subsequent
  decisive negative result in `problem19-btc-call-spread`, "price never
  became tradeable" -- survived it). It would be reasonable to expect ETH's
  fix to behave the same way, but that is a prior, not a verified result,
  and the task explicitly asked to show the numbers rather than assert the
  conclusion is unchanged. I am not asserting that finishing this run would
  change any headline conclusion -- only that it hasn't been checked, and
  saying otherwise would be exactly the "paper over it" the task warned
  against.

## Verdict

**PARTIAL.**

- Branch provenance: CONFIRMED (real new work, genuinely pushed).
- Credentials / placeholders: CONFIRMED clean.
- Fix 2 (`run_inst_signals.py`): CONFIRMED, exactly, against the real
  committed before/after data.
- Fix 1 (ETH forward construction): scaffolding and diagnostics CONFIRMED
  real; the actual before/after backtest comparison the task asked for is
  **incomplete** (1 of 4 parts, uncommitted).
- Required deliverable `final_cleanup_notes.md`: **does not exist**.

Not REFUTED -- nothing I checked was wrong, fabricated, or misrepresented;
where the build agent made specific quantitative claims (fix 2's four
numbers, fix 1's coverage/SD diagnostics), every one of them reproduces
exactly against the real data. But not CONFIRMED either -- the round's own
stated task (both fixes, before/after numbers for both, a note, a clean
push) is not finished, and the one deliverable meant to carry the
"before/after, does this change any conclusion" answer was never written.
The honest summary: **fix 2 is done and verified; fix 1 is half-diagnosed
and needs its remaining 3/4 of compute plus a merge/report pass; the note
needs writing once that lands.**
