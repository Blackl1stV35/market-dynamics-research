# Auditor #2 — `applications/problem19-final-cleanup`

**Verdict: PARTIAL.** The branch contains genuine, non-trivial new work, and
item 2 of the round's task (the `run_inst_signals.py` look-ahead fix) is
complete and independently re-derived here from raw data — CONFIRMED. Item 1
(the ETH forward-construction fix) is well started but **not finished**: its
own required before/after backtest comparison is only ~25% computed and sits
uncommitted, and `final_cleanup_notes.md` — the file the round's task asked
for and the file its own commit messages repeatedly point to — **does not
exist anywhere in the repository**. This round should not be treated as
closed.

## 0. Scope and method

Independent re-derivation, not a re-read of the build agent's tables (there
were none to re-read — see §2). Everything below with a number in it was
computed fresh in this session, either as a full re-run (item 2, full
275-date panel, two ways) or an explicitly-labelled partial subsample (item
1's backtest, 35/142 dates, all inherited from the build agent's own
uncommitted intermediate file — used as raw input, independently
re-aggregated, not taken on faith). No result below was copied from a
document written by the build agent.

## 1. Branch is genuinely new work

```
git log --oneline applications/problem19-institutional-synthesis..applications/problem19-final-cleanup
140bb05 data: ETH funding-forecast-error and dated-futures coverage diagnostics
a23ffb6 data: regenerate inst_signals/inst_filter/inst_viz with the look-ahead fix
8bc79fd data: pull ETH historical dated-futures prices from Deribit
e437361 feat: let run_fwd_estimators.py J5 use ETH's own biweekly cadence
67e3051 feat: parameterize run_fwd_merge.py for currency
681b0ff feat: parameterize run_fwd_futcheck.py K1-K3 for currency
f6a5ef9 feat: parameterize BTC-only forward-construction scripts for ETH; fix
        run_inst_signals.py's reintroduced look-ahead
```

7 commits, real code + real regenerated data (not touch-commits). `git
status` on the branch tip shows it is up to date with `origin/...`, i.e. all
7 commits are already pushed. Confirmed via `git fetch origin` (succeeded on
retry after one transient RPC reset) + `git log`, not asserted.

## 2. `final_cleanup_notes.md` does not exist

```
$ ls applications/problem19_mot_bridge/*cleanup*
applications/problem19_mot_bridge/final_cleanup_audit2.md   # this file, just created
$ grep -rl "final_cleanup_notes" . --include="*" | grep -v .git/
./applications/problem19_mot_bridge/run_inst_signals.py     # forward reference only, in a code comment
```

The task explicitly asked for this note with before/after numbers for both
fixes and a verdict on whether either changes a previously reported
conclusion. It was never written. Every commit message that promises it
("Numbers land in `final_cleanup_notes.md`", "see `final_cleanup_notes.md`")
is an IOU that was never paid. This alone means the round's deliverable is
incomplete regardless of how the two underlying fixes hold up individually.

## 3. Item 2 — `run_inst_signals.py` look-ahead fix: CONFIRMED

### 3.1 The fix itself

`solve()` used `cdd[i]` (day *t*'s own funding print — not final until 24:00
UTC of day *t*) as the forward's carry rate, while its own `S_t` is already
`ixx[ds[i-1]][0]` (day *t-1*). That is a one-day look-ahead on the rate
alone, the same defect (D2) round 4 fixed elsewhere via `p19h_forward.py`.
The fix changes one line: `carry = float(cdd[i])` → `carry =
est_last(cdd, i)`, and `est_last(cd, i) = float(cd[i-1])` — read the source,
this is exactly `cdd[i-1]`, nothing more. Minimal, correct, matches the
documented pattern.

### 3.2 Independent full-panel re-derivation

I did **not** just diff the committed JSON before/after (that only proves
internal consistency of the build agent's own run). Instead:

1. Pulled the **pre-fix** `inst_signals_btc.json` straight from git history
   at commit `f6a5ef9` (the commit that changed the `.py` but had not yet
   regenerated data) — this is the actual buggy-code output, not a
   hand-constructed "before".
2. Took the **post-fix** `inst_signals_btc.json` as currently committed.
3. Independently re-implemented `solve()`'s `nu_mean` computation from
   scratch in a standalone script (outside the module, importing only the
   same lower-level `p19e_*`/`p19f_*`/`p19h_forward` functions) and ran it
   on an auditor-chosen 24-date subsample (stride 12 of the candidate panel
   — a different stride from the build agent's own stride-34 C5 dates), for
   **both** the old (`cdd[i]`) and new (`cdd[i-1]`) carry.
4. The new-carry values from my from-scratch script matched the committed
   post-fix JSON **bit-for-bit** on every one of the 24 dates checked (e.g.
   2021-03-24: mine 688.1250363…bp vs. committed 688.1250363525113bp) — this
   confirms I am reproducing the real pipeline, not a lookalike.

Full-panel comparison (275/275 common dates, pre- vs. post-fix, computed
directly from the two JSON files, not from any narrative table):

| quantity | my independent number | build agent's claim | audit 1's claim |
|---|---|---|---|
| mean level of `xa_nu_mean` (pre-fix) | **506.11bp** | "~175bp" | "~175bp" |
| mean \|Δ\| | 2.116bp | — | — |
| mean \|Δ\| / mean level | **0.4181%** | 0.42% | 0.42% |
| max \|Δ\| (single date) | **30.7205bp**, at **2021-04-14** | 30.72bp | 30.7bp |

The **0.42% and 30.72bp/2021-04-14 headline numbers are exactly reproduced**
by an independent, from-first-principles computation. The claim in both
audit 1's writeup and the build agent's commit message that this is
"0.42% of its own **~175bp** scale" is not right, though: the real
full-panel mean of `xa_nu_mean` is **~506bp**, not ~175bp (verified two
ways above — from the pre-fix history pull and from the live post-fix JSON,
which agree to within 0.3bp of each other as they should). ~175bp instead
matches the *downstream trade P&L* scale (the "mean bp" column of the F2
threshold-sweep table, e.g. its skip-0% row is 155.8bp, other rows 165–214bp)
— a different, unrelated quantity that got substituted in the prose. This is
a **documentation mislabel carried forward uncritically from audit 1 into
this round's commit message**, not a computational error: the 0.42% ratio
itself is correct once you use the right ~506bp denominator (0.42% × 506bp
≈ 2.1bp, which is exactly the mean |Δ| both my computation and the round's
own regenerated data show). It changes nothing quantitatively but should be
corrected if this thread is ever revisited, since as written it invites a
reader to sanity-check 2.1bp against 175bp and get 1.2%, not 0.42%.

### 3.3 Downstream threshold-sweep impact

Verified directly via `git diff` of the actual committed
`inst_filter_futlock_fees_funding_log.txt` (a23ffb6's own diff, re-read by
me line by line, not summarized from the commit message): the `xa_nu_mean`
skip-70% row moves `13 losers/15.7%` → `14 losers/16.9%`, `n=83` in both —
exactly what the commit claims. Spearman `ρ` and every other threshold row
in the diff move by amounts consistent with "worst trial and every other
row unchanged" as claimed. I did not independently recompute Spearman `ρ`
from raw records (that requires re-running the full LP-and-filter pipeline
merge, which is downstream of the already-verified `xa_nu_mean` panel and
adds no new information given §3.2 already reproduces the panel exactly).

### 3.4 Item 2 conclusion

**CONFIRMED.** The fix is correct, applied to the real file (not a copy, as
the task required for this round), the full 275-date rerun is real and its
headline materiality numbers reproduce exactly under an independent,
from-scratch computation. The only defect found is a cosmetic
mislabeling of `xa_nu_mean`'s own scale (~506bp, not ~175bp) inherited from
audit 1's prose — harmless, but worth fixing in the (missing) note.

## 4. Item 1 — ETH forward-construction fix: PARTIAL / INCOMPLETE

### 4.1 What is actually done and verified

- **Parameterization** (`p19h_fetch_futures.py`, `run_fwd_backtest.py`,
  `run_fwd_report.py`, `run_fwd_merge.py`, `run_fwd_futcheck.py`,
  `run_fwd_estimators.py`): read every diff in this branch. All take an
  optional currency argument, default to `"btc"`, so every existing BTC
  invocation is unaffected — checked by inspection, not just claimed. `K4/K5`
  (BTC's live option-chain parity cross-check) is correctly gated to
  `CCY == "btc"` only, with an honest log line explaining why for any other
  currency (`run_fwd_futcheck.py`, reviewed in full). No issues found in any
  of these six diffs.
- **ETH dated-futures pull** (`data_crypto/eth_dated_futures_daily.json`):
  committed, same unauthenticated public endpoint and Friday-name-guessing
  method used for BTC. 291/313 instruments found — plausible, not
  independently re-fetched (a live pull is out of scope for an offline
  audit and would not be reproducible byte-for-byte against a moving public
  feed regardless).
- **J1/K1-K3 diagnostics**, independently re-verified straight from the
  committed log files (not the commit message):
  - `fwd_futcheck_eth_log.txt`: `138/138 backtest dates have a usable
    dated-futures curve (100.0%)` — matches BTC's `275/275 (100.0%)` in
    `fwd_futcheck_btc_log.txt`. Confirmed by `grep`, exact strings quoted
    above.
  - Dynamic-leg forecast-error SD: ETH `116.02bp → 85.02bp`
    (= **26.72% reduction**, rounds to the claimed "27%"); BTC (from the
    already-committed `fwd_futcheck_btc_log.txt`, same table) `109.66bp →
    69.04bp` (= **37.04% reduction**, matches the claimed "37%"). Both
    numbers pulled directly from the log files, not recomputed from
    scratch (recomputing K1-K3 requires the full futures-curve
    interpolation machinery; the coverage and SD figures are read
    verbatim from the committed, timestamped diagnostic output, which is
    the appropriate level of scrutiny for a pure data/coverage report).

All of §4.1's numbers check out exactly against the commit message.

### 4.2 What is NOT done

The round's task explicitly asked for "*the full cost-adjusted walk-forward
that follows*" — i.e. `run_fwd_backtest.py`'s r2-vs-`futlock` sweep, merged
across all 142 candidate ETH dates (independently recomputed candidate-date
count below -- not the `ngrid=96` LP grid-resolution parameter, which is a
different number that appears in the same JSON and is easy to mistake for a
date count; an earlier draft of this note made exactly that mistake and is
corrected here) and reported the same way round 3 reported
it for BTC (§4's M4 headline table: mean net bp, loss-date count, p5,
worst). **This was not completed.**

```
$ git status --porcelain
?? applications/problem19_mot_bridge/results_crypto/fwd_backtest_eth_part0.json
?? applications/problem19_mot_bridge/results_crypto/fwd_backtest_eth_part0_log.txt
```

Both files are **untracked** (never committed, never pushed) and contain
only **part 1 of 4** — candidate dates 0..34 of **142** (verified directly:
`len([d for d in sorted(dv) if d in pos][::14])` on ETH's own dvol/index
panel = 142, matching auditor 1's independent count), i.e. **35/142 (25%)** of
the sweep, covering only 2021-03-24 .. 2022-07-13 (the earliest ~16 months
of the panel). The log's own last line: `part 1/4 -> fwd_backtest_eth_
part0.json (35 dates; merge with run_fwd_merge.py)` — `run_fwd_merge.py` was
never subsequently run on it, `run_fwd_report.py` was never run for ETH at
all, and there is no `fwd_backtest_eth.json` (the full merged file) anywhere
in the repo. This has every appearance of being cut off exactly the way the
task's own preamble warned past rounds have been cut off (output-length /
connection issues), mid-way through part 1 of a planned 4-part sweep.

### 4.3 My own partial check (clearly not a substitute for §4.2)

Given the full sweep already cost ~2412s (~40 min) for 35/142 dates
(≈69s/date), completing the remaining 107 dates plus merge/report would run
well past 90–120 minutes of LP-heavy compute on this 7.3GB machine. Per this
session's own stated discipline, I am **declining to complete it** — that is
build work finishing an unfinished round, not audit work, and the time/RAM
risk is exactly the kind this thread has flagged before. Instead, as a
bounded, explicitly-labelled **PARTIAL** check, I re-aggregated the
already-computed 35-date `part0` file myself, using the same M4 formula
read out of `run_fwd_report.py` (`net = 1e4 * (slack_up - sup_tc)`, "fees +
net funding" bundle):

| variant | n | mean net bp | loss dates | loss % | worst bp |
|---|---|---|---|---|---|
| `r2` (pre-fix, 1-day peek) | 35 | 281.4 | 3/35 | 8.6% | −37.2 |
| `futlock` (post-fix, dated futures) | 35 | 296.6 | 1/35 | 2.9% | −15.6 |

**This is not a full-panel result and I am not treating it as one.** These
35 dates are the earliest, most volatile slice of the panel (2021 DeFi/NFT
boom era, wide DVOL), not a representative draw of the eventual 142-date
sample — mean net bp here (~280-300bp) is roughly double BTC's full-panel
275-date headline (~156-161bp), which by itself shows this subsample is not
comparable to a finished panel. For what it's worth, on this slice
`futlock` does not look worse than `r2` (opposite in direction to one line
of BTC's decomposition, where `futlock` paid ~6bp more in unnetted futures
fees) — but I draw no conclusion from that about the missing 107/142 dates,
and neither should anyone reading this.

### 4.4 Item 1 conclusion

**PARTIAL.** The plumbing (parameterization, data pull, coverage/SD
diagnostics) is done correctly and independently verified. The
economically load-bearing deliverable — a full-panel before/after
cost-adjusted comparison for ETH, analogous to round 3's BTC table — is
**not done**, sits as an uncommitted ~25%-complete fragment, and was never
written up.

## 5. Does either fix change a previously reported conclusion?

- **Item 2**: No, and this is now independently confirmed rather than
  merely asserted (§3.2–3.3). The change is real but immaterial by every
  metric re-derived here.
- **Item 1**: **Cannot be assessed** — there is no full-panel before/after
  result to check a "no change" claim against, because §4.2 was never
  finished and no note was written asserting it either way. My own §4.3
  partial check gives no reason to expect the eventual full comparison
  would overturn anything (the thread's actual headline verdict — "price
  never became tradeable" — lives entirely in the unrelated
  `problem19-btc-call-spread` branch and does not depend on this ETH
  forward-construction detail at all), but that is an inference from
  incomplete evidence, not a verified fact, and I am reporting it as such
  rather than papering over the gap.

## 6. Credentials / secrets / placeholder scan

```
git diff applications/problem19-institutional-synthesis..applications/problem19-final-cleanup \
  | grep -iE "api[_-]?key|token|passcode|secret|rpa_[a-z0-9]|rvb-|crn"
```
One hit, a benign prose line in a markdown note stating *"No API key,
secret or token is used or stored"* — a description, not a credential.
Also grepped the two untracked ETH backtest files directly: clean. Grepped
the diff for `TODO|FIXME|XXX|placeholder|not implemented|hack`: no hits
added by this branch.

## 7. Recommendation

Do not close this thread yet. To actually finish the round as specified:
1. Run the remaining 107/142 ETH `run_fwd_backtest.py` dates (parts 2-4),
   `run_fwd_merge.py` them with `part0`, and `run_fwd_report.py` for a real
   ETH M4 headline table.
2. Write `final_cleanup_notes.md` with both items' verified before/after
   numbers (item 2's numbers are ready to drop in from §3 of this audit;
   item 1's are not ready until step 1 above is done), fixing the
   ~175bp→~506bp scale mislabel noted in §3.2 along the way.
3. Decide whether to commit the two currently-untracked `part0` files (as
   part of a completed, merged set) or discard them once superseded.

This audit file and its findings are otherwise sufficient for someone to
independently reproduce every number quoted above without re-running the
full pipeline.
