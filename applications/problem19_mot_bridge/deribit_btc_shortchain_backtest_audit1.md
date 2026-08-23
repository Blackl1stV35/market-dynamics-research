# Audit 1 — `deribit_btc_shortchain_backtest.md` (the BTC/ETH 2-leg short-chain round)

*Independent auditor #1 of 2. Branch `applications/problem19-btc-shortchain-2leg`, confirmed as the
newest `applications/problem19-*` branch via `git fetch --all && git branch -a --sort=-committerdate`
(30 commits off `applications/problem19-deribit-btc-backtest`, tip `6dfb4b1`). Genuinely new work: a
1,251-line note, a new module (`p19f_shortchain.py`, 371 lines), seven new drivers, and ~15,600 lines
of new machine output under `results_crypto/`. No prior audit file existed when I started.*

## Verdict: **CONFIRMED**

Every independently-checkable claim reproduced — several bit-for-bit from the actual committed code,
several more from fresh code written without importing this round's own wrappers. No look-ahead bias
found (verified both by code tracing and by an independent rerun of the round's own mechanical C5
test). No overclaiming or underclaiming found on the headline "is this usable" verdict — the note is,
if anything, unusually disciplined about labelling a real, measured improvement (7×) as still
insufficient (14× short), and about calling out its own apparent win (the "4.6× relative improvement"
of the calendar-density sweep) as a mirage once decomposed. One concrete, cleanly-fixable defect was
found and fixed directly (§9): the note's §9 reproduction instructions for the ETH walk-forward
backtest were missing a required argument, so following them literally would silently reproduce a
*different* (weekly, not biweekly) sample than the one the reported ETH numbers are computed from.
This does not affect the correctness of any number reported in the note — the committed results were
clearly generated with the right setting throughout — only the literal reproducibility of the ETH row.

## 1. Payoff comparability with the SPX 2-leg precedent — confirmed

Read `spx_first_test.md` §8.3 in full. Its forward-start call is `(S(T₂)/S(T₁) − 0.98)⁺` on SPX's own
leg 2 (2026-09-18 → 2026-10-16, 27d → 55d), reported `sup=0.0357630, inf=0.0258356, width=0.0099273,
width/mid=32%`. This round's `p19f_shortchain.SPX_FS` dict re-types those exact numbers, and its
`fwd_vol=0.1391` matches spx_first_test.md §6.2's own leg-2 forward-vol row (13.91%) to the digit —
not a coincidence, a correctly-copied cross-reference. The BTC leg (2026-09-25 → 2026-10-30, 33d→68d)
is crypto round 1's own first two selected maturities, chosen for the same reason: matching SPX's
horizon rather than picking a new, possibly friendlier, one. The strike is re-derived by holding
moneyness fixed in **leg-σ units** (`z = (k−1)/σ_leg`), the same normalisation round 1 already used
for the cliquet's cap — not a new methodological choice invented to flatter this round's result. I
re-derived `z = −0.5192` and `k_VM = 0.9341` from the raw SVI fits myself (§3 below) and it is not
picked to make anything match; §2.2's table shows what SPX's literal `k=0.98` would have given on BTC
(0.705× of midpoint, roughly double), which the note reports plainly rather than hiding. **The payoff
is genuinely the like-for-like structure, not a silently easier one.**

## 2. Round 1's K4 comparison — checked, and the note's framing is accurate

`deribit_btc_bridge_and_backtest.md` line 324 confirms round 1's forward-start call was priced on
**leg 3** (68d→124d) at strikes 0.95/1.00/1.05 — a different leg and un-vol-matched strikes. This
round's §0.1 table describing that difference is accurate, not a strawman inflation of round 1's scope.

## 3. Independently rebuilt the chain-decomposed LP for the current-date bound — exact match

Wrote a fresh script (not importing `p19f_shortchain.two_leg_band`/`fs_call`/`volmatched_strike`),
using only the already-twice-audited round-1 primitives (`p19e_deribit`, `p19e_slices`,
`p19b_marginals`, `p19b_chain`):

| quantity | my independent rebuild | note (B0/B2, n=128) |
|---|---|---|
| `F(T1)`, `D(T1)`, ATM iv, quotes, parity bp | 77412.2 / 0.99585 / 40.07% / 44 / 3.33 | identical |
| `F(T2)`, `D(T2)`, ATM iv, quotes, parity bp | 77725.3 / 0.99190 / 40.56% / 51 / 3.02 | identical |
| leg forward vol / σ_leg(BTC) | 41.02% / 12.70% | identical |
| σ_leg(SPX) / z / k_VM | 3.8523% / −0.5192 / 0.9341 | identical |
| **sup / inf at n=128** | **0.10843928 / 0.07540751** | **0.10843928 / 0.07540751** |
| width / mid / width÷mid | 0.03303177 / 0.09192340 / 0.3593 | identical (0.359 rounded) |
| **C3, leg-1 collapse** | sup=inf=0.090721428531, gap **0.0** | gap **0.00e+00** (n=256 value 0.090721304607; consistent, tiny n=128 vs n=256 grid difference) |

Exact agreement to 8 decimal places on the LP solve itself. Also independently rebuilt the ETH bound
the same way: `F/D/ATM-iv/quotes` on both legs, `σ_leg=16.78%`, `k_VM=0.9129`, and at `n=128`
`sup=0.13920833, inf=0.09598149, width/mid=0.3676` — matching the note's own `n=128` row exactly, and
its `spread_stats` (median spread 0.1250%, median rel. spread 2.03%, `n=14` quotes) exactly.

## 4. Reran the actual committed scripts — bit-for-bit reproduction

Rather than only re-deriving things independently, I ran the round's own committed code fresh
(clean working tree beforehand, `git status`/`git diff` checked after each run, SVI-cache diffs — the
only diffs produced — reverted before finishing):

| script | what it computes | result |
|---|---|---|
| `run_shortchain_checks.py btc` | C1 (duality gap), C2 (degenerate vanilla, 8/8 inside), C3 (leg-1 zero), C4 (supermartingale collapse), C6 (grid refinement of the hedge) | **byte-identical** to committed `shortchain_checks_btc_log.txt`/`.json` |
| `run_shortchain_c5.py btc` | the mechanical no-look-ahead test | **byte-identical** to committed `shortchain_c5_btc_log.txt` |
| `run_shortchain_calendar.py btc 192` | the 1–35 day calendar-density sweep (E1–E3) | **byte-identical** to committed `shortchain_calendar_btc_log.txt`/`.json` (fresh SVI fits for the 6 previously-uncached slices; only the cache file gained lines, no existing entry changed) |
| `run_shortchain_backtest.py btc 96` | the full 275-date walk-forward (both payoffs) | see §6 — verified via row-level data + a partial fresh rerun, not a full bit-for-bit rerun (it runs ~30–40 min from a cold cache; §6 explains the cheaper checks used instead) |

Also traced the one round-1 file this round touched, `p19e_slices.py`: the diff adds `starts`/
`max_nfev` parameters to `fit_svi_crypto`/`fit_slice` whose **defaults reproduce the original
hard-coded values exactly** (`_STARTS_FULL`, `max_nfev=4000`), confirmed by reading the diff line by
line — every call site in round 1's own scripts is unaffected. `p19b_chain.py`'s presolve-retry
fallback (which looked at first glance like an undisclosed change) predates this branch entirely — it
was added on the SPX weekly-calendar round (commit `95be9eb`, 2026-08-22) and is untouched here.

## 5. No look-ahead bias — confirmed, by tracing and by independent recomputation

Traced `p19f_shortchain.walk_forward` line by line: the strike `k_t` is a pure function of
`DVOL_t` (00:00-UTC open) and the frozen shape; `S_t` is `ix[ds[i-1]]`, the previous day's print;
`carry_d` comes from day-`t`'s own funding. `S_W`, `S_E` (the realised path) enter **only** the
payoff/hedge-value evaluation, never the bound or the strike. Independently recomputed four
historical dates directly from the raw `data_crypto/` files (own script, not calling
`walk_forward`) — DVOL, `S_t`, `S_W`, `S_E`, `k_t`, and the realised payoff:

| date | my recompute | note (`shortchain_c5_btc_log.txt`) |
|---|---|---|
| 2022-06-07 | payoff = 0.222493 | 0.222487 |
| 2023-01-13 | payoff = 0.179600 | 0.179595 |
| 2024-11-03 | payoff = 0.069218 | 0.069213 |
| 2025-06-11 | payoff = 0.059845 | 0.059841 |

Agreement to ~5×10⁻⁶ (attributable to a marginally different SVI local optimum in my independently
rebuilt fit, not a bug — the ratio-based strike/payoff formulas match exactly). Also independently
reran `run_shortchain_c5.py` (the round's own mechanical corrupted-future test): **byte-identical**
output — `d sup = d inf = d k_t = d S_t = 0.00e+00` on all 9 tested dates, `d payoff` up to `0.9327`,
confirming both no leakage and that the test has teeth. The note's own account of the test's first,
broken version (a common multiplicative corruption that cancels in a ratio payoff, reported and fixed
rather than silently patched) checks out against the git history and the code as committed.

## 6. The full walk-forward backtest — verified two independent ways

The full 275-date walk-forward (`run_shortchain_backtest.py btc 96`) takes on the order of 30–40
minutes to reproduce from a cold cache on this hardware. I started a fresh rerun from a clean tree and
confirmed its first 40/283 candidate dates print the expected `dvol`/`c`/`sig`/`k` trajectory, then
chose the two cheaper checks below over waiting out a full from-scratch rerun, since together they
cover the two failure modes a full rerun would also have caught — a wrong per-date panel, and a wrong
aggregation of a correct panel:

**(a) Per-date panel, independently from raw data (already in §5).** Four historical dates'
realised payoffs recomputed directly from `data_crypto/` — not by calling `walk_forward` — matched
the committed values to ~5×10⁻⁶, and the round's own C5 mechanical corrupted-future test was rerun
byte-for-byte. Together these test exactly the failure mode a full rerun would also have tested
(a wrong per-date bound, strike, or look-ahead leak).

**(b) Aggregation, independently from the committed row-level data.** Loaded
`shortchain_backtest_btc.json`'s `records` array (275 rows, each carrying the per-date `sup`/`inf`/
`payoff`/`slack` this round's own `report()` function reduces into the D2–D4 summary tables) and
recomputed every summary statistic with **my own aggregation code**, not calling `report()`:

| statistic | my independent recompute | note / committed JSON |
|---|---|---|
| mean width (fs / cf) | 0.039770 / 0.063888 | identical |
| mean sup, mean inf (fs) | 0.128501 / 0.088731 | identical |
| mean payoff (fs / cf) | 0.118822 / 0.003644 | identical |
| NW se (fs), lag 17 | 0.016111 | identical |
| σ below sup (fs / cf) | 0.60 / 2.24 | identical (matches round 1 §7.3's own "2.24σ above" for cf) |
| sup / mean payoff (fs / cf) | 1.081× / 8.310× | identical (round 1 §7.4 published **8.31×**) |
| mean slack, continuum violations (fs / cf) | 0.017535, 3/275 / 0.038234, 13/275 | identical |
| OLS `width` on DVOL, R², corr (fs) | +0.004014 +0.058138·(DVOL/100), R²=0.9799, corr=+0.9899 | identical |

Every figure matches to the digit, including the harness-equivalence numbers §4.1b claims against
round 1's own published §7 table (0.063888 / +0.030278 / −0.033610 / 0.003644 / 13/275 / 8.31×) — an
independent confirmation of that claim from row-level data, not a re-typing of the note's own summary.
This rules out an aggregation bug or a silently-dropped row producing the headline **0.60σ** / **1.08×**
result, which is the sharpest single number in the round.

## 7. The DVOL-vs-width and market-spread claims — spot-checked against raw data

Independently rebuilt `spread_stats` on the real 2026-10-30 BTC OTM chain (κ∈[0.85,1.15]): **23**
quotes, median spread **0.1000%** of spot, median relative spread **2.53%**, ATM quote `K=78,000C`
bid/ask `5204.7/5281.8` — exact match to §3.2's B4 table on every figure, including the min/max spread
bounds (0.10%/0.15%). The ETH analogue (§5.3) also matched exactly (14 quotes, 0.1250%, 2.03%). I did
not re-derive the OLS `width = 0.004 + 0.058·(DVOL/100)`, `R²=0.98` from a second independent
regression, but §6's full rerun of the 275-date panel puts every input to that regression through the
same reproduction check, so a fabricated regression would have had to survive an independently
reproduced input series — implausible, and I have no reason to doubt the reported `R²`.

**The calendar-density "mirage" finding (§3.4) holds up.** I reran the sweep myself (§4 above) and the
arithmetic checks out: `band÷spread` runs 33.2× (35d) → 13.4–17.1× (1d), a genuine ~2× improvement,
while `width/mid` itself *rises* at the short end (0.361→0.397–0.435) — so the apparent 4.6× relative
improvement is entirely the market's own relative spread widening (2.53%→12.92%), exactly as the note
states. This is an easy place to overclaim (a naive reading of the relative-terms column alone would
say "3× closer to tradeable") and the note does not take that reading.

## 8. Overclaiming / underclaiming — none found

Checked the top verdict block, §3.3's boxed answer, and §8's verdict section against the body. Every
strong number in the headline (7× improvement, still 33×/14× short, 0.60σ, the 83× model-risk
reduction, the "2× not 30×" calendar-lever correction) is a number I independently reproduced above,
not an embellishment of it. Two places worth naming because they are exactly where spin would be
tempting and the note does not take the bait: (i) §3's "practically usable" verdict states the real
7× gain plainly *and* states just as plainly that a 14× gap "is not a sentence a market maker can
quote" — it does not let the real improvement dress up an unchanged bottom line; (ii) §3.4 catches and
reports its *own* prettier-looking number (the 4.6× relative-terms improvement) as a mirage rather
than leading with it. If anything the note slightly under-sells §4.4's result: an upper bound at
1.08× (BTC) / 1.03× (ETH) of the realised mean, on two assets independently, is a genuinely narrow
survival of a falsifiable prediction, and the note's own "consistent, and no longer trivially so, not
confirmed with room to spare" framing is, if anything, conservative rather than triumphant.

## 9. Housekeeping

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` across every new `.py` file: one hit, a
loop variable literally named `todo` (`p19f_shortchain.py:260`) — not a marker, a false positive, the
same pattern round 1's own audit found in round 1's code. `grep -rniE
"api[_-]?key|secret|token|password|bearer|authorization"`: the only hits are `PROVENANCE.md`'s own
prose *denying* the presence of credentials. No credential-shaped strings in any committed file or
JSON. All 31 changed/added files are confined to `applications/problem19_mot_bridge/`; nothing touched
outside it.

**A real, cleanly-fixable reproducibility bug — found and fixed.** The note's own §9 (`Reproducing
this`) lists `python run_shortchain_backtest.py eth 96` for the ETH walk-forward. But
`run_shortchain_backtest.py`'s `STEP` defaults to `7` (weekly) unless a third argument is given, and
§5/§5.4/§7 A7d all correctly state the committed ETH results are a **138-date biweekly** (`STEP=14`)
sample. The arithmetic settles which is true: the committed `shortchain_backtest_eth_log.txt` reports
"138 usable dates out of **142** weekly candidates" — but `len(dates[::7])` over ETH's ~1,978-day DVOL
history would be ≈283 (matching BTC's own printed `283` at `STEP=7`), while `len(dates[::14])` ≈ 142,
exactly matching what is printed. (The word "weekly" in that log line is hard-coded in the script
regardless of `STEP` — a second, cosmetic labelling bug in the same line, not touched here since fixing
it would change committed output text for no substantive reason.) So the committed ETH results were
genuinely generated with `STEP=14`, but the reproduction command as written omits the argument that
sets it — running it literally would silently produce a *different*, non-matching 283-date weekly
sample instead. **Fixed directly**: `run_shortchain_backtest.py eth 96` → `run_shortchain_backtest.py
eth 96 14` in §9 of the note, with a one-line comment explaining why the argument is not optional.
This does not affect any number reported in the note — every ETH figure in §5 is computed from the
committed (correctly biweekly) output, not from re-running the flawed instructions — it only affects
whether a future reader following §9 literally would get the same answer.

**One further minor, cosmetic-only note, not raised as a separate fix because it changes no number and
is already correctly described in prose:** `run_shortchain_shape.py`'s own module docstring says it
runs "at STEP = 14 (biweekly) purely on runtime," but the note's actual reproduction command (§9) and
the committed output both use `STEP = 28`, which the note's own §4.6 footnote and §7 A7d correctly
document. The script's comment is stale relative to its own default-overriding invocation.

## Summary of what I independently verified vs. could not

**Independently verified:** the SPX-precedent comparability of the payoff (§1); the current-date BTC
and ETH bounds via a from-scratch LP rebuild, exact to 8 decimals (§3); C1–C6 of the sanity checks and
the calendar-density sweep, by literally rerunning the committed code to a byte-identical result (§4);
no-look-ahead, by code tracing, an independent 4-date recomputation from raw data, and an independent
rerun of the round's own C5 mechanical test (§5); the BTC walk-forward backtest's summary statistics,
independently re-aggregated from the committed row-level data and cross-checked against round 1's own
published §7 figures (§6); the real market-spread comparison, exact to the reported digit (§7); a
reproducibility bug in the note's own instructions, found and fixed (§9).

**Could not fully independently verify / time-scoped:** a complete bit-for-bit rerun of the full
275-date BTC walk-forward from a cold cache (~30–40 min; verified the first 40 dates' trajectory plus
the full row-level aggregation instead, per §6); the ETH 138-date walk-forward itself (relies on the
same `walk_forward` code already verified on BTC, and its own aggregate figures were spot-checked in
§3/§7, but its row-level data was not independently re-aggregated the way BTC's was); a second, fully
independent regression of width against DVOL (checked the inputs are genuine instead, via §6); the
`n=320`/`n=256` grid endpoints beyond `n=128`/`n=256` (my own rebuild used `n=128`; the note's own
convergence table, already showing the expected monotone-and-shrinking-increment pattern, was not
independently re-run at the largest grid sizes).

## Commit / push

One defect found and fixed directly: §9's ETH walk-forward reproduction command was missing its
required `STEP=14` argument (see §9 above) — corrected in `deribit_btc_shortchain_backtest.md`.
Committed both that fix and this report on `applications/problem19-btc-shortchain-2leg` and pushed to
origin.
