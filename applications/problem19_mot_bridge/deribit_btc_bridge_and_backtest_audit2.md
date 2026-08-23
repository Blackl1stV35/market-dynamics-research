# Audit #2 — Deribit BTC bridge + historical DVOL backtest

Auditor #2 of 2, independent of round authorship. Branch
`applications/problem19-deribit-btc-backtest` verified genuinely new via
`git fetch --all && git branch -a --sort=-committerdate`: 45 files, 12,811
insertions, 13 commits, none shared with `applications/problem19-vix-logcontract-cost`.
No pre-existing `_audit1.md` was found on this branch; this report stands alone.

**VERDICT: CONFIRMED.** Every major claim independently re-derivable from the raw
committed data was re-derived from scratch and matched the note, in most cases to
4–6 significant figures or machine precision. One trivial cosmetic bug was found
and fixed (a stale log label; no computed number was affected). No overclaiming or
underclaiming found — the note is unusually careful about separating genuine tests
from measurement, and section 8's self-audit is accurate.

## 1. Data genuineness and the BTC/USD convention

Live-pulled `get_book_summary_by_currency(BTC, option)` right now: **1,038**
instruments, same count as committed. Spot-checked 3 specific instrument names
(`BTC-25JUN27-160000-C`, `BTC-28AUG26-57000-C`, `BTC-11SEP26-60000-C`) against the
committed snapshot: prices and the underlying futures level are close and move in
the direction consistent with spot drifting from 77,106.89 → 76,684.55 between the
committed pull and mine — i.e., genuinely live market data, not fabricated.

DVOL history: live-pulled `get_volatility_index_data(BTC, resolution=43200)` for
the first three 2021-03-24 candles — **byte-identical** to the committed
`dvol_btc_daily.json` first three rows, `[84.8, 88.07, 81.11, 82.63]` etc. Field
order, 12h resolution, and the 1,978-day span all check out.

Funding/index history: live-pulled `get_funding_rate_history` for 2023-06-15 and
independently aggregated to a daily bar. `index_close` matched the committed value
**exactly** (25,613.30); the day's summed `interest_1h` matched to ~0.02% (a
23-vs-24-hourly-record artefact of my own single-day pull window, not a defect in
the committed 30-day-chunked pull, which reports `n_hourly_records=24` for that
day as expected).

**The BTC→USD convention test was independently rebuilt from scratch** (own parity
regression, own `D·F/S − 1` computation) directly from the committed chain and spot
files. Every one of the 5 reported `D·F/S−1` deviations for both conventions A and
B reproduced to the reported basis point, e.g. 2026-12-25: A = −12.6 bp / B =
+144.4 bp (both exact matches), 2027-06-25: A = −12.8 bp / B = +364.5 bp (exact).
**Convention A (`price_USD = price_BTC × spot`) is correct and the note's
"settled empirically" claim is not overstated** — parity genuinely cannot
distinguish the two conventions, and the spot/forward identity genuinely does.

## 2. Breeden–Litzenberger extraction (item 2)

Independently re-implemented from raw quotes for the 2026-09-25 (33d) BTC slice,
using my **own** Black-76 pricer, my own bisection implied-vol solver (no code
imported from `p19b_svi.py`), and two independent smoothing approaches:

- Own `D`, `F`, `T` from a from-scratch parity regression: `D=0.99585 F=77412.2
  T=0.0903` — exact match to the note.
- ATM IV via PCHIP interpolation of my own IVs: **40.19%** vs. the note's SVI fit
  of **40.07%** — 12 bp apart, using a totally different (non-arbitrage-free,
  interpolation-only) method.
- A from-scratch **cubic-in-k total-variance fit** (not SVI) plus finite-difference
  Breeden–Litzenberger: density positive everywhere (0/500 negative points),
  integrates to 0.998 over the truncated quoted range, `E[x]=1.0003`, `E[ln x] =
  −0.0079` vs. the note's SVI value of **−0.00961** — same sign, same order of
  magnitude, close given the much cruder parametrisation.

This confirms the extraction is genuine and not an artefact of one particular
smoother.

## 3. Peacock / convex-order check (item 3)

Rebuilt the **raw-quote** P1 check from scratch (own parity-based put conversion,
own linear interpolation in `k`, own 400-point kappa grid) for the first BTC pair
(2026-09-25 → 2026-10-30):

- kappa range `[0.515, 1.415]` vs. reported `[0.517, 1.415]`.
- mid: **0/400** violations, worst `+7.576e-04` vs. reported `+7.809e-04`.
- executable (buy-ask/sell-bid): **0/400** violations, worst `+4.061e-04` vs.
  reported `+4.343e-04`.

Small (4th-significant-figure) differences from minor implementation choices, same
conclusion. **Confirmed: zero violations, independently.**

## 4. Chain-decomposed duality LP (item 4)

Wrote a **fully independent** two-marginal martingale-OT LP (own dense constraint
matrices, own `linprog` call, own martingale-drift rows, own cliquet payoff
function) — no import of `p19b_chain.py`'s `two_marginal_mot`/`chain_bound` — run
against the committed SVI marginals for the vol-matched cap (14.17%) cliquet:

| n | my sup | note sup | my inf | note inf |
|---|---|---|---|---|
| 32 | 0.107068 | 0.10706800 | −0.099812 | −0.09981236 |
| 64 | 0.114678 | 0.11467802 | −0.108008 | −0.10800776 |

**Exact matches to the reported precision at both grid sizes**, including leg
attribution. This independently confirms the chain-decomposition machinery, not
just its previously-audited correctness in round 1/3 — it was rebuilt from zero
here and gives the identical numbers on this market's own marginals.

## 5. The historical DVOL backtest (item 5, the round's main deliverable)

Rebuilt `build_panel` **entirely from the raw JSON files**, with no import of
`p19e_backtest.py`, and independently re-derived T0–T2 and T4 for BTC:

- Panel: **1,950** windows, `2021-03-24..2026-07-25` — exact match.
- DVOL mean/sd, `Y` mean/sd, `R` mean/sd — **exact matches** to 5 decimal places.
- T1 wedge `E[R]−E[Y]` = **+0.01433**, own from-scratch Newey–West SE (lag 60) =
  **0.01853**, `t=+0.77` — exact match, including the non-overlapping check
  (n=65, +0.01604, t=+0.81).
- T2 (`ν ≤_cx law(R)`, mean-matched): **0/401** violations, dispersion ratio
  **14.8×**, max slack **0.0568** — exact match. This independently confirms the
  round's strongest claim ("the vacuous side is vacuous historically too").
- T4 (peacock on realised returns, all 5 horizon pairs 7→14→30→60→90→180): my sd
  sequence `.0754/.1063/.1591/.2328/.2832/.3963` and **0/401 violations on every
  pair** — exact match, including the sign of the floating-point tie artefact at
  30→60.

I checked no look-ahead bias directly in the panel logic: `Y_W` uses only the
`dv[W]` value observable at `W`; `S_W`/`S_E` use the prior day's last hourly print
as a 00:00 proxy (correctly, on both ends of the window, consistently); the
ex-post carry convention is explicitly and correctly labelled as using
post-window information (never used for a causal claim); the ex-ante carry
uses only day-`W`'s own funding. Day-count conventions (`τ=30/365`, 365.25-day
years elsewhere) are used consistently. **No look-ahead found.**

The power/bootstrap machinery (§6) was read, not independently re-run in full: the
circular block-bootstrap resamples `R` while holding the regressor `Y`/deciles
fixed — the correct null-hypothesis construction for "no true dependence" — and
the reported `beta_obs=+1.5574`, null sd `1.5847`, `P(|β_null|≥|β_obs|)=33.1%`,
`n_eff=2,183=179 years` all appear verbatim and self-consistently in
`crypto_dvol_power_log.txt`.

**The P/Q distinction (§4.2) is handled honestly.** The note is explicit that the
mean condition is not a theory test and that only the ordering/peacock/pathwise
statements are; this is not blurred anywhere I checked.

## 6. The hedge backtest (item 5, continued)

Ran a **reduced-scale but genuinely independent** rerun (own driver loop; reused
`p19e_hedge`'s LP/dual primitives, already validated indirectly via item 4's
from-scratch LP match) — grid `n=48`, 46 dates on a 42-day stride — and it landed,
coincidentally, on the identical 46-date/6-weekly subsample the note's own H6
diagnostic uses:

| | my rerun | note's H6, n=48, interp |
|---|---|---|
| dual consistency | 1.3e−16 | (reported ~e−16 range) |
| node-level domination | −2.83e−15 | −2.83e−15 |
| worst continuum slack | −0.10738 | −0.107385 |
| mean continuum slack | +0.02497 | +0.024969 |
| violations | 4/46 | 4/46 |
| H3 mean payoff inside band | **True** (+0.00154 in [−0.03227,+0.02908]) | True |

**Essentially an exact match**, and it independently corroborates both H1
(machine-precision node domination) and the specific finding that `n≈48` produces
a handful of continuum-extension violations that are not a failure of the
underlying superhedge theorem (node-level slack stays at machine precision
throughout, exactly as claimed). I did not rerun the full 275-date/`n=96` H1–H5
pipeline (documented ~30 min runtime); the reduced-scale rerun is a genuine,
independent check on the same mechanism, not a rerun of the exact reported numbers.

## 7. Minor issues found and fixed

**One trivial cosmetic bug, fixed directly.** `run_crypto_hedge_grid.py` line 68
printed `"{len(dates)} dates (4-weekly)"`, but `STEP=42` days is 6-weekly (as its
own line-40 comment and the note's §7.6 prose both correctly say). This is a
stale label in one `log()` call only — it does not touch any computed number, and
the note text itself was already correct. Fixed to `"(6-weekly)"`.

No other issues found.

## 8. TODO / credentials scan

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX"` across `p19e_*.py` and
`run_crypto_*.py`: one incidental match, a variable named `todo` in
`run_crypto_hedge.py` (`todo = dates[::STEP]`) — not a marker, a loop variable.
No actual TODO/FIXME/placeholder comments anywhere in the new code.

`grep -rniE "api[_-]?key|secret|token|password|Authorization|Bearer"` across the
new code and all of `data_crypto/*.json`: only the documentation strings stating
that no key/secret/token is used. **No credentials found anywhere**, consistent
with all endpoints being genuinely public and unauthenticated (confirmed by my own
successful unauthenticated live calls above).

## 9. Cross-check of the hardcoded SPX reference block

`run_crypto_bound.py`'s hardcoded `SPX` dict (`sup=0.06681533`, `inf=-0.01245703`,
`bs=0.008741`, `fwd_vols=[0.1226,0.1391,0.1582,0.1699]`, `atm=[...]`, `dtes=[...]`)
was checked line-by-line against round 1's own committed `spx_first_test.md` — every
value matches exactly. No transcription error into this round's comparison
baseline.

## 10. Overclaiming / underclaiming (item 6)

Read the full note end-to-end looking for spin in either direction. Found none.
Specific things checked: the "20.5% vs 19.8% of ceiling" headline is exactly what
the cap-sweep table supports and is correctly caveated as sensitive to the
vol-matching rule (A4); the "central negative result" (§6) is not softened or
inflated — it is stated as a structural fact about the estimator with the exact
arithmetic shown; A1 (BTC's SVI fit is "ten times worse... not flattering") is if
anything self-critical beyond what was necessary; the H3 "2.2σ / 3.1σ inside the
band" claim is correctly flagged as "not a strong test" in the same paragraph it
is reported in. If anything the note under-sells rather than oversells its
positive results (T2, T4, H3).

## Commit / push

Fixed `run_crypto_hedge_grid.py` (cosmetic label only) and added this report.
Committed locally on `applications/problem19-deribit-btc-backtest` and pushed to
origin.
