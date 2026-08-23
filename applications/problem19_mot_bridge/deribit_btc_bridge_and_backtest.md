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

> **VERDICT — placeholder, filled in at §9.**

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

## 5. The historical DVOL backtest — results

## 6. Power: can 5.4 years resolve the constraint that matters?

## 7. The walk-forward hedge backtest

## 8. Honest audit

## 9. Verdict

## 10. Reproducing this
