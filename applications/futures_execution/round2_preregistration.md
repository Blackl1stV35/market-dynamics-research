# Round-2 pre-registration addendum — real per-contract curve data

*2026-08-04. This is an ADDENDUM to `preregistration.md`, not a replacement. Hypotheses
H1–H4, statistics T1–T4, the placebo-null construction, the null-validation gate and the
decision rule are **carried over verbatim**; this document records only (i) the new data,
(ii) the substitution of the real calendar-spread basis for the cash-basis proxy, and
(iii) the event calendar and window offsets that substitution forces.*

*Written AFTER data acquisition and QC (coverage, spot-checks against public settlements,
last-trading-day validation, spread level/SD — all in `data/futures/eia_nymex/README.md`
and `qc_report.json`) and BEFORE computing any event-window statistic, any placebo
distribution, or any test result. Committed before `round2_analysis.py` was written.*

## 1. Why round 2 exists

`attempt1.md` obtained NO VALID TEST: Yahoo's continuous series splices AT EXPIRY (inside
the measurement window) and `GC=F` tracked the illiquid spot-month contract. §5 of that
document names the prerequisite: *"per-contract daily settlements for front+second month
spanning ≥ 30 rolls … if any free/cheap source of the calendar spread itself emerges, the
whole design in `preregistration.md` transfers verbatim with b := calendar spread and no
splice problem."* That source was found (EIA's republication of NYMEX settlements, see
data README). This addendum executes that stated transfer.

## 2. Data substitution

- **Instruments:** CL (WTI crude), HO (NY Harbor ULSD), RB (RBOB gasoline), NG (Henry Hub
  natural gas) — four NYMEX contracts, all GSCI/BCOM constituents, all rolling monthly.
  1418 roll events total, 1985/1994/2005/1994 → 2024-04-05.
- **Observable:** `b_t := c2_t − c1_t`, the dollar calendar spread between the
  second-nearest and nearest contract settlements. This **replaces** the cash basis
  `log F_t − log S_t` of `preregistration.md` §2. Rationale: (a) it is built from two
  genuinely separate, simultaneously trading contracts, which is what the theory's
  "unwind the front, establish the next" flow actually trades; (b) it removes the cash
  proxy (`^GSPC`, `10×GLD`), removes the synchronicity problem and removes the expense-
  drift caveat; (c) logs are unusable (CL c1 was negative on 2020-04-20).
- **Splice handling replaces the censor rule.** `preregistration.md` §4's "drop the
  largest |Δb| inside zone Z" heuristic existed *only* because the vendor's splice date
  was unknown. Here it is known exactly: `Δb` on any `is_handover` day is set to NaN, and
  any window containing a NaN makes that event infeasible (dropped and counted). This is
  strictly cleaner and is applied identically to real and placebo anchors.
- **Scale (unchanged in spirit):** `s_e = sqrt(nanmean(Δb²))` over the 60 trading days
  ending 15 trading days before the first day of W; ≥ 45 finite changes required.
  `z^W_e = ΣΔb(W)/(s_e√k_W)`, `z^P_e = ΣΔb(P)/(s_e√k_P)`, winsorized at |z| ≤ 6.

## 3. Event calendar (public, computable in advance, fixed here)

Two anchor calendars are pre-registered. **A1 is primary.**

**A1 — index roll ("the Goldman roll"), PRIMARY.** Anchor = trading-day-of-month 5 on the
instrument's own calendar.
- `W` = Δb on trading-days-of-month **5,6,7,8,9** (k_W = 5)
- `P` = Δb on trading-days-of-month **10,11,12,13,14** (k_P = 5)

Justification, fixed from public prior knowledge and not from this dataset: the S&P GSCI
rolls front-month positions on business days 5–9 of each month and the Bloomberg
Commodity Index on business days 6–10. This is the canonical *public, scheduled,
deadline-bounded, common-window* forced unwind — the closest real-world instance of the
N-player forced-liquidation configuration that exists. All four instruments are index
constituents and in every month the index rolls exactly the c1→c2 pair this dataset
measures.

**A2 — expiry, SECONDARY.** Anchor A = the front contract's last trading day.
- `W` = Δb at offsets {A−6, A−5, A−4} (k = 3)
- `P` = Δb at offsets {A−3, A−2, A−1} (k = 3)

Both windows lie strictly before the handover, so a single contract pair throughout. This
is the direct transfer of `preregistration.md` §4's ES spec (3-day build, adjacent post
window) into a splice-free setting. It carries a caveat A1 does not: it is *adjacent to*
expiry, and the round-1 exploratory §4 note about end-pinning bias applies in weakened
form, so A2 cannot upgrade a verdict on its own.

Events require the full `[W ∪ P]` span plus the 75-day standardization history to be
available and finite; failures are dropped and counted.

## 4. Statistics (verbatim from `preregistration.md` §5, pooled version primary)

- **T1 (primary, H1):** `S1 = mean_e[z^W_e · z^P_e]`, predicted more negative than
  placebo. One-sided placebo p.
- **T2 (secondary, H2):** `S2 = mean_e[z^P_e]`, predicted negative. One-sided.
  Directional bookkeeping: index rollers are net long the front, so they **sell c1 and buy
  c2** ⇒ the spread `b = c2 − c1` is pushed **up** during W and decays in P. `mean z^W > 0`
  is therefore the expected sign and is reported descriptively (not as a test).
- **T3 (secondary, H3):** `S3 = S1(early) − S1(late)`, split at the **median event date**
  per instrument, predicted negative. Fixed-date splits at 2010-01-01 (the literature's
  date for index-roll erosion) and 2016-01-01 (round-1's split) reported as robustness.
- **T4 (conditional, H4):** run only if the pooled A1 test rejects (T1 or T2 at 0.025).
  OLS of `log|ΣΔb(P)|` (de-standardized) on `log SIZE_e`; `SIZE_e` = CFTC disaggregated
  COT **swap-dealer gross long** positions in that instrument on the last report date
  before trading-day-of-month 5, divided by its trailing 52-week mean (free CFTC data,
  2006-06 onward; earlier events dropped and counted). Event-resample bootstrap CI (4000).
  ζ ≈ 1 ⇒ linear / flow-pinning / LQ; ζ ≈ 0.5 ⇒ square-root law. A CI covering both is
  AMBIGUOUS.

**Primary unit of inference is POOLED across the four instruments.** Each placebo
replication uses the *same* anchor dates for all four instruments, so the null preserves
volatility clustering (real series, resampled dates) **and** the strong cross-instrument
dependence between energy calendar spreads. Per-instrument statistics are secondary.

## 5. Null

**Placebo-date null**, R = 4000, identical machinery. Anchors drawn uniformly without
replacement from the eligible pool (all positions with finite event statistics), ≥ 15
trading days apart. Unlike round 1, days near real anchors are *not* excluded: real
anchors recur every month, so such an exclusion is infeasible here. The consequence is
that placebo windows can partially overlap real roll windows, which dilutes a real effect
into the null and makes the test **conservative**, not anti-conservative.

**Complementary calendar-phase null (A1 only, reported alongside):** recompute S1 and S2
with the anchor at trading-day-of-month `j` for every `j ∈ {1,…,16}`; report the rank of
`j = 5`. Exact phase-permutation p = rank/16. This is the direct guard against
window cherry-picking: if trading-day-5 is not special among all phases, no claim.

**Null-validation gate (verbatim, must PASS before any real number is computed):** 300
synthetic AR(1)+GARCH(1,1)-t5 spread series per instrument, AR coefficient and
unconditional variance matched to the real spread, α = 0.08, β = 0.90; real anchor
calendar; full T1 pipeline at R = 500. PASS iff the empirical rejection rate at nominal
5% lies in [2%, 9%].

## 6. Multiplicity and decision rule

Confirmatory claims come from anchor A1 only. Two primary statistics there (T1, T2) ⇒
Bonferroni threshold **0.025**.

- **CONFIRMING:** pooled A1 T1 p < 0.025, T2 sign negative, and the same-signed effect
  present in ≥ 3 of the 4 instruments, and the phase-null puts j = 5 in the extreme
  2/16 of phases.
- **REFUTING:** pooled A1 T1 p > 0.20 and |S1_real − placebo mean| < 0.5 placebo SD.
- **AMBIGUOUS:** anything else.

## 7. Economic gate (new; required before the word "implementable" is used)

If and only if the statistical verdict is CONFIRMING, the effect is translated into the
P&L of the literally implied trade, pre-registered here:

- **Leg R ("ride the reversion"):** short 1 calendar spread (short c2, long c1) at the
  settlement of trading-day-of-month 9; cover at the settlement of trading-day-of-month 14.
  P&L per spread = `−(b_{bd14} − b_{bd9}) × multiplier`.
- **Leg F ("front-run the roll"):** long 1 calendar spread at the settlement of
  trading-day-of-month 4; unwind at the settlement of trading-day-of-month 9.
  P&L per spread = `+(b_{bd9} − b_{bd4}) × multiplier`.

Multipliers: CL 1000 bbl, HO 42000 gal, RB 42000 gal, NG 10000 MMBtu.

Cost assumptions, fixed now: a calendar spread is **two legs**, and entering and exiting
is **four fills**.
- *Professional / exchange-member-ish:* $1.00 commission+fee per leg-fill and 0.25 tick
  slippage per leg-fill ⇒ CL $4 + 4×0.25×$10 = **$14 per spread round trip**;
  NG $4 + 4×0.25×$10 = **$14**; HO/RB $4 + 4×0.25×$4.20 = **$8.20**.
- *Retail:* $2.50 per leg-fill and 1 full tick slippage per leg-fill ⇒ CL/NG
  $10 + 4×$10 = **$50**; HO/RB $10 + 4×$4.20 = **$26.80**.
(Spread orders often fill better than two outrights; these are deliberately not optimistic.)

Reported: mean and median per-event net P&L at both cost levels, hit rate, and a 4000-
sample event-bootstrap CI on the net mean. **"Implementable edge" requires the net-of-cost
mean to be positive with a bootstrap CI excluding zero at the professional cost level**;
whether it also survives retail costs is reported separately. Anything less is reported as
a statistical effect that is not an implementable edge.

## 8. What outcomes mean

Unchanged from `preregistration.md` §6 final paragraph: the theorems are proven
mathematics and are not at stake. This tests whether the futures-roll *application* has
observable content — now on data that can actually carry the answer. All computed numbers
are reported regardless of outcome; robustness variants are labeled and cannot upgrade the
primary verdict.
