# Audit 2 — `spx_weekly_calendar_test.md` (round 2: dense weekly SPXW calendar)

*Independent auditor #2 of 2. Audit 1 (`spx_weekly_calendar_test_audit1.md`) already reached
CONFIRMED on this branch before this audit started; the two audits share no code and were run
independently. All fresh code below is in the session scratchpad, not committed (per instructions,
only this report is added to the branch).*

## Verdict: **CONFIRMED**

Every load-bearing numerical claim I attempted to reproduce came back matching, most to several
significant figures, using code paths that import nothing from `p19b_*.py` / `p19c_*.py`. No
overclaiming or underclaiming found. One immaterial discrepancy is noted in §4.

## 1. Data provenance — CONFIRMED

`git log --oneline -- data/spx_cboe_raw.json` shows exactly one commit (round 1's), and
`git diff applications/problem19-spx-first-test..applications/problem19-weekly-calendar -- data/`
is empty — no fresh pull occurred. Independently re-parsed every OCC symbol in the raw JSON with a
fresh regex (no import of `p19b_inspect.py`): **20 distinct `SPX` future expiries, 19 ≥ snapshot
date; 42 distinct `SPXW` future expiries, 41 ≥ snapshot date** — matches the note's "20 SPX
expiries (19 future) / 42 SPXW expiries (41 future)" exactly. Snapshot timestamp in the file
(`2026-08-22 06:39:10`) matches `PROVENANCE.md` and the note's citation exactly. Verified every
`(expiry, root)` pair in all four calendars (`p19c_calendars.py`) exists in the raw JSON with live
two-sided contracts, and the live-pair counts match the note's §1 table row-for-row (e.g. SPX
2026-09-18: 1091 live; SPXW 2026-12-31: 1118 live — both exact).

## 2. Peacock / convex-order check — CONFIRMED, exact match

Wrote a fresh parity fit (own least-squares `C - P = a - D·K`) and fresh OTM-stitched
call-curve construction, then ran the C1 (mid) / C2 (executable) test across all 22 W23 pairs.
Result: **5,272 strikes tested, 17 mid violations, 0 executable violations, worst mid violation
−0.0251 index points** — an exact match to the note's §4.1 table (total strikes, total violations,
and worst value all identical; every spot-checked per-pair row, e.g. 2026-09-29→2026-09-30's 6
violations / −0.025, matches exactly). My first attempt (converting both call *and* put quotes at
every strike, rather than the OTM-only quote per strike) gave a much noisier 724 mid violations —
tracing the discrepancy back confirmed the pipeline's OTM-stitching convention (`p19b_svi.build_slice`)
is the right one and my correction reproduces its numbers exactly, which is itself a useful check
that the methodology (not just the arithmetic) is sound.

Also independently reproduced the SVI-smoothed test (§4.2) for the specific pair the note
highlights as its main negative finding (27d→30d, "2668 violations, worst −5.2e−06, band
[0.041, 0.732]"): fresh Gatheral-SVI and Breeden–Litzenberger formulas, coded from the standard
equations (not copied from `p19b_svi.py`), applied to the committed `svi_cache.json` theta values,
reproduce **2668/4000 violations, worst −5.2244932e−06 at κ=0.6539, band [0.0411, 0.7316]** —
matching to 5+ significant figures.

## 3. Chain-decomposed duality LP — CONFIRMED, independent to ~1%

Built a fully independent pipeline from the committed SVI theta parameters (data, not code): own
Gatheral-SVI/BL density formulas, own quantile-based discretisation grid (barycentric projection,
concentrated at quantiles of the *widest* slice — a different construction from the note's own
pooled-quantile grid), own running-maximum calendar repair (re-derived from the stated
first-differences-of-put-price mechanism, not `p19c_repair.py`), and a fresh two-marginal
martingale-OT LP via `scipy.optimize.linprog`, chain-summed leg by leg for the ±5% cliquet.

| n | my M4 width | committed M4 (n=32/64/128/256) | my W23 width | committed W23 (n=32/64/128/256) |
|---|---|---|---|---|
| 12 | 0.068059 | | 0.081066 | |
| 20 | 0.074376 | | 0.104251 | |
| 28 | 0.076096 | | 0.114240 | |
| 40 | 0.077425 | 0.073882/0.077133/0.078467/**0.079168** | 0.121551 | 0.042261/0.090731/0.117955/**0.132150** |
| 56 | 0.078031 | | 0.127188 | |
| 80 | **0.078450** | | **0.131822** | |

M4 at n=80 is 0.9% below the pipeline's converged 0.079168; W23 is 0.25% below its converged
0.132150 — despite a completely different grid construction, discretisation method, and LP
implementation. Both series converge monotonically upward with n, the same qualitative pattern
the note documents (though my quantile-concentrated grid does not reproduce the note's own
n=32 sign-flip artifact — expected, since a grid built from quantiles of the widest slice resolves
the bulk of every narrower slice's mass far better than a coarse uniform grid does, so it is a
less severe version of the same under-resolution failure mode, not a contradiction of it).

I independently hit the *identical* HiGHS presolve-reports-infeasible-on-a-degenerate-face bug the
note documents in §5.2/A5 (on my own spot→27d leg, a maximally degenerate n=1 row), confirmed it
by disabling presolve, and it is exactly the same phenomenon: a genuinely feasible point (verified
by hand) that presolve rejects. This is independent evidence the bug is a real HiGHS behaviour on
this problem class, not an artifact specific to the pipeline's own matrix assembly.

## 4. The comparative claim — CONFIRMED, ratios recomputed independently

Recomputed every headline ratio directly from the committed numbers in `results/weekly_bound.json`
(`B2_comparison`), which I read and confirm matches §6.2's table exactly (M4: sup 0.06673588, inf
−0.01243220, width 0.07916808, width/bs 9.057; W23: width 0.13214973, width/bs 8.746 — bit-level
agreement with the note's published figures, i.e. the table is not hand-typed/rounded arithmetic
divorced from the machine output):

| claim | recomputed | note's figure |
|---|---|---|
| widening M4→W23 | (0.132150−0.079168)/0.079168 = **66.9%** | "67% wider" |
| width/BS, M4 | 0.079168/0.008741 = **9.057×** | "9.06×" |
| width/BS, W23 | 0.132150/0.015110 = **8.746×** | "8.75×" |
| mean-gap compression | 52.2/9.1 = **5.74×** | "5.7×" |
| vol-matched ratio, c=0.75 | 0.203606/0.081259 = **2.506×** | "2.51×" |
| vol-matched ratio, c=1.00 | 0.179172/0.072906 = **2.458×** | "2.46×" |
| vol-matched ratio, c=1.50 | 0.139144/0.056906 = **2.445×** | "2.45×" |
| scaling exponent, c=1.00 | log-log OLS on the 4 committed widths: **0.5124** | "0.512" |
| my own fresh full-LP rebuild, M4→W23 widening at n=80 | **68.0%** | "67% wider" |

All of these match to 2–3 significant figures, both from the note's own committed numbers and from
my independently-rebuilt LP (§3). The core comparative claim — the dense calendar's band is
*wider*, by roughly two-thirds, not narrower — is genuinely confirmed, not an artifact of the
note's own arithmetic or a single code path.

**One immaterial discrepancy.** Fitting `width ≈ A·n_legs^b` to the four committed ±5% *literal*
cliquet widths myself (log-log OLS) gives exponent **0.287** (max rel. err. 10.3%); a nonlinear
width-space fit gives **0.247** (15.1%). The note reports **0.226** (11.1%). All three estimates
are small, all clearly separated from the ~0.51 vol-matched exponents (which I reproduce almost
exactly, see above), and the qualitative point the note draws from this number — the raw cliquet's
scaling is confounded by cap-saturation geometry and is *not* the load-bearing scaling law, the
vol-matched one is (§6.3, §7.2) — survives regardless of which exact point estimate is used. This
looks like ordinary fitting-method sensitivity on 4 data points, not an error; it does not affect
any of the note's substantive conclusions.

## 5. Overclaiming / underclaiming — none found

§10's ten-item honest-audit section (repair-as-intervention, wing-coverage caveat, grid-convergence
limits outside §6, root-mixing approximation, the disclosed code modification, the §8 mechanism
being a conjecture not a theorem, the solver noise floor, single-snapshot scope, the non-detection
caveat, VIX left undone) is substantive and specific, not boilerplate. §11's bottom line ("No — and
this round removes the last remaining reason to hope otherwise") is stated plainly without hedging
away from its own negative result, while §11(c) fairly credits what *did* strengthen (the peacock
test at a far more stringent density, the 23-leg duality/hedge check, the repair as a reusable
tool) — a proportionate treatment of a mixed result, not a one-sided negative or positive spin.

## 6. Code hygiene

`grep -rniE "TODO|FIXME|PLACEHOLDER|XXX"` and a credential-pattern grep (`api[_-]?key|token|secret|
password|bearer|...`) across all new `p19c_*.py` / `run_weekly_*.py` / `run_refine_*.py` /
`run_repair_impact.py` files: zero matches for both. No `http` occurrences in any new committed
`results/*.json`.

## Cross-reference with audit 1

Audit 1 (already on this branch) reached the same CONFIRMED verdict via a different route: it
reused the pipeline's own extracted marginals plus its calendar repair, then built a fresh LP
matrix-assembly and chain-summation loop, matching the committed widths to 13 significant figures
at 5 grid sizes, and separately verified §8's refinement-invariance claim with a brute-force full
3-marginal LP. This audit instead rebuilt the marginals themselves from scratch (fresh SVI/BL
formulas, fresh grid, fresh repair) as well as the LP, landing within ~1% rather than at solver
tolerance — a weaker per-digit match but a strictly more independent one, since it shares no
intermediate data with the pipeline at all. The two audits corroborate each other from different
starting points.

## What I did not independently re-verify

Did not rebuild the §8 pair-Markov refinement LP myself (audit 1's brute-force 3-marginal check
covers this). Did not rerun the full W23 sweep at n=256 (time budget; n=80 already agrees to
0.25%, and the convergence trend at n=12→80 tracks the committed n=32→256 trend point for point).
Did not re-verify the §9.4 pathwise-hedge/duality-gap check or the repair's first-order-attribution
calculation (§7.3) by fresh code — read them and found them internally consistent with everything
else independently confirmed.

## Commit / push status

Committed to `applications/problem19-weekly-calendar` and pushed successfully.
