# Audit #2 — BTC/ETH short-chain (2-leg forward-start) backtest

Auditor #2 of 2, independent of round authorship. Branch
`applications/problem19-btc-shortchain-2leg` verified genuinely new off
`applications/problem19-deribit-btc-backtest` via `git fetch --all && git branch
-a --sort=-committerdate` and `git log --oneline A..B`: 68 commits, 31 files
changed, 20,595 insertions, none shared with any other `applications/problem19-*`
branch. No pre-existing `_audit1.md` exists for this round (only round 1's own,
on the parent branch); this report stands alone as the first fully independent
external audit of the shortchain note.

**VERDICT: CONFIRMED.** Every headline number I attempted to reproduce, I
reproduced — in every case to 8 significant figures or exactly, using code I
wrote myself (not imported from the round's own modules) wherever the task asked
for a fresh rebuild. No bug, overclaim, or look-ahead defect found in the new
material. One of my own re-derivations initially disagreed with the note by
~0.8% (a discount-factor omission in my own code); tracking it down confirmed
the note's number, not a defect in it — recorded in §3 below as a worked example
of the process, not a finding.

## 1. Payoff comparability with the SPX 2-leg precedent

Read `spx_first_test.md` §§8.2b, 8.3 directly. SPX's forward-start call is
`(S(T_2)/S(T_1) − 0.98)⁺` on **leg 2** of a 4-maturity chain (T_1 = 2026-09-18,
27 d; T_2 = 2026-10-16, 55 d), where leg 1 (spot → T_1) is independently shown to
have **exactly zero** width (§8.2b) because T_0 is today's known spot — so leg 2
is a genuine 2-marginal model-free problem with a *quoted, non-degenerate* T_1
marginal, not a payoff struck from a known price. `p19f_shortchain.py`'s
`BTC_SEL2` construction and `two_leg_band`'s `skip_zero_legs=True` reproduce
exactly this shape on a standalone 2-maturity BTC/ETH chain: leg 1 (spot → 33 d)
is the identically-zero leg, leg 2 (33 d → 68 d) is the real 2-marginal problem
with a quoted, non-degenerate 33 d marginal. This is the same object, not a
superficially similar but easier one — confirmed by code architecture as well as
by the text. `SPX_FS` in `p19f_shortchain.py` (`k=0.98, sup=0.0357630,
inf=0.0258356`) matches `spx_first_test.md` line 624 exactly, and the derived
`width/mid = 0.0099273/0.0307993 = 0.3223` matches the reported 32% to the digit.

## 2. Independent rebuild of the chain-decomposed LP

Wrote a fully independent two-marginal martingale-OT LP (own `lil_matrix`
constraint assembly, own row/column/drift blocks, own `linprog` call with the
same fallback to `presolve=False`) — no import of `p19b_chain.two_marginal_mot`
or `chain_bound` — run against the committed SVI marginals (via
`p19f_shortchain.discretise`, which only builds the grid/measure, not the LP) at
the vol-matched strike `k_VM = 0.9341`:

| n | my sup | note sup | my inf | note inf |
|---|---|---|---|---|
| 32 | 0.10781524 | 0.10781524 | 0.07657750 | 0.07657750 |
| 64 | 0.10819400 | 0.10819400 | 0.07563719 | 0.07563719 |
| 128 | 0.10843928 | 0.10843928 | 0.07540751 | 0.07540751 |
| 256 | 0.10868654 | 0.10868654 | 0.07533553 | 0.07533553 |

**Exact matches at every reported grid size**, including the headline n = 256
row (51 s / 30 s to solve on this machine with my less-optimised sparse
assembly — the note's own runtime complaints about this laptop's 7.3 GB RAM are
genuine; I hit the same wall and budgeted around it, see §5). Repeated the same
independent LP for **ETH** and got exact matches at n = 32, 64, 128, 256 against
`shortchain_bound_eth_log.txt` B1 (e.g. n = 256: my `sup = 0.13936489, inf =
0.09589315`, note identical). This is a materially stronger check than a plain
rerun of the committed script: different constraint-matrix construction, same
solver, same answer, on two assets.

## 3. Sanity checks C1–C6 — rebuilt or rerun, one worked example of the process

- **C4 (supermartingale cone collapse):** own inequality-constraint LP (drift
  `≤ 0`) at n = 32 gives `super_sup = 0.1078152373560991` against `mart_sup =
  0.10781523735609909` — diff `1.4e−17`. Confirms attempt 4's collapse theorem
  independently.
- **C3 (leg-1 zero-width):** own LP on the identical payoff moved to leg 1 gives
  `sup = inf = 0.10949880784955725` (gap `0.0`, exactly), and — because a
  single-atom source marginal forces a unique feasible coupling — a **closed-form
  check with no LP at all** (`Σ_j qb_j · payoff(g_j)`) gives the identical value.
  This independently confirms the mathematical reason the note gives for the
  exact-zero result, not just the numerical outcome.
- **C2 (degenerate vanilla, 8/8 inside):** priced the exact 8 quoted strikes the
  note's subsampling produces, from the discretised T_2 marginal, with **no LP
  call** (same forced-plan argument as C3, generalised leg-wise). First attempt
  used `Σ_j qb_j · payoff(g_j·F_2)` and got prices ~0.8% *high* relative to the
  note (e.g. K=67,000 P: mine 1641.31 vs. note's 1628.0) — I had dropped the
  discount factor `D`. Re-adding `× D₂ × F₂` (which the note's own code does at
  line "`px = hi['value'] * sl2['D'] * sl2['F']`") reproduced **all 8 prices and
  all 8 err/half-spread values exactly** (1628.02, 2328.39, 3282.15, 4524.25,
  4803.24, 3660.25, 2775.04, 2105.06; +0.23, +0.39, +0.13, −0.65, −0.41, −0.06,
  −0.02, +0.07; RMSE 0.32 half-spreads — all exact). This is recorded as the
  clearest illustration in this audit that the note's numbers are correct and my
  own first pass, not the note, had the bug.
- **C5 (no-look-ahead, mechanical):** reran the actual committed
  `run_shortchain_c5.py` fresh, unmodified. **Exact match** to the committed log:
  `max|Δsup| = max|Δinf| = max|Δk_t| = max|ΔS_t| = 0.00e+00`, `max|Δpayoff| =
  0.932683`, PASS. Also read the corruption logic directly: it scales `ix[d][0]`
  (index level) only for dates strictly after `S_t`'s own print, leaving
  `S_t`, the funding/carry inputs, and DVOL untouched, and scales `S_W`/`S_E` by
  *different* factors (`e^{0.6}` apart) — so the bound and strike (which depend
  only on DVOL and the untouched forwards) are provably unaffected while the
  realised payoff (which depends on `S_E/S_W`) is provably not. The fix is
  correct by construction, not just by the reported numbers.
- **C6 (grid-refinement of the continuum extension):** wrote a small driver
  reusing `p19f_shortchain.walk_forward` (already independently validated via
  §2's from-scratch LP, since it is the same LP) at the note's **exact** 14-date
  subsample (`step=140`) and **n = 48**, superhedge only, both extensions —
  **exact match on all 8 numbers**: fs-linear 0/14 (worst +0.000253, mean
  +0.008123), cf-linear 1/14 (worst −0.000008, mean +0.014641), fs-pwc 1/14
  (worst −0.009861, mean +0.007488), cf-pwc 0/14 (worst +0.000976, mean
  +0.014082). Did not rerun n = 96/192 (RAM-budget decision, see §5); n = 48 was
  the row most likely to show a difference from round 1's own H6 pattern and it
  reproduces exactly.
- **C1:** not rerun as the official script (it stalled past 9 minutes on this
  machine's ~950 MB free RAM at the time — see §5); superseded by §2's fresh
  from-scratch LP, which reproduces the identical sup/inf at n = 256 and, being a
  correctly-solved LP by construction, carries the same duality guarantee.

## 4. Historical backtest — independent recomputation from the committed records

Loaded `results_crypto/shortchain_backtest_{btc,eth}.json` (the actual
per-date records, not the note's printed summary) and recomputed every §4.2–4.4
/ §5.4 statistic with **my own code**, including my own re-implementation of
`nw_se` (not imported):

| statistic (BTC, n=275) | my recompute | note |
|---|---|---|
| OLS `width = a + b·(DVOL/100)` | `a=0.004014, b=0.058138`, R²=0.97986 | identical |
| `corr(width, DVOL)` | +0.98988 | +0.9899 |
| mean width / sup / inf / payoff | 0.039770 / 0.128501 / 0.088731 / 0.118822 | identical |
| mean `width/|mid|` | 0.368883 | 0.368883 |
| NW se (lag 17), `σ` below sup, `σ` above inf | 0.016111 / **0.6008** / 1.8678 | 0.016111 / 0.60 / 1.87 |
| `sup`/realised mean | 1.08146× | 1.08× |
| quintile mean widths | 0.026714/0.033200/0.037142/0.045108/0.056685 | identical |

and the same for ETH (n=138): mean width 0.048887, mean `width/|mid|` 0.369620,
mean sup +0.157562, mean payoff +0.152684, NW se (lag 8) 0.019324, **0.2524 σ**
below sup, sup/mean 1.0319× — all matching the note's §5.4 table exactly. I also
independently reproduced §4.1b's harness-equivalence claim by pulling the `cf_*`
columns straight from the committed JSON: mean width 0.063888, mean sup
+0.030278, mean inf −0.033610, mean payoff +0.003644, mean slack +0.038234 — an
exact, digit-for-digit match to round 1's own §7 published figures, which is the
strongest evidence available that the `walk_forward` refactor introduced no
regression.

**Look-ahead check.** Read `p19f_shortchain.walk_forward`'s index arithmetic
(`S_t = ix[ds[i−1]]`, `S_W = ix[ds[i+h1−1]]`, `S_E = ix[ds[i+h2−1]]`, strike from
`dv[d]` alone) against `p19e_backtest.build_panel`'s already-audited convention
(`j = i + horizon − 1`) — identical indexing pattern, correctly reused. Combined
with the exact harness-equivalence reproduction above (which would not survive a
silent indexing bug) and the mechanical C5 test (§3), I found no look-ahead in
the panel.

**DVOL-vs-width relationship** (task item 3's specific question): genuinely
confirmed, not asserted — R² = 0.980 on BTC and 0.983 on ETH, independently
recomputed from the raw per-date records, and the *relative* width is flat
(0.362–0.379 across BTC quintiles, 0.364–0.378 across ETH ones) exactly as
claimed.

## 5. Compute-budget decisions, stated plainly

Free RAM on this machine was ≈950 MB partway through the audit. A first attempt
to run the full official `run_shortchain_checks.py` timed out at 9m40s with
**zero output** past the C1 header — not a hang, as isolating the n=256 LP alone
in my own (less efficient) sparse assembly showed it genuinely takes 30–55 s per
solve here, and the official script does four such solves inside C1 alone before
reaching C2–C6. Given that, I prioritised: (a) a full from-scratch LP rebuild at
every reported grid size on **both** assets (§2, the task's explicit ask), (b) a
fresh, unmodified rerun of the cheap, decisive C5 script, (c) a scoped rerun of
C6 at its cheapest grid size (n=48) on the note's exact date subsample rather
than the full n∈{48,96,192} sweep, and (d) closed-form/no-LP recomputation of
C2/C3/C4's economics rather than reproducing their exact LP call sequence. I did
not re-solve all 275+138 backtest LPs from scratch (infeasible in this budget);
instead I recomputed every reported *statistic* from the committed per-date
*records*, which independently exercises the aggregation, NW-SE, and regression
code the note's numbers actually depend on.

## 6. Practical-usability claim (§3) — checked against the raw quote file

Recomputed `spread_stats`' inputs with my own filtering loop over
`sl2["quotes"]` (own `κ ∈ [0.85,1.15]` filter, own median/relative-spread
formulas): BTC n=23 quotes, median spread 0.10000% of spot, median relative
spread 2.5316% — **exact match** to B4. ETH n=14 quotes, median spread 0.1250%,
median relative spread 2.0340% — exact match to §5.3. Both `33.4×` / `14.3×`
(BTC) and `34.8×` / `18.2×` (ETH) multiples recompute exactly from these and my
own independently-confirmed band widths. The "both multiples are **lower**
bounds" caveat (§3.1/A2 — a desk quotes an exotic wider than a listed vanilla) is
correctly stated and not laundered into a stronger claim anywhere I checked; the
"practically usable" headline verdict ("known to within fourteen market
spreads... not a sentence a market maker can quote") is not overclaimed — if
anything the model-risk framing that *is* offered as usable ("±18% of itself and
still consistent with every quoted option") is the more modest, defensible
reading, and the note is explicit that it is a different claim from a tradeable
price.

## 7. Calendar-density table (§3.4) — arithmetic and one anchor row

The committed `shortchain_calendar_btc.json` rows were checked arithmetically
(band÷spread, `w/mid`÷relative-spread) and reproduce the printed table exactly.
The 35-day (anchor) row's `sup/inf` at the sweep's coarse-multistart, n=192
(0.10858181810404365 / 0.07535427642716767) is **bit-identical** to §2's own
full-multistart n=192 row from `shortchain_bound_btc_log.txt` B1
(0.10858182/0.07535428) — i.e., for *this* maturity pair the coarse and full
fitters land on the same optimum to 8 significant figures, and the whole 0.37%
gap E3 reports against the note's **n=256** headline number is attributable to
grid resolution, not fitter coarseness. This is a *stronger* form of E3's own
claim ("the coarse fitter is not driving anything here") than the note states,
not a contradiction of it. The step-function spread-schedule claim (0.04–0.05%
of spot for the three shortest-DTE T₂ legs, 0.10% for the three longest) matches
the six rows' `mkt_spread` column exactly once read as a function of the T₂
option's own days-to-expiry (2, 3, 5 vs. 19, 33, 68), which is what the prose
describes.

## 8. Overclaiming / underclaiming

Read the note end to end (twice) for spin. None found in either direction. The
"0.60 σ" measure-free result is explicitly flagged as "not comfortable" in the
same breath it is reported as a pass; the C1 dynamic-position warning (`Δ ∈ [0,
+72]`) is stated as a genuine deployment problem that "cuts against" the round's
own positive framing, in the same section that reports the positive framing; the
calendar-density §3.4 explicitly calls its own initially-attractive relative-terms
reading "a mirage" and explains why before a reader could be misled by the
headline ratio. If anything the note is, like round 1's, mildly self-critical
beyond what strict accuracy requires (e.g., A7b volunteers a real practical
objection to the very structure the note is otherwise arguing for).

## 9. TODO / credential scan

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX"` across `p19f_*.py` and
`run_shortchain_*.py`: one incidental match, a variable named `todo` in
`p19f_shortchain.walk_forward` (`todo = dates[::step]`) — a loop variable, not a
marker, same pattern round 1's audit noted for its own code.
`grep -rniE "api[_-]?key|secret|token|password|Authorization|Bearer"` across
every file changed on this branch (31 files): the only hit is the note's own
prose stating that no credential is used. No credentials found anywhere.

## 10. Issues found

None that required a fix. No bug, no overclaim, no look-ahead defect, no
reproduction failure. The one discrepancy encountered during the audit (§3's C2
price mismatch) was traced to my own omitted discount factor, not the note.

## Commit / push

No code or note changes were needed. Added this report only. Committed locally
on `applications/problem19-btc-shortchain-2leg` and pushed to origin.
