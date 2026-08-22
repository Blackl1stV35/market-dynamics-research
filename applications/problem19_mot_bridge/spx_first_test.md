# Results — Problem 19 applied bridge: a real model-free chain-cost bound from a live SPX option chain

*Branch `applications/problem19-spx-first-test`, off `attempts/problem19-statically-dominated-growth`.
Theory under test: `notes/problem19_mot_duality/attempt1.md` … `attempt7_statically_dominated_growth_costs.md`
(seven attempts, fourteen independent verification reports, all CONFIRMED — cited, **not** re-derived
here). Data: a real, free, unauthenticated CBOE delayed-quote snapshot of the whole SPX and VIX
chains, pulled 2026-08-22 06:39 (SPX) / 03:44 (VIX), committed verbatim to
`applications/problem19_mot_bridge/data/`. Code: `applications/problem19_mot_bridge/p19b_*.py`,
`run_*.py`. Machine output: `applications/problem19_mot_bridge/results/`.*

---

> **VERDICT — placeholder, filled in at the end.**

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
| 4–6 | `run_marginals.py`, `run_bound.py`, `run_chain.py` | the drivers |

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

`data/spx_cboe_raw.json` — 30,320 SPX contracts (roots `SPX` + `SPXW`), 56 expiries with a future
expiry date, pulled **2026-08-22 06:39:10**; underlying `^SPX` at **7674.3701**, bid/ask
7637.77/7702.6602, `iv30 = 11.998`, last trade **2026-08-21T16:14:59**.
`data/vix_cboe_raw.json` — 1,400 VIX contracts, 12 future expiries, VIX at **15.13**.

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
two answers compared.

### 3.2 Verifying the extracted densities (`results/marginals_n*_log.txt`, M1)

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
0.10–0.12 and in sd by 5–15% (method A always the wider). §8 recomputes the headline bound on both.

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

### 4.2 On the extracted continuous densities (`run_marginals.py`, M3)

Same test on the method-A densities, `κ ∈ [0.04, 3.0]`, 4,000 test points:

| pair | violations | worst | where |
|---|---|---|---|
| 2026-09-18 → 2026-10-16 | none | — | — |
| 2026-10-16 → 2026-12-18 | none | — | — |
| 2026-12-18 → 2027-03-19 | **290 / 4000** | −1.39e−05 | `κ ∈ [1.4105, 1.9270]`, worst at `κ = 1.5511` |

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
run the discretised marginals happen to pass (the `n ≤ 24` grids cannot resolve a 1e−5 discrepancy
at `κ = 1.55`, and the barycentric projection smooths it away), so the LP is feasible — but that is
luck of resolution, not a property of the pipeline.

## 5. The computed bound

TBD

## 6. Sanity checks

TBD

## 7. The semi-static hedge

TBD

## 8. Robustness

TBD

## 9. Honest audit — everything that is wrong, weak, or unverified

TBD

## 10. What this says about whether problem 19's theory is usable on real data

TBD
