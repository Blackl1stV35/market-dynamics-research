# Problem 8 — Gate-stage results (primary instrument: BTCUSDT perpetual, 1-minute)

*Branch `problem8-synthetic-market-transport`. Run 2026-08-06/07 against the frozen
specification in `design.md`. Code: `research/problem8_synthetic_transport/`
(`p8_windows.py`, `p8_gen.py`, `p8_pipeline.py`, `p8_dgp.py`, `p8_gate_g12.py`,
`p8_gate_v2.py`, `p8_gate_run.py`). Raw outputs: `research/problem8_synthetic_transport/results/gate_*.json`.*

**Scope.** This is the gate stage only — design §7.1's audit gates, §7.2's
synthetic-ground-truth gates, §7.3's positive control, §7.4's fidelity gate, and the
inconclusiveness triggers of §7.6 that are evaluable *before any OOS number exists*.
The frozen multi-instrument statistical protocol (§5, §6.1) was **not** run and is
not reported here. Arm Q0 was completed in a previous session
(`results/q0_ladder.json`) and is not revisited.

---

## 0. Verdict

*(filled in at the end of this document — see §8.)*

---

## 1. G1 — timestamp audit (design §7.1) — **PASS**

Run as a **poisoning test** rather than a code review. For each of 36 anchors
(24 block-aligned event anchors plus 12 deliberately unaligned training anchors), every
bar strictly after `t` was overwritten with garbage (prices scaled by a random factor in
[1,5], volumes randomised, taker-buy re-drawn), the entire feature stack was rebuilt from
scratch, and the assembled tensors were required to be **bit-identical** to the clean ones.

| check | result |
|---|---|
| `F_t` tensors (`fine`, `coarse`, `tfeat`, `sig`) changed under future poisoning | 0 / 36 |
| target path *failed* to change under the same poisoning (audit-has-teeth check) | 0 / 36 |
| `ν_t` / `x_t` / trailing block paths changed under future poisoning | 0 / 16 |
| S and D input tensors byte-identical (SHA-256 of `fine`, `coarse`, `tfeat`) | identical |
| S and D conditioning path identical at matched init | identical |

The S/D byte-identity check is design §2.2 clause 1 ("the single easiest way to fake a
positive"). It holds structurally: both arms consume the output of one function,
`p8_windows.Series.batch`.

**One declared preprocessing step not in design.md.** Every quantity with the units of a
return (fine channels 0–3, coarse channels 0–1, the target path) is divided by the causal
trailing scale `σ̂_t` = the 60-minute realised vol at bar `t`. `σ̂_t` is a function of bars
`≤ t`, so L1 is preserved, and it is the same "trailing per-minute return sd" that design
§4.2 already freezes the smoothing width against. Without it the network sees a series
whose scale moves by ~5× across the sample.

## 2. G2 — data QC (design §7.1) — **PASS**, with two deviations from the design's assumptions

`data/problem8/BTCUSDT_perp_1m.npz`, Binance Vision monthly archive, USDT-M futures.

| quantity | value |
|---|---|
| bars | 3,461,760 |
| span | 2020-01-01 00:00 → 2026-07-31 23:59 UTC |
| months | **79.04** |
| duplicate timestamps | 0 |
| gaps (Δ ≠ 60 s) | **0**; max Δ = 1.0 min |
| zero-volume bars | 369 (0.0107 %) — declared, not repaired |
| non-positive prices / high < low / close outside [low, high] | 0 / 0 / 0 |
| minute log-return sd | 9.183e-4 |
| bars with \|r\| > 10 sd / > 20 sd | 1,933 / 325 |
| max \|minute log return\| | 0.0734 |
| longest run of identical closes | 99 |

**Deviation 1 — history is 79.0 months, not the design's 82.8.** `data.binance.vision`
has no USDT-M 1-minute file before 2020-01; the perpetual's 2019-09-08 launch window
(164,523 bars) exists only via the `fapi/v1/klines` REST endpoint. G2's evidence-based
decision is **EXCLUDE**: it is a different source from the 78-month archive series, it
contains 1 missing minute, and its tape is materially thinner (median minute volume 30.06
vs 69.25 for the archive's first month, ratio 0.43). The frozen fold geometry still fits —
57,696 blocks available against 56,940 required — but the **slack is 1.04 months, not the
design's 4.8**. There is no room to lengthen the training window, and a data-availability
problem on any single month would break the six-fold geometry.

**Deviation 2 — the §6.3 economic table, re-measured on the development region.**

| quantity | design's planning figure | measured |
|---|---|---|
| σ over 60 min | 70 bp | **86.93 bp** (MAD-based 47.1 bp) |
| round-trip taker cost | 9.0 bp | 9.03 bp (2 × 4.5 bp fee + one 0.034 bp tick) |
| round-trip maker cost | 3.6 bp | 3.6 bp (fees only) |
| ρ needed to break even, taker | 0.129 | **0.1039** |
| ρ needed to break even, maker | 0.051 | **0.0414** |
| ratio to the detectable ρ = 0.0217 | 5.9× / 2.4× | **4.79× / 1.91×** |

The economics are therefore *slightly better* than the design assumed, because realised
volatility is 24 % higher than the planning figure. The Corwin–Schultz spread estimator was
computed as a diagnostic and is **not usable at this frequency** — 33 % of its 60-minute
estimates and 41 % of its 1-minute estimates are negative — so the headline costs use the
published fee schedule plus one tick, which on a $30 k price is 0.034 bp and not the
binding term.

## 3. §7.3 positive control (real data, development region) — **PASS**

Design §7.3: arm E (HAR-RV) must beat arm U (unconditional) on the MAG family by a large,
unambiguous margin in the pipeline's own OOS scoring, or "the pipeline is broken and no DIR
result may be reported".

| statistic | value |
|---|---|
| MAG: OOS R² of HAR-RV against the unconditional floor | **0.342** |
| MAG: Diebold–Mariano t on the squared-error differential | **+17.03** |
| DIR: OOS R² of AR(1) against the unconditional floor | −0.0027 |

n = 13,045 fitting blocks / 4,349 scoring blocks, development region only. The MAG leg
recovers known volatility persistence decisively; the DIR leg confirms there is no linear
return predictability to be had, which is the expected null.

## 4. V2 — estimator resolution (the stop condition, design §7.2/§7.6(i))

This gate found three errors — one in the design, one in the inherited code, one in the
gate's own first draft — before it produced a verdict.

### 4.1 Correction A: the analytic AW target in the inherited gate was the wrong formula

The native nested solver accumulates squared differences of **positions**,
`Σ_t (X_t − Y_t)²`. The inherited `p8_gate_v2.py` compared it against `T(s₁−s₂)²`, which is
the bicausal optimum for a cost summed over **increments**. The correct target, derived in
full in the gate's docstring, is

    AW₂²(BM(s₁), BM(s₂)) = (s₁ − s₂)² · T(T+1)/2 ,

which at `T = 60, s₁ = 1, s₂ = 1.4` is **292.8**, not 9.6. (The CUDA kernel's own header
comment already quoted 292.8, so the discrepancy was in the gate, not in the kernel.)

### 4.2 Correction B: the conditioning-grid size was never fixed, and the inherited default is wrong

Design §3.4 specifies "adaptive conditioning bins" without a count; the inherited code used
8. Against the analytic ground truth at the design's `(N, K, T) = (256, 128, 60)`:

| bins | smoothing σ | value when the two laws are **identical** (truth 0) | resolution of a 10 % vol mismatch | of 25 % | of 40 % | rel. bias at s₂ = 1.4 |
|---|---|---|---|---|---|---|
| 8 | 0.00 | 74.5 ± 6.7 | 1.58 sd | 6.30 | 14.96 | −0.403 |
| 8 | 0.25 | 76.8 ± 5.4 | 1.99 | 6.55 | 18.44 | −0.400 |
| 12 | 0.25 | 101.7 ± 8.9 | 1.24 | 5.40 | 14.51 | −0.212 |
| 16 | 0.00 | 113.1 ± 8.4 | 2.46 | 9.90 | 22.30 | **+0.026** |
| **16** | **0.50** | **120.8 ± 6.0** | **2.68** | **10.52** | **24.75** | **−0.080** |
| 24 | 0.50 | 158.5 ± 9.9 | 2.41 | 8.35 | 17.01 | +0.113 |
| 32 | 0.25 | 183.9 ± 24.5 | 0.82 | 3.12 | 6.14 | +0.141 |

**Frozen: bins = 16, smoothing σ = 0.5** (in trailing per-minute-sd units). At 8 bins the
solver returns 168 against the analytic 292.8 — a −43 % error that a correct target would
have caught immediately. The tradeoff is genuine and two-sided: coarse bins cannot resolve
the accumulated displacement (downward bias), fine bins leave too few paths per cell
(upward bias, and empty cells contribute a spurious zero continuation — at 128 bins the
estimator collapses to 0.6). Smoothing helps, as Larsson–Park–Wiesel predict.

The absolute level is **not** the object: `s_mag` enters the study as a regressor, so an
additive floor is absorbed by the intercept and only the swing-to-noise ratio matters. On
that criterion the estimator is adequate — it resolves a 10 % conditional-volatility
mismatch at 2.7 sd and a 25 % mismatch at 10.5 sd per event — and it tracks the analytic
value across vol ratios 0.6–2.0 with Pearson 0.983.

**A caveat that must travel with any use of `s_mag`:** the in-cell Sinkhorn has **not
converged** at 200 iterations. The returned value moves monotonically with the iteration
count (floor 66.5 at 30 iterations, 76.6 at 60, 120.8 at 200), because ε = 0.05 against
costs of order 10² is effectively unregularised OT solved by a very slow method. The
iteration count is therefore part of the estimator's *definition* and is frozen at 200;
`s_mag` is a deterministic, ground-truth-calibrated statistic, but it is not an unbiased
estimate of `AW₂^{(σ)}`.

### 4.3 Correction C: design §7.2's "convergence in N" is not the right test — and once corrected, the rate claim holds

Design §4 defines `ν_t` as *the empirical law of the K = 128 trailing realised blocks*. It
is **data**, not a sample from a population that a larger K would approximate better. Only
`μ̂_t` is approximated, by N sampled paths. So:

- measuring the error against the *population* Gaussian map — which is what the inherited
  gate did — mixes in a K-limited component that cannot vanish, and gives a fitted rate of
  γ = 0.250 (K fixed at 128) or γ = 0.298 (K scaled as N/2), both below the 0.40 threshold;
- measuring the actual Monte-Carlo error of the estimand — two independent path draws
  against the **same** ν — gives

| N | σ(s_dir) from N-sampling alone |
|---|---|
| 128 | 0.4131 |
| 256 | **0.3082** |
| 512 | 0.2232 |
| 1024 | 0.1604 |

fitted **γ = 0.456**, consistent with the `n^{−1/2}` claim that design §8.4 could verify
only at abstract level. The Gaussian entropic-map formula the gate uses as ground truth was
itself verified numerically (empirical entropic plan cross-covariance matches
`c = (√(4αβ+ε²) − ε)/2` to within 0.7 % at ε = 0.05, n = 4000).

**So the estimator converges at the claimed rate. The question V2 actually has to answer is
whether it has converged *enough at N = 256*, and that is §4.4.**

### 4.4 V2c — the attenuation criterion

Measurement error on a regressor attenuates its correlation with the outcome by exactly
`λ_att = σ_s / √(σ_s² + σ_noise²)`. Design §7.2 requires `0.025 · λ_att ≥ 0.0217`, i.e.
`λ_att ≥ 0.868`, i.e. **σ_s ≥ 1.751 · σ_noise**. At N = 256, σ_noise = 0.308, so the
population functional must have a dispersion of at least **0.539** in standardised readout
units for a floor-sized effect to survive the estimator.

On the Gaussian toy, σ_s = 0.253 and λ_att = 0.634 → attenuated floor 0.0158 < 0.0217, a
fail — but the toy's σ_s is an artefact of the toy's arbitrary mean/variance mismatch and is
not evidence about the real conditional laws. The decisive measurement is on the trained
generator over the development region (§5).

*(§5–§8 follow.)*
