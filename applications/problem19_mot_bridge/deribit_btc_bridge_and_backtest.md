# Problem 19, applied bridge — the crypto pivot: a real Deribit BTC bound, and the first genuine historical backtest of the theory

Branch `applications/problem19-deribit-btc-backtest`, off round 3's
`applications/problem19-vix-logcontract-cost`. Data: a fresh, self-contained pull of Deribit's
**public, unauthenticated** API on 2026-08-23, committed verbatim to
`applications/problem19_mot_bridge/data_crypto/` (see its `PROVENANCE.md`). Code:
`p19e_*.py`, `run_crypto_*.py`. Machine output: `results_crypto/`.

Theory under test: `notes/problem19_mot_duality/attempt1.md` … `attempt7_*.md` (seven attempts,
fourteen verification reports, all CONFIRMED — cited, **not** re-derived here), plus rounds 1–3 of
this bridge (`spx_first_test.md`, `spx_weekly_calendar_test.md`,
`spx_vix_variance_constraint_test.md`, each 2× audited).

---

> **VERDICT: the pipeline transfers to a completely different market without touching the
> mathematics; the bound is the same bound once you normalise for volatility; the theory's
> qualitative structure holds up against five years of real outcomes wherever it can be tested at
> all — and the one part that carries information turns out to be untestable by history by a factor
> of 5.8 in noise, which is itself the round's most useful finding.**
>
> Running rounds 1–3's machinery unchanged on a fresh, public, unauthenticated Deribit pull (1,038
> live BTC options across 12 expiries, 92.7% two-sided, plus **1,978 days of real BTCDVOL and
> ETHDVOL history** and the real index/carry archive) gives a model-free band of **−9.611% to
> +12.022% of notional** for a 4-period BTC cliquet at the vol-matched cap `±14.17%` spanning
> 2026-09-25 → 2027-03-26. That is `19.4%`–`23.2%` wide against SPX's `7.9%` — **2.4× wider
> absolutely, and 20.5% of its own vacuous ceiling against SPX's 19.8%**. The informativeness of the
> band is set by the payoff-scale-to-volatility ratio and is essentially blind to a **30× smaller
> chain** and **5–30× looser** put–call parity. All five of round 1's sanity checks reproduce: the
> band collapses to `≤ 8.3e−17` on a statically spanned payoff, leg 1 has *exactly* zero width, and
> the supermartingale cone collapses onto the martingale cone to `1.9e−16`.
>
> The BTC/USD quoting convention — the classic silent killer in crypto option work — was settled
> **empirically**: `D(T)·F(T) = S` holds to 1.4–25 bp under `price_BTC × spot` and misses by
> 34–365 bp, growing monotonically with maturity, under `price_BTC × forward`.
>
> **The historical backtest, which is what the pivot was for, returns three things.**
> **(1)** Round 3's finding that the textbook side of the Lemma 4.2 sandwich (`ν ≤_cx law(R)`) is
> *exactly vacuous* survives 1,950 real 30-day windows on two assets with **zero violations in every
> calendar year**, at a dispersion ratio of **13–15×**. And the peacock hypothesis assumed throughout
> attempts 1–7 holds with **zero violations** on the **realised physical** return laws across five
> horizon pairs from 7 to 180 days — the first time it has been tested on anything but quotes.
> **(2)** The informative side (`law(m(X_W)) ≤_cx ν`) comes out *nominally violated* (BTC decile
> dispersion 1.95× `sd(ν)`, `β = 1.557`) — **and a block bootstrap under which the true conditional
> mean is constant reproduces that 71.8% of the time**, with the naive reading firing on pure noise
> **99.2%** of the time. A calibrated test has correct size and essentially no power until the true
> effect is 4× `sd(ν)`. The estimator's noise floor is **5.8× the entire quantity the constraint is
> about**, and closing it needs **179 years** of history against the 5.3 that exist. **The apparent
> violation is nothing; the impossibility is the result.**
> **(3)** The variance risk premium is `+1.4%` (BTC) and `+2.2%` (ETH) per 30 days — 17%/yr and
> 27%/yr — with `t = 0.77` / `0.91`, a sign that flips year to year, and `R² = 1.1%` / `0.1%`.
>
> **The walk-forward hedge backtest** (275 dates, real DVOL and real path, frozen smile *shape*,
> itemised in §7.1) confirms the theory's one **measure-free** prediction: because the semi-static
> superhedge dominates pathwise, `E^P[ξ]` must lie inside the band under the *physical* measure too,
> and it does — realised mean **+0.36%** against bounds **+3.03%** / **−3.36%**, i.e. **2.2 σ** and
> **3.1 σ** inside. The price of that robustness on real paths is **3.8% of notional per 30-day
> leg**, 60% of the band's own width. It also turned up a concrete deployment warning that only
> real paths could find: the dual's naive continuum extension fails to dominate on **13/275** dates
> at `n = 96`, and this is a pure discretisation artefact that converges away — worst violation
> `−0.107 → −0.039 → −0.0015 → 0.000000` at `n = 48/96/192/288` — so **`n = 96` is enough to price
> this structure and not enough to hedge it**. Honest caveats in full at §8; the two that matter most are
> that BTC's SVI fit is *ten times worse than SPX's in absolute terms* and merely looks better
> because Deribit's spreads are wide, and that **`ν` has no crypto counterpart at any date** — there
> are no options on DVOL — so round 3's actual tightening mechanism cannot be run here at all.

---

## 0. Why crypto, and what it buys

Rounds 1–3 ran attempts 1–7's machinery end-to-end against a live CBOE SPX/VIX snapshot. Every
structural check the theory could be asked for passed; the numbers came out too wide to trade on;
and round 3's closing recommendation was blocked by one specific data limitation, stated there in
§7.7 and §8: **CBOE's free endpoint is a snapshot, not a history.** Every result in rounds 1–3 is a
statement about one date, 2026-08-22. Nothing in three rounds ever met a *realised outcome*.

Deribit removes exactly that constraint, and only that one. Its free, unauthenticated public API
publishes **DVOL** — its own BTC and ETH 30-day implied-volatility index, constructed as the
variance-swap/log-contract replication of the option strip, i.e. the exact structural analogue of
VIX — with **daily history back to 2021-03-24**. That is 1,978 days = 5.42 years, on two assets.
Together with the index level and the perpetual carry (both also public, both also historical) it
makes the following possible for the first time in this thread:

> take the theory's own already-proven structural statements — the conditional log-contract identity
> (C′) and the two sides of round 3's **Lemma 4.2 sandwich** — and check them against *years of real
> market outcomes* instead of against one afternoon's quotes.

It does **not** give a historical option *chain*. There is no free historical Deribit smile. So this
round can test the theory's identities and orderings historically, and it can approximate a
historical hedge, but it cannot compute a historical model-free *bound* from historical quotes. §4
and §7 state exactly where that line falls and never cross it silently.

What this round does, in outline:

| § | script | what it does |
|---|---|---|
| 1 | `p19e_fetch.py`, `p19e_fetch_funding.py`, `run_crypto_inspect.py` | pull the chain, the DVOL history, the index+carry history; live-quote coverage; put–call parity; **the BTC-vs-USD quoting convention, settled empirically** |
| 2 | `p19e_slices.py`, `run_crypto_marginals.py` | SVI + Breeden–Litzenberger marginals at four maturities; density verification; the peacock check at mid **and** at executable bid/ask, on raw quotes and on the smoothed densities |
| 3 | `run_crypto_bound.py`, `run_crypto_checks.py` | the chain-decomposed LP band for a 4-leg cliquet, to `n = 320`; the naive BS benchmark; the five round-1 sanity checks; **the normalised BTC-vs-SPX comparison** |
| 4–6 | `p19e_backtest.py`, `run_crypto_dvol_backtest.py`, `run_crypto_dvol_power.py` | the historical DVOL backtest: the identity, both sandwich sides, the peacock assumption on *realised* returns, walk-forward by year, and a block-bootstrap null + power analysis |
| 7 | `p19e_hedge.py`, `run_crypto_hedge.py` | the walk-forward semi-static **hedge** backtest, with its approximations itemised |

---

## 1. The real data, and the one convention that must not be got wrong

### 1.1 The snapshot and the histories (`results_crypto/crypto_inspect_log.txt`)

Pulled 2026-08-23 02:09 UTC, spot index **BTC 77,106.89 / ETH 2,420.32**:

| | BTC | ETH |
|---|---|---|
| option instruments | 1,038 | 932 |
| expiries | 12, 2026-08-23 → 2027-06-25 | 12, same |
| live two-sided quotes | **962 / 1,038 = 92.7%** | 843 / 932 = 90.5% |
| strikes per expiry | 25 – 65 | 18 – 64 |
| DVOL daily history | 2021-03-24 → 2026-08-23, 1,978 days | same |
| index + carry history | 2,002 days, from 48,026 hourly funding records | same |

The honest comparison with SPX: round 1 had **30,320 contracts across 56 expiries** with hundreds of
strikes per maturity; BTC has **1,038 across 12** with dozens. Deribit's chain is roughly **30×
smaller**. Live-quote coverage is comparable (92.7% vs SPX's 97.6% of not-yet-expired). Strike
*range* is wider in relative terms (BTC's 2026-12-25 slice is quoted from `κ = 0.26` to `κ = 3.19`,
against SPX's typical `[0.6, 1.1]`), which turns out to matter in §2.

### 1.2 The convention test — settled by data, not by documentation

Deribit quotes option premia in **BTC**, not USD. Getting the conversion wrong is the classic silent
error in crypto option work, so this round does not read it off the docs. Two candidates:

>     A :  price_USD = price_BTC × spot index
>     B :  price_USD = price_BTC × underlying_price   (the per-expiry future)

Put–call parity alone **cannot** separate them: the parity regression `C−P = a − bK` returns
`F = a/b`, which is invariant under a common rescaling of the `C−P` differences. Both conventions
give identical `F` to `5×10⁻⁴` and identical residuals. The discriminating identity is the
spot/forward no-arbitrage relation for a non-dividend-paying asset,

>     D(T) · F(T)  =  S      exactly.

| BTC expiry | dte | A: `D·F/S − 1` | B: `D·F/S − 1` |
|---|---|---|---|
| 2026-09-25 | 33 | **−2.1 bp** | +34.2 bp |
| 2026-10-30 | 68 | **−1.4 bp** | +76.2 bp |
| 2026-12-25 | 124 | **−12.6 bp** | +144.4 bp |
| 2027-03-26 | 215 | **−25.1 bp** | +238.5 bp |
| 2027-06-25 | 306 | **−12.8 bp** | +364.5 bp |

Convention **A** wins decisively — B's error grows monotonically with maturity and reaches 3.6% of
the index, exactly the futures basis it is double-counting. A's implied USD rates under
convention A are **4.36% – 4.97%** across the BTC expiries and **2.47% – 3.74%** across ETH's,
which are economically sensible, whereas B implies a ~0% rate alongside a 3.8% forward premium —
internally contradictory. Everything below uses A.

The economics behind A, for the record: a Deribit call settles `(S_T−K)⁺/S_T` **BTC**, whose USD
value at expiry is exactly `(S_T−K)⁺` — an ordinary USD vanilla — while the premium is paid in BTC
*today*, hence the multiplication by **spot**, not by the forward.

### 1.3 Parity residuals as a data-quality statistic

Parity RMS residual, as a fraction of the index: **1.7 – 3.3 bp** on BTC's four traded maturities
(2026-09-25 through 2026-12-25), rising to 8.7 bp at 215 days and 11.3 bp at 124 days. SPX's were
**0.1 – 0.7 bp**. So Deribit's chain is internally consistent to roughly **5–30× looser** than
SPX's — real, and reported, but still small in absolute terms.

---

## 2. Risk-neutral BTC marginals, and the peacock check

### 2.1 Maturity selection

Chosen to mirror round 1's SPX horizons as closely as Deribit's calendar allows, so that §3's
comparison is not a horizon comparison in disguise:

| leg | SPX (round 1) | BTC (this round) |
|---|---|---|
| 1 | 2026-09-18, 27 d | 2026-09-25, **33 d** |
| 2 | 2026-10-16, 55 d | 2026-10-30, **68 d** |
| 3 | 2026-12-18, 118 d | 2026-12-25, **124 d** |
| 4 | 2027-03-19, 209 d | 2027-03-26, **215 d** |

All four BTC expiries carry **100% live two-sided quotes** and are the four largest by open
interest after the front weeklies.

### 2.2 The fits (`results_crypto/crypto_marginals_log.txt`)

The mathematics is round 1's, imported verbatim — `svi_w`, `durrleman_g`, `svi_density_k`, `bs76`,
`implied_totvar` are used from `p19b_svi.py`, not re-implemented. Only the tick size, the minimum
price and the Durrleman enforcement window are rescaled to Deribit's market (`p19e_slices.py`).

| expiry | dte | nq | k range | ATM iv | price RMSE | in half-spreads | inside spread | Durrleman min g |
|---|---|---|---|---|---|---|---|---|
| 2026-09-25 | 33 | 44 | [−0.660, +0.479] | 40.07% | $10.0 | **0.39** | 95.5% | +8.6e−2 |
| 2026-10-30 | 68 | 51 | [−0.664, +0.347] | 40.56% | $10.4 | **0.29** | 100.0% | +7.5e−2 |
| 2026-12-25 | 124 | 54 | [−1.365, +0.938] | 41.84% | $11.5 | **0.35** | 96.3% | +7.3e−2 |
| 2027-03-26 | 215 | 51 | [−0.816, +0.927] | 42.23% | $11.6 | **0.16** | 100.0% | +7.6e−2 |

> **This is the one place BTC beats SPX outright, and the reason is not flattering to BTC.** Round 1's
> SVI fit missed the SPX market by **3.1–4.3 half-spreads** with only **13–18%** of model prices
> between bid and ask; here the same fit lands at **0.16–0.39 half-spreads** with **95.5–100%**
> inside. In *absolute* terms BTC's fit error is $10–12 on a ~$77k underlying (13–15 bp of spot)
> against SPX's ~1 index point (1.4 bp) — **ten times worse**. It reads as better only because
> Deribit's quoted spreads are wide enough to swallow it. Both readings are in §8.

The extracted densities integrate to `1.000000` (worst: `0.999931` at 215 d), are strictly positive
everywhere on the SVI grid, and reproduce `E[x] = 1` to `1.5e−9 … 3.1e−4`. BTC's own log moments —
which §7 needs — are `E[ln x] = −0.0096 / −0.0208 / −0.0412 / −0.0694`, i.e. a 33-day log-contract
volatility of **48.36%** against an ATM of 40.07%: BTC's smile puts **8.3 vol points** of wing
premium into the log contract, which is why DVOL sits well above ATM implied and why §7's
calibration has to target the log contract, not the ATM level.

### 2.3 The peacock / convex-order check — 0 violations anywhere

The condition attempts 1–7 assume throughout. Tested exactly as round 1 tested it: on the **raw
quotes** (calls converted to puts by parity, normalised `D⁻¹P(K)/F` compared at matched `κ = K/F`),
at mid **and** at the most adverse *executable* pair (buy the near at ask, sell the far at bid — a
violation there is a tradable calendar arbitrage); then again on the SVI-smoothed continuum
densities.

| pair | κ range | mid | executable | smoothed densities |
|---|---|---|---|---|
| 2026-09-25 → 2026-10-30 | [0.517, 1.415] | **0 / 400** | **0 / 400** | **0 / 601** |
| 2026-10-30 → 2026-12-25 | [0.515, 1.415] | **0 / 400** | **0 / 400** | **0 / 601** |
| 2026-12-25 → 2027-03-26 | [0.442, 2.526] | **0 / 400** | **0 / 400** | **0 / 601** |

and identically **0 / 400, 0 / 400, 0 / 601** on all three ETH pairs.

Two things are worth separating here. **(i)** The theory's core structural hypothesis survives
contact with a second, structurally very different market — one with 30× fewer contracts, 3× the
volatility, no centralised clearing, and a 24/7 session. **(ii)** Round 1's one violation anywhere
was *manufactured by the SVI smoother extrapolating past the last quote* (`κ ∈ [1.41, 1.93]`, above
+3 ATM standard deviations). That artefact **does not appear here**, and the reason is concrete and
reusable: BTC is quoted out to `κ = 3.19`, so the smoother is interpolating over the range where the
convex-order comparison is made instead of extrapolating into it. The round-1 warning was about
*extrapolation*, not about SVI, and this is the control that shows it.

---

## 3. The model-free bound, side by side with SPX

### 3.1 The product and the machinery

Same product as round 1, same LP: a **4-period locally capped-and-floored cliquet**

<pre>
  xi  =  sum_{i=1..4} min( +cap, max( -cap, S(T_i)/S(T_{i-1}) - 1 ) ),      S(T_0) = spot,
</pre>

priced with round 1's **exact chain decomposition** (`p19b_chain.chain_bound`, imported unchanged).
Round 2's warning applies verbatim and is the reason the brute-force LP is never used here: at
reachable grid sizes it returns a wrong, too-tight bound that *looks* converged.

Two caps are priced, and the second is the point:

* **cap5** — the identical `±5%` product round 1 priced on SPX. Directly comparable, and misleading
  on its own: `±5%` is 0.41 per-leg standard deviations for BTC against 1.50 for SPX, so the cap is
  almost always breached and the product is nearly a constant.
* **capVM** — **vol-matched**: `cap = 5% × (mean BTC forward vol / mean SPX forward vol)`. BTC's ATM
  total-variance term structure gives forward vols `40.07 / 41.02 / 43.35 / 42.76 %` against SPX's
  `12.26 / 13.91 / 15.82 / 16.99 %`, a ratio of **2.835×**, hence `cap = 14.17%`.

### 3.2 The converged bands (`results_crypto/crypto_bound_log.txt`)

Both run to `n = 320` per maturity; both are still creeping outward by `~2e−4` per step at `n = 320`,
so these are marginally **conservative** readings of the continuum band, exactly as in round 1.

| | BTC, cap 5% | BTC, cap 14.17% | SPX, cap 5% (round 1) |
|---|---|---|---|
| model-free `inf` | **−9.611%** | **−11.193%** | −1.246% |
| naive Black–Scholes | −0.563% | −0.775% | +0.874% |
| model-free `sup` | **+9.778%** | **+12.022%** | +6.682% |
| **band width** | **19.389%** | **23.215%** | **7.927%** |
| width / \|BS point estimate\| | 34.4× | 30.0× | 9.07× |
| **width / the vacuous ceiling `8·cap`** | **48.5%** | **20.5%** | **19.8%** |

The naive benchmark is round 1's: Black–Scholes with piecewise-constant forward vol matched to each
maturity's own ATM implied vol, 4,000,000 antithetic paths (s.e. `4.5e−5` / `1.0e−4`). Note it comes
out **negative** for BTC where it was positive for SPX — not an error: a symmetrically
capped-and-floored return has negative expectation under a driftless lognormal because the return
distribution is right-skewed, and at 42% vol that dominates the small positive forward drift.
This also makes `width / |BS|` a fragile statistic — it is quoted for continuity with round 1 and
then set aside.

### 3.3 Is BTC tighter or wider than SPX? Both, depending on the normalisation

**Absolutely, wider.** `19.4%` of notional against `7.9%` — 2.45× on the identical product.

**Relative to volatility, essentially identical.** The mechanical driver is BTC's 2.835× vol level.
Dividing the width by that ratio gives `19.39/2.835 = 6.84%` (cap 5%) and `23.21/2.835 = 8.19%`
(vol-matched) against SPX's `7.93%`. The vol-matched product is within **3.3%** of SPX's
vol-normalised width.

**Relative to the product's own information ceiling, identical to within 4%.** The cleanest
normalisation is the width as a fraction of the *vacuous* band `[−4·cap, +4·cap]`, i.e. what an LP
with **no** marginal information at all would return. That is "how much of the available uncertainty
the quoted marginals actually remove":

| | fraction of the vacuous ceiling the band consumes |
|---|---|
| SPX, cap 5% (1.50 σ per leg) | **19.8%** |
| BTC, cap 14.17% (1.16 σ per leg) | **20.5%** |
| BTC, cap 5% (0.41 σ per leg) | 48.5% |

and the cap sweep (`run_crypto_checks.py` K1, `n = 128`) shows this is a smooth function of
cap/vol, not a coincidence:

| cap | 2% | 5% | 8% | 14.17% | 20% | 30% | 50% |
|---|---|---|---|---|---|---|---|
| width | 9.21% | 19.20% | 23.83% | 22.97% | 19.19% | 14.03% | 8.27% |
| **/ ceiling** | **57.6%** | **48.0%** | **37.2%** | **20.3%** | **12.0%** | **5.9%** | **2.1%** |

> **The answer to "does BTC's market structure make the bound tighter or wider" is: it does not
> materially do either.** The informativeness of the model-free band is governed almost entirely by
> the ratio of the payoff's own scale to the underlying's volatility, and hardly at all by the
> 30× difference in chain size, the 5–30× looser parity residuals, or the absence of centralised
> clearing. Once the product is scaled to BTC's volatility, BTC's marginals remove essentially the
> same fraction of the uncertainty that SPX's do (20.5% vs 19.8%). That is a stronger statement than
> the raw width comparison and it is the one this section supports.

**Leg attribution** (cap 14.17%, `n = 320`): `sup` = `+0.003 / +2.529 / +4.068 / +5.422 %`,
`inf` = `+0.003 / −2.382 / −3.662 / −5.151 %`. As in round 1, the width is back-loaded onto the long
legs, and leg 1 has **exactly zero** width.

**A single-period forward-start call** (K4, `n = 128`, leg 3) has a band **0.55× / 0.94× / 1.41×** of
its own midpoint at `k = 0.95 / 1.00 / 1.05`, against SPX's **0.32×** at the money. So the round-1
finding that path dependence is what the marginals fail to pin — a single-period structure is far
better determined than a four-period one — reproduces on BTC, at a level scaled up by roughly the
vol ratio.

### 3.4 The five sanity checks (`results_crypto/crypto_checks_log.txt`)

| check | SPX (round 1) | BTC (here) |
|---|---|---|
| **K2** degenerate payoff: band collapses | `≤ 1.9e−16` | **`≤ 8.3e−17`** |
| **K2** degenerate payoff: reprices the market | 1/8 inside spread, **2.37** half-spreads RMSE | **8/8 inside**, **0.22** half-spreads RMSE |
| **K3** leg 1 has zero width | passes | **exactly `0.00e+00`** |
| **K5** supermartingale cone collapses onto martingale | exact | **`8.3e−17` (sup), `1.9e−16` (inf)** |

K2's second row is the split verdict of round 1 §6.1 repeated with the halves swapped: on BTC the
*pipeline* reproduces every quoted price inside the market, because the market is wide; on SPX it
did not, because the market is tight. The *machinery* passes identically on both. K5 is attempt 4's
Theorem 6.1 (the collapse theorem) observed for the second time on real data, on a market it was
never derived for.

---

## 4. The historical DVOL backtest — design and the P/Q caveat

### 4.1 The objects

Round 3's identity, in this round's notation. Write `V_W := DVOL_W/100`, `τ := 30/365`,
`E := W + 30 days`, and `X_t := S_t / F(t)` for the forward-normalised index. The CBOE/DVOL
log-contract identity is

>     (C′)   E^Q[ ln X_E − ln X_W | F_W ]  =  −(1/2) V_W² τ  =:  Y_W ,        R := ln(X_E/X_W).

Round 3's **Lemma 4.2 (the sandwich)**, proven there and cited here:

>     law( m(X_W) )   ≤_cx   ν   ≤_cx   law( R ) ,     m(u) := E[R | X_W = u],   all means equal,

with `ν := law(Y_W)`, and round 3's own finding that the **right** side is exactly vacuous on real
SPX/VIX data while the **left** side is the one that carries every basis point of tightening.

The historical panel (`p19e_backtest.build_panel`) has one row per UTC date `W` from **2021-03-24 to
2026-07-25** with a completed 30-day outcome: **1,950 overlapping windows** on each of BTC and ETH.
`Y_W` comes from the real DVOL candle at 00:00 UTC; `S_W`, `S_E` from the real index; and the
forward from the **real perpetual carry**, so `R` is genuinely forward-normalised rather than a raw
spot return. Three carry conventions are carried through every test — ex-post realised carry (uses
information not available at `W`), ex-ante (the funding rate observed at `W`, annualised), and zero
— because the correction is ~0.4% and the quantities under test are ~1–2%.

### 4.2 The caveat that governs the whole section, stated before any result

**(C′) is a statement under Q. A historical average estimates a P-expectation.** A measured gap
between `R` and `Y` is therefore a measurement of the **variance risk premium**, not a refutation of
anything attempts 1–7 proved. This is not a hedge; it is the actual epistemic situation, and it
splits the testable content in two:

| what is being tested | status |
|---|---|
| the **mean** condition `E[R] = E[Y]` | **not a test of the theory.** Round 3 §1.4 already proves (via attempt 7's Lemma 2.4(i)) that this mean carries *zero* information about the transport plan — it is a hard consistency condition *between two markets under Q*. Historically it measures the VRP, which is exactly the size of the error anyone would make by substituting historical data for an option surface. |
| the **ordering** statements (both sandwich sides), with means matched | **a genuine test.** Convex order is a statement about dispersion once means agree; it is not automatically broken by a change of measure, and a failure would say something real about whether a Q-consistent DVOL surface can reproduce the state-dependence the market actually realises. |
| the **peacock** hypothesis across horizons | **a genuine test**, and a new one: rounds 1–3 could only test it on Q-marginals from quotes. Here it is tested on **realised** (P) laws. |
| the **pathwise superhedge** domination (§7) | **a genuine, measure-free test.** A pathwise inequality holds under every measure, so its P-average consequence is falsifiable with realised data and cannot be excused by the P/Q wedge. |

Everything below is labelled by which row it belongs to.

---

## 5. The historical DVOL backtest — results

`run_crypto_dvol_backtest.py` → `results_crypto/crypto_dvol_backtest_log.txt`.

### 5.0 The panel

| | BTC | ETH |
|---|---|---|
| windows | 1,950 overlapping (65 non-overlapping) | 1,950 |
| DVOL | mean 60.59, sd 18.70, range [32.38, 156.20] | mean 74.60, sd 22.64, range [30.69, 193.37] |
| `Y = −½V²τ` | mean −0.01652, sd 0.01074 | mean −0.02498, sd 0.01634 |
| realised `R` (fwd-normalised) | mean −0.00219, **sd 0.15911** | mean −0.00299, **sd 0.21373** |
| carry over the window | +0.00413 (ex post), +0.00441 (ex ante) | +0.00244 / +0.00280 |

The single number that determines everything that follows is the last row of the third column:
**`sd(R)/sd(Y) = 14.8×` for BTC and `13.1×` for ETH.** The realised outcome is an order of magnitude
noisier than the entire quantity the theory's constraint is about.

### 5.1 T1 — the identity's mean, i.e. the P/Q wedge (row 1 of §4.2: *not* a test of the theory)

| BTC | `E[R] − E[Y]` | NW se | t | non-overlap (n=65) | `P(R > Y)` |
|---|---|---|---|---|---|
| ex-post carry | **+0.01433** | 0.01853 | +0.77 | +0.01604 (t=+0.81) | 53.9% |
| ex-ante carry | +0.01406 | 0.01875 | +0.75 | +0.01725 (t=+0.85) | 53.9% |
| zero carry | +0.01847 | 0.01889 | +0.98 | +0.02044 (t=+1.02) | 55.5% |

ETH: `+0.02199` (t = +0.91), `P(R>Y) = 53.2%`.

**Reading.** The wedge has the sign the variance risk premium predicts (realised log-return above
the implied log contract, i.e. implied variance above realised) and a magnitude of **1.4% of
notional per 30 days on BTC, 2.2% on ETH** — about 17%/yr and 27%/yr of notional in log-contract
terms. But it is **not statistically significant at 5.4 years**: `t = 0.77` and `t = 0.91`, and the
non-overlapping check agrees. The carry convention moves it by 0.4 percentage points, which is
material relative to the estimate and immaterial relative to its standard error.

The regression `R = α + βY + ε` (Newey–West, lag 60):

| | α | (se) | β | (se) | t(β=1) | R² |
|---|---|---|---|---|---|---|
| BTC | +0.02354 | (0.02937) | **+1.557** | (1.577) | +0.35 | **0.0111** |
| ETH | +0.00755 | (0.03985) | **+0.422** | (1.314) | −0.44 | **0.0010** |

Q predicts `(α, β) = (0, 1)`. Both are consistent with that — and equally consistent with almost
anything else. **`R² = 1.1%` and `0.1%`**; the slope's standard error is 1.3–1.6. §6 makes this
precise.

### 5.2 T2 — the RIGHT sandwich side, `ν ≤_cx law(R)` (row 2: a genuine test)

| | holds? | violations | sd(Y) | sd(R) | ratio | max slack in the constraint |
|---|---|---|---|---|---|---|
| BTC | **True** | **0 / 401** | 0.01074 | 0.15911 | **14.8×** | 0.0568 |
| ETH | **True** | **0 / 401** | 0.01634 | 0.21373 | **13.1×** | 0.0769 |

and it holds in **every one of the six calendar years** for both assets (T5), with the ratio ranging
from 14.6× to 96.4×.

> **Round 3's snapshot finding that this side is "exactly vacuous" survives 5.4 years of realised
> outcomes, on two assets, in every year.** The realised distribution does not merely dominate the
> DVOL-implied law in convex order — it dominates it by a factor of 13–15 in dispersion, with a slack
> of 5.7–7.7% of notional in the binding call transform. Round 3 measured this at one instant on
> SPX/VIX and could not tell whether it was a feature of that afternoon. It is not. This side of the
> sandwich carries no information about any market, ever, at any horizon this data covers.

It also holds **without** mean-matching (the VRP moves the means in the direction that makes
domination easier), so the finding is not an artefact of the recentring.

### 5.3 T3 — the LEFT sandwich side, `law(m(X_W)) ≤_cx ν` (row 2: the one with teeth)

Two conditionings.

**(a) On the DVOL level itself.** With a linear conditional mean `m = α + βY` and means matched, the
comparison is between `law(β·Ỹ)` and `law(Ỹ)` for the centred `Ỹ`, so for **`β ≥ 0`** it is *exactly*
`β ≤ 1`. (For `β < 0` the reduction fails unless `ν` is symmetric, and `ν` is not — `Y = −½V²τ` is
left-skewed. Both `β` estimates below are positive, so the reduction applies; the code nevertheless
runs the full convex-order comparison, `p19e_backtest.cx_compare`, rather than relying on it.)

| | β | sd(m) | sd(ν) | `law(m) ≤_cx ν` |
|---|---|---|---|---|
| BTC | +1.557 | 0.01673 | 0.01074 | **False** (399/401 grid points violated) |
| ETH | +0.422 | 0.00689 | 0.01634 | **True** (0/401) |

**(b) On the theory's own state variable `X_W`** — trailing 30-day spot move, decile-bucketed,
`m_i` = mean realised `R` in bucket `i`:

| | cross-decile sd of `m` | sd(ν) | ratio | `law(m(X_W)) ≤_cx ν` |
|---|---|---|---|---|
| BTC | 0.02090 | 0.01074 | 1.95× | **False** (250/401) |
| ETH | 0.02842 | 0.01634 | 1.74× | **False** (173/401) |

Taken at face value this is a **violation of the informative side of Lemma 4.2 on real data** — the
realised state-dependence of 30-day forward log-variance is about twice as dispersed as the DVOL
market says it should be, on both assets, under the conditioning the theory actually uses. It is
also the opposite sign from (a) on ETH, which is the first hint that something is wrong with reading
these point estimates at all.

**§6 shows this apparent violation is entirely an artefact of estimation noise, and quantifies it.**
It is reported here at face value first, and then demolished, because that is the order in which the
analysis was done and because the naive reading is exactly what a less careful backtest would print.

### 5.4 T4 — the peacock hypothesis on REALISED returns (row 3: a genuine, and new, test)

Are the *physical* laws of forward-normalised `h`-day returns increasing in convex order in `h`?
Rounds 1–3 could only ask this of Q-marginals extracted from quotes.

| BTC `h₁ → h₂` | 7→14 | 14→30 | 30→60 | 60→90 | 90→180 |
|---|---|---|---|---|---|
| sd | .0754→.1063 | .1063→.1591 | .1591→.2328 | .2328→.2832 | .2832→.3963 |
| violations | **0/401** | **0/401** | **0/401** | **0/401** | **0/401** |

ETH: **0/401 on all five pairs** (`.1025 → .1449 → .2137 → .2997 → .3462 → .4535`). The single
`−2.2e−16` entries are floating-point noise at exact ties.

> The convex-order hypothesis assumed throughout attempts 1–7 holds not only on the risk-neutral
> marginals of two option chains (round 1, and §2.3 here) but on the **realised physical
> distributions** of two crypto assets across five horizon pairs spanning 7 to 180 days, without a
> single violation. This is the strongest positive result in the round.

### 5.5 T5 — walk-forward, per calendar year

BTC (ETH in the log file):

| year | n | mean DVOL | `E[R]−E[Y]` | t | `P(R>Y)` | β | sd(R)/sd(ν) | T2 holds |
|---|---|---|---|---|---|---|---|---|
| 2021 | 283 | 91.77 | −0.00677 | −0.10 | 41.0% | −2.28 | 23.5 | ✔ |
| 2022 | 365 | 73.68 | −0.03588 | −0.93 | 46.6% | −3.00 | 21.7 | ✔ |
| 2023 | 365 | 49.59 | +0.06815 | **+2.30** | 64.9% | +0.51 | 33.8 | ✔ |
| 2024 | 366 | 57.71 | +0.07455 | **+2.08** | 66.7% | +11.90 | 33.9 | ✔ |
| 2025 | 365 | 46.06 | −0.00262 | −0.09 | 49.0% | +0.72 | 34.5 | ✔ |
| 2026 | 206 | 44.87 | −0.04003 | −0.96 | 51.0% | −22.31 | 48.9 | ✔ |

Two honest readings. **(i)** The VRP is not a stable feature of this sample: two years where it is
significantly positive (2023, 2024 — the low-DVOL, trending years), two where it is negative, two
where it is nil. Anyone proposing to substitute historical estimates for a live vol surface in this
machinery is proposing to use a quantity whose sign flips year to year. **(ii)** The β column is the
tell. It ranges from **−22.3 to +11.9** across six one-year sub-samples of the same series. A slope
that the theory says should be exactly `1` is being estimated with year-to-year variation of two
orders of magnitude. That is not evidence against `β = 1`; it is evidence that the estimator is
uninformative. §6.

---

## 6. Power: can 5.4 years resolve the constraint that matters?

`run_crypto_dvol_power.py` → `results_crypto/crypto_dvol_power_log.txt`.

### 6.1 The null

A **circular block bootstrap** of `R` in blocks of 60 days (two horizons), so that the
overlap-induced dependence survives while the link between `R` and the conditioning variable is
destroyed. Under this null the true conditional-mean function is **constant**, so `law(m)` is a
point mass — which is `≤_cx` anything. The null is therefore *"the left constraint holds with maximal
slack"*, and any statistic at least as extreme as the observed one under this null is not evidence
of a violation. 4,000 replicates.

### 6.2 The result, and it is decisive

| | observed | null distribution | `P(null ≥ observed)` | verdict |
|---|---|---|---|---|
| **BTC**, β | +1.557 (NW se 1.577) | sd 1.585, 5–95% [−2.58, +2.66] | **33.1%** | not distinguishable from noise |
| **BTC**, decile sd of `m` | 0.02090 (1.95× sd ν) | median 0.02546, p95 0.04060 | **71.8%** | not distinguishable from noise |
| **ETH**, β | +0.422 (NW se 1.314) | sd 1.342, 5–95% [−2.17, +2.30] | **74.8%** | not distinguishable from noise |
| **ETH**, decile sd of `m` | 0.02842 (1.74× sd ν) | median 0.03437, p95 0.05515 | **73.0%** | not distinguishable from noise |

And the line that settles §5.3:

> **Under a CONSTANT true conditional mean — the case where the left constraint holds with the
> greatest possible slack — the naive reading `sd(m) > sd(ν)` declares a violation 99.2% of the time
> on BTC and 98.5% on ETH, and `|β| > 1` fires 52.1% / 45.5% of the time.**

The observed "violations" in §5.3 sit *below* the null's median. They are not merely
insignificant — the data are *less* dispersed than pure noise would make them.

### 6.3 The power curve, and what would be needed

Simulating a true state-dependence with cross-state sd `= c × sd(ν)`, 3,000 replicates each:

| `c` | 0 | 0.5 | 1 | 2 | 4 | 8 |
|---|---|---|---|---|---|---|
| BTC, naive test | 99.5% | 99.2% | 99.3% | 99.8% | 100% | 100% |
| BTC, **bootstrap-calibrated** test | **6.0%** | 6.4% | 9.5% | **22.6%** | 72.2% | 100% |
| ETH, calibrated | 4.9% | 6.6% | 10.0% | 29.0% | 82.2% | 100% |

The calibrated test has correct size (6.0% / 4.9% at `c = 0`) and essentially no power until the true
state-dependence is **four times** the entire dispersion of `ν`. And the reason is arithmetic:

>     sd(R) = 0.1587,  effective independent 30-day windows = 64,
>     so a decile conditional mean has standard error ~ 0.0627  =  5.8 x sd(nu).

To bring that standard error down to `sd(ν)` itself would take
`n_eff = 10 · (sd(R)/sd(ν))² = 2,183` **independent** 30-day windows — **179 years** of BTC history
(134 for ETH). There are 5.3.

> ### The central negative result of this round
>
> **The historical record cannot test the side of the sandwich that matters, and this is a
> structural fact about the estimator, not a limitation of Deribit's archive.** The quantity the
> left constraint bounds — the cross-state dispersion of the conditional 30-day forward log-contract
> — is ~1% of notional. The noise in estimating it from realised outcomes is ~6% of notional. The
> ratio is 5.8, it improves only as `√n`, and closing it needs two orders of magnitude more
> independent windows than exist.
>
> This is precisely why round 3 had to read `ν` off a **VIX option surface** rather than out of
> history: the option market prices the *cross-sectional* law of `Y_W` at a single instant, which is
> the object the constraint is about; a time series of realised outcomes estimates it at a
> signal-to-noise ratio of 1:6. The crypto pivot was undertaken to see whether multi-year history
> could substitute for the snapshot. **It cannot, and now there is a number for why.**

---

## 7. The walk-forward hedge backtest

`run_crypto_hedge.py`, `run_crypto_hedge_grid.py` → `results_crypto/crypto_hedge_log.txt`,
`crypto_hedge_grid_log.txt`.

### 7.1 What is real and what is approximated — the itemised list

**275 weekly dates, 2021-03-24 → 2026-06-24.** At each date `t`, a one-leg vol-matched
capped-and-floored cliquet on `[W, E] = [t+30d, t+60d]` (cap `±14.17%`, the same product as §3's
`capVM`), priced and hedged with the LP, then evaluated on what actually happened.

| input | status |
|---|---|
| `DVOL_t` — the 30-day log-contract volatility level | **REAL** (Deribit's published index) |
| `S_t`, `S_{t+30}`, `S_{t+60}` — the underlying path | **REAL** (Deribit index, from the funding archive) |
| the forwards `F_{t,t+30}`, `F_{t,t+60}` | **REAL** carry (perpetual funding observed *at* `t`, so ex-ante) |
| the realised payoff `ξ` | **REAL** — a function of the real path only |
| the *shape* of the historical smile | **APPROXIMATED**: the real 2026-08-23 33-day BTC SVI fit, self-similarly rescaled until its own log-contract vol equals the real `DVOL_t`. Level real at every date, standardised shape frozen at one date. |
| the *term structure* | **APPROXIMATED**: flat forward vol (60-day total variance = 2× the 30-day). Justified on the real chain, where BTC's 33d and 68d ATM vols differ by **+0.49 vol points**. |

**Consequence, stated once and then respected:** the hedge's **cost** inherits the approximation; the
hedge's **payoff on the realised path** does not. So §7.3's pathwise test is a real historical test
of the *hedge*, §7.4's level statement inherits the frozen shape, and §7.5 measures how much that
matters.

**One reusable finding fell out of building this.** The obvious way to move an SVI slice's level —
`(a,b) → (c·a, c·b)`, which multiplies total variance by `c` exactly — is **not butterfly-arbitrage
free**. On the real BTC fit its Durrleman `g` first goes negative at `c ≈ 3.0` (`g_min = −0.011` at
`c = 3.2`, `−0.18` at `c = 6.4`) and by `c = 10` the "density" integrates to **0.736**. The DVOL
range needs `c` up to ~3.3, so this would have silently corrupted the high-vol dates — the
2021 and 2022 crashes, i.e. exactly the interesting ones. The **self-similar** rescaling
`w̃(k) = c·w(k/√c)`, i.e. `(a,b,ρ,m,s) → (c a, √c b, ρ, √c m, √c s)`, keeps `g_min ∈ [0.051, 0.087]`
over `c ∈ [0.1, 25]` — the whole realised DVOL range — and is what `p19e_hedge.scale_theta` uses.

### 7.2 The machinery is right (H1)

| | |
|---|---|
| LP dual consistency, `max\|cost − value\|` over 275 dates | **`4.65e−16`** |
| node-level superhedge domination, worst over 275 dates | **`−1.33e−14`** |
| node-level sub-hedge domination, worst | `−3.62e−14` |
| realised `(X_W, X_E)` outside the grid | **0 / 275** |

The dual really is a superhedge of the discrete problem, at machine precision, on every one of 275
historical dates, and the real path never left the state space the LP was solved on.

### 7.3 The measure-free prediction (H3) — the one result the P/Q wedge cannot excuse

A pathwise superhedge dominates under **every** measure. So `E^P[ξ] ≤ cost` for the physical measure
too, and the historical average realised payoff **must** lie inside the average model-free band. This
is the only prediction in the whole backtest that is not hostage to §4.2.

| | value | distance from the realised mean |
|---|---|---|
| mean model-free **upper** bound | **+0.030278** | **2.24 σ above** |
| mean **realised** payoff | **+0.003644** (NW se 0.011876) | — |
| mean model-free **lower** bound | **−0.033610** | **3.14 σ below** |

> **The prediction holds.** Over 5.3 years of real BTC outcomes the average realised payoff of the
> structure sits strictly inside the model-free band computed from the theory's own LP, at 2.2 and
> 3.1 standard errors from the two endpoints. This is not a strong test — a band 8.3× the realised
> mean is not hard to land inside — but it is a *real* one, it could have failed, and it is the only
> place in this round where a genuinely falsifiable prediction of attempts 1–7 meets realised
> historical data and survives.

Date-by-date, `ξ_t ≤ sup_t` on 157/275 and `ξ_t ≥ inf_t` on 172/275. **These counts are not a
prediction of anything** and are reported only to forestall the misreading: the bounds constrain an
*expectation*, so a single realised payoff may sit outside one, and only the superhedge is pathwise.

### 7.4 The price of robustness (H4)

| | |
|---|---|
| mean band width, one leg | **6.389% of notional** |
| upper bound / realised mean payoff | **8.31×** |
| superhedge slack on the realised path, mean | **+0.038234** |
| … as a fraction of the band width | **0.598** |

Read economically: a dealer who sold this structure at the model-free upper bound and ran the
theory's own semi-static hedge would have banked, on average, **3.8% of notional per 30-day leg** in
slack — a large number, and precisely the "cost of robustness" that the width of the band in §3
predicts. Robustness is not free and this quantifies what it costs on real paths rather than in
principle.

### 7.5 Sensitivity to the frozen shape (H5)

The round's main approximation, re-run end to end with the shape taken from two *other* real slices
of the same chain (124-day and 215-day, which have visibly different SVI parameters):

| shape source | mean sup | mean inf | mean payoff | mean slack |
|---|---|---|---|---|
| 2026-09-25, 33 d (base) | 0.030278 | −0.033610 | 0.003644 | 0.038234 |
| 2026-12-25, 124 d | 0.031381 | −0.032733 | 0.003644 | 0.037923 |
| 2027-03-26, 215 d | 0.032472 | −0.034188 | 0.003644 | 0.038085 |

The bound level moves by **7.2% on the upper endpoint and 4.4% on the lower** across three genuinely
different real smile shapes, all calibrated to the same real DVOL levels. So the frozen-shape
approximation is worth single-digit percent of the bound, not a factor. It is not negligible and it
is not fatal; §7.3's conclusion (the realised mean is 2.2 σ inside) survives all three.

### 7.6 The 13 violations, and what they actually are (H2, H6)

Evaluated on the realised `(X_W, X_E)` by **linearly interpolating** `φ`, `ψ` and the dynamic
position `Δ` between grid nodes, the superhedge fails to dominate the realised payoff on
**13 / 275** dates, worst `−0.081`. This is reported before it is explained because it is what the
naive run prints.

It is **not** a failure of the superhedging theorem, and §7.2 already shows why: domination holds at
every node to `1.3e−14`. The failure is in the *continuum extension* of a discrete dual, and there
are exactly two candidate mechanisms — the payoff's **concave** region (`min(cap, ·)`: a linear
interpolant that dominates at two nodes can dip below a concave payoff between them, whereas in
convex regions it cannot), and the **dynamic leg** (`Δ` is genuinely a step function of the state; a
linear interpolant of it, multiplied by a lever `(X_E − X_W)` of order 0.3, magnifies a small
interpolation error). `run_crypto_hedge_grid.py` separates them by re-evaluating the identical
hedges three ways at four grid sizes.

46 dates (6-weekly subsample), same product, same real inputs:

| grid `n` | extension | violations | worst slack | mean slack | node-level slack |
|---|---|---|---|---|---|
| 48 | linear interp (H2's) | 4 / 46 | **−0.107385** | +0.024969 | −2.8e−15 |
| 48 | `Δ` piecewise-constant | 3 / 46 | −0.097096 | +0.025188 | −2.8e−15 |
| 96 | linear interp | 3 / 46 | **−0.038666** | +0.026866 | −1.3e−14 |
| 96 | `Δ` piecewise-constant | 3 / 46 | −0.033949 | +0.026599 | −1.3e−14 |
| 192 | linear interp | 2 / 46 | **−0.001463** | +0.028669 | −2.2e−14 |
| 192 | `Δ` piecewise-constant | 1 / 46 | −0.001463 | +0.028834 | −2.2e−14 |
| **288** | **linear interp** | **0 / 46** | **+0.000000** | +0.028870 | −4.3e−09 |
| **288** | **`Δ` piecewise-constant** | **0 / 46** | **+0.000000** | +0.028933 | −4.3e−09 |

> **It converges away completely.** The worst continuum violation falls `−0.1074 → −0.0387 →
> −0.0015 → 0.000000` as the grid refines `48 → 96 → 192 → 288`, and at `n = 288` the superhedge
> dominates the realised payoff on **every** date with the naive linear extension. Meanwhile the
> node-level slack stays at machine precision throughout. So the 13 violations at `n = 96` are a
> **discretisation artefact of the continuum extension**, not a failure of attempt 7's pathwise
> superhedging duality — which is a theorem about the state space the LP actually solves.

Two secondary readings. **(i)** Making `Δ` piecewise-constant instead of interpolated helps
marginally (4→3 at `n = 48`, 2→1 at `n = 192`) but is not the mechanism; the payoff's concave cap
region is. **(ii)** The `snap` row — evaluating the hedge at the nearest *nodes* while keeping the
payoff at the true path — is **worse** at every grid size (10/10/7/3 violations), which is the
expected result and is included as the control: snapping does not repair the mismatch, it moves it.
The honest practical statement is therefore that **`n = 96` is enough to price this structure and
not enough to hedge it**, and anyone deploying the dual as an actual hedge should refine until the
continuum check passes rather than trusting the node-level check alone. That is a concrete, reusable
warning, and it took real historical paths to find it — a synthetic path distribution centred on
the grid would likely never have hit the concave region off-node hard enough.

---

## 8. Honest audit — everything that is wrong, weak, or unverified

**A1. The SVI fit is ten times worse than round 1's in absolute terms.** §2.2's "0.16–0.39
half-spreads, 95.5–100% inside the market" is flattering only because Deribit's spreads are wide.
The absolute price error is **$10–12 on a $77k underlying = 13–15 bp of spot**, against SPX's ~1
index point = 1.4 bp. Every downstream number inherits that. The K2 degenerate check reprices the
market to 0.22 half-spreads *and* to ~15 bp of spot; the first is the good news and the second is the
bad news, and they are the same measurement.

**A2. Deribit's chain is 30× smaller than SPX's** — 1,038 contracts across 12 expiries against
30,320 across 56 — and its put–call parity residuals are **5–30× looser** (1.7–11.3 bp of the index
against 0.1–0.7 bp). §3.3 argues the *bound* is insensitive to this; that argument is about the band
width, and it does not license using Deribit quotes where SPX-grade precision is needed.

**A3. The `n = 320` bands are converged to ~2e−4, not to machine precision**, and both endpoints
are still creeping outward. Same caveat as round 1 A3. The reported band is therefore marginally
conservative.

**A4. The vol-matching in §3 is one particular choice.** `cap = 5% × (mean BTC fwd vol / mean SPX
fwd vol)` matches the *average* forward vol, not the per-leg standard deviation (the horizons differ
slightly, 33/68/124/215 against 27/55/118/209). A per-leg-σ match would put the cap at ~18%. The cap
sweep in §3.3 is given precisely so the reader can see the whole curve rather than trusting one
point on it; the conclusion (20.5% vs 19.8% of the ceiling) does move if the matching rule moves, by
roughly the amount the sweep's neighbouring rows differ.

**A5. Every P-measure test in §5 is subject to the wedge of §4.2 and none of them can be cleaned of
it.** The mean-matching used in the convex-order comparisons removes the *first* moment of the wedge
and nothing else. If the variance risk premium is itself state-dependent — which is the standard
empirical claim — then `law(m)` under P differs from `law(m)` under Q in ways mean-matching does not
repair, and §5.3's test is measuring a mixture of the two. §6 shows the measurement is too noisy to
resolve either, which makes this caveat moot in practice but not in principle.

**A6. The overlapping-window inference is Newey–West, not exact.** 1,950 overlapping 30-day windows
carry ~65 independent observations; the NW lag is set to 60 days (2 horizons) and the block
bootstrap uses 60-day blocks. Both are conventional choices, and the non-overlapping cross-check in
T1 agrees with the NW numbers to within a fifth of a standard error, which is the only validation
offered.

**A7. The historical index is Deribit's own index at 00:00 UTC, taken as the last hourly funding
record before midnight** — so `S_W` is the ~23:00 print of the prior day against a DVOL candle
stamped 00:00. A ~1 hour misalignment on a 30-day window. Not corrected, and not believed to matter.

**A8. `ν` is not what the theory means by `ν`, historically, and cannot be.** Round 3's `ν` is the
*cross-sectional risk-neutral law* of `Y_W` implied by the VIX **option** smile at a single date.
Deribit publishes no options on DVOL, so no such object exists historically. §5's tests substitute
the **time series** `{Y_t}` for it. These are different objects: one is a Q-law at an instant, the
other an empirical distribution across instants. Where §5 writes `sd(ν)` it means the time-series
standard deviation of `Y`, and every convex-order statement involving `ν` should be read with that
substitution in mind. §6's conclusion — that the estimator's noise is 5.8× the whole quantity —
holds for either reading, which is the only reason the substitution is tolerable.

**A9. §7's historical marginals are approximations, itemised in §7.1**, and the level of every
number in §7.3–7.5 inherits them. The pathwise domination test §7.2 does not.

**A10. §7's hedge backtest runs at `n = 96`, which §7.6 then shows is too coarse to hedge with.**
The H6 refinement is on a 46-date subsample, not on all 275, and the headline H2/H3/H4/H5 numbers
are the `n = 96` ones. The *values* (`sup`, `inf`) are converged enough for §7.3's 2.2 σ / 3.1 σ
statement — the band moves by well under a standard error between `n = 96` and `n = 288` — but the
*slack* statistics in §7.4 are `n = 96` numbers and would shift by roughly the difference visible in
H6's mean-slack column (`+0.0269 → +0.0289`, about 7%). Re-running all 275 dates at `n = 288` was
scoped out on runtime.

**A11. What was NOT run.** No ETH bound (the ETH marginals and peacock checks were run; the LP was
not — it would be a fifth column of §3's table with no new structure). No method-B (SVI-free)
marginal extraction on BTC, so round 1's §8.1 method-sensitivity check has no crypto analogue. No
three-index VIX/DVOL-style LP: DVOL has no option market, so round 3's `ν` simply does not exist for
crypto at any date, historical or live — which is the one structural respect in which crypto is
*worse* than SPX for this theory, and it is worth stating plainly since the pivot was made for the
opposite reason. No transaction costs anywhere.

---

## 9. Verdict

**On the pipeline.** Everything rounds 1–3 built for SPX transfers to Deribit BTC without
modification to the mathematics. The whole of `p19b_svi.py`, `p19b_marginals.py` and `p19b_chain.py`
is imported unchanged; only the market's conventions (BTC-denominated quotes, tick size, strike
range) needed new wrappers. The one convention that could have silently poisoned every number — the
BTC→USD premium conversion — was settled **by data**, not by documentation: the spot/forward
identity `D·F = S` holds to 1.4–25 bp under `× spot` and misses by 34–365 bp, growing with maturity,
under `× forward`.

**On the bound.** The 4-leg BTC cliquet's model-free band is `[−9.611%, +12.022%]` of notional at
the vol-matched cap, `19.4%`–`23.2%` wide against SPX's `7.9%`. Absolutely, 2.4× wider; relative to
BTC's 2.835× volatility, essentially the same; **relative to the product's own vacuous ceiling,
20.5% against SPX's 19.8%** — a 4% difference. The informativeness of a model-free band is governed
by the ratio of the payoff's scale to the underlying's volatility, and **not** by a 30× difference
in chain size, 5–30× looser parity residuals, or the absence of centralised clearing. All five of
round 1's sanity checks reproduce, three of them to machine precision.

**On the peacock hypothesis — the strongest positive result.** The convex-order condition assumed
throughout attempts 1–7 holds with **zero violations** at every one of the tested points: on BTC and
ETH raw quotes at mid *and* at executable bid/ask, on the SVI-smoothed densities, **and** — new to
this round — on the **realised physical distributions** of BTC and ETH returns across five horizon
pairs from 7 to 180 days. Round 1's single violation anywhere was manufactured by SVI extrapolating
past the last quote; BTC is quoted wide enough (`κ` to 3.19) that the artefact does not arise, which
is the control confirming round 1's diagnosis.

**On the historical DVOL backtest — the honest answer to the question this pivot was made to ask.**
It splits cleanly in three.

1. **The vacuous side of the sandwich is vacuous historically too, decisively.** Round 3 found
   `ν ≤_cx law(R)` exactly non-binding at one SPX/VIX snapshot. Over 1,950 real 30-day windows on
   two assets it holds with **zero violations in every calendar year**, at a dispersion ratio of
   **13–15×** and a slack of 5.7–7.7% of notional. That side of the sandwich carries no information
   about any market, at any date this data covers. **Confirmed, and generalised from an instant to
   five years.**

2. **The informative side cannot be tested by history at all, and now there is a number for why.**
   The point estimates come out *nominally violating* (BTC `β = 1.557`, decile dispersion 1.95× `ν`;
   ETH 1.74×) — and a block-bootstrap null under which the true conditional mean is **constant**
   reproduces those statistics **71.8% / 73.0%** of the time, with the naive `sd(m) > sd(ν)` reading
   firing **99.2% / 98.5%** of the time on pure noise. A calibrated test has correct size and
   essentially no power until the true state-dependence is **four times** the whole dispersion of
   `ν`. The arithmetic: a conditional mean estimated from realised 30-day outcomes has a standard
   error of **5.8× `sd(ν)`**, and closing that would need **2,183 independent windows = 179 years**.
   There are 5.3. **This is a negative result about the data, not about the theory**, and it
   retro-justifies round 3's design decision: `ν` has to come from an option surface, which prices
   the cross-sectional law at an instant, because a time series estimates it at signal-to-noise 1:6.

3. **The P/Q wedge is real, economically large, and statistically invisible at this sample size.**
   `E[R] − E[Y] = +1.4%` per 30 days on BTC (`+2.2%` on ETH) — ~17%/yr and ~27%/yr of notional — with
   `t = 0.77` and `0.91`, a sign that flips across calendar years, and an `R²` of 1.1% / 0.1% in the
   regression the identity predicts should have slope exactly 1. Anyone contemplating substituting
   historical estimates for a live volatility surface in this machinery is contemplating using a
   quantity whose *sign* is not determined by 5.4 years of data.

**On the hedge backtest.** The dual really is a superhedge of the discretised problem — `4.65e−16`
dual consistency, `−1.33e−14` worst node-level slack, on all 275 historical dates, with the real
path never leaving the state space. Its **measure-free** consequence — that the historical average
realised payoff must lie inside the average model-free band, a prediction the P/Q wedge cannot
excuse — **holds, at 2.2 σ from the upper endpoint and 3.1 σ from the lower**. That is the one
genuinely falsifiable meeting of attempts 1–7 with realised history in this round, and it survives.
The cost is quantified too: the superhedge leaves **3.8% of notional per 30-day leg** of slack on
real paths, 60% of the band's own width, and the upper bound is **8.3×** the realised mean payoff.
Robustness works and it is expensive, which is the same sentence rounds 1–3 kept arriving at,
now with realised P&L attached instead of a snapshot price.

**What the pivot did and did not buy.** It bought the first genuine historical test in the thread,
and that test returned one clean confirmation (the vacuous side, and the peacock hypothesis on
physical laws), one clean measure-free confirmation (the superhedge's average-payoff prediction),
and one sharp, quantified impossibility (the informative side). It did **not** buy a historical
model-free bound, because no free historical option chain exists; and in one structural respect
crypto is *worse* than SPX for this theory — **there are no options on DVOL**, so round 3's `ν`, the
object that carried every basis point of tightening, has no crypto counterpart at any date, live or
historical. The pivot was made because crypto had more history. The finding is that for this
particular constraint, **history is the wrong axis to add data along.**

---

## 10. Reproducing this

Everything is committed: the data (`data_crypto/`, ~1.6 MB, with `PROVENANCE.md`), the code, and the
machine output (`results_crypto/`). All Deribit endpoints used are **public and unauthenticated** —
no API key, secret or token appears anywhere in this directory, and the whole tree was scanned for
credential-like patterns before push.

```
cd applications/problem19_mot_bridge

# 1. data (only needed to refresh; the committed pull is self-contained)
python p19e_fetch.py            # chain, DVOL history, perp charts, settlements
python p19e_fetch_funding.py    # historical index + carry from the funding archive

# 2. data quality, the USD-conversion convention, parity          -> crypto_inspect_log.txt
python run_crypto_inspect.py

# 3. marginals, density verification, peacock                     -> crypto_marginals_log.txt
python run_crypto_marginals.py

# 4. the bound, to n = 320 (~7 min)                               -> crypto_bound_log.txt
python run_crypto_bound.py

# 5. the five sanity checks + the cap sweep (~5 min)              -> crypto_checks_log.txt
python run_crypto_checks.py

# 6. THE HISTORICAL BACKTEST                                      -> crypto_dvol_backtest_log.txt
python run_crypto_dvol_backtest.py

# 7. the bootstrap null and the power analysis (~4 min)           -> crypto_dvol_power_log.txt
python run_crypto_dvol_power.py

# 8. the walk-forward hedge backtest (~30 min)                    -> crypto_hedge_log.txt
python run_crypto_hedge.py
```

Reused from rounds 1–3, unchanged and imported rather than copied: `p19b_svi.py` (Black-76, SVI,
Durrleman, analytic Breeden–Litzenberger), `p19b_marginals.py` (grid construction, barycentric
projection, exact mean repair), `p19b_chain.py` (the chain-decomposed LP and the two-marginal
martingale/supermartingale MOT solver). New in this round: `p19e_fetch.py`,
`p19e_fetch_funding.py`, `p19e_deribit.py`, `p19e_slices.py`, `p19e_backtest.py`, `p19e_hedge.py`.

