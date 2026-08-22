# Audit #2 — `spx_first_test.md`, the problem 19 applied bridge

*Independent auditor #2 of 2. Discipline: numerical/statistical (data quality, silent bugs,
overclaiming), not proof-checking — the underlying math (attempts 1–7) is out of scope, already
2×-verified. All checks below use fresh, independently written code
(`D:/Temp/.../scratchpad/audit_*.py`), not the pipeline's own `p19b_*.py`/`run_*.py`, run against
the committed data on branch `applications/problem19-spx-first-test`.*

> **VERDICT: CONFIRMED.** Every independently checkable quantitative claim in the note reproduces,
> several of them to 3–4 significant figures, via genuinely different code and (for the density
> extraction) a genuinely different method. No fabrication, no numerical instability beyond what
> the note itself discloses, no leaked credentials, no TODO/stub markers. One nuance is worth
> recording as a reusable gotcha (below), and one own bug in my *first-pass* audit code is recorded
> for transparency, corrected, and does not touch the note.

## 1. Data re-verification — CONFIRMED, exactly

Pulled both endpoints fresh with a bare unauthenticated `curl` (no headers copied from the
pipeline). SHA-256 of the fresh pull is **byte-for-byte identical** to the committed files:
```
spx: 1977614e63f3be56da6648291b885d0ca0512105c3275951f034edf7c111ec9c  (both)
vix: c3de3a81b50b32188c8efdb78c274d372c7885c324ff453a9f2484ed937332e2  (both)
```
This is expected and is itself the confirmation: the pull happened on a Saturday, CBOE serves the
frozen Friday-close snapshot until Monday's open, and the committed timestamp
(`2026-08-22 06:39:10`), spot (`7674.3701`), option count (30,320), and every spot-checked
bid/ask/iv triple across 8 random contracts match exactly. Not stale, not corrupted, not
misparsed. `grep -riE "api[_-]?key|token|passcode|secret|..."` across every `.py` and `.json`/`.csv`
in the directory: zero matches — no credentials leaked (consistent with PROVENANCE.md's own claim,
independently checked rather than trusted). Independently recomputed the headline
"97.6% of not-yet-expired contracts carry live two-sided quotes" statistic directly from the raw
JSON: **27,478/28,140 = 97.647%** — matches to the reported digit.

## 2. Independent Breeden–Litzenberger re-extraction — CONFIRMED, genuinely similar

Fresh code (`audit_bl.py`): parity regression from scratch, OTM-parity-completed call curve, a
**quartic smoothing spline** (`scipy.interpolate.UnivariateSpline`, generic smoothing factor — not
SVI, not the pipeline's method B) with an analytic second derivative for the density. For
2026-09-18:
- Own parity fit: `F=7691.0820, D=0.996881`, RMS residual `0.5318 pts` — matches the note's §1.3
  row (`F=7691.1, D=0.99688, 0.532 pts`) essentially exactly.
- Extracted density: mass `0.9974` (pre-renormalisation), `E[x]=1.000200`, `sd(x)=0.0366` against
  the note's `E[x]=1.000000000, sd(x)=0.03917` — same shape, same order of magnitude, ~6.5%
  narrower sd, which is the expected direction and size of difference between a flexible spline and
  SVI's fatter parametric tails (the note's own §3.3 observation, corroborated here by an
  independent method). Density is non-negative everywhere except float noise (`-9e-7`, immaterial).

## 3. Peacock / convex-order check — CONFIRMED, exactly on raw quotes, and independently on §4.2's diagnosis

`audit_calendar.py`, fresh code, all three consecutive pairs, using the OTM-parity-converted price
representation the note specifies: **0/520, 0/453, 0/369 mid violations; 0 executable violations**
in every pair. Worst-case slacks match the note to 3 significant figures
(`-6.362e-06` vs their `+6.36e-06`, sign-convention-flipped but identical magnitude; likewise
`9.108e-06` and `2.044e-05`). *Nuance for the record*: my first pass, before matching their
OTM-conversion convention, used raw (uncoverted) ITM call quotes at some strikes and manufactured
spurious violations up to `2e-4` from the wide dollar spreads of deep-ITM options — a genuine gotcha
for anyone re-implementing this check, not a flaw in the note (their methodology, once matched
exactly, reproduces cleanly).

`audit_calendar_extrap.py` independently confirms §4.2's central diagnosis with a *different*
smoother: fitting my own spline to `c(κ)` and testing convex order on a wide `κ∈[0.10,2.20]` grid,
**zero violations within each pair's quoted-overlap region** (636/972/1473 test points, all pairs),
with violations appearing only outside the quoted range — confirming the note's claim that the
apparent calendar arbitrage lives entirely in extrapolated territory. My spline's extrapolation is
in fact *far worse-behaved* than SVI's (blows up to `>100`× normal scale by `κ=2.2`, vs SVI's mild
`κ∈[1.41,1.93]` breach) — if anything this makes the note's own warning about extrapolation
*understated* relative to what a naive re-implementer might hit, not overclaimed.

## 4. Duality LP sanity checks — CONFIRMED after fixing my own bug

Built a complete, independent chain-decomposed martingale-coupling LP from scratch
(`audit_lp.py`/`audit_lp3.py`, `scipy.optimize.linprog` HiGHS, own `n=60` grid, own marginals from
§2's spline extraction — no import of `p19b_lp.py`/`p19b_chain.py`). **First pass had a real bug**:
I priced `X_i/X_{i-1}-1` instead of the actual payoff `S(T_i)/S(T_{i-1})-1 =
(X_i/X_{i-1})·(F_i/F_{i-1})-1`, omitting the deterministic forward-drift factor. Caught by
cross-checking `p19b_lp.py`'s own `cliquet_cost` (line 179: `S = X * F[None,:]`) — **the pipeline's
code has this right**; the bug was only in my first-pass audit script. After fixing:

| | sup | inf | width |
|---|---|---|---|
| my own LP, n=60, spline marginals | **6.507%** | **−1.137%** | **7.644%** |
| note's converged, n=320, method A | 6.682% | −1.246% | 7.927% |

Agreement within 2.6% (sup) / 8.7% (inf, small absolute gap 0.11pp) / 3.6% (width) — strong, given a
6× coarser grid and a wholly different extraction method. Also independently confirmed: **leg-1
width is exactly 0** (matches §8.2b's degenerate check); **supermartingale cone is bit-identical to
the martingale cone** (matches §8.2's collapse claim exactly, `True` on direct comparison).
Degenerate single-vanilla check: my LP also collapses `sup=inf` to machine precision at every
strike (structural half confirmed), and separately, my *continuous* (undiscretized) spline
reproduces the real 2026-12-18 market **within 0.33 half-spreads** at all 8 test strikes — tighter
than the note's own SVI fit at that maturity, which independently corroborates the note's self-
critique (§9 A1) that SVI is not the best tool there. My *n=60-discretized* LP prices, by contrast,
ran 2–5 half-spreads off — a coarse-grid discretisation bias in the same direction/spirit the note
documents in §5.2/§6.1, not a contradiction of it.

Naive BS benchmark reproduced independently (own code, own random seed 2026, forward-drift
included, own ATM-vol bootstrap): per-leg means `[+0.00167, +0.00196, +0.00223, +0.00296]` against
the note's `[+0.00167, +0.00194, +0.00219, +0.00294]` — matching to 3–4 significant figures. Total
`0.008815` vs the note's `0.008741` (0.8% apart, se `2.5e-5`). The naive point estimate sits inside
both my band and the note's, as required.

## 5–6. Overclaiming, TODOs, credentials — clean

Cross-checked `results/bound_large_results.json` machine output against the note's §5.1 table for
`n=18,20,22`: exact match on every field, including the four `mean_fix_mass` values quoted in §3.3.
`grep -rniE "TODO|FIXME|PLACEHOLDER|NotImplemented"` over all `.py`: one hit, a docstring describing
what the *check itself* rules out ("stale/zero placeholder"), not an unfinished implementation. The
note's §9 self-audit (A1–A10) reads as honest, not defensive — if anything my own reproduction
attempts (the extrapolation blowup, the coarse-grid degenerate-check bias) independently corroborate
rather than soften those caveats.

## Bottom line

CONFIRMED. The data is real and unaltered, the density extraction is sound and reproduces under an
independent method, the peacock check is correct and honestly localised, the LP machinery and its
headline number reproduce independently to within single-digit percentages on a 6× coarser grid,
and the note's own candor about its weaknesses (SVI fit quality, extrapolation, discretisation bias,
the abandoned smile-matching benchmark) is not overclaiming — it undersells, if anything, how bad a
naive re-implementation's extrapolation and discretisation artefacts can get.
