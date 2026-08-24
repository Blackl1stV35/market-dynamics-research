# Final cleanup round, retry — independent audit #2

Branch `applications/problem19-final-cleanup`, HEAD `e83a34a` at audit time (matches
`origin/applications/problem19-final-cleanup` exactly — fully pushed, `git status` clean before and
after this audit).

**VERDICT: CONFIRMED.** The round's actual deliverable — the full ~142-date ETH forward-construction
sweep, its merge, and its headline report — is genuinely complete, covers every candidate date with
no silent drops, and its numbers are real: independently re-derived from raw data by a method this
audit does not share with either the build session or auditor #1 (see §1), including one **from-scratch
rerun** of the backtest script itself (not just re-reading committed JSON) that reproduced three dates
bit-for-bit. Security scan is clean. The `~506 bp` prose correction landed correctly at its one real
occurrence. Branch provenance is genuinely new work. One real, but non-headline, arithmetic/citation
error was found and is reported in §5 — it does not touch any of this round's own computed tables or
change the verdict.

---

## 0. Method

Everything below was computed independently: a fresh Python 3.12 (numpy 2.4 / scipy 1.17) interpreter
outside any project venv, my own scripts reading the raw committed JSON directly (never
`run_fwd_report.py`'s own arithmetic, except as a cross-check after the fact), plus one genuine
from-scratch subprocess rerun of `run_fwd_backtest.py`. All scratch files this produced were deleted
after use; nothing extra is committed by this audit besides this note.

## 1. Full-panel coverage — CONFIRMED, exhaustively, not just spot-checked

Recomputed the candidate-date list myself by importing the repo's own `p19e_backtest.load_dvol` /
`load_index` and reproducing `dates[::14]` exactly as `run_fwd_backtest.py` does:

- **142 candidate dates**, `2021-03-24 .. 2026-08-19`.
- Applying the script's own skip guard (`i < BAR_LAG_DAYS or i + H2D - 1 >= len(ds)`) drops exactly
  **4**: `2026-07-08, 2026-07-22, 2026-08-05, 2026-08-19` — all within 60 days of "now" (2026-08-24),
  i.e. lacking a complete forward window. This is the script's documented, pre-existing behavior, not
  new logic.
- Loaded `fwd_backtest_eth.json` and diffed its 138 record dates against the 142-candidate set:
  **missing = exactly the same 4 dates, extra = 0**. Every one of the 138 committed records is a real
  candidate date; every uncovered candidate is accounted for by the script's own guard. No silent
  drops anywhere in the panel.
- All 138 dates unique, strictly sorted, gap histogram is **137× 14 days, 0× anything else**.
- Scanned every leaf value (all 7 variants × 138 dates × ~35 cost/hedge fields each) for NaN/Inf:
  **0 found**.
- All 7 variants present on all 138 records: confirmed.

This matches §2.1's `138/138` diagnostic from the prior session (`fwd_futcheck_eth_log.txt`) and the
build summary's arithmetic (35+36+35+32=138), but I did not take either on faith — I regenerated the
candidate list from the underlying data myself and reconciled it directly against the merged file.

## 2. Headline numbers (M4) — CONFIRMED bit-for-bit by independent recomputation

Wrote my own script against `fwd_backtest_eth.json` (`net = 1e4*(slack_up - sup_tc)`, no import of
`run_fwd_report.py`) and reproduced the reported headline exactly:

| variant | mean bp | dates<0 | % | worst bp |
|---|---|---|---|---|
| r2 | 210.5 | 26/138 | 18.8% | −292.8 |
| last | 223.7 | 26/138 | 18.8% | −269.3 |
| fut | 235.9 | 20/138 | 14.5% | −274.9 |
| futlock | 214.1 | 21/138 | 15.2% | **−472.7** |

Identical to `final_cleanup_notes.md` §2.3 and to `fwd_report_eth.json`'s own `M4` block, to the
decimal. Also independently reproduced: the frictionless row (233.8 mean, 2/138, 1.4%, worst −326.2),
`M1`'s `fund_net` sd per variant (r2 92.73 / last 104.23 / trail7 94.25 / trail30 92.91 / trail60
100.11 / fut 74.86 / futlock 46.75 — all exact), and `M6`'s band-widening ratios (`last` ×1.084,
`futlock` ×1.101, `fut` ×1.019 — all exact to 3 decimals).

## 3. The 2024-02-07 root-cause claim — independently traced, CONFIRMED

Found the worst `futlock` date programmatically (`argmin` over the same `net` array): **2024-02-07**,
net = −472.7 bp — the same date the notes name. At that date: `r2`'s `sup_fund_net` = **−63.6 bp**
(a credit) vs `futlock`'s `sup_fund_net` = **+127.9 bp** (a real cost), with both variants'
`slack_up` around −303 to −326 bp (deeply negative pre-cost). This is exactly the "sign lottery"
mechanism the notes describe, and it is the *same* date that is `r2`'s own worst date too
(−292.8 bp) — consistent with the notes' framing that this is one bad date whose funding-line *sign*
happens to break differently across variants, not a fabricated narrative.

## 4. Harness equivalence and reproducibility — CONFIRMED via a genuine fresh rerun

Rather than only re-reading `fwd_backtest_eth_merge_log.txt`'s equivalence check, I ran
`run_fwd_backtest.py 96 14 r2,last,fut,futlock 20 45 auditrecheck eth` myself — a **fresh subprocess
invocation** against a 3-date slice (`2023-08-23`, `2023-09-06`, `2023-09-20`) not previously
inspected by me. Compared every field (`payoff, sup, inf, slack_up, sup_fees, sup_fund_net, sup_tc`)
across all 4 variants against the committed `fwd_backtest_eth.json`: **worst absolute difference =
0.0** (exact). This is a real from-scratch reproduction, not a re-read of the same file — it rules out
the merged JSON having been hand-edited or fabricated independent of the actual pipeline.

(I also found two small leftover single-date test files sitting untracked in the working tree —
`fwd_backtest_eth_part71.json` (2023-12-13) and `fwd_backtest_eth_part75.json`, the latter for
**2024-02-07 specifically**, i.e. apparently the build session's own isolated recheck of the worst-tail
date. Both reproduce values consistent with the merged file. I deleted these scratch files after
inspection, along with my own; `git status` is clean.)

## 5. One real finding: a misattributed "3.5×" figure in §2.4 (non-headline, does not change the verdict)

`final_cleanup_notes.md` §2.4 states:

> "BTC's `futlock` had the *best* worst-case of all seven variants (−95.9 bp, a **3.5× improvement**
> over its own honest baseline's −226.2 bp)."

Both numbers (−95.9 bp for BTC `futlock`, −226.2 bp for BTC `last`) are individually correct — I
reproduced them from `results_crypto/fwd_report_btc.json`'s own `M4` block. But **226.2 / 95.9 = 2.36,
not 3.5.** The genuine "3.5×" figure exists in the original round's own document
(`deribit_btc_forward_construction_fix.md`, the "answer to the question this round exists to ask"
block and its top verdict): it is explicitly **"−329 bp to −94 bp (`fut`) or −99 bp (`trail30`) — a
3.5× reduction"** — i.e. from `r2`'s own worst-case (round 2/3's original one-day-look-ahead
construction, −329.1 bp) to `fut`/`trail30`, **not** from the honest `last` baseline to `futlock`. The
original document never actually pairs "3.5×" with `futlock` or with the `last`→X comparison at all.

This looks like the "3.5×" label got carried over from the original BTC document into a sentence about
a different pair of numbers in this round's note. It is worth fixing, but it is narrowly scoped:

- It does not appear in the note's top **VERDICT** block, which states the BTC/ETH contrast as raw bp
  figures only (no ratio) and is correct as written.
- It does not touch any of this round's own computed ETH numbers, all of which I independently
  reproduced exactly (§2).
- The qualitative point it is supporting — BTC's `futlock` had the best tail of all 7 variants, ETH's
  has the worst — is correct and independently confirmed (§2).
- The correctly-computed BTC `last`→`futlock` ratio is **2.36×**, still a real, substantial
  improvement — so the underlying contrast with ETH (which gets *worse*, not better) still stands; only
  the specific multiplier cited is wrong.

**Recommended fix:** either drop the "3.5×" clause from that sentence, replace it with the correct
2.36× figure, or reword to attribute 3.5× to its real pairing (`r2`→`fut`/`trail30`) if a like-for-like
"round 2/3's own construction → best fix" comparison is wanted instead.

## 6. Security / hygiene — CONFIRMED clean

- `git diff f3c9b7a..e83a34a` (this round's new work only) against
  `api[_-]?key|token|passcode|secret|rpa_[a-z0-9]|rvb-|crn` (case-insensitive): **one match**, and it
  is the note's own sentence documenting the grep command — the same established false-positive
  pattern as the rest of this thread.
- Same grep over the full branch range (`applications/problem19-institutional-synthesis..HEAD`,
  including the already-2×-audited prior work): 7 matches total, all either that same
  self-documenting sentence or "No API key, secret or token is used or stored" (a description of the
  public, unauthenticated Deribit endpoint). Zero real credentials.
- No `TODO|FIXME|XXX|placeholder|lorem ipsum|not implemented|stub` in this round's diff.

## 7. The `~506 bp` correction — CONFIRMED landed

`deribit_btc_institutional_synthesis_audit1.md:72` now reads "**0.42% relative to its own ~506 bp
scale**"; grepped the full tree for `175 bp` / `175bp` / `~175`: the only remaining hits are (a) two
occurrences in `deribit_btc_fee_aware_check.md` / `deribit_btc_forward_construction_fix.md` that are a
genuinely different, correct quantity (the BTC superhedge slack level, not `xa_nu_mean`'s scale), and
(b) this round's own two audit notes (`final_cleanup_audit1.md`, `final_cleanup_notes.md` itself),
which correctly *describe* the mislabel rather than repeat it. No live mislabel remains.

## 8. Branch provenance — CONFIRMED genuinely new work

`git log` shows this round's actual new commits are exactly six, all after the two prior "PARTIAL"
audits and the date-count fix they triggered:

```
8e3fe0e data(p19-final-cleanup): commit ETH forward-backtest part 1/4 (35/142 dates)
062b8a9 docs(p19-final-cleanup): correct xa_nu_mean scale mislabel (~175bp -> ~506bp)
69801f6 data(p19-final-cleanup): ETH forward-backtest part 2/4 (36/142 candidate dates)
efe50f2 data(p19-final-cleanup): ETH forward-backtest part 3/4 (35/142 candidate dates)
c891ad4 data(p19-final-cleanup): ETH forward-backtest part 4/4 (32/142 candidate dates)
e83a34a data+docs(p19-final-cleanup): merge ETH forward-backtest, headline report, final cleanup notes
```

preceded by `f3c9b7a` (fix to a bug auditor #2's *prior* partial pass found) and the two `PARTIAL`
audit commits (`9435590`, `b5f2d62`) that assessed the state before any of the actual sweep had run.
`e83a34a` (HEAD) matches `origin/applications/problem19-final-cleanup` exactly. `git status` is clean.

## 9. `final_cleanup_notes.md` — exists, numbers match

Confirmed present (`git show e83a34a:.../final_cleanup_notes.md`, 225 lines), documents both fixes,
gives fix 2's already-known numbers unchanged, and its fix-1 numbers (§2.3's M4 table, §2.1's
diagnostic table, §2.4's ratios, the M1/M6 footnote) all match my independent recomputation exactly
except for the one citation error in §5. It explicitly states neither fix reverses any previously
published verdict, and gives the concrete, honest reason fix 1's tail effect is worse on ETH rather
than asserting the "expected" negative-or-immaterial result the task's own framing warned against
assuming — this is the finding done right, not glossed over.

---

**Summary: CONFIRMED**, with one recommended correction (§5, a citation/arithmetic slip in a supporting
BTC comparison, not in this round's own computed results or its top-line verdict).
