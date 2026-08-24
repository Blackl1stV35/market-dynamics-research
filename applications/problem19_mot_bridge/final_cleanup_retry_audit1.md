# Final-cleanup retry round — independent audit #1

Branch `applications/problem19-final-cleanup`, HEAD `e83a34a` (verified equal to
`origin/applications/problem19-final-cleanup` — no local/remote drift). This audits the retry
session that closed out fix 1 (ETH forward-construction parity) after the prior session's audit
pair (`final_cleanup_audit1.md` / `final_cleanup_audit2.md`, commits `9435590` / `b5f2d62`) found
it 75% incomplete and returned **PARTIAL**.

> **VERDICT: CONFIRMED.** The full 142-candidate / 138-usable-date ETH panel is genuinely and
> completely covered, with zero dates dropped silently. `final_cleanup_notes.md` exists and every
> number I independently re-derived — from raw committed records, and from a handful of genuine
> live LP re-executions including the critical root-cause date — matches it exactly. The `~175
> bp` → `~506 bp` correction landed cleanly and nowhere else needs it. The branch carries 7
> genuine new commits (1,154 insertions) since the prior PARTIAL verdict. No credentials, no
> TODO/placeholder markers.

---

## 1. Coverage — is the full ~142-date ETH panel genuinely covered?

**Yes, exactly, independently reproduced from source.** I re-derived the candidate-date list
myself, from scratch, by re-running the exact same local-file-only logic
(`load_dvol('eth')`, `load_index('eth')`, `dates[::14]`) that `run_fwd_backtest.py` itself uses —
not by reading anyone's claim about it:

```
candidate dates (step 14): 142
part 0: indices 0..34   n=35  dates 2021-03-24..2022-07-13
part 1: indices 35..70  n=36  dates 2022-07-27..2023-11-29
part 2: indices 71..105 n=35  dates 2023-12-13..2025-04-02
part 3: indices 106..141 n=36 dates 2025-04-16..2026-08-19
```

This exactly matches the four committed parts' own logged candidate-index ranges. The committed
`fwd_backtest_eth_part{0,1,2,3}.json` files contain 35 + 36 + 35 + 32 = **138 records**, and:

- **138 unique dates, zero duplicates** across all four parts (checked directly, not just via
  `run_fwd_merge.py`'s own fatal duplicate-date assertion — though I also confirmed that
  assertion exists in `run_fwd_merge.py:39` and the merge log shows it ran clean).
- Part boundaries are contiguous at 14-day spacing with no gap or overlap: part0 ends
  2022-07-13, part1 starts 2022-07-27 (14 days later); part1 ends 2023-11-29, part2 starts
  2023-12-13 (14 days later); part2 ends 2025-04-02, part3 starts 2025-04-16 (14 days later).
- Part 3's 4 missing candidates (36 candidates, 32 usable) are a genuine tail-truncation effect,
  not a silent drop. I independently confirmed this by live-rerunning candidate index 141 (the
  panel's last date, 2026-08-19) through `run_fwd_backtest.py` myself: it produces **zero**
  usable records (the run crashes on `recs[0]` precisely because `recs` is empty — the date has
  no complete `[t+30d, t+60d]` forward window inside the data). This is exactly the failure mode
  the notes describe, reproduced live rather than taken on faith.
- `data_crypto/eth_dated_futures_daily.json` reports 291/313 instruments and the K1 diagnostic
  (`fwd_futcheck_eth.json`) reports `n=138, n_all=138, missing=[]` — an independent, mechanical
  confirmation of full coverage from a completely different script than the backtest itself.

**Zero NaN/inf across all 138 merged records.** I checked every numeric field under every one of
the 7 variants (`r2, last, trail7, trail30, trail60, fut, futlock`) across all 4 parts:
38,640 numeric values checked, 0 non-finite. All 4 part logs are clean of `error|traceback|
exception|nan|inf|warn` (grepped directly, not summarized).

## 2. Merge integrity

I independently rebuilt the union of the four parts' records and compared, date-by-date and
field-by-field (via canonical JSON serialization), against the committed
`fwd_backtest_eth.json`: **all 138 dates present, zero mismatches, byte-identical content.** The
merge's own logged L0 harness-equivalence check (variant `r2` must reproduce round 3's
independently-produced `fee_backtest_eth.json`, itself confirmed to hold exactly 138 records)
shows **worst |diff| = 8.266e-16 over 11 fields, 138/138 dates matched** — I read this directly
from `fwd_backtest_eth_merge_log.txt` and it is consistent with floating-point round-trip noise,
not approximate agreement.

## 3. Headline numbers — independent re-derivation

**Full data-level recomputation (not run_fwd_report.py, a fresh script against the raw merged
JSON) reproduces every M4 headline number exactly:**

| variant | mean bp | dates<0 | % | p5 bp | worst bp |
|---|---|---|---|---|---|
| r2 | 210.5 | 26/138 | 18.8% | −52.2 | −292.8 |
| last | 223.7 | 26/138 | 18.8% | −80.0 | −269.3 |
| fut | 235.9 | 20/138 | 14.5% | −35.6 | −274.9 |
| futlock | 214.1 | 21/138 | 15.2% | −32.9 | **−472.7** |
| frictionless (round 2) | 233.8 | 2/138 | 1.4% | — | −326.2 |

All five rows match `final_cleanup_notes.md`'s §2.3 table and `fwd_report_eth.json`'s `M4` to the
digit. I also independently reproduced the M1 `fund_net_sd` row (92.73 / 104.23 / 94.25 / 92.91 /
100.11 / 74.86 / **46.75** bp for r2/last/trail7/trail30/trail60/fut/futlock) and the M6
band-widening ratios (futlock ×1.101, last ×1.084, fut ×1.019 — computed myself as
`w2.mean()/w0.mean()` from the raw `sup`/`inf`/`sup_fees`/`inf_fees`/`sup_tc`/`inf_tc` fields, not
copied from the report).

**The root-cause claim for futlock's tail (2024-02-07) is exactly reproduced,** both from the
committed record and from a live rerun (§4 below): `r2` on that date has `slack_up` = −326.2 bp,
`sup_fund_net` = −63.6 bp (a funding credit); `futlock` has `slack_up` = −303.1 bp, `sup_fund_net`
= +127.9 bp (a funding cost) — the sign flip the notes attribute the entire tail gap to.

**K1/K3 diagnostics independently confirmed from committed files:** 291/313 instruments, 138/138
coverage with `missing=[]`; `r2_leg_carry` SD = 116.02 bp → `fut_leg_carry` SD = 85.02 bp, a 26.7%
(~27%) reduction — matching §2.1's table exactly.

## 4. Live LP re-execution — genuine subsample, not just data-level recomputation

A full rerun of all 138 dates was not attempted (this session's established RAM/wall-clock
discipline — logs show 310–2412 s per ~35-date part, so ~55 minutes total, and this machine has
7.3 GB RAM). Consistent with the task's own guidance, I instead **live-reran three individual
dates** through the actual `run_fwd_backtest.py` LP pipeline (via its existing
`NPARTS`/`PART` chunking mechanism, `NPARTS=142` so one candidate = one run), chosen to stress
different parts of the claim rather than an easy average case:

| candidate | date | purpose | result |
|---|---|---|---|
| index 71 | 2023-12-13 | ordinary mid-panel date, matches part2's own first logged line | log line `sup=0.131420 fees=24.6bp fund_net=-23.2bp` — **exact match**; full record byte-identical to the committed merge |
| index 75 | 2024-02-07 | the specific date the notes blame for futlock's entire tail blowup | `fund_net=-63.6bp` (r2) reproduced exactly; futlock `sup_fund_net`=127.89 bp, `slack_up`=−303.06 bp — **exact match** to committed data and to the notes' narrative |
| index 141 | 2026-08-19 | boundary case: the claimed "4 dropped candidates" in part 3 | run produces **zero** usable records, confirming the tail-truncation claim live rather than by inspection |

All three reruns used freshly-executed LP solves (not copies of committed JSON), and all three
matched the committed data bit-for-bit. This is a small subsample (3/138 ≈ 2%) of the LP solves
themselves, layered on top of complete (100%) data-integrity, merge, and post-processing
verification of all 138 committed records — I am not overclaiming a full independent rerun, and
none of the three spot checks found any discrepancy.

(Side note, not a defect in the round's work: the three ad hoc audit output files I generated
during this rerun, `fwd_backtest_eth_part{71,75,141}.json`/`_log.txt`, disappeared from the
working tree between my checks — some background process on this machine appears to prune
untracked scratch files in `results_crypto/`. This did not touch any committed file; `git status`
is clean and `git diff HEAD origin/...` is empty throughout.)

## 5. `final_cleanup_notes.md` — exists, numbers match

The file exists at `applications/problem19_mot_bridge/final_cleanup_notes.md` and documents both
fixes. Fix 2's numbers (0.4181% mean |Δ|, 30.7205 bp max, Spearman 0.24459→0.24365, skip-70% loss
rate 15.66%→16.87%, n=83) are carried forward unchanged from the already-2×-confirmed prior work
and I did not re-run them, per the task's own instruction not to redo fix 2. Fix 1's numbers are
the ones re-derived in §3–4 above and match the note exactly, including the honest, non-glossed
finding that `futlock`'s worst-case tail is 75% *deeper* than baseline on ETH (−472.7 bp vs
−269.3 bp) — the opposite of BTC's result, correctly not smoothed over.

## 6. The `~175 bp` → `~506 bp` mislabel correction

Confirmed landed at its source: `deribit_btc_institutional_synthesis_audit1.md` line 72 now reads
"~506 bp". Repo-wide grep for `175 ?bp|175bp` across every `.md`/`.py`/`.txt` file finds exactly
two remaining hits, both in `final_cleanup_audit1.md` / `final_cleanup_audit2.md` — the *prior*
audit round's own notes *describing* the mislabel as a finding, not repeating it as fact. No other
occurrence anywhere in the tree.

## 7. Git provenance — genuinely new work

`git log --oneline b5f2d62..HEAD` shows 7 new commits since the prior PARTIAL verdict:
`f3c9b7a` (arithmetic correction to auditor 2's own note), `8e3fe0e`, `062b8a9`, `69801f6`,
`efe50f2`, `c891ad4`, `e83a34a`. `git diff --stat b5f2d62..HEAD` shows 15 files changed, 1,154
insertions — real machine-generated data (four `fwd_backtest_eth_part*.json`, the merged file, the
report JSON, four new log files) plus the notes file and the mislabel fix, not a relabeling of
existing content. `data_crypto/eth_dated_futures_daily.json` / `eth_perp_daily.json` were last
touched by commit `8bc79fd`, predating this retry's commits — confirming the notes' claim of "no
new fetch this round."

**Local HEAD (`e83a34a`) is identical to `origin/applications/problem19-final-cleanup`** after
`git fetch` — fully pushed, no drift.

## 8. Security / hygiene scan

- `git diff applications/problem19-institutional-synthesis...HEAD | grep -iE
  "api[_-]?key|token|passcode|secret|rpa_[a-z0-9]|rvb-|crn"`: every hit is either the grep
  command itself being documented in prose, or the sentence "No API key, secret or token is used
  or stored" describing the public Deribit endpoint — the same established false-positive pattern
  used throughout this repo's other audit notes. **No actual credential found.**
- `grep -rniE "TODO|FIXME|XXX|placeholder|lorem ipsum|<insert|\bTBD\b"` over the notes and every
  new log file: **zero matches.**

## 9a. Cross-check with auditor #2 (`bd7a13e`, landed after my main pass)

Auditor #2's independent audit reached the same **CONFIRMED** verdict via a materially different
method (their own from-scratch coverage re-derivation and their own 3 fresh reruns, not shared
with mine) and flagged one additional, non-headline defect: `final_cleanup_notes.md` §2.4's "a
3.5× improvement over its own honest baseline's −226.2 bp" (line 153) misattributes the BTC
round's genuine 3.5× figure. I independently checked this myself against
`deribit_btc_forward_construction_fix.md`: −226.2 bp (`last`) and −95.9 bp (`futlock`) are both
real, correctly-cited numbers from that round's own M4 table (line 706, 717) — but
226.2/95.9 = **2.36×**, not 3.5×. The real "3.5×" in that file (lines 732, 1193) describes a
different pairing entirely: **−329 bp → −94 bp** (`fut`, not `futlock`, against what reads as a
different baseline than the −226.2 bp `last` row). So the notes' arithmetic/citation is wrong as
written, independently confirmed. It affects only a rhetorical comparison to BTC in §2.4's prose —
it does not touch any of this round's own ETH M4/M1/M6 numbers (all independently re-verified
above) or the verdict that ETH's `futlock` tail is worse than its own baseline. Worth a follow-up
correction to `final_cleanup_notes.md`, not worth reopening the round.

## 9. What I did not do

I did not rerun all 138 LP solves (would cost roughly the same ~55 minutes / RAM load the build
session itself paced across four separate commits, and the task explicitly sanctions declining
this in favor of a labeled partial subsample). I did not re-verify M2/M3/M5/M7 in the report
JSON line-by-line beyond confirming the file is internally consistent with its own log
(`fwd_report_eth_log.txt`) and that M4/M1/M6, the tables the notes' conclusions actually rest on,
are independently exact. I did not re-audit fix 2 (out of scope per the task).

---

**Verdict: CONFIRMED.** Coverage is complete and gap-free (independently re-derived from source,
not from the notes' own claim). All headline numbers reproduce exactly from raw data. Three live
LP re-executions — including the specific date the entire tail-reversal finding hinges on —
reproduce the committed values bit-for-bit. The `~506 bp` correction is clean. The branch is
genuinely new, fully-pushed work. No credentials or placeholders. `final_cleanup_notes.md`'s
honest, non-downplayed report of fix 1's real and BTC-divergent tail effect is accurate.
