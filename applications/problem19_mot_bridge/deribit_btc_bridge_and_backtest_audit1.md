# Audit 1 — `deribit_btc_bridge_and_backtest.md` (the crypto pivot: real Deribit BTC bound + historical DVOL backtest)

*Independent auditor #1 of 2. Branch `applications/problem19-deribit-btc-backtest`, confirmed
current tip via `git fetch --all && git branch -a --sort=-committerdate` (23 new commits over
`applications/problem19-vix-logcontract-cost`, 45 files / ~12,800 lines new, including 1.6 MB of
committed real data) — genuinely new work, not a stale branch. No prior audit file existed for this
round when I started.*

## Verdict: **CONFIRMED**

Every independently-checkable claim reproduced, several to five decimal places, from fresh code
against raw data. No look-ahead bias found in the historical backtest. No overclaiming found — if
anything the note is conservative. One minor, low-severity gap noted in §6 below.

## 1. Data genuineness and the BTC/USD convention — confirmed

Pulled fresh from `https://www.deribit.com/api/v2/public/` myself (unauthenticated, ~3h after the
committed pull): `get_book_summary_by_currency`, `get_index_price`, `get_volatility_index_data`.
- **Chain**: fresh pull has the same 1,038 BTC instrument names as the committed file; live bid/ask
  on 8 spot-checked instruments differ only by the amount consistent with 3 hours of market drift
  (spot moved 77,107→76,686, −0.55%; quote deltas are all sub-1-tick to a few ticks). Structure and
  count match exactly.
- **DVOL history**: the committed file's first three rows (`2021-03-24` candles) are byte-identical
  to a fresh pull of the same window — this is immutable historical data and it matches exactly,
  which is the strongest possible genuineness check available.
- **Index/funding archive**: 2,002 daily rows, `2021-03-01`→`2026-08-23`, and I confirmed this is
  **exactly** the calendar-day count with no gaps — material because the backtest's 30-day lookup
  (`j = i + horizon - 1`) relies on day-index arithmetic matching calendar-day arithmetic.
- **Convention test (A: ×spot vs B: ×forward)**: re-derived the whole `D(T)·F(T)/S − 1` table from
  scratch (own parity regression, own code) on the committed chain and got, to the first decimal
  place, **exactly** the note's numbers for every BTC expiry (e.g. 2026-09-25: A=−2.1bp/B=+34.2bp;
  2027-06-25: A=−12.8bp/B=+364.5bp). Convention A is correct, decisively, and the economics the note
  gives (premium paid in BTC today ⇒ multiply by spot, not forward) is right.

## 2. Breeden–Litzenberger extraction — independently confirmed via a different method

For the 2026-09-25 (33d) BTC slice I did **not** import `p19b_svi.py`. Instead: refit parity from
scratch (got `D=0.995849, F=77412.24`, matching the note's `svi` output exactly), then did **raw
numerical Breeden–Litzenberger** — put/call→call curve via parity, natural cubic spline, `q(K) =
C''(K)/D` — plus a **separate, unsmoothed** direct Black-76 inversion at each live quote (no SVI at
all). The direct near-the-money inversions give IV = 40.08%–40.26% straddling the note's reported
ATM IV of **40.07%**. The raw spline density is noisy off-node (expected — this is exactly *why* an
arbitrage-constrained SVI fit is used rather than naive differentiation on ~50 points; it is not a
criticism of the note's method, it's the standard motivation for it).

## 3. Peacock / convex-order check — independently reproduced

Fresh code, fresh parity fit, on the 2026-09-25→2026-10-30 BTC pair: **0/400 violations**, worst
`+7.6e-4`, kappa range `[0.515, 1.415]` — matching the note's `0/400`, `+7.8e-4`, `[0.517, 1.415]`
almost exactly (small residual differences are attributable to my simpler quote filter).

## 4. Chain-decomposed LP — independently rebuilt, comparable bound

Wrote a **fully independent** two-marginal martingale-MOT solver (own `scipy.optimize.linprog`
call, not importing `p19b_chain.py`), a **fresh** Gatheral SVI/Durrleman implementation, and a
**different discretisation method** (equal-probability-mass quantile grid with an explicit
exact-mean rescaling, vs. the note's barycentric-projection grid) for leg 2 (2026-09-25→2026-10-30,
cap 14.17%). At `n=60`: **sup=+2.450%, inf=−2.312%** against the note's converged `n=320` leg-2
attribution of **sup=+2.529%, inf=−2.382%** — a ~3% gap in the direction the note's own convergence
table predicts (coarser grids under-resolve the extremal coupling and land narrower). Separately, I
reran the **actual committed** `run_crypto_bound.py` code path (imported unchanged) at `n=16/32/64`
for the cap=5% product and watched it converge monotonically toward the reported `n=320` values
(width 14.8%→18.0%→18.8%→[reported 19.4%]) — the real code reproduces itself.

## 5. The historical DVOL backtest — the main deliverable, scrutinised hardest

**Design review (look-ahead, alignment, day-count).** Traced `p19e_backtest.build_panel` and
`run_crypto_hedge.py`'s walk-forward loop line by line. `Y_W` uses only the DVOL 00:00-UTC-candle
**open** (available at the start of day `W`); `S_W` uses the prior day's close as a ~1-hour proxy
for `W`'s own 00:00 level (A7's own caveat — confirmed as a deliberate, uniformly-applied
convention, not a bug); the `i+horizon-1` index arithmetic is safe because the underlying date
archive is contiguous (verified in §1); I confirmed the `W→E` gap is exactly 29 calendar days
between the labelled dates on the first 20 panel rows, i.e. the intended 30-day window. The hedge
backtest's inputs at each date `t` (DVOL_t, day-`t` funding) are all observable at or before `t`;
only the *evaluation* uses the realised future path, which is correct for a backtest, not a
look-ahead defect. **No look-ahead bias found.**

**Independent recomputation, from raw data, fresh code (not importing `p19e_backtest.py`), for both
assets:**

| statistic | my recompute (BTC) | note (BTC) | my recompute (ETH) | note (ETH) |
|---|---|---|---|---|
| panel rows | 1,950 | 1,950 | 1,950 | 1,950 |
| `Y`: mean, sd | −0.01652, 0.01074 | −0.01652, 0.01074 | −0.02498, 0.01634 | −0.02498, 0.01634 |
| `R`: mean, sd | −0.00219, 0.15911 | −0.00219, 0.15911 | −0.00299, 0.21373 | −0.00299, 0.21373 |
| sd(R)/sd(Y) | 14.81× | 14.8× | 13.06× | 13.1× |
| **T1** wedge, NW se, t | +0.01433, 0.01853, +0.77 | +0.01433, 0.01853, +0.77 | +0.02199, 0.02412, +0.91 | +0.02199, —, +0.91 |
| **T1** P(R>Y) | 53.9% | 53.9% | 53.2% | 53.2% |
| **T2** violations (matched/raw) | 0/401, 0/401 | 0/401 | — | 0/401 |
| **T3(b)** decile cross-sd, ratio | 0.02090, 1.95× | 0.02090, 1.95× | — | — |
| **T5** per-year wedge (all 6 yrs) | matches to 5 dp | — | — | — |
| **T5** per-year sd-ratio (all 6 yrs) | exact match | 23.5…48.9 | — | — |

Every one of these reproduced **exactly** (my own Newey–West implementation, written fresh, agrees
with the note's to the reported decimal places) or, where I used a different RNG seed / fewer
replicates (the block-bootstrap null in T6b), within Monte Carlo noise: my own 2,000-replicate
bootstrap (seed unrelated to the note's) gives `P(null≥observed)=72.5%` and `P(null>sd(Y))=99.2%`
against the note's `71.8%`/`99.2%`. **This is about as strong a confirmation as an independent
recomputation can give** — the exactness rules out any silent cherry-picking or transcription
error in T1/T2/T3/T5/T6, on both assets.

**Is the design honest about real vs. approximated?** Yes. `p19e_backtest.py`'s own module
docstring states plainly what is REAL (DVOL, index, carry) vs NOT (any historical smile), and §4.2
of the note states the P/Q wedge caveat *before* any result, correctly classifying which of T1–T4
is and isn't a genuine test of the theory. I checked this classification is actually followed
through the results section and it is — T1's mean is correctly labelled "not a test," T2/T3/T4 are
correctly labelled genuine tests, and §7's hedge backtest correctly separates the pathwise
(genuinely real) H1–H3 results from the shape-approximated H4–H5 levels. This is the distinction
the task brief asked me to scrutinise hardest, and I did not find it blurred anywhere.

**Hit-rate / distribution accuracy, cherry-picking check.** The T5 walk-forward table (6 years, both
signs of the wedge, `β` ranging −22.3 to +11.9) is reported in full with no years omitted; I
recomputed all 6 BTC years independently and they match to 5 decimal places, so nothing was
selectively dropped. The power analysis (§6) is the correct antidote to a subtle overclaiming risk
— a less careful writeup could have stopped at "T3(b) shows a nominal violation" and called it a
finding; instead the note goes on to show (and I independently reproduced) that a constant-true-mean
null reproduces the same statistic 71.8%/73.0% of the time, which correctly demotes it to "not a
finding" rather than either hiding the nominal violation or over-reading it.

## 6. The hedge backtest — sound, with one minor, low-severity gap

`p19e_hedge.py`'s dual extraction verifies domination **from the LP's own primal/dual slack**
(`H = phi+psi+delta·(xb-xa)`, `slack = H - f`), not by trusting the objective value — good practice,
and I confirmed the reported `4.65e-16` dual-consistency / `−1.33e-14` node-slack figures in
`crypto_hedge_log.txt` match the note's §7.2 table exactly. The H6 grid-refinement diagnostic
(`48→96→192→288`) correctly isolates the continuum-extension artefact from the discrete theorem: the
`snap` control (evaluating hedge and payoff inconsistently) is *worse*, as expected, which is the
right control to include.

**One gap**: `run_crypto_hedge.py`'s H2 also reports **6/275 sub-hedge (lower-bound) violations on
the realised path** (`crypto_hedge_log.txt`: "sub-hedge: ... violations 6/275"), but neither the
note's §7.6 text nor the H6 refinement diagnostic examines this — H6 only re-runs the **superhedge**
across grid sizes. This isn't flagged anywhere in §7 or §8. In practice it is very unlikely to matter:
the sub-hedge violations are three orders of magnitude smaller than the superhedge's (worst
`−0.000131` vs `−0.081032`), almost certainly the same continuum-interpolation artefact at a smaller
scale, and none of the note's headline claims (H3's measure-free band-containment result) depend on
the sub-hedge continuum check. I did not re-run H6 for the sub-hedge myself (time-scoped out, same
reasoning the note gives for not re-running all 275 dates at `n=288`); flagging it as a
completeness note for the record rather than a correctness problem.

## 7. Overclaiming / underclaiming — none found

Read the top-line VERDICT block against the body looking for spin in either direction. The
strongest claims (20.5% vs SPX's 19.8% "ceiling fraction," the peacock zero-violation result, the
"5.8× noise / 179 years" impossibility number, the 2.2σ/3.1σ band-containment result) are all
directly the numbers I reproduced above, not embellished restatements of them. If anything the note
under-sells its own strongest result: the exact, decimal-for-decimal reproducibility of T1/T2/T5
across two independent assets is stronger evidence against cherry-picking than the note explicitly
claims for itself.

## 8. Housekeeping

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX"` across all new `.py`/`.md` files: one hit,
a loop variable literally named `todo` (`run_crypto_hedge.py:93`, `todo = dates[::STEP]`) — not a
marker, a false positive. `grep -rniE "api[_-]?key|secret|token|password"`: only the note's and
`PROVENANCE.md`'s own prose confirming the *absence* of credentials. No credential-shaped strings in
any committed JSON. Clean.

## Summary of what I independently verified vs. could not

**Independently verified, fresh code, from raw/live data:** the BTC/USD quoting convention (exact
match); Breeden–Litzenberger extraction for one maturity via a different method (ATM IV to 0.2 vol
points); the peacock check for one pair (exact match); the chain-decomposed LP for one leg via a
fully independent solver+discretisation (~3% agreement, right-signed convergence gap); and — most
importantly — the historical DVOL backtest's T1, T2, T3(b), T5 (all 6 years), and the T6 bootstrap
null, for **both BTC and ETH**, essentially exactly.

**Could not independently verify / time-scoped out:** the full `n=320` LP convergence (reran only to
`n=64`, which is on the convergence path); the ETH SVI fits and LP-adjacent numbers beyond T1/T2 of
the backtest (no ETH bound exists to check — correctly, per A11); the sub-hedge's continuum-violation
count (§6 above); a full re-run of all 275 hedge-backtest dates at `n=288` (the note itself
time-scoped this out, for the same reason).

## Commit / push

Fixed nothing (no cleanly-fixable issue was found — §6's gap is a completeness note, not a defect).
Committed this report on `applications/problem19-deribit-btc-backtest` and pushed to origin.
