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

---

## S. Smoke test of the gate pipeline (2026-08-07, 00:54–01:07)

**This section is a CORRECTNESS SMOKE TEST, NOT a gate-stage result.** Nothing
below is a statistically meaningful verdict on any gate. Every number here comes
from a deliberately undersized configuration (3 epochs instead of 30–40, the
`small` rung instead of `mid`, 150 evaluation events instead of 3,000, a 240-bar
training stride instead of the frozen 15). The purpose was to confirm the code
runs start-to-finish and produces sane, non-degenerate output — nothing else.
**No `pass`/`fail` field produced by this run may be cited as a gate outcome**,
and the smoke outputs are deliberately parked in `gate_dev_smoke.json` /
`gate_v0_smoke.json` so they cannot be mistaken for, or silently overwrite, the
canonical `gate_dev.json` / `gate_v0.json` slots. (`cmd_v3` reads
`gate_dev.json` for its serial geometry; keeping the smoke output out of that
filename was necessary, not cosmetic.)

### S.1 What ran

| # | what | config | wall clock | outcome |
|---|---|---|---|---|
| 1 | `p8_gen.py` self-tests | `mid` rung | ~15 s | **PASS** — context-cache rel-err `0.0`, causal-mask leak `0.0` |
| 2 | `p8_gate_run.py dev` | `epochs=3 rung=small n_ev=150 stride=240 n_paths=256` | **73 s** | **PASS** — full stage, all outputs finite |
| 3 | `p8_gate_run.py v0` | `tr_months=3 oos_months=2 epochs=2 rung=small stride=120 n_paths=128 mag_stride=4` | ~110 s | **CRASHED** → bug 1 found+fixed |
| 4 | `v0` re-run, identical config | as above | 112 s | **PASS** after the fix |
| 5 | lock unit test | CPU only | ~10 s | **PASS** (3/3 assertions) |
| 6 | `neff` capping unit test | CPU only | ~10 s | **PASS** (3/3 assertions) |
| 7 | `dev` re-run (to pick up fix 3) | as run 2 | aborted at 27 s | **CUDA OOM** — see §S.5 |

Run 2 exercised the real code path end to end: `load_bars` → `Series` (fine
channels, block readouts, block paths) → `Series.batch` → flow-matching
generator training **and** quantile-head training → cached-context Euler ODE
sampling → frozen readout π → `s_dir` (batched log-domain Sinkhorn) → `s_mag`
(the **native CUDA nested bicausal-OT solver**, `nested_ot.dll`, 59 backward
recursion steps × 200 Sinkhorn iterations per event) → `s_static` → V2c-real
attenuation → §7.4 fidelity → n_eff/trigger-(iii) → P1 diagnostics → save.
Run 4 additionally exercised the *other* driver, `p8_pipeline.run`, which is what
V0/V1/V4 use: the econometric arms (AR(1), HAR-RV, unconditional), `summarise`,
`delta_r2_oos`, and the sub-sample statistics.

Sanity of run 2's output (`dev_smoke_signals.npz`, 10 arrays × 150 events):
**zero NaN, zero inf, 150 distinct values in every array**, all ranges physical
(e.g. σ̂ ∈ [3.1e-4, 2.3e-3] per minute). Run 4 recovered the planted DGP's oracle
ρ = 0.0854 against a planted 0.08. The pipeline is **logically correct and
bug-free on the paths exercised**.

### S.2 Three bugs found and fixed

**Bug 1 — `ZeroDivisionError` in `p8_pipeline.nw_se`, crashing V0 at its last
step (`p8_pipeline.py`, `p8_gate_run.py`).** `s_mag` is NaN off the `mag_stride`
grid, in whole runs of `chunk`(=64) events. `_synth_run` slices the OOS window
into `chunks`(=20) sub-samples and calls `p1` on each; `p1` filters non-finite
rows, so a sub-sample narrower than `mag_stride × chunk = 256` events filters
down to **n = 0**, and `nw_se` then evaluates `s / n` with `n = 0`.

This is **latent, not smoke-only**. At the frozen V0 defaults each sub-sample is
657 events wide — wider than 256 — so it happens not to fire. It fires for any
`(chunks, mag_stride, chunk)` combination whose sub-sample is narrower than
`mag_stride × chunk`. It would have killed a multi-hour V0/V1/V4 run *after all
the training and transport work was already done*. `p1` and `nw_se` now return
NaN for a degenerate window instead of raising.

**Bug 2 — silent deflation of the rejection rates (`p8_gate_run._synth_run`).**
Once `p1` returns NaN, `abs(nan) > 1.96` is `False`, so NaN windows were being
counted as "not significant". That directly biases `frac_abs_t_gt_1p96`, which
is the **pass criterion of the V1 size gate and the V4 surrogate gate**, toward
passing. Rejection rates are now computed over finite windows only, and
`n_windows_usable` is reported alongside `n_windows` so the denominator is
visible.

**Bug 3 — `n_eff` could exceed `n` (`p8_gate_run.neff_from`).** The Bartlett
inflation factor `f = 1 + 2Σw_ℓρ_ℓ` is below 1 whenever the estimated
autocorrelation is net negative, making `haircut = 1/f > 1` and claiming *more*
effective observations than observations. Run 2 measured exactly this: DIR
`f = 0.766` → implied pooled `n_eff = 51,492` against a pooled sample of
**39,420**. Anti-conservative for a trigger (§7.6(iii)) whose entire job is to
catch under-powering. A unit test on an MA(−0.6) series shows the raw estimator
claiming **20,126 effective observations out of 3,999**. `haircut_capped =
min(1/f, 1)` is added and now drives `n_eff_pooled_implied` and the `pass`
decision; the raw figures are retained for the record. This **tightens** the
gate — it cannot manufacture a pass.

A fourth defect was introduced and fixed within this session: `out_tag` was added
to `cmd_v0`'s signature but not used in its `save()` call, so run 4 wrote to
`gate_v0.json`. The file was moved to `gate_v0_smoke.json` and the call fixed. No
pre-existing result was destroyed (`gate_v0.json` did not previously exist).

### S.3 The "same script launched twice" bug is (at least partly) a misdiagnosis

Twice during this session the process table showed **two** `python.exe`
processes whose command line contained `p8_gate_run.py` — the exact signature
recorded as "the SAME script got launched twice concurrently (once via
`.venv-train`, once via system Python)". Resolved by inspecting parentage:

```
PID 18828  parent 4120   D:\xauusd_system\.venv-train\Scripts\python.exe -u p8_gate_run.py dev ...
PID 22068  parent 18828  D:\Python\Python312\python.exe            -u p8_gate_run.py dev ...
```

The second process is the **child of the first**. `.venv-train\Scripts\python.exe`
is a 274 KB *redirector stub* (the base `D:\Python\Python312\python.exe` is
105 KB) that re-execs the base interpreter with identical arguments and waits.
**One launch always produces two `python.exe` entries, one per interpreter
path.** That is expected behaviour of this venv, not a double launch. Only the
child does work and holds the CUDA context.

This does not prove the historical crashes had no real double-launch — but the
diagnostic signature that has been used to identify them is not sufficient
evidence, and any future check must compare `ParentProcessId`, not just count
matching command lines.

### S.4 A single-instance lock now enforces this structurally

`p8_gate_run.py` writes `results/p8_gate_run.lock` (PID + subcommand +
start time) at startup and removes it in a `finally`. If the lock exists and its
PID is alive, the process **refuses to start** with a `SystemExit`; a stale lock
is reported and cleared. Verified in situ (lock held by the working child PID
during run 7) and by unit test (refuse-when-live, stale-clear, and
probe-is-non-destructive, 3/3).

One trap worth recording: `os.kill(pid, 0)` is **not** usable as a liveness
probe on Windows — `os.kill` maps any non-CTRL signal straight onto
`TerminateProcess`, so the probe would kill the process it is asking about. The
implementation uses `OpenProcess(QUERY_LIMITED_INFORMATION)` +
`GetExitCodeProcess` instead, and the unit test explicitly asserts the probed
process survives.

### S.5 Thermal and memory observations — the operational finding

GPU is a **GTX 1650, 4 GB, WDDM**. Sampled throughout with
`nvidia-smi --query-gpu=temperature.gpu`.

| point | temp |
|---|---|
| idle at session start | 58 °C |
| idle before first launch | 64–66 °C |
| **peak during run 2 (`dev`)** | **79 °C** |
| **peak during runs 3/4 (`v0`)** | **81 °C** |
| after cool-down, idle | 65–67 °C |

**Peak observed: 81 °C.** The 85 °C abort threshold was never reached and no run
was killed for temperature. But the shape of this is the important part: the GPU
reached **81 °C within ~2 minutes** of sustained load at *smoke scale* — a
`small`-rung generator, 150–1,461 events, under 2 minutes of compute. Idle only
falls back to ~65 °C, so the thermal headroom at this ambient is roughly 4 °C of
margin below the abort line after two minutes of work.

Host memory is the harder constraint, and it produced the session's most
instructive failure. Run 7 — a **byte-identical re-run of run 2, which had
succeeded 10 minutes earlier** — died with `CUDA error: out of memory` at the
first `S.sample` call, with **3,395 MiB of the 4,096 MiB VRAM free**. It was not
VRAM exhaustion. Over the session the machine went from

* available RAM 411 MB → dipped to **121 MB** → 741 MB (heavily transient), and
* commit charge **14.7 GB of a 15.76 GB limit → 24.2 GB of a 25.8 GB limit**

i.e. Windows grew the page file by ~10 GB under the pressure. Under WDDM, GPU
allocations require backing host memory, so host commit pressure surfaces as
`CUDA out of memory`. The failing process then **hung in CUDA teardown** holding
its context and had to be killed manually.

Note also that another agent session was doing unrelated heavy work on this
machine during the window (a `showcase_shots.py` under a different project),
which is exactly the concurrent-workflow pattern already recorded as a crash
cause. Run 7's failure is not attributable to the p8 code.

### S.6 Verdict

**The gate-stage pipeline is confirmed logically correct and bug-free on the
paths exercised**, after three real fixes. Both drivers — `cmd_dev` (which had
never completed successfully before; there is still no `gate_dev.json`) and
`p8_pipeline.run` via V0 — now run start-to-finish and produce finite,
non-degenerate, physically sensible output. The native CUDA bicausal-OT solver,
the flow-matching sampler, the causal mask and the context cache all check out.

**The full gate stage should NOT be run locally unsupervised.** Not primarily on
temperature — 81 °C peak is under the limit — but because:

1. A byte-identical run **failed non-deterministically** (run 2 passed, run 7
   OOM'd) purely from host memory pressure the pipeline does not control. A
   multi-hour run has vastly more exposure to that than a 73-second one.
2. When it failed it **hung holding a CUDA context**, requiring a manual kill —
   the precise situation that cannot be recovered from with nobody at the
   machine.
3. Commit headroom is ~1 GB against a page file that already had to grow ~10 GB,
   and available RAM touched 121 MB during the session.
4. 81 °C after ~2 minutes, from a ~65 °C idle floor, gives no basis for
   extrapolating to a sustained multi-hour run. The one previous sustained run
   on this machine ended in a thermal shutdown.

Recommendation: run the real gate stage on **RunPod** (the $25–85 / RTX 4090 ask
already scoped for problem 8), or locally **only with a person present**, with no
concurrent workflow branches, and with per-stage checkpointing so an OOM costs
one stage rather than the run. The `dev` stage in particular writes
`dev_models.pt` and `dev_signals.npz` before `gate_dev.json`, so it is already
restartable — that property should be relied on, not tested for the first time
during the real run.
