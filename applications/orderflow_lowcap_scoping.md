# OP1 applied — scoping gate: does a lower-cap pair rescue the flow-driven horizon flip?

**Date:** 2026-08-06.
**Branch:** `applications/orderflow-lowcap-scoping` (merges
`applications/horizon-structure-orderflow`, whose validated machinery is reused
unmodified).
**Theory under test:** unchanged — `notes/problem1_horizon_structure/attempt1.md`
(fast layer, eq. 4.1) and `attempt2_masking_lemma.md`. Nothing here re-derives or
disputes their mathematics.
**Prior applied result being extended:** `applications/horizon_orderflow/scoping.md`
(stage-1 **NO-GO** on BTC/ETH, adversarially verified CONFIRMED 2026-08-04).
**Scope:** a cheap scoping gate, deliberately *not* a pre-registered pipeline. No
DSR, no PBO, no OOS split, no bootstrap beyond a 12-chunk sign check. Point
estimates plus an honest plausibility read, which is all a kill/proceed decision
needs.

**Verdict: NO-GO.** The load-bearing empirical premise is false — and false in the
opposite direction to the one assumed. Do not build the pipeline.

---

## 0. One-paragraph answer

The hypothesis was that BTC/ETH are so algorithmically efficient that
market-making and arbitrage swamp the flow-driven signal, and that a thinner pair
would show a higher ratio of flow-driven to total return variance, turning the
prior branch's genuine-but-too-weak momentum band into a viable one. Measured on
2 years of 1-minute Binance USDT-M perpetual data with the prior branch's own
coherence decomposition, **every one of five lower-cap candidates has a *lower*
flow-driven variance share than BTC/ETH, not a higher one** (0.168–0.210 vs
0.246/0.231; ratios 0.70–0.88), and across all seven symbols the share is
*positively* rank-correlated with 24-hour volume (Spearman **+0.714**). The
ordering survives three different definitions of signed flow, two Welch
resolutions, explicit coherence debiasing, restriction to the high-frequency band
where the momentum band actually lives, bar aggregation to 5/15/60 minutes, and
half-year sub-periods. Separately, a correction to this gate's own framing: the
"roughly 2× too weak" figure does **not** belong to the flow-driven band — it is
the prior branch's *total-return* number at ℓ ≈ 1295 min (12.4 bp gross vs ~20 bp
round-trip). The flow-driven band was never priced there; priced here for the
first time it is **0.05–0.29 bp against 10.0–15.9 bp of real round-trip cost,
i.e. 35–200× short, not 2×**. Since the band's edge scales linearly in the flow
share and the share is bounded by 1, this channel has a hard ceiling of ~4×
improvement against a ~35× shortfall: **even if the premise had been true, it
could not have worked.**

---

## 1. What the prior branch actually found, quoted exactly

All numbers below are from `applications/horizon_orderflow/results/real_results.json`
and from that branch's own ROADMAP verification section, on Binance **spot**
BTCUSDT/ETHUSDT, 1,769,843 contiguous minutes (3.36 y) ending 2026-08-04.

| quantity | BTCUSDT | ETHUSDT | source |
|---|---|---|---|
| flow-driven share of return variance `var_share_flow` | **0.2229** | **0.1872** | `residual.var_share_flow` |
| median r–q coherence | 0.174 | 0.141 | `coherence_median` |
| low-frequency coherence (ω < 10⁻³) | 0.045 | 0.008 | `coherence_lowfreq` |
| **flow-driven A(ℓ) momentum→reversal flip** | **3.067 min** | **4.133 min** | `residual.A_flow_flips` |
| total-return A(ℓ) sign, ℓ = 1…1940 | negative at all 62 horizons | — | `scoping.md` §6 |

The flip of the flow-driven component was verified real rather than a
coherence-bias artifact: *"the sign is unchanged across nperseg 2¹⁷ → 2¹² (26 →
863 Welch segments) and under explicit |S_rq|² − S_rr S_qq/nseg debiasing"*
(ROADMAP, required correction 1). It is described there as *"the only
qualitatively theory-favourable result in the run"*.

**The economics, quoted verbatim** (ROADMAP, "No implementable edge, and none is
claimed"):

> The largest |ρ(ℓ)| anywhere is 0.053 at ℓ ≈ 1295 min, i.e. a **gross** 12.4 bp
> per round trip against ~20 bp round-trip spot taker fees, from an in-sample
> t ≈ −2 estimate on one 3.4-y window with no OOS split. Where the statistics are
> actually strong (ℓ = 5–31, |t| = 3–4.5) the gross edge is 0.2–0.5 bp, two orders
> below any realistic cost.

### 1.1 A correction to this gate's framing, before anything is measured

The brief for this gate attributed "0.2–0.5 bp, 40–100× below cost" to raw total
returns and "roughly 2× too weak" to the flow-driven component. **Both quoted
numbers are total-return numbers.** The prior branch never converted the
flow-driven band into basis points at all — `A_flow_flips` stores only the flip
location. The 12.4 bp / ~20 bp comparison (a factor 1.6, "roughly 2×") sits at
ℓ ≈ 1295 min ≈ 21.6 h, three decades above the 3–4 min flow-driven flip.

Reconstructing the right comparison from that branch's own committed JSON, using
its own conversion `edge_bp = 1e4 · |ρ(ℓ)| · √V(ℓ)` (which reproduces its 0.2–0.5
bp and ~12 bp statements: BTC ℓ = 5 → 0.242 bp, ℓ = 31 → 0.496 bp, ℓ = 1295 →
11.7 bp against its quoted 12.4 — a small residual difference in the variance
estimator that does not matter at this scale):

| ℓ (min) | BTC gross bp | ETH gross bp |
|---|---|---|
| 2 | 0.082 | 0.103 |
| 5 | 0.242 | 0.288 |

The flow-driven band lives entirely at ℓ ≤ 3–4 min, so on the prior branch's own
data it was necessarily a **sub-basis-point** effect against ~20 bp — short by
~40–200×, never by 2×. Everything below is measured with that corrected target in
mind, and the correction alone already makes the gate's premise ("2× stronger
would make it viable") unattainable.

---

## 2. Step 1 — candidate screen (live, keyless public endpoints)

`research/orderflow_lowcap/select_candidates.py`. Universe: all TRADING USDT-M
PERPETUAL symbols. Screens: (a) ≥ 24 monthly 1-minute archives present on
`data.binance.vision` for 2024-08 … 2026-07 and ≥ 2 y listed
(`exchangeInfo.onboardDate`); (b) 24-h quote volume ≤ 0.1× the smaller of
BTC/ETH (`ticker/24hr`); (c) round-trip cost ≤ 20 bp, where the spread is the
**mean of 8 live whole-market `ticker/bookTicker` snapshots** taken 12 s apart —
observed, not assumed. Cost = 2 × 0.05 % taker (VIP0 USDT-M perp, no BNB
discount) + one full spread = 10 bp + spread.

Five candidates were selected to span ~1.5 decades of size and ~17× of spread,
and to differ in market character (meme / DeFi mid-cap / privacy coin with almost
no BTC beta / L2 token / tick-bound thin book):

| symbol | 24 h quote vol (USD) | × smaller than ETH | spread bp | tick bp | **RT cost bp** | yrs listed |
|---|---|---|---|---|---|---|
| BTCUSDT | 9,479,113,940 | 0.7 | 0.02 | 0.02 | 10.02 | 6.9 |
| ETHUSDT | 6,855,886,560 | 1.0 | 0.05 | 0.05 | 10.05 | 6.7 |
| 1000PEPEUSDT | 106,328,826 | 64.5 | 0.35 | 0.35 | 10.35 | 3.3 |
| LINKUSDT | 67,812,330 | 101.1 | 1.21 | 1.22 | 11.21 | 6.6 |
| NEARUSDT | 66,994,101 | 102.3 | 5.85 | 5.85 | 15.85 | 5.8 |
| XMRUSDT | 20,223,495 | 339.0 | 0.28 | 0.28 | 10.28 | 6.5 |
| ARBUSDT | 15,145,379 | 452.7 | 1.23 | 1.23 | 11.23 | 3.4 |

Note `spread ≈ tick` for every symbol: all seven books are one tick wide, so the
spread screen is really a tick-size screen. The full screen (all 43 symbols
passing the size/age/cost gates, including the wide-spread tier that passed but
was not selected — ADA 5.3 bp, FET 6.8 bp, HFT 9.4 bp) is in
`research/orderflow_lowcap/results/candidates.json`. NEARUSDT was deliberately
kept as the thinnest-book representative: it is the most tick-bound name in the
set (tick = 38 % of per-minute return σ, vs 0.2 % for BTC), i.e. the strongest
available case of "price moves mechanically in discrete flow-driven jumps".

**Data.** `research/orderflow_lowcap/fetch_vision.py`, monthly archives
2024-08-01 00:00 → 2026-07-31 23:59 UTC. Every symbol: **1,051,199 return
observations, zero missing minutes**, and at most 0.04 % zero-volume minutes
(XMR; 0.012 % for the rest) — an identical sample for all seven, so no symbol
enjoys a different effective sample size or Welch segment count. Field 9 (`taker_buy_volume`) is aggressor-side base volume from the
matching engine, the same genuine trade-direction field the spot run used.

---

## 3. Step 2 — the gate: is the flow-driven variance share actually higher?

`research/orderflow_lowcap/flowshare.py`, using the prior branch's `core.py`
unmodified. Identical preprocessing to the spot run: demeaned log returns,
minute-of-day deseasonalised flow imbalance q = (2·takerBuy − volume)/volume, and

    T(ω) = S_rq/S_qq,  S_flow = |T|²S_qq = coh(ω)·S_rr(ω),
    flow share = ∫S_flow dω / ∫S_rr dω              [= `var_share_flow`]

Welch coherence is upward biased by ≈ 1/nseg per bin, so a debiased share
(`|S_rq|² − S_rr S_qq/nseg`) is reported alongside. All symbols share nperseg and
nseg, so the bias is common to all and cannot create an ordering.

| symbol | share 2¹² (512 seg) | **debiased** | ratio vs BTC/ETH | share 2¹⁷ (15 seg) | debiased | hi-band (period<10 min) | σ₁ₘ bp | tick/σ₁ₘ |
|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 0.248 | **0.246** | — | 0.299 | 0.233 | 0.240 | 6.71 | 0.002 |
| ETHUSDT | 0.233 | **0.231** | — | 0.289 | 0.224 | 0.224 | 9.86 | 0.005 |
| 1000PEPEUSDT | 0.185 | **0.183** | **0.767** | 0.238 | 0.174 | 0.182 | 16.95 | 0.020 |
| LINKUSDT | 0.171 | **0.169** | **0.709** | 0.222 | 0.158 | 0.171 | 13.25 | 0.092 |
| XMRUSDT | 0.194 | **0.192** | **0.804** | 0.242 | 0.177 | 0.200 | 12.36 | 0.023 |
| ARBUSDT | 0.170 | **0.168** | **0.704** | 0.221 | 0.157 | 0.169 | 15.55 | 0.079 |
| NEARUSDT | 0.212 | **0.210** | **0.881** | 0.263 | 0.198 | 0.212 | 15.40 | 0.380 |

BTC/ETH mean debiased share = **0.239**. **Every candidate is below it.** Across
all seven symbols, Spearman(flow share, 24-h volume) = **+0.714**: more volume,
*more* flow-driven variance. The premise is not merely unsupported, its sign is
wrong.

The perp BTC/ETH values also reproduce the spot run's order of magnitude
(0.2229 / 0.1872 there, 0.246 / 0.231 here on a different venue and window), so
the comparison baseline is not an artifact of switching venues.

### 3.1 Everything that could have rescued the gate, checked

| check | result |
|---|---|
| Welch resolution 2¹⁷ (15 seg) vs 2¹² (512 seg) | ordering identical in both, raw and debiased |
| coherence debiasing | changes levels at 2¹⁷ (0.299→0.233), not the ordering; negligible at 2¹² |
| **q = raw signed base volume** (2·takerBuy − volume) | BTC 0.397, ETH 0.410 vs candidates 0.213–0.302 — gap *wider* |
| **q = sign of the imbalance** | BTC 0.219, ETH 0.199 vs candidates 0.148–0.186 |
| decomposition-free: contemporaneous corr(r, q) | 0.485 / 0.473 vs 0.396–0.452 (raw-volume flow: 0.613 / 0.624 vs 0.444–0.535) |
| **high-frequency sub-band only** (periods < 10 min, where the momentum band lives) | 0.240 / 0.224 vs 0.169–0.212 — no escape hatch at the relevant frequencies |
| **bar aggregation 1 / 5 / 15 / 60 min** (kills errors-in-variables attenuation from thin per-bar trade counts) | candidate/major ratio stays 0.53–0.88 with no trend toward 1 (`aggregation_check.py`) |
| half-year sub-periods (4 × 6 months) | a candidate exceeds the BTC/ETH mean in **2 of 20** symbol-period cells, both by < 3 % |

The errors-in-variables check is the one that mattered most: a thin market's
per-minute imbalance is a noisier sample of the underlying flow, and classical
attenuation would depress its coherence mechanically. Aggregating to 60-minute
bars multiplies trades-per-bar by 60 and would close a mechanical gap; the gap
does not close.

### 3.2 The obvious explanation is also wrong (`beta_check.py`)

The natural story — "an alt's minute return is mostly market beta, which arrives
as a quote revision with no matching taker print on its own book, diluting its
flow share" — is refuted. Residualising each return on contemporaneous BTC
returns **lowers** every flow share:

| symbol | R² on BTC | share (raw) | share (BTC-residualised) |
|---|---|---|---|
| ETHUSDT | 0.629 | 0.231 | 0.080 |
| 1000PEPEUSDT | 0.413 | 0.183 | 0.091 |
| LINKUSDT | 0.473 | 0.169 | 0.079 |
| XMRUSDT | 0.085 | 0.192 | 0.179 |
| ARBUSDT | 0.395 | 0.168 | 0.093 |
| NEARUSDT | 0.389 | 0.210 | 0.135 |

At 1-minute scale the market factor is the *most* flow-coherent part of an alt's
return — a BTC move is transmitted by aggressive taker orders on the alt's own
book — and the idiosyncratic remainder is the least. XMR, with almost no BTC beta
(R² = 0.085), barely changes. So the low flow share of the small pairs is a
property of those markets, not a factor-structure artifact. **Why** majors are
more flow-coherent is left open here; it is not needed for the decision.

**Per the pre-stated step-2 rule, this alone is grounds to stop.** Step 3 was run
anyway because the data was already in hand and it converts a directional null
into a quantitative one.

---

## 4. Step 3 — the flow-driven momentum band, priced against real costs

`edge_bp(ℓ) = 1e4 · |A_flow(ℓ)| / √V_total(ℓ)`, the prior branch's own convention
(the √(2/π) of E[sign(X)Y] is dropped, so this is the optimistic reading).
V_**total** is the denominator: only the flow-driven part of the covariance is
predictable, but a trader still crosses the full return variance. Costs are each
pair's own measured round trip from §2.

| symbol | flow-band flip (min) | peak gross edge in band (bp) | at ℓ | RT cost bp | **edge/cost** | chunk t at ℓ=3 |
|---|---|---|---|---|---|---|
| BTCUSDT | 1.81 | 0.148 | 1 | 10.02 | 0.015 | −3.51 |
| ETHUSDT | 1.82 | 0.286 | 1 | 10.05 | 0.028 | −4.83 |
| 1000PEPEUSDT | 2.12 | 0.267 | 1 | 10.35 | 0.026 | −0.87 |
| LINKUSDT | 2.35 | 0.054 | 1 | 11.21 | 0.005 | −0.46 |
| ARBUSDT | 4.06 | 0.127 | 2 | 11.23 | 0.011 | +1.32 |
| XMRUSDT | **none** | — | — | 10.28 | — | −6.58 |
| NEARUSDT | **none** | — | — | 15.85 | — | −3.95 |

Three readings, all negative:

1. **The signature is not universal.** XMR and NEAR have *no* flow-driven
   momentum band at any horizon (A_flow < 0 everywhere) — at nperseg 2¹⁷, 2¹²,
   and debiased alike. The prior branch's only theory-favourable result is
   present in 5 of 7 markets, absent in 2.
2. **Where present, it is 35–200× too small.** Best edge/cost ratio anywhere is
   0.028 (ETH); the best candidate is 0.026 (1000PEPE). Note the candidates
   already carry 1.8–2.5× BTC's per-minute volatility (12.4–17.0 vs 6.71 bp), so the
   volatility channel the hypothesis did not name is *already included* in these
   numbers and does not save them.
3. **Statistically, the candidates' bands are noise.** Over 12 disjoint chunks,
   the t-statistic of A_flow at ℓ = 3 min is −0.87 / −0.46 / +1.32 for
   1000PEPE / LINK / ARB. Only the majors' short-horizon signs are significant,
   and there the sign at ℓ = 3 is already *negative* (past the flip at 1.8 min).

**Flip robustness** (all three parameterisations, `results/report.txt` T3b):
BTC 1.59 / 1.81 / 1.82 min; ETH 1.53 / 1.82 / 1.82; 1000PEPE 2.24 / 2.12 / 2.12;
LINK 2.96 / 2.35 / 2.33; ARB 3.72 / 4.06 / 4.08; XMR and NEAR: none at any
setting. So the BTC/ETH perp result independently **replicates** the prior spot
finding (3.07 / 4.13 min there) as a real, venue-robust, sub-5-minute
momentum→reversal flip in the flow-driven component. That replication is the one
genuinely positive thing in this run, and it is worth keeping.

### 4.1 The structural ceiling — why the premise could not have worked even if true

A_flow is linear in the coherent share of the spectrum while V_total is not,
so `edge_bp` scales essentially linearly in the flow share. The share is bounded
by 1. Starting from 0.24, the *entire* channel this gate was betting on is
capped at **≈ 4.1×**. The measured shortfall is 36× (ETH) to 67× (BTC) to 200×
(LINK). A market whose returns were 100 % driven by its own taker flow would
still be an order of magnitude short. This is not a statement about the five
pairs chosen; it is a statement about the size of the lever.

---

## 5. The one thing in this run that will look attractive and should not be mined

Total-return (not flow-decomposed) A(ℓ) at multi-day horizons:

| symbol | best gross edge bp | at ℓ (min) | RT cost bp | edge/cost |
|---|---|---|---|---|
| BTCUSDT | 19.67 | 4707 | 10.02 | 1.96 |
| ETHUSDT | 14.93 | 4707 | 10.05 | 1.49 |
| 1000PEPEUSDT | 26.17 | 4707 | 10.35 | 2.53 |
| ARBUSDT | 64.31 | 5881 | 11.23 | 5.73 |
| NEARUSDT | 84.43 | 4707 | 15.85 | 5.33 |
| LINKUSDT | 72.37 | 6573 | 11.21 | 6.45 |
| XMRUSDT | 79.83 | 7347 | 10.28 | 7.77 |

Low-caps do look 3–5× better here. It is **not** a result, for four independent
reasons: ℓ ≈ 4700–7300 min leaves only **71–111** non-overlapping window pairs in
2 years; the estimates are in-sample with no OOS split and no multiple-testing
control across 7 symbols × 90 horizons; at those horizons a single token-specific
trend or drawdown dominates the statistic; and ℓ ≈ 3–5 days is three decades above
the flow-driven band and belongs to attempt1's *feedback* layer (τ_f, τ_v, κ_f,
κ_v), whose parameters are behavioural and not measurable from order flow at all
(attempt1 §5, §8 R3). It is recorded here precisely so that nobody later
rediscovers it and mistakes it for the low-cap hypothesis succeeding. Chasing it
would be a different project with a different theory and would need the full
DSR/PBO machinery this gate deliberately skipped.

---

## 6. Verdict

**NO-GO.** Three independent grounds, any one sufficient:

1. **The load-bearing premise is false with the sign reversed.** The
   flow-driven variance share of every lower-cap candidate is *below* BTC/ETH
   (0.168–0.210 vs 0.246/0.231; ratios 0.70–0.88), and across the seven symbols
   the share rises with volume (Spearman +0.714). This survives three flow
   definitions, two Welch resolutions, debiasing, the high-frequency sub-band,
   4×-to-60× bar aggregation, and half-year sub-periods, and the obvious
   factor-structure explanation is refuted rather than assumed away.
2. **The target was misstated by ~20×, and the lever is capped.** The
   flow-driven band was never "2× too weak" — that figure is a total-return
   number at ℓ ≈ 1295 min. Priced properly it is 0.05–0.29 bp against 10.0–15.9
   bp, i.e. 36–200× short, while the maximum conceivable gain from raising the
   flow share to 1.0 is ~4×.
3. **The signature is not even universal across the candidate class.** Two of
   five candidates show no flow-driven momentum band at all, and in the three
   that do the effect is statistically indistinguishable from zero
   (|t| ≤ 1.32 over 12 chunks).

### What would have to be true for a GO (recorded for completeness)

A market with (i) a flow-driven variance share ≳ 0.6 — nowhere near anything
observed here, and only ~2.5× the majors' — *and* (ii) round-trip cost ≲ 1 bp, or
equivalently per-bar volatility ~10× the majors' at comparable cost. No
Binance-listed perpetual comes close on (i), and (i) is the direction this gate
just showed runs *toward* the majors, not away from them. The honest conclusion
is that the flow-driven momentum band is real, robust and universally
sub-basis-point at the horizons where it lives, and that no choice of crypto
venue changes that by the required order of magnitude.

### Scope of this NO-GO, stated narrowly

This closes the *"different, less efficient crypto market"* escape route from the
prior branch's NO-GO. It touches nothing in `attempt1.md` or
`attempt2_masking_lemma.md`; it does not revisit the τ_m identification failure or
the sign-structure refutation that grounded the earlier verdict; and it says
nothing about the theory's actual target regime (days-to-years, equities/indices),
which remains untested. What it adds is that the *economic* escape route is
closed too, and by a ceiling argument rather than by a parameter search.

### Deliverables worth keeping independent of the verdict

- **The flow-driven momentum band replicates out-of-venue.** Binance perpetuals,
  a different 2-year window: momentum→reversal flip at 1.81 (BTC) / 1.82 (ETH)
  min, robust to nperseg and debiasing, versus 3.07 / 4.13 min on spot. The prior
  branch's single theory-favourable finding is real.
- **First measurement of the flow-driven variance share across market size** —
  0.168 to 0.246 over 2.5 decades of 24-h volume, rising with liquidity, stable
  under aggregation to hourly bars, and *not* explained by market-factor
  dilution. That is a small, clean, reusable stylised fact and it points the
  opposite way to the folk intuition that thin markets are more mechanically
  flow-driven.
- **The corrected pricing of the prior branch's flow-driven band** (§1.1), which
  should be carried back into any future reading of `horizon_orderflow/scoping.md`.

---

## 7. Files

| file | what |
|---|---|
| `research/orderflow_lowcap/select_candidates.py` | live screen: exchangeInfo / ticker24hr / 8× bookTicker snapshots / archive HEAD checks → `results/candidates.json` |
| `research/orderflow_lowcap/fetch_vision.py` | monthly 1-minute perpetual archives incl. `taker_buy_volume` → `data/crypto_lowcap/*.npz` (gitignored) |
| `research/orderflow_lowcap/flowshare.py` | steps 2 and 3: coherence decomposition, flow share (3 flow definitions × 2 resolutions × debiased), A_flow(ℓ), edge in bp, 12-chunk signs, half-year stability → `results/flowshare.json` |
| `research/orderflow_lowcap/aggregation_check.py` | 1/5/15/60-min bar aggregation, the errors-in-variables kill → `results/aggregation_check.json` |
| `research/orderflow_lowcap/beta_check.py` | BTC-beta residualisation → `results/beta_check.json` |
| `research/orderflow_lowcap/report.py` | joins the screen to the measurements, prints tables T1–T4 → `results/report.txt` |
| `applications/horizon_orderflow/core.py` | prior branch's validated machinery, reused **unmodified** |

Reproduce: `python research/orderflow_lowcap/select_candidates.py`, then
`fetch_vision.py BTCUSDT ETHUSDT 1000PEPEUSDT LINKUSDT XMRUSDT ARBUSDT NEARUSDT`
(~60 MB, gitignored), then `flowshare.py` with the same symbol list, then
`aggregation_check.py`, `beta_check.py`, `report.py`.
