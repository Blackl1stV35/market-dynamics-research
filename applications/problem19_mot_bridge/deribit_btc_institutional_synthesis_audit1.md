# Audit 1 of `deribit_btc_institutional_synthesis.md`

Independent auditor #1 of 2. Branch `applications/problem19-institutional-synthesis`, confirmed
genuinely new off `applications/problem19-btc-forward-construction` (`git fetch --all && git branch
-a --sort=-committerdate` showed it as the newest `problem19-*` branch; `git diff --stat` against the
parent shows 24 new files, 43,290 insertions, zero deletions, nothing modified in rounds 1–4's own
files). Working tree was clean at the start.

---

## VERDICT: CONFIRMED, with three overclaims found and fixed, and one non-material defect recorded

The round's central claims survive independent re-derivation with fresh code, fresh RNG seeds, and a
full fresh run of every script. **Diversification works and is honestly measured, including its
correlation cost; the adaptive filter genuinely does not work; the governing caveat (this book sells
at a price nobody would pay) is stated up front and repeated everywhere it matters.** Three factual
overclaims were found in the prose — none affects a number in the committed JSON, all are prose-only
corrections — and are fixed directly in the `.md`. One real but immaterial code defect was found in
the look-ahead audit itself and is recorded here rather than silently patched, matching this thread's
own established convention (round 4 §7 C6 did the same for an analogous case).

## 1. Reproducibility — full fresh reruns, bit-identical

Every script in the round was rerun from scratch on this machine (numpy 2.5.2, scipy 1.17.1, Python
3.12.8, no network access) and diffed against the committed output with `git diff --stat`:

| script | wall time (this machine) | result |
|---|---|---|
| `run_inst_portfolio.py futlock fees_funding` | 2.6 s | **bit-identical** |
| `run_inst_portfolio.py futlock fees_only` | ~2 s | **bit-identical** |
| `run_inst_portfolio.py futlock harshest` | ~2 s | **bit-identical** |
| `run_inst_filter.py futlock fees_funding` | 4.4 s | **bit-identical** |
| `run_inst_signals.py 96 7` | 9m27s | **bit-identical** (only the printed wall-clock second count differed; reverted) |

No random-seed drift, no platform drift. This round's own harness-equivalence checks (§1.1 reproducing
round 4's headline table to the last printed digit; §1.3 reproducing round 4's 69-date contact-set
figures to two decimals on a 4× larger sample) were re-verified as part of this rerun rather than
taken on faith.

## 2. Look-ahead audit of the proposed signal (task item 1)

**The round's own headline finding is correct and well-demonstrated.** S1's corrupted-future test
(path-varying corruption of index levels after each date's observation instant) shows `sup`, `inf`
and the neutral-coupling slack distribution bit-identical (`0.00e+00`) while the proposed signal
(realised frictionless slack) moves by up to 1,879 bp — against its own 5th percentile of 3.1 bp. **It
is an oracle, not a signal**, exactly as claimed.

**A real, non-material defect in the "honest ex-ante replacement" signals.** `run_inst_signals.py`'s
`solve()` builds the forward via `carry = float(cdd[i])`, where `cdd[i]` is *day t's own* funding
print (`p19h_forward.daily_carry`). This is **exactly round 2's original one-day look-ahead (D2)**
that round 4 §1.4 already diagnosed and fixed elsewhere in this thread (`est_last`, `trail30`,
`futlock`) — round 4 measured this same construction as moving `sup` by 59 bp of notional on a
day-resolved corruption test. `run_inst_signals.py` imports `daily_carry` from `p19h_forward.py` but
never imports `make_estimator`/`est_last`, so the peek is silently reintroduced in the new code.

**And the S1 test cannot catch this class of defect.** `corrupt()` perturbs only the index-level field
(`lvl`) after the observation instant; `daily_carry` depends only on the funding/interest fields
(`isum`, `nh`), which `corrupt()` never touches. So `cd2 == cd` identically under S1's corruption, and
`sup`/`E_nu[slack]` coming back bit-identical is not evidence they are free of *this specific* peek —
it only proves they don't depend on future price levels, which was never in question for these
particular quantities.

**Materiality check, not just an assertion.** I patched a copy of `solve()` to use `cd[i-1]` (round
4's `est_last` — the minimal, already-vetted fix) and reran the full 275-date S2 loop
(`_audit_patch_signals.py`, run in-place in the module directory, output written to the scratchpad,
not committed). Findings:

* On individual dates the effect is not negligible — `sup` on 2021-03-24 moves 0.20267 → 0.17515
  (−13.6% relative), consistent with round 4's own finding that this construction is a real source of
  noise in high-funding regimes, not just a directional bias.
* But the actual filter signal, `xa_nu_mean` (`E_ν[slack]`, the *difference* H − f under the neutral
  measure), is far more robust: mean absolute change **0.42% relative to its own ~175 bp scale**
  (max single-date change 30.7 bp), because the carry shift moves the hedge value and the payoff
  together in the same normalised coordinates and largely cancels in the difference.
* Rerunning the full threshold sweep on the fixed signal: Spearman `ρ` moves **0.2446 → 0.2437**; the
  skip-0–70% loss-rate sweep changes only at the most extreme threshold (skip 70%: 15.7% → 16.9%,
  n = 83, within sampling noise); the worst trial and every other threshold row are unchanged.

**Conclusion on this item: the defect is real and the audit that was supposed to catch it has a blind
spot, but it changes nothing in the round's reported conclusions.** Following this thread's own
precedent for handling a diagnosed-but-immaterial defect (round 4 §7 C6: record it, don't retroactively
re-derive already-published numbers), I did not alter the committed pipeline — regenerating it would
also silently desynchronise the `.md`'s many embedded example rows (S1/S2 log excerpts quoted verbatim
in the prose) from the regenerated JSON, trading one small defect for a larger and less honest one.
Recommendation for any future round: use `p19h_forward.make_estimator("last")` in `solve()`, and
extend `corrupt()` to also perturb `isum`/`nh` so S1 has teeth for this class of bug.

## 3. Threshold sweep rebuilt independently (task item 2)

Rebuilt with fresh code (not reusing `p19i_core`'s helpers for the correlation/statistics layer),
fresh RNG seeds (31337, 999999 — different from the round's own 20260824), reading only the raw
committed JSON:

* Spearman `ρ` for `xa_width`, `xa_negdvol`, `xp_slack` and the random-filter bands at skip 30%/50%
  reproduced to the reported precision (e.g. `xp_slack` random band `[16.1%, 22.4%]` at skip 30% —
  exact match).
* F4 walk-forward and F5 split-sample spot-checks (OOS n = 5 for `xa_nu_mean` q=50, n = 1 for
  `xa_width` q=50; F4 worst_bp = −95.87 for all 22 signal×q rows including the oracle) all confirmed.
* **Unfavourable thresholds are reported honestly, not cherry-picked**: `xa_negdvol` at skip 30%
  in-sample shows 20.8% loss — *worse* than the 19.3% baseline — and this is printed plainly in F2,
  not omitted.
* All ten ex-ante filter × threshold monthly rows (F6) independently confirmed worse than the 3.1%
  baseline, range 4.1–11.9%, exactly as claimed; the `xa_negdvol` quarterly exception row (0/15,
  986.6 bp mean, Sharpe 3.88 on 4 buckets) reproduced exactly.

**But one specific universal claim did not survive the check**, in both the verdict block and §2.1:
*"the worst bp column reads −95.9 for every ex-ante signal at every one of the eight thresholds."*
Scanning all 9×8 EX ANTE rows in the committed `inst_filter_futlock_fees_funding.json` shows two
signals — `xa_negdvol` and `xa_negfee` — **do** exclude the −95.9 bp trial from a 20% skip on
(it sits on a high-DVOL/high-fee date, which is exactly what those two signals skip), replacing it
with a new worst of **−86.8 bp**. The substantive point survives (the new tail is 90% the size of the
old one — filtering barely helps even where it "helps"), but the literal universal claim was false.
**Fixed directly in the `.md`**, both occurrences, with the corrected numbers.

## 4. Portfolio diversification rebuilt independently (task item 3)

Rebuilt the entire statistical layer from scratch — brute-force rolling sums (not the cumsum-diff
trick), a from-first-principles Pearson lag correlation (not `p19i_core.autocorr`), and a fresh
iid-reshuffle loop with an independent seed — reading only the raw committed JSON:

| quantity | independent recomputation | note's reported value |
|---|---|---|
| lag-1 `ρ` | **+0.4252** | +0.424 |
| `VIF` at k=8 / k=13 | **1.909 / 1.926** | 1.91 / 1.93 |
| Σρ, overlapping lags 1–8 | **+0.626** | +0.621 |
| Sharpe, 30 non-overlapping 63-day blocks | **3.9321** | 3.92/3.93 |
| P(loss), k=4 / k=13 (fresh seed) | 2.57% / 0.00% | 2.6% / 0.0% |
| cross-asset `corr(ETH, BTC)` | **+0.4087** | +0.409 |
| joint sd, independent vs realised | 179.24 bp vs **211.22 bp** (×1.178) | ×1.18 |
| joint book, k=6 (84 d) | **0/133, worst +4.0 bp** | 0/133, positive worst |

**Critically, the "honest correlation accounting" requirement is directly verified, not just
plausible**: I recomputed the joint book's standard deviation from the covariance formula using the
*independently measured* `ρ = +0.4087` and it reproduces the realised joint sd (211.22 bp) exactly —
confirming the note's diversification-benefit numbers are genuinely derived from the measured
correlation structure, not from an assumed-independence shortcut that happens to be relabelled.

**No double-counting or bookkeeping error found.** Cumulative P&L (+42,851.8 bp) equals the sum over
disjoint monthly calendar buckets exactly; the count of trials assigned across buckets sums to 275
with none dropped or duplicated; the joint BTC+ETH book correctly uses half-notional per leg
(`0.5*(xe+xb)`), not a naive full-size sum that would double the book.

**One overclaim found and fixed.** §3.1 asserts *"8 or 9 positions are simultaneously in flight on
every date of the sample (min 8, median 9, max 9)"*. Independently recomputing the same concurrency
count the script itself uses gives **min 1**, not 8 — and the round's own committed log
(`inst_portfolio_futlock_fees_funding_log.txt`) already says so verbatim
(`"positions simultaneously in flight: min 1, median 9, max 9"`). This is a genuine ramp-up artefact
(the first ~9 weeks of the 5.3-year sample have fewer than a full book's worth of earlier trials still
open), not a computation error — but the prose claim of a steady min=8 "on every date" contradicts its
own source data. **Fixed directly in the `.md`.**

## 5. Overclaiming / underclaiming check (task item 4)

Beyond the two items above, one more internal contradiction was found and fixed: §7 A5 claims the
per-trial P&L is *"declining monotonically"* and then prints 2023 `+148` → 2024 `+156` — an increase,
not a decline. Corrected to "declining overall... down in four of the five year-over-year steps, with
one interior uptick." The headline 3.6× first-year-to-last-year decline (282.1/78.1) is itself
correct and unaffected.

No sign of the opposite failure mode (underclaiming to look more skeptical than warranted): the note's
negative findings (filter doesn't work; correlation cost is real, ~2×; the whole P&L series sells at a
price with no counterparty; 0/263 quarters is 10.9 effective quarters, not evidence of a true zero) are
stated as prominently and as many times as the positive ones, and I found no case where a genuinely
strong result was hedged away or a weak one dressed up. The governing caveat (§6 A1 — this book sells
at `sup`, which round 2 measured at 33× the quoted vanilla bid–ask) is repeated in the verdict block,
the section intro, the combined table, and the final "should the bot be built" section — it is not
buried.

## 6. Housekeeping

`grep -rniE "TODO|FIXME|PLACEHOLDER|NotImplemented|XXX"` across `p19i_core.py`, all five
`run_inst_*.py` drivers, and the note itself: **zero matches**. Credential-pattern grep
(`api[_-]?key|secret|password|token|bearer|authorization:`): **zero matches**. A stray diagnostic
script (`_audit_patch_signals.py`, used only for the materiality check in §2 above) was created outside
git tracking and deleted before commit; it never touched a committed file.

## What I could not do

I did not re-verify rounds 1–4's own machinery (the LP, the SVI fits, the cost model) — that is out of
this round's scope and was 2×-audited on its own branches already. I did not extend the look-ahead
audit's `corrupt()` function to cover the funding channel myself (recommended above, not applied, to
avoid touching the committed pipeline for a confirmed-immaterial issue). Auditor #2's independent pass
is the intended check on this report's own conclusions.

---

**Commit**: fixes applied directly to `deribit_btc_institutional_synthesis.md` (three prose
corrections, each marked `[audit 1 correction]` inline); no code or JSON/log file was modified. Pushed
to `applications/problem19-institutional-synthesis`.
