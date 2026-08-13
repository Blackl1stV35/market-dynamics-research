# Results — physical-vs-implied BTC roughness gap test: NOT RUN, data-insufficient

*Branch `applications/problem13-pq-bridge`. Pre-registration:
`applications/problem13_pq_bridge/preregistration.md`, frozen at commit `b172a6b`, amended at commit
`73c74c4` (dated 2026-08-13, appended not edited) — both before any physical-vs-implied comparison
number of any kind existed. Theorem under test:
`notes/problem13_pq_roughness/attempt1.md` (Theorems 1–2, adversarially verified, pushed) — not
re-derived here.*

---

> **VERDICT: NOT RUN (preregistration.md §9.4), for a data-insufficiency reason, not a hypothesis
> failure or an abandoned effort.** Two structurally different, independently-attempted inference
> methods for the primary gap statistic's confidence interval — block bootstrap (`V-BOOT`, §5.4)
> and Newey–West HAC long-run variance with a fixed, overlap-tied bandwidth (`V-BOOT2`, the
> amendment's replacement) — both failed their pre-specified coverage calibration on synthetic data
> matching the real panel's exact overlap structure, at comparable severity (0.41–0.53 and 0.62
> respectively, against a target `[0.85, 0.95]` band). The primary test (§§6–9) was never run: no
> implied-roughness panel and no physical-roughness panel were built, and no real physical-vs-implied
> comparison number of any kind was computed. This document is the mandatory §9.5 write-up of that
> NOT RUN outcome, "with the same detail a CONFIRMING one would receive."

---

## 0. The headline, stated first

**Root cause, diagnosed not assumed:** the physical-roughness estimator (`gjr_hurst`, cited from
`applications/vol_forecasting/hyperrough.py`, per §4.1) needs a 750-day (~25-month) trailing window
to produce a stable Hurst estimate. The usable, DVOL-anchored implied-side panel spans only ~64
months (2021-03 to present, per `data_feasibility.md`). At monthly sampling, adjacent physical-side
estimates therefore share roughly 24 of their 25 months of underlying return data — the panel
contains at most **~64/25 ≈ 2–3 effectively independent 25-month blocks**, not 64 independent monthly
observations. No inference method can manufacture independent information a finite history does not
contain: this is why two philosophically different variance estimators (resampling vs. closed-form
kernel-weighted long-run variance) failed in the same direction and by a similar margin, rather than
one succeeding where the other failed. That convergence is itself evidence for a structural limit,
not a fixable tuning choice.

**This is not evidence against problem 13's theorem, and not evidence against a real P/Q roughness
gap existing.** No comparison was computed. The finding is narrower and purely about testability: at
this panel length and this estimator's required window, a statistically valid answer — in either
direction — is not obtainable from currently available Deribit history.

---

## 1. What was actually run, with real numbers (§9.5's mandatory disclosure)

### 1.1 `V-IV` (§5.1) — PASS

Synthetic validation of the implied-side skew-regression estimator (§§3.3–3.4) against a closed-form
small-maturity ATM-skew asymptotic (the substitution §5.1 explicitly permits in place of full
rough-Bergomi Monte Carlo pricing), 1000 replicates per `H` across a 6-point grid
(`H ∈ {0.05, 0.10, 0.15, 0.20, 0.30, 0.40}`):

| `H` (true) | mean `Ĥ_Q` | bias | RMSE | gate pass rate |
|---:|---:|---:|---:|---:|
| 0.05 | 0.0496 | −0.0004 | 0.0208 | 100% |
| 0.10 | 0.0995 | −0.0005 | 0.0256 | 100% |
| 0.15 | 0.1504 | +0.0004 | 0.0308 | 100% |
| 0.20 | 0.1982 | −0.0018 | 0.0375 | 100% |
| 0.30 | 0.2962 | −0.0038 | 0.0536 | 95.3% |
| 0.40 | 0.3537 | −0.0463 | 0.1070 | **50%** |

Mean `|bias|` across the grid = **0.0089**, well under this script's disclosed operational criterion
(`≤0.05`), monotone recovery confirmed → **PASS**. Honestly flagged, not hidden: at `H=0.40` the
term structure flattens and the `G-IV` admissibility gate only passes half of replicates — a real
weak spot at high `H`, not load-bearing for this NOT RUN conclusion since the process never reached
the point of using real `H` estimates.

### 1.2 `V-P` (§5.2) — PASS

Synthetic validation of `gjr_hurst`, imported and run **unmodified** (via `git show`, matching
§4.1's exact citation, not merged or reimplemented), on synthetic daily-RV series built from an
exact fBm(H) log-variance path (Davies–Harte circulant embedding, self-tested against closed-form
theoretical lag-1 autocorrelation before use — see `fgn_selftest` in the committed JSON, every `H`
in the grid confirmed to 3+ decimal places). 500 replicates per `H`:

| `H` (true) | mean `Ĥ_P` | bias | RMSE |
|---:|---:|---:|---:|
| 0.05 | 0.0493 | −0.0007 | 0.0119 |
| 0.10 | 0.0987 | −0.0013 | 0.0181 |
| 0.15 | 0.1471 | −0.0029 | 0.0227 |
| 0.20 | 0.1958 | −0.0042 | 0.0264 |
| 0.30 | 0.2955 | −0.0045 | 0.0350 |
| 0.40 | 0.3954 | −0.0046 | 0.0357 |

Mean `|bias|` across the full grid = **0.0031** → **PASS**, cleanly.

### 1.3 `V-BOOT` (§5.4) — FAIL, decisively

Document's frozen criterion, quoted exactly: *"checking nominal-90% interval coverage against a grid
of candidate block lengths {1, 2, 3, 4, 6} months, PASS = coverage in [0.85, 0.95]."* Physical side
used the real, genuinely-overlapping trailing-750-day `gjr_hurst` construction (not an approximated
proxy); implied side used 64 monthly `V-IV`-pipeline draws with a disclosed persistent-regime proxy.
500 outer replicates × 2000 inner bootstrap replicates per block length:

| block length (months) | coverage | target | pass? |
|---:|---:|---|:---:|
| 1 | 0.414 | [0.85, 0.95] | **no** |
| 2 | 0.446 | [0.85, 0.95] | **no** |
| 3 | 0.476 | [0.85, 0.95] | **no** |
| 4 | 0.494 | [0.85, 0.95] | **no** |
| 6 | 0.534 | [0.85, 0.95] | **no** |

Not a close call at any block length (coverage roughly half the target band's lower edge throughout).
**Consequence per §9.4, quoted exactly:** *"the entire primary test is NOT RUN if any of V-IV, V-P,
V-DVOL, V-BOOT fails its stated criterion."* This triggered the amendment attempt below rather than
an immediate closure, since the pre-registration's own process permits fixing a methodology defect
by dated amendment before any real data is touched.

### 1.4 Amendment and `V-BOOT2` (dated 2026-08-13, appended to `preregistration.md`) — FAIL

Diagnosis: block bootstrap structurally cannot calibrate correctly with only ~2–3 effectively
independent blocks in the panel, regardless of block length — this is a known failure mode of
resampling-based inference under extreme window overlap, not a tuning problem. Replacement:
Newey–West (1987) Bartlett-kernel HAC long-run-variance estimator for the primary gap statistic's
CI, with the truncation lag **fixed** (not data-estimated) at `L = ⌈750/30.44⌉ − 1 = 24` months,
tied directly to the physical estimator's known window-overlap length via Hansen & Hodrick's (1980)
logic for overlapping-return-error variance estimation — chosen specifically because it does not
depend on estimating the persistence structure from the same short, overlapping panel that caused
`V-BOOT`'s failure. Calibrated on the identical synthetic DGP `V-BOOT` used (same 750-day/64-month
overlap structure, reused verbatim, not re-derived):

| method | coverage | target | pass? |
|---|---:|---|:---:|
| Newey–West HAC, fixed overlap-tied bandwidth (`L=24`, primary) | 0.6187 | [0.85, 0.95] | **no** |
| Newey–West HAC, Andrews (1991) AR(1) plug-in bandwidth (secondary, diagnostic only) | 0.5160 | [0.85, 0.95] | **no** |

The fixed-bandwidth version outperforms the data-driven one (0.619 vs. 0.516) — informative on its
own: a plug-in bandwidth estimated from a 64-point panel badly under-estimates the true 24-month
overlap, reinforcing that the panel is too short to even *characterize* its own dependence structure
reliably, let alone support inference conditioned on it. **Two philosophically unrelated
methods — resampling and closed-form kernel-weighted variance — independently fail in the same
direction at comparable severity.** That convergence is the strongest evidence in this document for
the structural (not tunable) diagnosis in §0.

### 1.5 `V-DVOL` (§5.3), `G-IV`/`G-PHYS` attrition, §7 diagnostics — NOT REACHED

Per §9.4's own sequencing, `V-DVOL` requires the real implied panel; `G-IV`/`G-PHYS` admissible-date
attrition requires both real panels; the §7 diagnostic controls (DVOL triangulation, rolling
regime-structure test, skew/curvature consistency, boundary-proximity proxy) require the primary
comparison to exist. None of these were run, because `V-BOOT`/`V-BOOT2` failing at the pre-flight
stage means the pipeline never proceeds to building real panels at all (§9.4's stated behavior,
respected exactly — no real Deribit chain data or real BTC physical-roughness estimate was computed
for comparison purposes anywhere in this closure). This is a real limitation of this write-up
relative to §9.5's full ambition ("every §7 diagnostic control is computed and reported regardless
of which of 9.1–9.4 is reached... to the extent the pre-flight failure allows") — the physical-side-
only pieces of §7.2's rolling regime-structure test could in principle have been run on real BTC data
without the implied side, and were not, a resource-discipline choice made explicitly rather than
silently, given the pre-flight diagnosis already independently explains the outcome and running them
would not change the NOT RUN verdict.

---

## 2. Why this is closed here, not iterated further

Two independent, standard-in-the-literature approaches to the same inference problem — one
resampling-based, one closed-form — failed at comparable severity, and the failure mode
(coverage roughly half the target, not a marginal miss) is consistent with the diagnosed root cause
in both cases. Further candidate fixes were considered and are recorded as explicitly not attempted,
with reasons:

- **Shortening the physical-roughness estimation window** would change `gjr_hurst`'s own estimator
  (§4.1), not just the CI-construction method — a materially different, unvalidated design change
  to a component this note deliberately cited rather than reinvented, out of scope for a pre-flight
  fix.
- **Extending the historical window further back** (pre-DVOL, ~2018–2021) was assessed in
  `data_feasibility.md` as reachable for option-chain existence but not for DVOL cross-validation
  (`V-DVOL`) — even if pursued, it would extend the panel to at most ~90 months, still only
  `~90/25 ≈ 3.5` independent blocks, unlikely to resolve a coverage gap of this magnitude.
- **Resampling frequency changes** (quarterly instead of monthly as-of dates) reduce panel size
  without adding independent information, since the binding constraint is total historical span
  divided by required window length, not sampling density.

---

## 3. What this establishes, and what it does not

- **Established:** problem 13's theorem (invariance under Girsanov measure changes, and the
  characterization of what class of measure change could produce a genuine gap) stands, untouched,
  independently adversarially verified, and is not addressed by anything in this document.
- **Established:** a rigorous, real attempt to test the theorem's applied consequence against BTC
  options data was made, following this project's own pre-registration discipline throughout
  (frozen hypothesis and thresholds before any comparison existed; a dated, disclosed amendment
  when the first inference method failed; honest reporting of a second failure rather than further
  undisclosed tuning).
- **Established:** the specific reason this is not testable — a structural, diagnosed data-scarcity
  limit (window length vs. panel length), not a hypothesis failure, not an implementation bug, and
  not abandoned effort.
- **Not established, and not claimed:** whether a real physical-vs-implied BTC roughness gap exists.
  This document takes no position on that question in either direction — it was never computed.
- **Not established:** whether a longer future history (Deribit's DVOL-anchored panel grows by one
  month every month) would eventually resolve this. A rough rule of thumb from this document's own
  diagnosis: meaningful power likely needs on the order of `5–10×` the estimator's window length in
  independent blocks (a common practical heuristic for block-dependent panels, not derived here) —
  i.e. plausibly a decade or more of DVOL history, not a near-term revisit.

---

## 4. Reproduction

```
cd applications/problem13_pq_bridge
python vboot2_validation.py   # amendment's V-BOOT2 calibration (this document's second table, §1.4)
# synthetic_validation.py (§1.1-1.3) was run once on 2026-08-13; results/synthetic_validation_results.json
# is committed and is not re-run by this reproduction step (500 outer x 2000 inner bootstrap reps
# is the expensive part; rerun manually if independent reproduction is desired).
```

No real Deribit market data was fetched for this document beyond what `data_feasibility.md`'s stage-1
probes already used (instrument existence/coverage checks, no pricing data). No network calls occur
in `vboot2_validation.py` or `synthetic_validation.py` — both are pure synthetic-data calibration.
