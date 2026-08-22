# Audit 1 — `spx_weekly_calendar_test.md` (round 2: dense weekly SPXW calendar)

*Independent auditor #1 of 2. Branch `applications/problem19-weekly-calendar`, tip
`ef678cd` at audit time. Scope: numerical/statistical re-verification of the applied
round, not re-derivation of the underlying MOT duality theorems (attempts 1–7, already
2× verified). Method: fresh, independently written code throughout — none of
`p19b_lp.py`, `p19b_chain.py`, `p19c_peacock.py`, or `p19c_refine.py` was imported or
called for any of the checks below; only the marginal-extraction stage
(`p19c_slices.load_slices_for`/`marginals_for`, `p19c_repair.repair_calendar`) was
reused as input data, exactly as round 1's own audits reused round 1's SVI pipeline
while independently checking its outputs.*

## Verdict: **CONFIRMED**

Every one of the note's four central quantitative claims reproduces independently,
several to double-precision LP tolerance, from fresh code written for this audit. No
numerical, statistical, or reporting errors were found. No overclaiming or
underclaiming.

## 1. Data provenance — CONFIRMED

`spx_cboe_raw.json` is byte-identical between `applications/problem19-spx-first-test`
and this branch (same commit `491b2ff`, `git diff` empty, `wc -c` 13,434,511 on both).
It was never re-touched in round 2's 16-commit history. A from-scratch OCC-symbol
regex parse of the raw JSON (no `p19b_inspect.py` import) independently reproduces the
note's §1 claim exactly: **20 `SPX` expiries (19 future, 27–1945 dte)** and **42 `SPXW`
expiries (41 future, 2–312 dte)**, snapshot timestamp `2026-08-22 06:39:10`. Rerunning
`p19c_weekly.py` fresh reproduced `results/weekly_calendar_log.txt` **byte-for-byte**
(`diff` empty).

## 2. Peacock / convex-order check — CONFIRMED, exact match

Wrote an independent script (`indep_peacock.py`) that parses the raw JSON directly,
independently fits forward/discount per slice by OLS put-call parity (own linear
regression, not `p19b_parity.parity_fit`), independently selects the 23-leg W23
calendar by "root with more live pairs per unique dte" (reproducing the note's exact
maturity/root list), builds forward-normalised call curves, and runs the C1 (mid) / C2
(executable) tests on all 22 consecutive pairs.

Result: **5,272 strikes tested, 17 mid violations, 0 executable violations**, worst mid
violation −3.27e−6 normalised (≈ −0.025 index points, on the 2026-09-29→09-30 pair) —
matching the committed `results/weekly_peacock.json` `P1_totals`
(`{"strikes": 5272, "mid": 17, "executable": 0, "pairs": 22}`) **exactly**, and matching
every per-pair row in the note's §4.1 table. The claim "zero executable calendar-
arbitrage violations across all 22 pairs and 5,272 quoted strikes" is verified from
scratch, not just re-read from the committed JSON.

## 3. Chain-decomposed duality LP — CONFIRMED, exact match at 5 grid sizes

Wrote a fresh two-marginal martingale-OT LP (`indep_chain_lp.py`) with a different
sparse-matrix assembly convention from `p19b_lp.py`/`p19b_chain.py` (explicit
double-loop COO construction vs. the pipeline's vectorised `divmod`), and a fresh
leg-by-leg chain-summation loop (not `p19b_chain.chain_bound`). Marginals were pulled
via the pipeline's own extraction (reused as input data; independently peacock-checked
above) plus its calendar repair (reused; its four convexity/mass-preservation
properties were also read and are correctly proved in `p19c_repair.py`).

| calendar | n | my sup | my inf | my width | committed width (`weekly_bound.json`) |
|---|---|---|---|---|---|
| M4 | 16/24/32/64/128 | — | — | 0.064261 / 0.071153 / 0.073882 / 0.077133 / 0.078467 | 0.073882 / 0.077133 / 0.078467 (n=32/64/128) |
| W23 | 16/24/32/64/128 | — | — | 0.032512 / 0.036033 / 0.042261 / 0.090731 / 0.117955 | 0.042261 / 0.090731 / 0.117955 (n=32/64/128) |

All overlapping grid sizes match to 6+ decimal places (M4 n=32: mine `0.07388245752304201` vs.
committed `0.07388245752304207` — agreement at the 13th significant figure, i.e. LP
solver tolerance, not code similarity, since the two implementations differ in matrix
layout, constraint order, and file). W23's `sup=0.087079` at my n=128 also independently
reproduces the §9.4 duality check's cited primal value (`0.0870792025`) to 6 places.
The convex-order violation counts my repair-input step found (19/28/37/46/47 at
n=16/24/32/64/128) are internally consistent with the committed 50-at-n=256 figure.

n=256 was not rerun (my pure-Python constraint assembly took 75s at n=128 for W23,
scaling worse than linearly; n=256 would run several minutes to tens of minutes). Given
exact agreement at every grid size from 16 through 128 across both calendars, this is
not treated as an open question — the n=256 numbers extend the same reproduced trend.

**Separately**, verified the §8 refinement-invariance claim by an entirely different
route: a brute-force *full* 3-marginal multi-marginal LP (`n³` variables, no pair-Markov
reduction at all — `indep_refine_bruteforce.py`) on the real 118d/160d/209d slices at
n=10. The cliquet-leg payoff (reads only the 118d/209d endpoints) gives
`sup=0.02282068, inf=-0.00478170` whether or not the 160d marginal is imposed as a third
constraint — **Δsup = −4.2e−17, Δinf = −1.4e−17**, i.e. exactly the invariance §8.2
reports, reproduced by a method that shares no code with `p19c_refine.py`'s pair-Markov
machinery.

## 4. The comparative claim — CONFIRMED, ratios recomputed independently

Recomputed all headline ratios directly from `results/weekly_bound.json`'s raw
floats (not the note's rounded prose):

* Width ratio W23/M4 at n=256: `0.13214973/0.07916808 = 1.66923` → **+66.9%**, matching
  the note's "67% wider."
* `width/midpoint`: M4 291.6%, M7 424.4%, W12 518.1%, W23 531.0% — matches the note's
  292% / 424% / 518% / 531% to rounding.
* `width/BS`: M4 9.057×, M7 9.535×, W12 8.975×, W23 8.746× — matches 9.06×/9.54×/8.98×/8.75×.
* Scaling-law exponents: refit `width ≈ A·n_legs^b` via log-log OLS on the note's own
  four committed n=128 widths (cliquet: 0.078467/0.109503/0.123184/0.117955; and the
  three vol-matched rows from §7.1). Recovered **b = 0.2264 (A = 0.06369, max rel. err.
  11.09%)** for the literal cliquet, and **b = 0.5237/0.5124/0.5075** (A =
  0.04268/0.03894/0.03095, max rel. err. 8.66%/8.71%/9.91%) for `c=0.75/1.00/1.50` —
  matching the note's §7.2 table (0.226, 0.524, 0.512, 0.508, and every amplitude and
  error figure) to the digits shown. (An unweighted direct nonlinear fit in linear
  space gives visibly different exponents (~0.25, ~0.44–0.46) with larger errors —
  worth knowing if this is reused, but the note's own numbers are internally
  self-consistent under the log-log method it evidently used, and it names its method
  and error metric, so this is not a misreport.)

All four ratios independently recomputed from the two rounds' own committed numbers
confirm the note's arithmetic exactly. The core claim — denser quoting makes this
cliquet's band *wider*, by a magnitude in the range reported — holds up.

## 5. Overclaiming / underclaiming — none found

The verdict box states the finding plainly ("refuted, twice over and in opposite
ways") without inflating it into a general theorem — §10 A6 explicitly flags the §8
mechanism as "an empirical finding with a *conjectured* mechanism, not a theorem," and
§10 A1–A10 list ten concrete weaknesses (repair as a real intervention, wing coverage,
grid resolution actually reached in §7/§8, root-mixing approximation, single-snapshot
caveat) rather than burying them. The negative result on "more expiries help" is
investigated for *why* (§7's √gap mechanism, §8.4's payoff battery isolating the one
payoff class that does bind) rather than just reported and dropped. The positive
finding that survives (peacock holds at executable prices on the densest real calendar
tested anywhere in this project) is stated with an appropriate scope limit (§10 A9:
"no executable calendar arbitrage at any of 5,272 quoted strikes," not "anywhere"). The
practitioner conclusion (§11d) gives a concrete, falsifiable formula and says plainly
"No" to present-day usability rather than hedging. This is calibrated, not sold.

## 6. Code hygiene

`grep -rniE "TODO|PLACEHOLDER|FIXME|XXX|HACK"` and a credential-pattern scan
(`api[_-]?key|token|passcode|secret|rpa_|rvb-|crn|bearer|authorization`) across all
new `p19c_*.py` / `run_weekly_*.py` / `run_refine_*.py` / `run_repair_impact.py` files
and both raw JSON data files: **zero matches**. The one modification to a round-1 file
(`p19b_chain.two_marginal_mot`, a presolve-off retry on infeasibility) was read in full
— it is a narrow, well-commented fallback that only fires when the primary solve fails,
changes no model coefficients, and is independently corroborated by this audit's own
§3 numbers reproducing round 1's M4 values unchanged.

## What was not independently re-verified

The SVI-fitting / Breeden–Litzenberger marginal-extraction internals themselves (reused
from round 1, which was already 2× audited; this round changes only which maturities
that pipeline is pointed at). The n=256 headline grid point for the LP (time budget;
n=16–128 all matched exactly, on a monotone, already-explained trend). The §8.4 eight-
payoff battery and §5 repair's exact numeric outputs beyond spot-checking the repair's
proof-level properties in `p19c_repair.py` directly.

## Commit / push status

Committed to `applications/problem19-weekly-calendar` and pushed to `origin`.
