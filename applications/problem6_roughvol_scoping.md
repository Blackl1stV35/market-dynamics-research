# Application scoping — does the confirmed problem-6 material buy anything testable?

Branch `applications/problem6-roughvol-scoping`. Stage 1 (cheap go/no-go gate). 2026-08-06.
Problem 6 = pathwise uniqueness for the Volterra square-root SDE (rough Heston), the only one
of the original six that had never had a real-data applied test run against it.

Claim labels as elsewhere in this repo: **[PROVEN, P6]** (established and adversarially
CONFIRMED in `notes/problem6_volterra_pathwise/attempt1.md`), **[PROVEN, ext]** (external
literature, citation-audited in that same attempt), **[NUMERICAL]** (measured here, scripts
committed), **[HEURISTIC]**, **[READING]** (interpretation).

---

## 0. Verdict up front

**NO-GO. Do not build a pre-registered stage 2.**

An honest, falsifiable implication *does* exist — this is not a "foundational theorem, nothing
to test" outcome. It is:

> **(E)** At published rough-Heston calibrations the variance process sits **exactly at zero**
> for a large, computable fraction of calendar time — `P(V_t = 0) ≥ 0.120` at a one-day horizon
> for (H, ν, v₀, κ, θ̄) = (0.10, 0.30, 0.04, 0.30, 0.04), rising to `0.576` at H = 0.05 — and by
> Cor B′ that zero set is nowhere dense with positive Lebesgue measure. Real variance is never
> exactly zero, so realised variance over short windows should carry a near-zero mode that
> boundary-free volatility models (rough Bergomi, log-normal/Markovian SV) cannot produce.

It fails the gate for a reason that is specific, measured, and structural rather than
data-related:

| ground | finding |
|---|---|
| **the boundary is not separately identified** | the single group `x = v₀/ν²` controls *both* the atom mass (`P ≥ e^{−C₁x}`) *and* the overall dispersion of realised variance. "Is there an atom" and "is the vol-of-vol right" are the same question asked twice. |
| **residual signal after controlling for dispersion** | matching each real series' own RV dispersion (q25) and reading the left-tail shape: data/model = **1.04–1.37×** on q05/q25 across 7 real series, against a **1.44×** path-bootstrap band on the model's own statistic. Inside the noise floor. |
| **the data selects the empty corner** | the vol-of-vol implied by real crypto RV dispersion in a rough-Heston frame is **ν ≈ 0.14–0.21** (H = 0.10), where the Bourdon–Jeannin atom is **0.0001–0.015 per day** — the parameter region the data prefers is the one where the boundary is barely reached. |
| **the options branch is dead by theorem, not by data cost** | attempt1's **Theorem B** ⟹ integrated variance over *every* interval is a.s. strictly positive, so the spot atom induces no atom in any traded payoff. Option and variance-swap data cannot see the boundary at all. |
| **the model side isn't computable to better than ~2×** | the standard truncated-Euler SVE scheme is **not converged** in boundary occupation: median(V)/θ̄ = 0.742 / 0.364 / 0.274 at dt = 4 / 2 / 1 min. A sharp model prediction needs a boundary-converged scheme, which is an open numerical problem in exactly P6's regime. |

The one-line reading: **the fat-Cantor boundary is real mathematics with no separately
measurable footprint.** Every instrument that could see it (realised variance) sees it only
through the same parameter that sets ordinary vol-of-vol; the one instrument that could
disentangle it (derivatives) is provably blind to it.

---

## 1. What the confirmed material actually gives, and what it does not

The audited problem-6 residue (ROADMAP row 6) is:

- **[PROVEN, P6] Theorem A** — two solutions cannot separate before or at arrival at a zero;
  pathwise uniqueness holds up to the first zero-hitting time and separation can only *begin*
  at the boundary.
- **[PROVEN, P6] Theorem B** — the zero set `Z = {t : V_t = 0}` a.s. contains no interval
  ("memory resurrection": the fractional kernel destroys absorption).
- **[PROVEN, P6] Corollary B′** — with positive probability `Z` is closed, nowhere dense, and
  of positive Lebesgue measure: a fat-Cantor set. This answers the question
  Bourdon–Jeannin's conclusion posed as open.
- **[PROVEN, ext]** Boundary attainment: BJ arXiv 2606.07482 Thm 3 (explicit lower bound on
  `P(V_T = 0)`, constants verified verbatim in attempt1 §2.1) and FGW arXiv 2606.07290
  (two-sided bounds, exact β = 0 formula, `E[Leb Z] = ∫₀^T P(V_s = 0) ds > 0`).
- **[PROVEN, P6] §3** — the exact mechanism by which Prömel–Scheffels excludes ξ = 1/2.

Three of these are about **solution uniqueness**, which has no empirical content whatsoever:
uniqueness is a property of the equation, not of any market. §3 is about a *proof technique*.
So the only empirically loaded object in the whole set is **where the process spends its
time** — the boundary occupation. That is the honest and only candidate, and it is candidate
(a) from the scoping brief.

**What each confirmed result contributes to the applied question** (attribution matters here,
because the falsifiable *number* is external):

1. **Theorem A is what makes the question worth asking at all.** It localises P1 entirely at
   the boundary. So "is the boundary ever occupied in real data?" is exactly the question of
   whether P1 has any applied content.
2. **Cor B′ is what makes an occupation-time (hence realised-variance) instrument the right
   one.** A fixed-time atom alone is compatible with a Lebesgue-null zero set; B′ upgrades it
   to a positive-measure, nowhere-dense set, i.e. something an *integrated* observable can in
   principle register.
3. **Theorem B is what kills the derivatives branch** (§2). This is the load-bearing use of
   this repo's own theorem in the gate, and it is a genuinely new corollary.

The quantitative prediction itself (`P(V_T = 0) ≥ …`) is BJ's, not this repo's. Stated plainly
so no credit is misplaced.

---

## 2. Branch (b) — options / variance swaps: **provably dead**, not merely data-infeasible

**Corollary (new, immediate from Theorem B).** A.s., for every `0 ≤ t₁ < t₂ ≤ T`,

    IV_{t₁,t₂} = ∫_{t₁}^{t₂} V_s ds > 0 ,

so `t ↦ ∫₀^t V` is a.s. *strictly* increasing.

*Proof.* Theorem B gives `P(∃ t₁<t₂ : V ≡ 0 on [t₁,t₂]) = 0`. Off that null set, on any
interval `V` is continuous, non-negative and not identically zero, hence strictly positive on
a sub-interval. ∎

**Consequence.** Every traded variance/volatility payoff — variance swaps, VIX-type indices
(`VIX_t² = τ⁻¹ E_t[IV_{t,t+τ}]`), options on realised variance, and vanilla options via
`S_T = S_0 exp(∫√V dW − IV_T/2)` — is a functional of *integrated* variance over intervals of
positive length. By the corollary, none of them inherits the atom. `P(V_t = 0) ≥ 0.12` per day
coexists with `P(IV = 0) = 0` for every contract ever written.

The contrast with the classical case is exact and is the point: **classical CIR with `b = 0`
is absorbed at zero, so its zero set *is* a terminal interval, `IV` stops increasing, and a
variance swap does see it.** Theorem B says the fractional memory removes precisely the
feature that would have made the boundary tradeable. The rough atom is the untradeable kind.

Two residual caveats, both stated and both non-rescuing:
- As `τ → 0`, `VIX_t² → V_t`, so an idealised zero-maturity option would reveal spot variance.
  Traded 0DTE has `τ` of hours, and §5 shows even *1-hour* windows wash the structure out.
- The boundary does shift the *law* of `IV` and hence prices — but smoothly, and it is
  reabsorbed by recalibrating (ν, v₀, H). Identification, not existence, is the problem.

Because the branch dies on identification, the free-data question for options is moot and was
not pursued. No claim is made here about what options data is or is not freely available.

---

## 3. Branch (a) — realised variance: the derivation, and the structural trade-off

Write the equation in attempt1's convention,

    V_t = v₀ + ∫₀^t K(t−s)(b − κV_s) ds + ν ∫₀^t K(t−s) √V_s dW_s ,  K(t) = t^{H−1/2}/Γ(H+1/2),

with `b = κθ̄`. **[PROVEN, ext]** BJ Thm 3:

    P(V_T = 0) ≥ exp( −v₀·[4H Γ(½−H)²/(ν²Γ(1−2H)²)]·T^{−2H} − b·[8H Γ(½−H)/(ν²(1−2H)Γ(1−2H))]·T^{½−H} ).

**[NUMERICAL]** (`p6_atom_bound.py`, §A1) evaluated at standard calibrations:

| calibration | H | ν | v₀/ν² | 1 hour | 1 day | 1 month | 1 year |
|---|---|---|---|---|---|---|---|
| SPX rough Heston (ER-type) | 0.10 | 0.30 | 0.444 | 0.019 | **0.120** | 0.315 | 0.407 |
| SPX rough Heston, H = 0.05 | 0.05 | 0.30 | 0.444 | 0.473 | **0.576** | 0.656 | 0.663 |
| FGW Table 1 parameters | 0.05 | 0.30 | 0.222 | 0.686 | **0.752** | 0.777 | 0.717 |
| SPX, small ν = 0.15 | 0.10 | 0.15 | 1.778 | 0.000 | **0.000** | 0.010 | 0.027 |
| BTC-like (60% vol, ν = 1.0) | 0.10 | 1.00 | 0.360 | 0.039 | **0.160** | 0.255 | 0.150 |

These are *lower* bounds; FGW's Table 1 gives 0.72–0.95 at H = 0.05. So the prediction is
large, not marginal — worth the gate.

### 3.1 The identification collapse — the reason this cannot be a clean test

**[PROVEN, arithmetic]** Take `θ̄ = v₀` and `b = κv₀` (long-run level = spot level; the usual
stationary normalisation). Then the BJ exponent is *exactly linear* in the single group
`x = v₀/ν²`:

    P(V_T = 0) ≥ exp( −C₁(H, T, κ) · x ) .

But `x` is also, on its own, the parameter that sets how far the variance process roams: the
noise-driven local scale after a zero is **[HEURISTIC, self-consistency]**

    V(t₀+h) ≍ A·h^{2H} ,   A = ν²·B(2H, 2H+1)/Γ(H+½)²

(check: at H = ½ this returns `A = ν²/2`, the correct classical BESQ scale off zero; and the
exponent inequality `2H < H + ½ ⟺ H < ½` is exactly the condition under which noise beats
drift off the boundary — the same inequality that powers Theorem B's resurrection). So the
realised variance of a Δ-window sitting on the zero set, relative to the long-run level, is
`s(Δ) = C₂(H, Δ)/x`. Eliminating `x`:

    **s(Δ) = C₁(H,T) · C₂(H,Δ) / (−log P_atom)** — parameter-free.

**[NUMERICAL]** (`p6_atom_bound.py`, §A4), H = 0.10, T = 1 day, κ = 0.30:

| require P(V_day = 0) ≥ | implied v₀/ν² | on-zero RV at 1 s | 1 min | 1 h | 1 d |
|---|---|---|---|---|---|
| 0.01 | 0.964 | 0.059 | 0.133 | 0.302 | 0.569 |
| 0.10 | 0.482 | 0.117 | 0.266 | 0.603 | 1.14 |
| 0.50 | 0.145 | 0.389 | 0.883 | 2.00 | 3.78 |

**[READING]** The trade-off is monotone and unavoidable: a bigger atom forces *faster*
excursions off it, so the boundary's realised-variance signature weakens exactly as the atom
strengthens. Both quantities are functions of `v₀/ν²` alone, so no experiment on realised
variance can vary one while holding the other fixed. This is the structural statement; §5's
measurement is the operational one.

**Honest correction to the above.** The `A h^{2H}` scale is a *single-zero local* expansion.
The simulations in §5 show it materially understates the effect, because the fat-Cantor set
has density-1 regions where the process is pinned near zero across many zeros, not one. The
trade-off's *direction* (exact, from the shared `x`) is what carries; its *magnitudes* are
superseded by §5 and should not be quoted as predictions.

---

## 4. Data and protocol

**[NUMERICAL]** No new data acquisition — the seven Binance 1-minute series already in-repo
from the low-cap order-flow gate:

| | |
|---|---|
| symbols | BTCUSDT, ETHUSDT, XMRUSDT, NEARUSDT, LINKUSDT, ARBUSDT, 1000PEPEUSDT |
| span | 2024-08-01 00:00 → 2026-07-31 23:59 UTC, 1,051,200 minutes each, no gaps |
| resolution | 1-minute closes; returns spanning a timestamp gap are dropped |
| venue | 24/7, so calendar time = trading time — no overnight-closure artefact (the reason crypto and not FX/equities) |

**Microstructure headroom** — the reason this is a legitimate venue at ≥15-min windows:

| symbol | tick/price | median \|1-min return\| | ticks per typical move | zero-return fraction |
|---|---|---|---|---|
| BTCUSDT | 1.1e-06 | 2.79e-04 | 247 | 0.017 |
| ETHUSDT | 3.8e-06 | 4.08e-04 | 106 | 0.007 |
| NEARUSDT | 4.0e-04 | 9.08e-04 | 2 | 0.166 |
| ARBUSDT | 2.9e-05 | 8.73e-04 | 30 | 0.146 |

BTC/ETH are essentially discreteness-free at the minute scale; NEAR/ARB are not. Worth
recording: **NEAR and ARB, the two discreteness-heavy series, have the *thinnest* RV left
tails** (q01/q25 = 0.416, 0.393 vs BTC 0.189) — the opposite of what price discreteness would
manufacture. So the cross-asset ordering of the test statistic is not a discreteness artefact;
it tracks liquidity/vol-clustering instead. That cuts both ways: it clears one confound and
introduces another (§5.2).

**Statistic** (`p6_rv_lowtail.py`). Split each series into non-overlapping 20,000-minute
(~13.9-day) chunks — the same length as a simulated path, so model and data get identical
treatment. Within each chunk, realised variance `RV_k` over non-overlapping Δ-minute windows,
Δ ∈ {5, 15, 60, 240}; normalise `u_k = RV_k / median_chunk(RV)`. Report the low quantiles of
`u` and `frac(u ≤ ε)`. Δ = 60 min is the headline: long enough (n = 60 returns) that χ²
sampling noise contributes essentially nothing to the low tail (the χ² null's `q05` is 0.728),
short enough to resolve intraday structure.

**Model side** (`p6_rv_lowtail.py`). Explicit Euler for the SVE on a 1-minute grid, exact cell
integrals for the drift, L²-matched cell weights `c_m = √((1/dt)∫K²)` for the noise (avoids the
`K(0)=∞` blow-up of a naive left-point rule), truncation `V ← max(V,0)`. Simulated variance →
1-minute returns `r = √(V·dt)·Z` → the identical statistic. 16 paths × 20,000 minutes.

---

## 5. Results

### 5.1 The naive comparison looks like a decisive rejection

**[NUMERICAL]** Boundary occupation in the simulation, and Δ = 60 min statistic:

| series | frac(V = 0) | q01 | q05 | q25 | frac(u ≤ 0.1) |
|---|---|---|---|---|---|
| rHeston H = 0.10, ν = 0.30 | 0.201 | 0.007 | 0.046 | 0.375 | **0.095** |
| rHeston H = 0.05, ν = 0.30 | 0.441 | 0.000 | 0.004 | 0.188 | **0.193** |
| REAL BTCUSDT | — | 0.104 | 0.211 | 0.549 | **0.009** |
| REAL ETHUSDT | — | 0.134 | 0.252 | 0.570 | **0.004** |
| χ² sampling-noise null | — | 0.632 | 0.728 | 0.881 | 0.000 |

A 10–25× gap in `frac(u ≤ 0.1)`, in the predicted direction. Note also the simulated
`frac(V = 0) = 0.201` at H = 0.10, ν = 0.30 is comfortably consistent with BJ's lower bound of
0.120 at a daily horizon — the scheme reproduces the theorem's order of magnitude, so the
atom in the simulation is not a pure discretisation invention.

*(Model rows are the `p6_shape_scan.py` run; `p6_rv_lowtail.py` runs the same configuration
under an independent seed and gets `frac(u ≤ 0.1)` = 0.106 vs 0.095, q05 = 0.033 vs 0.046 —
a free replication check, and a first indication of how wide the model's Monte-Carlo band is.
Real-data rows are identical in both, as they must be.)*

### 5.2 The confound control dissolves it

ν sets the atom **and** the overall dispersion of RV. The boundary claim only survives if the
left tail is too heavy *at matched dispersion*. **[NUMERICAL]** (`p6_shape_scan.py`): scan ν,
plot the scale-free pair (`q25` = dispersion, `q05/q25` and `q01/q25` = left-tail curvature),
interpolate each model family to each real series' own `q25`, and compare. Boundary-free
controls: log-normal spot variance, iid and AR(1)-in-log (vol clustering without a boundary),
dispersion swept the same way.

`q05/q25` at Δ = 60 min — data / model, so 1.0× = the model reproduces the real shape:

| real series | its q25 | data | rHeston H=.10 | rHeston H=.05 | logN iid | logN AR1 |
|---|---|---|---|---|---|---|
| BTCUSDT | 0.549 | 0.384 | 0.303 (**1.3×**) | 0.339 (1.1×) | 0.468 (0.8×) | 0.429 (0.9×) |
| ETHUSDT | 0.570 | 0.442 | 0.323 (**1.4×**) | 0.375 (1.2×) | 0.489 (0.9×) | 0.451 (1.0×) |
| XMRUSDT | 0.644 | 0.508 | 0.489 (1.0×) | 0.500 (1.0×) | 0.562 (0.9×) | 0.526 (1.0×) |
| NEARUSDT | 0.667 | 0.598 | 0.517 (1.2×) | — | 0.586 (1.0×) | 0.549 (1.1×) |
| LINKUSDT | 0.621 | 0.512 | 0.436 (1.2×) | 0.460 (1.1×) | 0.539 (0.9×) | 0.502 (1.0×) |
| ARBUSDT | 0.657 | 0.568 | 0.505 (1.1×) | 0.522 (1.1×) | 0.575 (1.0×) | 0.540 (1.1×) |
| 1000PEPEUSDT | 0.618 | 0.524 | 0.430 (1.2×) | 0.456 (1.1×) | 0.537 (1.0×) | 0.500 (1.0×) |

Signal vs the model statistic's own Monte-Carlo noise (200-replicate path bootstrap, 16 paths):

| statistic | data/rHeston range, 7 series | data/boundary-free-control | model 90% bootstrap band |
|---|---|---|---|
| **q05/q25** | 1.04 – **1.37×** | 0.90 – 1.09× | **1.44×** → inside the noise band |
| q01/q25 | 1.12 – 2.66× | 0.78 – 1.13× | 1.96× → 5 of 7 series inside |

The 10× naive gap collapses to **1.04–1.37×** on the well-estimated statistic — i.e. below the
model's own sampling band, and comparable to (i) the spread across seven real assets, (ii) the
swing a boundary-free control shows from an unrelated knob (log-vol persistence alone moves
`q05/q25` by 0.468 → 0.429 at BTC's dispersion). Almost the whole naive gap was "ν = 0.30 is
too big for crypto", exactly the confound the control was built to catch.

The residual **is** consistently in the model-rejecting direction (rough Heston's left tail is
too heavy on all 7 series, most clearly on the two cleanest and most liquid, BTC and ETH). That
is worth recording honestly — but 1.3× against a 1.44× band is not a finding, and a pipeline
built on it would be building on noise.

### 5.3 The data selects the corner where there is nothing to test

**[NUMERICAL]** (`p6_summary.py`) Invert: what ν does each series' own RV dispersion imply, and
how big is the BJ atom there?

| series | q25 | implied ν (H = .10) | P(V_day = 0) ≥ | sim frac(V=0) | implied ν (H = .05) | P(V_day = 0) ≥ |
|---|---|---|---|---|---|---|
| BTCUSDT | 0.549 | 0.214 | **0.015** | 0.056 | 0.144 | 0.092 |
| ETHUSDT | 0.570 | 0.203 | **0.010** | 0.047 | 0.136 | 0.067 |
| XMRUSDT | 0.644 | 0.149 | **0.0002** | 0.007 | 0.106 | 0.012 |
| NEARUSDT | 0.667 | 0.139 | **0.0001** | 0.006 | — | — |
| LINKUSDT | 0.621 | 0.166 | **0.001** | 0.019 | 0.116 | 0.024 |
| ARBUSDT | 0.657 | 0.144 | **0.0001** | 0.006 | 0.101 | 0.008 |
| 1000PEPEUSDT | 0.618 | 0.168 | **0.001** | 0.021 | 0.116 | 0.026 |

(published SPX-style ν = 0.30 for reference: 0.120 at H = 0.10, 0.576 at H = 0.05)

**[READING]** Real crypto realised-variance dispersion is consistent with rough Heston only at
ν ≈ 0.14–0.21, where the boundary atom is 0.01%–1.5% per day — two to three orders of magnitude
below the published-calibration value. So the data does not so much *reject* the fat-Cantor
boundary as *decline to visit it*: it prefers the parameter corner where the whole structure is
statistically absent. There is no residual to test.

This is a hook worth one sentence for anyone who returns to it: option-implied vol-of-vol for
rough Heston is typically ν ≈ 0.3–0.4, and the realised-variance dispersion here implies
ν ≈ 0.2. Turning that into a claim needs an actual option calibration on the same instrument,
which is the expensive thing this gate declined to build.

### 5.4 The model side is not computable to better than a factor ~2

**[NUMERICAL]** Step-size check, same horizon (40,000 minutes), H = 0.10, ν = 0.30:

| dt | frac(V = 0) | frac(V < 0.1 θ̄) | median(V)/θ̄ |
|---|---|---|---|
| 4 min | 0.145 | 0.251 | 0.742 |
| 2 min | 0.222 | 0.362 | 0.364 |
| 1 min | 0.233 | 0.396 | 0.274 |

Not converged, and drifting monotonically toward *more* boundary occupation and a *lower*
median as dt → 0. The direction is favourable to §5.1's naive comparison (the true model would
be more extreme, not less), so §5.2's null conclusion is safe. But it means the *model* side of
any pre-registered test cannot currently be stated to better than a factor of ~2 — and
producing a boundary-converged scheme for the Volterra square-root SDE is an open numerical
problem living in exactly the regime where P1 is open (attempt1 §5.4-#6 makes the analytic
version of this point: every quantitative handle degenerates at the rate the kernel roughens).

---

## 6. Why there is no cheap rescue

- **Finer sampling (1-second klines / aggTrades, both free from `data.binance.vision`).** Would
  buy nothing here. The confound is not resolution — it is that `v₀/ν²` sets the atom and the
  dispersion together (§3.1), and that is scale-invariant. Finer data also walks into the
  discreteness/no-trade regime, which manufactures the *same* near-zero signature from the
  wrong cause (NEAR at 1 min already has 16.6% zero returns).
- **A better statistic.** The one tried is the natural one and it is already at the noise floor
  after dispersion matching. Any statistic isolating the boundary must isolate it *from*
  vol-of-vol, and §3.1 says the two are the same parameter.
- **Calibrating rough Heston properly (Deribit BTC options).** This is the honest version of the
  test and it is exactly the expensive stage-2 the gate is deciding about. It would sharpen
  §5.3's ν-mismatch into a claim. But note what it would then prove: that rough Heston's
  variance dynamics are misspecified in a way that (by §2) no derivative price can register and
  no position can monetise. Confirming a known modelling pathology with a better number.
- **More instruments.** Seven were run, spanning three orders of magnitude of liquidity. They
  disagree with each other by as much as they disagree with the model. More series sharpen a
  null; they do not move it.
- **Bearing on P1 itself.** None, in either direction. P1 asks whether the equation has a unique
  strong solution; that is unaffected by whether the equation describes any market. The
  applied result only bears on whether resolving P1 would *matter* — and §2 plus §5.3 say it
  would not, outside the mathematics.

---

## 7. Recommendation

**NO-GO for stage 2. Close this application branch.** What to keep:

1. **The Theorem B corollary (§2), which is new and belongs in `notes/`.** `P(V_t = 0) ≥ 0.12`
   per day coexists with `P(IV = 0) = 0` over *every* interval, so the boundary atom is
   annihilated by integration over any positive time and is invisible to every traded payoff —
   while classical CIR with `b = 0`, whose zero set *is* an interval, is visible to a variance
   swap. Theorem B is exactly the statement that the fractional memory removes the tradeable
   version of the pathology. This also says, sharply, that P1's contested region is unobservable
   in derivatives markets.
2. **The `v₀/ν²` identification collapse (§3.1).** The atom mass and the realised-variance
   dispersion are two readings of one parameter, with a parameter-free trade-off
   `s(Δ) = C₁C₂/(−log P)`. This is the reason no realised-variance test of the boundary can have
   power, and it is worth stating independently of this gate.
3. **The numerical warning (§5.4).** The standard truncated-Euler SVE scheme is not converged in
   boundary occupation at 1-minute steps and drifts monotonically with dt. Anyone simulating
   rough Heston near the boundary — for pricing, for a Feller-type diagnostic, or to attack P1
   numerically — is reading a scheme artefact of unknown size.
4. **The ν-inversion (§5.3)** as a flagged hook, not a result: crypto RV dispersion implies
   ν ≈ 0.14–0.21 against option-implied ν ≈ 0.3–0.4.

**Consistency with the sibling gate.** The volatility-forecasting scoping (branch
`applications/volatility-forecasting-rough-vol`, §7) closed by recommending that any future
rough-vol application be a *model-discrimination signature* rather than a forecasting edge.
This gate took that advice, found the sharpest available such signature, and found it
unidentified. Two independent rough-volatility application attempts have now closed NO-GO for
two different structural reasons — whitening under aggregation (P2), and parameter
non-identification at the boundary (P6). **[READING]** The pattern worth carrying forward is
that rough-volatility results are statements about structure below or at the edge of the
observable window, and applications keep failing at that boundary rather than at the modelling.

---

## 8. Reproducibility

    python research/problem6_roughvol/p6_atom_bound.py     # BJ atom bound, excursion scale, trade-off  (~1 s)
    python research/problem6_roughvol/p6_rv_lowtail.py     # simulation + real data, low-tail statistic (~4 min)
    python research/problem6_roughvol/p6_shape_scan.py     # nu scan, controls, dispersion-matched read (~10 min)
    python research/problem6_roughvol/p6_summary.py        # nu inversion + signal-vs-noise            (~1 s)

Outputs in `research/problem6_roughvol/results/`: `atom_bound.json`, `rv_lowtail.json`,
`shape_scan.json`, `summary.json`. Deterministic — every RNG is seeded with a constant printed
in the script; no external data fetch (uses `data/crypto_lowcap/*_1m.npz` already in-repo).
