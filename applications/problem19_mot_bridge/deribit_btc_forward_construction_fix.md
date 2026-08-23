# Problem 19, applied bridge — the forward-construction fix: does a better carry estimator recover the pathwise hedge guarantee?

Branch `applications/problem19-btc-forward-construction`, off round 3's
`applications/problem19-btc-fee-aware-costs`. Data: round 1's committed Deribit pull
(`applications/problem19_mot_bridge/data_crypto/`, 2026-08-23, public + unauthenticated) reused
verbatim, **plus a new fetch of Deribit's historical dated-futures prices** (§2.3). Code:
`p19h_*.py`, `run_fwd_*.py`. Machine output: `results_crypto/`.

Rounds under test: `deribit_btc_shortchain_backtest.md` (round 2, 2× audited, CONFIRMED) and
`deribit_btc_fee_aware_check.md` (round 3, 2× audited, CONFIRMED) — their payoff, LP,
walk-forward harness, hedge construction and **real Deribit cost model are imported and not
re-implemented**.

---

> **VERDICT: both fixes work, the dated future works better, and neither recovers the pathwise
> guarantee — because the guarantee was never the estimator's to give. Round 2's superhedge has a
> 1st-percentile slack of `+0.1 bp of notional`. To restore its 3/275 record the entire cost of
> running it would have to be under a tenth of a basis point. The option strips alone cost 22.3 bp.
> A *perfect* carry forecast still leaves 70–79 of 275 trials losing money. Do not build the bot
> yet — run round 3's own untested call-spread reformulation first, because a wider band is a
> thicker pathwise margin and that is the only lever left that could move the fee floor.**
>
> **What the fixes are worth, measured against an honest baseline rather than round 2's published
> one.** Round 2's forward extrapolates **one UTC day's** perpetual funding flat over 60 days — and
> it reads the wrong day: `carry_d` sums day `t`'s own `interest_1h` records, complete only at 24:00
> UTC on day `t`, while `S_t` is the level at 00:00. **A one-day look-ahead, through four independent
> audits**, because round 2's C5 corrupts index *levels* and the defect is in the *funding series*.
> §5's new day-resolved test moves round 2's `F_E` by **\$517** and its `sup` by **59 bp of notional**
> by corrupting day `t` alone, and moves nothing else. Removing the peek makes the baseline *worse*
> (forecast-error dispersion **98.5 → 124.5 bp**), which is the direction a look-ahead is expected to
> bias a result.
>
> | | `fund_net` sd | loss rate | worst trial |
> |---|---|---|---|
> | `last` — round 2's estimator, peek removed | 124.5 bp | 65/275 (23.6%) | −226 bp |
> | **(a) trailing 30-day mean** | 88.1 bp | 55/275 (20.0%) | −99 bp |
> | **(b) dated futures, perp implementation** | **66.5 bp** | **38/275 (13.8%)** | **−94 bp** |
> | **(b) dated futures, futures implementation** | **49.5 bp** | 53/275 (19.3%) | −96 bp |
> | *(round 2, frictionless)* | — | *3/275 (1.1%)* | *−0.8 bp* |
>
> **(b) wins structurally, not statistically**: a trailing mean is still a forecast, a dated future
> is a price, and when the legs are run on it the static legs' carry credit and cost are *the same
> number* and cancel identically — which is why its dispersion sits *below* the 62.4 bp irreducible
> floor of any perpetual-funding forecast. `N` was swept, not assumed (flat from 30 to 90).
> **`53/275` is the most defensible number here**: `fut`'s 38 is partly a ~19.5 bp/leg basis carry
> trade the accounting harvests by crediting futures basis while paying perpetual funding, and
> `futlock` both forgoes that and pays 6 bp more because two dated futures do not net into one
> perpetual.
>
> **Round 3's audit item B5 — "no historical dated-futures basis … cannot be measured with the data in
> this repository" — is false, and closing it took one line of API behaviour.**
> `get_instruments(expired=true)` returns only instruments that expired in the last **day** (probed:
> exactly one row), but `get_tradingview_chart_data` serves the **full history of an expired dated
> future when named explicitly**. **294 instruments, 14,145 traded bars, 100% coverage of all 275
> dates with both horizons bracketed and never extrapolated.** And on the live chain the
> maturity-matched contracts *exist at exactly the structure's own expiries* — `BTC-25SEP26` at
> **0.32 bp** of quoted spread and \$434m open interest — and agree with round 2's independent
> parity-implied leg forward to **0.55 bp**. Round 3's §6.3, which had no committed script and which
> its own audit could not reproduce, **reproduces to two decimals** (127.65 / 86.22 / 62.97 bp) once
> the sample is pinned, and is now committed as code.
>
> **One defect of this round's own, found by a plausibility check rather than by any test in the
> suite, and re-run rather than tidied away.** Deribit's daily chart bars are **08:00-UTC aligned**.
> Mixing them with the midnight-aligned funding archive gave an **eight-hour look-ahead** and a
> **158 bp spurious basis** — on 2021-04-22 a contract expiring *in eight hours* appeared 7% below
> spot. It **cancels in `b(60) − b(30)`**, which is exactly and only what the LP payoff sees, so the
> *bound* was never wrong — only the hedge. Fixed, dispersion **164/176 → 57/49 bp**, all 275 dates
> re-solved. **A no-look-ahead test only covers the inputs it actually perturbs.**
>
> **Why no forward can fix this, as a theorem rather than an observation.** An optimal superhedge
> **touches the payoff exactly on the optimal coupling's support** — complementary slackness; round
> 2's own C1 measures the minimum node slack at `−1.7e−15`. A neutral, marginal-consistent reference
> measure puts **23.32%** of its mass within 29 bp of that contact set, against a **measured 25.5%**
> of realised paths below 29 bp of slack: **the LP's geometry predicts the empirical violation rate
> to within two percentage points**, from opposite directions, one with no market data and one with
> no LP geometry. The contact set is **3.40–3.57% wide across 69 dates and a 3× DVOL range**.
>
> > **A tighter model-free bound has a thinner pathwise margin** — the bound is tight *because* the
> > hedge touches the payoff, and it is where it touches that the guarantee has no economic room.
> > Round 2's headline achievement, an unusually tight band (`0.36×` its midpoint against `30×` for
> > the 4-leg cliquet), **is what makes its guarantee fragile to costs.** This is the *second*
> > trade-off of this shape the bridge has found: round 3's §6.2 put model-free **width** against
> > hedge **boundedness**; this round puts model-free **tightness** against **cost-robustness**.
>
> **What did get repaired, and it is not nothing.** Round 3's measure-free result goes from
> `0.42 σ` back to **`0.66 σ`** (`0.55 σ` on the sober `futlock` reading, against round 2's own
> uncosted `0.60 σ`), all 28 variant × bundle rows inside the bound; the cost-widened band from
> ×1.134 to **×1.063**; and the **worst-case trial from −329 bp to −94 bp, a 3.5× improvement**, with
> the 5th percentile from −60 bp to −26 bp. **Costs no longer meaningfully weaken the measure-free
> result. The pathwise character is still gone, and it is gone for a reason that lives in the LP.**

---

## 0. Why this round exists

Round 3 (`deribit_btc_fee_aware_check.md`, 2× audited, CONFIRMED) put Deribit's real fee schedule
and real funding records on round 2's semi-static superhedge and found one thing that broke:

> Round 2 §4.5: the superhedge dominates the realised payoff on **272 of 275** dates and leaves
> +175 bp of slack. Once the hedge is actually paid for, the number of trials on which it **loses
> money** rises from **3/275 (1.1%) to between 64 and 96 out of 275 (23%–35%)**.

Round 3's own §6.3 then named a candidate cause and a candidate fix, and this round exists to test
it: **round 2 builds its forward curve by taking one day's perpetual funding rate and extrapolating
it over 60 days.** Round 3 measured that estimator's forecast-error standard deviation at 127.6 bp
against a trailing-30-day mean's 86.2 bp, and recommended a maturity-matched **dated future** as the
cleanest alternative — while recording in its audit item **B5** that no historical dated-futures
basis existed in this repository with which to test that alternative.

Two things had to be resolved before anything could be measured, and both were:

* **Round 3's §6.3 table had no committed script.** Its own audit 1 flagged exactly that, rebuilt
  the comparison independently, got the same ordering but different numbers (111.8 / 73.6 / 73.7 bp
  against the note's 127.6 / 86.2 / 63.0), and closed: *"its specific numbers are currently
  uncheckable by a third party and should be committed as code before being relied on further."*
  §3 below is that code. Round 3's numbers **reproduce exactly** once the sample is pinned down, and
  the sample turns out to matter by 12%.
* **B5's "cannot be measured" is false, and the reason is a one-line API fact.** Deribit's
  `get_instruments(expired=true)` returns only instruments that expired in the **last day** — it
  returned exactly one, `BTC-23AUG26`, when probed on 2026-08-23 — which is presumably why the
  earlier round concluded the history did not exist. But `public/get_tradingview_chart_data` serves
  the **full daily history of an expired dated future when the instrument is named explicitly**.
  §2.3 fetches 294 of them.

## 1. The diagnosis: exactly how round 2 builds its forward

### 1.1 The four lines that do it

`p19f_shortchain.walk_forward` lines 268–271, reproduced verbatim in `run_fee_backtest.py`
lines 76–79 (round 3 re-implemented round 2's loop rather than calling it, and copied this
construction unchanged):

<pre>
  nh      = max(ix[ds[i]][2], 1)          # hours of funding data on day t
  carry_d = ix[ds[i]][1] / nh * 24.0      # day t's OWN funding, as a daily rate
  F_W     = S_t * np.exp(carry_d * h1)    # h1 = 30
  F_E     = S_t * np.exp(carry_d * h2)    # h2 = 60
</pre>

`ix[d] = (index_close_of_day_d, sum_of_interest_1h_over_day_d, n_hourly_records)`
(`p19e_fetch_funding.py`'s own `field_order`). So `carry_d` is **one UTC day's realised perpetual
funding**, expressed as a per-day rate, and it is then **held flat over 30 and 60 days**. There is
no averaging, no term structure, and no market-observed forward anywhere in the construction.

### 1.2 Where that number actually goes — it is not only a cost input

This is the part that decides how much of the round has to be re-run. `carry_d` enters the
walk-forward in **four** places, three of which are *pricing*, not costing:

| # | what it touches | how |
|---|---|---|
| 1 | the **LP's own payoff matrix** | `Rm = (g_j·F_E)/(g_i·F_W)`, and `F_E/F_W = exp(carry_d·30)`, so the model's leg-forward ratio is set entirely by `carry_d` |
| 2 | the **points the hedge is valued at** | `X_W = S_W/F_W`, `X_E = S_E/F_E` |
| 3 | the **option strips' strikes and premiums**, hence their fees | `option_leg_cost(..., F_W, ...)`, `(..., F_E, ...)` |
| 4 | the **carry credit** the funding line is netted against | `credit = u/F · S_open · (exp(carry_d·n)−1)` |

The realised payoff `ξ = max(S_E/S_W − k_t, 0)` is a ratio of **real index levels** and contains no
forward at all, so it is **identical under every forward construction** — which is exactly what
makes the comparison in §4 clean: every difference reported there is a difference in the *hedge*,
never in the thing being hedged.

Because (1) and (2) move, changing the estimator is a **full re-solve of all 275 dates' LPs**, not
a post-processing tweak on round 3's committed records. §4 re-runs it.

### 1.3 Why one day's rate is a bad estimator, measured rather than asserted

`run_fwd_estimators.py` J1, on all 2,002 daily records of the real Deribit `interest_1h` archive
(2021-03-01 → 2026-08-23):

| | value |
|---|---|
| daily carry rate, mean | **+1.534 bp/day** |
| … standard deviation | **4.151 bp/day** — **2.7× its own mean** |
| … min / max | −46.2 / +44.7 bp/day |
| autocorrelation, lag 1 | **+0.729** |
| autocorrelation, lag 7 | +0.320 |
| autocorrelation, lag 30 | +0.204 |

> **The estimator is being asked to do the one thing this series is worst at.** A single day's
> funding rate has a standard deviation 2.7× its own mean, and its autocorrelation decays from
> +0.73 at one day to +0.20 at thirty. So a day-`t` print carries real information about day `t+1`
> and almost none about the *average* over `[t+30, t+60]` — which is precisely the quantity round
> 2's forward asks it to predict. The series is noisy **and** mean-reverting; both properties push
> the same way, and averaging is the textbook response to both.

### 1.4 A second defect, not previously recorded: a one-day look-ahead

Round 2 observes the trial's spot as `S_t = ix[ds[i-1]][0]` — the index **close of day t−1**, i.e.
the level at **00:00 UTC of day t**. Correctly ex ante. But `carry_d` sums **day t's own**
`interest_1h` records, which are not complete until **24:00 UTC of day t**. The forward at the
trial's own start therefore uses up to **24 hours of information that had not happened yet**.

It is small and it is real. It does **not** touch the realised payoff, the strike, `S_t`, or the
index path — which is why round 2's C5 mechanical corrupted-future test (which corrupts index
*levels*, not the funding series) passed with `Δsup = Δinf = Δk = ΔS_t = 0.00e+00` and could not
have caught it, and why neither round's four audits found it. It is recorded here rather than
tidied away, and **every estimator this round adds is strictly trailing**, so the fix removes it as
a side effect. §5 measures what it was worth: statistically, almost nothing (§3's `r2` and `last`
rows differ by 0.01 bp of forecast-error dispersion on the full sample) — but on the 275 backtest
dates the peeking estimator is *better* than its honest counterpart by 10 bp of dispersion, which
is exactly the direction a look-ahead is expected to bias a result and exactly why it should not be
left in.

## 2. The two candidate fixes

### 2.1 Candidate A — a trailing N-day mean funding rate

`p19h_forward.est_trailing`: the mean daily carry over the **strictly trailing** window
`[t−N, t−1]`. It uses no observation dated `t` or later, so it is complete at 00:00 UTC of day `t`
— the same instant `S_t` is observed — which removes §1.4's look-ahead as well as reducing §1.3's
noise. `N ∈ {7, 14, 30, 60, 90}` are all measured (§3), and `N ∈ {7, 30, 60}` are carried through
the full backtest (§4) so that nothing rests on round 3's suggested `N = 30` being taken on faith.

The forward is then round 2's own formula with a different rate: `F_W = S_t exp(ĉ·30)`,
`F_E = S_t exp(ĉ·60)`. **The flat-carry shape is unchanged** — this candidate cannot produce a
forward curve whose 30-day and 60-day implied rates differ, which is a real limitation and is
exactly what candidate B fixes.

### 2.2 Candidate B — Deribit's own maturity-matched dated future

The forward is not estimated at all. It is **read off the price of a traded instrument**:

<pre>
  b(tau) = ln( F_market(tau) / S ),     interpolated linearly in tau,
  F_W = S_t exp( b(30) ),   F_E = S_t exp( b(60) ).
</pre>

Two properties make this categorically different from candidate A rather than a better version of
it.

**(i) It is a market-observed price, not a forecast.** A dated future's carry is **locked at trade
time**. If the hedge's forward legs are implemented on the dated futures themselves rather than on
the perpetual, the carry the hedge is credited with and the carry it pays are *the same number*, and
the forecast error is not reduced — it is **identically zero** for those legs. That is the
`futlock` variant of §4, and it is the only construction in this round for which the funding line is
not a random variable.

**(ii) It has a term structure.** `b(30)/30` and `b(60)/60` are free to differ, so the leg carry
over `[W, E]` — the only thing about the forward the LP's payoff matrix actually sees — is a
separate market observable rather than being forced equal to the front carry by construction.

The cost is that the two static legs are now **two different instruments** (one delivering at `W`,
one at `E`) rather than one netted perpetual position, so round 3's 3–5× ticket-netting saving is
partly lost. `p19h_variants.futures_programme` charges that in full rather than waving it away, and
§4 reports it as its own line.

### 2.3 The dated-futures data, and how it was obtained

Round 3's audit item **B5** reads: *"Deribit publishes no free historical dated-futures basis, so
the residual error of that alternative … cannot be measured with the data in this repository."*
True of the data the repository held; **not** true of Deribit's public API.

* `public/get_instruments(currency=BTC, kind=future, expired=true)` returns instruments that expired
  in the **last day only** — probed 2026-08-23, it returned exactly **one** row, `BTC-23AUG26`.
  That is almost certainly what the earlier round saw.
* `public/get_tradingview_chart_data` **does** serve the full daily OHLCV history of an expired
  dated future, when the instrument is named explicitly. Verified on `BTC-31DEC21`: real bars with
  real volume from 2021-03-26 to its 2021-12-30 last trading day, then a flat repeat of its
  47,095.0 settlement at zero volume.

So the instrument names have to be **guessed rather than listed**. Deribit's BTC futures are named
`BTC-<D><MON><YY>` (no leading zero on the day, e.g. `BTC-4SEP26`) and expire 08:00 UTC; every
dated BTC future in the sample period expires on a **Friday**. `p19h_fetch_futures.py` therefore
tries every Friday from 2021 to 2027 and keeps whatever returns bars with **volume > 0** — a
post-expiry bar repeats the settlement price forever at zero volume, and keeping those would
silently manufacture a quoted price on days the instrument no longer traded.

**294 of 313 tried instruments came back**, spanning weeklies (14–22 bars), monthlies (56–88) and
quarterlies (332–365), on **2,251 distinct observation dates**. Endpoint public and
unauthenticated, like every other pull in this project; committed as
`data_crypto/btc_dated_futures_daily.json` (0.56 MB).

**Coverage on the dates that matter** (`run_fwd_futcheck.py` K1):

| | value |
|---|---|
| backtest dates with a usable curve | **275 / 275 (100.0%)** |
| contracts quoted on the observation day | mean **6.8**, min 4, max 8 |
| shortest / longest listed maturity | mean 3.0 d / **313.5 d** |
| the 30-day target: interpolated / extrapolated | **275 / 0** |
| the 60-day target: interpolated / extrapolated | **275 / 0** |
| maturity gap the 30-day target is interpolated **across** | mean 28.6 d, median 28.0, p90 35.0, max 84.0 |
| maturity gap the 60-day target is interpolated **across** | mean **62.1 d**, median 63.0, p90 91.0, max 98.0 |

> **Both horizons are bracketed by real listed contracts on every one of the 275 dates.** Not one
> date needed extrapolation.
>
> **The last two rows are the honest qualifier and they are not small.** Deribit's calendar is
> weeklies-then-quarterlies with a monthly or two in between, so the pair that brackets 30 days is
> typically ~28 days apart and the pair that brackets 60 days is typically ~62 days apart. The
> 60-day basis is therefore a genuine interpolation across a wide gap, not a reading of a nearby
> quote. This is a property of the **historical rolling** `[t+30, t+60]` window, which round 2 was
> forced into by DVOL being a 30-day index (its A6); on the live structure the two legs are exactly
> the two listed expiries and no interpolation happens at all.

And on the **live** chain the mismatch disappears entirely (`run_fwd_futcheck.py` K4). The
structure's own two legs are 2026-09-25 (33 d) and 2026-10-30 (68 d), and Deribit lists a future at
**exactly** each:

| instrument | bid | ask | relative spread | open interest |
|---|---|---|---|---|
| **BTC-25SEP26** *(the `T_1` leg)* | 77,385.0 | 77,387.5 | **0.32 bp** | \$434,398,670 |
| **BTC-30OCT26** *(the `T_2` leg)* | 77,690.0 | 77,700.0 | **1.29 bp** | \$13,950,070 |
| BTC-PERPETUAL *(round 2's instrument)* | 77,130.5 | 77,131.0 | 0.06 bp | \$902,848,470 |

### 2.4 The defect this round found in its own first draft — Deribit's bars close at 08:00, not midnight

**This is recorded before any result because it is the most important methodological finding of the
round, and because the first version of §4's dated-futures rows was wrong.**

Deribit's `get_tradingview_chart_data` daily bars are **08:00-UTC aligned**, not midnight-aligned —
they run `[08:00 day d, 08:00 day d+1)`, matching Deribit's own 08:00 expiry and settlement time.
Verified two independent ways:

* every `ticks` entry in the committed `btc_perp_daily.json` is stamped **08:00**;
* `BTC-31DEC21`'s last *traded* bar is dated **2021-12-30** while the contract expires at 08:00 on
  **2021-12-31** — i.e. the bar dated `d` closes exactly at 08:00 on `d+1`.

Round 2's `S_t` is the funding archive's `index_close`, the **last hourly print of the UTC calendar
day** (~23:00). Mixing the two clocks is wrong twice over, and the first draft of this round's
`p19h_futcurve` did exactly that:

1. **An eight-hour look-ahead.** The bar dated `t−1` closes at 08:00 on day `t` — *after* the 00:00
   instant at which `S_t` is observed.
2. **A spurious basis.** `ln(futures_bar_close / index_close)` compares prices **nine hours apart**,
   so on a fast-moving day the *whole* futures strip shifts against the index. Measured against the
   perpetual's own bar from the same endpoint, that mismatch has a standard deviation of **158 bp**
   and reaches −1201/+966 bp. On 2021-04-22 it made a contract expiring **in eight hours** appear
   **7% below spot**, which is impossible in a functioning market.

**How it hid, which is the part worth reusing.** The mismatch is a *common* shift of the whole
strip, so it **cancels identically in `b(60) − b(30)`** — and that difference is exactly and only
what the LP's payoff matrix sees (`Rm = (g_j/g_i)·(F_E/F_W)`). **The model-free bound was never
affected.** What *was* affected is `X_W = S_W/F_W`, `X_E = S_E/F_E`, the option strip's strikes and
premiums, and the futures-implementation residual — i.e. everything about the *hedge* and nothing
about the *price*. A check that looked only at the bound would have passed.

**The fix**, and both halves are needed:

* **read the bar dated `t−2`**, whose close is 08:00 UTC on day `t−1` — **16 hours before** the
  observation instant, ex ante with margin rather than eight hours too late;
* **measure the basis against the perpetual's own bar from the same bar date**, so numerator and
  denominator share one clock and the mismatch cancels *identically* rather than statistically.

What the curve then supplies is a **carry rate**, which is applied to round 2's own `S_t` over round
2's own horizons — keeping all seven variants structurally identical and differing only in where the
rate comes from.

| the 30-day futures basis | before the fix | **after** |
|---|---|---|
| sd at `t` | 164.41 bp | **56.64 bp** |
| sd at `W` | 175.78 bp | **48.69 bp** |
| range at `W` | −653 to +676 bp | **−93 to +236 bp** |

> **The dispersion falls by two-thirds and the impossible values disappear.** §5's N3b is the
> mechanical check that the corrected variant reads the bar it claims to and only that bar.

### 2.5 A free cross-check that falls out of this, and it is a strong one

Round 2 **never reads a futures price**. Its live `F(T_1) = 77,412.2` and `F(T_2) = 77,725.3` come
from its own put–call-parity fit to the option chain. The quoted dated futures are a completely
independent observable of the same quantity, so they can simply be compared
(`run_fwd_futcheck.py` K5):

| leg | round 2's parity fit | futures mid | diff | diff / spot |
|---|---|---|---|---|
| `BTC-25SEP26` (`T_1`) | 77,412.2 | 77,386.2 | −25.95 | −3.37 bp |
| `BTC-30OCT26` (`T_2`) | 77,725.3 | 77,695.0 | −30.30 | −3.93 bp |
| **leg ratio `F(T_2)/F(T_1)`** — the only thing the LP's payoff sees | **1.004045** | **1.003990** | — | **−0.55 bp** |

> **The two independent constructions of the live leg forward agree to under one basis point.** The
> individual forwards differ by 3–4 bp of spot in the same direction (parity sits slightly above the
> futures, which is what a 5–30×-looser-than-SPX parity fit on a 30×-smaller chain would produce),
> and that common bias **cancels in the ratio** — which is the only thing the payoff matrix uses.
>
> **So on the live structure the forward is not in dispute at all.** Everything measured in this
> note is a property of the **historical** backtest, which has no option chain, therefore no parity
> fit, and which round 2 was consequently forced to drive off a single day's *perpetual funding*
> instead. That is a sharper statement of the problem than round 3 could make: the defect is not in
> the structure, it is in the only forward the historical test could reach.

> **For the structure this thread would actually deploy, "maturity-matched dated future" is not an
> approximation — the contract exists, at the exact expiry, two-sided, at a third of a basis point
> of quoted spread and \$434m of open interest.** Deribit aligns its futures and option expiries.
> The historical `[t+30, t+60]` leg that §4 backtests is a **rolling** window that does not align
> with listed expiries, and that misalignment is an artefact of DVOL being a 30-day index (round 2's
> audit item A6), **not** a property of the deployable structure. §4's dated-futures rows are
> therefore, if anything, harsher than the live structure would face.

## 3. The funding-forecast error, re-derived cleanly

### 3.1 The metric, stated precisely before any number

The hedge runs **three** forward legs, each over its own window
(`run_fee_backtest.py` lines 122–128), so "the funding-forecast error" is three quantities, not one:

| leg | window | length | credited |
|---|---|---|---|
| `phi`'s linear part | `[t, W)` | 30 d | `exp(ĉ·30)` |
| `psi`'s linear part | `[t, E)` | 60 d | `exp(ĉ·60)` |
| **the dynamic leg** | **`[W, E)`** | **30 d** | `exp(ĉ·30)` |

The **rate** error reported below is

<pre>
  err  =  ( estimator_t x window_days )  -  ( realised sum of daily carry over the window ),
</pre>

in basis points of log-carry over the window. The **cash** error (§3.4) is the index-weighted
version `sum_d S_d f_d − S_open(exp(ĉ n)−1)`, divided by `S_open`, which is literally what
`p19g_costs.perp_leg_cost` nets. Every estimator is scored on **exactly the same dates**, so the
comparison is not confounded by sample.

### 3.2 Reconciling round 3's §6.3 — the numbers are right and the sample was the missing piece

Round 3's §6.3 table had no committed script; its audit 1 could not reproduce it. It reproduces
**exactly** once the sample is stated (`run_fwd_estimators.py` J4):

| sample definition | n | 1-day sd | trailing-30 sd | floor sd |
|---|---|---|---|---|
| **round 3's own: lookback 30 d, window `[t+30, t+60)`** | 1,912 | **127.65** | **86.22** | **62.97** |
| lookback 30 d, window `[t, t+30)` | 1,942 | 103.94 | 73.59 | 64.40 |
| this round's headline: lookback 90 d, window `[t+30, t+60)` | 1,852 | 113.69 | 73.30 | 63.01 |

> **Round 3's `127.62 / 86.19 / 62.95 bp` are correct** — they are the first row, to two decimals.
> Two small things about them can now be said that could not be said before. Its stated window count
> of "1,942 overlapping 30-day windows" belongs to the **second** row, not the first (the first has
> 1,912); a harmless mislabel. And the table is **sample-sensitive by 12%**: extending the trailing
> requirement from 30 to 90 days drops the earliest, wildest funding weeks of spring 2021 and moves
> the one-day estimator's dispersion from 127.7 to 113.7 bp. Audit 1's independently reconstructed
> 111.8 bp is close to *this* row, which is very likely what it computed.
>
> **The 32% improvement round 3 claimed for the trailing-30 mean is real on every sample tested.**
> What is not robust is the specific pair of numbers; the honest statement is a range, and this
> round uses the 90-day-lookback row as its headline because it is the only sample on which all
> seven estimators — including the 90-day one — are scored on identical dates.

### 3.3 The full comparison, rate error, common sample (n = 1,852)

`run_fwd_estimators.py` J1, window `[t+30, t+60)` — the dynamic leg's own, and the one that carries
the largest position:

| estimator | mean err | **SD err** | p5 | p95 | MAE |
|---|---|---|---|---|---|
| round 2's own (day `t`, 1-day peek) | −1.40 | **113.69** | −141.8 | +171.8 | 70.63 |
| day `t−1` only (peek removed) | −1.34 | 113.70 | −141.8 | +168.0 | 70.62 |
| trailing 7-day mean | −1.24 | 91.48 | −134.6 | +145.8 | 62.53 |
| trailing 14-day mean | −1.33 | 82.43 | −130.8 | +130.4 | 57.98 |
| **trailing 30-day mean** | −1.08 | **73.30** | −123.3 | +125.7 | 52.87 |
| trailing 60-day mean | +0.02 | **70.72** | −126.4 | +121.3 | 53.09 |
| trailing 90-day mean | +2.22 | 70.65 | −120.7 | +126.7 | 52.62 |
| *(full-sample mean — in-sample, not implementable)* | +5.71 | *63.01* | −116.7 | +74.7 | 46.84 |

and the window-length sweep that shows how flat the choice is (J3):

| N | 1 | 3 | 7 | 14 | 21 | **30** | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|---|---|
| SD err (bp) | 113.7 | 102.4 | 91.5 | 82.4 | 77.5 | **73.3** | 70.1 | 70.7 | 70.6 |

> **Three readings.**
>
> **(i) Every estimator is essentially unbiased and the mean was never the problem.** All seven sit
> within 6 bp of zero on a quantity whose realised value averages +40 bp. Round 3 said this and it
> survives an independent derivation: *net funding is not a drag*.
>
> **(ii) `N = 30` is not a magic number and nothing rests on it.** The sweep is smooth and its
> improvement is essentially exhausted by `N ≈ 45`: 113.7 → 73.3 at `N = 30`, 70.1 at `N = 45`, and
> then **flat** — 70.7 at 60 and 70.6 at 90. Round 3's suggested window was tested rather than
> taken on faith and it is within 5% of the best available choice, which is a mild vindication of it
> and also means the answer would not have changed had it picked 14 or 60.
>
> **(iii) The floor is close, and that is the finding that matters.** The unattainable in-sample
> constant forecast has a dispersion of **63.0 bp** — which is just the standard deviation of the
> realised 30-day funding itself, as it must be. A trailing mean gets to **70–73 bp**. So of round
> 2's 113.7 bp of dispersion, roughly **44 bp is estimator error that a better estimator can remove
> and 63 bp is market noise that no estimator can**. **The headroom is bounded before any backtest
> is run, and it is a factor of 1.8, not a factor of 10.**

### 3.4 The same table on the 275 dates the backtest actually runs

The estimator study above uses every day in the archive. The backtest uses 275 weekly dates. They
are not the same sample and the difference is not negligible (`run_fwd_estimators.py` J5), so both
are reported:

| estimator, window `[t+30, t+60)` | SD err, all 1,852 | **SD err, the 275 backtest dates** |
|---|---|---|
| round 2's own (1-day, peeks) | 113.69 | **109.66** |
| day `t−1` only (peek removed) | 113.70 | **120.21** |
| trailing 7-day mean | 91.48 | 107.67 |
| **trailing 30-day mean** | 73.30 | **86.99** |
| trailing 60-day mean | 70.72 | 86.01 |
| trailing 90-day mean | 70.65 | 85.43 |
| *floor (sd of the realised window)* | *63.01* | *62.41* |

> **On the sample that decides the answer, the trailing-30 fix is worth 21%, not 32%** — 109.7 bp
> to 87.0 bp — and the floor is 62.4 bp. Two things are worth stating plainly about this table
> because they cut against the fix rather than for it. Round 2's peeking estimator **beats its own
> honest counterpart** on these dates (109.7 vs 120.2), which is precisely the direction a one-day
> look-ahead is expected to bias a result and precisely why leaving it in would have flattered the
> baseline. And the gap between the best **trailing-mean** estimator and the irreducible floor is
> only **23 bp** (85.4 vs 62.4), so within candidate (a) even a *perfect* funding forecast could
> remove at most that much further dispersion. §3.5 shows candidate (b) does better than that,
> because it is not the same forecasting problem.

### 3.5 The dated-futures curve, on the same 275 dates

`run_fwd_futcheck.py` K2–K3. The leg carry over `[W, E]`, per day, in basis points:

| construction | mean | **sd** | p5 | p95 |
|---|---|---|---|---|
| round 2: one day's perpetual funding, held flat | +1.36 | **3.42** | −0.75 | +6.38 |
| **dated futures, maturity-interpolated** | +1.93 | **1.50** | +0.03 | +4.81 |
| *(realised perpetual funding over `[W, E]`)* | +1.28 | *2.08* | −1.30 | +5.44 |

and its forecast error against realised **perpetual** funding, in bp over the 30-day leg:

| construction | mean | **SD** | p5 | p95 | MAE |
|---|---|---|---|---|---|
| round 2: one day's perpetual funding, held flat | +2.49 | **109.66** | −137.8 | +182.0 | 69.74 |
| trailing 30-day mean *(§3.4)* | +8.38 | 86.99 | — | — | — |
| **dated futures, maturity-interpolated** | **+19.49** | **69.04** | −100.0 | +132.0 | 53.34 |

> **The dated-futures curve is the best forward estimator of the three.** Its leg-carry dispersion
> is **1.50 bp/day against round 2's 3.42** — less than the realised series' own 2.08, because a
> forward price is a smoothed expectation rather than a realisation — and its forecast error is
> **69.0 bp against 109.7 and 87.0**. Against the irreducible floor of **62.4 bp** (the standard
> deviation of the realised window itself, which no forecast can beat), it is **within 11%**, where
> the trailing-30 mean is 39% above and round 2's own is 76% above.
>
> **It carries a +19.5 bp mean bias, and the bias is real economics rather than an error.** Dated
> futures trade at a premium to the carry the perpetual actually accrues — the standard futures
> term premium — so a hedge that *credits* itself the futures basis and *pays* perpetual funding
> systematically over-credits by about 20 bp per leg. That is a cost of the mismatch, and it is why
> §4 runs the dated-futures forward under **two** implementations: one that keeps the hedge on the
> perpetual (`fut`, which pays the mismatch) and one that moves it onto the futures themselves
> (`futlock`, where the mismatch cannot arise because the same instrument supplies the credit and
> the cost).

## 4. The full cost-adjusted walk-forward, per candidate

### 4.1 What is held fixed, and the equivalence check that proves it

Round 2's 275 weekly BTC dates, 2021-03-24 → 2026-06-24, `n = 96`, **everything about the physics
unchanged and everything about the costs unchanged** — `p19g_costs.py` is imported byte for byte,
including every fee rate, the 12.5%-of-premium cap, the Carr–Madan strip decomposition, the
delivery-fee pricer and the slippage brackets. The **only** thing that varies is `F_W` and `F_E`.

Every variant is run **inside one loop, off one set of marginals per date**, so the comparison is
not confounded by anything: the strike `k_t`, the realised payoff `ξ_t`, the DVOL calibration and
the discretised marginals are literally the same objects for all seven.

`run_fwd_backtest.py` re-implements round 2's per-date loop for the same reason round 3 did, so the
first thing it does is prove it did not drift. Variant `r2` against round 3's own committed
per-date records, produced by a **different script**:

| field | max \|diff\| over 275 dates | this round's mean | round 3's mean |
|---|---|---|---|
| `sup` | **0.000e+00** | 0.128500992 | 0.128500992 |
| `inf` | **0.000e+00** | 0.088731009 | 0.088731009 |
| `payoff` | **0.000e+00** | 0.118821636 | 0.118821636 |
| `slack_up` | **0.000e+00** | 0.017534606 | 0.017534606 |
| `sup_fee_opt` | 0.000e+00 | 0.002230577 | 0.002230577 |
| `sup_fee_deliv` | 0.000e+00 | 0.000133828 | 0.000133828 |
| `sup_fund_gross` | 3.469e−18 | 0.002398303 | 0.002398303 |
| `sup_carry_credit` | 1.133e−15 | 0.003866607 | 0.003866607 |
| `sup_fund_net` | 1.133e−15 | −0.001468304 | −0.001468304 |
| `sup_delta` | 0.000e+00 | 1.294880184 | 1.294880184 |
| `sup_fee_perp` | 0.000e+00 | 0.000574558 | 0.000574558 |

> **Eleven fields, 275 dates, worst discrepancy `1.1e−15`** — and eight of the eleven are **exactly
> zero**. Round 3's own published means (`0.128501`, `0.088731`, `0.118822`, `0.017535`, fees
> 22.31/1.34/5.75 bp, funding net −14.68 bp) all fall out of this table. So every difference reported
> below is a difference of **forward**, not of pipeline — the same discipline round 3's H0 applied to
> round 2 and round 2's §4.1b applied to round 1.

### 4.2 The forward each variant produces, and the carry-forecast error it leaves

`run_fwd_report.py` M1. `fund_net` is round 3's own §5.2 line — the carry-**forecast error**,
realised funding minus the carry the forward already credited — recomputed per variant on the
superhedge's own netted position, in bp of notional:

| variant | leg carry (bp/day) | its sd | `fund_net` mean | **`fund_net` sd** | p5 |
|---|---|---|---|---|---|
| `r2` — round 2's own (1 day, held flat) | +1.362 | 3.416 | −14.68 | **98.47** | −167.9 |
| `last` — day `t−1` only (look-ahead removed) | +1.624 | 3.701 | −23.33 | **124.47** | −158.3 |
| `trail7` | +1.487 | 3.327 | −20.81 | 98.83 | −168.5 |
| **`trail30`** | +1.558 | 2.539 | −22.04 | **88.13** | −170.6 |
| `trail60` | +1.615 | 2.292 | −22.94 | 86.77 | −158.2 |
| **`fut` — dated futures, perp implementation** | +1.928 | **1.501** | −27.39 | **66.52** | −123.9 |
| **`futlock` — dated futures, futures implementation** | +1.928 | **1.501** | −15.74 | **49.48** | **−86.4** |

> **Three readings, and the third is the one that decides which fix is better.**
>
> **(i) Removing the look-ahead makes the baseline worse, exactly as it should.** `last` — round 2's
> estimator with nothing changed but the peek removed — has a forecast-error dispersion of
> **124.47 bp against `r2`'s 98.47**. Round 2's published number was flattered by 26 bp of dispersion
> it obtained by reading a day that had not happened. **Every "improvement" below should be measured
> against `last`, not `r2`.**
>
> **(ii) The trailing means do what §3 predicted and no more.** 124.47 → 88.13 at `N = 30`, with
> `N = 7` (98.83) and `N = 60` (86.77) bracketing it — a **29% reduction** against the honest
> baseline, flat in `N` beyond 30, and nowhere near the gap that would matter.
>
> **(iii) The dated future wins, and the *futures implementation* wins by more than the futures
> *forward* does.** Reading the forward off the curve but still running the legs on the perpetual
> (`fut`) cuts the dispersion to **66.52 bp**. Running the legs on the futures themselves
> (`futlock`), so that the two static legs' carry cancels *identically* and only the dynamic leg's
> basis-forecast residual survives, cuts it to **49.48 bp** — **60% below the honest baseline**, and
> below the 62.4 bp "irreducible floor" of §3.4, which it is entitled to be because it is no longer
> the same forecasting problem. **This is the number round 3's audit item B5 said could not be
> measured.** It can, and it is the best of the seven.

### 4.3 The itemised cost

`run_fwd_report.py` M2, superhedge, bp of notional:

| variant | option strips | delivery | forward legs | **FEES** | `fund_net` | **TOTAL** | median |
|---|---|---|---|---|---|---|---|
| `r2` | 22.31 | 1.34 | 5.75 | **29.39** | −14.68 | **+14.71** | +27.81 |
| `last` | 22.27 | 1.34 | 5.77 | 29.38 | −23.33 | +6.05 | +26.62 |
| `trail7` | 22.30 | 1.35 | 5.75 | 29.40 | −20.81 | +8.59 | +24.54 |
| `trail30` | 22.30 | 1.35 | 5.77 | **29.42** | −22.04 | +7.37 | +22.03 |
| `trail60` | 22.30 | 1.35 | 5.77 | 29.42 | −22.94 | +6.48 | +24.14 |
| `fut` | 22.26 | 1.33 | 5.80 | **29.40** | −27.39 | **+2.01** | +11.18 |
| `futlock` | 22.26 | 1.33 | **11.75** | **35.35** | −15.74 | +19.61 | +22.27 |

> **The fee bill is the same number for six of the seven, to within 0.15% — 29.38 to 29.42 bp.**
> That is §6's whole argument appearing as a measurement rather than an argument: the option strips
> replicate `phi` and `psi`, whose shape is set by the marginals and the payoff, and **the forward
> construction barely touches them**. §1.2 predicted this would be the outcome; here it is.
>
> **`futlock` is the exception and it costs 6 bp more.** Its forward-leg bill doubles, 5.80 → 11.75
> bp, for the reason §2.2 warned: the future delivering at `W` and the future delivering at `E` are
> **different instruments**, so `phi`'s long linear part and `psi`'s short one no longer net inside
> one Deribit perpetual position. Round 3 measured that netting at 3–5×; here it is worth **6 bp of
> notional**, which is the price `futlock` pays for locking its carry. Deribit's 2.5 bp futures
> delivery fee (cheaper than the 3.5 bp taker fee of closing early) is included and is what keeps it
> to 6 rather than more.
>
> **The `TOTAL` column should be read with §3.5's bias in mind, not at face value.** `fut`'s total
> cost of **+2.01 bp** looks almost free, and it is not: −27.39 bp of it is a funding *credit* that
> arises because the variant credits itself the **futures** basis while paying **perpetual** funding,
> and the futures basis sits systematically ~19.5 bp above realised funding (§3.5). **That is a
> genuine carry trade embedded in the accounting, not a hedging improvement** — it earned money over
> 2021–2026 and it carries the risk of the crypto basis premium. `futlock` does not harvest it (its
> credit and its cost are the same instrument) and its total is **+19.61 bp**. The honest comparison
> across variants is the **dispersion** of §4.2, not the mean of this column.

### 4.4 The measure-free check, round 3's hard version

Round 3 §5.3 argued — correctly, and against its own convenience — that the right cost-adjusted
version of round 2 §4.4 is the **hard** one: not *"is the payoff inside a cost-widened band"*
(costs make that easier and it re-tests nothing) but *"could a desk charging the **frictionless**
model-free upper bound have delivered the payoff **and** paid its costs?"*. That framing is
inherited unchanged, and so is round 3's own framing point:

> `E^P[ξ] ≤ sup` is a statement about the **law of ξ**. Transaction costs do not change that law,
> and neither does the forward construction. **The theorem is untouched.** What is tested below is
> the *trading* reading of the same inequality.

`run_fwd_report.py` M3. Standard errors are Newey–West at round 2's own lag 17:

| variant | mean `sup` | fees only | fees + net funding | + rel. slippage | + abs. slippage |
|---|---|---|---|---|---|
| *(no costs — round 2's own test)* | 0.128501 | **0.60 σ** | — | — | — |
| `r2` | 0.128501 | 0.42 σ | 0.50 σ | 0.41 σ | 0.24 σ |
| `last` | 0.129136 | 0.46 σ | 0.60 σ | 0.50 σ | 0.33 σ |
| `trail7` | 0.128790 | 0.44 σ | 0.56 σ | 0.46 σ | 0.29 σ |
| `trail30` | 0.128910 | 0.44 σ | 0.57 σ | 0.48 σ | 0.31 σ |
| `trail60` | 0.129033 | 0.45 σ | 0.59 σ | 0.49 σ | 0.32 σ |
| **`fut`** | 0.129720 | 0.49 σ | **0.66 σ** | **0.56 σ** | **0.39 σ** |
| `futlock` | 0.129720 | 0.46 σ | 0.55 σ | 0.44 σ | 0.27 σ |

**All 28 rows are inside the bound.**

> **The measure-free result is restored to — and slightly past — round 2's own frictionless margin.**
> Round 3's headline was that costs took `0.60 σ` down to `0.42 σ`, and to `0.24 σ` on the harshest
> bundle. With the dated-futures forward the fees-plus-funding figure is **`0.66 σ`, above round 2's
> uncosted `0.60 σ`**, and the harshest bundle recovers from `0.24 σ` to **`0.39 σ`**.
>
> **And that is a smaller achievement than it looks, for two reasons that must be stated together.**
> First, `sup` itself rises (0.128501 → 0.129720, +0.9%) because the futures curve implies a slightly
> higher leg carry, so part of the gain is a higher bound rather than a lower cost. Second, most of
> the rest is §4.3's embedded basis carry trade — which is why `futlock`, the internally consistent
> version that cannot harvest it, sits at **`0.55 σ`** rather than 0.66.
>
> **The honest summary of this table: costs no longer meaningfully weaken round 2's measure-free
> result.** That is a real repair of round 3's §5.3, and it is *not* the question this round was set
> — because §4.5 is.

### 4.5 THE HEADLINE — the superhedge's slack, net of costs

This is the table the round exists to produce. Round 2 frictionless: **3/275** loss-making.
Round 3 with real costs: **64–96/275**. Does a better forward bring that back?

`run_fwd_report.py` M4, superhedge slack net of costs, 275 dates:

| variant | bundle | mean (bp) | **trials < 0** | % | p5 (bp) | worst (bp) |
|---|---|---|---|---|---|---|
| *(frictionless — round 2)* | none | 175.3 | **3/275** | **1.1%** | +3.1 | −0.8 |
| `r2` — round 3's own | fees only | 146.0 | 72/275 | 26.2% | −25.9 | −35.9 |
| `r2` | **fees + net funding** | 160.6 | **64/275** | **23.3%** | −59.7 | **−329.1** |
| `r2` | + abs. slippage | 117.0 | 93/275 | 33.8% | −105.1 | −377.5 |
| `last` (honest baseline) | fees only | 146.5 | 70/275 | 25.5% | −25.9 | −35.7 |
| `last` | **fees + net funding** | 169.8 | **65/275** | **23.6%** | −66.0 | −226.2 |
| `trail7` | fees + net funding | 166.9 | 59/275 | 21.5% | −57.0 | −295.8 |
| **`trail30`** | fees only | 146.6 | 70/275 | 25.5% | −26.0 | −36.0 |
| **`trail30`** | **fees + net funding** | 168.7 | **55/275** | **20.0%** | −43.9 | **−99.3** |
| `trail30` | + abs. slippage | 125.1 | 86/275 | 31.3% | −86.6 | −148.7 |
| `trail60` | fees + net funding | 169.4 | 56/275 | 20.4% | −47.5 | −104.2 |
| **`fut`** | fees only | 146.0 | 72/275 | 26.2% | −26.1 | −35.6 |
| **`fut`** | **fees + net funding** | 173.4 | **38/275** | **13.8%** | **−26.2** | **−94.3** |
| `fut` | + rel. slippage | 157.9 | 55/275 | 20.0% | −39.4 | −108.3 |
| `fut` | + abs. slippage | 129.9 | 82/275 | 29.8% | −68.4 | −136.4 |
| **`futlock`** | fees only | 140.1 | 79/275 | 28.7% | −31.7 | −46.6 |
| **`futlock`** | **fees + net funding** | 155.8 | **53/275** | **19.3%** | **−26.0** | **−95.9** |
| `futlock` | + abs. slippage | 110.5 | 97/275 | 35.3% | −71.0 | −142.2 |

> ### The answer to the question this round exists to ask
>
> **Both fixes are real, the dated future is clearly the better of the two, and neither comes close
> to recovering the pathwise guarantee.**
>
> On the main bundle the loss rate goes from round 3's **64/275 (23.3%)** — or **65/275 (23.6%)**
> against the honest, non-peeking baseline — to **55/275 (20.0%)** with a trailing-30 mean and
> **38/275 (13.8%)** with the dated-futures forward. Against round 2's frictionless **3/275 (1.1%)**,
> the best available fix closes **roughly 40% of the gap in count** and leaves a loss rate **twelve
> times** round 2's.
>
> **The tail improves much more than the count does, and that is the part worth having.** The
> worst-case loss falls from **−329 bp to −94 bp** (`fut`) or **−99 bp** (`trail30`) — a **3.5×**
> reduction — and the 5th percentile from **−60 bp to −26 bp**. Round 3's warning was that the
> failure mode "looks like bad luck for a long time"; a −94 bp worst case on a structure whose mean
> slack is +173 bp is a materially more survivable distribution than a −329 bp one, even at a similar
> frequency. **If anything is worth taking from this round into a risk limit, it is this line.**
>
> **And the fees-only column does not move at all.** 70–72/275 for every funding variant, and
> **79/275** for `futlock`, whose extra 6 bp of unnetted futures tickets makes it the *worst* row in
> that column. This is §6's prediction, confirmed on the actual sweep: **a forward construction
> cannot touch the fee floor, and the fee floor alone is a ~26% loss rate.**
>
> **One reading trap in this table, flagged rather than exploited.** `fut`'s fees-plus-funding count
> (38) is *lower* than its fees-only count (72) because its funding line is a −27 bp **credit** —
> §4.3's embedded basis carry trade. `futlock`, which cannot harvest that, sits at **53/275**, and
> **53/275 (19.3%) is the most defensible single number in this table**: a genuinely locked carry, an
> honest fee bill including the lost netting, and no term-premium harvesting.

### 4.6 The cost-widened executable band

`run_fwd_report.py` M6, mean over the 275 dates, as a fraction of notional:

| variant | frictionless | fees only | fees + funding | × frictionless |
|---|---|---|---|---|
| `r2` (round 3's own: 3.977% → 4.510%) | 3.977% | 4.642% | 4.510% | ×1.134 |
| `last` | 3.966% | 4.633% | 4.334% | ×1.093 |
| `trail30` | 3.970% | 4.641% | 4.375% | ×1.102 |
| **`fut`** | 3.954% | 4.630% | **4.205%** | **×1.063** |
| `futlock` | 3.954% | 4.689% | 4.453% | ×1.126 |

> Round 3's conclusion is unchanged and marginally softened: costs widen the model-free band by
> **6%–13%** rather than its 13%, and every widened version remains inside the 1–8%-of-notional
> industry range it was being checked against. **The frictionless band itself barely moves across
> forwards (3.954%–3.977%, a 0.6% spread)** — one more measurement of the same fact §4.3 and §6
> keep producing: the forward construction is not where this structure's economics live.

## 5. No-look-ahead — checked mechanically, with teeth in both directions

This thread has guarded against look-ahead in every round, and §1.4 records that it nevertheless
carried a real one through four independent audits. So the standard here is deliberately higher
than "the estimator is written to be trailing".

**Round 2's own C5 could not have caught this round's subject.** It corrupts each date's future
**index levels** and requires the bound, the strike and `S_t` to come back bit-identical. It passes,
and it never touches the funding series or the futures curve — which is exactly why §1.4's one-day
peek in `carry_d` survived it.

`run_fwd_c5.py` is C5 rebuilt for the forward construction, with **three** requirements rather than
two, on 8 dates spanning 2021-09-15 → 2026-05-06, each with its own past/future corrupted separately
(a single global corruption would poison later dates' own trailing windows and the test would fail
for the wrong reason):

| | what is corrupted | what must happen |
|---|---|---|
| **N1** | every funding record **and** every dated-futures bar dated strictly **after** the observation instant (24:00 UTC of day `t−1`) | `F_W`, `F_E`, `sup`, `inf`, `k_t`, `S_t` all **bit-identical**, for every honest estimator |
| **N2** | the same corruption | the realised funding cost **must move** — otherwise N1 is vacuous |
| **N1b** | **day `t` itself** — the 24 hours `carry_d` sums but which have not happened at the observation instant | **0** for every strictly-trailing estimator; **round 2's own must move**, and that movement *is* §1.4's look-ahead |
| **N3** | **day `t−1`** — the last fully observed day | **> 0** for every estimator whose window contains it (`last`, every trailing mean, and the futures curve); **0** for `r2`, which reads day `t` |

**N1b and N3 are new to this thread and they are the pair that matters.** N1 alone is passed
*trivially* by an estimator that silently ignores its own trailing window — a plausible off-by-one.
N3 is what separates "correctly ex ante" from "not reading the data at all"; N1b is the mechanical
confirmation of §1.4, and the two together say the same thing from opposite sides: **round 2's
forward reads the wrong day, not merely one day too few.** Round 2's own first C5 failed an
N2-style teeth check (a common multiplicative corruption cancels in a ratio payoff) and reported its
own failure; the corruption used here is **path-varying** from the start for exactly that reason.

`run_fwd_c5.py`, `n = 96`. Largest change in each ex-ante quantity, over the 8 dates
(`F_W`, `F_E` in USD; `sup`, `inf` in units of notional):

**N1 — corrupting the FUTURE (everything strictly after 24:00 on day `t−1`)**

| variant | max Δ`F_W` | max Δ`F_E` | max Δ`sup` | max Δ`inf` | max Δ realised funding |
|---|---|---|---|---|---|
| **`r2` (round 2's own)** | **2.52e+02** | **5.17e+02** | **5.89e−03** | **7.06e−03** | 2.23e−03 |
| `last` | **0.00e+00** | **0.00e+00** | **0.00e+00** | **0.00e+00** | 2.62e−03 |
| `trail7` | **0.00e+00** | **0.00e+00** | **0.00e+00** | **0.00e+00** | 2.56e−03 |
| `trail30` | **0.00e+00** | **0.00e+00** | **0.00e+00** | **0.00e+00** | 2.62e−03 |
| `trail60` | **0.00e+00** | **0.00e+00** | **0.00e+00** | **0.00e+00** | 2.64e−03 |
| `fut` | **0.00e+00** | **0.00e+00** | **0.00e+00** | **0.00e+00** | 2.64e−03 |

with `max |Δk_t| = max |ΔS_t| = 0.00e+00` throughout.

**N1b / N3 / N3b — which day does each estimator actually read?**

| corrupt only… | `r2` | `last` | `trail7` | `trail30` | `trail60` | `fut` |
|---|---|---|---|---|---|---|
| **day `t`** (has not happened at the observation instant) | **252** | 0 | 0 | 0 | 0 | 0 |
| **day `t−1`** (last funding day fully in the past) | 0 | **126** | **18.2** | **4.19** | **2.09** | 0 |
| **day `t−2`** (the 08:00 bar `fut` reads) | 0 | 0 | **23.3** | **5.38** | **2.68** | **177** |

*(entries are max `|ΔF_W|` in USD; a zero is exact.)*

| | result |
|---|---|
| **N1** — no look-ahead for `last`, `trail7/30/60`, `fut` | **PASS** (all exactly 0) |
| **N2** — the test has teeth (realised funding moves) | **PASS** |
| **N1b** — honest estimators ignore day `t`; round 2's own reads it | **PASS** |
| **N3** — every trailing funding estimator reads day `t−1`; `r2` and `fut` do not | **PASS** |
| **N3b** — `fut` reads the bar dated `t−2`, and only it does | **PASS** |

> **The middle table is the whole §1.4 finding in one row, and it needed a test that did not
> previously exist.** Corrupting **day `t`** — twenty-four hours that have *not happened* when `S_t`
> is observed — moves round 2's forward by up to **\$252 on `F_W` and \$517 on `F_E`**, moves its
> `sup` by `5.9e−03` of notional (**59 bp**, i.e. more than twice the entire fee bill), and moves
> **nothing else at all**. Every estimator this round adds is exactly zero on that row.
>
> Round 2's own C5 could not have produced this line: it corrupts index **levels**, and the defect
> is in the **funding series**. Four independent audits across two rounds passed over it. **The
> lesson generalises past this note: a no-look-ahead test only covers the inputs it actually
> perturbs, and "we corrupt the future" is not the same claim as "we corrupt every input's future".**
>
> The diagonal structure of the middle table is the second thing worth having. Each estimator moves
> on exactly the days its own window contains and nowhere else, and the magnitudes fall like `1/N`
> across the trailing means (126 → 18.2 → 4.19 → 2.09 for windows of 1, 7, 30, 60), which is what
> an average of `N` terms must do. That is a much sharper statement than "no look-ahead was found":
> it is a positive identification of what each construction reads.

## 6. Is the problem more fundamental than the estimator? — yes, and it is provable before any variant is run

§4's variants can only move the **funding** line. This section asks what the answer would be if the
funding line were removed *entirely* — a perfect, unattainable carry forecast — and it turns out the
question can be settled from round 2's own frictionless numbers, with no cost model and no forward
construction entering at all.

### 6.1 The tolerance curve of the frictionless slack

Round 2's superhedge slack on the 275 realised paths, before any cost
(`run_fwd_report.py` M7, computed from round 3's committed records):

| | value |
|---|---|
| mean | +175.3 bp |
| median | +113.1 bp |
| **p25** | **+28.9 bp** |
| **p10** | **+10.4 bp** |
| **p5** | **+3.1 bp** |
| **p1** | **+0.1 bp** |
| min | −0.8 bp |

and the toll that distribution can absorb:

| flat toll (bp of notional) | 0 | 5 | 10 | 11 | 20 | **29** | 40 | 60 | 100 |
|---|---|---|---|---|---|---|---|---|---|
| trials pushed below zero | 3 | 17 | 26 | 33 | 48 | **70** | 81 | 95 | 130 |
| … as a fraction of 275 | 1.1% | 6.2% | 9.5% | 12.0% | 17.5% | **25.5%** | 29.5% | 34.5% | 47.3% |

Read the other way:

| to hold the loss rate at | 1.1% (round 2's) | 5% | 10% | 20% |
|---|---|---|---|---|
| **the total cost must be below** | **0.1 bp** | 3.1 bp | 10.4 bp | 21.6 bp |

> ### The decisive number in this round
>
> **To restore round 2's 3/275 pathwise record, the entire cost of running the hedge would have to
> be under 0.1 basis points of notional.** Not 29. Not 10. **One tenth of one basis point.**
>
> The **option strips alone** cost **22.31 bp** with a standard deviation of 1.64 bp (round 3 §5.2),
> and *nothing about the forward construction changes that number materially* — the strips replicate
> `phi` and `psi`, whose shape is set by the marginals and the payoff, not by the carry. Even round
> 3's H6 VIP6 tier, which requires \$100m–\$3b of 30-day volume and cuts options from 3.0 bp to
> 1.0 bp, lands at a total of ~10.7 bp — which this table prices at a **~10% loss rate**, ten times
> round 2's.
>
> **So no forward-construction fix can recover the pathwise guarantee, and the proof does not
> require running one.** The funding line is at most a ±100 bp random variable added to a toll that
> is already an order of magnitude larger than the margin the guarantee has. §4 runs the variants
> anyway, because *how much* they recover is a real and useful number — but the ceiling on what they
> could possibly have recovered was fixed before they were built.

**And the sweep confirms both halves of the prediction directly.** The frictionless slack
distribution is essentially *the same distribution* under all seven forwards
(`run_fwd_report.py` M7):

| variant | mean | median | p25 | p10 | p5 | **p1** | min |
|---|---|---|---|---|---|---|---|
| `r2` | 175.3 | 113.1 | 28.9 | 10.4 | 3.1 | **+0.1** | −0.8 |
| `last` | 175.9 | 118.3 | 29.6 | 8.4 | 2.9 | **−0.0** | −0.1 |
| `trail7` | 175.5 | 121.4 | 27.9 | 8.5 | 3.0 | **+0.1** | −0.4 |
| `trail30` | 176.0 | 118.3 | 29.2 | 8.4 | 3.5 | **+0.1** | −0.1 |
| `trail60` | 175.9 | 116.1 | 28.0 | 8.4 | 3.2 | **−0.0** | −0.1 |
| `fut` / `futlock` | 175.4 | 119.5 | 28.3 | 7.5 | 4.1 | **+0.2** | −0.2 |

and the fees-only violation count is flat across every one of them (M5):

| variant | fees only | fees + funding | **fees with the funding line set to exactly zero** |
|---|---|---|---|
| `r2` | 72/275 | 64/275 | **72/275** |
| `last` | 70/275 | 65/275 | **70/275** |
| `trail30` | 70/275 | 55/275 | **70/275** |
| `fut` | 72/275 | 38/275 | **72/275** |
| `futlock` | 79/275 | 53/275 | **79/275** |

> **The third column is the whole answer to "is the problem more fundamental than the estimator?"**
> It is what happens under a *perfect, unattainable* carry forecast — the funding line identically
> zero — and it is **identical to the first column by construction**, because with funding removed
> the only cost left is the fee bill. **A carry forecast that was exactly right on every one of the
> 275 dates would still leave 70–79 trials out of 275 losing money.**
>
> And the mean frictionless slack is 175.3–176.0 bp and the 1st percentile is +0.1 bp under *every*
> forward. **Whatever puts mass at zero, it is not the forward.**

### 6.2 Why the margin is thin — complementary slackness, not bad luck

This is not an accident of BTC, of 2021–2026, or of the grid. It is what an **optimal** superhedge
is.

The hedge `H = phi + psi + delta·(X_E − X_W)` is read off the LP's dual, so it is the **cheapest**
function dominating the payoff subject to the two marginals and the martingale constraint. LP
optimality (complementary slackness) then forces

<pre>
  H(x_i, x_j)  =  f(x_i, x_j)      on the support of the optimal coupling.
</pre>

The hedge **touches the payoff exactly** on a set the model itself says carries all the mass of the
worst-case measure — round 2's own C1 measures the minimum node-level slack at `−1.7e−15`, i.e.
exactly zero, on the whole `256×256` grid. Any physical measure that charges neighbourhoods of that
contact set must therefore produce realised paths on which the pathwise margin is a few basis points.
`run_fwd_tightness.py` measures how much mass a neutral, marginal-consistent reference measure
(the independent coupling `q_W ⊗ q_E`) puts near it:

`run_fwd_tightness.py` P1, `n = 96`, on **69 dates** (4-weekly, 2021-03-24 → 2026-06-24) — the
fraction of `q_W ⊗ q_E`'s mass lying at node-level slack **below** each threshold:

| slack below | 0.1 bp | 1 bp | 3 bp | 10 bp | **29 bp** | 100 bp |
|---|---|---|---|---|---|---|
| **mean mass** | **3.48%** | 5.10% | 7.96% | 13.91% | **23.32%** | 42.68% |
| range across the 69 dates | 3.40–3.57% | 4.05–6.01% | 6.18–9.69% | 10.69–17.20% | 17.63–28.81% | 32.29–52.74% |

with the minimum node slack over the whole grid at **−2.3e−13** in the worst case, i.e. **exactly
zero** — the hedge touches the payoff, as complementary slackness requires.

> **The LP's own geometry predicts the empirical violation rate, to within two percentage points.**
> A neutral, marginal-consistent reference measure puts **23.32%** of its mass within 29 bp — round
> 3's measured fee bill — of the contact set where the superhedge touches the payoff exactly. The
> **measured** fraction of realised paths whose frictionless slack is below 29 bp is **25.5%**
> (§6.1). Those are the same number arrived at from opposite directions: one from the LP with no
> market data in it, the other from five years of realised BTC paths with no LP geometry in it.
>
> **The stability of the first column is the tell.** `3.40%–3.57%` across 69 dates, a 3× range of
> DVOL and five years — the contact set's size is a property of the payoff and the constraint
> structure, **not of the market regime, the forward, or the fee schedule**. Which is the same
> invariance round 2 kept finding (`width/σ_leg` constant across markets, legs and vol regimes),
> showing up once more in the one place it is unwelcome.

> ### The structural result, and it is the one worth carrying out of this round
>
> **A tighter model-free bound has a thinner pathwise margin.** The two are the same fact seen from
> opposite sides: the bound is tight *because* the superhedge touches the payoff, and it is exactly
> where it touches that the guarantee has no economic room left.
>
> That inverts round 2's own headline. Round 2's achievement was that the 2-leg forward-start
> structure gives an unusually **tight** band — `0.36×` its own midpoint against `30×` for the 4-leg
> cliquet, an 83× improvement in relative model-free uncertainty. **That very tightness is what
> makes its pathwise guarantee unusually fragile to costs.** Round 1's loose 4-leg cliquet would have
> absorbed a 29 bp toll comfortably; it was simply never worth trading for a different reason.
>
> **Model-free tightness and pathwise cost-robustness are in direct conflict** — a second conflict
> of exactly the same shape as round 3's own §6.2 finding that *model-free width and hedge
> boundedness* are in conflict. Two independent trade-offs, both discovered by trying to make this
> structure deployable, both pointing the same way: **the properties that make the bound interesting
> as mathematics are the properties that make it fragile as a trade.**

## 7. Honest audit — everything that is wrong, weak, or unverified

**C1. Every caveat of rounds 1, 2 and 3 is inherited unchanged**, because the data, the extraction,
the LP and the cost model are all theirs. In particular: the historical smile *shape* is frozen at
2026-08-23 and only its *level* is real (round 2 A4); the historical leg is 30 days while the live
leg is 35 (A6); there is no historical bid–ask at all (A3); the strip is priced as if every grid
node were a listed strike (round 3 B4); execution slippage is modelled, not measured (B3); margin
and liquidation are not priced (B7, B8). None of that is re-litigated here and **all of it still
applies to every number in this note.**

**C2. This round changes the FORWARD and nothing else.** It does not touch the payoff, the strike
rule, the marginals, the LP, the dual-to-hedge extraction, or a single fee constant. That is
deliberate — it is what makes §4 a controlled comparison — and it is also the reason this round
cannot answer any question about the *other* levers round 3 identified (the payoff cap of its §6.2,
the VIP fee tiers, the combo discount).

**C3. The dated-futures history is DAILY CLOSES, on an 08:00 clock, not the quote at the trial's own
instant.** `get_tradingview_chart_data` at `resolution=1D` gives one OHLCV bar per **08:00-to-08:00**
day (§2.4). The construction reads the bar dated `t−2`, whose close falls at 08:00 UTC on day `t−1`
— **16 hours before** the observation instant, so it is ex ante with margin. The price of that
margin is a **16-hour staleness**: the basis used is the one the market quoted the previous morning,
not the one it would quote at 00:00. That is the conservative direction (a stale forward is a worse
forward, so §4's dated-futures rows are if anything understated), but it is real and it is not
measured. It is also a *traded* price, not a mid, and it carries whatever last-trade noise a
thinly-traded contract had at that instant. The weeklies in the archive
are thin; the monthlies and quarterlies that actually bracket the 30- and 60-day targets are not.
**No historical bid–ask exists for the futures either**, so §4's `futlock` rows charge execution at
the *live* chain's median relative futures spread (1.62 bp) applied uniformly to every historical
date — the same modelling compromise round 3 made for options, with the same warning: read the
slippage line as an order of magnitude, not a measurement.

**C4. The futures basis is interpolated, the interpolation is a modelling choice, and the gaps it
spans are wide.** Log-basis, linear in maturity — exact when the carry rate is piecewise constant in
maturity, not exact otherwise. All 550 targets (275 dates × 2 horizons) were **bracketed**, none
extrapolated, which is the weakest demand that could have been made of it. But the bracket is not
tight: the 30-day target is interpolated across a gap of **28.6 days on average** and the 60-day
target across **61.8 days** (§2.3), because Deribit's calendar is weeklies, then a monthly or two,
then quarterlies. A different interpolant (linear in the rate, or a spline) would move the numbers,
by an amount **not measured here**. On the live structure this caveat vanishes entirely — the two
legs *are* two listed expiries.

**C5. `futlock`'s "carry is locked" claim is exactly true for the two static legs and only
approximately true for the dynamic one.** The static legs are bought at `t` at the very prices the
forward curve was read from, so their credit and their cost are literally the same number and
cancel identically — that is arithmetic, not modelling. The dynamic leg is opened at `W`, and its
residual is the genuine, measured error between the basis forecast at `t` and the basis quoted at
`W`. What is **not** modelled is that a real desk holding a future maturing at `W` or `E` when the
hedge's own window does not align with a listed expiry would have to **roll**, and a roll has its
own cost and its own basis risk. On the **live** structure this does not arise (§2.3: the listed
futures expire on exactly the option expiries). On the **historical** `[t+30, t+60]` leg it does,
and it is not priced. This is the single largest unmodelled item in `futlock` and it moves in the
direction of *more* cost.

**C5b. One defect of this round's own was found, fixed, and re-run rather than tidied away.** §2.4:
the first draft of the dated-futures curve mixed Deribit's 08:00-aligned chart bars with the
midnight-aligned funding-archive index, producing an eight-hour look-ahead and a 158 bp spurious
basis. It was caught by a plausibility check — a contract expiring in eight hours cannot trade 7%
below spot — not by any test in the suite, which is itself worth recording. §4's dated-futures rows
are computed **after** the fix, from a re-solve of all 275 dates
(`run_fwd_backtest.py … futfix` → `run_fwd_vmerge.py`), and the fold refuses to proceed unless every
forward-independent field is bit-identical between the two runs.

**C6. The one-day look-ahead of §1.4 is reported and removed, not retro-corrected.** Rounds 2 and 3's
published numbers were computed with it and are reproduced with it here (the `r2` variant), because
the point of the baseline is to reproduce what was published. The honest baseline is the `last`
variant, and §3.4 shows the peek was worth about **10 bp of forecast-error dispersion in the
baseline's favour** on the 275 backtest dates. Any claim of the form "the fix improves on round 2
by X" should be read against `last`, not against `r2`, and both are carried through every table for
exactly that reason.

**C7. Round 3's §6.3 numbers are confirmed, and its window count is not.** §3.2 reproduces
127.62 / 86.19 / 62.95 bp to two decimals on the sample "lookback 30 d, window `[t+30, t+60)`",
which has **1,912** windows; round 3 reported "1,942 overlapping 30-day windows", which is the count
of a *different* sample (`[t, t+30)`). A mislabel, not an error in the numbers.

**C8. Newey–West lag 17 is inherited, not re-chosen.** Every `σ` in §4 uses round 2's own lag for
the 275-date panel, so that before/after is one estimator's comparison and not two procedures'.
The 60-day windows overlap so heavily that 275 weekly dates carry only ~33 independent observations
(crypto round 1 A6); that is a property of the sample, not of this round, and it means every `σ`
here is a soft number.

**C9. What was NOT done.** No ETH (round 3's B11 is unchanged — and ETH's ±1.0%-per-8h funding cap
means its funding noise would be *larger*). No live-chain **re-solve** of the band at `n = 256`
under the dated-futures forward: §2.5 measures the input difference (the leg forward ratio moves by
**0.55 bp**, and 0.55 bp on a 333.5 bp band is ~0.2%), but the LP was not re-run to confirm the
band moves by the amount that implies. No
backtest of round 3's §6.2 call-spread reformulation, which is still the obvious next round (its
B8b). No re-run of the `inf` side's own forward sensitivity beyond what §4's M6 reports.

## 8. Verdict

**On the diagnosis — the estimator is as bad as round 3 said, and it had a second defect nobody had
looked for.** Round 2's forward is `F_u = S_t·exp(carry_d·u)` with `carry_d` a **single UTC day's**
perpetual funding, held flat to 30 and 60 days (`p19f_shortchain.walk_forward` lines 268–271). On
the real archive that day's rate has a standard deviation **2.7× its own mean** and an
autocorrelation that decays from +0.73 at one day to **+0.20 at thirty** — noisy and mean-reverting,
so a snapshot carries almost no information about the average it is asked to predict. And it sums
day `t`'s **own** `interest_1h` records, which are not complete until 24:00 UTC on day `t`, while
`S_t` is the level at 00:00 — a **one-day look-ahead** that survived four independent audits because
round 2's C5 corrupts index *levels* and the defect is in the *funding series*. §5's N1b moves round
2's `F_E` by **\$517** and its `sup` by **59 bp of notional** by corrupting day `t` alone, and moves
nothing else at all.

**On round 3's own unreproducible table — it is correct, and now committed.** Round 3's §6.3
(127.6 / 86.2 / 63.0 bp) had no script; its audit 1 flagged that and could not reproduce it. It
reproduces to **two decimals** (127.65 / 86.22 / 62.97) once the sample is pinned: lookback 30 d,
forecast window `[t+30, t+60)`, **n = 1,912** — round 3's stated "1,942" belongs to a different
window. The table is also **12% sample-sensitive**, which is why this round's headline uses a
90-day-lookback common sample on which all seven estimators are scored on identical dates.

**On round 3's audit item B5 — "cannot be measured with the data in this repository" is false, and
the reason is one line of API behaviour.** `get_instruments(expired=true)` returns only instruments
that expired in the last **day** (probed 2026-08-23: exactly one row), which is presumably what the
earlier round saw. But `get_tradingview_chart_data` serves the **full history of an expired dated
future when the instrument is named explicitly**. 294 of 313 guessed Friday-expiry BTC futures came
back, 14,145 traded bars, **100% coverage of all 275 backtest dates with both horizons bracketed and
never extrapolated**. B5 is closed.

**On this round's own defect, recorded rather than tidied away.** Deribit's daily chart bars are
**08:00-UTC aligned**, not midnight-aligned. The first draft mixed them with the midnight-aligned
funding archive and produced an **eight-hour look-ahead** and a **158 bp spurious basis** — on
2021-04-22 a contract expiring in eight hours appeared 7% below spot. It was caught by a plausibility
check, not by any test in the suite. It **cancels in `b(60) − b(30)`**, which is exactly and only
what the LP payoff sees, so the *bound* was never wrong — only `X_W`, `X_E`, the strip strikes and
the futures-implementation residual. Fixed by reading the bar dated `t−2` and measuring the basis
against the **perpetual's own bar from the same clock**; basis dispersion falls **164/176 → 57/49 bp**
and all 275 dates were re-solved.

**On the two fixes — both are real, the dated future is clearly better, and the honest baseline is
worse than round 3's published one.** Removing the look-ahead alone makes round 2's estimator
*worse* (forecast-error dispersion **98.47 → 124.47 bp**), so round 3's number was flattered by a
day it should not have read. Against that honest baseline:

| | `fund_net` sd | loss rate (fees + funding) | worst trial |
|---|---|---|---|
| `last` — honest baseline | 124.47 bp | 65/275 (23.6%) | −226 bp |
| **`trail30`** — candidate (a) | **88.13 bp** | **55/275 (20.0%)** | **−99 bp** |
| **`fut`** — candidate (b), perp implementation | **66.52 bp** | **38/275 (13.8%)** | **−94 bp** |
| **`futlock`** — candidate (b), futures implementation | **49.48 bp** | **53/275 (19.3%)** | **−96 bp** |
| *(round 2, frictionless)* | — | *3/275 (1.1%)* | *−0.8 bp* |

**Candidate (b) wins, and it wins for a structural reason rather than a statistical one.** A trailing
mean is still a *forecast*; a dated future is a *price*, and when the legs are actually run on it the
static legs' carry credit and carry cost are **the same number** and cancel identically, leaving only
the dynamic leg's basis-forecast residual. That is why `futlock`'s dispersion (49.48 bp) sits *below*
the 62.4 bp irreducible floor of any perpetual-funding forecast: it is no longer the same problem.
The window length `N` was tested rather than assumed — the sweep is flat from `N ≈ 30` to `N = 90`,
so round 3's suggested 30 is within 5% of the best available and the answer would not have changed at
14 or 60.

**Two honest deductions from candidate (b)'s headline.** `fut`'s **38/275** is partly a **carry trade,
not a hedging improvement**: crediting the futures basis while paying perpetual funding harvests a
term premium worth ~19.5 bp per leg, which is real money and real risk but is not the theory working
better. `futlock`, which cannot harvest it and which pays 6 bp more in fees because two dated futures
do not net into one perpetual position, lands at **53/275 (19.3%)** — **the most defensible single
number this round produces.**

**On whether either fix recovers the pathwise guarantee — no, and the reason is not the estimator.**
This is settled independently of any variant, from round 2's own frictionless numbers. Its superhedge
slack has a **1st percentile of +0.1 bp** and a 5th of **+3.1 bp**. To hold the loss rate at round
2's 1.1%, **the entire cost of running the hedge would have to be under 0.1 basis points of
notional**. The option strips alone cost **22.3 bp**, and the sweep shows the fee bill is the same
number — **29.38 to 29.42 bp** — under six of the seven forwards. Setting the funding line to
*exactly zero*, a perfect and unattainable forecast, still leaves **70–79 of 275 trials losing
money**. The frictionless slack distribution is the same distribution under all seven forwards
(mean 175.3–176.0 bp, p1 ≈ +0.1 bp).

**Why the margin is that thin is a theorem, not an accident, and this is the result to carry
forward.** An optimal superhedge read off an LP dual **touches the payoff exactly on the support of
the optimal coupling** — complementary slackness, and round 2's own C1 measures the minimum node
slack at `−1.7e−15`. A neutral, marginal-consistent reference measure puts **23.32%** of its mass
within 29 bp of that contact set, against a **measured 25.5%** of realised paths whose frictionless
slack is below 29 bp: the LP's geometry predicts the empirical violation rate to within two
percentage points, from opposite directions. And the contact set's size is **3.40–3.57% across 69
dates and a 3× DVOL range** — a property of the payoff and the constraints, not of the market.

> **The structural statement, which inverts round 2's own headline: a tighter model-free bound has a
> thinner pathwise margin.** The bound is tight *because* the superhedge touches the payoff, and it
> is exactly where it touches that the guarantee has no economic room. Round 2's achievement was that
> the 2-leg forward-start structure gives an unusually **tight** band — `0.36×` its midpoint against
> `30×` for the 4-leg cliquet, an 83× improvement. **That very tightness is what makes its pathwise
> guarantee fragile to costs.** Round 1's loose 4-leg cliquet would have absorbed a 29 bp toll
> comfortably; it was simply unattractive for a different reason.
>
> This is the **second** trade-off of exactly this shape the applied bridge has turned up. Round 3's
> §6.2 found that **model-free width and hedge boundedness** are in direct conflict (capping the
> payoff cuts `Δ_max` 18× and widens the band 26%). This round finds that **model-free tightness and
> pathwise cost-robustness** are in direct conflict. Two independent trade-offs, both discovered by
> trying to make this structure deployable, both pointing the same way: **the properties that make
> the bound interesting as mathematics are the properties that make it fragile as a trade.**

**On what did get repaired.** Round 3's measure-free result — `0.60 σ` frictionless, `0.42 σ` on
fees, `0.24 σ` on the harshest bundle — comes back to **`0.66 σ`** (fees + funding, `fut`) and
**`0.39 σ`** on the harshest, with all 28 variant × bundle rows inside the bound. Part of that is a
higher `sup` (+0.9%) and part is the basis carry trade, so `futlock`'s **`0.55 σ`** is the sober
figure; either way, **costs no longer meaningfully weaken round 2's measure-free result.** The
cost-widened band improves from round 3's ×1.134 to **×1.063** and stays inside the 1–8% industry
range. And the **worst-case trial improves 3.5×, from −329 bp to −94 bp**, with the 5th percentile
from −60 bp to −26 bp. If one line survives into a risk limit, it is that one.

### Should the paper-trading bot be built now?

> **No — not as a pathwise hedge, and not yet as anything. One further piece of work is needed
> first, and this round has identified precisely what it is.**
>
> **What is now settled and does not need revisiting.** The forward construction is fixed and the
> best available version is a real, market-observed, maturity-matched dated future that **exists at
> exactly the live structure's own two expiries** (`BTC-25SEP26` at 0.32 bp of quoted spread and
> \$434m open interest; `BTC-30OCT26` at 1.29 bp) and that **agrees with round 2's independent
> parity-implied leg forward to 0.55 bp**. Round 3's B5 is closed, its §6.3 is reproduced and
> committed, a one-day look-ahead in round 2 and an eight-hour one in this round's own first draft
> are found and removed, and five mechanical no-look-ahead checks pass. **None of that is the
> blocker.**
>
> **The blocker is that the structure is not a pathwise-dominating hedge on a real exchange and no
> forward construction can make it one.** At the standard fee tier it loses money on **19–14% of
> historical trials** with the best fix, against round 2's 1.1%, and a *perfect* carry forecast would
> still leave **~26%**. Anything engineered around the sentence "the superhedge dominates on every
> path" would be engineered around a claim that is true in the model and false on the exchange —
> round 3 said this and this round has now shown the claim cannot be rescued from the direction it
> was hoped it could be.
>
> **What the honest next round is, and why it is the right one rather than a fourth attempt at this
> one.** Round 3's §6.2 found that capping the **payoff** — trading the forward-start **call spread**
> a desk would write anyway — cuts the maximum dynamic position **18×** with node-level domination
> still exact, at the price of a 26% wider band. It priced that on the **live chain only, at one grid
> size, and never backtested it** (its own audit item B8b). That is now the single highest-value
> open question, for a reason this round supplies: **a wider band is a thicker pathwise margin.**
> §6.2's mechanism says the contact set is where the margin vanishes, and a deliberately looser
> superhedge stands further from its payoff — so the call spread should trade 26% of band width for
> exactly the cost-robustness the naked call lacks. **That is a testable prediction, it runs on
> machinery that already exists, and it is the first thing in four rounds that could plausibly move
> the 26% fee floor.**
>
> **If it works, the bot is worth building on the spread, with the dated-futures forward and the
> `futlock` implementation, sized as a statistical edge rather than a guarantee. If it does not, the
> honest conclusion is that this structure is a model-risk instrument and not a trade, and the
> engineering effort should not be spent.** Either way the answer is one bounded round away, and it
> should be obtained before any bot is written.

## 9. Reproducing this

**One new market-data pull, public and unauthenticated like every other in this project.**
`p19h_fetch_futures.py` reads Deribit's `public/get_tradingview_chart_data` for 313 guessed
dated-future instrument names and keeps the 294 that return traded bars. No API key, secret or
token is used or stored, and the whole tree was scanned for credential-like patterns before push.
Everything else reuses round 1's committed `data_crypto/` verbatim. `numpy` + `scipy` (HiGHS), no
network access at run time, no random seeds.

```
cd applications/problem19_mot_bridge

# 1. the dated-futures history (the only new fetch; ~4 min, network)
python p19h_fetch_futures.py 2021 2027      # -> data_crypto/btc_dated_futures_daily.json

# 2. the funding-forecast-error study, including the reconciliation of round 3's
#    own section 6.3 (whose script was never committed).  Seconds, no LP.
python run_fwd_estimators.py btc            # -> fwd_estimators_btc_log.txt

# 3. dated-futures coverage + the live-chain instrument check.  Seconds, no LP.
python run_fwd_futcheck.py 7                # -> fwd_futcheck_btc_log.txt

# 4. THE LONG ONE: the 275-date walk-forward, re-solved once per forward
#    construction.  6 distinct forwards x 2 LPs x 275 dates.  ~50 min.
#    Run it as one process if the machine allows:
python run_fwd_backtest.py 96 7 r2,last,trail7,trail30,trail60,fut,futlock
#    ...or as bounded chunks, which is what this laptop needed.  The chunks are
#    contiguous and disjoint, and the merge REFUSES a duplicate date:
python run_fwd_backtest.py 96 7 r2,last,trail7,trail30,trail60,fut,futlock 0 6
#      ... parts 1,2,3,4,5 ...
python run_fwd_merge.py                     # -> fwd_backtest_btc.json + L0

# 4b. OPTIONAL, and the path this round actually took: re-solve a SUBSET of
#     variants into a tagged file and fold it back.  This is how the two
#     dated-futures rows were re-run after the 08:00 fix of section 2.4
#     without re-solving the five funding-rate rows.  The fold refuses to
#     proceed unless every forward-INDEPENDENT field is bit-identical.
python run_fwd_backtest.py 96 7 fut,futlock 0 1 futfix
python run_fwd_vmerge.py futfix             # -> fwd_vmerge_btc_futfix_log.txt

# 5. every table in sections 4 and 6, as pure post-processing of step 4.
python run_fwd_report.py                    # -> fwd_report_btc_log.txt

# 6. the mechanical no-look-ahead test (section 5).  ~4 min.
python run_fwd_c5.py 96                     # -> fwd_c5_btc_log.txt

# 7. the complementary-slackness diagnostic behind section 6.2.  ~2 min.
python run_fwd_tightness.py 96 28           # -> fwd_tightness_btc_log.txt
```

**`futlock` shares `fut`'s LP solve.** The two variants differ only in how the forward legs are
*implemented*, not in the forward itself, so `run_fwd_backtest.py` caches the solve on
`(F_W, F_E)` and computes both from it. That is a speed device with no effect on any number: the
two rows' `sup`, `inf` and `slack_up` columns are bit-identical by construction, which is itself a
readable check that the caching is doing what it claims.

**Reused from rounds 1–3, imported and not copied**: `p19b_svi.py`, `p19b_marginals.py`,
`p19b_chain.py`, `p19e_deribit.py`, `p19e_slices.py`, `p19e_backtest.py` (including `nw_se`),
`p19e_hedge.py`, `p19f_shortchain.py` (`cached_marginals`, `fit_slices_cached`, `leg_sigma`, and
the `SPX_FS` constants that fix the vol-matched strike), and **`p19g_costs.py` in its entirety and
unmodified** — every fee rate, the 12.5%-of-premium cap, the Carr–Madan strip decomposition, the
delivery-fee pricer and the slippage brackets are round 3's, byte for byte. **New in this round**:
`p19h_forward.py`, `p19h_futcurve.py`, `p19h_variants.py`, `p19h_fetch_futures.py`, and the eight
`run_fwd_*.py` drivers (`estimators`, `futcheck`, `backtest`, `merge`, `vmerge`, `report`, `c5`,
`tightness`).

**No file from rounds 1, 2 or 3 was modified.** `run_fwd_backtest.py` re-implements the per-date
loop for the same reason round 3 did (it needs the hedge's `phi`, `psi`, `delta` vectors, and it
needs to run several forwards off one set of marginals), and that duplication is exactly why the
**L0 harness-equivalence check against round 3's own committed per-date records runs first, before
any new number is reported** — as round 3's H0 did against round 2, and round 2's §4.1b against
round 1.

**A note on this machine, because it cost real time again.** Round 3's §9 warns "run these one at a
time"; that warning is correct and this round re-learned it. The 275-date sweep was started as one
background process, appeared to have died (its stdout was block-buffered and its log stayed at zero
bytes, and a process query returned empty once, transiently), a chunked re-run was launched
alongside it, and the two then competed for a 7.3 GB laptop until the duplicate was killed. The
chunking machinery survives as the robust path and is documented above; the recommendation is to use
it.
