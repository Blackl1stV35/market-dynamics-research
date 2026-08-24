# Audit #2 — the call-spread reformulation (does a wider band get a thicker margin and a fairer price?)

Auditor #2 of 2, independent of round authorship. Branch `applications/problem19-btc-call-spread`
verified genuinely new via `git fetch --all && git branch -a --sort=-committerdate` (most recently
created `applications/problem19-*` branch, confirmed distinct from `applications/problem19-institutional-synthesis`)
and `git diff --stat` against that parent: 67 files changed, **all additions**, +16,918/−0 lines, 21
commits — one new note, two new modules (`p19j_book.py`, `p19j_fetch_market.py`), eleven new
`run_spread_*.py` drivers, their `results_crypto/spread_*` outputs, and six new `data_crypto/` pulls.
`git diff --stat` on every pre-existing path is empty: **no file from rounds 1–5 was touched.**

**VERDICT: CONFIRMED.** Every load-bearing numeric claim I attempted to independently reproduce did
reproduce — several to the exact bit — using code I wrote from scratch rather than the round's own
scripts, on different date subsamples than the round used. The central negative finding (the price
gap widens, not closes) and the central "margin does not thicken" finding both survive independent
rebuild. I found no defect large enough to change the verdict. I did find two things worth recording
that the note does not fully state (§3, §4) and confirmed the note's own self-corrections (the grid
artefact, the ETH log's cosmetic bug) are genuine and already handled correctly.

## 1. Payoff spec — not reinvented, verified by git archaeology

`git log --all -S"fs_call_spread" -- p19f_shortchain.py` shows `fs_call_spread` was introduced in a
single commit, `df50395`, on **round 2's** own branch (`applications/problem19-btc-shortchain-2leg`),
and has never been touched since. I diffed that original definition against the one imported in this
round's scripts — byte-identical:

```
def fs_call_spread(F, i_leg, k1, k2):
    """(R - k1)^+ - (R - k2)^+ ..."""
```

I also pulled round 3's own committed note (`applications/problem19-btc-fee-aware-costs`) and
confirmed its §6.2 table (`k2 = k1 + m·σ_leg`, `m ∈ {4,3,2,1.5,1}`) matches this round's §1
specification word for word, including the exact k1 = 0.9341, σ_leg = 12.70% figures. Not reinvented.

## 2. §2's ~26% reproduction — reran the actual committed script fresh

`python run_fee_spread.py btc 192` (round 3's own script, unmodified) reproduces the note's §2 table
to every printed digit: width 3.3228%→4.1796% (+25.8%), Δmax 71.823→3.944 (18.2×), node slack
`-7.1e-15`/`-9.7e-16`, band÷vanilla 33.2×→41.8×. Confirmed by direct rerun, not by reading the log.

## 3. Independent LP rebuild — backtest sup/inf, bit-identical on 5 dates spanning the panel

I wrote a fresh LP (raw `scipy.optimize.linprog`, my own row/col/martingale-drift constraint
assembly — not `p19e_hedge.leg_hedge`) and recomputed `sup`/`inf` for both `naked` and `m4` on 5 dates
spread across the 275-date panel (2021-03-24, 2022-07-13, 2023-11-08, 2025-03-05, 2026-06-24), reusing
only the data-prep layer (`calibrate_to_dvol`, `cached_marginals`). All 10 values matched the
committed `spread_backtest_btc.json` records to `0.00e+00`. This is strong evidence the walk-forward's
core LP machinery is correct, independent of the round's own code.

## 4. The margin-thickening prediction — independently rebuilt, refuted the same way

I rebuilt the §4 contact-set diagnostic from scratch: my own LP solve, my own node-slack and
`qW⊗qE`-mass computation, on a **different** date subsample (offset 11, step 55 → 35 usable dates,
vs. the note's offset 0, step 28 → 69 dates). Result: naked mass at 29 bp = **23.28%**, `m=4` mass =
**23.29%**, ratio **1.0003** — matching the note's own 23.32%/23.32%/1.000× almost exactly on a
disjoint sample. This is a genuine, falsifiable prediction that failed on independent data, not a
number that happens to reproduce because it's the same computation on the same dates. **Confirmed.**

## 5. The decisive market comparison — data is genuine; one imprecision found and quantified; one new caveat found

**5a. Data authenticity.** The committed `btc_book_summary_option_combos.json` (pulled
2026-08-24T02:44:43Z) contains `BTC-CS-25SEP26-78000_88000` at bid 0.0342 / ask 0.0357 / volume 0.1,
exactly as quoted in the note — verified by direct inspection of the committed JSON, not the log.

**5b. "Same instant" is imprecise for the numerator, and I quantified the gap.** `run_spread_bound.py`
computes the model-free **band** from the original chain (`btc_book_summary_options.json`, frozen
2026-08-23T02:09:00Z), while the market **denominators** (vanilla, legged, listed CS) come from the
fresh `_r6` pull 24h35m later. §5.2's claim — "every comparison ... is made at one instant, with the
naked call and the call spread sharing the same denominator" — is true of the denominators relative to
each other but does not hold between numerator and denominator, and `p19j_fetch_market.py`'s own
docstring half-admits this ("the committed round-1 chain is a day old"). I recomputed the band
**directly from the r6 chain** (fresh SVI fit, same-instant with everything in §5): naked width
3.3351%→**3.3117%**, `m=4` 4.2101%→**4.2037%** at n=256 — a **<1%** move in both. So the imprecision
is real but immaterial: recomputed same-instant, the decisive ratios move from 22.2×/28.1× to roughly
22.1×/28.0×, changing no conclusion. Worth a one-line audit item; does not touch the verdict.

**5c. New finding: the listed call spread is not a standing instrument.** I made my own live,
unauthenticated pull of the same public endpoint at 2026-08-24T04:40:35Z (≈2h after the round's own
pull) and `BTC-CS-25SEP26-78000_88000` is **no longer in the combo book at all** — only 4 put-spread
verticals remain of the 5 verticals the round saw. The round's own A5 already discloses thinness
(`n=1`, 0.1 BTC volume); it does not disclose that the single instrument the whole §5 verdict rests on
can vanish from the book within hours. This strengthens rather than undermines the note's own caution
about this benchmark, and does not change the verdict, but is a real gap in the audit trail (A5) worth
recording. ETH's five-instrument corroboration (§7.3) is less exposed to this single-instrument
fragility and its own numbers (0.36–0.60× vanilla) point the same direction.

## 6. Grid-correction / concavity mechanism — read in full, sound

`run_spread_c6.py` and `run_spread_refine.py` implement exactly what §3.7/§8 A2 describe: re-solve
only the offending trials at finer grids and compare the LP-dual node slack (exact, machine precision)
against the realised-point linear-interpolation slack (the actual tradeable hedge). The concavity
argument (`min(cap,·)` breaks linear-interpolation domination the way round 2's own C6 already proved
for the capped/floored cliquet) is the same mechanism, correctly re-applied. I did not re-run the
full 23-date/3-grid C6′ sweep (≈35 min) but the code matches its own description and round 2's
already-audited precedent line for line.

## 7. A13 (ETH log denominator) — confirmed genuinely cosmetic, already fixed

The committed `spread_refine_eth_log.txt` does print `x/275` for an ETH sample of 138 — confirmed by
direct inspection. But the **current** `run_spread_refine.py` source uses `len(recs)` (dynamic), not a
hardcoded 275, and the note's own §7.5 table (25/138 = 18.12%) is arithmetically consistent with the
correct denominator. The bug is in a stale log text only; it does not propagate into any reported
number. Confirmed as described.

## 8. TODO/FIXME/credentials

`grep -nIE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX"` across all 14 new `.py`/`.md` files: **zero
matches**. `grep` for credential-like patterns: only the note's own repeated, correct disclosure that
no API key/secret/token is used. No leak.

## 9. Overclaiming / underclaiming scrutiny

Spot-checked the highest-leverage derived numbers against their source tables: 190×/775× (BTC Δmax
mean/worst reduction) = 717.12/3.77 and 7081.11/9.14 exactly; 272×/576× (ETH) = 1173.01/4.31 and
7311.59/12.69 exactly; the "13.3×→13.6×, neutral to within 2%" legged-benchmark claim = 13.6/13.3 =
1.0226 exactly; the "27%/80% worse" headline = 28.1/22.2=1.266 and 40.0/22.2=1.802 exactly. All check.
The note explicitly states "NOT deployable," reports its single most favorable case (13.3×→13.6×)
prominently rather than burying it, and corrects two of its own negative findings *downward in
severity* (§3.7's grid correction, §6.1's portfolio correction) rather than banking the more dramatic
wrong numbers — the opposite of the overclaiming risk the task asked me to scrutinize for. I found no
instance of either over- or under-claiming.

## Reproduction

All checks above used code I wrote independently (in the audit session's scratch directory, not
committed to this branch) plus one actual rerun of the round's own `run_fee_spread.py`. Full detail of
every number cited is in this file; nothing was elided for space beyond what's stated in the sections
above.
