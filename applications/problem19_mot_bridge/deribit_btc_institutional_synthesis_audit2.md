# Audit #2 — the institutional synthesis (adaptive filter + diversified rolling book)

Auditor #2 of 2, independent of round authorship. Branch `applications/problem19-institutional-synthesis`
verified genuinely new via `git fetch --all && git branch -a --sort=-committerdate` (most recently
created `applications/problem19-*` branch) and `git diff --stat` against its parent
`applications/problem19-btc-forward-construction`: 24 files changed, **all additions** (15 commits,
+43,290/−0 lines) — one new note, `p19i_core.py`, five new `run_inst_*.py` drivers, and their
`results_crypto/inst_*` outputs plus a first-ever ETH cost run. `git diff --stat` on every
pre-existing path is empty: **no file from rounds 1–4 was touched.**

**VERDICT: PARTIAL.** The round's two headline claims — the adaptive filter does not discriminate
winners from losers, and portfolio diversification works and is worth roughly half the naive
benefit once overlap is priced — both independently reproduce **exactly** from the committed JSON
with completely fresh code (§2–§3 below). The correlation structure, the VIF, the ETH/joint-book
cross-correlation, and the calendar-bucket filter+book combination all matched the note's own
numbers to displayed precision on every value checked. **One genuine, previously-uncaught
look-ahead defect was found in the "ex-ante" signal's own construction** (§1): it is real, it is
exactly the class of bug this thread has been burned by before, and the note's own S1 audit cannot
see it for the same structural reason round 2's original C5 could not see round 4's one-day peek.
Its likely real-world magnitude is bounded and probably immaterial to the qualitative verdict, but
I could not fully confirm that with a downstream re-run (§1.4 explains why, honestly). No
overclaiming found — if anything the note under-sells nothing and over-hedges everything (§4). No
TODO/FIXME/placeholder/credential found (§5).

## 1. The look-ahead audit — S1 is real but incomplete, and the gap is a genuine bug

### 1.1 What S1 actually proves

`run_inst_signals.py`'s S1 corrupts every index level strictly after a trial's own observation
instant (a path-varying multiplier, correctly not a common factor — a common factor would cancel in
the ratio payoff and pass vacuously, exactly round 2's own first-C5 failure mode) and requires
`sup`, `inf`, `E_ν[slack]` to return bit-identical. I re-read `corrupt()` line by line: it modifies
only the index **level** field of `ix[dd]`, never the funding-sum or hour-count fields. So S1
genuinely proves the ex-ante panel does not depend on **future price levels**. That part is correct
and I don't dispute it.

### 1.2 What S1 cannot see, found by direct code inspection

`run_inst_signals.py` imports `daily_carry` from `p19h_forward` — **not** `est_last` or
`est_trailing`, round 4's own strictly-trailing, look-ahead-free estimators, which the same module
also exports. `solve()` then sets `carry = float(cdd[i])`, i.e. `cd[i]` — **day `t`'s own funding
sum**, textually identical to `p19h_forward.est_r2`, which round 4 §1.4 proved reads up to 24 hours
of information that has not happened at the `S_t` observation instant (00:00 UTC of day `t`; day
`t`'s funding archive is not complete until 24:00 UTC of day `t`). This forward (`F_W`, `F_E`) feeds
`Rm = (g·F_E)/(g·F_W)`, the LP's own payoff matrix — so it is upstream of **every** `xa_*` field:
`xa_sup`, `xa_width`, `xa_nu_mean`, `xa_nu_p5/p10/p25`, `xa_nu_safe29`, `xa_margin`. The round's own
claim (§1.3: *"computable at 00:00 UTC of day t from the LP alone. It contains no future."*) is true
of the **theoretical** neutral-coupling object round 4 §6.2 defines, but not quite true of **this
round's own implementation** of it, which reuses round 2's unfixed forward rather than round 4's
fix.

### 1.3 Independent confirmation this is a real, nonzero dependency

I rebuilt an N1b-style test (round 4's own name for exactly this check) against `run_inst_signals.py`'s
own `solve()`: corrupt only day `t`'s funding sum, leave every other input untouched, on the same 8
sampled dates S1 uses.

```
  2021-03-24  d_sup=1493.30 bp   d_nu_mean= 76.06 bp   d_nu_p5= 0.26 bp
  2021-11-17  d_sup=1380.09 bp   d_nu_mean= 79.34 bp   d_nu_p5= 0.09 bp
  ...(8 dates, all nonzero)...
  max d_sup = 1493.3 bp, max d_nu_mean = 83.6 bp, max d_nu_p5 = 0.86 bp
```

Every value is nonzero — proving `xa_sup`/`xa_nu_mean`/`xa_nu_p5` genuinely depend on day `t`'s own
(not-yet-complete) funding record, which S1 never perturbs. **This is not a hypothetical: it is the
same mechanism round 4 already named and fixed for the trial P&L side, surviving unfixed on the
signal side.**

### 1.4 Why I did not go further, stated honestly rather than glossed over

The corruption size above (`isum += 0.005`, ≈12× the archive's own standard deviation) was chosen to
give a clean nonzero-vs-zero teeth check, in the same spirit as round 2/4's own synthetic corruptions
— **it is not a real-world magnitude** and `1493 bp` should not be read as "the bug is worth 15% of
notional." For a realistic bound I rely on round 4's own prior measurement of the *identical*
`cd[i]` construction (its own N1b test, §5 of the forward-construction note): corrupting day `t`
alone moved `F_E` by at most **$517** and `sup` by at most **59 bp** of notional, across round 4's
own 8 sampled dates, and round 4 §6.1 separately showed that swapping the *entire* forward
construction (a strictly larger change than fixing one day's peek) moves the full-sample frictionless
`sup`/slack distribution by **under 1%** in the mean and by comparable amounts in the tail
percentiles. Since the signal is the *predictor*, not the outcome (the trial P&L target already uses
round 4's corrected `futlock`), a small residual noise source in the predictor should, if anything,
attenuate rather than inflate the already-measured `ρ ≈ +0.24` — so this bug plausibly does **not**
overturn "the signal fails to discriminate sign," but that is an argument, not a rerun. I attempted
the rerun with the fix (`est_last` in place of `cd[i]`, all 275 dates); it did not finish inside a
safe time budget on this machine — this session found two other `run_inst_signals.py` processes
already running concurrently in this exact working tree (not mine; consistent with a parallel
auditor #1 also active here), and per this project's own standing "sequential workflows only" memory
constraint (a 7.3 GB laptop that has crashed once under concurrent heavy load), I killed my own
LP-heavy rerun rather than contend for memory with someone else's in-flight work. **I did not patch
the committed code**, because editing `run_inst_signals.py` without regenerating its committed JSON
and the note's own numbers would leave code and data inconsistent, which is worse than an honest gap.

**Recommendation for the next round:** in `run_inst_signals.py`, replace
`from p19h_forward import daily_carry` / `carry = float(cdd[i])` with
`from p19h_forward import est_last` / `carry = est_last(cd_r2, i)` (or `est_trailing`, matching round
4's own headline choice), and re-run `run_inst_signals.py` → `run_inst_filter.py` → `run_inst_viz.py`
before this note is relied on for a numeric threshold, not just a qualitative verdict.

## 2. Independent rebuild of the threshold sweep

Fresh script, reading only `fwd_backtest_btc.json` (variant `futlock`, cost = `sup_fees +
sup_fund_net`) and `inst_signals_btc.json`, with its own `sweep_loss()` — no import of
`p19i_core`'s statistics helpers.

| signal | skip 0/10/20/30/40/50/60/70% loss rate, my rebuild | note's table |
|---|---|---|
| `xa_nu_mean` | 19.3 19.0 19.1 19.3 18.8 18.1 18.2 15.7 | **identical** |
| `xa_width` | 19.3 19.0 19.1 19.8 19.4 18.1 17.3 15.7 | **identical** |
| `xa_negdvol` | 19.3 18.6 19.1 20.8 20.6 20.3 19.1 18.1 | **identical** |
| `xp_slack` (oracle) | 19.3 13.4 8.6 4.2 2.4 1.4 0.0 0.0 | **identical** |

Every cell matches to the displayed decimal on all four signals × eight thresholds. The oracle's
sharp monotone collapse to 0.0% against every ex-ante signal's flat 15.7–20.8% band is confirmed,
not an artefact of the note's own bucketing code.

## 3. Independent rebuild of the diversification / correlation / ETH results

**Correlation and VIF** (fresh `autocorr`/`roll_sums`, reading `fwd_backtest_btc.json` directly):
lag-by-lag ρ reproduced **exactly** (lag 1 `+0.424`, lag 2 `+0.074`, lag 3 `−0.050`, … lag 8
`−0.014`); `Σρ(1..8) = +0.621` (note: `+0.621`); `k=4` → `P(loss)=2.6%`, `VIF=1.695` (note: `1.69`);
`k=13` → `0/263`, `VIF=1.926` (note: `1.93`). **No double-counting or bookkeeping error found** —
`roll_sums` is a correct rolling-window sum via cumsum, and the concurrency count (`sum(1 for s in
book if s["t"] <= r["t"] < s["E"])`) correctly reproduces min 8 / median 9 / max 9.

**The realised-correlation claim specifically** (task point 3's central ask): I computed
`corr(ETH pnl, BTC pnl)` and the joint-book statistics from scratch off `fee_backtest_eth.json` and
`fee_backtest_btc.json` directly — `ρ = +0.4087` (note: `+0.409`), joint sd ratio `1.178×` (note:
`1.18×`), single-trial loss rates BTC 23.9% / ETH 18.8% / joint 15.2% (note: identical). The note's
own within-asset-vs-cross-asset comparison (`+0.41` cross-asset against `+0.05`–`+0.10` within-asset
past lag 1) is not assumed independence dressed up — it is a measured number that reproduces exactly,
and the joint-book sd is honestly reported *above*, not at, the independent figure.

**Calendar-bucket filter+book combination (F6)**, fresh bucketing code: unfiltered monthly
`P(loss)=3.1%` (64 buckets, mean 669.6 bp, worst −247.8 bp), quarterly `0.0%` (22 buckets, worst
+234.9 bp); `xa_nu_mean` skip-50% monthly `9.5%` / quarterly `6.2%`; oracle skip-50% monthly `0.0%`
/ quarterly `0.0%` — **every number identical** to the note's own F6 table, confirming the "filter
shrinks the book and buys back nothing" reading is not a bucketing artefact.

**Block bootstrap (P6):** reviewed the circular-block construction (`BLOCK=18` trials, `NBOOT=3000`,
modular indexing) — standard and correctly implemented; not independently re-run given it changes
nothing qualitative and adds compute on an already resource-constrained machine.

## 4. Overclaiming / underclaiming check

Read the verdict, §6 (honest audit, A1–A10) and §7 against the underlying tables looking specifically
for a "diversification helps" or "filter works" narrative outrunning the numbers. Found none. If
anything the note volunteers weaknesses a less careful round would bury: the governing caveat (A1,
repeated at the top of the verdict block and in the JSON payload's own `meta` field) that this whole
book sells at `sup`, which round 2 measured at 33× a listed option's spread — stated *before* any
diversification number, not as a footnote after. The `0/263` and `0/6` records are given a
rule-of-three effective-sample correction (27.6%, not 0%) unprompted. The monotonically declining
per-trial P&L (2021 `+282bp` → 2026H1 `+78bp`) is flagged as an open, unresolved question rather than
explained away. The one filter row that looks good (`xa_negdvol`, 0/15 quarters) is explicitly
diagnosed as "a smaller book with the same tail, not a better one" rather than left to flatter the
filter's case. I checked this reading against my own independent rebuild (§2–§3) rather than taking
the note's self-assessment on faith, and found no daylight between the two.

## 5. TODO/FIXME/credential scan

`grep -rniE "TODO|FIXME|PLACEHOLDER|NotImplemented|XXX|HACK"` across `p19i_core.py` and all five
`run_inst_*.py`: **zero matches.** Credential scan (`api[_-]?key|secret|token|password|bearer`):
the only hit is the note's own sentence stating no credential is used. Consistent with the round's
own claim that every Deribit endpoint behind the committed data is public and unauthenticated.

## 6. Verdict

**PARTIAL.** The filter-fails / diversification-works headline, the correlation structure, the VIF,
the ETH extension and the joint-book result all **independently reproduce exactly** from the
committed data with fresh code — nothing in §2–§5 required a correction. **One real defect** was
found in the "ex-ante" signal's own forward construction (§1): it inherits round 2's one-day funding
look-ahead rather than round 4's fix, the round's own S1 test cannot see it (a different input than
the one S1 perturbs), and I confirmed the dependency is genuinely nonzero rather than fixing and
re-verifying it end-to-end, for stated, honest reasons (compute cost and a concurrent session sharing
this working tree). Given round 4's own bound on how much forward-construction choice moves these
statistics (<1% in aggregate) and the fact that the contaminated variable is the predictor rather
than the outcome, the qualitative verdict — the ex-ante filter does not discriminate sign — is very
likely robust to this bug, but that is inference, not a rerun, and is reported as such rather than
asserted as settled.
