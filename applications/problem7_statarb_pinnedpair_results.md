# Results — round 4, the hedge-ratio theorem on a **structurally pinned** `β₀`

*Branch `applications/problem7-statarb-pinnedpair`. Pre-registration:
`applications/problem7_statarb_pinnedpair_preregistration.md` (frozen at `c56b925`).
This document records the outcome — **NOT RUN**, decided at the pre-freeze power-check stage
before any held-out quantity existed — and its **adversarial verification**, completed
2026-08-11 after a session crash interrupted the first pass.*

---

> ## VERDICT, STATED FIRST
>
> **The round's outcome: NOT RUN.** Both frozen NOT-RUN clauses of §9.4 fired on pre-freeze
> evidence: clause 1 (a panel of ≥ 3 structurally pinned, Model-M-faithful pairs at a ≥ 50 %
> simulated gate pass rate) delivered **one** pair, and clause 2 (pre-freeze power of the signed
> primary ≥ 0.80) measured **0.326**. No real held-out number of any kind was computed.
>
> **The verification's verdict on that outcome: CONFIRMED, with one DOWNGRADE and five
> corrections.**
>
> * **CONFIRMED** — the data are real, the screening record reproduces from raw bars under
>   independently written code, there is no look-ahead of any kind, the simulation-based power
>   check reproduces under a from-scratch reimplementation with a different seed and a different
>   Dickey–Fuller algorithm, and **the NOT-RUN verdict is robust**: no admissible design choice
>   available to this round would have let the test run.
> * **DOWNGRADE** — the pre-registration presents clause 2 (the primary statistic's power) as *"a
>   second, independent pre-freeze failure"*. It is **not independent and not structural**. It is
>   an artefact of evaluating the power at one arbitrary training span, `T = 504`. Swept over
>   `T`, the pooled power **rises to 0.889 at `T = 126`**, above the 0.80 bar. Clause 2 alone
>   would not have stopped the round.
> * **…but the verdict survives the downgrade, and the reason is a new measured fact.** Clause 1
>   and clause 2 move in **opposite** directions in `T`, and they must be satisfied at the *same*
>   `T`. Measured jointly on the same panel, **no `T` in `{126, 252, 504, 756, 1008, 1512}`
>   satisfies both.** The `T` that buys the power (126) gives a gate pass rate of 0.000–0.117;
>   the `T` that gives a gate pass rate of 1.000 (1 008) gives power 0.167. And the relaxation
>   the round refused in writing does not rescue it either: relaxing Model-M fidelity to
>   noise ≤ 25 % satisfies clause 1 at `T = 1 008` with a symbol-disjoint panel of four — and is
>   then **NOT RUN on clause 2 instead**, at power 0.167. NOT RUN is therefore correct on a
>   **stronger** basis than the round claimed: one binding trade-off, not two independent
>   failures, and no escape route on either side of it.
>
> **The four-round bottom line, stated plainly.** After four pre-registered applied rounds the
> hedge-ratio theorem has been **confirmed on data zero times, refuted zero times, and actually
> tested zero times.** Rounds 1 and 2 could not test it (no estimated hedge ratio existed in
> either). Round 3 was the first that could, and its primary did not run. Round 4 removed round
> 3's stated obstruction completely — and stopped one stage earlier, before the freeze.
> **No live, implementable edge is supported by any part of the programme, not even partially.**
> Rounds 3 and 4 computed **no PnL number at all**, by design and in advance; rounds 1 and 2's
> were negative or unusable.

---

## 0. What was run, and what was not

| stage | status |
|---|---|
| universe rule frozen pre-fetch, 39 pairs enumerated in two families | ran |
| data acquisition + QC (72 tickers, Yahoo `v8/finance/chart`) | ran |
| screening on the chronologically **first 40 %** of each pair's post-2010 common history | ran, 32 pairs |
| measured cost model (Corwin–Schultz / Roll / Abdi–Ranaldo + SEC/FINRA fees) | ran |
| noise-corrected `κ_∞` decomposition | ran |
| **pre-freeze power check (A): the gate's calibration curve in `Θ` and in `n`** | ran |
| **pre-freeze power check (B): per-pair gate at `κ_∞` over the real anchor geometry** | ran |
| **pre-freeze power of the signed primary `B̂`** | ran |
| §9.4 NOT-RUN clauses evaluated | **fired — clauses 1 and 2** |
| any statistic on held-out data | **never computed** |
| P1–P5, nulls N1–N5, V6, panel formation | **never reached** |
| PnL, the rate arm (v), the path arm (vi) | **declared NOT RUN in advance (§5.4); no PnL number exists** |

No script in `applications/problem7_statarb_pinnedpair/` indexes past the screening split. That
is verified, not asserted — §3 below.

---

## 1. How the verification was done

Three scripts, none of which imports anything from
`applications/problem7_statarb_pinnedpair/*.py`:

| script | what it does |
|---|---|
| `research/problem7_statarb/p7_pp_verify_audit.py` | arithmetic audit: independent rebuild of every screened pair from the raw `.npz` bars (own Corwin–Schultz, Roll, Abdi–Ranaldo, AR(1) MLE, `a*(c)` by `brentq` on the Dawson form, own reversal counter, own `κ_h` ladder); re-evaluation of both decision clauses straight from the committed JSONs; universe bookkeeping; look-ahead scan |
| `research/problem7_statarb/p7_pp_verify_sim.py` | simulation: ground truth for the `κ_∞` estimator (S1); an independent calibration curve with a **plain per-window OLS** Dickey–Fuller and seed `77712026` (S2); an independent per-pair gate (S3); the **`T`-sweep the round did not do** (S4); a direct numerical test of the errors-in-variables claim (S5) |
| `research/problem7_statarb/p7_pp_verify_close.py` | the closing pass (this session): data authenticity against public closes (A); a genuinely independent recomputation via statsmodels OLS and FFT autocovariance (B); **an empirical test of the structural pin itself** (C); the EIV/endogeneity ratio at every pair's measured parameters (D); high-`R` re-runs of every near-boundary gate cell (E); **the joint `(T)` frontier** (F); a non-tautology check of the primary (G); the `κ_∞` bias at each pair's own geometry and the bias-corrected frontier (H); an AST-based look-ahead/seed rescan (I) |

Raw output: `applications/problem7_statarb_pinnedpair/results/verify_audit.json`,
`verify_sim.json`, `verify_focus.json`, `verify_close.json`.

---

## 2. Are the data and the measured `κ` real?

**The bars are real prices.** Spot checks of the committed `.npz` bars against publicly known
US closes: SPY 2020-01-02 = 324.87 ✓, SPY 2024-01-02 = 472.65 ✓, BRK-B 2020-01-02 = 228.39 ✓,
GOOGL 2020-01-02 = 68.434 ✓ (post-20:1-split adjusted), GLD = 143.95 ✓, QQQ = 216.16 ✓; worst
relative error over seven checks **8.8e−4**, and that one is my reference value's precision, not
the file's.

**The screening record reproduces exactly.** The part-1 audit rebuilt all **32** screened pairs
from raw bars — `s`, `c_T1`, `c_T2`, `β̂`, `κ_h21`, `κ_∞`, noise share, ladder flatness,
`lag1/lag0`, `χ̂`, `σ_B`, observed reversal rate — and the worst relative disagreement over all
twelve fields and all 32 pairs is **7.3e−15**, i.e. bit-identical on all but one field.

*That is a transcription check, not an independence check*, and it is recorded as such. The
closing pass therefore redid the same quantities through **statsmodels** (QR-based OLS with an
explicit constant) and an **FFT autocovariance** (`statsmodels.tsa.stattools.acf`) — genuinely
different algebra — on the ten focus pairs: worst relative disagreement **4.8e−15** on `β̂`,
**0.0** on `s`, **2.0e−14** on `κ_∞`. The measured numbers are what the round says they are.

**Universe bookkeeping is as stated**: 24 + 15 pairs enumerated, 18 + 14 screened, `UHAL/UHAL-B`
(932 common days) and `QQQ/QQQM` (1 456) skipped by the frozen ≥ 1 500-day rule, **32** screened
in total. Non-resolving tickers: `CUK`, `CWEN-A`, `LGF-A`, `LGF-B`, `PARAA`, `STZ-B` — and
`CENT-A`, which the pre-registration's §3 list omits (correction C4 below). The quoted ranges
check out: `β̂` **0.5525 – 1.0452**, `c_T1` **0.2206 – 11.23** (family 1 0.2206 – 7.35, family 2
0.4391 – 11.23), band reversals per `τ = 63` **0.00 – 2.57**, noise share **0.15 % – 77.0 %**.

### 2.1 The `κ_∞` estimator is biased — **upward**, which strengthens the round

The whole round turns on `κ_∞`, the intercept of an OLS of the `κ_h` ladder on `1/h`. If it were
biased **low**, the headline ("every Model-M-faithful pinned pair is too slow") would be an
artefact. It is biased **high**. Simulating exact OU (and OU + i.i.d. print noise) at known
`(κ, r)` and at the round's own sample lengths:

| true half-life (td) | `n = 1 000` | `n = 1 667` | `n = 2 000` |
|---|---|---|---|
| 30 | 1.32× | 1.20× | 1.14× |
| 85 | 1.66× | 1.38× | 1.32× |
| 141 | 2.25× | 1.57× | 1.51× |
| 238 | 3.01× | 2.11× | 1.84× |
| 330 | 3.75× | 2.75× | 2.25× |

(median `κ̂_∞ / κ_true`; the noise-share slope is recovered accurately, 0.047/0.198/0.417 at true
0.05/0.20/0.40, so the *decomposition* works — it is the intercept's small-sample distribution
that is right-skewed at `Θ ≲ 15`.)

Re-measured pair by pair at each pair's own `(half-life, n_screen, noise share)` — part H —
the bias factor and its effect on the round's own frontier are:

| pair | HL_∞ (td) | measured bias `κ̂_∞/κ` | `Θ_∞@1008` as reported | `Θ_∞@1008` bias-corrected |
|---|---|---|---|---|
| SPY/IVV | 16.7 | 1.22× | 41.9 | 34.4 |
| SPY/VOO | 17.6 | 1.17× | 39.7 | 34.0 |
| MDY/IJH | 28.4 | 1.16× | 24.6 | 21.3 |
| VTI/SCHB | 31.1 | 1.18× | 22.4 | 19.1 |
| **Z/ZG** | 31.5 | **1.36×** | **22.2** | **16.3** |
| VTI/ITOT | 63.3 | 1.31× | 11.0 | 8.4 |
| HEI/HEI-A | 85.0 | 1.40× | 8.2 | 5.9 |
| EEM/IEMG | 105.9 | 1.63× | 6.6 | 4.0 |
| GOOG/GOOGL | 141.3 | 1.53× | 4.9 | 3.2 |
| EFA/IEFA | 237.6 | 2.39× | 2.9 | 1.2 |

**Direction of travel: the round's `Θ` values are over-estimates.** The true `Θ` of the panel is
lower than the frontier table says, so the population of pairs that could clear `Θ ≥ 13` is
*smaller* than reported, not larger. The pre-registration's claim that `κ_∞` is "the unfavourable
choice" is correct **relative to the three alternatives it tabulates** (§6.3), and understated in
absolute terms: `κ_∞` still overstates `κ`.

### 2.2 Is the structural pin — the round's entire reason for existing — actually real?

`β₀ = 1` is asserted from charter/creation-redemption mechanics. It is testable on **screening
data only**, and the closing pass tests it two ways: an ADF on `x = p^A − p^B` at the *known*
`β₀`, and the measured `β̂ − 1` against its own exact-Model-M sampling law at the pair's measured
`(κ_∞, s, σ_B, χ̂)`.

| pair | `β̂ − 1` | Model-M sd of `β̂ − 1` | `z` | ADF `p` at `β₀ = 1` (screening) |
|---|---|---|---|---|
| Z/ZG | −0.0567 | 0.0230 | −2.16 | 0.0000 |
| HEI/HEI-A | −0.0835 | 0.0832 | −0.71 | 0.0284 |
| EEM/IEMG | +0.0452 | 0.0232 | +1.39 | 0.0206 |
| GOOG/GOOGL | −0.0219 | 0.0178 | −1.17 | 0.1630 |
| EFA/IEFA | −0.0800 | 0.0498 | −1.68 | 0.6197 |
| SPY/IVV | +0.0050 | 0.0022 | +2.33 | 0.0000 |
| SPY/VOO | −0.0051 | 0.0023 | −2.12 | 0.0000 |
| MDY/IJH | −0.0039 | 0.0019 | −1.82 | 0.0000 |
| VTI/SCHB | −0.0055 | 0.0032 | −1.73 | 0.0000 |
| VTI/ITOT | +0.0011 | 0.0075 | +0.16 | 0.0000 |

**The pin holds.** No pair rejects `β₀ = 1` at a two-sided 1 % against its own Model-M sampling
law, and 8 of 10 reject the unit root in the pinned spread on screening data. The two that do
not — GOOG/GOOGL (`p = 0.163`) and EFA/IEFA (`p = 0.620`) — are precisely the two slowest pairs
in the clean set, i.e. this is the round's own low-`Θ` power problem showing up in the data
rather than evidence against the pin.

Two secondary observations, both new:

* **7 of 10 `z` values are negative** (mean `z = −0.75`). That is the sign the pre-registration's
  violation 5 predicts: errors-in-variables in the `I(1)` regressor attenuates `β̂` *downward*.
  It is a weak corroboration (the sample is 10 correlated pairs), and it is the first empirical
  trace of the EIV channel in this programme.
* **SPY/IVV and SPY/VOO deviate by ±0.5 % in opposite directions**, each at ≈ 2.2σ. Two ETFs on
  the same index cannot both be 0.5 % off `β₀ = 1` in opposite directions if `β₀ = 1` is exact
  for both; this is the one place the pin looks empirically strained, and it is in the
  *relaxed*-fidelity group, not the clean five.

---

## 3. Was the power check genuinely pre-freeze? (look-ahead)

**Yes, and it is verified at the level of code, not of prose.**

* An AST walk over all eight scripts in the application directory finds **zero** slices whose
  lower bound is the screening split (`[sn:]`, `[n_screen:]`), i.e. no script ever indexes into
  the held-out subsample; the part-1 regex scan, looking for the same pattern textually, also
  found zero. The only held-out quantity any script reads is `n_heldout` — an integer **length**,
  used to set a simulated series' length and the anchor geometry. A length is not a price.
  (The AST scan's `network_calls` field over-counts: it matches any `.get(`, including
  `dict.get`. Only `fetch_equities.py` actually opens a URL, which is its job.)
* `powercheck.py`, `powercheck2.py` and `statpower.py` — the three scripts that produce the
  numbers the verdict rests on — take their parameters from `screen2.json` / `screen2_etf.json` /
  `kappa_inf.json`, all computed on `[:sn]`, and simulate. `statpower.py` **reads no price file
  at all**; its `CASES` are hard-coded measured screening values, and the audit confirms each one
  matches the screening JSON (e.g. `SPY_IVV` `χ` −0.035 vs −0.034820, `κ_∞` 0.04150 vs
  0.041615 — rounded to 3–4 significant figures, no substantive drift).
* The pre-registration's §12 claim *"no `hash()` of a `str` anywhere"* is **true**. The part-1
  regex scan flagged `hash(` in three files; an AST-based rescan finds **zero real `hash()`
  calls** — all three hits are the word `hash()` inside docstrings describing round 3's defect.
  `powercheck.py`'s `hash_int` is a three-entry dict lookup. (Recorded because the part-1 JSON
  contains the false positive.)
* Seeds are explicit integer `SeedSequence` keys (`[SEED, stream_id, T, rep]`) throughout, so the
  draws are reproducible; the independent re-simulations below deliberately use **different**
  seeds (`77712026`, `424242024`) and reproduce the same conclusions, which is the stronger check.

**One genuine ordering disclosure, already made by the round itself and confirmed here**: family 2
(ETF pairs) was enumerated *after* family 1's screen had been read (`fetch_etfs.py` docstring,
pre-registration §2.2). It is disclosed in place, family 2's enumeration predates any ETF
download, and — decisively for the verdict — family 2 supplies **no** pair that clears clause 1.
Widening to it did not rescue anything, so the ordering cannot have biased the outcome.

---

## 4. Does the simulation-based power check reproduce?

### 4.1 (A) The calibration curve — reproduced, including the frequency-invariance

Rebuilt from scratch: exact-transition OU, a **plain per-window OLS** Dickey–Fuller (no prefix
sums; validated against `statsmodels.adfuller(maxlag=0, regression="c")` to **4.4e−15**), fresh
seed, 400 draws per cell.

| `Θ` | round 4 (mean over `n`) | verification (mean over `n`) |
|---|---|---|
| 2 | 0.065 | 0.070 |
| 6 | 0.143 | 0.143 |
| 10 | 0.329 | 0.332 |
| 12 | 0.431 | 0.465 |
| **13** | **0.509** | **0.524** |
| 14 | 0.583 | 0.541 |
| 16 | 0.674 | 0.684 |
| 20 | 0.838 | 0.838 |
| 25 | 0.965 | 0.963 |
| 30 | 0.994 | 0.996 |

**The 50 % crossing is at `Θ ≈ 13` in both.** The spread across a **64× change in the number of
observations** spanning the same calendar window never exceeds **0.098** and has no trend — the
round's frequency-invariance claim reproduces. *"Sample faster" is retired as a repair for this
gate*, independently.

### 4.2 (B) The per-pair gate — reproduced, with one boundary cell corrected

The independent per-pair gate (own simulator, own DF, coarser anchor grid, `R = 40`) agrees with
`powercheck2.json` everywhere except at cells near the 0.50 boundary, where `R = 40` is not
enough. Every such cell was re-run at `R = 150–250`:

| cell | round 4 | verification, high `R` | passes 50 %? |
|---|---|---|---|
| **Z/ZG @ 1 008** | 1.000 | **0.984** (`R = 150`) | **yes** (both) |
| Z/ZG @ 504 | 0.325 | 0.348 (`R = 250`) | no |
| **HEI/HEI-A @ 1 512** | 0.424 | **0.326** (`R = 250`) | **no** (both) |
| HEI/HEI-A @ 1 008 | 0.184 | 0.179 (`R = 150`) | no |
| EEM/IEMG @ 1 512 | 0.190 | 0.062 (`R = 150`) | no |
| MDY/IJH @ 504 | 0.409 | 0.425 (`R = 250`) | no |
| VTI/SCHB @ 504 | 0.360 | 0.361 (`R = 250`) | no |
| VTI/ITOT @ 1 008 | 0.318 | 0.302 (`R = 250`) | no |
| VTI/ITOT @ 1 512 | 0.787 | 0.737 (`R = 250`) | n/a (fails fidelity) |

The `R = 40` pass gave HEI/HEI-A @ 1 512 a spurious 0.539; at `R = 250` it is 0.326. **No cell
flips a PASS in either direction.** Clause 1's arithmetic — *clean-and-liquid* =
{GOOG/GOOGL, HEI/HEI-A, EEM/IEMG, EFA/IEFA, Z/ZG}, *qualifying* = **{Z/ZG}**, requirement 3 —
reproduces exactly.

### 4.3 The primary statistic's power — reproduced

Recomputing the pooled `z` from `statpower.json`'s per-pair values gives **1.5071**, identical to
the committed value, and a two-sided 5 % power of **0.3256** against the committed 0.3256. The
independent re-simulation at `T = 504` (fresh code, fresh seed, `R = 700`) gives pooled
`z = 1.483`, power **0.317**. Clause 2's arithmetic is right.

---

## 5. Was NOT RUN the honest call, or could a valid design have run the test?

This is the question the verification exists to answer, and it produced the one **DOWNGRADE**.

### 5.1 The DOWNGRADE — clause 2 is not a second, independent failure

The pre-registration frames §7 as *"a second, independent pre-freeze failure"*. The power was
measured at exactly **one** training span, `T = 504`, and never swept. But
`z ∝ (attenuation) × √(n_windows)`, and those two move in **opposite** directions in `T`: longer
windows raise `Θ` and hence the estimable fraction of `χg₁/2`, but they cut the number of
disjoint windows in the held-out sample. Sweeping the same 8-pair panel:

| `T` | pairs | pooled `\|z\|` | power @ 5 % two-sided | ≥ 0.80? |
|---|---|---|---|---|
| **126** | 8 | **3.184** | **0.889** | **yes** |
| 252 | 8 | 2.279 | 0.625 | no |
| 504 (the round's choice) | 8 | 1.483 | 0.317 | no |
| 756 | 8 | 1.154 | 0.211 | no |
| 1 008 | 7 | 0.980 | 0.165 | no |
| 1 250 | 5 | 0.553 | 0.086 | no |

**At `T = 126` the pre-freeze power is 0.889, above the 0.80 bar the round declared it had
failed.** (A second, fully independent sweep with a third seed and a different simulator —
part F below — gets **0.875** at the same `T`, and agrees to ≤ 0.02 at all five shared spans.)
Nothing in the pre-registration pins `T = 504`; §9's P1 says only "disjoint training
windows". So clause 2, taken alone, was avoidable by a design choice that is fully inside the
frozen spec. The sentence *"even if §6 had passed, this design would have been underpowered"* is
true of the design as written and **false of the design class**, and the round should have swept
`T` before calling it a structural failure.

### 5.2 …and why the verdict survives anyway — the joint `(T)` frontier

Clause 1 and clause 2 are not evaluated on different objects. They are both properties of the
**same** training/lookback span, and a design must satisfy both at **one** `T`. Measuring the
anchor-local gate and the primary's power on the same panel, at the same `T`:

**Simulated anchor-local gate pass rate (median over replications), exact Model M at `κ_∞`:**

| pair | noise | `T=126` | `T=252` | `T=504` | `T=756` | `T=1008` | `T=1512` |
|---|---|---|---|---|---|---|---|
| SPY/IVV | 17.8 % | 0.117 | 0.331 | 0.848 | 0.986 | 1.000 | 1.000 |
| SPY/VOO | 23.1 % | 0.094 | 0.282 | 0.787 | 1.000 | 1.000 | 1.000 |
| VTI/SCHB | 11.5 % | 0.074 | 0.124 | 0.380 | 0.645 | 0.975 | 1.000 |
| MDY/IJH | 21.2 % | 0.064 | 0.124 | 0.443 | 0.768 | 1.000 | 1.000 |
| **Z/ZG** | **3.1 %** | 0.067 | 0.109 | 0.344 | 0.786 | **1.000** | (no anchors) |
| **EEM/IEMG** | **0.6 %** | 0.013 | 0.014 | 0.065 | 0.077 | 0.095 | 0.167 |
| **HEI/HEI-A** | **0.4 %** | 0.011 | 0.045 | 0.076 | 0.109 | 0.246 | 0.513\* |
| **GOOG/GOOGL** | **0.4 %** | 0.000 | 0.011 | 0.051 | 0.058 | 0.059 | 0.039 |

**And the two clauses, evaluated together at each `T`:**

| `T` | pooled `\|z\|` | **clause 2** (power ≥ 0.80) | qualifying pairs, frozen fidelity (≤ 10 % noise) | qualifying pairs, **relaxed** fidelity | **clause 1** (≥ 3) | **jointly feasible?** |
|---|---|---|---|---|---|---|
| 126 | 3.109 | **PASS (0.875)** | 0 | 0 | fail | **no** |
| 252 | 2.263 | fail (0.619) | 0 | 0 | fail | **no** |
| 504 | 1.486 | fail (0.318) | 0 | 2 | fail | **no** |
| 756 | 1.214 | fail (0.228) | 1 | 5 | fail | **no** |
| 1 008 | 0.987 | fail (0.167) | 1 | 5 | fail | **no** |
| 1 512 | 0.000 | fail (0.050) | 1\* | 5 | fail | **no** |

\* the `T = 1 512` clean-qualifier is HEI/HEI-A at 0.513 on this coarse (step-25, `R = 60`) grid;
the high-`R` step-5 run in §4.2 puts the same cell at **0.326**. Either way it is one pair, and
Z/ZG cannot be evaluated at 1 512 at all (no admissible anchors remain). At `T = 1 512` the
pooled power is exactly the size of the test, because no pair has two disjoint training windows
left in its held-out sample.

**There is no jointly feasible `T`, and the reason is mechanical.** Clause 2 wants **short**
windows (more disjoint windows, `z ∝ √n_windows` beats the attenuation loss); clause 1 wants
**long** ones (`Θ = κT` must reach ≈ 13 for the anchor-local ADF to have power). The `T` that
delivers power 0.875 delivers a gate pass rate of **0.000 – 0.117**; the `T` that delivers a gate
pass rate of 1.000 delivers power **0.167**. The window in between is empty.

**The relaxation the round refused would not have rescued it either — and that is new.** The
noise ≤ 25 % relaxation the pre-registration explicitly refuses in writing (§6.2) does satisfy
clause 1: at `T = 1 008` the symbol-disjoint panel {SPY/IVV, MDY/IJH, VTI/SCHB, Z/ZG} all pass
the gate at 0.975–1.000 with ≥ 12 non-overlapping windows. But the pooled power at that same
`T = 1 008` is **0.167**, so **the relaxed design is NOT RUN on clause 2 instead.** Lowering the
bar the round refused to lower changes which clause fires; it does not let the test run.

**Conclusion on the honesty question: NOT RUN was correct.** It was reached by a partly wrong
argument — two failures presented as independent when they are one coupled constraint measured at
a single point — and the corrected argument is *stronger*, because it closes the escape route the
original left open.

### 5.3 Other ways the bar might have been lowered — checked, and refused for cause

* **Relax the Model-M fidelity requirement to noise ≤ 25 %.** This is the escape the
  pre-registration names and refuses in advance. It would admit {SPY/IVV, MDY/IJH, VTI/SCHB} to
  join Z/ZG — a symbol-disjoint panel of **four**, enough for clause 1 — at `κ_h`-ladder
  flatness **17.1 – 40.4**. For scale: round 3's instrument had flatness **1.20** and was called
  the best single-OU fidelity in the programme; test 1's rolled futures were 1.36–6.23 and test
  2's perp basis 3.4–168, and both failed *because of* their fidelity. Admitting a flatness-40
  instrument to obtain a panel is not a less-conservative design, it is the defect class rounds
  1–2 died of. **Refused, and the refusal is pre-registered.**
* **Use a more favourable `κ` estimator.** Pre-registered §6.3 shows the block-MLE definition
  alone would turn GOOG/GOOGL's gate from 0.038 into 0.635 and deliver a "passing" panel. The
  round used the least favourable of four defensible definitions, and §2.1 above shows even that
  one still *overstates* `κ`. **The bar was not lowered; if anything it was set too low.**
* **Sample intraday.** Killed in advance by the calibration curve's flatness in `n` — reproduced
  independently in §4.1.
* **Drop the anchor-local ADF gate entirely** (P1 against a matched null does not logically
  require a stationarity certificate). This is the most defensible relaxation available, and it
  is where the round's other measured facts bite: at the `T` that delivers the power (`T = 126`),
  `Θ = 0.6 – 5.2`, where the estimable first moment is **0.16 – 15 %** of `χg₁/2`. A test at
  that attenuation is a test of a matched-null simulation's third significant figure, and the
  round's own violation 5 — errors-in-variables entering at `O(1/T)`, *the same order as the
  effect* — sits inside it unmodelled. §6 quantifies that confound.

---

## 6. The EIV confound, quantified at real parameters (correction C1)

The pre-registration asserts (§8, violation 5) that closing-print noise `ω²` in the `I(1)`
regressor biases `β̂` by `≈ −β₀ω²g₁/(σ_B²T)`, `O(1/T)` — the same order as Proposition 1's
endogeneity bias — and that *"at SPY/IVV-like parameters the ratio EIV/endogeneity is ≈ 0.13"*.

**The `O(1/T)` claim is confirmed numerically** (part-2 S5, `R = 4 000` per cell): at `χ = 0` the
measured `E[β̂ − 1]` tracks `−ω²g₁/(σ_B²T)` in sign and order at every `T ∈ {252, 504, 1 008,
2 016}` and every noise level, and at `χ = −0.3` the endogeneity term dominates as predicted
(measured −0.00269 vs predicted −0.00344 at `T = 504`).

**The quoted ratio is understated by ~2×.** Recomputing `|EIV| / |endogeneity|` at every pair's
own measured `(κ_∞, s, σ_B, χ̂, noise share)`, it is **T-independent** (both terms are `O(1/T)`)
and ranges **0.0017 – 1.76** over the 32 screened pairs. At SPY/IVV it is **0.25**, not 0.13.
The worst offenders are exactly the fast, noisy pairs the frontier already excludes:

| pair | noise share | `χ̂` | `\|EIV/endogeneity\|` |
|---|---|---|---|
| MOG-A/MOG-B | 0.770 | −0.217 | **1.76** |
| HVT/HVT-A | 0.625 | −0.264 | 0.94 |
| WSO/WSO-B | 0.377 | −0.355 | 0.65 |
| LEN/LEN-B | 0.018 | −0.006 | 0.58 |
| SLV/SIVR | 0.064 | −0.001 | 0.55 |
| IVV/VOO | 0.410 | −0.036 | 0.51 |
| SPY/IVV | 0.178 | −0.035 | **0.25** |
| — the clean five — | | | |
| GOOG/GOOGL | 0.004 | −0.006 | 0.048 |
| Z/ZG | 0.031 | −0.205 | 0.032 |
| HEI/HEI-A | 0.004 | −0.202 | 0.008 |
| EFA/IEFA | 0.001 | +0.087 | 0.002 |
| EEM/IEMG | 0.006 | +0.371 | 0.002 |

**This is a two-sided finding and both sides matter.** For the *clean five* — the pairs the
round's own fidelity rule selects — the EIV confound is 0.2–4.8 % of the effect, i.e. genuinely
negligible, so the fidelity rule is doing exactly the job it was designed to do. For the
*relaxed* panel that clause 1 would have needed, EIV is 25–51 % of the signal for three of its
four members. **The relaxation refused in §5.3 would not merely have degraded fidelity; it would
have put a first-order unmodelled confound inside the primary statistic.** That is a new and
independent reason the refusal was correct, and it was not available to the round.

---

## 7. Non-tautology of the primary (a round-3 defect, closed)

Round 3's primary `D_trip` was non-negative by construction, and 99.5 % of its pooled value came
from a per-anchor non-negative quadratic term — its own verification called the sign test
near-tautological. Round 4's `B̂` is a **first** moment and is claimed to be free of that. Checked
directly:

| pair | `B̂` at `+\|χ̂\|` | `B̂` at `−\|χ̂\|` | `B̂` at `χ = 0` | sign flips? | zero at `χ = 0`? |
|---|---|---|---|---|---|
| Z/ZG | **+0.1385** | **−0.1337** | +0.0051 | yes | yes (0.5 se) |
| EEM/IEMG | **+0.0879** | **−0.0876** | −0.0029 | yes | yes (1.1 se) |
| HEI/HEI-A | **+0.0621** | **−0.0597** | −0.0035 | yes | yes (1.1 se) |

(exact Model M, `T = 504`, `R = 800` per cell, fresh seed.)

**CONFIRMED, on all three requirements.** `B̂` is (i) **identically zero** under the OP1-only
model — `β₀` known ⟹ `e = β̂ − β₀ ≡ 0` ⟹ `B̂ ≡ 0`, algebraically, not statistically; (ii)
**antisymmetric in `χ`** to within Monte-Carlo error, so it carries a sign the data can
contradict; and (iii) **consistent with zero at `χ = 0`**. Round 3's `D_trip` failed all three.
This is the round-3 defect that round 4 most cleanly closed, and it is the one part of the
round-4 design that a round 5 should carry forward unchanged.

---

## 8. Did round 4 follow its own mandate from round 3?

Round 3's post-mortem (ROADMAP, "what a genuine POC would still require") and the round-4 brief
set five requirements. Item by item, and honestly graded:

| # | round-3 mandate | round 4 | verified |
|---|---|---|---|
| 1 | **structurally-pinned instrument**, `β₀` bounded by mechanism not by a screen, yet still estimated | **MET, and better than asked.** Two families, `β₀ = 1` by charter (equal-entitlement share classes) or by creation/redemption (same-benchmark ETFs); `β̂` is still estimated by an Engle–Granger trader and measures 0.55–1.05 | **CONFIRMED** — and §2.2 tests the pin empirically for the first time: no pair rejects `β₀ = 1` against its own Model-M sampling law |
| 2 | **pre-freeze power check**: exact Model M must pass the anchor-local gate at ≥ 50 % in simulation, *before* freezing | **MET, and it is the step that ended the round.** Both the universal calibration curve and the per-pair check were run before any held-out quantity existed | **CONFIRMED** — reproduces under a from-scratch reimplementation, different seed, different DF algorithm (§4) |
| 3 | **nulls calibrated at held-out parameters** (round 3's were full-sample, `κ_full` 1.4–3.9× `κ_heldout`) | **COMMITTED IN WRITING, NEVER EXERCISED.** §9's N1–N5 all specify held-out calibration and §9.4 clause 4 promotes "the null must reproduce the real held-out anchor-local `κ̂`" to a *blocking* gate — but the round stopped before any null was built | **N/A** — a design commitment, not an executed result. Graded as unexercised, not as satisfied |
| 4 | **non-tautological primary statistic** | **MET.** `B̂` is a signed first moment, identically zero under the OP1-only model, and its sign is `sign(χ)` | **CONFIRMED** — §7 |
| 5 | **training windows disjoint from the selection sample at every span** (round 3's overlapped at 9–61 % of anchors) | **MET BY CONSTRUCTION.** §4's rule requires `e − max(T, T_max) ≥` the held-out boundary at every span; affordable only because `β₀` is known, so no long `T_L` proxy window is needed — which also removes round 3's forced deviation D1 and the attenuation `Λ = 0.59–0.99` | **CONFIRMED as a design property**; the anchor geometry in every simulation keeps `ends ∈ [T, n_heldout − τ]`, i.e. every window lies wholly inside the held-out span. Never exercised on real data, for the same reason as #3 |

**Three of five were executed; two (#3, #5's real-data half) are design commitments the round
never got to exercise.** That distinction is not made in the pre-registration and is made here.
It does not weaken the verdict — a round that stops pre-freeze *cannot* exercise its nulls — but
"round 4 satisfied the mandate" is only true for items 1, 2 and 4.

---

## 9. Corrections to the pre-registration (none changes the verdict)

* **C1 — the EIV ratio is understated ~2×.** "≈ 0.13 at SPY/IVV-like parameters" measures
  **0.25**, and the ratio reaches **1.76** (MOG-A/MOG-B) on the wider universe. §6.
* **C2 — "a second, independent pre-freeze failure" (§7 headline) is wrong as written.** Clause
  2 is a property of the choice `T = 504`, not of the design class; at `T = 126` the pooled power
  is 0.889. The correct statement is the joint-frontier one in §5.2. This is the DOWNGRADE.
* **C3 — `κ_∞` is described as "the unfavourable choice"; it is the *least favourable of the
  four tabulated*, but still upward-biased by 1.14–3.75× at these sample lengths.** §2.1. The
  direction favours the verdict, so this correction strengthens rather than weakens the round.
* **C4 — the non-resolving-ticker list in §3 omits `CENT-A`.** Seven tickers did not resolve, not
  six: `CUK`, `CENT-A`, `CWEN-A`, `LGF-A`, `LGF-B`, `PARAA`, `STZ-B`. `CENT/CENT-A` therefore
  appears in the §6.3 alternative-`κ` table with a "—" in the `κ_∞` column, which is consistent
  but unexplained in the text.
* **C5 (bookkeeping, no effect)** — `verify_audit.json`'s `lookahead_scan.uses_python_hash` is a
  regex false positive on docstring text in three files; the AST rescan (§3) finds zero real
  `hash()` calls. The pre-registration's §12 claim is correct.

---

## 10. What round 4 establishes anyway — verified

Every one of the pre-registration's §10 claims was re-checked; all six survive, two of them
strengthened:

1. **A structurally pinned `β₀` is achievable and cheap, and closes three of round 3's four
   defects at once.** CONFIRMED, and §2.2 adds the first *empirical* test that the pin holds.
2. **The gate's power is a function of `Θ` alone**, flat over a 64× change in `n`, 50 % crossing
   at `Θ ≈ 13`. CONFIRMED independently (§4.1). This retires "sample faster" permanently for this
   gate.
3. **The `Θ`-vs-fidelity frontier over the entire US pinned-pair universe** (32 pairs, two
   families) — fast reversion in these spreads *is* closing-print noise, and the two candidate
   populations are disjoint with a sharp boundary. CONFIRMED, and **strengthened**: the true
   frontier is worse than reported, because `κ_∞` overstates `κ` (§2.1).
4. **The first-moment attenuation table** — the estimable `E[B̂]` is 4–23 % of `χg₁/2` at
   `Θ = 2.5–21`. CONFIRMED, and extended: at `T = 126` (`Θ = 0.6–5.2`) it falls to **0.16–15 %**.
5. **A first-order confound the theory does not model** — EIV in the `I(1)` regressor at
   `O(1/T)`. CONFIRMED numerically (S5) **and quantified across the universe** (§6), where it is
   negligible for the clean five and 25–51 % of the signal for the relaxed panel.
6. **A negative structural fact about the instrument class** — the same arbitrage bound that pins
   `β₀` is what makes the spread small relative to a closing print's noise floor. CONFIRMED as
   the reading of the frontier; the joint-`T` frontier (§5.2) is the sharpened form.

**And one new result the round did not have:** the two NOT-RUN clauses are **coupled through
`T`** and trade off against each other, so the round's own binding constraint is a
one-dimensional frontier rather than two independent bars. That is a cleaner and more
transferable statement of the obstruction than "two failures".

---

## 11. Verdict

**CONFIRMED** — the round's NOT-RUN outcome is correct, honestly derived, and robust:

* the data are real and the screening record reproduces under independent code (§2);
* there is no look-ahead: nothing but a *length* crossed the split, verified by AST (§3);
* the simulation-based power check reproduces from scratch, different seed, different DF
  implementation (§4);
* every near-boundary gate cell was re-run at high `R` and none flips a PASS (§4.2);
* the sole qualifying pair is one, not three, under every check applied (§4.2);
* and no admissible design choice inside the frozen spec would have let the test run (§5.2).

**With one DOWNGRADE** — "two independent pre-freeze failures" is wrong; there is one binding
trade-off in `T`, of which the round measured a single point. And **five corrections** (§9),
none of which changes the verdict, three of which strengthen it.

**No verdict of CONFIRMING, REFUTING or AMBIGUOUS on the hedge-ratio theorem is available from
this round, and none is claimed.**

---

## 12. The complete four-round state of the hedge-ratio applied programme

### 12.1 The four rounds side by side

| | **round 1** — NYMEX front calendar spreads | **round 2** — crypto perp–spot basis | **round 3** — Binance spot×spot cross-coin pairs | **round 4** — US structurally pinned pairs |
|---|---|---|---|---|
| date / branch | 2026-08-06, `problem7-statarb-test` | 2026-08-06, `problem7-statarb-perpbasis` | 2026-08-11, `problem7-statarb-realpair` | 2026-08-11, `problem7-statarb-pinnedpair` |
| hedge ratio | contractual `(+1, −1)` | same asset, weight 1 | **estimated** (Engle–Granger) | **estimated, and `β₀ = 1` structurally pinned** |
| theorem addressed | OP1 only | OP1 only | the hedge-ratio theorem | the hedge-ratio theorem |
| stated verdict | REFUTING | NOT RUN (narrowly) | NOT RUN | **NOT RUN (pre-freeze)** |
| verified verdict | **DOWNGRADED** to a no-go on the instrument | **DOWNGRADED** | **CONFIRMED** | **CONFIRMED, one DOWNGRADE** |
| how far it got | full pipeline + PnL | screening + partial | held-out run, primary blocked at the gate | **stopped before the freeze** |
| what actually failed | the **instrument**: the traded series ≠ the modelled series — the PnL rule deleted the monthly roll increment, which carried 55–124 % of the measured reversion, so the PnL-bearing stream had a unit root | the **regime**: `c = c̃/s` moved 1.32 → 4.86 between calibration and evaluation; 1 of 57 instruments passed the screen | the **parameter it gated on rather than defended**: `κ` collapsed market-wide, median `Θ@730d` 14.36 → 2.52 over all 1 596 pairs, so the cointegration gate lost power | the **instrument class itself**: `Θ` and Model-M fidelity are in direct conflict across the *entire* US pinned-pair universe; the fast pairs' reversion **is** closing-print noise |
| PnL computed | yes (negative before costs in 3 of 4) | partially | **none** | **none** |
| transferable by-product | on an increment-permuted martingale placebo the fitted `1/T` slope is negative in 66.5 % of runs — "more data helped" is not evidence of an estimation-error law | below ≈ 2 band reversals per window the pipeline returns a *negative* rate on data that exactly obeys the theorem | validate the **gates** on ground truth, not only the statistics; `Z_β` is blind to a `β₀` random walk 5× `β₀`'s own size | the gate's power is a function of `Θ` alone (flat over 64× in `n`), 50 % crossing at `Θ ≈ 13`; **and** the two blocking clauses are coupled through `T`, so the obstruction is a one-dimensional frontier |

**Four rounds, four different obstructions, each one correctly named by the previous round's
post-mortem and each one displaced by the next.** Round 1 failed at the *instrument*. Round 2 at
the *regime*. Round 3 closed both — and measured them absent, with numbers — and failed at the
*reversion speed*. Round 4 closed that too, by construction (`β₀` pinned, drift structurally
excluded, `Θ` checked **before** freezing rather than after) — and found that on the only
instrument class where `β₀` can be pinned, `Θ` and single-OU fidelity cannot be had together.

**The sophistication is strictly increasing and the failure moves strictly earlier.** Round 1
discovered its defect *after* computing PnL. Round 2 *during* evaluation. Round 3 *at* the
held-out gate. Round 4 *before the freeze*, on simulation alone, for the cost of a screening pass
— which is exactly what round 3's prescribed pre-flight check was for. The check worked. It is
the cheapest thing this programme has learned, and round 4 is its first successful use.

### 12.2 Status of the theorems as *evidence*, stated plainly

* **OP1 (attempt 1)** — proven and adversarially verified. **Never confirmed or refuted on
  data.** Round 1 could not bear on it (unit-root traded series); round 2 could not run.
* **The hedge-ratio theorem (attempt 2)** — proven and adversarially verified, with one standing
  DOWNGRADE (the `χ ≠ 0` rate theorem omits a channel linear in `β̂`'s error). **Never tested on
  data, in four rounds.** Rounds 1–2 had no estimated hedge ratio at all, by design. Round 3 is
  the only round whose primary ever reached real held-out data, and it did not run. Round 4's
  primary never reached data.
* **The one real-data reading anyone has** is round 3's exploratory set, and after adversarial
  verification it is **not** evidence for the mechanism: the headline test (`D_trip > 0`) is
  non-negative by construction with 99.5 % of its pooled value coming from that term; the single
  clean clause is graded inside a factor-7.7 band against a null mis-calibrated in `κ` for half
  the panel; and the two quantities that are *not* construction-guaranteed both point **away**
  from the model (induced random-walk share 14–77 % where the theorem says a few percent; the
  cross channel `χ²g₅ ≥ 0` measuring −3.6 to +3.3, outside the matched null for 3 of 6 pairs).
* **A live implementable edge — none, not even partially.** Rounds 3 and 4 produced **no PnL
  number at all**, by design and declared in advance on screening evidence. Round 1's was
  negative before costs in 3 of 4 instruments and its positive one belongs to a series that fails
  to reject a unit root. Round 2's was unusable. **Nothing in four applied rounds supports an
  implementable statistical-arbitrage strategy, and no round has ever claimed one.**

### 12.3 The honest overall conclusion of the four-round applied investigation

**The hedge-ratio theorem is theory-complete and empirically untested, and the four rounds have
converted "we have not tested it" into a specific, quantitative statement of why it is hard to
test.** That statement is now:

> The theorem's effect is `O(1/Θ)` in the estimable first moment and `O(1/Θ)` in the second, so a
> test needs `Θ = κT` large. `Θ` large needs either a fast-reverting spread or a long calendar
> span — and **frequency cannot substitute for span** (attempt 1 §8; re-established at the level
> of the *gate* in round 4, flat over a 64× change in observation count). Fast reversion in a
> real, liquid, structurally pinned spread is **measured to be closing-print noise**, not
> Ornstein–Uhlenbeck: across all 32 US pinned pairs the noise share and `Θ` are monotonically in
> conflict, with a sharp boundary and no exceptions. And where `β₀` is *not* structurally pinned,
> `β₀` drift is inseparable from the effect (round 3) and the screens built to detect it have no
> power (`Z_β`, blind over eight orders of magnitude).

That is a genuine, transferable negative result about the *joint* requirement, and it is the
programme's most instructive output. It is not a refutation of anything: the theorem is proven,
and nothing measured in four rounds contradicts it. It is a statement that the instrument
universe accessible from free daily and hourly data does not contain a member that meets the
theorem's own identifiability conditions.

**What round 5 would need, in dependency order** (superseding the round-3 list; items 1–2 and
6–7 are now met by *design* and would carry forward from round 4's pre-registration):

1. `β₀` **structurally pinned and still estimated** — met, cheaply, by round 4; not the obstruction.
2. `Θ_∞ ≥ 13` over a lookback short enough to leave ≥ 12 non-overlapping evaluation windows —
   **and** the primary's pre-freeze power ≥ 0.80 **at that same `T`**. Round 4's joint frontier
   shows the US pinned-pair universe contains no such point; a round 5 must demonstrate one
   *before* freezing.
3. i.i.d. print-noise share ≤ 10 % of the spread's variance (single-OU fidelity), measured
   noise-corrected, not assumed.
4. `|χ| ≳ 0.3` on ≥ 3 symbol-disjoint members — the signed primary is unidentified below that at
   attainable `Θ`.
5. ≥ 8 band reversals per evaluation window if a PnL arm is ever to be run.
6. Nulls calibrated at held-out parameters, carrying the measured `ω²` **inside** the null so the
   EIV channel is matched — round 4 committed to this and never exercised it.
7. A primary that is not non-negative by construction — round 4's `B̂` is the working example.

**Two concrete directions round 4 could not take.** A genuine **dual-listed company** (CUK, the
Carnival plc leg — the last liquid US-listed DLC — does not resolve on the free endpoint; a paid
data source would settle it in an afternoon), and **longer-calendar-span** pinned pairs, which
means more years, *not* finer bars — round 4's own §6.1 forbids buying `Θ` with frequency.

**And one honest possibility that has to be said.** Four rounds have now each found a different
binding constraint, and round 4's is the first that is a property of an entire *instrument class*
rather than of one instrument choice. The pattern — that whatever mechanism pins `β₀` is also
what keeps the spread inside the noise floor — looks generic rather than incidental. If a round 5
cannot exhibit a single instrument that meets conditions 2–4 simultaneously **on simulation
alone, before touching data**, the correct conclusion is not "test harder": it is that the
hedge-ratio theorem's regime is not reachable in publicly tradable instruments, and the honest
place for it is as a proven theorem with a measured, documented identifiability obstruction —
which is what these four rounds have established.

---

## 13. Artefacts

| file | what |
|---|---|
| `applications/problem7_statarb_pinnedpair_preregistration.md` | the frozen pre-registration (commit `c56b925`) |
| `applications/problem7_statarb_pinnedpair/*.py` | universe rules, fetchers, screens, `κ_∞` decomposition, both power checks, the primary's power |
| `applications/problem7_statarb_pinnedpair/results/*.json` | every number in the pre-registration |
| `research/problem7_statarb/p7_pp_verify_audit.py` (+ `results/verify_audit.json`) | verification part 1 — arithmetic audit, clause re-evaluation, look-ahead scan |
| `research/problem7_statarb/p7_pp_verify_sim.py` (+ `results/verify_sim.json`, `verify_focus.json`) | verification part 2 — `κ_∞` ground truth, independent calibration curve, independent per-pair gate, the `T`-sweep, the EIV numerics |
| `research/problem7_statarb/p7_pp_verify_close.py` (+ `results/verify_close.json`) | verification part 3 — data authenticity, statsmodels recomputation, the pin test, EIV at real parameters, high-`R` boundary cells, **the joint `(T)` frontier**, non-tautology, `κ_∞` bias, AST scan |

*Raw bars (72 tickers, `data/pinnedpair/`) are gitignored; every derived JSON is committed.*
