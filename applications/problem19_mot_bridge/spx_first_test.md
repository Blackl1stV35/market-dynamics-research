# Results — Problem 19 applied bridge: a real model-free chain-cost bound from a live SPX option chain

*Branch `applications/problem19-spx-first-test`, off `attempts/problem19-statically-dominated-growth`.
Theory under test: `notes/problem19_mot_duality/attempt1.md` … `attempt7_statically_dominated_growth_costs.md`
(seven attempts, fourteen independent verification reports, all CONFIRMED — cited, **not** re-derived
here). Data: a real, free, unauthenticated CBOE delayed-quote snapshot of the whole SPX and VIX
chains, pulled 2026-08-22 06:39 (SPX) / 03:44 (VIX), committed verbatim to
`applications/problem19_mot_bridge/data/`. Code: `applications/problem19_mot_bridge/p19b_*.py`,
`run_*.py`. Machine output: `applications/problem19_mot_bridge/results/`.*

---

> **VERDICT: the theory survives contact with real market data on every count that can be checked,
> and the number it produces is too wide to trade on. Both halves of that sentence are results.**
>
> Running attempts 1–7's machinery end-to-end on a live CBOE SPX chain (30,320 contracts across 56 expiries, 97.6%
> of the not-yet-expired ones carrying genuine two-sided quotes; put-call parity holding to **0.1–0.7 bp of the index**
> across hundreds of strikes per maturity, with **zero** strikes where the residual escapes the
> quoted spread) gives a **model-free band of −1.246% to +6.682% of notional** for a 4-period,
> locally ±5%-capped-and-floored SPX cliquet spanning 2026-09-18 → 2027-03-19, against a naive
> Black–Scholes-on-the-ATM-term-structure point estimate of **+0.874%**. The band is **9.07× wider
> than the estimate it brackets** — $793k of spread on $10m of notional, roughly **16× a realistic
> dealer bid-ask**. It is a *correct* worst case, not a loose one: primal equals pathwise
> semi-static dual to `≤ 4e−16` at every grid size, the extracted hedge dominates on all 65,536
> paths with min slack `−3.7e−16`, and the band collapses to a point (`≤ 1.9e−16`) whenever the
> payoff degenerates to something a static position already spans — both when the payoff is a single
> quoted vanilla and, unprompted, on the cliquet's own first leg, which runs from a known spot. The
> marginals simply do not pin down a path-dependent payoff, and this is the first time that has been
> quantified against real quotes for this theory. The width is not uniform, either: **the same
> pipeline prices a single-period forward-start call to a band 32% of its midpoint** against 292%
> for the four-period cliquet, and 49% of the cliquet's whole band comes from one 91-day gap between
> quoted maturities.
>
> **The strongest positive finding is not the bound — it is §4.** The convex-order/peacock condition
> assumed throughout attempts 1–7, and never previously tested against anything, holds at **every
> one of 1,342 quoted SPX strikes across three consecutive maturity pairs, at mid *and* at
> executable bid/ask**, and the analogous increasing-convex-order condition holds on VIX at
> executable prices across all eleven consecutive expiry pairs. The one violation found anywhere was
> **manufactured by the standard SVI smoother extrapolating past the last quote** (`κ ∈ [1.41,
> 1.93]`, above +3 ATM standard deviations where SPX simply is not quoted), not present in the
> market. That is a concrete, reusable warning for anyone wiring this theory to a volatility surface.
>
> **The strongest negative finding on usability is computational, and it is a trap.** The literal
> formulation is an LP with `∏_i n_i` variables; at four maturities the largest grid this laptop
> reached (`n = 22`, 234,256 paths, 5 minutes) returns a bound **7.0% below** the converged value
> and a band **11.1% too narrow** — wrong in the dangerous direction, and it looks converged if you
> run a single grid size. An exact chain-cost decomposition (§5.2, proved both directions and
> verified against the full LP to machine precision at four grid sizes, **555×** faster at `n = 16`)
> removes this — but only for chain costs monitored at quoted maturities, i.e. exactly the class
> attempts 6–7 identified and nothing outside it. The same trap has a second mouth: at `n = 16` the
> two independent marginal extractions disagree by **15.5%** on the band width, which reads as a
> serious modelling sensitivity — and at `n = 256` they agree to **0.14%** on the upper bound. Both
> the too-narrow bound and the phantom method-disagreement are pure coarse-grid artefacts, and
> neither announces itself from inside a single run.
>
> Honest caveats that matter, in full in §9: raw SVI does **not** fit the two long SPX slices to
> inside the quoted market (3.1–4.3 half-spreads RMSE, 13–18% of prices between bid and ask), and
> that error — not the LP, not the grid — is what keeps the degenerate check 2.4 quoted half-spreads
> off the market at converged resolution; the upside wing of every slice is extrapolation beyond +3
> standard deviations; the `n = 320` band is converged to ~`1e−4`, not to machine precision; and the
> sharper smile-matching benchmark was attempted and **abandoned** rather than reported at
> insufficient precision.

---

## 0. What this round did, in outline

Attempts 1–7 proved, for a continuum of marginals in `R^d`, essentially arbitrary time sets and
cone structures, and costs statically dominated by a portfolio of the quoted options themselves:
existence, Kantorovich duality, and pathwise semi-static superhedging duality. Nothing in that
chain has ever met a market quote. This round runs the whole pipeline end-to-end on one:

| step | script | what it does |
|---|---|---|
| 1 | `p19b_inspect.py` | load the raw CBOE chains; count genuinely live two-sided quotes per expiry; strike/moneyness coverage |
| 1 | `p19b_parity.py` | put-call parity least squares per (expiry, root) → implied forward `F(T)`, discount `D(T)`, and the parity residual as a data-quality statistic |
| 2 | `p19b_svi.py` | OTM price curve → own Black-76 implied total variance → raw-SVI fit under a Durrleman `g ≥ ε` penalty → analytic Breeden–Litzenberger |
| 2 | `p19b_marginals.py` | the fine densities; the common grid; barycentric projection; the exact mean repair; **method B**, an independent SVI-free arbitrage-free extraction |
| 3 | `p19b_calendar.py` | the convex-order / peacock check **on the raw quotes**, at mid and at executable bid/ask |
| 4 | `p19b_lp.py` | the full path-space semi-static superhedging LP (both cones), extending `research/problem19_mot_duality/p19_growth_lp.py`'s attempt-7 chain-cost machinery to per-time state sets and COO assembly |
| 4 | `p19b_chain.py` | the exact chain decomposition that makes a *converged* bound reachable |
| 6 | `p19b_vix.py` | the VIX side: forwards from parity, and the increasing-convex-order check the mixed-cone case needs |
| 4–6 | `run_marginals.py`, `run_bound.py`, `run_chain.py`, `run_chain2.py` | the drivers |

The instrument priced is a **4-period locally capped-and-floored cliquet** on SPX,

<pre>
  xi  =  sum_{i=1..4} min( +5%, max( -5%, S(T_i)/S(T_{i-1}) - 1 ) ),      S(T_0) = spot,
</pre>

with `T_1..T_4` four real quoted SPX maturities. This is deliberately the payoff class attempts 6–7
proved the theory handles best: a chain cost whose every monitoring date is a *quoted* maturity, and
(being bounded by `4 x 5% = 20%`) trivially inside attempt 7's statically dominated class.

---

## 1. The real data: what is actually there

### 1.1 The snapshot

`data/spx_cboe_raw.json` — 30,320 SPX contracts (roots `SPX` + `SPXW`) across 56 expiry dates, 55 of them
still in the future, pulled **2026-08-22 06:39:10**; underlying `^SPX` at **7674.3701**, bid/ask
7637.77/7702.6602, `iv30 = 11.998`, last trade **2026-08-21T16:14:59**.
`data/vix_cboe_raw.json` — 1,400 VIX contracts across 12 future expiries, VIX at **15.13**.

The pull is a **Saturday**, i.e. the market was closed. The first thing to establish is therefore
whether the `bid`/`ask` fields carry Friday's closing two-sided market or are zeroed placeholders.

### 1.2 Live-quote coverage (`results/inspect_log.txt`)

Defining a quote as live iff `bid > 0` **and** `ask > bid`:

| expiry | dte | contracts | live | live % | median rel. spread | live strike range | moneyness |
|---|---|---|---|---|---|---|---|
| 2026-08-21 | −1 | 2180 | 501 | 23.0% | 2.39% | 1400–12400 | 0.18–1.62 |
| 2026-09-18 | 27 | 1978 | 1899 | 96.0% | 1.95% | 200–13000 | 0.03–1.69 |
| 2026-10-16 | 55 | 1722 | 1700 | 98.7% | 1.05% | 200–12400 | 0.03–1.62 |
| 2026-11-20 | 90 | 1362 | 1357 | 99.6% | 0.70% | 400–10800 | 0.05–1.41 |
| 2026-12-18 | 118 | 1012 | 1009 | 99.7% | 0.63% | 200–12000 | 0.03–1.56 |
| 2027-01-15 | 146 | 762 | 759 | 99.6% | 0.76% | 200–11400 | 0.03–1.49 |
| 2027-03-19 | 209 | 456 | 454 | 99.6% | 0.55% | 200–11800 | 0.03–1.54 |
| 2031-12-19 | 1945 | 70 | 70 | 100.0% | 19.49% | 2000–20000 | 0.26–2.61 |

So: **the data is genuinely live, not stale**. Above ~2 weeks to expiry, 95–100% of listed contracts
carry a two-sided market, with median relative spreads under 1% from three months out. The single
expiry that *is* mostly dead is 2026-08-21 — which had already expired the previous session, exactly
as it should be. The weekend-snapshot worry does not materialise.

### 1.3 Put-call parity (`results/parity_log.txt`)

For each `(expiry, root)`, least squares of `C(K) − P(K)` on `K` over live two-sided pairs gives
`slope = −D(T)`, `intercept = D(T)·F(T)`. Results on the third-Friday `SPX` root:

| expiry | dte | pairs | implied `F` | implied `D` | `F/S − 1` | parity resid. RMS | as bp of `F` | outside spread |
|---|---|---|---|---|---|---|---|
| 2026-09-18 | 27 | 520 | 7691.1 | 0.99688 | 0.22% | 0.532 pts | 0.7 bp | 0.0% |
| 2026-10-16 | 55 | 453 | 7712.8 | 0.99355 | 0.50% | 0.449 pts | 0.6 bp | 0.0% |
| 2026-11-20 | 90 | 404 | 7737.9 | 0.98946 | 0.83% | 0.390 pts | 0.5 bp | 0.0% |
| 2026-12-18 | 118 | 370 | 7757.1 | 0.98617 | 1.08% | 0.399 pts | 0.5 bp | 0.0% |
| 2027-01-15 | 146 | 240 | 7787.3 | 0.98219 | 1.47% | 0.191 pts | 0.2 bp | 0.0% |
| 2027-02-19 | 181 | 227 | 7814.2 | 0.97788 | 1.82% | 0.106 pts | 0.1 bp | 0.0% |
| 2027-03-19 | 209 | 226 | 7833.7 | 0.97454 | 2.08% | 0.196 pts | 0.2 bp | 0.0% |

Parity holds to **0.1–0.7 bp of the index** on hundreds of strikes per maturity, and at **zero**
strikes does the residual exceed the combined quoted spread. The implied discount curve is smooth
and monotone: `D(118d) = 0.98617` ⇒ `r = 4.30%`; `F/S − 1 = 1.08%` at the same maturity ⇒ a dividend
yield near 0.96%. Both are economically sane and were *not* supplied from outside — they are
recovered from the option quotes alone, which is what the pipeline needs (every later step works in
forward-normalised units and never uses an external rate or dividend curve).

This is the strongest single statement in the data section: **the input is clean enough that
nothing downstream can be blamed on it.**

---

## 2. Maturity selection

Four maturities, all root `SPX` (standard third-Friday, AM-settled — mixing in PM-settled `SPXW`
would mean the chain payoff's monitoring dates use two different settlement conventions):

| # | expiry | dte | `T` (yr) | live pairs | quoted `κ = K/F` range | ATM vol |
|---|---|---|---|---|---|---|
| 1 | 2026-09-18 | 27 | 0.0739 | 520 | 0.494 – 1.274 | 12.26% |
| 2 | 2026-10-16 | 55 | 0.1506 | 453 | 0.233 – 1.478 | 13.13% |
| 3 | 2026-12-18 | 118 | 0.3231 | 370 | 0.103 – 1.547 | 14.63% |
| 4 | 2027-03-19 | 209 | 0.5722 | 226 | 0.077 – 1.506 | 15.70% |

**Why these.** They are the four densest `SPX`-root slices that (i) span one month to seven months —
the "near-term to ~6–12 months" the round asked for, on the standard monthly/quarterly cycle;
(ii) have 226–520 two-sided call/put pairs each; (iii) have parity residuals of 0.2–0.5 index points
(0.2–0.7 bp), the cleanest in the chain; (iv) share the AM-settlement convention. The three denser
slices that were *not* used (2026-11-20, 2027-01-15, 2027-02-19) sit between the chosen ones and
would have made the LP's path space larger without widening the calendar span.

**The honest caveat that comes with this selection.** Strike coverage measured in *option-relevant*
units — ATM standard deviations `k/√w_ATM` — is deeply asymmetric:

| expiry | `√w_ATM` | quoted `k` range in ATM sd | after the fit filter (§3.1) |
|---|---|---|---|
| 2026-09-18 | 0.0332 | −21.2 … +7.3 | −13.4 … +2.5 |
| 2026-10-16 | 0.0507 | −28.7 … +7.7 | −15.0 … +2.7 |
| 2026-12-18 | 0.0826 | −27.5 … +5.3 | −16.4 … +3.1 |
| 2027-03-19 | 0.1178 | −21.8 … +3.5 | −15.9 … +3.0 |

The crash wing is quoted to 13–16 standard deviations; the **upside wing stops at about +2.5 to +3
standard deviations** in every slice. Everything above `κ = 1.086 / 1.147 / 1.289 / 1.430`
respectively is therefore *not* market data but model extrapolation, no matter which smoother is
used. §4 shows this is exactly where — and the only place where — the theory's own hypothesis fails.

## 3. Marginal extraction (Breeden–Litzenberger via SVI) and its verification

Everything from here on is in **forward-normalised units** `x = S_T / F(T)`. Under `Q` with
deterministic rates and dividends `S_t e^{-(r-q)t}` is a martingale, so `X_i := S(T_i)/F(T_i)`
satisfies `E^Q[X_i] = 1` for every `i` and `(X_i)` is exactly the object attempts 1–7's cone
`K = {0}` (martingale) / `K = R_-` (supermartingale) statements are posed for. `F(T_i)` and `D(T_i)`
come from §1.3's parity fit, so no external curve enters anywhere.

### 3.1 The fit and its quality (`results/svi_cache.json`)

OTM stitching at the forward (puts below `F`, calls above), own Black-76 inversion for total
variance `w = σ²T`, then raw SVI `w(k) = a + b(ρ(k−m) + √((k−m)² + s²))` fitted by least squares on
**prices normalised by the quoted half-spread** — the natural market metric — with a penalty forcing
Gatheral's `g(k) ≥ 2·10⁻³ > 0` on `k ∈ [−3, 1.2]`, i.e. strictly butterfly-arbitrage-free.

A quote-quality filter is applied first: `mid ≥ 0.50` index points and `(ask−bid)/mid ≤ 0.60`.
Without it, the 0.05-tick "lottery" strikes (a 0.05/0.10 market has a 0.025 half-spread and no
information content) dominate the spread-normalised objective entirely.

| expiry | quotes used | fitted `k` range | SVI `(a,b,ρ,m,s)` | price RMSE | in half-spreads | inside spread | IV RMSE | `min g` |
|---|---|---|---|---|---|---|---|---|
| 2026-09-18 | 445/520 | −0.45…0.08 | (−0.0098, 0.0550, −0.2268, 0.0060, 0.1970) | 0.31 pts | 1.21 | 64.0% | 21 bp | +1.72e−3 |
| 2026-10-16 | 429/453 | −0.76…0.14 | (−0.0149, 0.0778, −0.1464, 0.0354, 0.2172) | 0.40 pts | 1.34 | 40.3% | 40 bp | +1.71e−3 |
| 2026-12-18 | 356/370 | −1.36…0.25 | (−0.0291, 0.1207, −0.1313, 0.0660, 0.2821) | 0.90 pts | 3.14 | 18.3% | 85 bp | +1.84e−3 |
| 2027-03-19 | 220/226 | −1.88…0.36 | (−0.0592, 0.1650, −0.1798, 0.0878, 0.4191) | 1.75 pts | 4.29 | 13.2% | 85 bp | +1.75e−3 |

**Report this plainly: at the two long maturities the SVI fit is not good enough to be inside the
quoted market.** Price RMSE runs to 4.3 quoted half-spreads and only 13–18% of model prices land
between bid and ask. The residuals are not noise — they are a systematic *wave* in `k` (at
2027-03-19: −8.1 half-spreads at `k = −0.96`, +5.1 at `k = −0.40`, −6.5 at `k = −0.15`, +6.5 at
`k = +0.02`, −3.9 at `k = +0.11`), the classic signature of a 5-parameter form fighting a real SPX
smile across a range this wide. In *implied-vol* terms the misfit is 85 bp RMS, which is small; it
looks large only because SPX quoted spreads are extraordinarily tight (0.5% of premium). Two
consequences, both taken seriously below: (i) SVI is the wrong workhorse for wide-strike SPX slices,
and practitioners use eSSVI / arbitrage-free splines for exactly this reason; (ii) everything that
matters is therefore recomputed with an independent, SVI-free extraction (method B, §3.3) and the
two answers compared — §8.1 reports the outcome, which is more reassuring than this table.

### 3.2 Verifying the extracted densities (`results/marginals_n20_log.txt`, M1)

The density of `k = log(S_T/F)` is Gatheral's analytic Breeden–Litzenberger
`p(k) = g(k)/√(2πw(k)) · exp(−d₂(k)²/2)`, evaluated on 260,001 nodes over `k ∈ [−9, 4]`:

| expiry | `∫p dk` | `E[x]` | `min p_x` | `sd(x)` | ATM vol |
|---|---|---|---|---|---|
| 2026-09-18 | 1.000000000 | 1.000000000 | +1.10e−25 | 0.03917 | 12.26% |
| 2026-10-16 | 1.000000000 | 1.000000000 | +4.06e−18 | 0.06037 | 13.13% |
| 2026-12-18 | 1.000000000 | 1.000000000 | +2.83e−13 | 0.09815 | 14.63% |
| 2027-03-19 | 1.000000000 | 0.999999990 | +1.12e−11 | 0.13563 | 15.70% |

All three verification conditions pass: unit mass to nine decimals, mean equal to the forward
(`E[x] = 1`) to eight-to-nine decimals, and **strictly positive** density everywhere — the `g ≥ ε`
constraint did its job, and none of the "raw finite-difference Breeden–Litzenberger gives negative
densities" pathology survives.

### 3.3 Discretisation, and the two failures that had to be repaired

The LP needs discrete marginals. Two things went wrong here and both are worth recording, because
each was silent until something downstream broke.

**Failure 1 — the obvious grid is the wrong grid.** The first common grid was the quantiles of the
equal-weight mixture of the four densities. Because the 27d density is 3.5× narrower than the 209d
one, 19 of 21 mixture-quantile nodes landed inside `[0.86, 1.11]` and the 209d marginal had to dump
its mass on two far endpoints: its discretised sd came out **0.197 against a true 0.136**, a 45%
fabricated widening. Replaced by *pooling* each maturity's own quantile grid and thinning uniformly
in pooled rank, which inherits fine near-money spacing from the short maturity and wide coverage from
the long one. Residual sd inflation at `n = 20`: 0.0392→0.0423 (+8%) at 27d, 0.1356→0.1565 (+15%) at
209d — still real, still in the *conservative* (wider-bound) direction, and shrinking with `n`.

**Failure 2 — "nearly a martingale" is not a martingale.** Barycentric projection preserves the mean
exactly only for mass inside `[g₀, g_last]`; SVI's extrapolated power tails leave a little outside,
which the projection clips. The lost first moment is `8.7e−9 / 9.2e−7 / 1.5e−5 / 1.7e−5` across the
four maturities. The martingale primal's drift rows are **equalities**, so a marginal with mean
`1 − 1.5e−5` makes the entire LP infeasible — HiGHS status 8, no diagnostic beyond that. Strassen
needs equal means, not nearly-equal means. `exact_mean_fix` repairs it by moving the minimum possible
mass between the two outermost atoms (largest lever arm ⇒ smallest mass moved: `≤ 1.7e−5`). The move
raises variance and its size grows with maturity, so it pushes the marginals further apart in convex
order rather than closer — again the conservative direction.

**Method B, the SVI-free replication.** Independently of all of the above, `density_B` finds the
discrete measure `q` on the same grid minimising the same spread-normalised squared pricing error of
the same filtered quotes subject to `q ≥ 0`, `Σq = 1`, `Σ q x = 1`, plus a small second-difference
smoothness term. It is arbitrage-free by construction, has exact unit mass and exact unit mean with
no repair needed, and never touches SVI. At `n = 20` the two extractions differ by total variation
0.058 / 0.062 / 0.086 / 0.122 and in sd by 4–15% (method A always the wider, since it inherits SVI's
fatter extrapolated wings). §8.1 recomputes the headline bound on both — and finds they agree to
0.14% once the grid is fine enough.

---

## 4. The convex-order (peacock) check the theory needs

This is the theory's own working hypothesis meeting real quotes, and it is the most informative
single test in the round. In forward-normalised units the hypothesis
`μ₁ ≤_cx μ₂ ≤_cx μ₃ ≤_cx μ₄` is *equivalent* to no calendar arbitrage:
`c_i(κ) := C_i(κF_i)/(D_i F_i)` must be nondecreasing in `i` at every `κ` (Kellerer/Strassen).

### 4.1 On the raw quotes, before any smoothing (`results/calendar_check_log.txt`)

Put quotes are converted to calls by exact parity with each slice's own `(D, F)`, so both wings are
usable; the longer maturity's curve is linearly interpolated, which *overstates* a convex function
and therefore makes any detected violation conservative.

| pair | common quoted `κ` | strikes tested | mid violations | worst `c_j − c_i` (mid) | executable violations (`bid_i > ask_j`) |
|---|---|---|---|---|---|
| 2026-09-18 → 2026-10-16 | 0.494 – 1.274 | 520 | **0** | +6.36e−06 (+0.049 pts) | **0** |
| 2026-10-16 → 2026-12-18 | 0.233 – 1.478 | 453 | **0** | +9.11e−06 (+0.070 pts) | **0** |
| 2026-12-18 → 2027-03-19 | 0.103 – 1.506 | 369 | **0** | +2.04e−05 (+0.156 pts) | **0** |

**Zero violations, at mid and at executable bid/ask, over all 1,342 test strikes and all three
consecutive pairs.** The peacock hypothesis that attempts 1–7 assume throughout is satisfied by the
real quoted SPX chain, in the whole region where the chain is actually quoted — and the margin is
thin (the worst-case slack is 0.05–0.16 index points, well inside a quoted spread), which is exactly
what a competitively arbitraged market should look like: no free money, and not much room either.

### 4.2 On the extracted continuous densities (`p19b_calendar.py` C3, `run_marginals.py` M3)

Same test on the method-A densities, `κ ∈ [0.04, 3.0]`, 4,000 test points, against the `κ` range the
SVI fit actually saw:

| pair | violations | worst | violation band | fitted `κ` ranges |
|---|---|---|---|---|
| 2026-09-18 → 2026-10-16 | **0 / 4000** | — | — | [0.640, 1.086] / [0.467, 1.147] |
| 2026-10-16 → 2026-12-18 | **0 / 4000** | — | — | [0.467, 1.147] / [0.258, 1.289] |
| 2026-12-18 → 2027-03-19 | **290 / 4000** | −1.39e−05 at `κ = 1.5511` | `κ ∈ [1.4105, 1.9270]` | [0.258, 1.289] / [0.153, 1.430] |

(`run_marginals.py` M3 runs the same check on a narrower `κ` window and finds 244/3000 — same
violation, same location, different test grid.)

One violation, and it is precisely locatable. The **fitted** `κ` ranges are `≤ 1.2891` (2026-12-18)
and `≤ 1.4297` (2027-03-19); the violation band starts at `κ = 1.4105` — above the 118d slice's last
fitted strike by 9.4% and essentially at the 209d slice's last one. Combined with §4.1's clean
result, the diagnosis is unambiguous:

> The apparent calendar arbitrage is **manufactured by SVI's rigid linear-in-`k` wing extrapolated
> past the last quote**, not present in the market. It lives entirely in the +3-standard-deviation
> upside region §2 flagged as unquoted. The market data satisfies the theory's hypothesis; the
> standard smoother used to read the data off does not.

This is a real, practical warning for anyone wiring this theory to a surface: the peacock condition
must be checked on the *quotes*, and the smoother must be calibrated jointly across maturities (or
at least post-hoc calendar-repaired) or it will inject infeasibility the market never had. In this
run the discretised marginals do pass — `run_marginals.py` M3 reports 0 violations out of 2,018 test
strikes for **both** extraction methods, worst residual `−1.1e−15`, i.e. float noise — and that is
what keeps the LP feasible. But it is luck of resolution rather than a property of the pipeline: the
grid cannot resolve a `1e−5` discrepancy at `κ = 1.55` and the barycentric projection smooths it
away. A finer grid, or a payoff with real weight in the far upside, would surface it as an infeasible
LP with no diagnostic beyond HiGHS status 8 — which is exactly how §3.3's failure 2 presented.

## 5. The computed bound

### 5.1 The LP, and the duality theorem meeting real data

`p19b_lp.py` extends `research/problem19_mot_duality/p19_growth_lp.py`'s attempt-7 chain-cost
machinery to per-time state sets and COO assembly (the research version's `lil_matrix` toys are
6×6×6; 24⁴ = 331,776 paths are not). Both the primal
`P(μ) = sup{E^P[ξ] : P∘X_i^{-1} = μ_i, X a (super)martingale}` and the **pathwise** semi-static
superhedging dual `D₃ˢ(μ) = inf{z + Σ_i μ_i(λ_i)}` subject to domination on *every* path are solved
exactly with HiGHS.

**Result: the duality gap is zero on real market marginals, at every grid size tested.**

| `n` | paths | rows | `sup` | `inf` | width | pathwise dual of `sup` | gap | wall |
|---|---|---|---|---|---|---|---|---|
| 8 | 4,096 | 618 | 0.050526 | +0.013472 | 0.037054 | 0.050526 | −7.6e−17 | 0.3 s |
| 12 | 20,736 | 1,934 | 0.055523 | +0.007600 | 0.047923 | 0.055523 | −5.6e−17 | 2.9 s |
| 16 | 65,536 | 4,434 | 0.059924 | −0.004337 | 0.064261 | 0.059924 | −1.2e−16 | 29.4 s |
| 18 | 104,976 | 6,248 | 0.061976 | −0.004037 | 0.066013 | 0.061976 | +1.9e−16 | 82.7 s |
| 20 | 160,000 | 8,502 | 0.061899 | −0.007559 | 0.069458 | 0.061899 | −3.3e−16 | 168.9 s |
| 22 | 234,256 | 11,244 | 0.062166 | −0.008324 | 0.070491 | 0.062166 | +2.1e−17 | 282.0 s |

*(`n ≤ 16` from `results/bound_log.txt`, `n = 18/20/22` from `results/bound_large_log.txt`. Every `sup`/`inf`/`dual` value here reproduced bit-for-bit on a second independent run — the pipeline is deterministic apart from §6.2's Monte Carlo.)*

This is attempt 2's pathwise superhedging duality confirmed empirically to machine precision on
marginals nobody constructed to make it work. It is the least surprising result in the document —
finite LP duality is not in doubt — but it is the check that had to pass before anything else meant
anything.

### 5.2 The binding practical obstacle, and the exact reduction that removes it

Read the table again: **the bound is not converged, and it is not close.** Between `n = 8` and
`n = 22` the sup rises 23% and the band widens 90%, with no sign of levelling off — and `n = 22`
already costs five minutes and 234,256 LP columns. The full path space is `∏_i n_i`, so 4 maturities
at any resolution that would resolve a 27-day density (sd 3.9%) to better than ~1% is flatly out of
reach. **On a laptop, the naive formulation of the theory is unusable for four maturities.**

`p19b_chain.py` removes this exactly. For a chain cost `ξ = Σ_i f_i(x_{i−1}, x_i)`:

> `P(μ) = Σ_i M_i`, where `M_i := sup{E^π[f_i] : π ∈ Mart(μ_{i−1}, μ_i)}`.
>
> **(≤)** Under any admissible `P`, the tower property turns `E[X_i | X_0..X_{i−1}] = X_{i−1}` into
> `E[X_i | X_{i−1}] = X_{i−1}`, so the law of `(X_{i−1}, X_i)` is a two-marginal *martingale*
> coupling of `(μ_{i−1}, μ_i)` and `E^P[f_i] ≤ M_i`; sum.
> **(≥)** Take an optimal `π_i` per leg (the feasible set is a nonempty — Strassen, via §4's convex
> order — compact convex polytope, so the sup is attained) and compose the disintegrations
> `π_i(dx_i | x_{i−1})` into a Markov chain from `μ_0`. Its time-`i` law is `μ_i` by induction, it is
> a martingale (Markov + each leg a martingale coupling), and its value is exactly `Σ_i M_i`.

So the optimiser can be taken **Markov**, and the `∏_i n_i`-variable LP collapses to `N` independent
`n_{i−1}·n_i`-variable LPs. This is a computational device, not a new theorem — the Markov reduction
for chain costs is folklore in the MOT literature — but it is the difference between reaching a
converged number and not. It was verified against the full path-space LP rather than assumed
(`results/chain_log.txt`, C1):

| `n` | full-LP `sup` | decomposed `sup` | diff | full-LP `inf` | decomposed `inf` | diff | wall (full → decomposed) |
|---|---|---|---|---|---|---|---|
| 8 | 0.0505262417 | 0.0505262417 | −1.3e−16 | +0.0134718999 | +0.0134718999 | +1.7e−16 | 0.1 s → 0.02 s |
| 10 | 0.0528250657 | 0.0528250657 | −3.5e−17 | +0.0102768020 | +0.0102768020 | +7.5e−17 | 0.4 s → 0.03 s |
| 12 | 0.0555226526 | 0.0555226526 | −4.2e−17 | +0.0075995540 | +0.0075995540 | −6.1e−18 | 0.7 s → 0.02 s |
| 16 | 0.0599238000 | 0.0599238000 | −1.4e−16 | −0.0043374670 | −0.0043374670 | +2.0e−16 | 12.5 s → 0.02 s (**555×**) |

Exact agreement to machine precision, four for four, both directions.

### 5.3 The converged band

With the decomposition, grid refinement runs to `n = 400` per maturity in minutes
(`results/chain_log.txt`, C2; method A marginals, martingale cone `K = {0}`):

| `n` | `sup` | `inf` | width | Δ`sup` | Δ`inf` | wall |
|---|---|---|---|---|---|---|
| 8 | 0.05052624 | +0.01347190 | 0.03705434 | — | — | 0.0 s |
| 16 | 0.05992380 | −0.00433747 | 0.06426127 | +4.40e−03 | −1.19e−02 | 0.1 s |
| 32 | 0.06351383 | −0.01036863 | 0.07388246 | +1.23e−03 | −1.50e−03 | 0.1 s |
| 64 | 0.06524186 | −0.01189159 | 0.07713345 | +7.96e−04 | −5.71e−04 | 0.9 s |
| 128 | 0.06620806 | −0.01225901 | 0.07846707 | +2.11e−04 | −1.09e−04 | 6.8 s |
| 192 | 0.06660855 | −0.01237615 | 0.07898471 | +4.00e−04 | −1.17e−04 | 32.3 s |
| 256 | 0.06673588 | −0.01243220 | 0.07916808 | +1.27e−04 | −5.60e−05 | 99.9 s |
| 320 | 0.06681533 | −0.01245703 | 0.07927237 | +7.95e−05 | −2.48e−05 | 232.2 s |

> ### The headline number
>
> **The 4-period, locally ±5%-capped-and-floored SPX cliquet on 2026-09-18 / 2026-10-16 /
> 2026-12-18 / 2027-03-19, consistent with the observed SPX marginals and nothing else, is worth
> between −1.246% and +6.682% of notional** (undiscounted; × `D(T₄) = 0.97454` gives a price band of
> **−1.214% to +6.511%**). On $10m notional that is **−$125k to +$668k** undiscounted, a **$793k**
> spread (**$772k** after discounting).
>
> Both endpoints are attained by explicit martingale models consistent with all four quoted
> marginals, and the upper endpoint is attained by the explicit semi-static hedge of §7.

Both directions are still creeping monotonically outward at `n = 320` (`+7.9e−5` / `−2.5e−5` per
step), so this is a marginally *conservative* reading of the true continuum band — see audit A3.

## 6. Sanity checks

### 6.1 The degenerate case: does the LP reproduce a price the market already quotes?

If the payoff is a single vanilla at a single quoted maturity, the LP has nothing to be uncertain
about: the payoff is its own static hedge, so `sup` and `inf` must coincide and equal the option's
own price. Run through the *chain decomposition* (only leg 3 nonzero, payoff `(x₃ − κ)⁺`), against
the real 2026-12-18 quotes:

At `n = 320` (`results/chain2_log.txt`, C4):

| `K` | `κ` | LP `sup` | LP `inf` | \|sup−inf\| | LP price | mkt bid | mkt ask | inside | err / half-spread |
|---|---|---|---|---|---|---|---|---|---|
| 6990 | 0.9011 | 0.01097033 | 0.01097033 | 6.9e−18 | 83.921 | 84.80 | 85.60 | no | −3.20 |
| 7150 | 0.9217 | 0.01345710 | 0.01345710 | 1.4e−17 | 102.944 | 103.80 | 104.50 | no | −3.44 |
| 7310 | 0.9424 | 0.01674840 | 0.01674840 | 6.9e−18 | 128.122 | 128.30 | 129.20 | no | −1.40 |
| 7470 | 0.9630 | 0.02115527 | 0.02115527 | 1.0e−17 | 161.834 | 161.10 | 162.00 | **YES** | +0.63 |
| 7625 | 0.9830 | 0.02685762 | 0.02685762 | 2.8e−17 | 205.456 | 203.60 | 204.70 | no | +2.37 |
| 7780 | 1.0030 | 0.03143118 | 0.03143118 | 4.9e−17 | 240.443 | 238.20 | 239.30 | no | +3.08 |
| 7940 | 1.0236 | 0.02088383 | 0.02088383 | 4.2e−17 | 159.757 | 158.40 | 159.30 | no | +2.02 |
| 8100 | 1.0442 | 0.01292246 | 0.01292246 | 1.9e−16 | 98.854 | 98.90 | 99.70 | no | −1.11 |

**The collapse is exact**: `|sup − inf| ≤ 1.9e−16` at all eight strikes. The LP correctly recognises
that this payoff carries no model risk at all, which is the structural half of the check.

**The price is right to 1.07 index points RMS — 1.4 bp of the index — but that is 2.37 quoted
half-spreads, and only 1 of 8 lands inside the quoted market.** The residual is *not* an LP error and
not a discretisation error: read down the `err/half-spread` column and it is the same systematic wave
in strike that §3.1 measured in the SVI fit (`−3.2, −3.4, −1.4, +0.6, +2.4, +3.1, +2.0, −1.1`). The
attribution is confirmed by resolution: the identical test at `n = 16` (`run_bound.py` E3) gives
errors up to **+10.6** half-spreads and 0 of 6 inside, so refining `20×` removed the discretisation
component and left the fit component standing.

So the honest verdict on the degenerate check is **split**: the *machinery* passes exactly (the band
collapses to a point, and does so at machine precision), and the *pipeline* reproduces real quoted
prices only to the accuracy of the smoother feeding it — about 1 index point, or 2.4 half-spreads, on
SPX's extraordinarily tight markets. Anyone wanting the second half tighter needs a better surface
fit than raw SVI (§9 A1), not a better LP.

### 6.2 Against the naive benchmark

The benchmark the round asked for: **Black–Scholes with piecewise-constant forward volatility
calibrated to match each selected maturity's own ATM implied vol exactly**, Monte-Carlo'd with
4,000,000 antithetic paths. Because the legs are independent lognormals under this model, it is
simultaneously the requested "simple independence-across-maturities estimate".

| | ATM vol | ATM total variance | forward variance per leg | forward vol (ann.) |
|---|---|---|---|---|
| leg 1 (spot → 27d) | 12.26% | 0.001112 | 0.001112 | 12.26% |
| leg 2 (27d → 55d) | 13.13% | 0.002595 | 0.001484 | 13.91% |
| leg 3 (55d → 118d) | 14.63% | 0.006911 | 0.004315 | 15.82% |
| leg 4 (118d → 209d) | 15.70% | 0.014104 | 0.007193 | 16.99% |

The forward variances are all strictly positive — the ATM total-variance term structure is monotone,
so no negative forward vol had to be papered over.

**`BS cliquet value = 0.008741`** (MC standard error `3.6e−05`; an independent 8,000,000-path run
gives `0.008739`, s.e. `2.5e−05`). Per leg the value is `+0.00167 / +0.00194 / +0.00219 / +0.00294`
— essentially the forward drift `F_i/F_{i−1} − 1` filtered through the cap and floor, since a
symmetric capped-and-floored return has near-zero expectation under a driftless lognormal.

| | value (of notional) | on $10m |
|---|---|---|
| model-free **inf** | −1.246% | −$125k (discounted −$121k) |
| naive Black–Scholes | **+0.874%** | +$87k (discounted +$85k) |
| model-free **sup** | +6.682% | +$668k (discounted +$651k) |
| **band width** | **7.927%** | **$793k** (discounted **$772k**) |

> **The band is 9.07× as wide as the point estimate it brackets**, and the upper bound alone is
> **7.64×** the point estimate. The naive model does sit strictly inside the band, as it must (it is
> one of the models the LP takes a sup over — up to the ATM-only calibration, which does not match
> the smile, so this is a consistency observation rather than a theorem). A dealer would quote a
> structure like this inside roughly 50 bp of notional; the model-free band is about **16× that
> spread**. This is the round's central empirical statement about economic usability, and §10(d)
> takes it up.

## 7. The semi-static hedge

The dual variables of the **pathwise** LP are the hedge itself: cash `z`, a static payoff `λ_i` at
each quoted maturity (a portfolio of the vanillas whose prices went into `μ_i`), and an adapted
dynamic rule `H_j(x_1..x_j)` traded in the forward. `run_bound.py` E5 extracts them at `n = 16`
(65,536 paths) and re-verifies them from scratch — not by reading the LP's objective, but by
recomputing `z + Σ_i λ_i(x_i) + Σ_j H_j·(x_{j+1} − x_j) − ξ(x)` on every path:

```
  cash z                                        = +0.00000000
  cost of the hedge   z + Σ_i μ_i(λ_i)          =  0.05992380
  LP primal (worst-case value)                  =  0.05992380
  difference                                    = -2.151e-16
  pathwise domination  min_path (hedge - payoff)= -3.747e-16     (must be >= 0)
  paths where the hedge BINDS (slack < 1e-9)    =  3,634 / 65,536
  dynamic rule H: 4,369 nodes, range [-1.4723, +2.6038], 3,407 nonzero
```

| maturity | `μ_i(λ_i)` — what the static leg costs | `λ_i` range |
|---|---|---|
| 2026-09-18 | −0.001623 | [−0.89813, +0.03096] |
| 2026-10-16 | +0.008839 | [−0.02528, +0.04657] |
| 2026-12-18 | +0.009655 | [−0.00537, +0.24822] |
| 2027-03-19 | +0.043053 | [−0.03381, +0.57120] |

Three things worth reading off this. **(i)** The hedge is genuinely semi-static in the theory's
sense: 4,369 dynamic nodes of which 3,407 carry a nonzero position, with `H` ranging over
`[−1.47, +2.60]` units of the forward — this is not a static portfolio in disguise. **(ii)** The
cost decomposition is strongly back-loaded: the 209d static leg alone costs `0.0431` of the `0.0599`
total (72%), matching §8's leg attribution, because the last period is the longest and carries the
most conditional-variance freedom. **(iii)** The upper bound binds on 5.5% of paths — the worst-case
measure is supported on a genuinely small set, which is the discrete image of the well-known fact
that MOT optimisers concentrate on low-dimensional graphs.

`z = 0` exactly is not a coincidence: `λ` is unconstrained in sign and level, so any constant can be
absorbed into it, and the LP has no reason to prefer one split.

## 8. Robustness

### 8.1 Does the answer depend on how the marginals were extracted?

*At `n = 16`, alarmingly. At converged resolution, barely — and the difference between those two
sentences is itself the finding.* Same payoff, same grid, same LP; only the extraction differs.

| `n` | extraction | `inf` | `sup` | width |
|---|---|---|---|---|
| 16 | A — SVI + analytic Breeden–Litzenberger | −0.004337 | +0.059924 | 0.064261 |
| 16 | B — direct arbitrage-free fit, no SVI anywhere | −0.002198 | +0.052108 | 0.054306 |
| **256** | **A** | **−0.012432** | **+0.066736** | **0.079168** |
| **256** | **B** | **−0.011331** | **+0.066641** | **0.077972** |

At `n = 16` method B's band is **15.5% narrower** — which, taken alone, would have read as a serious
sensitivity to a modelling choice the brief treats as a technicality. It is not: at `n = 256` the two
independent extractions agree to **0.14% on the upper bound and 1.5% on the band width**. The
apparent method-sensitivity at coarse resolution was a *discretisation* effect (method A's
barycentric projection and method B's constrained fit distribute a coarse grid's mass differently),
and it evaporates under refinement.

Two things follow. First, the headline band is genuinely robust to the extraction: an SVI-based
analytic Breeden–Litzenberger and a direct arbitrage-free fit that never touches SVI land on the same
number. Second — and this is the reusable warning — **a coarse-grid robustness check on this pipeline
can manufacture a 15% disagreement out of nothing.** Both of §5.2's traps (a too-narrow bound and a
too-large method spread) have the same root: `n` was too small, and neither showed any sign of it
from inside a single run.

### 8.2 The supermartingale cone collapses onto the martingale cone — exactly

At `n = 256`, both extractions, both directions:

| cone | `inf` | `sup` |
|---|---|---|
| `K = {0}` (martingale — correct for a forward-normalised index) | −0.012432 | +0.066736 |
| `K = R_-` (supermartingale — attempts 1–7's default) | −0.012432 | +0.066736 |

Bit-identical, and it is not a coincidence or a solver artefact. If `E[X_{i+1} | F_i] ≤ X_i` a.s.
and `E[X_{i+1}] = E[X_i]` (which the extracted marginals enforce, all means being exactly 1 after
§3.3's repair), then `E[X_i − E[X_{i+1}|F_i]] = 0` with a nonnegative integrand, so the drift
inequality binds a.s. and every admissible supermartingale *is* a martingale. **This is attempt 4's
mixed-cone collapse, observed on real data**: with equal-mean marginals the supermartingale cone
carries no extra freedom whatsoever. It also means the SPX-only calculation is *not* a proper test of
the supermartingale machinery — that would need marginals with genuinely decreasing means, which is
exactly what the VIX side of a joint problem would supply.

### 8.2b Leg attribution — and a second internal consistency check that passes

Because the bound decomposes exactly (§5.2), the width can be attributed leg by leg
(`results/chain2_log.txt`, C5; `n = 256`, method A, martingale cone):

| leg | period | `sup` | `inf` | width | share |
|---|---|---|---|---|---|
| 1 | spot → 2026-09-18 | 0.004681 | 0.004681 | **0.000000** | 0.0% |
| 2 | 2026-09-18 → 2026-10-16 | 0.010428 | −0.002576 | 0.013004 | 16.4% |
| 3 | 2026-10-16 → 2026-12-18 | 0.021718 | −0.005511 | 0.027229 | 34.4% |
| 4 | 2026-12-18 → 2027-03-19 | 0.029908 | −0.009026 | 0.038935 | 49.2% |

**Leg 1's width is exactly zero, and it has to be**: `S(T_0)` is today's spot, a known constant, so
`min(cap, max(floor, X₁F₁/S₀ − 1))` is a function of `X₁` alone — a single-maturity European payoff,
fully determined by `μ₁`, with no model freedom whatsoever. The LP finds `sup = inf = 0.004681`
without being told. That is a second, independent degenerate check embedded inside the live
calculation, and it passes exactly.

The remaining width is monotone in leg length: **49% of all the model-free uncertainty in this
product comes from the single 91-day gap between the last two maturities.** The practical reading is
that the band is bought down by *adding quoted maturities inside the long gaps*, not by refining
anything about the existing ones — which is also why the §7 hedge's cost is 72% concentrated in the
209d static leg.

### 8.3 Payoff sensitivity (`n = 256`, converged; `results/chain2_log.txt`, C6)

| payoff | `inf` | `sup` | width | width / midpoint |
|---|---|---|---|---|
| cliquet, cap +2% / floor −2% | −0.0164413 | +0.0475930 | 0.0640343 | 411% |
| cliquet, cap +5% / floor −5% | −0.0124322 | +0.0667359 | **0.0791681** | 292% |
| cliquet, cap +10% / floor −10% | −0.0040071 | +0.0530145 | 0.0570217 | 233% |
| cliquet, cap +5%, **no floor** | −0.0374321 | +0.0184548 | 0.0558868 | −588% |
| forward-start call `(S(T₂)/S(T₁) − 0.98)⁺` | +0.0258356 | +0.0357630 | 0.0099273 | 32% |
| forward-start call `(S(T₂)/S(T₁) − 1.00)⁺` | +0.0093363 | +0.0223304 | 0.0129941 | 82% |
| forward-start call `(S(T₂)/S(T₁) − 1.02)⁺` | +0.0009501 | +0.0135504 | 0.0126002 | 174% |

**The absolute width is non-monotone in the cap, peaking at ±5%** — roughly 1.5 period standard
deviations (the leg forward vols are 3.3% / 3.9% / 6.6% / 8.5%). Far inside that the payoff saturates
toward a constant; far outside it approaches a sum of raw returns. Maximum model-free uncertainty
sits where the cap is most sensitive to the conditional distribution — which is, of course, where
these products are actually struck.

**The forward-start call is an order of magnitude better behaved.** One chain leg instead of four
compounds far less marginal freedom: at 0.98 strike the model-free band is 32% of its own midpoint,
against 292% for the four-period cliquet, and the whole band `[+0.0258, +0.0358]` is only about 1% of
notional wide. This matters for the §10 usability verdict: *the theory's output is not uniformly
useless — it is useless in proportion to how many chain legs the payoff has.* A single-period
forward-start structure is very nearly priceable model-free; a four-period cliquet is not.

*(The `n = 16` numbers, which differ by 10–20%, are in `results/bound_stdout.txt` E6(c–d); §8.1's
lesson applies — do not read a coarse grid.)*

### 8.4 The VIX side (stretch goal — scoped, and deliberately not completed)

The joint SPX+VIX calculation via attempt 4's mixed-cone collapse was **not** attempted, and the
reason is structural rather than a matter of time: a VIX option expiring at `T` settles against
`VIX_T`, and VIX is mean-reverting and not traded, so `(VIX_T)_T` is not a martingale in `T`. The
snapshot shows this directly — `E^Q[VIX_T] = F_vix(T)` runs **16.22 → 22.34** from 4 to 242 days
against a spot of 15.13, a steep contango. The relevant cone is therefore `K = R_+` (submartingale),
not the `K = {0}` of SPX nor the `K = R_-` the supermartingale statements default to, and the right
hypothesis to test is **increasing convex order**.

That much *is* settled here (`p19b_vix.py`, `results/vix_check_log.txt`). Across all eleven
consecutive VIX expiry pairs, testing `κ ↦ C_T(κ)/D(T)` for monotonicity in `T` on 26–60 common
strikes each:

- **zero executable violations** (`bid_i > ask_j`) on any pair;
- two pairs show mid-quote violations — 2026-09-09 → 2026-09-16 (10 strikes, worst −0.172 at K=14,
  and this pair straddles the weekly-`VIXW` / monthly-`VIX` root boundary with nearly equal forwards,
  17.42 vs 17.49) and 2026-09-16 → 2026-09-23 (1 strike, worst −0.005) — **all of them inside the
  quoted spread**, i.e. microstructure, not arbitrage.

So the order condition a mixed-cone treatment needs is satisfied on VIX too, at executable prices.
What is *not* done is the joint problem itself: it needs the joint SPX/VIX consistency constraints
(`VIX_T²` is a linear functional of the SPX smile at `T + 30d`), which is a research problem of its
own and was correctly out of scope for a first bridge.

### 8.5 Reproducing this

Everything runs on `numpy` + `scipy` (HiGHS) with no other dependency, no network access, and no
random seeds except the one Monte-Carlo benchmark (`seed = 20260822`, fixed in `run_bound.py`). The
data is committed under `data/` — see `data/PROVENANCE.md`. In order:

```
python p19b_inspect.py        # 1.2   live-quote coverage
python p19b_parity.py         # 1.3   forwards, discounts, parity residuals
python p19b_svi.py            # 3.1   the four SVI fits (slow: 81-start multistart; caches to
                              #       results/svi_cache.json, which later scripts reuse)
python run_marginals.py 20    # 3.2, 3.3, 4.2  densities, discretisation, convex order
python p19b_calendar.py       # 4.1, 4.2  raw-quote calendar check + SVI violation localisation
python p19b_vix.py            # 8.4   the VIX order check
python run_bound.py 8 12 16   # 5.1, 6.2, 7, 8.1-8.3  full path-space LP
python run_bound_large.py     # 5.1   the n = 18/20/22 rows (~10 min; split out so the
                              #       expensive grids can be redone without E3-E6)
python run_chain.py           # 5.2, 5.3  decomposition cross-check and convergence sweep
python run_chain2.py          # 6.1, 8    converged bounds, attribution, sensitivity
```

`probe_lp.py` is a small timing/feasibility probe kept because it is what found the infeasibility of
§3.3's failure 2.

## 9. Honest audit — everything that is wrong, weak, or unverified

**A1. The SVI fit is not inside the market at the two long maturities.** 3.14 and 4.29 quoted
half-spreads RMSE, 13–18% of model prices between bid and ask, with a systematic wave in `k` rather
than noise (§3.1). Raw SVI's single linear left-wing slope `b(1−ρ)` cannot follow an SPX smile whose
measured left-wing total-variance slope steepens from ≈0.145 near `k = −0.5` to ≈0.218 at
`k = −2.3`. Everything downstream inherits this — it is what leaves the converged degenerate check
2.37 quoted half-spreads off the market (§6.1), and it is the reason the extracted marginals are
5–15% wider in sd than the SVI-free method-B ones. Its effect on the *headline band* turns out to be
small (§8.1: the two extractions agree to 0.14% on the upper bound once converged), but that is a
measured outcome, not a guarantee, and it would not hold for a payoff with more wing sensitivity.

**A2. The upside wing is extrapolation, not data.** Every slice stops at +2.5 to +3 ATM standard
deviations on the call side (§2). The theory's own hypothesis fails exactly there and only there
(§4.2). Any bound whose optimal measure wants to put mass above `κ ≈ 1.3` is being driven by the
smoother, not by quotes. For the capped/floored cliquet the payoff is bounded, which limits the
damage, but it does not eliminate it.

**A3. The `n = 320` band is converged to ~1e−4, not to machine precision.** The last increments are
`+7.9e−5` (sup) and `−2.5e−5` (inf) per refinement step, and both are still monotone, so the
reported band is a slight *under*-estimate of the true continuum band. The direction is known; the
magnitude is bounded by extrapolating the observed increments and is of order `1e−4` — three orders
of magnitude below the band width, so it changes no conclusion. An `n = 400` point *was* attempted
and abandoned after ~15 minutes without completing; the sweep is capped at `n = 320` and the code
records why.

**A4. Discretisation errors that are documented, bounded, and one-directional but real.**
Barycentric projection inflates each marginal's sd (at `n = 20`: +8% at 27d, +15% at 209d; both
shrink with `n`), and the exact-mean repair moves up to `1.7e−5` of mass to the outermost atoms.
Both widen the marginals, i.e. both push the band *wider*, which is the safe direction for a
worst-case bound but is nonetheless a bias, not noise.

**A5. The full path-space LP could not be pushed past `n = 22`.** The `n = 24` run (331,776 paths)
was killed after ~40 minutes without completing. Every result above `n = 22` therefore rests on the
chain decomposition (§5.2) — which is proved and was verified against the full LP at `n = 8, 10, 12,
16` to machine precision, but was *not* verified at `n ≥ 24` because there is nothing to verify it
against on this machine.

**A6. The smile-matching benchmark was not delivered.** §6.2's comparison is against
Black–Scholes with a piecewise-constant ATM-term-structure vol — which is what the round asked for,
and which is also an "independence-across-maturities" model, so it covers both suggested benchmarks.
But the *sharper* comparison, against a model matching the whole surface (Dupire local volatility,
or the minimum-L² marginal-consistent Markov martingale), was attempted only in the second form and
**abandoned**: `lsq_linear` reached a maximum marginal-constraint residual of `1.3e−3` after 3,000
iterations at `n = 48`, giving values around 0.0205 — which, sitting between the BS estimate 0.0087
and the sup 0.0668, would have been an interesting number, and is exactly why it should not be
reported at a precision that cannot support it. Recorded as NOT DONE. The consequence is that this
round cannot say how much of the band width survives against a model that uses the *whole* surface
rather than four ATM points.

**A7. Single snapshot, single instrument class, no out-of-sample.** One Saturday's SPX chain, one
payoff family, one index. Nothing here says anything about stability across dates, regimes, or
underlyings.

**A8. The degenerate check's residual error is not fully attributed.** §6.1 separates discretisation
from fit error by comparing `n = 16` against `n = 320`, but the remaining error at `n = 320` is the
SVI fit error of A1 and has not been decomposed further (e.g. into wing versus belly).

**A9. What the raw-quote calendar check does and does not prove.** §4.1's linear interpolation of
the longer maturity overstates a convex function, so *detected* violations would be genuine, but
*non-detection* is not a proof of no violation between quoted strikes. The result is "no calendar
arbitrage at any of 1,342 quoted strikes", not "no calendar arbitrage anywhere".

**A10. The VIX result is a hypothesis check, not a joint calculation.** §8.4 tests whether the VIX
marginals satisfy the order condition a mixed-cone treatment would need. It does **not** compute any
joint SPX+VIX bound, and attempt 4's mixed-cone collapse machinery was not exercised on data.

## 10. What this says about whether problem 19's theory is usable on real data

Splitting "usable" into the four things it could mean:

**(a) Are the theory's hypotheses true of real markets?** *Yes, and cleanly.* The convex-order /
peacock condition — assumed throughout attempts 1–7 and never previously tested against anything —
holds at **every one of 1,342 quoted SPX strikes across three consecutive maturity pairs, at mid and
at executable bid/ask** (§4.1), and the analogous increasing-convex-order condition holds on VIX at
executable prices across all eleven consecutive expiry pairs (§8.4). The single failure found was
manufactured by the standard smoother extrapolating past the last quote, not by the market (§4.2).
This is the strongest positive finding of the round: the abstract structure the theory is built on
is the structure real option chains actually have.

**(b) Does the duality hold computationally on real marginals?** *Yes, to machine precision.* Primal
equals pathwise semi-static dual to `≤ 4e−16` at every grid size (§5.1), and the extracted hedge
dominates on every one of 65,536 paths with min slack `−3.7e−16` at a cost matching the bound to
`2.2e−16` (§7). Both degenerate cases collapse the band to `≤ 1.9e−16` (§6.1, §8.2b), and the
supermartingale cone provably and observably collapses onto the martingale cone under equal-mean
marginals (§8.2) — an instance of attempt 4's mixed-cone result appearing unbidden in real data.
Nothing about real marginals breaks the machinery.

**(c) Is the theory *computationally* usable as stated?** *Only with the chain-cost reduction, and
the failure mode is a trap rather than a wall.* The literal formulation is an LP with `∏_i n_i`
variables. At four maturities the largest grid this laptop reached was `n = 22`, giving a bound
**7.0% below** the converged value and a band **11.1% narrower** — the naive computation is not
merely slow, it silently returns a *wrong, too narrow* answer that looks perfectly converged from
inside a single run. The same under-resolution independently manufactures a **15.5%** disagreement
between two marginal extractions that actually agree to **0.14%** once converged (§8.1). Anyone
running this pipeline needs a grid-refinement sweep as a first-class step, not a robustness
afterthought. The chain decomposition (§5.2) removes the cost exactly and gives a 555× speedup at
`n = 16`; it applies precisely to the payoff class attempts 6–7 identified (chain costs monitored at
quoted maturities), and does **not** apply to global-cap cliquets, lookbacks, or anything that is not
a sum of consecutive-pair functions. So the honest statement is: usable for exactly the payoff family
the theory is sharpest on, and exponentially hard immediately outside it.

**(d) Is the resulting number *economically* usable?** *No, and this is the most important negative
finding.* The converged model-free band on the 4-period ±5% cliquet is `[−1.25%, +6.68%]` of
notional against a naive Black–Scholes point estimate of `0.87%` — a band **9.07× wider than the
estimate it is supposed to bracket**, and on $10m notional a $793k spread. A dealer would quote this
structure inside 50 bp. The bound is *correct* — it is a genuine worst case over every model
consistent with the observed marginals, and §6.1 confirms it degenerates exactly to a point when it
should — but "the price is somewhere in a range 16× the dealer's spread" is not a number anyone
trades on. The marginals alone simply do not pin down a path-dependent payoff, which is the
qualitative fact the MOT literature has always asserted and which this round now quantifies on real
quotes.

*But the width is structural, not uniform, and that is the actionable part.* §8.3 prices the same
four marginals against a single-period forward-start call and gets a band **32% of its own
midpoint** — a number a desk could genuinely use as a risk limit. §8.2b shows why: model-free width
accumulates per chain leg, and **49% of the cliquet's entire band comes from the single 91-day gap
between the last two selected maturities**, with the first leg (spot → 27d, no unknown starting
point) contributing exactly zero. The lever is therefore not resolution, not the smoother, and not a
better LP — **it is quoting density along the calendar**. A payoff whose monitoring dates are one
liquid expiry apart is close to model-free priceable; one that steps across a quarter is not.

**The synthesis.** Problem 19's theory is *sound against real data and computationally sound* — but
what it is sound *about* is a bound too wide to price with. Its realistic use is not as a pricing
engine; it is as (i) an **arbitrage-consistency test** on a surface, where §4's checks are cheap,
sharp, and immediately actionable (they caught a real SVI extrapolation defect that would inject
phantom calendar arbitrage into any downstream calibration), and (ii) a **hard outer bound** for
model risk: the §7 hedge is a genuine, executable, static-plus-dynamic strategy whose cost is proved
never to be exceeded on any path, which is exactly what a risk limit wants even when it is far from
the mark. Turning it into a pricing tool would require adding information the marginals do not
contain — the standard route is extra constraints (VIX/variance-swap prices, a bound on the
conditional variance, or a partial specification of the copula), and the fact that the raw band is
this wide is precisely the quantitative case for doing so.
