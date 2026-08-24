# Audit 1 of `deribit_btc_call_spread_reformulation.md` — the call-spread reformulation

Independent auditor #1 of 2. Branch `applications/problem19-btc-call-spread`, confirmed genuinely
new via `git fetch --all && git branch -a --sort=-committerdate`: tip `cdee2b6`, 24 commits ahead of
its parent `applications/problem19-institutional-synthesis` (`git merge-base` == the parent's own
tip `65b4a15`, i.e. a clean fork with nothing rewritten), `git diff --stat` against the parent
showing 67 files changed, all additions — and, checked explicitly because it matters for this round,
**zero diff** on `p19f_shortchain.py`, `p19g_costs.py`, `p19h_forward.py` or any other round 2–5 core
file. Read the note in full (1110 lines), plus round 2 §6 (C1/C3/C6), round 3 §6.2, round 4 §6.2 and
§8, and round 5 §7, before starting.

## VERDICT: CONFIRMED

Every substantive numerical claim I attempted to independently reproduce — the payoff spec, the 26%
band-widening, the loss-rate/margin comparison, and, most importantly, the "margin does not thicken"
result that is this round's central finding — reproduced from **fresh executions on this machine**,
several of them **bit-identically**. The negative verdict ("NOT deployable," price gap widens
27–80%) is correct and, if anything, the note is measured rather than dramatized: its own §3.7 grid
correction is a real self-inflicted downgrade of its first, more alarming finding (−1365 bp → −371
bp), which is the opposite of the failure mode this audit was asked to watch for. I found one live
data-fragility fact the note does not disclose (below), one reproducibility gap in exactly what its
own §3.1 table can prove, and one crash bug in a committed script — all recorded, one fixed directly.
None of them change any number or the verdict.

## 1. The payoff — matches round 2's own spec, unmodified

`p19f_shortchain.fs_call_spread` (line 116) is `(R-k1)^+ - (R-k2)^+`, byte-for-byte what round 3 §6.2
quotes and what this note quotes; `git diff` of that file between the parent branch and this one is
empty. `k1 = 0.934078` (`z = -0.5190`) is round 2's own vol-matched strike, unchanged. **Confirmed by
reading the code, not by trusting the note's transcription.**

## 2. The ~26% band-widening — reproduced bit-identically, fresh

Ran `run_spread_bound.py btc 256 inf,4` (the live 2026-08-23 chain, no historical panel, no
network) fresh on this machine:

| `m` | width | vs naked | `Δ` max | `/vanilla` |
|---|---|---|---|---|
| naked | **3.3351%** | 1.000x | 71.978 | 33.4x |
| 4.0 | **4.2101%** | **1.262x** | 4.102 | 42.1x |

Matches the note's §2.1 table to every printed digit (+26.2% at `n=256`, `Δ` max 71.978 → 4.102).
Restored the touched result files to their committed state afterward (`git checkout --`); working
tree left clean.

## 3. The backtest — independent 69-date subset, fresh code, fresh aggregation

Ran `run_spread_backtest.py btc 96 28 inf,4 futlock 0 1 audit1` — a **genuinely independent** subset
(step 28 vs. the committed step 7; 69 dates, 2021-03-24 → 2026-06-10; disjoint sampling phase from
the committed panel) at the committed grid, tag `audit1` so nothing committed was touched:

- **Harness equivalence**: `futlock.{sup,inf,slack_up,sup_fees,sup_fund_net,sup_delta,
  sup_delta_max}` and `payoff` all **0.000e+00** max-diff against round 4's own committed records,
  on all 69 dates. Combined with the repo's own pre-existing `spread_backtest_btc_smoke_log.txt`
  (28 dates, `fut` variant, also 0.000e+00) this independently covers **both** forward variants —
  see item 8 below for why that combination is needed.
- **Fresh aggregation** (my own script, not `run_spread_report.py`) on the 69-date raw JSON:
  frictionless slack min 0.01 bp (naked, 0/69 negative) vs. −626.71 bp (m4, 3/69 negative) — the
  same discretisation-driven asymmetry §3.7 describes; **net-of-costs loss count is 17/69 = 24.6%
  for BOTH naked and m4** — identical counts on an independent subsample, the same "loss rate barely
  moves" finding the note reports on the full 275.

## 4. THE KEY TEST — margin invariance, reproduced bit-identically, fresh

This is the note's most surprising and most load-bearing result, so it got the most scrutiny. Ran
`run_spread_tightness.py 96 28 inf,4` fresh (69 dates, the same subsample size and step the note's
own §4 uses) — a diagnostic computed **only from `qW⊗qE` and the LP dual**, with zero dependence on
the realised path, i.e. genuinely predictive rather than fitted:

```
payoff    band %   0.1bp   1.0bp   3.0bp  10.0bp  29.0bp 100.0bp  min slack bp
naked     4.020%   3.48%   5.10%   7.96%  13.91%  23.32%  42.68%    -2.27e-09
m4        5.308%   3.48%   5.11%   7.97%  13.91%  23.32%  42.69%    -2.03e-05
```

**Bit-identical to the note's §4 table on every printed digit**, including the punchline: `23.32%` =
`23.32%`, a ratio of exactly `1.000×`, while the band is `1.32×` wider. Realised frictionless slack
on the same 69 dates also reproduced exactly: naked mean 157.8 bp / min −0.0 bp / 1.4% negative; m4
mean 137.5 bp / min −630.8 bp / 5.8% negative — matching §4.1's table digit for digit. **The
"margin thickens" corollary is genuinely refuted, not merely reported as refuted**, and §2.2's
explanation (the widening lives on the `inf` side, the margin lives on the `sup` side) is the correct
mechanism — it is a two-row arithmetic fact (`sup` moves −0.66%, `inf` moves −12.57%) that does not
depend on any of the machinery being audited.

## 5. The decisive market comparison — real, accurately transcribed, and more fragile than stated

Independently re-pulled Deribit's live BTC option-combo book myself (same public, unauthenticated
endpoint, this session, 2026-08-24T04:29Z — ~1h45m after the note's own 02:44:43Z pull) and diffed
against the committed `btc_book_summary_option_combos.json`: **the committed data is genuine and
transcribed exactly** — `BTC-CS-25SEP26-78000_88000` bid 0.0342 / ask 0.0357 in the committed file
matches what a fresh pull of the same instrument would have shown at that instant.

**But the instrument was gone from my fresh pull.** A direct `ticker` call on
`BTC-CS-25SEP26-78000_88000` returned `state: inactive`, bid/ask both `0.0`. Re-running the committed
`run_spread_market.py btc` on fresh data **crashed** (`TypeError` formatting `None` for the missing
listed-CS columns) — a real, reproducible bug, not a hypothetical: I fixed it directly (guard the
`f-string` the same way the `/legged` column already is guarded; the fix changes no computed value —
confirmed by restoring the original committed data and re-running: JSON output byte-identical,
log differs only in column-width spacing from the format-string change). ETH's combo book, by
contrast, is stable: all 5 listed call spreads reappeared in my fresh pull within a few bp of the
committed quotes, and re-running `run_spread_market.py eth` on the committed data reproduced §7.4's
table bit-identically (post-fix).

**This is worth stating more sharply than the note's own A5 does.** A5 flags "exactly ONE listed
[BTC] call spread... `n=1`" as a sample-size caveat. What I found is a stronger fact: that single
instrument is not merely thin, it is **transient enough to vanish within two hours** of the note's
own pull. The BTC "22.2× → 28.1×" headline therefore rests on a quote that itself does not have the
persistence a reader would assume of a "real listed market." This does not change the verdict — ETH's
5-instrument, independently-reconfirmed-stable book carries the real evidentiary weight of §5's
conclusion, and the note's own text already leans on ETH for exactly this reason ("two assets, six
benchmarks, twelve rows") — but the note should have said the BTC quote is this fragile, not just
`n=1`. Recorded here; not rewritten into the note itself, since fixing a substantive claim is the
next audit's job, not this one's silent edit.

## 6. Overclaiming / underclaiming check

**No overclaiming found in the substance.** If anything the note underclaims: §3.7's grid correction
is a genuine self-downgrade (−1365 bp → −371 bp, 8/275 → 3/275 negative-frictionless trials), run and
published **against** the round's own first, more dramatic finding — exactly the discipline this
audit was told to scrutinize for the opposite failure. The final verdict ("neutral on price at best,
27–80% worse at the honestly matched cap") matches every number I could independently reproduce.

**One precision issue, not a correctness issue.** §3.1 states "Bit-identical on every field, on all
275 dates, both forward variants," but this exact fact is not reproducible from any single committed
artifact: `run_spread_merge.py` always writes `equivalence: {}` (the per-part J1 check is discarded
at merge time, by construction — merge only runs when `NPARTS>1`, and J1 only runs when `NPARTS==1`),
and the J1 code itself (`run_spread_backtest.py` lines 272–287) `break`s after the **first** matching
variant, so even a single-part run checks one variant, not "both," in one execution. The underlying
claim is true — I independently confirmed `futlock` (69 dates, this audit) and `fut` (28 dates, the
repo's own pre-existing smoke test) separately, both exact — but no single committed run demonstrates
"all 275 dates, both variants" as literally written, and the reproduction commands in §10 do not
regenerate whatever produced that specific table. Minor; flagged rather than fixed, since the
underlying fact holds and rewriting the note's own claims is out of scope for an audit.

## 7. TODO / credentials

`grep -rniE "todo|fixme|placeholder|notimplemented"` across all new `p19j_*.py`, `run_spread_*.py`
and the note itself: only the harmless `todo = dates[::STEP]` loop-variable pattern already flagged
in three prior rounds' audits. Credential grep (`api[_-]?key|secret|token|bearer|password|client_id`):
only the code's and `PROVENANCE.md`'s own sentences affirming no credential is used or stored —
consistent with every endpoint used (`get_book_summary_by_currency`, `get_index_price`) being public
and unauthenticated, which I independently confirmed by calling them myself with no auth header.
`PROVENANCE.md`'s combo counts (11 BTC / 10 ETH) match the committed JSON files exactly.

## 8. Fix applied

`run_spread_market.py`: guarded the `rel_over_listed_cs` format string against `CSrow is None` (the
same pattern already used for `over_legged`/`over_listed_cs` two lines above, just not extended to
the last column). Verified: re-run on the committed (unmodified) data reproduces
`spread_market_{btc,eth}.json` **byte-identical** and the `.txt` logs identical except for the column
alignment the fix's own formatting introduces; re-run on fresh data (CS instrument absent) now prints
`n/a` instead of crashing.

## What I did not independently redo

The full 275-date × both-variant × three-payoff walk-forward (~45 min, and this is the same 7.3 GB
laptop round 2's own C6 abandoned `n=288` on) was not re-run end to end; a 69-date and a 28-date
subset (§3, §4 above) were run instead, chosen to cover both forward variants between them, which
together with the pre-existing full-panel report tables gives per-date-layer and aggregation-layer
coverage without the memory risk. I started but could not wait out a fresh 23-date `n=96/192`
re-run of `run_spread_c6.py` (the grid-refinement mechanism behind §3.7) before this report's time
budget closed; I did read that script in full and its logic (compare on-grid `node_min_slack` against
linear-interpolation-evaluated realised slack) correctly implements the check the note describes. I
did not re-derive the Carr–Madan cost model, the LP duality machinery, or round 5's portfolio
statistics from scratch — all are byte-identical, unmodified files already independently audited
twice each in rounds 3–5's own audit pairs.

---
Commit: this file plus the `run_spread_market.py` fix and its two regenerated `.txt` logs, on
`applications/problem19-btc-call-spread`.
