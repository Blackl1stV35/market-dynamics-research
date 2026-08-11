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

**Current: §N — SCOPE DECIDED, standing NO-GO on the frozen protocol unchanged.**
Four of five binding V2 flags plus fidelity criterion (b) are failing as of the
third dev-scale run (§L/§M); the two live INCONCLUSIVE triggers are **§7.6(iv)**
(fidelity criterion (b), failing for the third consecutive run, discretisation
now excluded as the cause) and **§7.6(i)** (V2c-real, further from clearing at
run 3 than at run 2). **§N (2026-08-11) resolves the two decisions §H.4 through
§M had deferred**: the A6 control-set is settled (option (a), `[z_t, a_t,
a_t·z_t]`, PRIMARY/binding; `s_shape` and the raw statistic reported alongside,
never binding), and DIR remains the pre-registered primary hypothesis — no
pivot to MAG, despite MAG's generator-level `skill_d4` result being the only
positive finding in the programme so far. Total GPU spend to date: **~30
minutes**; §N added no GPU spend. See §N.3 for the concrete, prioritised next
step.

The verdict chain, newest last, each section written against the one before it:
**§D** (first dev-scale run, FIX-FIRST) → **§E** (independent adversarial
verification, DOWNGRADED / NO-GO) → **§F** (the §E fixes, implemented) → **§G**
(adversarial review of those fixes, PARTIALLY READY, with the pre-GPU work list in
§G.8) → **§H** (§G.8 items 1–3 done: the two blockers fixed, the 0.855 arithmetic
corrected) → **§I** (second dev-scale run on the calibrated generator, FIX-FIRST)
→ **§J** (independent adversarial verification of §I: CONFIRMED, three localised
downgrades, FIX-FIRST unchanged) → **§K** (§7.4(d4) built, V2b selection rewritten,
common random numbers) → **§L** (third dev-scale run: `skill_d4` PASSES, the first
positive result in problem 8, in the MAG/generator dimension; DIR still open) →
**§M** (independent adversarial verification of §L: DOWNGRADED on the scale/shape
attribution, UPGRADED on the location channel's significance against pure noise)
→ **§N** (the A6 control-set and DIR/MAG scope decisions, resolved).

**Read §H.4 before §E.3, §E.4 or §F.6** — the corrected arithmetic withdraws
§E.3's "structural 92 % collinearity" and inverts §E.4's V2c projection, and the
question the gate stage is now testing is **not** the one §F.6 names. Sections
carrying superseded numbers are flagged in place.

**Read §J.2.1 before §I.3's heading, §I.5's scoreboard or §I.7's summary.** The
ACF result establishes that the generator is **not the zero-velocity null**; it
does *not* establish that `μ̂_t` conditions informatively on `F_t`, which is the
half of §H.4's question the hypothesis actually needs. §7.4(d4), built in §K and
measured in §L/§M, is the criterion that answers it — for the generator, not for
either transport signal.

**Read §M.2 before quoting `skill_d4`'s scale/shape attribution**, and **read §N
before treating either the A6 control set or the DIR/MAG priority as still
open** — both are now settled, dated design decisions, not standing questions.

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

---

# D. Dev-scale gate results (2026-08-09, RunPod RTX 4090) — the first real run

**This is a different, later and much larger result than §S.** §S was a
deliberately undersized correctness smoke test whose `pass` fields were declared
uncitable. This section interprets `results/gate_dev.json` (commit `6e2f0e6`),
the first successful end-to-end run of the real `dev` stage at design scale:
**40 epochs, `mid` rung (168,449 / 166,694 params), stride 15, 51,813 training
anchors, N = 256 paths, 3,000 evaluation events**, generators trained on the
BTCUSDT-perp development region. Raw log: `results/gate_dev_run.log`
(13:28:13 → 13:35:36, **7.4 minutes wall clock**, no errors).

The `dev` stage covers four of the design's checks — **V2c-real** (the decisive
half of the §7.2 stop condition), the **§7.4 fidelity gate**, the **n_eff /
§7.6(iii)** measurement, and a **dev-region P1 diagnostic**. It does not cover
V0, V1, V3, V4, or capacity selection; §D.6 lists what that leaves open.

Every `pass` flag below was re-derived by hand from the raw numbers rather than
taken from the script. Two of them do not survive that.

## D.1 V2c-real — passes as scripted, **marginally fails on the quantity that matters**

The arithmetic in the file is internally consistent and reproduces by hand.
For `s_dir`: `sigma_signal = 0.773109`, `sigma_noise(MC) = 0.072610`,
`sqrt(0.773109^2 + 0.072610^2) = 0.776511 = sd_total` OK;
`lambda_att = 0.773109/0.776511 = 0.995618` OK; `0.025 x 0.995618 = 0.0248905`
`>= 0.0217` OK. The independent cross-check also holds exactly: classical
measurement error predicts `corr(draw a, draw b) = lambda^2`, and
`0.995618^2 = 0.991256` against a reported `0.9912562`. Same for `s_mag`
(`lambda = 0.999385`, attenuated floor `0.0249846`). **The script's arithmetic is
right and the raw V2c criterion is genuinely cleared.**

**But `s_dir` is 97.0 % of one of arm D's own input coordinates.**
`corr_with_x_t_zscore = -0.98481`, so R^2 = 0.9698. The `m = 3` entropic
barycentric projection at eps = 0.05 is behaving as
`T_eps(x) ~ mean(mu_hat) + a*(x - mean(nu))` with `a < 1`, so

    s_dir_t  ~  [mean(mu_hat_t) - mean(nu_t)]  -  (1-a)*(x_t - mean(nu_t))

and the second term dominates: the first term is the S-minus ablation, whose
measured sd is **0.0415**, nineteen times smaller than `s_dir`'s 0.7765. The
signal is, to 97 % of its variance, minus the standardised trailing block return.

Design §4.1 anticipated *one* collapse (the average displacement collapsing to a
difference of means) and evaluated the map at the current state to avoid it.
That works — but the estimator falls into a **different, un-anticipated
degeneracy**: near-affine dependence on `x_t`. `s_static` (plain monotone
rearrangement, sd 0.684) being the same size is consistent with this reading.

The file already reports the right diagnostic for it, and the script does not
gate on it:

| quantity | raw `s_dir` | orthogonal to `x_t` z-score |
|---|---|---|
| sigma_signal | 0.773109 | **0.124371** (2.6 % of variance) |
| lambda_att at N = 256 | 0.995618 | **0.863595** |
| attenuated `rho_floor` | 0.0248905 | **0.0215899** |
| vs the design's 0.0217 | pass (+14.7 %) | **FAIL (-0.5 %)** |

§4.4 of this document derived the criterion as `lambda_att >= 0.868`. The
transport-specific component of `s_dir` has `lambda_att = 0.8636`. **By the
gate's own frozen threshold that is a fail, by half a percent.** `s_mag` is
unaffected (`corr_with_x_t = -0.0024`, orthogonal lambda = 0.999385).

Whether this matters depends on which signal the P1 regression is actually run
on. Design §5.1 P1 regresses D's error on `s_t` *alone*; D is a trained network,
not a linear projection, so its error is not guaranteed orthogonal to `x_t`, and
a P1 rejection on the raw `s_dir` could be nothing but D under-fitting one of its
own inputs. §7.6's REJECT rule guards this with clause 3 (`dR2_OOS(S vs D) > 0`),
but the guard is downstream. **Recommended dated amendment before freezing: add
`x_t`'s z-score as a control regressor in P1, and require the V2c criterion on
the orthogonalised signal.**

**The fix for the marginal fail is cheap and is a sampling parameter, not a
design change.** `sigma_noise ~ N^-0.5`, so with `sigma_signal_orth = 0.124371`
fixed:

| N | sigma_noise | lambda_att (orth) | attenuated floor |
|---|---|---|---|
| 256 (as run) | 0.07261 | 0.8636 | 0.02159 FAIL |
| 267 | 0.07111 | 0.8680 | 0.02170 (break-even) |
| **512** | 0.05134 | **0.9243** | **0.02311** OK |
| 1024 | 0.03631 | 0.9599 | 0.02400 OK |

Signal generation for all 3,000 events x 2 draws x 256 paths took **1.1 minutes**
on the 4090. Doubling N to 512 is a ~1-minute cost at dev scale and roughly
+0.8 GPU-h on the full single-instrument protocol (§6.1 budgets ~12 GPU-h of
sampling on a GTX 1650, i.e. ~0.8 h on a 4090). **Take N = 512 and stop
arguing about a 0.5 % margin.**

## D.2 §7.4 fidelity — the alarming ACF gap is an estimator artefact, but the gate is under-implemented

The headline reads badly: the simulated ACF of |r| starts at 0.134 and is
negative from lag 3, while the real data starts at 0.4415 and is still 0.329 at
lag 10. **That comparison is invalid, and re-measuring it correctly reverses the
conclusion.** The two numbers come from two different estimators:

- `acf_absret_sim` — ACF within each **60-step** simulated path, demeaned
  *inside* that 60-sample window, averaged over paths;
- `acf_absret_real` — ACF of `|diff(log close)|` over the **entire** 1,051,200-bar
  dev-region series, no windowing, no per-window demeaning.

A demeaned 60-sample ACF carries an `E[rho_k] ~ -1/60` bias at every lag, and
per-window demeaning removes exactly the slow volatility-*level* variation that
produces most of the full-series 0.44. Recomputing the real series **the
simulator's own way** (`p8_fidelity_acf_check.py`, added with this section,
re-runnable, read-only):

| lag | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| real, full-series estimator (as reported) | .4415 | .4033 | .3797 | .3621 | .3597 | .3458 | .3417 | .3312 | .3302 | .3291 |
| **real, windowed estimator** | **.0788** | .0327 | .0174 | .0093 | .0117 | -.0032 | -.0082 | -.0068 | -.0077 | -.0021 |
| iid \|N(0,1)\|, windowed (zero clustering) | -.0169 | -.0167 | -.0169 | -.0173 | -.0187 | -.0161 | -.0183 | -.0156 | -.0182 | -.0181 |
| **sim** excess over the iid floor | **.1511** | .0321 | .0112 | .0081 | .0034 | -.0027 | -.0037 | -.0045 | -.0008 | -.0045 |
| **real** excess over the iid floor | **.0957** | .0494 | .0343 | .0266 | .0304 | .0129 | .0101 | .0088 | .0105 | .0160 |

Three consequences.

1. **The generator is not missing 70 % of volatility clustering.** Measured
   like-for-like, the real within-hour lag-1 excess is 0.096 and the simulator's
   is 0.151 — the simulator has **1.58x too much** lag-1 clustering, not too
   little.
2. **"Goes negative by lag 3" is the -1/60 demeaning bias, not anti-persistence.**
   Real BTCUSDT measured with the same estimator also goes negative — at lag 6.
   `acf_sim_positive_all10` is therefore a **non-diagnostic statistic**: real data
   fails it too, so a perfect generator would also report `false`. It was
   correctly excluded from the `pass`, but by accident rather than by argument.
3. **There is a real but much milder discrepancy, in shape not size.** Real
   within-hour clustering decays slowly and retains ~0.010-0.016 of excess out to
   lag 10; the simulator's is concentrated at lag 1 and is gone by lag 3. The
   generator has roughly the right amount of within-hour vol dependence but the
   wrong memory profile — too peaked, no tail. Since `s_mag` is precisely a
   path-law functional targeting realised volatility, this is the fidelity
   dimension most relevant to the MAG family, and it should be reported as a
   known limitation of any MAG result rather than treated as fatal.

The other two §7.4 criteria pass on their merits: kurtosis ratio 1.2615 in
[0.5, 2] and the simulated kurtosis 16.08 sits inside the realised bootstrap CI
[7.73, 17.71]; the memorisation check has simulated paths **further** from
training paths than held-out paths are (medians 6.483 vs 4.215, ratio 1.538), so
there is no membership leakage. (Minor, worth recording: the "holdout" leg uses
each event's trailing 128 `nu_t` blocks, which for the first ~128 of 1,536
sampled events overlap the training block set — ~4 % of query points — biasing
the ratio *upward*, i.e. in the pass direction. It does not change the verdict at
this margin.)

**Verdict: §7.6(iv) does NOT fire — `mu_hat_t` is recognisably a market
simulation.** But **the gate as coded does not implement design §7.4(b)**: the
design requires the simulated |r| ACF at lags 1-10 to lie *inside the realised
bootstrap CI*, and the script computes no CI for the ACF, compares against an
incommensurable estimator, and omits the criterion from `pass` entirely
(`pass = pass_kurt and pass_memorisation`). That must be fixed before the gate
stage can be declared complete — not because it would have changed this verdict,
but because a gate that cannot fail is not a gate.

## D.3 n_eff — comfortably passes, and does not license changing the frozen power table

| family | Bartlett inflation (10 lags) | haircut used | implied pooled n_eff | §7.6(iii) needs |
|---|---|---|---|---|
| DIR | 1.4811 | 0.6752 | **26,616** | 12,390 |
| MAG | 0.9201 | **1.0** (capped, §S.2 bug 3) | **39,420** | 12,390 |

The DIR inflation reproduces by hand from the reported ACF
(`1 + 2*sum((1-k/11)*rho_k) = 1.48105` OK). The measured DIR haircut **0.675 is
milder than the design's 0.6 planning assumption** — §6.3's `n_eff = 23,652` was
conservative. Trigger (iii) would need a haircut below `12,390/39,420 = 0.314` to
fire; the measurement clears that by 2.15x, so the trigger is robust to
substantial extrapolation error.

**Does it change the pre-registered power estimate? Arithmetically yes, and it
should not be allowed to.** At `n_eff = 26,616` the detectable rho falls from
0.0217 to `(2.4977 + 0.8416)/sqrt(26,616) = 0.0205`. That would retroactively
convert D.1's orthogonalised 0.02159 from a fail into a pass — which is exactly
the post-hoc threshold-shopping the freeze discipline exists to prevent.
**`rho_floor` stays at 0.025 and the detectability threshold stays at 0.0217.**
The measured haircut is reported as confirmation that the planning figure was
conservative, and nothing more.

Three caveats travel with these numbers:

- `n_eff_pooled_implied` is an **extrapolation**, not a measurement: a haircut
  measured on one contiguous 3,000-block (~125-day) dev window, scaled to a
  6-fold, 54-month pooled sample. Between-fold and regime-level dependence is
  longer-range than a lag-10 Bartlett window can see.
- The **MAG figure is an upper bound, not an estimate.** `s_mag`'s own ACF has
  *not decayed* by lag 10 (0.633 -> 0.343), so a 10-lag truncation is too short
  for that family; the moment series happened to show none of it, and
  `acf_e_mag` was not reported so the claim cannot be checked. Treating MAG as
  having *zero* serial haircut is not credible on a signal that persistent.
- The DIR haircut was measured on the moment built from the **raw** `s_dir`. If
  P1 is amended per D.1 to use the orthogonalised signal, it should be
  re-measured on that moment.

## D.4 The dev P1 diagnostic — what it can and cannot say

| family | beta | se | t | rho | n |
|---|---|---|---|---|---|
| DIR: S vs D | -8.299e-4 | 4.081e-4 | **-2.034** | **-0.0779** | 3,000 |
| MAG: S vs D | 7.080e-6 | 4.737e-6 | 1.495 | 0.0289 | 3,000 |

**This is not, and cannot be, evidence about the hypothesis.** Five independent
reasons, in descending order of force:

1. **It is not an OOS statistic and the design forbids treating it as one.**
   §4.4: the development region is "used for *everything* iterative ... **No OOS
   statistic is ever computed on it**." The evaluation window is the last 3,000
   blocks of the dev region. It is *temporally* held out — training anchors stop
   at the cut, so this is not in-sample in the "trained on these bars" sense —
   but every hyper-parameter that produced it (rung, epochs, eps, bins, sigma,
   the sigma-hat normalisation, the m = 3 readout, three rounds of debugging) was
   chosen on the dev region. It is a **selection-contaminated held-out tail**,
   which is exactly the thing the walk-forward geometry exists to replace.
2. **It is nominally significant only under a serial correction the same file
   contradicts.** `p1` uses Newey-West at **lag 2**; the `neff` block measures the
   same moment's dependence at **lag 10** and finds a larger inflation (1.4811 vs
   the lag-2 implied 1.3607). Rescaling,
   `t = -2.034 * sqrt(1.3607/1.4811) = -1.95`. **|t| = 1.95 < 1.96.** The nominal
   5 % significance does not survive the file's own serial-dependence estimate.
3. **The design's primary null is the surrogate, not the asymptotic one** (§5.2).
   No N1 replication was run here, so there is no p-value of the kind §7.6
   requires.
4. **It is one contiguous ~4-month window**, i.e. one regime draw. §7.6.2's
   "consistent sign in >= 4 of 6 folds" and §7.6(v)'s sign-instability trigger are
   untestable on it by construction.
5. **Per D.1, 97 % of the regressor is `x_t`'s z-score.** With
   `corr(s_dir, x_t z) = -0.985`, `rho(s_dir, e) = -0.0779` is very close to a
   restatement that D's 60-minute return error correlates **+0.077** with the last
   completed block's standardised return — short-horizon momentum the baseline
   under-fits. That is a statement about arm D, not about transport. The
   transport-specific residual (2.6 % of variance) has **not** been tested
   separately, and it cannot be from the committed artefacts: `dev_signals.npz`
   was written on the pod and not committed. **Retrieve or regenerate it.**

**On the negative sign: it is not yet meaningful, and it is not contrary to the
hypothesis.** H1 (§2.2) is two-sided — `beta != 0` with `|rho| >= rho_floor` — and
pre-registers no direction; §7.6.2 requires only that the sign be *consistent
across folds*, which is unmeasurable here. A negative beta would become
interesting in exactly one way: if it **persisted OOS with the same sign across
>= 4 of 6 folds**, that is a REJECT of H0 regardless of direction (the design
never claimed the simulator leads *upward*). What would be a problem is a **sign
flip between dev and OOS, or across folds with a significant pooled statistic** —
that is §7.6(v), a declared INCONCLUSIVE, not a discovery.

Two further notes. §7.5's "too good to be true" trigger (|rho| > 0.15) is **not**
fired at 0.078. And 0.078 does sit above the *measured* maker break-even of
0.0414 (§2, Deviation 2) — which is precisely why the §7.5 suspicion discipline
and the D.1 orthogonalisation matter: the cheapest explanation of an
economically interesting dev-region rho is that the regressor is a raw input.

MAG at t = 1.49 is not significant. That is unremarkable on its own — but note
that MAG is the family where the effect is strongest and easiest, and §3 already
showed HAR-RV beating the unconditional floor at R^2 = 0.342 / DM t = +17. The
transport functional adding nothing detectable over D **in the easy family** is a
mildly bearish prior for DIR, and it is measured on a mis-configured `s_mag`
(D.5).

## D.5 Configuration defect — the run used the bin count V2 explicitly rejected

`gate_dev_run.log` line 1: `dev bins=8`. §4.2 of this document froze
**bins = 16, sigma_smooth = 0.5**, and `results/gate_v2.json` carries
`bins_selected: 16`, `sigma_selected: 0.5`. `p8_gate_run._frozen()` reads that
file inside a bare `except Exception:` and silently falls back to
`TR.N_BINS = 8`, `TR.SIGMA_SMOOTH = 0.25` — the pod's working copy evidently did
not have `results/gate_v2.json` in place (`OUT.mkdir(exist_ok=True)` recreates
the directory without complaint).

bins = 8 is not a neutral default. §4.2's own table: at (8, 0.25) the solver
returns 168 against an analytic 292.8 (**-43 %**, rel. bias -0.403) and resolves a
10 % conditional-vol mismatch at **1.99 sd** versus 2.68 at the frozen setting.
So every `s_mag`-derived number in `gate_dev.json` — `v2c_real_s_mag`, the MAG
`n_eff`, and the MAG P1 diagnostic — is computed with a **rejected estimator**.
The `s_mag` conclusions are all comfortable-margin passes and probably survive,
but "probably" is not a gate outcome.

**This is the most important operational finding of the run**, because the same
silent fallback would apply to a multi-instrument, multi-fold frozen protocol
costing 60-120 GPU-h. `_frozen()` must **raise** when `gate_v2.json` is missing,
and the resolved `(bins, sigma, eps, N, seed)` must be written into every output
JSON so a result cannot be separated from its configuration.

## D.6 What the gate stage still does not have

| item | design ref | status |
|---|---|---|
| G1 timestamp audit | §7.1 | **PASS** (§1) |
| G2 data QC | §7.1 | **PASS**, 2 declared deviations (§2) |
| §7.3 positive control | §7.3 | **PASS** (§3) |
| V2 synthetic / rate | §7.2 | **PASS** after 3 corrections (§4) |
| V2c-real | §7.2, §7.6(i) | **pass raw, marginal FAIL orthogonalised** (D.1) |
| §7.4 fidelity | §7.4, §7.6(iv) | does not fire, but criterion (b) **not implemented** (D.2) |
| n_eff / trigger (iii) | §7.6(iii) | **PASS**, 3 caveats (D.3) |
| **V0 recovery** | §7.2 | **NOT RUN** at scale (smoke only, `gate_v0_smoke.json`) |
| **V1 size / sharp control** | §7.2 | **NOT RUN** |
| **V3 interval coverage** | §7.2 | **INVALID** — `gate_v3.json` was produced before `gate_dev.json` existed and used the *fallback* geometry (phi_s = 0.3, phi_e = 0.0, inflation 1.3) against the measured (0.0566, 0.0886, 1.4811). Must be re-run; it is CPU-only and cheap. |
| **V4 surrogate size** | §7.2 | **NOT RUN** |
| **capacity ladder** | §3.3 | **NOT RUN** — no `gate_ladder.json`. `mid` was *asserted*, and §3.3 says the rung "is validation-selected rather than asserted" and that `small` is "a live candidate and not a formality". |

§7.6's decision rule requires "G1, G2, **V0-V4** passed, and the §7.3 positive
control passed" before any verdict. **Four of those five synthetic gates are
still outstanding.**

## D.7 Verdict — **FIX-FIRST**, then go; the fixes are ~1 GPU-hour

The pipeline is sound. It ran the real configuration end to end in 7.4 minutes on
a 4090 with no errors, and every number in the output is internally consistent,
physically sensible, and reproduces by hand. The Linux port of the native solver
works. The §6.2 standing check is comfortably satisfied — 3.1 minutes per
training run against an "examine the implementation if it exceeds 0.5 h" trigger.
**The RunPod route is validated and the local-hardware blocker is gone.**

It is **not** ready for the frozen multi-instrument protocol, and the reason is
not the fidelity gap the numbers first suggested — that one is a measurement
artefact (D.2). The blockers are:

1. **Re-run `dev` with the V2-frozen `(bins = 16, sigma = 0.5)`** and make
   `_frozen()` fail loudly instead of falling back. Stamp the resolved config
   into every output. *(~8 min GPU)*
2. **Raise N to 512** so the transport-specific component of `s_dir` clears the
   attenuation criterion with margin rather than missing it by 0.5 %.
   *(~1 min at dev scale, ~+0.8 GPU-h on the full protocol)*
3. **Implement §7.4(b) properly** — real |r| ACF measured with the *same*
   windowed estimator, with a bootstrap CI, included in `pass`.
   `p8_fidelity_acf_check.py` supplies the estimator. *(CPU, minutes)*
4. **Amend P1 to control for `x_t`'s z-score**, and re-measure the DIR haircut on
   that moment. Commit the amendment to `design.md` as a dated entry *before* any
   OOS number exists.
5. **Retrieve or regenerate `dev_signals.npz`** so D.1's degeneracy finding can be
   tested directly rather than inferred from summary statistics.
6. **Run the capacity ladder, V0, V1, V4, and re-run V3** on the measured
   geometry. *(the ladder is the only non-trivial one, ~18 runs)*

Against a full protocol budgeted at 60-120 GPU-h / $25-85, items 1-5 are under an
hour of compute and item 6 is a few hours. **Spending it is obviously correct
before renting the instance for the real test.**

**On whether the dev result is "inconclusive by design": for the P1 diagnostic,
yes — emphatically, and D.4 should not be softened.** A gate stage is not
supposed to answer the hypothesis, and this one did not. But the gate stage *is*
supposed to answer "is this worth the expense", and on that it has returned a
substantive, non-trivial finding rather than a clean bill of health: **the
primary signal `s_dir`, as estimated by this generator at eps = 0.05, is 97 %
collinear with one of the baseline's own inputs.** That is a real scientific
result of the gate stage — it says the transport functional is close to
degenerate at this fidelity — and it changes what the frozen protocol must
measure. Freezing §7.6 without controlling for it would produce a test whose most
likely rejection is uninterpretable.

---

# E. Adversarial verification of §D (2026-08-09, independent pass)

**Overall verdict on §D: DOWNGRADED.** §D's *arithmetic* is impeccable — every
derived number in it reproduces to nine significant figures from
`results/gate_dev.json` (§E.1), and its D.1, D.3, D.4 and D.5 findings stand.
But **D.2's conclusion is wrong in the consequential direction**: it correctly
diagnoses that the headline ACF comparison is invalid, and then draws the
opposite of the right conclusion from the corrected measurement. Implementing
design §7.4(b) as written — which D.2 itself notes the gate never does — makes
the fidelity gate **FAIL at 0 of 10 lags**. Two further, independent lines of
evidence say the same thing, and together they invert D.1's remedy: **the V2c
pass is an artefact of a degenerate generator, and it gets *worse*, not better,
as the generator improves.**

Everything below is re-derivable with
`research/problem8_synthetic_transport/p8_adversarial_verify.py` (read-only,
written independently of `p8_gate_run.py` and of `p8_fidelity_acf_check.py`).

## E.1 What survives verification unchanged

| §D claim | verdict |
|---|---|
| V2c arithmetic (`sigma_signal` 0.773109, `sigma_noise` 0.072610, `lambda` 0.995618, `0.025*lambda` 0.0248905) | **CONFIRMED** to 9 s.f. |
| orthogonalised `lambda` 0.863595, attenuated floor 0.0215899, **fails 0.0217 by 0.507 %** | **CONFIRMED**; the script gates only on the raw `lambda`, as D.1 says |
| `corr_with_x_t_zscore` = −0.98481, i.e. **96.98 %** of `s_dir`'s variance is `x_t`'s z-score | **CONFIRMED** |
| DIR Bartlett(10) inflation 1.481052, haircut 0.675196, pooled `n_eff` 26,616, trigger (iii) clears by 2.15× | **CONFIRMED** |
| detectable `rho` 0.0217 at `n_eff` 23,652 and 0.0205 at 26,616; **refusing to move the threshold** | **CONFIRMED — and correct discipline** |
| P1 `t` = −2.0337 rescaled to the file's own lag-10 dependence = **−1.9493 < 1.96** | **CONFIRMED** (lag-2 Bartlett 1.360674, lag-10 1.481052) |
| the run used `bins = 8, sigma = 0.25`, the pair V2 rejected (rel. bias −0.400 at `s2 = 1.4`, 10 % resolution 1.99 sd vs 2.68) | **CONFIRMED** from `gate_v2.json`'s own sweep; `_frozen()`'s bare `except Exception:` fallback to `TR.N_BINS = 8 / TR.SIGMA_SMOOTH = 0.25` is real |
| V0, V1, V4, the capacity ladder unrun; `gate_v3.json` on fallback geometry (`phi_s` 0.3, inflation 1.3) | **CONFIRMED** |
| `dev_signals.npz` written on the pod, not committed | **CONFIRMED** (`cmd_dev` writes it immediately before `gate_dev.json`) |

Three corrections to §D that do not change its conclusions:

- **`corr_two_draws` is not an independent cross-check.** D.1 offers
  `0.995618^2 = 0.991256 ~ 0.9912562` as confirmation "from measurement-error
  theory". It is an algebraic identity of the estimator: `sigma_noise` is defined
  as `sd(a-b)/sqrt(2)` and `sigma_signal^2` as `0.5*(var a + var b) - sigma_noise^2`,
  which *is* `cov(a,b)`, so `lambda^2` equals `corr(a,b)` up to the
  arithmetic-vs-geometric mean of two nearly equal sds. It confirms `sd_a ~ sd_b`
  and nothing more.
- **`_frozen()`'s fallback is confirmed; "the pod did not have `gate_v2.json`" is
  an inference, not a finding.** `gate_v2.json` is tracked on this branch and
  parses cleanly with both required keys, so a clone would have had it. The
  cause was a sync/exclusion of `results/`, and it is unverifiable from the
  committed artefacts. The fix D.5 asks for (make `_frozen()` raise, stamp the
  resolved config into every output) is right either way.
- **The dev P1 falls short of the design's own operating level by more than D.4
  says.** Design §5.1 sets `alpha = 0.0125` (Holm), which needs `|t| >= 2.4977`.
  Neither 2.03 nor 1.95 is close. D.4's five reasons are sound; this is a sixth
  and it is arithmetic rather than judgement.

## E.2 §7.4(b) implemented — the fidelity gate FAILS

D.2 is right that `acf_absret_sim` and `acf_absret_real` are different
estimators and that the real series re-measured the simulator's way is nowhere
near 0.44. My independent recomputation reproduces `acf_absret_real` exactly
from the archive (proving the estimator and the data region match) and gives,
over **all 17,519** dev-region blocks rather than a 1-in-7 subsample:

| lag | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| real, windowed | .0712 | .0354 | .0160 | .0101 | .0117 | −.0022 | −.0048 | −.0094 | −.0103 | −.0045 |
| iid floor | −.0174 | −.0166 | −.0174 | −.0172 | −.0176 | −.0161 | −.0181 | −.0162 | −.0180 | −.0171 |
| sim excess | **.1516** | .0320 | .0118 | .0081 | .0023 | −.0027 | −.0039 | −.0039 | −.0011 | −.0055 |
| real excess | **.0886** | .0520 | .0335 | .0273 | .0293 | .0138 | .0133 | .0069 | .0077 | .0126 |

(D.2's numbers, from a 1-in-7 subsample, are the same shape; lag-1 excess ratio
1.71 here versus its 1.58.) So D.2's two corrections hold: the generator has
**more** lag-1 clustering than the market, and `acf_sim_positive_all10` is
non-diagnostic because real data fails it too.

**But then design §7.4(b) — "ACF of `|r|` at lags 1–10 inside the realised
bootstrap CI" — was never actually run, and running it fails:**

```
realised bootstrap CI (n_windows = 17,519, B = 400)
  lo  .0689 .0331 .0140 .0080 .0097 -.0043 -.0067 -.0111 -.0121 -.0064
  hi  .0735 .0374 .0179 .0120 .0138 -.0005 -.0030 -.0076 -.0083 -.0027
  sim .1342 .0153 -.0057 -.0092 -.0153 -.0188 -.0220 -.0201 -.0191 -.0225
  inside: 0 of 10 lags  ->  criterion (b) FAIL
```

The obvious objection — a bootstrap CI on 17,519 windows is razor-thin, so
nothing could pass — does not rescue it. Scored at the **simulator's own**
effective window count (~4,054), the deviations are still
`+25.9, −9.0, −10.2, −9.2, −12.8, −8.0, −8.3, −5.2, −4.2, −8.6` standard errors.
Repeating the test against only the real blocks in the simulator's own temporal
window (n = 1,536) also gives 0 of 10. The generator's within-hour volatility
memory is the wrong shape by a wide, statistically overwhelming margin: too
peaked at lag 1, at the iid floor from lag 3, where the market retains
0.007–0.033 of excess out to lag 10.

**Consequence: design §7.6(iv) fires** — "the §7.4 fidelity gate fails: `mu_hat_t`
is not a market simulation, so the hypothesis was not tested" — which is a
declared INCONCLUSIVE trigger, and (as §7.6 notes with approval) one that is
evaluable *before* any OOS number exists. D.2's "§7.6(iv) does NOT fire" is
withdrawn. If the criterion is thought too strict as literally written, the
honest route is a **dated amendment** setting an explicit tolerance band on
stated grounds — not an implicit pass. For the record, even a generous ±0.02
absolute band fails at lag 1 (.1342 vs .0712).

## E.3 The 97 % collinearity is two problems, and neither is the one D.1 names

D.1 attributes the degeneracy to the entropic map "collapsing to affine
shrinkage … at eps = 0.05". That diagnosis does not survive: `p8_transport.s_dir`
standardises both laws by `nu_t`'s trailing mean/sd *before* Sinkhorn, so at
`eps = 0.05` against 3-D costs of order 6 the plan is close to unregularised —
the map is not over-smoothed. It is faithfully reporting something else.

Write the map as `T(x) ~ mean(mu_hat) + a*(x - mean(nu))`. Since
`corr(s_dir, z) = -0.985 ~ -1`, the slope is recoverable from the reported
dispersions alone (`Var(z) = 127/128` exactly, by the leave-in standardisation):

| estimator | sd | implied `a` = sd(mu_hat)/sd(nu) |
|---|---|---|
| `s_dir` (entropic, m = 3) | 0.7765 | **0.221** |
| `s_static` (exact 1-D monotone rearrangement, **no regularisation at all**) | 0.6841 | **0.313** |

The benchmark, measured on the same dev region: the median ratio of a block's
realised vol to its trailing 128-block return sd is **0.855**. So:

> **CORRECTED IN §H.3 (2026-08-10).** 0.855 is the *median* of that ratio; the
> moment a calibrated `a_t` has to match is its **rms**, 1.1365, with
> `sd(a_t) = 0.5682`. Item 1 below survives (the generator was under-dispersed,
> by ~4.8× rather than ~3.9×). **Item 2 does not survive** — see §H.3.1.

1. **The generator is ~3.9× under-dispersed.** Its conditional law over the next
   block is far narrower than any calibrated conditional law could be. Two map
   estimators — one entropic, one regularisation-free — agree. Independent
   corroboration: `s_mag` averages **1,449** against the V2 sweep's own
   identical-law floor of ~77 at the same `(bins = 8, sigma = 0.25)`, an ~18×
   excess, i.e. `mu_hat_t` and `nu_t` are grossly different path laws.
2. **Even a perfectly calibrated generator leaves `s_dir` ~92 % collinear with
   `x_t`.** At `a = 0.855`, `s_dir = (a-1)z + [mean(mu_hat) - mean(nu)]`, whose
   two terms have sd 0.144 and 0.042, giving `R^2` with `z` of 0.92. **The
   collinearity is structural to design §4.1**, because `nu_t` is a 128-block
   *pooled* law while `mu_hat_t` is a *one-block conditional* law, so the map
   must shrink and the displacement is dominated by `-(1-a)x_t` for any `a < 1`.
   §4.1 anticipated the average-displacement collapse and escaped it; it did not
   anticipate this one, and no amount of generator quality removes it.

**Note also that design §7.4 could never have caught (1): all three of its
criteria are scale-invariant.** Kurtosis is computed on `simret/simret.std()`;
the ACF is normalised by its own variance; the memorisation check uses
`P / P.std(dim=2)`. A conditional generative model's *calibration* — the one
fidelity property that most damages `s_dir` — is absent from the gate. That is a
design gap, not an implementation bug.

## E.4 The consequence that inverts D.1's remedy

> **WITHDRAWN IN §H.3.2 (2026-08-10).** The whole of this section's arithmetic
> holds `a_t` constant at the *median* 0.855. Redone with `a_t` varying as any
> calibrated conditional law must (`sd(a_t) = 0.57`), V2c on the orthogonalised
> signal clears at `N ≈ 45`, not 3,000–3,800. The section's *conclusion* about
> D.1 — that "take N = 512" was not the right response — stands; its numbers and
> its projected failure do not. Read §H.3.2 before using anything below.

D.1 concludes the marginal V2c fail "is cheap and is a sampling parameter …
Take N = 512 and stop arguing about a 0.5 % margin." That is backwards.
`sigma_noise` is the Monte-Carlo error of a barycentric mean over `N` paths, so
it scales with the *spread of `mu_hat`*: fixing the under-dispersion multiplies
it by ~3.9 while it multiplies `sigma_signal` by `(1-0.855)/(1-0.221) = 0.19`.
Projected at a calibrated `a = 0.855`:

| | `sigma_signal` | `sigma_noise` (N = 256) | `lambda` | `0.025*lambda` |
|---|---|---|---|---|
| as run (degenerate `a` = 0.221) | 0.7731 | 0.0726 | 0.9956 | 0.02489 **pass** |
| projected at calibrated `a` = 0.855 | 0.1445 | 0.2816 | **0.4565** | **0.01141 FAIL** |

`N` would have to rise to roughly **3,000–3,800** (not 512) to restore
`lambda >= 0.868`. And this is not an untested extrapolation: **gate V2's own
Gaussian toy measured `sigma_noise = 0.3082` at N = 256 — 4.24× this run's
0.0726, almost exactly the 3.88× dispersion ratio — and it failed V2c at
`lambda = 0.634`.** §4.4 dismissed that failure as "an artefact of the toy's
arbitrary mean/variance mismatch". It was not. The toy was operating near the
*calibrated* dispersion; the real run passes only because the generator is
degenerate.

**So the V2 stop condition (§7.2, §7.6(i)) has not in fact been cleared.** It was
cleared by a statistic whose apparent precision comes from the defect.

## E.5 Verdict and recommendation — **NO-GO on the frozen protocol; FIX-FIRST at a larger scope than D.7 scopes it**

The pipeline is sound and the RunPod route is validated — D.7 is right about
that, and 7.4 minutes end-to-end with no errors is a real result. Everything
D.7 lists still needs doing. But the dev run did not return "config defects plus
a 0.5 % margin"; it returned **two of the design's own INCONCLUSIVE triggers**:

- **§7.6(iv) fires** — the fidelity gate fails criterion (b) at 0/10 lags, and
  the generator is ~3.9× under-dispersed in the coordinate the primary signal is
  built on (§E.2, §E.3).
- **§7.6(i) is not cleared** — V2c passes only because of that under-dispersion;
  at a calibrated generator it fails at `lambda ~ 0.46` (§E.4).

Both are, by design, evaluable before any OOS number exists — which is exactly
the property §7.6 claims makes "no partial complete" compatible with an honest
inconclusive. **Renting the instance for a 60–120 GPU-h frozen protocol now
would buy a test of a signal that is 92–97 % a linear function of one of arm D's
own inputs, produced by a generator that fails the design's only fidelity gate
with teeth.** Add to D.7's list, in priority order:

1. **A calibration gate, which design §7.4 does not have.** PIT/coverage of
   `mu_hat_t`'s quantiles against the realised next block, and the dispersion
   ratio `sd(mu_hat)/sd(nu)` against the measured 0.855. Make it a `pass`
   criterion. This is the check that would have caught the defect on day one and
   it is CPU-cheap.
2. **Fix the generator's dispersion before anything else is measured.** Nothing
   downstream — V2c, P1, the ablation ladder, the power table — means anything
   until `a` is near 0.855. Suspects, in order: too few flow-matching epochs
   (40, and `val_S` was still improving), the 8-step Euler ODE, and the
   `sigma`-normalisation of the training target.
3. **Implement §7.4(b) with the windowed estimator and a bootstrap CI, in
   `pass`** (D.7 item 3 — but it is a blocker, not a tidy-up).
4. **Re-derive `N` from a re-measured `sigma_noise` after (2)**, rather than
   adopting 512. Budget for `N` of order 10^3, i.e. ~5–15× the design's sampling
   line item.
5. **Amend design §4.1 or the P1 regression for the structural `x_t`
   collinearity** (D.1's recommendation, strengthened: it is not optional and it
   is not generator-dependent). Either control for `x_t` in P1 and re-state the
   V2c criterion on the orthogonalised signal, or redefine the reference law so
   the displacement is not dominated by a dispersion ratio.
6. Then D.7's items 1, 5, 6 (frozen bins, recover `dev_signals.npz`, run the
   ladder / V0 / V1 / V4 / re-run V3).

Items 1–5 are hours of CPU plus a handful of GPU-minutes per generator
iteration; item 2 is the only open-ended one, and it is open-ended in the way
that matters — it is a question about whether this generator family, at this
capacity and this training budget, can produce a calibrated conditional law at
all. **That question is now the gate stage's real remaining content, and it
should be answered before any money is spent on the frozen protocol.**

---

# F. Changelog — the §E fixes, implemented (2026-08-09)

Every item below names the §D/§E finding it addresses. Code lives in
`research/problem8_synthetic_transport/`; specification changes are amendments
**A1–A5** in `design.md` §10, with inline pointers left in the affected body
sections so the frozen spec and the code do not drift apart. Commits:
`2c1b374` (code), `e441948` (design), and this section.

## F.1 `_frozen()` now raises — addresses §D.5 and §E.1

`p8_gate_run._frozen()` is gone. `frozen_cfg()` replaces it and raises
`GateConfigError` when `results/gate_v2.json` is absent, unparsable, missing a
selection key, **selects a pair its own `v2b_sweep` never evaluated**, or
records an `eps` the code would not actually use. `frozen_v3()` applies the same
discipline to the V3 geometry, and `cmd_v3`'s bare-except fallback to
`(phi_s = 0.3, inflation 1.3)` — the one that produced the INVALID `gate_v3.json`
of §D.6 — is replaced by a raise plus a `driven_by` provenance field that
`frozen_v3()` checks.

Two structural hardenings beyond what §D.5 asked for, because "make the reader
raise" alone would have left the rejected pair reachable:

- `p8_transport.N_BINS` and `SIGMA_SMOOTH` are now `None`, not `(8, 0.25)`.
  `aw2_smoothed` and `p8_pipeline.run` **raise** rather than accept a default.
  The rejected configuration is no longer expressible.
- `save()` stamps `_config` into every stage output — resolved `(bins, sigma,
  eps_dir, eps_nested, sink_iters)`, the generator's `(ref_measure, ode_method,
  ode_steps, nfe)`, `rho_floor`, `alpha`, the SHA-256 of the `gate_v2.json` it
  read, the device and the git revision — plus `_written`. §D.5's requirement
  that "a result cannot be separated from its configuration" is now mechanical.

Verified by moving `gate_v2.json` aside and confirming both paths raise.

## F.2 Generator dispersion — root cause found, and it is none of the three suspects §E.5 named

**This is the item §E.5 called "the only open-ended one". It is closed, and the
answer is not epochs, not capacity, and not the `sigma`-normalisation of the
target.** New script `p8_dispersion_diag.py`; the decisive half needs no GPU and
no training at all.

The flow-matching **reference measure** was `N(0, I_60)` — unit sd in every
direction — while the training target is the within-block cumulative log-return
path, whose measured dev-region covariance has **eigen-sds spanning 0.57 to
44.9** (per-coordinate sd 1.62 at `s = 0`, rising to 9.16 at `s = 59`). For a
Gaussian base and Gaussian target the interpolant covariance
`Sigma_tau = (1-tau)^2 I + tau^2 Sigma` commutes with `Sigma`, so the flow
diagonalises in `Sigma`'s eigenbasis and every eigendirection is an independent
scalar ODE with exact gain `sqrt(lambda)`. Discretising that gives the error a
**perfectly trained** model still makes:

| reference / coordinate | integrator | steps | NFE | attained ÷ target terminal sd |
|---|---|---|---|---|
| white, on the path (as run) | Euler | 8 | 8 | **0.2760** |
| white, on the path | Euler | 32 | 32 | 0.6121 |
| white, on the path | Euler | 128 | 128 | 0.8852 |
| white, on the path | Heun | 128 | 256 | 0.9861 |
| **Brownian, increment coord.** | Euler | 8 | 8 | 0.8483 |
| **Brownian, increment coord.** | Euler | 32 | 32 | 0.9599 |
| **Brownian, increment coord.** | **Heun** | **8** | **16** | **0.9970** |

§E.3 measured the deficit at `a = 0.221` against a calibrated `0.855`, i.e.
**0.2585**. Discretisation alone predicts **0.2760**. **The ~3.9x
under-dispersion is the ODE sampler, not the training.** The residual ~6 %
between 0.276 and 0.259 is the only part attributable to model error at all.

> **CORRECTED IN §H.3.4 (2026-08-10).** Against the right benchmark
> (`rms(a_t) = 1.1365`, or the gate's own `a_real = 1.0544`) the attained ratio
> is `0.221/1.0544 = 0.210` against the predicted 0.276 — a **24 %** gap, not
> 6 %. **The diagnosis is unaffected**: it rests on the step-count experiment
> below, not on this ratio.

Empirical confirmation, arm S trained on the development region under both
reference measures (`small` rung, 12 epochs, 15,193 anchors, 512 held-out
events, `a_real = 0.990`):

| reference | integrator | steps | NFE | dispersion ratio | 90 %-interval coverage |
|---|---|---|---|---|---|
| white | Euler | 8 | 8 | 0.457 | 0.568 |
| white | Euler | 32 | 32 | 0.578 | 0.666 |
| white | Euler | 128 | 128 | 0.619 | 0.699 |
| white | Heun | 32 | 64 | 0.628 | 0.707 |
| brownian | Euler | 8 | 8 | 0.929 | 0.857 |
| brownian | Euler | 32 | 32 | 1.031 | 0.891 |
| **brownian** | **Heun** | **8** | **16** | **1.121** | **0.914** |
| brownian | Heun | 32 | 64 | 1.084 | 0.910 |

Read the white rows as a controlled experiment on the diagnosis: **the same
trained weights**, sampled at 8/32/128 steps, move the dispersion ratio
0.457 → 0.578 → 0.619. A deficit that responds to the *step count* is
discretisation; under-training does not behave that way. The white rows also
saturate below 1 exactly as the analytic table says they must — the flow is so
stiff that even 128 Euler steps cap a perfect model at 0.885.

**The fix, and why it is not a rescaling.** The reference measure becomes a
**driftless Gaussian random walk at the trailing per-minute scale**, implemented
as a white base in the **per-minute increment coordinate** `u = diff(path)`.
`cumsum` is linear, causal and invertible, so this is exactly a Brownian
reference in path coordinates; flow matching commutes with the transform
(interpolant, velocity and conditional expectation all map through); and a
prefix of `u` determines and is determined by the same prefix of the path, so
the causal-masking / prefix-closure argument that makes the induced coupling
causal is untouched. `test_ref_roundtrip()` checks both the inverse and the
causality numerically. **No sampled quantity is multiplied by any correction
factor anywhere.** Secondary benefit: the velocity-matching MSE becomes
homoscedastic across the 60 horizon coordinates, where against a white base the
terminal coordinate carried ~50x the target variance of the first — visible in
the empirical run's validation losses (5.628 white against 1.763 brownian).

The integrator becomes **Heun (2nd order), 8 steps, 16 NFE**, selected by the
new §7.4(d3) criterion rather than by cost: Heun-8 drifts −3.3 % against Heun-32
(passes the 5 % band) while Euler-8 drifts +10.9 % against Euler-32 (fails).
`design.md` A2/A3.

**Consequence for §E.4, which is now the wrong thing to plan against.** §E.4
concluded that a calibrated generator would need `N ~ 3,000-3,800` paths to
restore `lambda >= 0.868`, i.e. 12-15x the sampling budget. That is what
*keeping* the defect would have cost. Fixing the sampler costs **2x** on the
sampling line (16 NFE against 8) and leaves `N` to be re-derived from a
re-measured `sigma_noise`, which the reworked V2c block now reports directly as
`N_for_lambda_0868`.

## F.3 §7.4(b) is in `pass` — addresses §D.2 and §E.2

`cmd_dev` now measures the real `|r|` ACF with `acf_windowed()`, **the same
within-block, per-window-demeaned estimator it applies to the simulated paths**,
over the dev-region blocks, and computes a bootstrap CI with `acf_ci()`
resampled at **the simulator's own window count** so the interval states the
resolution of the comparison rather than the precision of a 17,519-window
archive. `pass_acf` is `all(inside)` and enters `fidelity.pass`. The output now
carries `acf_absret_real_windowed`, `acf_absret_real_fullseries`,
`acf_iid_floor_windowed`, the CI bounds, both window counts and the per-lag
inside/outside vector — so the two estimators can never again be read as one.
`acf_sim_positive_all10` is removed: §D.2 was right that it is non-diagnostic
(real BTCUSDT fails it at lag 6), and it should be gone by argument rather than
survive as an unused field.

The gate can now fail, which is the point: on the deliberately undersized
configuration used to exercise the code path it reported 4 of 10 lags inside and
`pass_acf = false`.

**One open question from `p8_verify_dev_gate.py` is settled here rather than
left to the rerun.** That script showed the simulated ACF is outside every
commensurable *confidence* interval at all 10 lags but inside a per-window
*prediction* interval at all 10, and concluded that the estimator-and-interval
choice is **outcome-determining** for §7.6(iv) and must be pre-registered before
it is next computed. It is now pre-registered, in `design.md` §7.4(b), and the
choice is the **confidence interval**: the simulated statistic under test is
itself a *mean* over thousands of simulated windows, so the correct pairing is
an interval for a mean, not a prediction interval for a single draw, which is
~sqrt(n) wider. Both open choices are therefore resolved in the direction that
makes the gate harder to pass — the correct direction for a pre-registration
written by someone who has already seen the failure.

## F.4 A calibration gate exists — addresses §E.3's design-gap finding and §E.5 item 1

New `calibration` block in `cmd_dev`, design §7.4(d):

- **`pass_coverage`** — the realised next-block return inside `mu_hat_t`'s
  central 50 % and 90 % intervals, required within ±0.05 of nominal. This is the
  criterion that would have caught the defect on day one: a 3.9x under-dispersed
  law covers ~0.30 at the nominal 0.90.
- **`pass_dispersion`** — `rms(a_t)` against `sd[(Y - mean(nu))/sd(nu)]`, band
  [0.75, 1.33]. The literal dispersion check §E.5 asked for; the observed defect
  sits at 0.26.
- **`pass_ode`** — dispersion at the frozen step count against 4x it, band
  ±5 %. This gates the *cause* rather than the symptom, and it is what selects
  the integrator.
- The PIT histogram and its 10-bin chi-square are **reported, not thresholded**,
  per §7.4's "gate, never a score" rule; a U-shape is the signature to look for.

§E.3's observation that all three original §7.4 criteria are scale-invariant
(kurtosis on `simret/sd`, ACF normalised by its own variance, NN distances on
paths divided by their own sd) is now recorded in `design.md` §7.4 itself, so
the gap cannot silently reopen.

## F.5 The structural collinearity is controlled for — addresses §D.1, §E.3, §E.5 item 5

`TR.s_dir` now returns the exact per-event decomposition

    s_dir  = s_loc + s_disp + s_shape
    s_loc  = [mean(mu_hat) - a_t * mean(nu)] / sd(nu)      [= the S^- signal]
    s_disp = -(1 - a_t) * z_t                              [a restatement of x_t]
    s_shape = the remainder,        a_t = sd(mu_hat) / sd(nu)

alongside `z_t` and `a_t`. All of it is `F_t`-measurable and computed inside the
transport step, so nothing here involves a regression or a look-ahead. The
decomposition is what makes §E.3's "structural, not a generator defect" claim
operational: `a_t < 1` is forced by `nu_t` being a 128-block **pooled** law
against a one-block **conditional** `mu_hat_t`, so `s_disp` is always present,
and at a calibrated `a_t ~ 0.855` it is ~92 % of `Var(s_dir)`.

Downstream:

- `PL.p1` takes `controls=`, fits the multiple regression with a Newey-West
  sandwich on the signal's coefficient, and reports `rho` as the **partial**
  correlation given the controls (Frisch-Waugh), with `rho_raw` alongside.
- `PL.delta_r2_oos` takes `controls=` and compares `(f, z_t, s)` against
  `(f, z_t)`, with every coefficient estimated recursively on strictly prior
  events (`_recursive_pred`).
- `PL.summarise` runs the DIR family with `z_t` controlled, adds an `Sshape` arm
  to the ablation ladder, and keeps the uncontrolled statistic nested under
  `uncontrolled` so it is reported but cannot be mistaken for the read-out.
- `cmd_dev`'s V2c block gates on `lambda_att_orthogonal` (`pass`), keeps the raw
  criterion as `pass_raw`, adds `r2_on_x_t_zscore` and `N_for_lambda_0868`, and
  runs the whole V2c calculation for `s_shape` as well as for `s_dir` and
  `s_mag`.
- The DIR `n_eff` haircut is measured on the moment built from the
  **orthogonalised** signal (§D.3's third caveat), with the raw-signal figure
  retained as `DIR_raw_signal`.
- `cmd_dev` gains a top-level `pass` combining fidelity, calibration, both V2c
  criteria and both `n_eff` triggers.

The reasoning for controlling rather than redefining, and the two alternatives
rejected (standardise both laws before transport; replace `nu_t` with a
conditional reference law), are in `design.md` §10/A5.

## F.6 What a rerun of the dev-scale gate should now show

> **ITEMS 2 AND 3 WITHDRAWN, AND THE CLOSING VERDICT SUPERSEDED, IN §H.3.5 /
> §H.4 / §H.5 (2026-08-10).** Both were derived from §E.3's median benchmark and
> both point the wrong way: `sd(s_dir)` should *rise*, its `R²` on `z_t` should
> *fall*, and `N_for_lambda_0868` is projected in the low tens rather than the
> high hundreds. §H.5 is the pre-registration that replaces them. Items 1, 4, 5
> and 6 below stand as written.

Stated in advance, so the rerun is a test and not a description. On the frozen
`(bins = 16, sigma = 0.5)` at the `mid` rung:

1. **Calibration passes.** Dispersion ratio in [0.9, 1.15], `cov90` in
   [0.87, 0.93], `pass_ode` true with |drift| below ~3 %. If the dispersion
   ratio is still near 0.26, the diagnosis in F.2 is wrong and the training
   suspects §E.5 listed come back into play.
2. **`s_dir`'s raw collinearity with `z_t` FALLS, and its sd falls with it.** At
   a calibrated `a_t ~ 0.855`, `sd(s_dir)` should drop from 0.777 to **~0.15**,
   `R^2` on `z_t` from 0.970 to **~0.92**, and `s_static` should track it. A
   calibrated generator makes the signal *smaller and noisier*, not bigger —
   this is §E.4's point and it should be plainly visible.
3. **V2c on the orthogonalised signal probably FAILS at N = 256, and that is the
   correct behaviour.** §E.4 projects `lambda ~ 0.46` against the 0.868
   criterion once the dispersion is right. The reworked block reports
   `N_for_lambda_0868` directly; expect it in the high hundreds to low
   thousands. **The response is to raise `N` to what that number says and re-run,
   not to relax the criterion** — and if the required `N` breaks §6.1's budget,
   that is a genuine §7.6(i) INCONCLUSIVE and must be declared as one.
4. **§7.4(b) may still fail, and that would now be a real finding rather than an
   artefact.** The reference-measure change fixes the *dispersion* of `mu_hat`;
   it does not obviously fix the *shape* of its within-hour volatility memory,
   which §D.2/§E.2 found too peaked at lag 1 and at the iid floor from lag 3.
   The newly homoscedastic loss should help — the white base gave the terminal
   coordinate ~50x the weight of the first, which is precisely the wrong
   weighting for learning within-hour clustering — but that is a prediction, not
   a derivation. If (b) still fails at 0/10 while calibration passes, the
   generator's *memory* is the next target and §7.6(iv) fires on its merits.
5. **The dev P1 diagnostic should weaken substantially and remain uncitable.**
   §D.4's `rho = -0.0779` was measured on a regressor that was 97 % `z_t`; the
   controlled partial correlation should be far smaller. It is still a
   selection-contaminated held-out tail with no surrogate null, so §D.4's five
   reasons and §E.1's sixth stand unchanged whatever it shows.
6. **Everything else in §D.6 is still outstanding.** V0, V1, V4 and the capacity
   ladder remain unrun; V3 must be re-run after `dev` (it will now raise rather
   than silently use a fallback geometry). §7.6's decision rule cannot be frozen
   until they are.

**Verdict on the NO-GO of §E.5: still NO-GO, but the blocking question has
changed.** §E.5's open-ended item — "whether this generator family, at this
capacity and this training budget, can produce a calibrated conditional law at
all" — is answered: it can, and it always could; the sampler was throwing the
calibration away. What now blocks the frozen protocol is the arithmetic in item
3 above: whether the transport-specific component of `s_dir` is resolvable at an
affordable `N` once the generator is calibrated. That is a cheap measurement,
and it should be the next thing run.

---

# G. Adversarial review of the §F fixes (2026-08-10, before any GPU spend)

**Verdict: PARTIALLY READY.** Three of the five fixes verify clean and one of
them (the dispersion diagnosis) is the best piece of work in this problem so far.
But two of the fixes leave a **defect that costs GPU hours to discover after the
fact** (§G.5, §G.6), and one *published* number that the whole §F.6
pre-registration is built on is **arithmetically wrong** (§G.4) — wrong in a way
that would make the rerun un-interpretable against its own pre-stated
expectations. All three are minutes of work and none of them needs a GPU.

Recommended spend order is in §G.8. Short form: **run `dev` now** (it is ~15
GPU-minutes and it settles §G.4 empirically), **do not run V1/V4/the ladder**
until §G.5 is fixed, and **do not raise `N`** until §G.6 is fixed.

Everything below is re-derivable with
`research/problem8_synthetic_transport/p8_review_fixes.py` (read-only, trains
nothing, written independently of `p8_dispersion_diag.py` and `p8_gate_run.py`),
plus the direct raise-tests recorded in §G.1.

## G.1 What verifies clean

| §F claim | verdict |
|---|---|
| `frozen_cfg()` raises on: missing file, unparsable file, missing selection key, a pair its own `v2b_sweep` never evaluated, an `eps` the code would not use | **CONFIRMED** — all five exercised directly by moving/mutating `results/gate_v2.json`; all five raise `GateConfigError` |
| `TR.N_BINS`/`SIGMA_SMOOTH` are `None`; `aw2_smoothed` and `PL.run` raise rather than default | **CONFIRMED** — both raise; the rejected `(8, 0.25)` pair is genuinely no longer expressible |
| `save()` stamps the resolved config + `gate_v2.json` SHA + git rev into every output | **CONFIRMED** (with one literal shortfall, §G.7) |
| `cmd_v3`'s bare-except fallback is gone and replaced by a raise + `driven_by` provenance | **CONFIRMED** |
| the flow diagonalises in `Σ`'s eigenbasis and each eigendirection is a scalar ODE with exact gain `√λ` | **CONFIRMED** — re-derived by hand: `∫₀¹ c(τ)dτ = ½∫ d/dτ log σ_τ² dτ = log √λ`, and `gain()`/`terminal_ratio()` reproduce the identity (exact solution ⇒ ratio 1.0000 in both parameterisations) |
| the white-base flow is stiff at this target: `c(τ)` peaks at ≈ `√λ/2` over a window of width ≈ `1/√λ`, which 8 uniform steps step straight over | **CONFIRMED** — this is why 0.276, and it is a real, well-understood failure mode, not a fitted story |
| §7.4(b) is wired into `fidelity.pass`, on the same windowed estimator on both legs, with a CI resampled at the simulator's window count, and `acf_sim_positive_all10` is gone | **CONFIRMED** as coded (but see §G.6) |
| `TR.s_dir`'s `s_loc + s_disp + s_shape` decomposition is exact, per-event and `F_t`-measurable | **CONFIRMED** — algebraic identity, no regression, no look-ahead |
| `PL.p1`'s partial `rho` is Frisch–Waugh on `[1, controls]`, NW sandwich on the signal's coefficient | **CONFIRMED** |
| V2c's `sigma_signal_orthogonal_to_x_t = sqrt(Var(resid) − σ_n²/2)` with `c = ½(a+b)` | **CONFIRMED** — correct noise bookkeeping for the two-draw estimator |

## G.2 The dispersion fix is a genuine root-cause fix — and it silently changes the failure mode

**It is not a cosmetic rescaling, and the three tests that would expose one all
pass.** No sampled quantity is multiplied by a correction factor; `to_ref`/
`from_ref` are exact inverses; `cumsum` is lower-triangular so the prefix-closure
argument behind the causal coupling is untouched; and flow matching genuinely
commutes with the transform (the interpolant is linear, and `cumsum` is a
bijection, so the conditioning σ-algebras — and hence the conditional
expectations that define the marginal velocity — map through exactly). The
decisive evidence is the controlled experiment in §F.2: **the same trained
weights**, sampled at 8/32/128 steps, move the dispersion ratio 0.457 → 0.578 →
0.619. Under-training does not respond to step count. The diagnosis is right.

**What §F does not say, and should.** The amended reference measure is
`N(0, σ̂_t)` increments, i.e. a driftless random walk at the trailing scale —
which is *already almost the target's own unconditional law*. The increment
covariance's eigen-sds span **1.02 to 1.72** against the base's 1.0
(`gate_dispersion.json`), where the path covariance spanned 0.57 to 44.9. That
is precisely why the fix works, and it is also its cost: the generator is now
handed most of the marginal law for free. Under the white base a generator that
learned nothing produced an obviously broken blob; under the Brownian base a
generator that learns nothing produces a **plausible, correctly-scaled,
conditionally-uninformative market**. The failure mode moved from loud to
silent, and §7.4 as amended does not detect the silent one — §G.3.

Two smaller notes on the same fix:

- **The frozen operating point carries a known ~4 % discretisation bias.**
  `gate_dispersion.json`'s brownian rows converge to ≈ 1.06–1.08 (euler-128
  1.069, heun-32 1.084) while the frozen heun-8 sits at **1.110**. §7.4(d3)
  measures this as a −3.3 % drift against a 5 % band, so it passes — but the
  margin is 1.7 pp, on a `small`-rung 12-epoch model, and the `mid`-rung
  40-epoch rerun could land either side. That is a declared risk, not a defect;
  the response if it fails is to raise the step count, which is cheap.
- **`val_S` 5.628 (white) vs 1.763 (brownian) is not evidence of anything.**
  Those are velocity-matching MSEs in two different coordinate systems. §F.2
  cites the gap as visible confirmation of the homoscedasticity benefit; it is
  not a comparable pair. The homoscedasticity argument stands on its own (the
  terminal path coordinate carried ~32× the first's variance, 9.16²/1.62²) and
  does not need this number.

## G.3 The calibration gate is a **marginal**-calibration gate — measured, not asserted

§7.4(d) would have caught the observed defect decisively (a 3.9× narrow law
scores dispersion ratio ≈ 0.21 and cov90 ≈ 0.30). It is not security theatre
against *that*. But it has close to zero power against the failure mode §G.2
says the fix creates. Scored on the dev region, for the **zero-velocity null
model** — a generator whose velocity field is identically zero, so its output
*is* the new reference measure:

| §7.4(d) criterion | zero-velocity null | verdict |
|---|---|---|
| (d2) dispersion ratio, band [0.75, 1.33] | rms(`a_t`) 1.1365 ÷ `a_real` 1.0544 = **1.078** | **PASS** |
| (d1) cov90, 0.90 ± 0.05 | **0.8957** | **PASS** |
| (d1) cov50, 0.50 ± 0.05 | **0.5823** | FAIL |
| (d3) ODE stability, ±5 % | a zero velocity field has no step dependence, drift **0.000** | **PASS** |

And the single failure is not about conditional content at all — it is the
Gaussian base missing the pooled standardised kurtosis of 15.2. Give the same
conditionally-uninformative model the correct pooled *shape* and it scores
**cov50 = 0.5000, cov90 = 0.9000 by construction**, i.e. a clean sweep of
§7.4(d).

**This is in scope for §7.4 and not for the ablation ladder.** §7.6 leans on the
property that triggers (i)–(iv) are evaluable *before any OOS number exists*;
"the generator is marginally perfect and carries no conditional information" is
exactly a case where "the hypothesis was not tested", and the S⁻/S_static ladder
that would reveal it is downstream of the OOS run.

**Fix (cheap, CPU, and it must benchmark against the reference measure itself,
because the unconditional law is no longer a benchmark the model has to earn):**
add a §7.4(d4) *sharpness/skill* criterion — the CRPS (closed-form from the 256
sampled paths) or log-score of `μ̂_t` against the realised next block must beat
`N(0, σ̂_t√60)`, the reference measure, with a bootstrap CI on the skill score
excluding zero. Note that a "does `a_t` track realised vol?" check will **not**
do: the reference measure is already scaled by `σ̂_t`, so the null model's `a_t`
correlates 0.43 with the ex-post realised ratio all by itself.

## G.4 §E.3/§E.4/A5/§F.6 are built on a benchmark that is the wrong functional

`a_t := sd(μ̂_t)/sd(ν_t)` is a per-event dispersion ratio. §E.3 benchmarked it
against **0.855 = the *median* of `block realised vol / trailing sd`**, and
every downstream number in §E.4, A5 and §F.6 treats 0.855 as the value a
calibrated `a_t` takes, *held constant*. Measured on the dev gate's own
3,000-event window:

| statistic | value |
|---|---|
| `sd( (Y_next − mean ν)/sd ν )` — the moment-matched benchmark, and what `p8_gate_run` actually gates on | **1.0544** |
| `median( block rv / sd ν )` — §E.3/§E.4/A5's "0.855" | 0.8629 |
| `mean( block rv / sd ν )` | 0.9843 |
| **`rms( block rv / sd ν )`** | **1.1365** |
| **`sd( block rv / sd ν )`** | **0.5682** |

Because `Var(z_next) = E[a_t²] + Var(conditional mean / sd ν)` and the second
term is ~0, the moment a calibrated generator has to match is **`rms(a_t)`, not
`median(a_t)`** — so the *code* uses the right benchmark and the *design text*
uses the wrong one. The two halves of the fix stage already disagree and it went
unnoticed: `gate_dispersion.json`'s calibrated brownian/heun-8 run measures
`a_gen_rms = 1.1097` against `a_real = 0.9899`, i.e. ≈ 1.1, not 0.855.

**Consequences, in order of how much they matter.**

1. **A5's "even a perfectly calibrated generator leaves `s_dir` ~92 % collinear
   with `x_t` … no amount of generator quality removes it" is an artefact of
   setting `sd(a_t) = 0`.** With `s_loc` at its measured sd of 0.0415:

   | assumed `a_t` | sd(`s_dir`) | R² on `z_t` |
   |---|---|---|
   | 0.855, constant (A5) | 0.153 | **0.927** |
   | `a_real` = 1.054, constant | 0.069 | 0.636 |
   | trailing-vol forecast `σ̂_t√60 / sd ν` | 1.829 | **0.239** |
   | ex-post realised ratio (oracle bound) | 1.892 | **0.127** |

   The collinearity is a strong function of `sd(a_t)`, which any calibrated
   conditional law has in quantity (0.57 on the realised ratio). It is *not*
   structural to design §4.1. The A5 control is still the right thing to do —
   it is nearly free and it removes a component both arms genuinely share — but
   its stated justification is false and would be frozen into the spec.
2. **§E.4's projection that a calibrated generator fails V2c at `λ ≈ 0.46`, and
   §F.6 item 3's "expect `N_for_lambda_0868` in the high hundreds to low
   thousands", rest on `σ_signal = |a−1|·sd(z) = 0.1445`** — the same constant-
   `a_t` arithmetic. Once `a_t` varies, the orthogonalised signal is far larger
   and V2c may well pass at `N = 256`. **The "blocking arithmetic" §F.6 names as
   the one remaining question may not block at all.**
3. **§F.6 item 2's pre-stated expectation — "`sd(s_dir)` drops 0.777 → ~0.15,
   R² on `z_t` 0.970 → ~0.92, a calibrated generator makes the signal smaller"
   — is likely backwards in both quantities.** That matters more than being
   wrong would normally: a pre-registration exists so the rerun is a test rather
   than a description, and one derived from a mis-matched statistic guarantees a
   "surprise" that then gets interpreted after the fact.
4. §F.2's "measured deficit 0.259 against a discretisation prediction of 0.276,
   only ~6 % attributable to model error" becomes `0.221 / 1.054 = 0.210`
   against 0.276 — a 24 % gap, not 6 %. **The diagnosis survives untouched** (it
   rests on the step-count experiment, not on this ratio), but the "essentially
   exactly" framing is the 0.855 benchmark flattering the story.

**Fix:** re-state §E.3's benchmark, §E.4's projection, A5's justification and
§F.6's items 2–3 against `rms(a_t)` with `sd(a_t)` carried explicitly, *before*
the rerun. `dev_signal_stats` already reports `a_t`'s mean and sd, so the rerun
measures the input to the corrected arithmetic directly. Documentation work, no
GPU.

## G.5 The amended statistic is not the statistic V1 and V4 validate — **blocker**

A5 moved the DIR read-out to the `z_t`-controlled P1 and `ΔR²`. `PL.summarise`
implements that. But:

- **`cmd_v4.stat` calls `PL.p1(r["y_ret"], r["D_ret"], r["s_dir"])` with no
  controls.** V4 is the gate that validates **N1**, and N1 is §5.2's *primary
  significance null* for §7.6. So the surrogate null's size is being measured on
  the pre-amendment statistic while §7.6 reads the amended one.
- **`_synth_run`'s `subsamples` block is likewise uncontrolled**, and V1's size
  criterion is `pass_DIR_size = frac_abs_t_gt_1p96 ≤ 0.15 and abs(dirs["rho"]) <
  0.03` — the first term from the **uncontrolled** per-chunk `p1`, the second
  from `summarise`'s **controlled** partial `rho`. Two different statistics
  inside one criterion.
- V0's headline `pass` does use the controlled partial `rho` (correct); its
  subsample diagnostics do not.

This is the same class of defect A1 was written for, one level up: *no stage may
validate a different statistic from the one the decision rule reads*. It is a
one-line fix in three places (`controls=r["z_t"]`), and it is a blocker
specifically because discovering it later means **re-running V1 and V4**, which
are the expensive synthetic gates.

(Checked and clear: V0's planted regime lives in the path-*area* coordinate and
block `b`'s total return is unchanged in distribution, so controlling for `z_t`
removes only the small persistence-mediated part of the plant. V0 remains a
valid recovery test under the controlled statistic.)

## G.6 §7.4(b)'s strictness is coupled to `n_paths` — **blocker, and it interacts with the plan**

```python
sim_windows = absim[::97]                       # absim rows = n_events × n_paths
lo_ci, hi_ci = acf_ci(per_real, n_draw=sim_windows.shape[0], ...)
```

`n_draw` is proportional to `n_paths`, and the CI half-width scales as
`1/√n_draw`. Raising `N` from 256 to 1,024 — which is exactly what §F.6 item 3
plans to do if V2c fails — quadruples the simulated window count and **halves
the fidelity CI, making §7.4(b) twice as strict for a reason that has nothing to
do with fidelity.** A pre-registered criterion whose threshold moves with an
unrelated sampling parameter is not pre-registered.

**Fix:** freeze `n_draw` at the value the §7.4(b) pre-registration was reasoned
about (4,054, the count at `N = 256`), or subsample a fixed number of simulated
windows independent of `N`, and record the choice in `_config`.

Two smaller §7.4(b) items that should be settled in the same edit, since the
criterion is outcome-determining for §7.6(iv):

- the real leg uses **all 17,519** dev blocks, so the CI is centred on a
  24-month mean while the simulated events are the last ~4 months. §E.2 checked
  the eval-window-only version too (n = 1,536, also 0/10); the code computes
  only one. Report both, pre-register which binds.
- the CI accounts for neither the *simulated* mean's own sampling error nor the
  within-event correlation of the 256 paths per event (the true effective
  `n_sim` is below 4,054). Both make the gate slightly stricter than stated.
  Irrelevant at the observed 4–26 sd deviations; not irrelevant if the fixed
  generator lands near the boundary.

## G.7 Smaller items, none blocking

1. **`frozen_cfg` does not check `gate_v2.json`'s own verdict**, while
   `frozen_v3` refuses on `pass: false`. The committed `gate_v2.json` records
   `verdict.V2_pass_pending_real_v2c: false` (and three other `false` flags,
   stale relative to §4.1–4.3's corrections) and is accepted. Either check it or
   rewrite the stored verdict block so a reader cannot conclude V2 failed.
2. **`frozen_v3()` is dead code** — nothing calls it, so the V3 geometry is
   still not consumed anywhere.
3. **`_config` omits `n_paths` and `seed`**, which §D.5 and A1 enumerate
   literally ("the resolved `(bins, sigma, eps, N, seed)`"). `cmd_v4` records
   neither anywhere in its output.
4. **`N_for_lambda_0868` assumes `σ_noise ∝ N^{−1/2}`.** V2 measured the
   exponent at 0.456, which makes the required `N` scale as `ratio^{2.19}`, not
   `ratio²` — so the reported figure is optimistic, and §F.6 turns it into a
   decision rule. Report both.
5. **`pass_ode` compares 1× and 4× steps with independent base draws.** Common
   random numbers would isolate the discretisation exactly and cost nothing, on
   a criterion whose measured margin is 3.3 % against a 5 % band.
6. **The linear `z_t` control under-removes, not over-removes.** By
   Frisch–Waugh it strips only the component of `s_dir` linear in `z_t`; the
   `a_t·z_t` interaction survives, and A5's own text calls that interaction "a
   genuine state × vol interaction … not pure restatement" while claiming it is
   removed. So the answer to "does the fix risk removing signal along with the
   confound" is **no — it errs the other way**, and a REJECT could still be
   driven by vol-modulated momentum that needs no simulation at all. The raw
   material to close this is already computed (`DIR:Sshape_vs_D`); §7.6 clause 2
   should say whether `s_shape` corroborating is required, or add `a_t` and
   `a_t·z_t` to the control set.
7. **§F.3's smoke evidence is not committed.** "4 of 10 lags inside,
   `pass_acf = false`" is claimed but `results/gate_dev_smoke.json` is still the
   pre-fix file (no `_config`, no `calibration`, no `acf_*` fields). The amended
   `cmd_dev` adds several new code paths (`torch.quantile` on the sim readouts,
   the 4×-step resample, the calibration block, `s_shape` through the V2c loop).
   Re-run the smoke and **commit the JSON** so the code path is evidenced rather
   than asserted.
8. **`sample()` now precomputes `steps+1` context caches** instead of
   recomputing one per step — fine on a 4090 (~0.5 GB at the 4× check, `mid`
   rung), but it is a new memory scaling in `steps`, and `n_paths` scales the
   trunk activations. Check headroom at whatever `N` the rerun selects rather
   than discovering it at hour three.

## G.8 What to spend, and in what order

Nothing below needs a GPU except step 4.

1. **Fix §G.5** (`controls=r["z_t"]` in `cmd_v4.stat` and in `_synth_run`'s
   subsample loop). ~10 lines. Without it V1 and V4 have to be re-run.
2. **Fix §G.6** (freeze `n_draw`; report the eval-window CI alongside). ~10
   lines. Without it the fidelity verdict changes when `N` changes.
3. **Correct §G.4's arithmetic** in §E.3, §E.4, A5 and §F.6, and re-state §F.6's
   items 2–3 as functions of `rms(a_t)` and `sd(a_t)`. Documentation only, but
   it must happen *before* the rerun or the pre-registration is worthless.
4. **Run `dev` and commit `gate_dev.json` + `dev_signals.npz`.** ~15 GPU-minutes
   at 2× sampling. This settles §G.4 empirically — the run reports `a_t`'s mean
   and sd, `r2_on_x_t_zscore` and `N_for_lambda_0868` directly — and it
   exercises every new code path (§G.7 item 7).
5. **Add §7.4(d4), the sharpness/skill criterion** (§G.3), and re-run the
   calibration block. CPU-cheap; it can ride along with step 4's rerun.
6. **Then, and only then**, the capacity ladder, V0, V1, V4 and the V3 re-run —
   the several-GPU-hour part, and the part §G.5 would otherwise force you to
   repeat.

**On the standing NO-GO.** It stands, and §F.6 is right that the character of
the blocker changed. But §F.6 names the wrong blocker: the open question is not
"is the transport-specific component resolvable at an affordable `N`" (§G.4
suggests it may be comfortably resolvable), it is **"does this generator carry
any conditional information at all, now that the reference measure hands it the
marginal law for free"** — and the gate suite as it stands cannot answer that.
§G.8 items 4 and 5 are what turn that into a measurement.

---

# H. Changelog — the §G fixes (2026-08-10, still no GPU spend)

**§G.8 items 1, 2 and 3 are done.** Items 4–6 (run `dev`, add §7.4(d4), then the
ladder / V0 / V1 / V4 / V3) are untouched and still gate the rerun. One
additional §7.4(b) defect surfaced while doing item 2 and is fixed in the same
place (§H.2, third item).

The correction in item 3 does not merely move a number: it **withdraws** §E.3's
structural-collinearity claim, **inverts** §E.4's V2c projection, and — once
followed through — says that the two gates the §F stage added both pass for a
generator that has learned nothing. §H.4 states what the blocking question
actually is; §H.5 replaces §F.6's items 2–3 with a pre-registration derived from
the right statistic.

New arithmetic is re-derivable with `p8_review_fixes.py` (blocks **G.4c** and
**G.4d**, added here); the §7.4(b) resolution measurements in §H.2 are
reproducible from `p8_gate_run.acf_windowed` / `acf_ci` / `fixed_windows` on the
dev region with no generator involved.

## H.1 §G.5 fixed — every stage now validates the statistic §7.6 reads

Three call sites, all in `p8_gate_run.py`:

| site | before | after |
|---|---|---|
| `cmd_v4.stat` | `PL.p1(y_ret, D_ret, s_dir)` — uncontrolled | `controls=r["z_t"]` on `DIR` and `DIR_E`; the old statistic kept as `DIR_uncontrolled` and aggregated into a new `agg_uncontrolled` block |
| `_synth_run` subsample loop | all four families uncontrolled | `controls = z_t[chunk]` on `DIR` and `DIR_vs_E`; new `DIR_uncontrolled` family; `MAG`/`MAG_vs_E` deliberately unchanged (A5 controls the DIR family only — `corr(s_mag, z_t) = −0.002`); every family now records `n_controls` |
| `cmd_v1.pass_DIR_size` | uncontrolled `frac_abs_t_gt_1p96` **and** controlled partial `rho` in one criterion | both terms are now the controlled statistic; the uncontrolled rejection rate is reported as `DIR_size_uncontrolled`, never in `pass` |

**Evidenced, not asserted.** A deliberately undersized V0 walks the identical
code path (`results/gate_v0_smoke_g5.json`, 1 epoch, `small`, 3 train months,
`n_paths = 64`, 8 chunks — a smoke, not a result):

| subsample family | `n_controls` | `mean_t` |
|---|---|---|
| `DIR` | **1** | 0.330 |
| `DIR_vs_E` | **1** | 0.346 |
| `DIR_uncontrolled` | 0 | 0.242 |
| `MAG` | 0 | 1.885 |
| `MAG_vs_E` | 0 | 0.006 |

and `summary["DIR:S_vs_D"]` carries `n_controls = 1` with the pre-amendment
statistic nested under `uncontrolled`, as `PL.summarise` already did. V0's own
verdict is unaffected, for the reason §G.5's parenthetical gives.

## H.2 §G.6 fixed — §7.4(b)'s resolution is frozen, on both legs

`ACF_N_WINDOWS = ACF_CI_N_DRAW = 4_054` are now module constants, stamped into
`_config` by `frozen_cfg()` and therefore into every output JSON. `acf_ci`'s
`n_draw` defaults to the constant; a new `fixed_windows()` takes an evenly-spaced
subsample of exactly `ACF_N_WINDOWS` rows of the concatenated simulated
`(event, path)` matrix.

**Both legs are frozen, not just the bootstrap.** Freezing only `n_draw` would
have left the *simulated* point estimate getting more precise with `N` while the
interval stayed put — the criterion's effective strictness would still move with
an unrelated lever, just more subtly. The all-windows simulated mean is reported
as `acf_absret_sim_all_windows` so nothing is discarded; it is simply not what
`pass_acf` reads.

Measured on the dev region, real leg fixed, simulated windows stood in by a
matched-shape random array:

| | windows entering the gated sim mean | CI half-width, lag 1 |
|---|---|---|
| pre-fix, `N = 256` | 4,054 | 0.00453 |
| pre-fix, `N = 1024` | 16,216 | **0.00252** |
| post-fix, `N = 256` | 4,054 | 0.00453 |
| post-fix, `N = 1024` | **4,054** | **0.00453** |

i.e. the plan in §F.6 item 3 (raise `N` if V2c fails) would have tightened a
pre-registered fidelity threshold by 1.8× for no reason connected to fidelity.
Even spacing keeps **1,536 of 1,536** events represented at both path counts, so
the fixed budget buys event diversity and spends down paths-per-event — the
right trade, because the 256 paths within an event share `F_t` and the nominal
window count was over-stating independent draws in the first place.

**The eval-window leg, and which one binds.** `cmd_dev` now also computes the
real ACF restricted to the ~1,536 target blocks the simulated events actually
correspond to, with its own CI, and reports `pass_acf_eval_window`,
`acf_legs_agree` and both interval vectors. **Pre-registered: the full dev-region
leg binds** — it is what design §7.4(b) says and what §F.3 pre-registered, and
promoting the other one after seeing a 0/10 would be exactly the move this
document exists to prevent. **If the two legs disagree on `pass_acf`, §7.4(b) is
declared INCONCLUSIVE (§7.6(iv) fires) rather than adjudicated**, because a
disagreement is a statement about non-stationarity between the 24-month archive
and the 4-month evaluation tail, not about the generator.

That rule is not hypothetical. At the frozen resolution the two real legs are
**mutually incompatible at lags 1–3**:

| lag | full-dev mean | full-dev CI | eval-window mean | eval-window CI |
|---|---|---|---|---|
| 1 | 0.0746 | [0.0697, 0.0787] | 0.0866 | [0.0817, 0.0912] |
| 2 | 0.0387 | [0.0342, 0.0433] | 0.0545 | [0.0502, 0.0591] |
| 3 | 0.0187 | [0.0141, 0.0234] | 0.0312 | [0.0272, 0.0353] |
| 4–10 | — | — | — | overlapping |

The evaluation tail has **more** within-hour volatility memory than the archive
mean. This is currently moot — the pre-fix generator's ACF (0.134 at lag 1, then
at or below the iid floor) is outside **both** legs at **all 10** lags — but it
becomes outcome-determining precisely in the band 0.07–0.09 at lag 1, which is
where a partially repaired generator would land.

**Third §7.4(b) item, found while making this edit and fixed here.** The real
windows were `abs(diff(logc)).reshape(nblk, 60)`, whose row `k` holds the minute
returns at bar indices `[60k, 60k+59]`. But `p8_data.block_paths` defines block
`k` from the **last close before it**, so the block's own 60 increments are
`[60k−1, 60k+58]`: the real leg was shifted one minute against the block grid the
simulated leg lives on. Both legs now use the identical expression — the
per-minute increments of the block path, `diff(path, prepend=0)` — which is
literally what `acf_sim` applies to `P`. Effect on the real leg: lag-1 mean
0.0712 → **0.0746**, lag-2 0.0354 → 0.0387, lag-3 0.0160 → 0.0187, and the
window count 17,519 → 17,520. Small, but it is a one-minute look-across in a
criterion that decides §7.6(iv), and §D.2's whole lesson was that the two legs
must be measured the same way.

Still not accounted for, and recorded rather than fixed (§G.6's own second
sub-item): the CI covers neither the simulated mean's sampling error nor the
within-event correlation of the paths, so the gate is slightly stricter than
stated. `acf_n_events_sim` is now reported so the effective count can be bounded
when it matters.

## H.3 §G.4 corrected — the benchmark is `rms(a_t)`, and three published claims do not survive

The five statistics, measured on the dev gate's own 3,000-event window
(`p8_review_fixes.py`, block G.4):

| statistic | value | where it was used |
|---|---|---|
| `sd((Y_next − mean ν)/sd ν)` | **1.0544** | what `p8_gate_run` gates on — correct |
| `median(block rv / sd ν)` | 0.8629 | §E.3/§E.4/A5's "**0.855**" — **wrong functional** |
| `mean(block rv / sd ν)` | 0.9843 | — |
| **`rms(block rv / sd ν)`** | **1.1365** | the moment that actually binds |
| **`sd(block rv / sd ν)`** | **0.5682** | the quantity A5 implicitly set to **zero** |

There are **two** independent reasons `rms` is the right functional, and the
second was not in §G.4:

1. `Var(z_next) = E[a_t²] + Var(conditional mean / sd ν)` with the second term
   ≈ 0, so a calibrated generator matches `rms(a_t)`.
2. **The Monte-Carlo noise pools the same way.** `σ_noise,t ∝ a_t/√N` per event,
   so the pooled `σ_noise` that V2c measures scales with `rms(a_t)`, not with its
   median. §E.4 scaled `σ_noise` by the median and `σ_signal` by a constant `a`;
   both halves used the same wrong object.

### H.3.1 §E.3 item 2 and design A5's justification — **withdrawn**

> "Even a perfectly calibrated generator leaves `s_dir` ~92 % collinear with
> `x_t` … the collinearity is structural to design §4.1 … no amount of generator
> quality removes it."

This is an artefact of holding `a_t` constant. With `s_loc` at its measured sd
of 0.0415 (`p8_review_fixes.py`, block G.4b):

| assumed `a_t` | sd(`s_dir`) | R² on `z_t` |
|---|---|---|
| 0.855, constant (§E.3, A5) | 0.153 | **0.927** |
| `a_real` = 1.0544, constant | 0.069 | 0.636 |
| trailing-vol forecast `σ̂_t√60 / sd ν` | 1.829 | **0.239** |
| ex-post realised ratio (oracle bound) | 1.892 | **0.127** |

**Corrected statement.** The `−(1−a_t)z_t` term is structural; its *dominance*
is not. Collinearity with `z_t` is a decreasing function of `sd(a_t)`, and any
calibrated conditional law has `sd(a_t) ≈ 0.57`. At a generator whose
conditional dispersion tracks trailing volatility, `s_dir` is **~24 %**
explained by `z_t`, not 92 %. A5's *operational* content — control for `z_t`,
report the uncontrolled statistic alongside — is unaffected and still right; only
its stated justification was false, and it would have been frozen into the spec.
`design.md` §10 amendment **A6** records this.

### H.3.2 §E.4's V2c projection — **withdrawn, and it inverts**

Redone with `a_t` allowed to vary, `σ_noise` scaled by `rms(a_t)/0.221` from the
dev run's measured 0.0726 at `N = 256`, and the criterion the code actually
gates on (the `z_t`-orthogonalised `λ ≥ 0.868`) — `p8_review_fixes.py`, block
G.4c:

| `a_t` model | rms(`a_t`) | sd(`s_dir`) | R² on `z_t` | σ_signal ⊥ | σ_noise | λ_⊥ | `N*` for λ = 0.868 |
|---|---|---|---|---|---|---|---|
| §E.4/A5: 0.855, constant | 0.855 | 0.152 | 0.925 | 0.000 | 0.281 | **0.000** | ∞ |
| `a_real` = 1.054, constant | 1.054 | 0.068 | 0.641 | 0.000 | 0.346 | **0.000** | ∞ |
| trailing-vol forecast | 1.137 | 1.829 | 0.237 | 1.575 | 0.373 | **0.973** | **45** |
| ex-post realised (oracle) | 1.157 | 1.892 | 0.126 | 1.748 | 0.380 | **0.977** | **38** |

Two things to read off this. First, **§E.4's "`N` must rise to 3,000–3,800" is
wrong in both directions at once**: in the constant-`a_t` world V2c does not need
a bigger `N`, it fails at *every* `N` (the orthogonalised signal is `s_loc` alone,
sd 0.0415, swamped by the MC noise); in the varying-`a_t` world it clears at
`N ≈ 45`, i.e. with ~6× margin at the frozen `N = 256`. Second, the Brownian
reference measure **forces** the varying-`a_t` world, because the base is
`N(0, σ̂_t)` increments and `σ̂_t` moves. So the projection is: **V2c-orthogonal
passes comfortably at `N = 256`, and §F.6's "blocking arithmetic" does not
block.**

(These are projections from a scaling law, not measurements. `dev` measures
`σ_noise`, `a_t`'s sd and `N_for_lambda_0868` directly — §G.8 item 4.)

### H.3.3 …but the pass is vacuous, and that is the real content of §G.4

The `a_t` model that makes V2c pass — "trailing-vol forecast", row 3 — **is the
zero-velocity null model**. It is what the sampler emits when the learned
velocity field is identically zero, because then the output *is* the reference
measure. Worse, what survives A5's control is not transport content at all
(`p8_review_fixes.py`, block G.4d):

| controls entered | residual sd (null) | R² |
|---|---|---|
| `[1, z_t]` — A5, as frozen | 1.5953 | 0.238 |
| `[1, z_t, a_t]` | 1.4397 | 0.380 |
| `[1, z_t, a_t, a_t·z_t]` | **0.0413** | **0.9995** |

`s_loc` — the only component of `s_dir` that is not a function of the trailing
state — has sd 0.0415, i.e. **0.07 %** of the variance of what survives the A5
control. Everything else is `a_t·z_t`, a product of two `F_t`-measurable
trailing quantities (`σ̂_t` and the standardised trailing block return) that arm
D receives byte for byte. This is §G.7 item 6, quantified: the linear control
under-removes, and the residue is not a small interaction term — it is 99.9 % of
the residual. **V2c would certify that the study can resolve a statistic that
needs no simulation to compute.**

### H.3.4 §F.2's "~6 % attributable to model error"

Stated the way §F.2 states it: the measured attained ratio is
`0.221 / 1.0544 = 0.210` against a discretisation prediction of `0.276` — a
**24 %** gap, not 6 %. **The diagnosis is unaffected** — it rests on the
step-count experiment (same weights, 0.457 → 0.578 → 0.619), which is decisive on
its own — but "essentially exactly" was the wrong benchmark flattering the story,
and the write-up should not claim a precision it does not have.

### H.3.5 §F.6 items 2 and 3 are withdrawn

Item 2 predicted `sd(s_dir)` falling 0.777 → ~0.15 and R² on `z_t` falling
0.970 → ~0.92; both are backwards (§H.3.1). Item 3 predicted
`N_for_lambda_0868` "in the high hundreds to low thousands"; the projection is
now the low tens (§H.3.2). §H.5 replaces them. Items 1, 4, 5 and 6 of §F.6 stand.

## H.4 The blocking question has changed — §F.6 named the wrong one, and so did §E.5

Following §G.4's arithmetic through gives a conclusion neither §F.6 nor §G.4
states outright:

- The amended reference measure is `N(0, σ̂_t)` increments — **already almost the
  target's unconditional law** (§G.2).
- §7.4(d), the calibration gate the §F stage added, **passes for a zero-velocity
  generator** (§G.3): dispersion 1.078, cov90 0.8957, ODE drift 0, and the single
  failure (cov50) is about the pooled *shape* the Gaussian base misses, not about
  conditional content.
- V2c-orthogonal, the criterion A5 promoted to binding, **also passes for a
  zero-velocity generator**, at `N ≈ 45` (§H.3.2), and what it resolves is
  99.9 % `a_t·z_t` (§H.3.3).

So both of the fix stage's new teeth close on air. **The open question is not
"is the transport-specific component resolvable at an affordable `N`" — it is
"does this generator carry any conditional information at all, beyond the `σ̂_t`
the reference measure hands it for free".** §G.8's closing paragraph reached the
same place from a different direction; §H.3 is the arithmetic that makes it
unavoidable.

**Two consequences that were not on §G.8's list in this form.**

1. **§7.4(d4) (§G.3's skill/CRPS criterion) is load-bearing, not a nice-to-have.**
   It is the only proposed criterion that scores the conditional law against the
   reference measure itself, which is now the correct null.
2. **A5's control set is under-specified and this must be settled before §7.6 is
   frozen.** With `z_t` alone, a DIR rejection is consistent with arm D
   under-fitting `σ̂_t × z_t` — the same defect A5 was written to remove, one
   interaction up. The options are (a) add `a_t` and `a_t·z_t` to the control
   set, (b) make `s_shape` — which is `s_dir` net of both `s_loc` and `s_disp`
   by construction, and already computed — the DIR read-out, or (c) declare the
   interaction in scope and defend it. This is a **design decision, not a fix**,
   and it is recorded as open in `design.md` A6 rather than taken unilaterally.

**One piece of good news, against §G.3's "the gate suite as it stands cannot
answer that".** §7.4(b) *does* have power against the conditionally-uninformative
null, and after §H.2's fixes it is the sharpest instrument in the suite: the
Brownian base is homoscedastic *within* the block, so a zero-velocity generator
produces the iid floor (≈ −0.017 at every lag) against a real lag-1 of 0.0746
[CI 0.0697, 0.0787] — a rejection by ~19 CI half-widths. Within-hour volatility
memory can only come from the learned velocity field. It tests *volatility*
memory, not directional content, so it does not substitute for (d4) — but it
means §7.4(b) failing is now the most informative outcome the rerun can produce,
not the least.

## H.5 What the dev-scale rerun should now show — replaces §F.6 items 2–3

Pre-registered before the run, from the corrected statistic. On the frozen
`(bins = 16, sigma = 0.5)`, Brownian reference, Heun-8, `mid` rung, `N = 256`:

1. **`dev_signal_stats["a_t"]["sd"]` is the number that decides everything else.**
   Predict **0.35–0.70**. If it comes back near 0, the generator is emitting a
   constant dispersion ratio, §H.3.2's rows 1–2 apply, and V2c-orthogonal fails
   at every `N` — a much harder failure than §F.6 anticipated. `rms(a_t)` should
   sit in **[0.95, 1.25]** against `a_real ≈ 1.05`.
2. **`sd(s_dir)` RISES**, 0.777 → **1.3–2.0**, and `r2_on_x_t_zscore` FALLS,
   0.970 → **0.12–0.35**. This is the exact reverse of §F.6 item 2 and it is the
   cheapest single check that §H.3 is right.
3. **V2c-orthogonal PASSES at `N = 256`**, with `N_for_lambda_0868` in the
   **tens** (predict 30–120) and `σ_noise` in **[0.30, 0.45]** (from 0.0726).
   **A pass here is not evidence for the study** — §H.3.3 — and must not be
   reported as clearing §7.6(i) on its own; the §H.4 item 2 decision has to land
   first.
4. **Calibration passes on (d2)/(d3) and `cov90`; `cov50` is the one at risk**
   (the pooled standardised kurtosis is 15.2 and a Gaussian base scores 0.582
   with zero conditional content). If `cov50` fails, that is a marginal-*shape*
   finding about the base distribution, not a conditional-content finding, and
   the response is a heavier-tailed base — not relaxing the band.
5. **§7.4(b) probably still fails, and it is now the most informative line in the
   output.** Predict the simulated lag-1 ACF **below** the real 0.0746 rather
   than above it — the white base's 0.134 came from a sampler that put nearly all
   its motion in the first steps; the Brownian base removes that artefact and
   leaves within-block clustering entirely to the learned field. Landing at the
   iid floor (≈ −0.017) means zero learned within-block memory; landing in
   0.05–0.09 means real conditional content. Check `acf_legs_agree`: a
   disagreement is INCONCLUSIVE per §H.2, not a pass.
6. **The dev P1 diagnostic remains uncitable** (§F.6 item 5, §D.4, §E.1 —
   unchanged).

## H.6 Not done here

§G.8 items 4, 5 and 6 (run `dev` and commit its JSON; add §7.4(d4); then the
ladder / V0 / V1 / V4 / V3). All eight of §G.7's smaller items are still open,
and item 6 has been promoted out of "smaller" by §H.3.3 — it is now §H.4 item 2.
`design.md` gains amendment **A6** (§H.3.1's correction plus the open control-set
decision); no other design text is edited.

---

# I. Second dev-scale gate rerun — the calibrated generator (2026-08-10)

**This interprets `results/gate_dev.json` at commit `0614fb2`**, the rerun §G.8
item 4 asked for: `mid` rung, 40 epochs, stride 15, 51,813 training anchors,
3,000 evaluation events, `N = 256`, **Brownian reference measure, Heun-8
(16 NFE)** — the §F/A2/A3 configuration — on a **fresh RunPod pod** after the
previous one lost host capacity. Raw log `results/gate_dev_run2.log`
(17:46:59 → 17:58:18, **11.3 minutes**, no errors; the extra ~4 min over the
first run is the 16-NFE sampler and the new 4×-step calibration recheck).

**The fresh pod forced a second, unplanned change that must be stated up front.**
`frozen_cfg()` — correctly, per A1 — refuses to run without `results/gate_v2.json`,
which the new pod did not have, so V2 was regenerated from scratch by
`p8_gate_v2.py`. **The regenerated sweep selects `bins = 12, σ = 0.5`, where
§4.2's sweep selected `bins = 16, σ = 0.5`.** The selection rule is
`argmax res_25pct` over a 15-point sweep whose statistic is a ratio of two
Monte-Carlo means, and it is not stable across reseeds (§I.6.1). This affects
`s_mag` / the MAG family only — `s_dir` is computed by the `m = 3` Sinkhorn at
`eps_dir = 0.05`, which is unchanged. Every DIR conclusion below is independent
of it; every MAG conclusion carries it as a caveat.

Overall `pass = false`. Every number below was re-derived by hand from the raw
JSON.

| block | run 1 (§D, degenerate) | run 2 (this) | verdict |
|---|---|---|---|
| `calibration.pass` | *(gate did not exist)* | **true** — dispersion 0.979, cov90 0.895, cov50 0.546, ODE drift 4.1 % | **PASS** |
| `v2c_real_s_dir.pass` (orthogonalised, binding) | fail by 0.5 % | **false** — λ⊥ 0.8349, attenuated floor 0.02087 vs 0.0217 | **FAIL by 3.8 %** |
| `v2c_real_s_dir.pass_raw` | pass (+14.7 %) | **false** — λ 0.8570, 0.02143 vs 0.0217 | **FAIL by 1.3 %** |
| `v2c_real_s_shape.pass` | *(not computed)* | **true** — λ⊥ 0.9458, `N*` = 93 | **PASS** |
| `v2c_real_s_mag.pass` | pass (rejected estimator) | **true** — λ⊥ 0.9865, `N*` = 22 | **PASS** |
| `fidelity.pass` | *(criterion (b) unwired)* | **false** — 1 of 10 lags inside CI | **FAIL** |
| `neff` triggers | pass | pass (all haircuts ≥ 1, capped) | **PASS** |
| dev P1, DIR:S_vs_D | t = −2.03 (uncontrolled, 97 % `z_t`) | **t = −1.47** (controlled) | not significant |

## I.1 Calibration passes, and it does validate the §F root-cause fix

**The headline is real: `dispersion_ratio` 0.9788** (`a_gen_rms` 1.03205 ÷
`a_real` 1.05437, reproduces exactly), against **0.26** before. `cov90 = 0.895`
(nominal 0.90 ± 0.05), `cov50 = 0.5457`, `pass_ode` true at a measured 4.10 %
drift (0.98660 ÷ 0.94771 − 1, reproduces exactly). `rms(a_t)` computed from
`dev_signal_stats` — `√(0.96891² + 0.35544²) = 1.03205` — matches the reported
`a_gen_rms` to 6 s.f., so the two blocks are internally consistent.

**Why this validates §F.2's diagnosis rather than merely relocating the
problem.** The claim under test was specific and falsifiable: the ~3.9×
under-dispersion is *ODE discretisation against a mismatched reference measure*,
not under-training, not capacity, not the `σ̂_t` normalisation. Four independent
things had to hold, and all four do:

1. **Nothing else changed.** Same rung, same epoch count, same anchors, same
   target, same `σ̂_t` normalisation as run 1. The only differences are the
   reference measure, the integrator, and `bins` 8 → 12 (which does not touch
   the return coordinate `a_t` is measured in). A 4× move in the dispersion of
   the conditional law with no change to the learning problem is not something
   under-training can produce.
2. **The predicted magnitude lands.** A2's analytic table predicts
   Brownian/Heun-8 attains **0.997** of target terminal sd for a perfectly
   trained model, against 0.276 for white/Euler-8. Observed: **0.979**. The
   residual 2 % is the model's own error — which is what "a perfectly trained
   model would attain 0.997" is supposed to leave room for. §H.3.4 was right to
   withdraw the "~6 % attributable to model error" framing on the old run; the
   correct version of that statement is available now and it is **~2 %**.
3. **The step-count signature is gone.** Under white/Euler the same weights
   moved 0.457 → 0.578 → 0.619 across 8/32/128 steps. Under Brownian/Heun the
   1× → 4× move is 0.9477 → 0.9866, i.e. **4.1 %**, on a quantity that was
   moving 26 % over the same span. Residual discretisation bias is in the same
   direction as the original bug and is roughly two orders of magnitude smaller.
4. **The corroborating statistic moved with it.** `s_mag` averaged 1,449
   against an identical-law floor of ~77 at run 1's `(8, 0.25)` — an ~18.8×
   excess §E.3 used as independent evidence of gross mis-calibration. It is now
   910 against the new sweep's floor of 104.3 at `(12, 0.5)`, an **8.7×** excess.
   Not directly comparable across bin counts, but the halving is the right
   direction and the right rough size.

**What did move elsewhere, stated plainly — three items, none of them fatal, all
of them smaller than what was fixed.**

- **The PIT is significantly non-uniform in the *opposite* direction.**
  `pit_chi2_10bin = 42.72` on 9 df (p ≈ 2.5 × 10⁻⁶), with the histogram
  `[307, 268, 298, 341, 341, 340, 314, 304, 234, 253]` against 300 expected —
  a mild hump with a one-sided deficit in the top two bins. `pit_mean = 0.4875`.
  That is the signature of a conditional law whose tails are **too fat** and
  whose location sits slightly high, not of under-dispersion. It is corroborated
  by `kurt_sim = 22.63` against `kurt_real = 12.75`: the ratio 1.775 is inside
  §7.4(a)'s [0.5, 2] band and `pass_kurt` is true **as specified**, but the
  simulated kurtosis is now **outside** the realised bootstrap CI [7.73, 17.71],
  where run 1's 16.08 was inside. Per §7.4's "gate, never a score" rule the PIT
  χ² is reported and not thresholded, and the kurtosis criterion is the band, not
  the CI — so nothing fires. It should still be recorded that the residual
  mis-calibration has flipped sign and become a tail-shape problem.
- **`pass_ode`'s margin got worse, exactly as §G.2 warned it might.** 4.10 %
  against a 5 % band, where the `small`-rung 12-epoch check was −3.3 %. §G.7
  item 5 is now load-bearing rather than a tidy-up: `ode_lo` and `ode_hi` are
  drawn with **independent** base samples (`ode_hi` uses a fixed seed 1000,
  `ode_lo` reuses draw *a*), so an unknown part of 4.10 % is Monte-Carlo noise
  on 256 events rather than discretisation. Common random numbers would resolve
  it at zero cost. If the true drift is ~4 %, the frozen 8-step operating point
  is ~4 % under-dispersed against its own converged limit and the cheap response
  is 8 → 12 or 16 steps, not a wider band.
- **`cov50` passed by 0.004.** 0.5457 against a ±0.05 band. §H.5 item 4
  pre-registered this as the criterion at risk and pre-committed the response
  (heavier-tailed base, not a wider band). It did not fail — but it is one
  reseed away from failing, and the kurtosis overshoot above says the base's
  shape is genuinely the weak spot.

**Verdict on point 1: the §F dispersion fix is validated.** The problem did not
move elsewhere in any sense that matters; it shrank by roughly 40× and left a
smaller, different-signed tail-shape residual that the design's own rules classify
as reportable rather than gating.

## I.2 V2c-real fails on both criteria, and `N_for_lambda_0868 = 342` should be measured, not trusted

The arithmetic reproduces exactly. `sd_total = 0.536017`,
`σ_noise = 0.276188`, `σ_signal = 0.459416`; `λ = 0.459416/√(0.459416² +
0.276188²) = 0.857049`; `0.025 × 0.857049 = 0.0214262 < 0.0217` — **`pass_raw`
is false, short by 1.26 %.** Orthogonalised: `σ_signal⊥ = 0.419003`,
`λ⊥ = 0.834934`, attenuated floor `0.0208733` — **the binding criterion fails by
3.81 %.** `corr_two_draws = 0.734681 = λ²` is the algebraic identity §E.1
identified, not a check.

**Note what changed in kind, not just degree.** At run 1 the raw criterion passed
with +14.7 % and only the transport-specific component failed. Now **both** fail.
The estimator's resolution genuinely degraded when the generator was calibrated,
which is the *qualitative* content of §E.4 — noise scales with the spread of
`μ̂`, so fixing the under-dispersion buys signal and noise together. §E.4's
*quantitative* projection (λ ≈ 0.46, `N` of 3,000–3,800) is still wrong, and so
is §H.3.2's replacement (λ⊥ passing at `N ≈ 45`, `N*` in the tens). The truth is
between them and much closer to §H.3.2: λ⊥ = 0.835, `N*` = 342.

**Is 342 trustworthy enough to act on? Partly — and the honest answer has four
parts.**

1. **The formula.** `N* = ⌈N · (σ_n / (σ_s⊥/1.751))²⌉ =
   ⌈256 × (0.276188/0.239294)²⌉ = ⌈341.03⌉ = 342`. It holds `σ_s⊥` fixed and
   scales `σ_n ∝ N^{−1/2}`.
2. **The exponent risk is small, and the numbers in the fresh `gate_v2.json`
   are the wrong ones to use for it.** That file fits `v2a_rate_rmse = 0.267`
   (fixed K) and `v2a_joint_rate = 0.323` (joint), both below the design's
   `γ ≥ 0.40` — but §4.3 already established that both measure the error against
   the *population* map and therefore carry a K-limited floor that V2c's
   two-draw `σ_noise` does not have. (The fixed-K series confirms it: sd
   0.694 → 0.583 → 0.466 → 0.379 → 0.322 → 0.282 at N = 32…1024, i.e. a
   per-doubling γ that *falls* 0.25 → 0.19, the signature of saturation against
   a floor.) The right exponent is §4.3's two-draw measurement, **γ = 0.456**,
   which gives `N* = 351`. Across the whole plausible range the answer is
   bounded: γ = 0.5 → 342, γ = 0.456 → 351, γ = 0.40 → 367, and even at the
   K-contaminated 0.267 → 438. **`N = 512` clears the criterion under every
   exponent on the table**, which is the useful form of this number.
3. **The real risk is the assumption the formula does not test: that `σ_s⊥` is
   invariant in `N`.** The two-draw estimator counts as "signal" anything common
   to both draws given `F_t` — including any *bias* in the entropic barycentric
   map that is a deterministic function of `F_t` at finite `N`. Such a bias
   shrinks with `N`, so `σ_s⊥` can fall as `σ_n` falls and λ⊥ would improve more
   slowly than projected. There is circumstantial reason to take this seriously:
   across every change made so far, `σ_signal⊥` and `σ_noise` have moved almost
   in lockstep (run 1 → run 2: 0.1244 → 0.4190, ×3.37, and 0.0726 → 0.2762,
   ×3.80), which is why λ⊥ went *down* rather than up. **This is cheap to settle
   and should be settled rather than assumed:** rerun the signal stage only at
   `N ∈ {256, 512, 1024}` and check that `σ_s⊥` is flat while `σ_n` falls at the
   fitted rate. Signal generation was 2.1 minutes for 3,000 events × 2 draws at
   `N = 256`; the whole sweep is well under an hour of GPU and needs no
   retraining.
4. **The track record argues against acting on any projection of this quantity.**
   It has now been projected twice and missed twice, in opposite directions and
   both by roughly an order of magnitude (§E.4: 3,000–3,800; §H.3.2/§H.5: 30–120;
   measured: 342). Both misses came from *modelling* `σ_s⊥` from an assumed `a_t`
   law. The present extrapolation is materially safer because `σ_s⊥` is now
   **measured** and only `σ_n` is extrapolated, over a factor of 2 in `N`, with
   a directly measurable exponent — but the prior on this particular projection
   should be low until it is checked at two values of `N`.

**Raising `N` is explicitly sanctioned by the frozen spec and is not
threshold-shopping.** Amendment A5 item 4 makes `N` "a parameter set by that
criterion rather than fixed at 256", and §H.2's fix means the §7.4(b) fidelity
CI no longer tightens when `N` rises (§G.6's blocker earned its keep here — the
plan in §F.6 item 3 would otherwise have made the fidelity gate 1.8× stricter as
a side effect). Budget: `N` 256 → 512 doubles the sampling line to roughly
2–3 GPU-h per instrument on a 4090, ~7 GPU-h for three, against a 60–120 GPU-h
protocol. Negligible.

**But a V2c-orthogonal pass would still be substantially vacuous, and this run
quantifies how much.** `σ_signal⊥ = 0.419003` while `s_loc` — the only component
of `s_dir` that is not a function of the trailing state — has sd **0.137896**.
So **at most 10.8 %** of the variance the orthogonalised criterion is measuring
resolution *of* can be `s_loc`; ≥ 89 % is `s_disp`/`s_shape`, i.e. the
`a_t · z_t` family §H.3.3 identified, both factors `F_t`-measurable and both fed
to arm D byte for byte. The code's own in-line warning says exactly this. So
"raise `N` until V2c passes" answers a resolution question about a statistic
whose content is still mostly not transport. **The A6 control-set decision
(options a/b/c) has to land before the `N` chosen from this criterion means
anything.**

**One concrete new input to that decision, and it is the most actionable number
in the run.** `s_shape` — A6 option (b)'s candidate read-out, `s_dir` net of
`s_loc` and `s_disp` by construction — **already clears V2c-orthogonal at
`N = 256`**: λ⊥ = 0.9458, attenuated floor 0.02365, `N*` = 93, `r²` on `z_t`
= 0.124. On the resolution criterion, option (b) is free and option (a) is not
yet costed. Against that, `s_shape` is the *weakest* DIR arm in the preliminary
diagnostic (§I.4), so option (b) buys a resolvable estimand and a smaller
apparent effect. That trade is a commissioning decision, as A6 says.

## I.3 §7.4(b) — the right characterisation is "real memory, uniformly ~0.6× too weak", not "no conditional information"

This is the check §H.4 named as the one with real power against the
conditionally-uninformative null, and it produced the most informative line in
the output. `pass_acf = false`, **1 of 10 lags inside the CI (lag 9 only)**, and
`acf_legs_agree = true` — the full-dev and eval-window legs return the identical
inside/outside vector, so §H.2's disagreement-⇒-INCONCLUSIVE rule does **not**
fire and the gate fails on its merits.

Measured against the iid floor, which is what the zero-velocity null produces:

| lag | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| sim − iid floor | **.0540** | .0301 | .0247 | .0190 | .0185 | .0103 | .0065 | −.0022 | .0054 | .0073 |
| real − iid floor | **.0915** | .0554 | .0356 | .0289 | .0317 | .0161 | .0143 | .0070 | .0077 | .0139 |
| **ratio sim/real** | **0.59** | 0.54 | 0.69 | 0.66 | 0.58 | 0.64 | 0.45 | −0.32 | 0.70 | 0.52 |
| deviation, CI half-widths | **−8.3** | −5.6 | −2.4 | −2.4 | −3.4 | −1.4 | −1.8 | −2.3 | −0.6 | −1.5 |
| distance from the null, half-widths | **+11.9** | +6.7 | +5.3 | +4.6 | +4.7 | +2.5 | +1.5 | −0.5 | +1.3 | +1.7 |

**The characterisation is unambiguous and it is the second of the two the
question offers: a real but weaker-than-real memory signal.** Three reasons.

1. **The generator is decisively above the zero-velocity null.** At lag 1 it sits
   **+11.9 CI half-widths** above the iid floor. Under §H.4's null — velocity
   field identically zero, output = the reference measure, `N(0, σ̂_t)`
   increments, homoscedastic within the block — the simulated ACF is the iid
   floor by construction. It is not there. Within-block volatility memory can
   only come from the learned field, and there is a lot of it.
2. **The deficit is a clean amplitude scaling, not a shape error.** The
   sim/real excess ratio is 0.52–0.70 at nine of the ten lags (mean 0.598
   excluding lag 8, which is at the noise level in both legs). The generator
   reproduces the *decay profile* of within-hour clustering and delivers about
   **60 %** of its amplitude. This is a categorically different failure from run
   1's, which was 1.71× too much at lag 1 and at the iid floor from lag 3 —
   wrong shape, wrong sign of error. The rms deviation across the ten lags fell
   from ~11.6 half-widths to **3.68**, and every deviation is now the same sign.
   §H.5 item 5 predicted the sim lag-1 would land *below* the real value (right)
   and offered two outcomes — the iid floor (zero learned memory) or 0.05–0.09
   (real content). It landed at 0.037, in a middle case the pre-registration did
   not enumerate; the excess-over-floor framing above is the way to read it, and
   it reads as real content at reduced gain.
3. **The failure survives the known slack in the interval.** §G.6/§H.2 record
   that the CI accounts for neither the simulated mean's sampling error nor the
   within-event correlation of the 256 paths, so the true effective `n_sim` is
   below 4,054. The *worst case* is total within-event correlation, `n_sim` =
   1,536 events, which widens every half-width by √(4054/1536) = 1.62. Even
   then lags 1, 2 and 5 remain outside at −5.1, −3.4 and −2.1 half-widths.
   The failure is not an artefact of interval slack.

**So §H.4's blocking question — "does this generator carry any conditional
information at all, now that the reference measure hands it the marginal law for
free" — is answered *no, it is not the null*, but only in the dimension §7.4(b)
can see.** The honest qualification, which §H.4 slightly overstates: within-block
volatility memory demonstrates the learned velocity field encodes **temporal
structure of the target path law**. It does not by itself demonstrate that
`μ̂_t` varies *informatively with `F_t`* — a generator that had learned a single
unconditional within-block ARCH shape and ignored its conditioning would score
the same. **The criterion that separates those two is §7.4(d4), the CRPS/log-score
skill test against the reference measure, and §G.8 item 5 was not done — there is
no `crps` or skill field anywhere in `gate_dev.json`.** Half the blocking
question is therefore answered and half is not, for want of a criterion that is
CPU-cheap and was already specified.

**What each reading would imply, and which applies.** Had the ACF landed at the
floor, the reading would be "the generator is the reference measure with noise",
the two new gates close on air exactly as §H.4 feared, and the design is a dead
end at this generator family — abandon or replace the generator wholesale. That
is **not** what happened. What did happen — right shape, ~0.6× gain — is the
signature of a conditional model that is *under-fit or over-smoothed*, and the
lever for it is capacity and training, both of which are still untouched: the
`mid` rung was **asserted**, never validation-selected, and §3.3 says explicitly
that the rung "is validation-selected rather than asserted" and that `small` is
"a live candidate and not a formality". **The capacity ladder (§3.3, 18 runs,
~12 GPU-h budgeted) has never been run, and it is now both an outstanding design
requirement and the obvious first lever on the ACF amplitude.** Pursuing the
design further is worthwhile on this evidence; it was not worthwhile on the
alternative reading.

**Two cautions against over-reading the good news.** (i) §7.4(b) measures
*volatility* memory. The DIR family — the user's actual hypothesis — needs
conditional-*mean* information, on which this check is silent, and the design
already flags within-hour clustering as the fidelity dimension that matters for
MAG. (ii) A uniform ~0.6 gain across all lags is also what one would expect
structurally from a flow-matching model whose marginal velocity field averages
over conditional futures and thereby damps realised path-level clustering. If
the capacity ladder does not close the gap, that structural explanation becomes
the leading one and the response is a real design change (a stochastic-volatility
or heavier-tailed reference measure, or a per-path latent) — not a wider band.
**Any tolerance band on §7.4(b) written now would be written after seeing a
1/10, which is precisely the move §E.2 and §F.3 pre-committed against.** If a
band is ever justified, it must be argued from what fidelity `s_mag` actually
needs, not from the observed miss.

## I.4 The dev P1 diagnostic — what the pattern says, which is mostly about arm D

| family | β | t | ρ (partial) | ρ_raw | controls |
|---|---|---|---|---|---|
| DIR: S vs D | −7.090e−4 | **−1.467** | −0.0433 | −0.0146 | 1 |
| DIR: S⁻ vs D | −3.194e−3 | **−1.648** | −0.0480 | −0.0503 | 1 |
| DIR: S_shape vs D | −3.600e−4 | **−1.107** | −0.0359 | −0.0551 | 1 |
| MAG: S vs D | 1.183e−5 | **1.937** | 0.0384 | 0.0384 | 0 |
| UNCONTROLLED DIR: S vs D | −2.201e−4 | −0.531 | −0.0146 | — | 0 |
| **CONTROL_ONLY DIR: `z_t` vs D** | 5.295e−4 | **+2.155** | **+0.0647** | — | 0 |

**§D.4's five reasons and §E.1's sixth stand unchanged and are not softened.**
This is a selection-contaminated held-out tail of the development region, one
contiguous ~4-month window, one regime draw, with no N1 surrogate null, on which
every hyper-parameter — rung, epochs, `eps`, bins, σ, the reference measure, the
integrator, four rounds of debugging — was chosen. §4.4 forbids treating it as an
OOS statistic. Nothing in it can support or refute H0. Add that at the design's
own operating level (`α = 0.0125`, Holm) the required `|t|` is **2.4977**, which
nothing in the table reaches.

**What is nevertheless learnable, in descending order of confidence.**

1. **The strongest statistic in the table is not about S at all.** `z_t` alone
   against arm D's error gives **t = +2.155, ρ = +0.065**. Arm D's 60-minute
   forecast error correlates positively with the last completed standardised
   block return: **arm D under-fits short-horizon momentum in one of its own
   inputs.** §D.4 reason 5 inferred this from a 97 %-collinear regressor at the
   degenerate generator; it is now measured directly, on a completely different
   generator, with the confound removed. That makes it a property of **arm D**,
   not of the signal or the generator — which is a new, actionable finding.
   It matters because D is the baseline in every primary comparison: if D leaves
   momentum on the table, then `ΔR²_OOS(S vs D)` is measured against a weakened
   baseline and clause 3 of §7.6 (the L3 guard) becomes easier to clear for a
   reason that has nothing to do with transport. **Arm D's fit on `z_t` should be
   checked and, if it is a capacity or training artefact, fixed before the frozen
   protocol** — and it is a second, independent argument for running the capacity
   ladder, which sizes D as well as S.
2. **A5's control is doing exactly the job it was written for.** Uncontrolled,
   S-vs-D is t = −0.53 (nothing). Controlled, it is t = −1.47. The raw statistic
   is now a near-cancellation of a positive `z_t`-carried component against a
   negative residual — so at this generator the *uncontrolled* read-out would
   have understated rather than overstated, the opposite of run 1. Either way
   the uncontrolled number is uninterpretable, which is A5's point.
3. **The ablation ladder is readable for the first time, and it points against
   the transport half of the hypothesis.** S⁻ (|t| = 1.65) > S (1.47) >
   S_shape (1.11): the more transport machinery, the weaker the statistic.
   §3.2 designed this ladder to separate "does simulating help" (S⁻ vs D) from
   "does transporting help" (S vs S⁻), and the ordering is monotone in the wrong
   direction. **The differences are far inside the noise** on 3,000 dependent
   dev-region events, all three are insignificant, and P3 is diagnostic and
   explicitly outside the primary decision rule — so this is a weak prior, not a
   result. It is recorded because it is the first time it has been measurable at
   all, and because it is bearish rather than bullish.
4. **MAG rose from t = 1.50 to t = 1.94 and is still not significant.** MAG is
   the *easy* family — §3 measured HAR-RV beating the unconditional floor at
   R² = 0.342, DM t = +17 — so the transport functional adding nothing detectable
   there remains a mildly bearish prior for DIR, as §D.4 said. It is now measured
   on a properly-configured `s_mag` (run 1's was on the rejected `(8, 0.25)`
   estimator), which removes §D.5's caveat and leaves the conclusion.
5. **Sign stability is not evidence here.** All DIR arms are negative in both
   runs, but both runs are the same window and the same regime, so this is one
   draw, not two. §7.6.2's ≥ 4-of-6-folds requirement remains untestable by
   construction.

**On the underlying hypothesis — does simulation-based distribution transport add
predictive value beyond a direct forecaster — this diagnostic says essentially
nothing, and that is by design.** What it does say is about the *instruments*:
the baseline is imperfect on a raw input, the controlled S statistics are all
small and insignificant, and the ablation ordering is unfavourable. None of that
is a verdict; all of it is a reason to fix the baseline and the generator before
buying the verdict.

## I.5 Scoreboard against the §H.5 pre-registration

The pre-registration worked — it caught its own model being wrong, which is what
it is for.

| §H.5 item | predicted | measured | |
|---|---|---|---|
| 1 | `sd(a_t)` in [0.35, 0.70] | **0.3554** | ✓ (lower edge) |
| 1 | `rms(a_t)` in [0.95, 1.25] | **1.0321** | ✓ |
| 2 | `sd(s_dir)` RISES 0.777 → 1.3–2.0 | **0.5414** (fell) | ✗ |
| 2 | `r2_on_x_t_zscore` falls 0.970 → 0.12–0.35 | **0.1425** | ✓ |
| 3 | V2c⊥ PASSES at `N = 256` | **FAILS**, λ⊥ 0.835 | ✗ |
| 3 | `N_for_lambda_0868` in 30–120 | **342** | ✗ |
| 3 | `σ_noise` in [0.30, 0.45] | **0.2762** | ✗ (just below) |
| 4 | (d2)/(d3)/cov90 pass; cov50 at risk | all pass; cov50 = 0.546 (by 0.004) | ✓ |
| 5 | §7.4(b) still fails, sim lag-1 below real | fails 1/10, sim 0.037 < real 0.075 | ✓ |
| 6 | dev P1 uncitable | uncitable | ✓ |

**Why item 2/3 missed, and it is a single cause.** §H.3.2 modelled `a_t` as the
*trailing-vol forecast* `σ̂_t√60 / sd ν`, with `sd(a_t) = 0.568` — the sd of the
**ex-post realised** ratio. The generator's `a_t` has `sd = 0.3554`, 63 % of
that. It should: `a_t` is a *forecast* of conditional dispersion, and a
calibrated forecast is attenuated relative to the realisation it forecasts, so
0.355 is consistent with a genuine conditional vol forecast and is inside §H.5's
own pre-registered band. But `s_disp = −(1 − a_t)z_t` scales with `sd(a_t)`, so
the modelled `sd(s_dir) ≈ 1.83` came out at 0.54, and with it `σ_signal⊥` and
hence `N*`. **The lesson is narrow and worth stating: every projection of `s_dir`'s
scale made so far — §E.4's, §H.3.2's — has been built on an assumed `a_t` law,
and both were wrong by roughly 10× in opposite directions. `a_t` is now measured;
future arithmetic should use the measured value and nothing else.**

Note also that `sd(s_loc) = 0.1379` (against §H.3's assumed 0.0415) and that
`s_disp` (sd 0.934) and `s_shape` (sd 0.862) substantially **cancel** to give
`s_dir`'s 0.541 — i.e. the entropic map is materially non-affine at this
generator, which is a change from run 1 where the affine approximation was
essentially exact. That is a point in favour of `s_shape` being a real object
rather than a numerical remainder.

## I.6 Items this run newly surfaces or leaves unresolved

1. **The V2b selection rule is unstable across reseeds, and the newly selected
   pair is worse on the criterion §4.2 emphasised. NEW, and it should be fixed
   before the frozen protocol.** `p8_gate_v2.py` selects
   `max(v2b_sweep, key=res_25pct)`, a ratio of Monte-Carlo means. §4.2's sweep
   selected `(16, 0.5)`; the regenerated sweep selects `(12, 0.5)`. Relative bias
   at `s₂ = 1.4` is **−0.238** at the newly selected pair against **−0.027** at
   the previously frozen one — nearly 9× worse on the bias measure §4.2 used to
   reject `bins = 8`. The two sweeps also disagree substantially on `res_10pct`
   at the *same* configuration (16, 0.5): 2.68 then, 1.42 now. **A1 made
   configuration resolution a hard stop but did not make the selection
   *reproducible*.** Fix: average `res_25pct` over seeds, or add a tie-break on
   `|rel_bias|`, or freeze `(bins, σ)` outright now that the sweep has been run
   twice — and record which. Everything `s_mag`-derived in this run inherits the
   caveat; nothing `s_dir`-derived does.
2. **`gate_v2.json`'s own verdict block records four `false` flags and
   `frozen_cfg()` still does not check them (§G.7 item 1) — and the "stale"
   explanation is no longer available.** The freshly regenerated file records
   `V2a_joint_rate_pass: false`, `V2b_bias_pass: false`, `V2c_toy_pass: false`,
   `V2_pass_pending_real_v2c: false`. §4.1–4.3 argued the γ test is mis-specified
   (it measures against the population map and carries a K-floor) — but that
   argument lives in this document, not in the code, so the artefact the pipeline
   consumes says the stop condition failed. Either update `p8_gate_v2.py`'s pass
   rule to the §4.3-corrected test and regenerate, or have `frozen_cfg()` check
   the block. Leaving it is a documented invitation to a future misreading.
3. **`dev_signals.npz` is still not committed** — asked for at §D.7 item 5, §E.5
   item 6, and §G.8 item 4. `git ls-files` shows only `dev_smoke_signals.npz`.
   **The A6 control-set decision needs precisely this file**: the measurement it
   turns on is the residual of `s_dir` on `[1, z_t, a_t, a_t·z_t]` **at the
   actual generator** (§H.3.3 measured it only for the zero-velocity null, where
   it was 99.9 % interaction). At this generator the map is materially
   non-affine, so that number could be quite different and it is not derivable
   from the committed JSON. Retrieve or regenerate it.
4. **§7.4(d4) is still not implemented** (§G.3, §G.8 item 5, §H.4 item 1). It is
   the only proposed criterion that scores the conditional law against the
   reference measure — the correct null — and §I.3 shows it is exactly the half
   of the blocking question that remains unanswered. CPU-cheap; it can be
   computed from stored paths without retraining.
5. **`nn_ratio` fell 1.538 → 1.002.** The criterion (simulated paths not
   systematically *closer* to training paths than held-out paths are) passes.
   Read correctly this is an **improvement**: a ratio of 1.0 is what a generator
   indistinguishable from the data should produce, and run 1's 1.538 said the
   simulated paths were anomalously far. There is no leakage evidence. It is
   recorded because the criterion is one-sided and the value now sits at the
   point where any further drop starts to mean something.
6. **The MAG `n_eff` caveat from §D.3 is unresolved.** `acf_s_mag` runs
   0.689 → 0.468 over ten lags — still not decayed — so a lag-10 Bartlett window
   is too short for that family, even though the *moment* series shows no
   dependence (inflation 0.824, haircut capped at 1.0). Treating MAG as having
   zero serial haircut remains not credible.
7. **The DIR serial-dependence picture inverted and that is fine.** The
   controlled DIR moment's Bartlett(10) inflation is **0.9688** (reproduces by
   hand from the reported ACF), haircut 1.032, capped at 1.0. Trigger (iii) does
   not fire with enormous margin. Per §D.3's discipline this must **not** be used
   to lower `ρ_detectable` from 0.0217 — the criterion V2c is judged against
   stays where it is.

## I.7 Verdict — **FIX-FIRST**, and the fix is not just "raise `N`"

**On the frozen multi-instrument protocol: NO-GO, unchanged since §E.5, and the
reason is once again two pre-registered INCONCLUSIVE triggers, both evaluable
before any OOS number exists.**

- **§7.6(iv) fires.** `fidelity.pass = false` on criterion (b), 1 of 10 lags, both
  legs agreeing, robust to the maximum plausible interval slack.
- **§7.6(i) is not cleared.** V2c-real fails on the binding orthogonalised
  criterion by 3.8 % and on the raw criterion by 1.3 %.

**But the character of the blockage has improved materially, and the honest
summary is that this run bought real information.** The generator's conditional
law is now calibrated (0.26 → 0.98) by a root-cause fix that predicted its own
result to 2 %; the fidelity failure changed from "wrong shape, too much clustering
at lag 1, nothing after lag 3" to "right shape, uniformly ~60 % of the market's
amplitude"; the §H.4 blocking question is answered in the generator's favour on
the half that §7.4(b) can test; and the ablation ladder and the arm-D diagnostic
are readable for the first time. Nothing here says the design is dead. Several
things say it is not yet testable.

**The needed fixes, in the order they should be spent, with the honest cost.**

| # | fix | cost | kind |
|---|---|---|---|
| 1 | **A6 control-set decision** — (a) `[z_t, a_t, a_t·z_t]`, (b) `s_shape` as the DIR read-out, or (c) declare the interaction in scope. Needs `dev_signals.npz` (item I.6.3) to measure the residual at the real generator. | hours, no GPU | **design decision** — cannot be skipped, blocks the meaning of everything downstream |
| 2 | **Implement §7.4(d4)** (CRPS/log-score skill against the reference measure, bootstrap CI on the skill score excluding zero). | CPU-cheap | **specified but unbuilt** — answers the other half of §H.4 |
| 3 | **Fix the V2b selection instability** and either regenerate or check `gate_v2.json`'s verdict block. | ~30 min, no GPU | code/hygiene, but it silently moved the MAG estimator this run |
| 4 | **Measure, don't project, the `N` for V2c**: rerun the signal stage only at `N ∈ {256, 512, 1024}`, confirm `σ_s⊥` is flat and `σ_n` falls at the fitted rate, then set `N`. | <1 GPU-h | **cheap** — and `N = 512` clears the criterion under every exponent measured |
| 5 | **Run the capacity ladder** (§3.3, 18 runs) — outstanding design requirement, the main lever on §7.4(b)'s ~0.6 amplitude deficit, and it also sizes arm D, whose under-fit of `z_t` is §I.4's finding. | ~12 GPU-h | **real work, uncertain outcome** |
| 6 | **Re-check `pass_ode` with common random numbers**; raise steps to 12–16 if the 4.1 % drift is real. | minutes | cheap |
| 7 | **Then** V0, V1, V4, and the V3 re-run on the measured geometry. | few GPU-h | required by §7.6 clause 1 |

**Direct answer to "is the fix cheap, or does it need another real design
change?" — neither, cleanly. It is three cheap things, one design *decision*,
and one open-ended empirical question.**

- The **V2c** blocker is cheap: item 4, under a GPU-hour, and A5 already
  sanctions moving `N`. But a V2c pass is ≥ 89 % about the `a_t · z_t` family
  until item 1 lands, so cheap does not mean sufficient.
- The **fidelity/ACF** blocker is **not** cheap and is not a sampling parameter.
  It is a statement about generator quality, and the only honest lever that
  costs GPU-hours rather than a redesign is the capacity ladder, which the design
  requires anyway and which has never been run. **If the ladder closes a 0.6
  amplitude gap, the fix was moderate. If it does not, the explanation is
  structural to marginal-velocity flow matching, and closing it requires a real
  design change — a stochastic-volatility or heavier-tailed reference measure,
  or a per-path latent — which is a new modelling pass, not a parameter.**
  Either way, **no tolerance band on §7.4(b) should be written now**: it would be
  written after seeing a 1/10, and both §E.2 and §F.3 pre-committed against
  exactly that.
- The **A6 control-set** item is neither cheap nor expensive; it is a
  commissioning decision that has now been deferred through three sections and
  that determines what the DIR family is even measuring. It should be taken next,
  and `s_shape` clearing V2c at `N = 256` while `s_dir` does not is a real,
  new argument in its favour.

**Recommendation: FIX-FIRST — items 1–4 and 6 before any further GPU spend
beyond item 4's hour; item 5 (the capacity ladder) as the single decisive
experiment; items 7 and the frozen protocol only after §7.4(b) either passes or
is amended on argued, pre-registered grounds. Do not rent the instance for the
60–120 GPU-h protocol.** The gate stage is doing precisely what §7.6 claims for
it: discovering inconclusiveness up front, at a cost of GPU-minutes, instead of
after the money is spent.

---

# J. Adversarial verification of §I (2026-08-10, independent pass)

**Overall verdict on §I: CONFIRMED, with three localised downgrades and one framing correction.**
Every derived number in §I reproduces from `results/gate_dev.json` — I recomputed the calibration
block, both V2c blocks, all four ACF tables, the `N*` exponent sweep, every `t` statistic, the
three Bartlett inflations and the `s_loc`-share bound, independently of `p8_gate_run.py`. §I's
central judgements — that the §F dispersion fix is a validated root-cause fix, that
`N_for_lambda_0868 = 342` should be measured rather than acted on, that the ACF failure is "real
memory at ~0.6× amplitude" rather than the zero-velocity null, and that the P1 table is mostly a
finding about arm D — all survive. **The verdict FIX-FIRST / NO-GO stands and is not softened.**

## J.1 Arithmetic — everything reproduces

| §I claim | recomputed | verdict |
|---|---|---|
| `dispersion_ratio` = 1.03205 ÷ 1.05437 = 0.97883 | 0.9788307856 | **CONFIRMED** to 10 s.f. |
| `rms(a_t)` from `dev_signal_stats` = √(0.96891² + 0.35544²) = `a_gen_rms` | 1.0320500286 vs 1.0320500286 | **CONFIRMED**, the two blocks are internally consistent |
| ODE drift 0.98660 ÷ 0.94771 − 1 = 4.10 % | 0.0410348 | **CONFIRMED** |
| PIT χ² = 42.72 on the reported histogram, p ≈ 2.5e−6 | 42.720, p = 2.426e−6 | **CONFIRMED** |
| V2c raw: λ = 0.857049, floor 0.0214262, short by 1.26 % | identical; shortfall 1.2616 % | **CONFIRMED** |
| V2c ⊥: `σ_s⊥` = √(Var(resid of `c` on `z`) − σ_n²/2) = 0.419003, λ⊥ = 0.834934, short by 3.81 % | identical to 9 s.f.; the noise bookkeeping is exact | **CONFIRMED** |
| `N*` exponent sweep: 342 / 351 / 367 / 438 at γ = 0.5 / 0.456 / 0.40 / 0.267 | 342 / 351 / 367 / 439 | **CONFIRMED** (438/439 is a rounding difference) |
| `s_loc` is at most 10.8 % of `σ_s⊥`'s variance | (0.137896 / 0.419003)² = 10.83 % | **CONFIRMED**, and it is an *upper* bound: `s_loc` itself carries MC noise, so the true transport-free share is lower and the pass is *more* vacuous than §I.2 says |
| ACF: sim/real excess ratios, deviations in CI half-widths, distance from the iid floor | all ten lags reproduce to the printed precision in all three tables | **CONFIRMED** |
| Bartlett(10) inflations 0.968812 / 0.790815 / 0.823946 | identical | **CONFIRMED** |
| every `t` = β/se in `dev_p1_diagnostic` | all six reproduce | **CONFIRMED** |
| §I.4's partial-`ρ` story is internally consistent | Frisch–Waugh from the three reported correlations gives −0.0422 against a reported −0.0433 | **CONFIRMED** (the residual is the two-draw averaging) |
| §I.6.1's V2b instability: rel. bias −0.238 at (12, 0.5) vs −0.027 at (16, 0.5); `res_10pct` 1.42 now vs 2.68 then | reproduced from `gate_v2.json`'s own sweep; the top four `res_25pct` scores are 6.639 / 6.260 / 6.258 / 5.972 | **CONFIRMED, and worse than stated** — the selection margin is 6 % on a Monte-Carlo ratio |
| `dev_signals.npz` uncommitted; no `crps`/skill field anywhere | `git ls-files` shows only `dev_smoke_signals.npz`; zero matches for `crps`/`skill` in `gate_dev.json` | **CONFIRMED** |

Two hygiene items found in passing, neither material: `N_for_lambda_0868` hard-codes the constant
**1.751** where `λ/√(1−λ²)` at `λ = 0.868` is **1.74803**, which inflates `N*` from 340 to 342
(conservative direction, but it should be derived from `gate_v2.json`'s own
`pass_rule.lambda_att_min` rather than written as a literal); and `sd_total` (0.5360169) differs
from `hypot(σ_s, σ_n)` (0.5360437) in the fifth decimal, the arithmetic-vs-geometric-mean artefact
§E.1 already identified.

## J.2 Three downgrades

### J.2.1 §I.3's headline over-reaches its own body, and the correct claim is narrower

The section is titled *"real memory, weaker … not 'no conditional information'"*, and §I.7 says
"the §H.4 blocking question is answered in the generator's favour". The body then correctly
concedes that §7.4(b) tests *volatility* memory and that "a generator that had learned a single
unconditional within-block ARCH shape and ignored its conditioning would score the same". **Both
cannot stand.** What the ACF establishes is that the generator is **not the zero-velocity null**;
it says nothing about whether `μ̂_t` varies with `F_t`, which is what "conditional information"
means in §H.4 and what the hypothesis needs. I checked every other channel in the run for
independent evidence of `F_t`-dependence and there is none:

- `sd(a_t) = 0.3554` is not evidence — §G.3 already established that the reference measure is
  scaled by `σ̂_t`, so the zero-velocity null has a varying `a_t` all by itself (its `a_t`
  correlates 0.43 with the ex-post realised ratio). §H.3.2's null model for `a_t` in fact has
  `sd = 0.568`, *larger* than the generator's.
- `sd(s_loc) = 0.1379` is not evidence either. With `N = 256` the Monte-Carlo error on
  `mean(μ̂)/sd(ν)` is ≈ `a_t/√N` ≈ 0.061, so ~20 % of `s_loc`'s variance is pure sampling noise,
  and the remainder would still vary through `σ̂_t` for an unconditional generator.
- The DIR P1 statistics are all insignificant, and `val_S = 1.665` has no reference-measure
  baseline to be compared against.

**Corrected statement: half of §H.4's question is answered (the generator is not the reference
measure), and the half that bears on the hypothesis is untouched.** §I.3 says this in its
penultimate paragraph; the section heading, the scoreboard and §I.7 do not, and the ROADMAP entry
now states the narrower version. This makes §7.4(d4) the single highest-value outstanding item,
above the capacity ladder — it is CPU-cheap and it has been specified twice without being built.

### J.2.2 The "~2 % model error" in §I.1 point 2 is not a sound decomposition

§I.1 reads the attained 0.9788 against A2's analytic 0.997 and calls the 1.8 % gap "the model's
own error". But the run's *own* measured discretisation drift between 1× and 4× steps is **4.10 %**,
an order of magnitude larger than the ~0.3 % A2's table implies for Heun-8. Extrapolating the
gate's full-sample dispersion by that drift puts the converged model at **≈ 1.019**, i.e. ~2 %
*over*-dispersed, not 2 % under. So the 1.8 % gap is a near-cancellation of a ~4 % discretisation
deficit against a ~2 % model overshoot, and it should not be reported as a residual of either.
Two further reasons to treat the 4.10 % as unresolved: the two legs are drawn with **independent**
base samples (§G.7 item 5), and its sign has **flipped** relative to §F.2's Heun-8-vs-Heun-32
measurement of −3.3 %. §I.1's "residual discretisation bias is in the same direction as the
original bug" is therefore not established. **The fix is §I.7 item 6 (common random numbers) and it
is minutes of work; the calibration verdict itself is unaffected**, since 0.979 and 1.019 both sit
comfortably inside the [0.75, 1.33] band.

### J.2.3 Two numeric statements in §I.3 are imprecise, one in each direction

- "the sim/real excess ratio is **0.52–0.70** at nine of the ten lags" — §I.3's own table shows
  **0.4541** at lag 7. The correct range is **0.45–0.70**; the mean 0.598 is right. Using the
  all-windows simulated estimate instead of the gated 4,054-window one the range is 0.47–0.74 with
  mean 0.590, and against the eval-window real leg the mean is 0.560. **The "~0.6× amplitude"
  characterisation is robust across every combination; the tightness claim is not.**
- "even then lags 1, 2 and 5 remain outside at −5.1, −3.4 and −2.1" — those are the lags exceeding
  **two** half-widths after the √(4054/1536) inflation. The lags still *outside the interval*
  (|dev| > 1) are **1, 2, 3, 4, 5, 7 and 8** — seven of ten. §I.3 understates the robustness of its
  own conclusion.

## J.3 One framing correction and three additions

### J.3.1 §I.4 item 4 contradicts §I's own preamble on the MAG estimator

The preamble says "every MAG conclusion carries [the bins 16 → 12 re-selection] as a caveat"; §I.4
item 4 says the run "is now measured on a properly-configured `s_mag` … which removes §D.5's
caveat". It does not. `(12, 0.5)` has relative bias −0.238 at `s₂ = 1.4` against `(16, 0.5)`'s
−0.027 — better than the rejected `(8, 0.25)`'s −0.40, but still 9× the frozen pair's. One
mis-configuration was replaced by a milder one. The preamble is right and §I.4 item 4 should be
struck.

### J.3.2 A second, independent caution on `N`, not in §I.2

The freshly regenerated `gate_v2.json`'s own Gaussian toy — the configuration where the entropic
map is *analytically* known — reports `σ_s = 0.2737`, `σ_n = 0.3790`, **λ = 0.5854**, implying
`N ≈ 1,506` for the same criterion. It is a different estimand and does not transfer directly, but
§E.4's lesson was precisely that the toy's V2c failure was dismissed once and should not have been.
**It argues for running §I.7 item 4's `N ∈ {256, 512, 1024}` sweep before committing to 512, which
is what §I.2 already recommends** — but it means the risk is not only in the exponent, as §I.2's
point 2 frames it; it is in the level.

### J.3.3 §I.4's arm-D finding should be a hypothesis, not "a new, actionable finding"

The mechanism is right and the consequence §I.4 draws from it is the important part: a baseline
that leaves momentum on the table makes §7.6 clause 3 easier to clear for a reason unrelated to
transport, so **the L3 guard is only as strong as arm D's fit**. But `t = +2.155` is the best of
six statistics on a selection-contaminated ~4-month tail, it does not reach the design's own
|t| ≥ 2.4977, and §D.4's reason 2 — the serial-dependence rescale that turned run 1's −2.03 into
−1.95 — was not applied to it (the CONTROL_ONLY moment's own ACF is not reported, so it cannot be).
It is also indistinguishable from "there is 60-minute momentum in this one regime draw". **Treat it
as a second, independent reason to run the capacity ladder, which sizes D as well as S — which is
exactly what §I.4 concludes — but not as a measured defect in arm D.** Relatedly, the ablation
ordering S⁻ (1.65) > S (1.47) > S_shape (1.11) corresponds to |ρ| differences of 0.005–0.012 where
SE(ρ) ≈ 0.018, i.e. 0.3–0.7 SE on three highly correlated regressors: **uninformative**, rather
than "bearish, inside the noise".

### J.3.4 Two nearly free experiments should precede the 12 GPU-h capacity ladder

§I.3 identifies the right fork — under-fitting (the ladder is the lever) versus structural to
marginal-velocity flow matching (needs a design change) — but sends the expensive instrument at it
first. Two cheaper discriminators exist and neither is in §I.7's list:

1. **Re-measure §7.4(b) at 4× ODE steps.** The calibration block already draws those paths for
   `pass_ode`; computing `acf_windowed` on them costs nothing. If the amplitude deficit shrinks
   with step count, it is discretisation truncating fine structure — the same signature that
   identified the dispersion bug — and the fix is 8 → 32 steps, not 18 training runs.
2. **Checkpoint the ACF amplitude at 10 / 20 / 40 epochs** in a single training run. Rising with
   epochs ⟹ under-fitting, and the ladder is then the right next spend. Flat ⟹ the structural
   explanation is leading and the ladder will not close it.

## J.4 Verdict and recommendation

**CONFIRMED overall; §I.3's headline DOWNGRADED to "not the zero-velocity null, conditionality
untested"; §I.1's model-error decomposition DOWNGRADED to unresolved; §I.4 item 4's "removes the
caveat" WITHDRAWN.**

**My own recommendation is FIX-FIRST / NO-GO, the same as §I.7, and the split between cheap and
substantial is:**

- **Cheap, worth doing immediately, no user input needed:** §7.4(d4) (CRPS skill — the
  highest-value item in the queue, and it is CPU-only); the 4×-steps ACF re-measurement and the
  epoch-checkpoint ACF (J.3.4); common random numbers on `pass_ode`; the V2b selection fix and the
  `gate_v2.json` verdict-block resolution; committing `dev_signals.npz`; the `1.751` literal. All
  of it is under a GPU-hour in total and most of it is CPU.
- **Substantial, and worth pausing on:** the **A6 control-set decision** is a *commissioning*
  decision — it changes what the DIR family estimates, and options (a)/(b)/(c) are not
  interchangeable. It has been deferred through three sections and it determines the meaning of
  every downstream number, including the `N` chosen from V2c. It should be put to the user rather
  than taken unilaterally.
- **Substantial, genuinely open, and the single decisive experiment:** the **capacity ladder** —
  but only after J.3.4's two cheap discriminators, which may make it unnecessary or may make it the
  obvious next spend. If neither the ladder nor the step count closes the ~0.6 amplitude gap, the
  explanation is structural to marginal-velocity flow matching and the response is a new modelling
  pass, not a parameter.

**No tolerance band on §7.4(b) may be written now** — §I.3 is right, and the reason is worth
restating: it would be written after seeing a 1/10, which is the exact move §E.2 and §F.3
pre-committed against.

---

# K. §7.4(d4) built, the V2b selection rule rewritten, and common random numbers on §7.4(d3) (2026-08-11, code only)

**This section is a changelog, not a measurement.** It implements the first three items of §J.4's
"cheap, worth doing immediately" list. No GPU run was made, no real data was loaded, and **no
number in this section is a property of the generator** — every figure quoted below comes from a
unit test on synthetic inputs, and is here only to show that the instruments have the power and
the size behaviour they claim. The real read-out happens on the next RunPod run.

Code: `research/problem8_synthetic_transport/p8_skill.py` (new), `p8_gate_run.py`, `p8_gen.py`,
`p8_gate_v2.py`, `p8_transport.py`. Spec: `design.md` amendments **A7** (the §7.4(d4) criterion)
and **A8** (the V2b selection rule and the reproducibility of the draw).

## K.1 §7.4(d4) — the CRPS skill criterion, and the one design choice that decides what it means

§G.3 specified it, §H.4 called it load-bearing, §J.2.1 called it "the single highest-value
outstanding item, above the capacity ladder". It is now built as `p8_skill.py` and wired into
`cmd_dev`, which gains `res["skill_d4"]` and `res["calibration"]["pass_skill_d4"]`. It costs no
extra sampling: it scores the draw §7.4(d) already takes, on the held-out dev tail, on the CPU.

### K.1.1 The reference family — this is the whole design

The criterion is a skill score `1 − CRPS(model)/CRPS(reference)`. **Everything depends on the
reference**, because §J.2.1's finding is precisely that the existing checks cannot separate "real
conditional information" from "the free lunch the reference measure already hands the model". Five
references are computed, all `F_t`-measurable, all conditionally uninformative:

| | law | what it is | role |
|---|---|---|---|
| **R1** | `N(0, σ̂_t√60)` | the flow's own reference measure — the zero-velocity generator's output law | **binding**; §G.3's literal pre-registration |
| **R2** | `ν_t` | design §4's trailing empirical law of the K = 128 completed blocks | reported |
| **R3** | `σ̂_t√60 · W` | `W` = the pooled standardised outcome law of the **training region**; i.e. the zero-velocity null upgraded with the correct pooled *shape* | **binding, PRIMARY** |
| **R4** | `m̂_t + σ̂_t√60 · W` | R3 with the generator's own predicted location | reported |
| **R5** | `m̂_t + ŝ_t · W` | R3 with the generator's own location **and** scale | reported |

**Why R3 and not R1 is the primary.** §G.3's own text is the argument: give the
conditionally-uninformative model "the correct pooled *shape*" and it scores a clean sweep of
§7.4(d). The same is true of a skill score against R1 — a generator that learned only the
unconditional fat tail, and nothing conditional at all, beats a Gaussian at the same scale and
would pass. The pooled standardised shape is *free* in exactly the sense σ̂_t is free: it is
estimable from the training data with no conditioning whatsoever. R3 charges the model for both
freebies and asks what is left. R1 is kept as a second binding comparison because it is the
literal pre-registration and dropping it would be a weakening; **the choice to make the harder
reference primary is made here, before the criterion has ever been computed**, which is the same
direction (and the same discipline) as §7.4(b)'s pre-registration in §7.4 item 2.

`W` is estimated on the training region only. Every atom is a return realised strictly before the
first event it scores, so the reference is out-of-sample in the same sense the weights are, and
regime drift between train and eval works *against* the reference, i.e. in the conservative
direction for a criterion the model must beat.

### K.1.2 Why the directional component is reported and not binding

R4-over-R3 isolates the location content — the half of §H.4 the DIR family actually needs, and the
half §J.2.1 says is untouched. It is **not** a pass criterion, for a reason that would otherwise
be a circularity: at the design's own detectable effect size (`ρ ≈ 0.025–0.03`) a location-only
CRPS gain is `≈ ρ²/2 ≈ 5e−4`, and its test statistic is to first order the same `ρ√n` the primary
P1 regression computes. **Making it binding would gate the fidelity check on the effect under
test — the gate would pass only when the hypothesis is already true.** It is reported with its own
bootstrap CI, under a pre-registered interpretation rule written into `p8_skill.py` and into the
JSON's `interpretation` field:

> a (d4) pass carried entirely by dispersion certifies conditional information in the **MAG**
> direction only; the DIR family's premise — that `μ̂_t`'s *location* moves with `F_t` — remains
> untested, and it may not be reported as answering §H.4.

That rule is the point of the decomposition: R5-over-R4 is dispersion content and model-over-R5 is
conditional shape content, so a pass can always be attributed rather than merely announced.

### K.1.3 Estimator and inference choices, each with a reason

* **Fair (unbiased) ensemble CRPS for the model**, plug-in for `ν_t`, closed form for the
  Gaussian, and the affine identity `CRPS(aF+b, ay+b) = a·CRPS(F, y)` for R3/R4/R5 (one sorted
  atom array, `O(E log n)`). The plug-in form scores the finite 256-atom cloud rather than the law
  it approximates and is penalised by `E|X−X′|/(2N)`; using it would hand the references a
  spurious edge **and** make the criterion's strictness a function of `n_paths` — the exact
  coupling §G.6 had to remove from §7.4(b). The plug-in skill is reported alongside so the size of
  the correction is always visible. `ν_t` keeps the plug-in form because design §4 declares it
  *data*, not a sample of something larger, so its CRPS is exact rather than estimated.
* **CRPS, not log score.** A log score needs a density; from 256 draws that means a KDE, whose
  bandwidth is a free parameter that would sit between the model and the verdict, and whose score
  is unbounded on a 15-kurtosis target. CRPS is proper, bounded in influence, and closed-form on
  the reference side.
* **Moving-block bootstrap over events**, block length **24** (one day of hourly events), frozen;
  `{1, 6, 24, 72}` all reported so the sensitivity is visible and cannot be chosen afterwards. The
  events are consecutive blocks and CRPS differences inherit volatility clustering, so the iid
  bootstrap is anti-conservative — the unit test measures the block bootstrap's SE at 2.6× the iid
  one on an AR(0.9) nuisance. A Diebold–Mariano statistic with a Bartlett HAC variance at 10 lags
  is reported as a parametric cross-check.
* **Pass rule**: both binding comparisons positive **and** their block-24 bootstrap lower bound
  above zero. A failure fires **§7.6(iv)** — INCONCLUSIVE, "the hypothesis was not tested" — like
  the rest of §7.4. It is *not* evidence against H0.

### K.1.4 The power check, and how to read the rerun

`p8_skill.py`'s self-test runs the whole block end to end on a synthetic market whose conditional
mean genuinely moves, and on a zero-velocity generator whose output law **is** the reference
measure — the model that sweeps every other §7.4 criterion (§G.3). On that toy:

| generator | skill vs R3 | skill vs R1 | location component | (d4) |
|---|---|---|---|---|
| zero-velocity null | **−0.31 %** | −0.13 % | — | **FAIL** |
| knows the conditional location | **+4.16 %** | — | **+3.78 %** | **PASS** |

The null scores *negative* against R3 — the shape-matched reference beats it — which is the
discrimination §J.2.1 says nothing else in the suite can make. Size is checked separately: a
256-member ensemble drawn from the reference law itself scores −0.019 % with a CI of
[−0.25 %, +0.22 %], i.e. the fair estimator is not quietly buying the model an edge.

**Four outcomes and what each licenses on the real run:**

1. **Pass on both binding references, location component significant.** `μ̂_t` carries conditional
   information including a directional part; §H.4 is answered in the generator's favour, this time
   on the half that matters. This is also the case where §7.5's "too good to be true" reflex should
   be checked: a large location skill at 60 minutes is not expected.
2. **Pass, location CI straddling zero.** The most likely good outcome, and it is *not* a failure:
   at ρ ≈ 0.03 the location test has roughly the power of P1 itself. §7.4(d4) is cleared, the
   MAG-direction conditionality is established, and the DIR premise remains open — the
   interpretation rule above applies verbatim.
3. **Fail against R3, pass against R1.** The generator has learned the marginal shape and the
   trailing scale and little else. This is §J.2.1's "reproduces the marginal law" branch, now
   *distinguishable*, and it makes the capacity ladder the obvious next spend rather than a guess.
4. **Fail against both.** `μ̂_t` is worse than the law the flow starts from. That is a generator
   defect at a level no ablation can repair, and it should be read together with §7.4(b)'s
   amplitude deficit as one finding, not two.

## K.2 V2b — the selection is constrained, its instability is now measured, and the probable cause is the card

### K.2.1 What was actually wrong — three defects, and a fourth found on the way

§J.1 confirmed the instability and sharpened it: the same code with the same hard-coded seeds
selected `(16, 0.5)` in one run and `(12, 0.5)` in the next, on a **6 % margin** in `res_25pct`,
with a relative bias of **−0.238** against `(16, 0.5)`'s **−0.027**. Four separate things
contributed, and all four are fixed:

1. **The statistics were single-draw.** `res_25pct` is a ratio whose denominator is an sd
   estimated from 48 replications, so it carries ~10 % Monte-Carlo error on its own; a 6 % margin
   is noise. Every cell is now evaluated at **4 independent seed blocks**, the rule reads the
   seed-mean, and the seed-level SE is recorded so the rule has a measured uncertainty to reason
   with instead of a point estimate.
2. **The rule ignored the criterion the gate then graded it against.** §7.2's V2b pass rule is
   "at the SELECTED bin count the nested solver reproduces the analytic `AW_2²` to within 5 %".
   Selecting on `argmax res_25pct` alone let the gate pick a configuration that its own verdict
   block then failed — **this is most of the answer to §J's "four flags read false without a
   clear explanation"**. Selection is now *constrained* by that tolerance and optimises resolution
   only inside the admissible set; if nothing is admissible at 5 % the tolerance widens along a
   frozen ladder (5 % → 10 % → 20 %) and the output records `bias_tolerance_used` and
   `degraded = true`, never silently.
3. **Near-ties were broken by noise.** Candidates within **1 SE of the difference** from the best
   are treated as statistically tied; the tie is broken toward the **lower absolute bias**, then
   toward the lower seed-to-seed spread, then the coarser grid. "Prefer the more stable option
   among near-tied candidates" is stated in code before the numbers exist.
4. **(found while fixing the above) `aw_rate` and `aw_monotonicity` ran at `sigma = 0.0`
   regardless of the selected smoothing width.** `V2b_bias_pass` and `V2b_monotone_pass` were
   therefore *grading an estimator that was not the frozen one* — both runs selected `sigma = 0.5`.
   It shows up directly in the committed JSON: the rate row at `N = 256` reports `rel_bias =
   −0.281` for bins = 12 while the sweep's own cells report `−0.152` at `(12, 0.0)` and `−0.238` at
   `(12, 0.5)`. Three sources of disagreement (smoothing width, `reps` 24 vs 48, different seed),
   one of which is a genuine configuration mismatch of exactly the kind amendment **A1** exists to
   forbid. `sigma` is now a required argument on both functions.

### K.2.2 Why the re-run moved at all — the leading explanation is the GPU, not the estimator

This was worth chasing, because "the selection is inherently unstable" and "the selection is
reproducible but was run on two different machines" call for different fixes. The evidence:

* **The numerical path is byte-identical between the two runs.** `git diff 7ae554b 2c1b374 --
  p8_gate_v2.py` touches only two `TR.s_dir` unpacking lines in the *V2a* helpers; `aw_run`,
  `resolution`, `bin_sweep` and `aw2_smoothed`'s recursion are unchanged, and
  `native/nested_ot.cu` has not been modified since `edd44f7`.
* **The seeds are hard-coded constants**, `seed = 100 + 7B + 100σ`, not clock- or state-derived.
* **The kernel is deterministic**: no atomics, a fixed 128-thread block reduction, one launch per
  time step.
* **The two runs were on different cards.** `results/v2.log` (run 1) carries a
  `D:\market-dynamics-research\...` traceback path — the local GTX 1650 — while `gate_v2.json` was
  regenerated during the RunPod session of §I.
* **`torch.randn(..., device="cuda")` is not portable across cards.** It assigns Philox
  sub-sequences to threads of a launch grid whose block count is capped at
  `multi_processor_count × (max_threads_per_SM / 256)`, so element `k` of a large draw comes from a
  different sub-sequence when the SM count changes. Verified locally: the element → value map is a
  function of the grid and not of `numel` (two draws whose grids are both at the cap share their
  full prefix), and the cap here is **56 blocks / stride 14,336** on 14 SMs, against 4–10× that on
  a datacentre card. Every draw in this sweep is ~7·10⁵ elements, i.e. almost entirely beyond the
  first stride — so on a different card, the same seed is a **different sample**.

**Stated honestly: this cannot be demonstrated from a single-GPU machine, so it is the leading
explanation and not a proven one.** The fix does not depend on which explanation is right: all base
noise in `p8_gate_v2.py` and the Larsson–Park–Wiesel smoothing draw in `p8_transport.aw2_smoothed`
are now drawn on the **CPU** and copied to the device, `gate_v2.json` gains an `_env` stamp (GPU
name, SM count, torch/CUDA/platform) and a `_noise_sha256` checksum of every draw. The next run
settles it: same checksum and same numbers ⇒ it was the RNG; same checksum and different numbers ⇒
the kernel is non-deterministic and that is a different bug, findable because the input is now
pinned. `gate_v2.json` previously carried **no provenance at all**, which is why §J could only
infer.

### K.2.3 The instability is now measured in every run, not argued about

Two probes are computed from the seed blocks that already exist, at zero extra cost:

* **leave-one-seed-out re-selection** under the new rule → `selection_stable`,
  `distinct_winners_new_rule`;
* **the old rule scored per seed** — `argmax res_25pct`, one seed, no bias screen —
  → `distinct_winners_naive_rule` and the range of `rel_bias_at_1p4` it would have accepted. This
  is the direct estimate of how often the pre-A8 procedure changes its mind across independent
  draws on the *same* machine, and it turns §J.1's two-run anecdote into a statistic.

Both are reported as informational verdict flags (`V2b_selection_stable`,
`V2b_selection_not_degraded`) and are deliberately **excluded** from the aggregate
`V2_pass_pending_real_v2c`: they describe the health of the selection procedure, not of the
estimator, and conflating the two is what made the old verdict block unreadable.

### K.2.4 The verdict block now explains itself

Each flag carries `value`, `threshold`, `op`, `binding`, `what` and a pre-registered
`consequence` string naming which §7.6 trigger a failure fires and what would clear it; the
aggregate is computed from an explicit list of binding flags; failures are printed with their
consequence. §J's complaint — "four flags read false without a clear explanation of why an
unstable/borderline selection is being accepted" — is answered structurally: it is no longer
possible for `gate_v2.json` to record a false flag with nothing attached.

On the **committed** numbers (a unit test on §J.1's own reported figures, **not** a re-run): with
`(12, 0.5)` at bias −0.238 and `(16, 0.5)` at −0.027, the 5 % screen removes `(12, 0.5)` outright
and the rule selects **`(16, 0.5)`** — the pair the first run selected and the pair every §D.5/A1
argument was written about. The unit test also checks the rule does *not* over-correct: a candidate
that is better by a decisive margin still wins despite a slightly larger (admissible) bias.

**Cost**: the sweep is 4× (four seed blocks), i.e. roughly 10 GPU-minutes rather than 2–3; nothing
else in V2 changes.

## K.3 §7.4(d3) — common random numbers

**What was wrong** (§G.7 item 5, §J.2.2). The 1× leg reused the main sampling draw from the
stateful generator `ga`, while the 4× leg re-seeded a *fresh* generator at 1000 **inside every
chunk**. The two legs were therefore independent draws (and the 4× leg reused one draw across all
four chunks), so the measured drift carried a sampling term unrelated to the step count. That is
why §I's **+4.10 %** could not be reconciled with §F.2's **−3.3 %** Heun-8-vs-Heun-32 measurement,
and why §J.2.2 had to leave both the magnitude and the *sign* unresolved — and, through §I.1's
decomposition, why "the model's own error is ~2 %" could not be sustained either.

**The fix.** `GenS.sample` gains an optional `base` argument, so the reference-measure draw can be
supplied instead of sampled. `cmd_dev` draws one base tensor per chunk and integrates it at both
step counts. The sampler is then a deterministic map and the comparison is **paired per event**;
the only thing that varies is `steps`. Cost: one extra 1× sample over four chunks, ≈ 0.1 % of the
run's sampling.

**Reported.** `ode_common_random_numbers`, `ode_n_events`, and — newly meaningful, because the
pairing did not exist before — `ode_drift_paired_mean`, `ode_drift_paired_sd` and a bootstrap
`ode_drift_paired_ci` over events. The headline `ode_relative_drift` keeps its old definition
(aggregate 4× dispersion over aggregate 1×) so §I/§J's arithmetic stays directly comparable, and
`pass_ode` still reads it: **the criterion has not changed, only the noise on its estimator.**

`p8_gen.test_crn` checks the plumbing on CPU: with a zero velocity field the sampler returns
`from_ref(base)` exactly at *any* step count (which is also §G.3's observation that a
zero-velocity generator has no step dependence), a repeat call with the same base reproduces
bit-for-bit, and on a mildly non-identity field two independent draws differ by 31 where the 1×/4×
difference is 7.9e−6 — a factor of 4·10⁶. On the real run that nuisance is averaged over
256 × 256 paths and is far smaller, but it is not zero, and it was the whole of the unexplained
sign flip.

**One nearly-free addition, §J.3.4 item 1.** Because both legs now exist as paired path tensors,
the `|per-minute increment|` ACF is computed on *the same paths* at both step counts and reported
as `fidelity.acf_ode_paired` — **reported, never a criterion**. It is the cheap discriminator §J.3.4
asked for: if the §7.4(b) amplitude deficit shrinks at 4× steps, it is discretisation truncating
fine structure (the same signature that identified the dispersion bug) and the fix is 8 → 32 steps;
if it is flat, the structural explanation leads and the capacity ladder is the next spend. Making
it *paired* is strictly better than §J.3.4 envisaged, since the two ACFs then differ by nothing
except the step count.

## K.4 What this does not do

* **The A6 control-set decision is still open**, and it is still a commissioning question for the
  user, not a fix (§J.4). Nothing here touches it.
* **The capacity ladder is still the decisive experiment**, and §J.3.4 item 2 (checkpointing the
  ACF amplitude at 10/20/40 epochs) is **not** built — it needs a training-loop hook rather than a
  read-out, and it should be decided together with the ladder.
* `dev_signals.npz` is still uncommitted; it now also carries the seven per-event CRPS series and
  `mu_mean` / `mu_sd`, so committing it after the rerun makes §7.4(d4) independently re-derivable.
* `N_for_lambda_0868` still writes `1.74803` as a literal rather than deriving it from
  `gate_v2.json`'s own `pass_rule.lambda_att_min` (§J.1's second hygiene item; the *value* is
  correct as of `6bb2cc9`).
* **Nothing here changes any verdict.** §J.4's FIX-FIRST / NO-GO stands; what changes is that the
  next dev-scale run can answer a question the previous two could not.

---

# L. Third dev-scale rerun — §7.4(d4) measured for the first time (2026-08-11)

**This interprets `results/gate_dev.json` at commit `097313b`**: the §K configuration
(§7.4(d4) CRPS skill built, the A8 V2b selection rule active, common random numbers on
§7.4(d3)), `mid` rung, 40 epochs, stride 15, 51,813 anchors, 3,000 evaluation events,
`N = 256`, Brownian reference, Heun-8, on a **third, fresh RunPod pod** (log
`gate_dev_run3.log`, 07:27:17 → 07:35:45, **8.5 minutes**; training 2.8 min against run 2's
4.6 min, so the card is not the same one either). Overall `pass = false`.

| block | run 2 (§I) | run 3 (this) | verdict |
|---|---|---|---|
| `calibration.pass` | true (disp 0.979, cov90 0.895, ODE drift 4.10 %) | **true** (disp 0.976, cov90 0.896, cov50 0.546, **paired** ODE drift 2.85 %) | **PASS** |
| **`skill_d4.pass`** | *(criterion did not exist)* | **true** — both binding comparisons clear | **PASS** |
| `skill_d4.directional_component_significant` | — | **false** — location skill **−0.572 %**, CI [−1.052, −0.137] | see §L.1 |
| `v2c_real_s_dir.pass` (⊥, binding) | false, λ⊥ 0.8349 | **false**, λ⊥ **0.7997**, `N*` 442 | **FAIL by 7.9 %** |
| `v2c_real_s_dir.pass_raw` | false, λ 0.8570 | **false**, λ **0.8220** | **FAIL by 5.3 %** |
| `v2c_real_s_shape.pass` | true, λ⊥ 0.9458, `N*` 93 | **true**, λ⊥ 0.9279, `N*` 127 | **PASS** |
| `v2c_real_s_mag.pass` | true, λ⊥ 0.9865 | **true**, λ⊥ 0.9913, `N*` 14 | **PASS** (new estimator, §L.5) |
| `fidelity.pass` | false, 1/10 lags | **false, 1/10 lags** (lag 9 only), legs agree | **FAIL** |
| `neff` triggers | pass | pass | **PASS** |
| dev P1, DIR:S_vs_D | t = **−1.47** | t = **+0.16** | sign flipped (§L.6) |

Every number below was re-derived by hand from the raw JSON; where an inference goes beyond
the JSON it is labelled as such and the arithmetic is given so it can be checked or refuted.

---

## L.1 Is `skill_d4` being read correctly? Yes as to the rule; no as to the gloss

### L.1.1 The pipeline followed A7's pre-registered rule exactly

`p8_skill.d4_report` sets `directional_component_significant = (loc.skill > 0 and loc.ci.lo > 0)`
and, when the binding pair passes without that flag, emits the A7 interpretation string
verbatim. Design §7.4(d4)/A7 says: *"a (d4) pass not accompanied by a positive location
component certifies conditional information in the MAG direction only and may not be reported
as establishing the DIR family's premise."* A **negative** location component is "not
accompanied by a positive" one, so the routing is correct and the `interpretation` field is
compliant. **The pipeline did not over-claim and did not silently promote a MAG result into a
DIR one.** That is the thing A7 was written to prevent and it worked.

### L.1.2 …but the observed pattern is a **fifth** outcome §K.1.4 did not enumerate

§K.1.4 pre-registered four: (1) pass + significant location; (2) pass + location CI straddling
zero — *"the most likely good outcome… the DIR premise remains open"*; (3) fail R3 / pass R1;
(4) fail both. What happened is **pass on both binding references with the location CI
excluding zero from below at every block length** (`p_le_zero` = 0.991 / 0.990 / 0.995 / 0.995
at blocks 1/6/24/72; DM `t` = −2.31). That is not outcome 2. The pipeline mapped it onto
outcome 2's *rule*, which is right, but §K.1.4's *narrative* for outcome 2 ("remains open,
untested") is not the right description of a point estimate that is significantly negative.
**Section L records the fifth outcome and what it licenses, since K.1.4 could not.**

### L.1.3 The decomposition, and what is actually established

The three reported components compose exactly multiplicatively into the binding one
(verified: `(1+0.005716)(1−0.009952)(1−0.003593) = 0.992130`, and
`1 − 0.992130 = 0.0078697` = the reported primary skill to 7 s.f.):

| channel | comparison | skill | 95 % CI | DM `t` | what it is |
|---|---|---|---|---|---|
| **location** | R4 ÷ R3 | **−0.572 %** | [−1.052, −0.137] | −2.31 | the generator's own `m̂_t` substituted into the shape reference |
| **scale** | R5 ÷ R4 | **+0.995 %** | [+0.620, +1.391] | **+5.00** | the generator's `ŝ_t` beating the *free* trailing scale `σ̂_t√60` |
| **residual shape** | model ÷ R5 | **+0.359 %** | [+0.193, +0.533] | +3.79 | the model's own shape beating `W`'s |
| **= primary (binding)** | model ÷ R3 | **+0.787 %** | [+0.215, +1.305] | +2.66 | |
| second binding | model ÷ R1 | +1.854 % | [+1.248, +2.429] | +5.90 | |
| *(context)* | R3 ÷ R1 | **+1.087 %** | [+0.854, +1.338] | +8.70 | the **free** unconditional fat tail |

Read the last row first. Of the +1.854 % the model scores against the flow's own reference
measure, **1.087 pp — 59 % of it — is nothing but having the right unconditional fat tail**,
which R3 charges for and R1 does not. This is exactly what §K.1.1 built R3 to expose, and it is
the reason the headline should always be quoted as the **+0.787 %** primary, never the
+1.854 %.

**So the precise, defensible characterisation is narrower than "conditional information in
MAG":**

- **Conditional SCALE information is established, decisively.** R5-over-R4 is +0.995 % at
  DM `t` = 5.00 with `p_le_zero = 0.0` at every block length. The reference it beats is already
  scaled by `σ̂_t√60`, so this is scale skill *beyond* the trailing-volatility freebie. This is
  the first unambiguously positive conditional-content result in the whole of problem 8.
- **The "residual shape" +0.359 % is NOT established as conditional.** `W` is estimated on the
  training region and has `atom_kurtosis = 43.71`, while the eval window's realised standardised
  kurtosis is `kurt_real = 12.75`. Every reference R3/R4/R5 inherits that shape. A model whose
  unconditional tail happens to suit the eval window better than the train-region `W` scores on
  this channel with **zero** conditional content. §K.1.1 asserts that train→eval drift "works
  against the reference, i.e. in the conservative direction"; that is backwards — handicapping
  the reference makes the model's pass **easier**, not harder. The claim should be withdrawn and
  the 0.359 pp treated as shape skill of unknown conditionality.
- **Therefore the pass is carried by the scale channel and by a confounded shape channel**, and
  "conditional information exists, but only in volatility/magnitude" is right in direction and
  imprecise in detail: it is *conditional scale*, plus a shape term that may be unconditional.

### L.1.4 Three reasons the location result is **weaker** evidence against DIR than it looks

**(a) A negative location component is the expected signature of a location estimate that is
noisy and uninformative — not of one that is anti-informative.** Substituting any independent
zero-mean shift into an otherwise-correct reference raises CRPS. So the sign carries no
directional information by itself.

**(b) The observed penalty is only about half of what a *fully* uninformative location of the
observed magnitude would cost — which points to `m̂_t` being partially informative.**
`generator_law` reports `mu_mean_sd = 9.474e−4` (the sd across events of `m̂_t`) and
`mu_sd_mean = 6.415e−3` (the mean predictive scale), i.e. a relative shift of `u = 0.1477`.
Simulating an *independent* shift of that size into an ideal ensemble forecast gives an expected
CRPS penalty of **+1.08 %** (Gaussian forecast and outcome), **+1.21 %** (Gaussian forecast,
`t4.6` outcome) and **+1.35 %** (`F ~ t4.15`, `y ~ t4.6`, matched to the observed kurtoses
43.7 / 12.75). Observed: **+0.572 %**. Writing the first-order expansion
`ΔCRPS ∝ E[m̂²] − 2E[m̂·μ]` with `μ` the true conditional mean, an observed penalty `p` against a
pure-noise penalty `P` implies `β := E[m̂μ]/E[m̂²] = (P − p)/(2P)` = **0.24–0.29**, and an
optimally shrunk location would have scored `β²P` = **+0.06 % to +0.12 %**, i.e. a *raw*
`ρ(m̂_t, Y) ≈ 0.035–0.048`. Two of the
approximations are conservative (Jensen on a convex penalty if `m̂_t/ŝ_t` varies across events;
and ~**17.9 %** of `Var(m̂_t)` is pure Monte-Carlo error at `N = 256`, since
`mu_sd_mean/√256 = 4.01e−4` against `mu_mean_sd = 9.47e−4`, which inflates `P` relative to the
informative part). **This is an inference from an assumed sensitivity coefficient, not a
measurement, and it is flagged as such** — but it says the location channel is more likely
"small raw content swamped by its own estimation noise" than "no content".
- It is **directly and freely testable** and the test is not in the output: regress `Y_{t+h}` on
  `mu_mean` (both are in `dev_signals.npz`), and re-score R4 with a shrunk location `λ·m̂_t` over
  `λ ∈ [0,1]`. That converts an inference into a number at zero GPU cost. `dev_signals.npz` is
  **still uncommitted** (asked for at §D.7, §E.5, §G.8, §I.6.3, §K.4 — five sections).
- The reading that reconciles it with everything else in the run: if `m̂_t` tracks what arm D
  already forecasts, then `ρ(m̂_t, Y) > 0` while `ρ(m̂_t, Y − f^D)` ≤ 0 — which is precisely what
  `DIR:Sminus_vs_D` shows (`ρ_raw = −0.055`, `ρ_partial = −0.046`). **That is the L3 failure
  mode — "simulating reproduces what forecasting already knows" — not the L1/L2 one.**

**(c) The location comparison is a *marginal* test and is ~4× too coarse for `ρ_floor`, at dev
scale and at full scale.** R4-vs-R3 asks whether `μ̂_t`'s location moves informatively with `F_t`
**at all**; the hypothesis (§2.1 L2/L3) asks whether it does so *incrementally over arm D*. The
first is necessary-ish for the second but nowhere near sufficient, and §K.1.2's own mapping
`skill ≈ ρ²/2` gives the resolution: SE = 0.00241, so a 2-SE detectable location skill is
0.00482 ⟹ `ρ ≈ 0.098`, against `ρ_floor = 0.025` (skill 3.1e−4, i.e. 0.13 SE). Even at the full
protocol's pooled `n_eff ≈ 24k` the SE falls only by √8 and the resolvable `ρ` is ≈ 0.058 —
**still 2.3× above `ρ_floor`**. So the location decomposition can never certify the *absence* of
a design-relevant directional effect. A7 was right to make it non-binding; §L.2 is where that
bites.

### L.1.5 One estimator sensitivity that must travel with the headline

`model_plugin_vs_marginal_shape` = **+0.394 %, CI [−0.175, +0.910], `p_le_zero` = 0.094** — i.e.
under the plug-in ensemble CRPS the **primary binding comparison would not pass**. The fair
(unbiased) estimator is the correct one, the argument is sound (the plug-in penalises a finite
256-atom cloud against a 14,392-atom reference), and §K.1.3 pre-registered it before any number
existed — so **the pass stands**. But roughly half of the +0.787 % is the
`E|X−X′|/(2N)` correction, and that should be stated whenever the primary skill is quoted. The
second binding comparison is robust to the choice (plug-in vs R1 = +1.47 %).

---

## L.2 What this decides for the original hypothesis — DIR and MAG now diverge

### L.2.1 DIR — nothing is decided, and the reasons are structural, not squeamish

**What is now closed:** the DIR *premise* — that `μ̂_t`'s location moves informatively with
`F_t` — has been tested for the first time and returned **no positive evidence**, on the
design's own pre-registered instrument, at a generator whose calibration and conditional scale
content are both confirmed. Three dev-scale runs have now produced zero positive DIR evidence
of any kind. That is a real, cumulative, bearish update on the *prior*.

**What is not closed, and cannot be from this run:**

1. **Resolution.** §L.1.4(c): the location test resolves `ρ ≈ 0.10`; the study is built to detect
   `ρ = 0.025`. A directional effect of exactly the size the design is powered for is invisible
   here **by construction**, which is why A7 made this component non-binding in the first place.
2. **Estimand.** The **A6 control-set decision is still open** after four sections. Until it
   lands, "the DIR family" does not name a fixed statistic (`s_dir` with `[z_t]`? with
   `[z_t, a_t, a_t·z_t]`? `s_shape`?), and §I.2's bound still holds: ≥ 89 % of what V2c⊥ resolves
   is the `a_t·z_t` family, not transport.
3. **Instrument.** §7.6(i) is *further* from being cleared than at run 2 (λ⊥ 0.835 → 0.800), and
   §7.6(iv) still fires on fidelity (b). Under the design's own decision rule the only admissible
   DIR label is **INCONCLUSIVE — "the hypothesis was not tested"**, and §7.6 is explicit that
   this "is never evidence against H0".
4. **The location channel is not the only DIR channel.** `model_vs_locscale` (+0.359 %) can in
   principle contain conditional **skewness**, which is directional in a weak sense and which the
   R4-substitution test cannot see. Confounded with the train/eval shape drift (§L.1.3), so this
   is a caveat, not a claim.

**Verdict for DIR: still open scientifically; decisively unattractive as an investment.** Those
are different statements and the design (§6.3's "two pre-registered verdicts") already insists
they be kept apart.

### L.2.2 MAG — upgraded from positive control to the only channel with demonstrated content

`skill_d4` is the first positive result in problem 8 and it is entirely in the volatility
dimension. `MAG:S_vs_D` in the dev P1 also rose again (t = 1.50 → 1.94 → **2.19**, ρ = 0.042),
which is the first time it has crossed 1.96 — still uncitable for all of §D.4's reasons, but it
is the only statistic in the table moving monotonically in a consistent direction across three
independent generators.

Four cautions, all load-bearing, before anyone treats MAG as the pivot:

- **`skill_d4` is a property of the GENERATOR, not of the transport functional.** It establishes
  §H.4's question in the scale dimension. It says nothing about L2/L3 for `s^mag`, i.e. nothing
  about whether the *transport* statistic adds anything over arm D — and §I.4 item 4's bearish
  point stands: MAG is the easy family (HAR-RV beats the unconditional floor at R² = 0.342,
  DM t = +17, §3) and the transport functional has yet to show anything decisive there.
- **`s^mag`'s own estimator is the worst-instrumented object in the study** (§L.5). It fails 2 of
  4 binding V2b flags at the newly frozen pair, and the frozen smoothing width is now **σ = 0**.
- **MAG's serial-dependence haircut is still not credible** (§D.3, §I.6.6): `acf_s_mag` runs
  0.685 → 0.452 over ten lags and has not decayed, yet the haircut is capped at 1.0 and
  `n_eff_pooled_implied = 39,420`, i.e. no haircut at all on the most persistent series in the
  run.
- **A MAG-only success would not answer the commissioning question.** §2.2 designates DIR "the
  user's hypothesis. Primary" and MAG "secondary **and positive control**". "A conditional
  generative model forecasts volatility better than a trailing-scale rescaling" is true, useful
  and unsurprising; it is not the novelty claim of §3.5.

---

## L.3 Why `v2c_real_s_dir` moved backwards — the V2b fix cannot be the cause, and that is the point

**The V2b selection cannot touch `s_dir`.** `TR.s_dir` takes only `(eps, iters, coord)`; the
`(bins, σ)` pair enters `aw2_smoothed` and therefore `s_mag` alone. `eps_dir = 0.05` is identical
in both runs. §I's own preamble states this and it is correct. **So the 0.835 → 0.800 move is
not the fix hurting anything.**

**What did change is the trained generator.** Run 3 is a third fresh pod, trained ~1.6× faster
than run 2, on device-drawn CUDA noise for the *training* path (§K.2.2's fix moved the V2 sweep
and the LPW smoothing draw to the CPU, not the generator's own sampling). Per §K.2.2's own
Philox argument, the same seeds on a different card are a different sample, so run 3's weights
are a different draw from the same training procedure. The two runs are therefore two
independent generators, and the movement is a **run-to-run variance measurement**:

| | run 2 | run 3 | move |
|---|---|---|---|
| `σ_noise` (MC) | 0.27619 | **0.30861** | **+11.7 %** |
| `σ_signal` | 0.45942 | 0.44545 | −3.0 % |
| `σ_signal⊥` | 0.41900 | 0.41101 | −1.9 % |
| `λ⊥` | 0.83493 | **0.79967** | −4.2 % |
| `N*` | 342 | **442** | **+29 %** |
| dispersion ratio | 0.9788 | 0.9757 | −0.3 % |
| `sd(a_t)` | 0.3554 | 0.3507 | −1.3 % |
| `val_S` | 1.66491 | 1.66552 | +0.04 % |

The generator is indistinguishable on every summary the calibration gate reads (`val_S` to 4
s.f., dispersion to 0.3 %, `a_t` to 1.3 %), yet its **Monte-Carlo noise in the `m = 3`
barycentric readout is 12 % larger**. `σ_noise` is estimated from 3,000 events, so its own
sampling error is ~1.3 % — the move is ~9× that. **The dominant uncertainty in V2c⊥ is
generator-training variance, not estimator noise, and it was invisible until there were two
comparable runs.**

**Consequences for `N_for_lambda_0868`, which is the number someone would act on.**

1. The projection has now been wrong three times and measured twice: 3,000–3,800 (§E.4),
   30–120 (§H.3.2/§H.5), **342** (run 2), **442** (run 3). The last two are measurements of the
   same quantity on two draws of the same procedure and they differ by **29 %**.
2. Under the exponent sweep at run 3's numbers: γ = 0.5 → 442, γ = 0.456 (§4.3's two-draw
   measurement, the right one) → **465**, γ = 0.40 → 506, γ = 0.267 → 709. So `N = 512` clears
   the criterion at the two credible exponents and fails at the K-contaminated one — where at run
   2 it cleared under all four. **"`N = 512` clears under every exponent on the table" (§I.2
   point 2) is withdrawn.**
3. Adding the ±29 % run-to-run term to the ±15 % exponent term, the honest statement is
   `N* = 450 ± 150`, and a value chosen to clear the criterion **with margin across generator
   draws** is `N = 1024` (projected λ⊥ = 0.929–0.936), not 512 (0.877–0.883, i.e. clearing 0.868
   by ~1 %, which is inside the run-to-run spread just measured).
4. §I.2 point 3's worry — that `σ_s⊥` might not be invariant in `N` — gets a second, mildly
   reassuring data point: this time `σ_noise` moved 11.7 % while `σ_s⊥` moved 1.9 %, i.e. they
   did **not** move in lockstep. The `N ∈ {256, 512, 1024}` sweep (§I.7 item 4) is still unrun
   and is still the right way to settle it; it now needs to be run at **two generator seeds**,
   not one, or it will re-measure training variance and call it an exponent.

**None of this rehabilitates V2c⊥ as a decision input.** §I.2's bound is unchanged and slightly
worse: `s_loc`'s sd is 0.1508 against `σ_s⊥ = 0.4110`, so **at most 13.5 %** (and less, since
`s_loc` carries its own MC noise) of what the criterion resolves is the only component of
`s_dir` that is not a function of the trailing state. Spending GPU-hours to raise `N` until a
statistic that is ≥ 86 % `a_t·z_t` becomes resolvable remains the wrong purchase until A6 lands.

---

## L.4 Fidelity/ACF — a separate finding, but the two now read against each other, and one branch is closed

**The failure replicated exactly on an independent generator.** 1 of 10 lags inside the CI (lag
9 only), `acf_legs_agree = true`, excess-over-iid-floor ratio **0.59** on the mean of lags
1–7, 9, 10 (run 2: 0.598), rms deviation 3.57 CI half-widths, lag-1 at **−7.8** half-widths
below and **+12.3** above the zero-velocity floor. The "right shape, ~0.6× amplitude"
characterisation is now a replicated property of the generator family, not a single-run artefact.

**Does the MAG-dimension skill explain the ACF pattern away? No — they are different objects.**
§7.4(b) measures *within-path* autocorrelation of `|per-minute increment|`; `skill_d4`'s scale
channel measures *across-event* conditional scale of the terminal marginal. A model can predict
the hour's dispersion correctly and still generate paths whose internal volatility is too smooth.
There is no double-counting and neither result relieves the other.

**But together they change the diagnosis, and this run also closes one of the two branches.**

- §K.3's new `fidelity.acf_ode_paired` is the §J.3.4 item 1 discriminator, and it is decisive:
  with the *same* base draws integrated at 8 and 32 steps, the excess ratio 4×/1× is
  **1.008–1.062** across the ten lags (mean 1.03 over lags 1–5), where closing the gap to the
  market needs **×1.64**. **Discretisation is dead as an explanation for the amplitude deficit** —
  4× the step count buys 3 % of a 64 % shortfall. §I.7 item 6 and §J.3.4 item 1 are answered and
  can be struck from the queue.
- That leaves under-fitting (the capacity ladder is the lever) against structural to
  marginal-velocity flow matching (a design change is the lever) — and **`skill_d4` shifts the
  weight toward structural**. A model under-fit enough to lose 40 % of within-hour volatility
  clustering would be an odd model to deliver conditional *scale* skill at DM `t` = 5.0 over a
  reference already scaled by trailing volatility. The two findings are most economically
  explained by §I.3 caution (ii): a deterministic ODE from a Gaussian base with no per-path
  latent produces paths whose within-path volatility is nearly a deterministic function of `F_t`,
  so the *conditional* scale is learned well and the *realised path-level* clustering is damped
  by the marginal-velocity averaging. If that is right, the fix is a stochastic-volatility or
  heavier-tailed reference measure, or a per-path latent — a new modelling pass, not 18 training
  runs.
- **The one cheap discriminator left is §J.3.4 item 2** (checkpoint the ACF amplitude at
  10/20/40 epochs in a single run), and §K.4 records it as deliberately unbuilt. It is now the
  single highest-value experiment in the queue: rising with epochs ⟹ under-fit ⟹ the ladder is
  the right spend; flat ⟹ structural ⟹ the ladder will not close it and should not be bought.
- **§7.6(iv) fires regardless**, on (b), for the third consecutive run. No tolerance band may be
  written now, for the reason §E.2/§F.3/§I.3/§J.4 have each pre-committed to.

---

## L.5 The V2b fix worked as specified and thereby exposed three deeper problems — new, and blocking for MAG

The A8 rule did what §K.2 said it would: the sweep now runs 4 seed blocks × 48 reps, the bias
screen removed 13 of 15 cells, `selection_stable = true`, and the pre-A8 rule is measured to
have **4 distinct winners on 4 seeds** with an accepted bias range of [−0.078, +0.085] —
§J.1's two-run anecdote is now a statistic and the old procedure is demonstrably a coin toss.
But the selected pair is **(bins = 16, σ = 0.0)**, not §K.2.4's predicted (16, 0.5), and three
things follow that were not anticipated.

1. **The gate still selects on one estimate of the bias and grades on a different, noisier
   estimate of the same quantity.** The selection reads `resolution(...)`'s
   `rel_bias_at_1p4` (4 seeds × 48 reps): at (16, 0.0) that is **−0.0186 ± 0.0173**. The verdict
   flag `V2b_bias_pass` reads `aw_rate(...)`'s `N = 256` row (24 reps, seed 31+N): **−0.1182**.
   Same `N`, `K`, `bins`, `σ`, `s₂` — a **sign-consistent but ~3σ** disagreement, and the
   configuration is accepted by one and failed by the other. A8 principle (ii) — *"select subject
   to the criteria the gate itself will grade the selection against"* — is therefore **not
   achieved in implementation**, one level below where §K.2.1 item 4 fixed it. Worse, the JSON's
   own pre-registered `consequence` string now says something false: *"a failure here now means
   NO configuration in the sweep met it"* — **two** cells met it. Fix: grade on the same
   seed-block statistic the selection uses (or select on the graded one); it is a few lines.
2. **The bias screen structurally forbids smoothing, which de-selects design §1.2's estimand.**
   `aw_run` compares against `aw2_analytic(s1, s2)` — the **unsmoothed** analytic `AW₂²`. Any
   `σ > 0` is therefore scored as biased *by construction*, and the observed bias at bins = 16 is
   monotone in σ: **−0.019 (σ=0) → −0.033 (0.25) → −0.060 (0.5)**. A bias-constrained selection
   can only ever choose σ = 0. So A8's constrained rule has silently deselected the **smoothed**
   adapted Wasserstein — design §1.2's *"single most important technical change in this design
   pass"*, and the entire basis of the `n^{−1/2}`, dimension-free estimability claim for `s^mag`
   (Larsson–Park–Wiesel). **`s^mag` as now frozen is an unsmoothed nested-OT statistic with no
   convergence theory behind it.** This is a specification-level conflict between §7.2's V2b bias
   criterion and §1.2's choice of estimand, and it needs a dated amendment, not a patch: either
   grade the bias against the analytic **smoothed** `AW₂^{(σ)}` (available in closed form on the
   Gaussian ground truth, which is the whole reason that ground truth was chosen), or select σ on
   a criterion other than bias against an unsmoothed target and say so.
3. **`V2b_monotone_pass` now FAILS at the frozen pair** (0.9589 against a 0.99 threshold;
   `spearman_ok = false`), where it passed at run 2's (12, 0.5). The monotonicity check sweeps
   `s₂ ∈ [0.6, 2.0]` while the selection's bias screen is evaluated at `s₂ = 1.4` **only**, so the
   selection is blind to a binding criterion the gate then grades it against — the same defect as
   item 1, second instance. Concretely, the analytic target is symmetric in `|s₂ − 1|`
   (`1830·(s₂−1)²`), so `s₂ = 0.6` and `s₂ = 1.4` have the *same* true `AW₂²` of 292.8; the frozen
   estimator returns **176.9** at 0.6 and **258.2** at 1.4 against an identical-laws floor of
   113.7 — i.e. it resolves a 40 % *narrowing* at 63 above the floor and a 40 % *widening* at 145,
   a **2.3× asymmetry**, and it ranks a 40 % narrowing (176.9) *below* a 25 % widening (199.6).
   For an unsigned regime gauge that is a functional defect, not a resolution one.

**Net:** the MAG estimator is not in better shape than before the fix — it fails the same
`V2b_bias_pass`, newly fails `V2b_monotone_pass`, and has lost its smoothing. Since §L.2.2 makes
MAG the only channel with demonstrated content, **this is now on the critical path**, where
before it was hygiene.

---

## L.6 Four smaller items this run settles or newly surfaces

1. **The dev P1 DIR statistic flipped sign on the same window under a retrained generator.**
   `DIR:S_vs_D` t = −1.467 (run 2) → **+0.159** (run 3); `ρ_partial` −0.0433 → **+0.0062**;
   `DIR:Sminus_vs_D` −1.648 → −1.166; `DIR:Sshape_vs_D` −1.107 → −1.269. §I.4 item 5 said sign
   stability "is not evidence here" because both runs were one regime draw; that is now stronger —
   **the DIR statistic is not stable to the generator's training draw alone, at fixed window and
   fixed regime.** §7.6(v) covers fold-to-fold instability; seed-to-seed instability at a fixed
   window is not in the decision rule at all and arguably should be, since every OOS fold in the
   frozen protocol is a fresh training draw (5 seeds × 6 folds). This strengthens §D.4/§E.1/§I.4:
   the dev P1 table is noise and must never be cited.
2. **`CONTROL_ONLY z_t vs D` strengthened again** (t = +2.155 → **+2.431**, ρ = 0.065 → 0.091),
   replicating §I.4 item 1 on an independent generator and arm-D draw. §J.3.3 was right to call it
   a hypothesis rather than a measured defect, but it has now replicated, it is the largest
   statistic in the table for the second run running, and it still does not reach the design's own
   |t| ≥ 2.4977. The L3 guard (§7.6 clause 3) is only as strong as arm D's fit, and arm D
   under-fitting `z_t` remains the most likely way a DIR rejection could be manufactured without
   any transport content.
3. **§7.4(d3) is resolved by the common-random-numbers fix, and §J.2.2 can be closed.** Paired
   drift is **+2.85 %** with a bootstrap CI of [2.67 %, 3.04 %] over 256 events (aggregate 2.67 %,
   against run 2's unpaired 4.10 %). The sign is now established as positive with the sampling
   term removed, so §F.2's −3.3 % was the noise §J.2.2 suspected. Two consequences: the converged
   dispersion ratio is `0.9757 × 1.0285 = **1.0035**` — the calibration is essentially exact once
   discretisation is accounted for, which is a better result than either §I.1's "~2 % model error"
   or §J.2.2's "≈1.019 over-dispersed"; and the frozen 8-step operating point carries a real,
   measured ~2.9 % under-dispersion whose cheap remedy is 8 → 12 steps if it ever matters.
4. **Tail shape improved and `nn_ratio` is now 1.0007.** `kurt_sim` 22.63 → **19.20**
   (ratio 1.506, inside §7.4(a)'s band but still outside the realised bootstrap CI [7.73, 17.71]);
   `pit_chi2` 42.72 → 39.74 (still p ≈ 1e−5, reported not thresholded); `cov50` 0.546 (passes by
   0.004 for the second run running — one reseed from failing, exactly as §H.5 item 4 warned).
   `nn_ratio` 1.0020 → 1.0007: no leakage evidence, and §I.6.5's note that further drops start to
   mean something now applies with less headroom.

---

## L.7 Verdict — INCONCLUSIVE by the design's own rule; a **scope decision**, not a NO-GO, is what is actually due

**On the frozen multi-instrument protocol: NO-GO, unchanged since §E.5**, and for the third
consecutive run the reason is two pre-registered INCONCLUSIVE triggers evaluable before any OOS
number exists:

- **§7.6(iv) fires** — `fidelity.pass = false`, 1 of 10 lags, both legs agreeing, replicated on an
  independent generator, and now known **not** to be a discretisation artefact.
- **§7.6(i) is not cleared** — V2c⊥ = 0.7997 against 0.868, further away than run 2, and ≥ 86 % of
  what it resolves is not transport content.

**On the direct question — is this a clean, complete answer for the DIR hypothesis? No, and it
should not be reported as one.**

- The design forbids it. §7.6's FAIL-TO-REJECT branch requires *"all gates passed, including V2
  and the positive control — so the study demonstrably had the power and the resolution to see the
  effect it was looking for"*. Neither holds. §7.6(iv)'s text is explicit that a fidelity failure
  means "the hypothesis was not tested", **never** evidence against H0. Writing "NO-GO for
  direction" as a *finding* would be exactly the partial-complete the commissioning instruction
  rules out.
- The arithmetic forbids it independently. The one instrument that spoke to direction resolves
  `ρ ≈ 0.098` and the study is powered for 0.025 (§L.1.4c). It is 4× too coarse at dev scale and
  2.3× too coarse even at full scale.
- And the location result is, on its own numbers, more consistent with "small raw content, mostly
  duplicating arm D, swamped by 256-path Monte-Carlo noise" than with "no directional content"
  (§L.1.4b) — an inference that is one uncommitted `.npz` and one regression away from being
  settled either way.

**What *is* now decided, and it is worth stating plainly:** the generator carries conditional
information; it is in the **scale** dimension; it is not in the location dimension at any
magnitude this study can see; and the transport-specific component of the primary signal has
still never been measured in a form that is ≥ 14 % about transport. Three dev runs, ~30 GPU-minutes
each, have converted "we do not know whether this is testable" into "here is exactly which half of
it has content, and it is the half that is not the hypothesis."

**Recommendation, in spend order. Nothing below needs the 60–120 GPU-h protocol and only item 4
needs a GPU at all.**

| # | action | cost | why now |
|---|---|---|---|
| 1 | **Commit `dev_signals.npz`** (asked for in five sections) and run the three free measurements it unlocks: `ρ(m̂_t, Y)` directly; the shrunk-location CRPS scan over `λ ∈ [0,1]`; and `s_dir`'s residual on `[1, z_t, a_t, a_t·z_t]` **at the real generator**. | minutes, CPU | settles §L.1.4b, and the third is the exact input the A6 decision has been waiting on since §H.4 |
| 2 | **Put the A6 control-set decision and the DIR/MAG scope question to the user together.** They are now one question: A6 fixes what DIR means, and §L.2.2 asks whether DIR is still what is being bought. | none | commissioning decision, deferred through five sections; §J.4 already flagged it as not-to-be-taken-unilaterally |
| 3 | **§J.3.4 item 2 — ACF amplitude at 10/20/40 epochs.** | ~1 GPU-h | the only cheap discriminator left between "under-fit" and "structural"; it decides whether the 12 GPU-h ladder is worth buying at all (§L.4) |
| 4 | **Fix the three V2b defects (§L.5)** — grade the bias on the statistic the selection uses; amend §7.2 so the bias target is the *smoothed* analytic `AW₂^{(σ)}` or select σ on stated other grounds; constrain the selection by monotonicity too. | ~1 h + 10 GPU-min | on the critical path the moment MAG is the surviving channel |
| 5 | **If and only if items 1–3 keep DIR alive:** the `N ∈ {256, 512, 1024}` sweep **at two generator seeds** (§L.3), then the capacity ladder, then V0/V1/V4/V3. | 1 + 12 + few GPU-h | required by §7.6 clause 1, but pointless before the estimand is fixed |

**Do not rent the instance for the frozen protocol.** And do not write a tolerance band on
§7.4(b), or move `ρ_detectable`, or promote `s_shape` to the DIR read-out because it clears V2c⊥
— each of those would be a threshold moved after seeing the number it is graded against, which is
the one failure mode this document has caught itself in four times and has never yet committed.

---

# M. Adversarial verification of §L (2026-08-11, independent pass)

**Verdict: DOWNGRADED.** §L's headline — *"§7.4(d4) passes on both binding references; the pass
is certified in the MAG dimension only; nothing is decided for DIR"* — survives on the **pass**
and survives on **DIR**. What does **not** survive is its *attribution*: §L.1.3's
*"Conditional SCALE information is established, decisively"* rests on a reference (`R5`) that is
mis-scaled by ~16 % by construction, and the scale/shape split is therefore **not determined by
this run**. §L is also over-cautious in one place that matters more than any of its downgrades:
the location channel carries **2.2–3.3 σ** of evidence *against* the pure-noise hypothesis, which
§L leaves as a hedged "inference, not a measurement".

Every number below is re-derived from `results/gate_dev.json` and `results/gate_v2.json` alone by
`research/problem8_synthetic_transport/p8_verify_section_L.py` (new, read-only, re-runnable,
numpy + scipy, ~30 s; it prints `ALL CHECKS PASS`). Simulation blocks are seeded.

## M.1 What verifies clean — and it is nearly all of the arithmetic

Recomputing **every** `skill_d4` comparison from `crps_mean` alone reproduces the reported value
to 8 significant figures in all 8 cases, and the three-channel decomposition composes
multiplicatively to the primary to the same precision. So does everything else §L asserts:

| §L claim | verified |
|---|---|
| location −0.572 %, CI [−1.052, −0.137], DM `t` −2.31, `p_le_zero` 0.990–0.995 at all four block lengths | ✔ exact |
| scale +0.995 % (DM `t` 5.00, `p_le_zero` 0.0), shape +0.359 % (`t` 3.79), primary +0.787 % (`t` 2.66), R1 +1.854 % (`t` 5.90) | ✔ exact |
| plug-in primary +0.394 %, CI [−0.175, +0.910], p 0.094 — the primary would **not** pass under it | ✔ exact |
| `u = 0.1477`; 17.9 % of `Var(m̂)` is 256-path Monte-Carlo noise | ✔ exact |
| the pure-noise CRPS penalties **+1.08 / +1.21 / +1.35 %** | ✔ independently simulated: **+1.094 / +1.226 / +1.367 %** |
| β = 0.24–0.29, shrunk gain +0.06–0.12 %, raw `ρ(m̂,Y) ≈ 0.035–0.048` | ✔ 0.239–0.291, +0.062–0.116 %, 0.0353–0.0481; the algebra `β=(P−p)/2P`, gain `β²P` is correct |
| location resolution 2 SE ⟹ ρ ≈ 0.098, and ≈ 0.058 at full scale | ✔ 0.0982 / 0.0586 |
| λ⊥ = 0.7997 from `σ_s⊥/√(σ_s⊥²+σ_n²)`; `N*` = 442; the exponent sweep 442/465/506/709 | ✔ exact |
| at most **13.5 %** of what V2c⊥ resolves is `s_loc` | ✔ 13.47 % |
| ACF excess ratio **0.594**; rms 3.573 half-widths; lag-1 −7.83 vs CI and +12.27 above the floor | ✔ exact |
| paired ODE excess ratio 4×/1× **1.008–1.062**, mean(lags 1–5) 1.027 | ✔ exact |
| V2b: selected bias **−0.0186 ± 0.0173** against a graded **−0.1182** | ✔ — and the ±0.0173 is *recoverable*: inverting the four leave-one-seed-out means gives per-seed biases {−0.0662, −0.0221, +0.0032, +0.0106}, mean −0.018628, sd 0.0347, SE 0.0173 |
| the monotonicity asymmetry: floor 113.7, `s₂=0.6` → 176.9 (excess 63.2), `s₂=1.4` → 258.2 (excess 144.4) | ✔ ratio **2.29×**; and 199.6 (`s₂=1.25`) > 176.9 (`s₂=0.6`), the rank inversion |

Three cosmetic corrections, none of which moves anything: `R3 ÷ R1` is **+1.0751 %**, not
+1.087 % (that figure is `|1 − CRPS(R1)/CRPS(R3)|`, the reciprocal comparison), so the free
share of the R1 headline is **58.0 %**, not 59 %; closing the ACF amplitude gap needs **×1.68**,
not ×1.64; and run 2's `N*` of 342 was computed with the **old 1.751 literal** (fixed only in
`6bb2cc9`) — on run 3's constant it is 340, so the run-to-run move is **+30 %**, not +29 %.

`skill_d4.pass` is read correctly. `p8_skill.d4_report` sets
`directional_component_significant = (loc.skill > 0 and loc.ci.lo > 0)`; A7's rule covers a
negative location; the routing is compliant and the pipeline did not promote a MAG result into a
DIR one. §L.1.2 is also right that this is a **fifth** outcome §K.1.4 never enumerated. One
internal inconsistency in §L itself: §L.1.1 blesses the `interpretation` field as "right", while
§L.1.2 rejects the very wording that field contains — the string says the DIR premise *"remains
untested"*, which is the outcome-2 gloss §L.1.2 correctly calls the wrong description of a
significantly negative estimate. The field is **compliant but imprecise**, and `p8_skill.py`
should emit a distinct string for this branch.

## M.2 The finding §L missed — `R5` is mis-scaled by construction, and it breaks the channel split

`ShapeCRPS.crps(y, loc, scale)` scores the law `loc + scale·W`. **`W` is not standardised**:
`shape_reference.atom_sd = 1.18638`. So

- `R3 = σ̂_t√60 · W` and `R4 = m̂_t + σ̂_t√60 · W` have width `1.186 · σ̂_t√60` — which is
  *correct on average by construction*, because `W`'s atoms are exactly `Y/(σ̂√60)` on the
  training region;
- `R5 = m̂_t + ŝ_t · W` has width `1.186 · ŝ_t` — i.e. **1.186× the generator's own conditional
  sd**, not `ŝ_t`.

Against the realised conditional scale the offset is
`sd(W) × dispersion_ratio = 1.18638 × 0.97573 = 1.1576`, and that derivation uses only
quantities measured **on the eval window** (`dispersion_ratio` is `a_gen_rms/a_real`), so it does
not depend on any train→eval stability assumption. The design's own description of R5 — *"R3 with
the generator's own location **and scale**"* (§K.1.1, A7) — is therefore inaccurate: R5 carries
the generator's scale *multiplied by* `sd(W)`.

Simulated CRPS cost of a 15.8 % width offset on a `W`-shaped reference (seeded, block M.3 of
`p8_verify_section_L.py`):

| conditional outcome shape | CRPS effect on R5 |
|---|---|
| Gaussian | **−0.573 %** (R5 *helped*) |
| `t6` | −0.012 % |
| `t4.6` | +0.256 % |
| `t4.15` (matched to `W`) | +0.412 % |

Against `model_vs_locscale = +0.359 %` and `locscale_vs_location = +0.995 %`, **the artefact is
the same size as the entire shape channel and up to 58 % of the scale channel, and its sign is
not determined by anything in the JSON.** Three consequences:

1. **§L.1.3's "Conditional SCALE information is established, *decisively*" must be withdrawn.**
   R5-vs-R4 compares two references whose implied scale estimates differ by a systematic ~19 %
   level factor on top of whatever conditional content `ŝ_t` has. The comparison is not clean in
   either direction: if the conditional outcome law is fat (`t4.6`+) the +0.995 % *understates*
   real scale skill; if it is closer to Gaussian, up to −0.573 pp of it is level artefact.
2. **§L.1.3's diagnosis of the shape channel is the wrong mechanism.** It attributes the
   +0.359 % to train→eval *tail* drift, evidenced by `atom_kurtosis = 43.71` against
   `kurt_real = 12.75`. **Those two numbers are not comparable.** `atom_kurtosis` is the
   kurtosis of `Y/(σ̂√60)` — a *volatility-standardised* series — on the training region;
   `kurt_real` is computed in `cmd_dev` as `kurt(s.read[b_te,0] / std)`, i.e. the eval window's
   raw block returns divided by their **pooled** sd (and on `b_te`, not `b_te+1`). Volatility
   standardisation normally *lowers* kurtosis, so the pair cannot be read as "the eval window has
   thinner tails than `W`". Worse, `atom_kurtosis` on 14,392 atoms of a law this heavy is itself
   a wildly unstable statistic (a seeded 14,392-draw from a kurtosis-43.7 mixture returned a
   sample kurtosis of 106). The **shape channel is confounded — by the level offset above**, and
   the tail-drift story is unevidenced rather than wrong.
3. **The primary binding comparison is unaffected.** `model_vs_marginal_shape` never touches R5.
   +0.787 % (p = 0.00275) stands exactly as reported, and §L.1.3's own instruction to quote it
   rather than +1.854 % stands.

What §K.1.1 got backwards, §L correctly caught: train→eval drift **handicaps** the frozen
reference and therefore makes the model's pass *easier*, not harder. That correction is right and
is retained. The quantitative residue: from the same simulation, a **10 %** train→eval drift in
the level of `Y/(σ̂√60)` is worth roughly 0.07–0.47 % of CRPS — i.e. a moderate drift can account
for a large fraction of a +0.787 % ± 0.28 % headline. That is a *quantified* version of §L.1.3's
worry and, like everything else on this list, it is a free CPU test once `dev_signals.npz` exists.

**Fix, and it is a few lines:** score R5 as `m̂_t + (ŝ_t/sd(W))·W` so its law's sd is exactly
`ŝ_t`, and report the primary against a reference whose level is chosen conservatively (the
CRPS-minimising `λ·σ̂_t√60·W` over `λ`, estimated on the training region) as a lower bound. Both
are re-scorable from the stored per-event inputs; neither needs a GPU.

## M.3 Where §L **under**-claims — the location channel is 2.2–3.3 σ away from pure noise

§L.1.4(b) computes the pure-noise penalty and calls the conclusion *"an inference from an assumed
sensitivity coefficient, not a measurement"*. The sensitivity coefficient is not assumed — it is
simulable, and this pass reproduces it. What §L then does not do is turn it into a test statistic.
Observed penalty **0.572 %**, bootstrap SE **0.241 %**, against a pure-noise expectation of
1.094 / 1.226 / 1.367 %:

    z = +2.17  (Gaussian F / Gaussian y)
    z = +2.71  (Gaussian F / t4.6 y)
    z = +3.30  (t4.15 F / t4.6 y, matched to the observed kurtoses)

So the run contains **positive, if indirect, evidence that `m̂_t` is not an uninformative shift**,
at an implied raw `ρ(m̂_t, Y) ≈ 0.035–0.048` — which is **1.4–1.9× `ρ_floor`**, not below it.
This is the single most DIR-relevant number produced in three runs and §L buries it under a
hedge. Two caveats keep it from being a result: it is a *marginal* correlation, and it depends on
the pure-noise benchmark being the right null (the R3 reference is not literally the ideal
forecast the simulation assumes).

It also sharpens §L.1.4(b)'s own reconciliation. `DIR:Sminus_vs_D` gives `ρ_raw = −0.055`,
`ρ_partial = −0.046`: marginal content positive, incremental content over arm D negative. **The
live hypothesis for DIR is therefore L3 redundancy — "simulating reproduces what forecasting
already knows" — not "there is no directional content", and the two are distinguished by one
free regression.** §L says this; the z-scores are what make it more than a story.

## M.4 Three further downgrades to §L

1. **§L.2.2's third MAG caution is wrong about what it criticises.** It says *"the haircut is
   capped at 1.0 on the most persistent series in the run"*, citing `acf_s_mag` running
   0.685 → 0.452. But `neff["MAG"]` is computed by `p8_gate_run` on
   `(s_mag − mean)·e_mag` — the **moment P1 actually tests**, which is what design amendment A5
   pre-registered — and that series' measured ACF has `max|ρ| = 0.053` over ten lags. The haircut
   is measured on the right object and the criticism does not survive; it is a carry-over from
   §D.3/§I.6.6 that should be struck. (What *is* fair: the capped 1.0 is far more generous than
   the design's own planning haircut of 0.6 in §6.3's power table, and the two should be
   reconciled before any pooled `n_eff` is quoted.)
2. **§L.5 item 2 over-states.** *"A bias-constrained selection can only ever choose σ = 0"* is
   false on this very sweep: the admissible set was `{(16, 0.0), (16, 0.25)}` and `(16, 0.25)`
   was the runner-up. The bias is monotone in σ only where it is negative (`bins ∈ {8,12,16}`);
   at `bins ∈ {24, 32}` it is positive and smoothing partly *cancels* it. The **specification
   conflict is real and is the important part** — grading a smoothed estimator against the
   *unsmoothed* analytic `AW₂²` charges σ > 0 a bias that is not an error, and the frozen `s^mag`
   has consequently lost design §1.2's Larsson–Park–Wiesel basis — but the mechanism is
   *systematic disadvantage*, not prohibition.
3. **`N* = 450 ± 150` is unearned precision.** Two draws give one contrast; the observed 30 % gap
   estimates √2·σ, so σ ≈ 21 % with the sampling error of a single χ²₁. The *action* (choose
   `N = 1024`, not 512) is right and conservative; the interval should not be quoted as if it
   were measured.

## M.5 One new V2b defect, and one omission in §L.7's citation of §7.6(i)

- **New (a fourth defect, alongside §L.5's three): the 5 % bias screen is applied to a statistic
  whose own seed-level sd is 3.5 %.** At the selected cell the per-seed biases span
  [−0.066, +0.011]. Cells were therefore excluded from the admissible set at well under one
  standard error beyond the tolerance — `(16, 0.5)` at 0.59 SE, `(24, 0.5)` at 0.89 SE. "The bias
  screen removed 13 of 15 cells" is itself a noisy selection, and A8 principle (iii)
  ("treat candidates within one standard error of the best as tied") is applied to the
  *resolution* statistic but **not** to the *bias* screen. It should be applied to both, or the
  screen should be stated as a one-sided test rather than a threshold on a point estimate.
- **§L.7 cites only V2c⊥ for §7.6(i).** `gate_v2.json`'s verdict block fails **four of five**
  binding flags: `V2a_joint_rate_pass` (γ = 0.3229 against 0.40), `V2b_bias_pass`,
  `V2b_monotone_pass` and `V2c_toy_pass`; only `V2b_resolves_25pct_at_2sd` passes. V2a's failure
  is an *independent* reason design §7.2's rate claim is not reproduced, and §L never mentions it.
  The `V2b_bias_pass` consequence string is also, as §L.5 says, now false (*"no configuration in
  the sweep met it"* — two did).

## M.6 §L.3's V2b-regression answer is checkable, and it checks out — with one sharpening

The question §L.3 answers ("why did λ⊥ go *backwards* after a fix that was supposed to help?") has
a real answer, not a plausible-sounding one, and it is verifiable at three independent levels:

1. **`TR.s_dir(sim_read, real_read, eps, iters, coord)` has no `bins`/`sigma` argument** — read
   directly from `p8_transport.py`. `(bins, σ)` enter `aw2_smoothed` and therefore `s_mag` alone.
   `_config.eps_dir = 0.05` in **both** committed JSONs. The V2b fix provably cannot touch `s_dir`.
2. **The CRN change provably does not perturb the main sampling stream either.** `git diff
   0614fb2 097313b -- p8_gate_run.py` shows the §7.4(d3) legs now draw `zbase` from a **separate**
   generator `g_ode` (seed 7000) and call `S.sample(..., gen=None, base=zbase)`, which bypasses
   `gen` entirely; the previous code likewise used a throwaway generator. The `ga`/`gb` draws that
   produce `s_dir_a`/`s_dir_b` consume exactly the same RNG sequence in both runs.
3. **A different device RNG cannot bias `σ_noise`.** Philox sub-sequence reassignment across SM
   counts changes *which* value lands at element *k*; the marginal law is still i.i.d. normal.
   `σ_noise` is an average over 3,000 events × 256 paths, so a re-draw of the *same* law moves it
   by O(1.3 %), not 11.7 %. Elimination therefore leaves the **trained weights** — and only the
   weights — as the cause, which is §L.3's answer.

**The sharpening §L.3 stops one step short of.** §L notes the generator is "indistinguishable on
every summary the calibration gate reads" yet 12 % noisier in the `m = 3` barycentric readout, and
treats the coincidence as remarkable. It is not a coincidence: **§7.4(d)'s entire calibration
block is computed on readout coordinate 0 only** (`simret = sr[:, :, 0]`; `pit`, `cov50/90`,
`a_gen`, the ODE dispersion — all coordinate 0), while `s_dir`'s Sinkhorn cost is built on all
three coordinates `(block return, block realised vol, normalised signed path area)`. The
calibration gate is **structurally blind** to the two coordinates that can move the barycentric
map's Monte-Carlo error without moving anything the gate measures. That is a gate-coverage gap,
not a generator mystery, and it is the reason `N*` is a random variable across draws. §L.3's
conclusion (an `N`-sweep must run **two generator seeds**) is right and should be strengthened:
the sweep should also report `a_t`, dispersion and PIT **per readout coordinate**.

## M.7 Final status of problem 8, stated precisely

**On the frozen protocol: NO-GO, unchanged, and now on four V2 flags plus fidelity.** §7.6(iv)
fires on §7.4(b) for the third consecutive run, with discretisation now *excluded* as the cause
(paired, 4× steps buys ×1.03 of a needed ×1.68). §7.6(i) is not cleared, and is further from
being cleared than at run 2.

**What is now concluded, and it is the first positive result in problem 8:**

- `μ̂_t` carries **conditional information beyond the flow's reference measure and beyond the free
  pooled marginal shape** — `+0.787 %`, CI [+0.215, +1.305], `p_le_zero = 0.00275`, robust across
  all four block lengths, DM `t` = 2.66. Pre-registered reference, pre-registered estimator,
  pre-registered pass rule. This is a property of the **generator**, not of the transport signal.
- That information is **not in the location** at any magnitude this instrument can resolve, and the
  location point estimate is significantly *negative*.
- **Which of scale and shape carries it is NOT determined by this run** (§M.2). "MAG only" is the
  right *direction* — the DIR premise is excluded either way — but "conditional scale, decisively"
  is not supported.
- The primary would **not** pass under the plug-in CRPS (+0.394 %, p = 0.094). The fair estimator
  is correct and pre-registered, so the pass stands; the sensitivity travels with the headline.

**For the DIR hypothesis specifically: nothing is concluded, and this is not a NO-GO.**
Three runs have produced no positive DIR evidence, which is a genuine bearish update on the prior.
But (i) the location instrument resolves ρ ≈ 0.089–0.098 against a `ρ_floor` of 0.025 — 3.6–4×
too coarse at dev scale, 2.3× too coarse at full scale; (ii) the **A6 control-set decision is
still open**, so "the DIR family" does not yet name a fixed statistic; (iii) §7.6(iv) is explicit
that a fidelity failure means the hypothesis *was not tested*, never evidence against H0; and
(iv) the one new DIR-relevant measurement points the *other* way — 2.2–3.3 σ against pure noise,
implied raw `ρ(m̂_t, Y) ≈ 0.035–0.048`, above `ρ_floor`, with `Sminus_vs_D` at `ρ_partial = −0.046`.
**The live DIR failure mode is L3 redundancy, not absence of content**, and it is one uncommitted
`.npz` and one regression away from being settled. Declaring a DIR NO-GO here would be a threshold
moved after seeing the number.

**Is further RunPod spend justified right now? No.** This is a genuine stopping point pending user
direction, and the reason is not caution but ordering: every open question is either free, or
downstream of a decision only the user can take.

| # | action | cost | why in this order |
|---|---|---|---|
| 1 | **Commit `dev_signals.npz`** (asked for in six sections now) and run the four free measurements: `ρ(m̂_t, Y)` directly; the shrunk-location CRPS scan over `λ ∈ [0,1]`; `s_dir`'s residual on `[1, z_t, a_t, a_t·z_t]` at the real generator; **and (new) re-score R5 at `ŝ_t/sd(W)` plus the level-optimised R3 lower bound** (§M.2) | minutes, CPU | settles §M.3's z-score into a measurement, settles the scale/shape attribution, and hands A6 its input |
| 2 | **Put the A6 control-set decision and the DIR/MAG scope question to the user as one question** | none | commissioning decision, deferred through six sections; it defines the estimand and decides whether the generator is still the object of study |
| 3 | Fix the four V2b defects (§L.5's three + §M.5's noisy bias screen), and amend §7.2 so the bias target is the *smoothed* analytic `AW₂^{(σ)}` | ~1 h + 10 GPU-min | on the critical path only if MAG survives item 2 |
| 4 | **§J.3.4 item 2 — ACF amplitude at 10/20/40 epochs** | ~1 GPU-h | the only cheap under-fit-vs-structural discriminator left; **buy it immediately after a "keep going" decision, not before** |
| 5 | If and only if 1–4 keep DIR alive: the `N ∈ {256, 512, 1024}` sweep at **two generator seeds** and **per readout coordinate** (§M.6), then the capacity ladder, then V0/V1/V4/V3 | 1 + 12 + few GPU-h | required by §7.6 clause 1, pointless before the estimand is fixed |

**Do not rent the instance for the frozen protocol.** And the standing prohibitions hold: no
tolerance band on §7.4(b), no movement of `ρ_detectable`, no promotion of `s_shape` to the DIR
read-out because it clears V2c⊥ — and now one more, earned this pass: **do not quote the
scale/shape attribution of `skill_d4` until R5 is re-scaled.**

---

# N. Scope decision — the A6 control set and the DIR/MAG priority (2026-08-11)

**This section is a decision record, not a measurement.** No GPU was used, no code was run, and
no number below was not already reported in §D–§M with a citation. The two decisions were
deferred through six sections, each of which explicitly declined to make them: §H.4 ("recorded
as open in `design.md` A6 rather than taken unilaterally"), §I.7 ("a commissioning decision …
It should be taken next"), §J.4 ("It should be put to the user rather than taken unilaterally"),
§L.7 ("Put the A6 control-set decision and the DIR/MAG scope question to the user together"),
and §M.7 ("Put the A6 control-set decision and the DIR/MAG scope question to the user as ONE
question"). They are made here under the full autonomy granted for this task, with a written
justification for each — not by default, and not by flipping a coin between reported options.
§N.4 states plainly the one place the evidence still falls short of settling a sub-question,
rather than manufacturing false precision there too.

## N.1 The A6 control-set decision

### N.1.1 What is actually being decided

`design.md` §10/A6 left three options open because the linear `z_t`-only control A5 adopted
removes only a fraction of the shared-input confound it was written to remove. Two independent
measurements say how much is left behind:

- **On the zero-velocity null** (§H.3.3) — a generator with, by construction, zero conditional
  information — the residual on `[1, z_t]` has `R² = 0.238` (residual sd 1.5953); the residual on
  `[1, z_t, a_t, a_t·z_t]` has `R² = 0.9995` (residual sd 0.0413). **99.9 % of the variance a
  `z_t`-only control leaves in `s_dir` is captured by adding `a_t` and its interaction with `z_t`
  — on a generator that has nothing else to give.**
- **On the trained generators** (§I.2, run 2; §L.3/§M.1, run 3) — `σ_signal⊥`, the dispersion the
  `z_t`-only-controlled V2c criterion resolves, is 0.419 / 0.411, while `s_loc` — the one
  component of `s_dir` that is not a deterministic function of the trailing state — has sd
  0.138 / 0.151. **At most 10.8–13.5 % of what the design's own binding stop-condition (§7.6(i))
  currently measures resolution *of* can be transport-specific content**; the rest is bounded
  above by the `a_t·z_t` family (§I.2's own inline warning says exactly this).

The three options, verbatim from A6 (`design.md` §10):

> (a) extend the DIR control set to `[z_t, a_t, a_t·z_t]`;
> (b) make `s_shape` — `s_dir` net of `s_loc` and `s_disp` by construction, and already computed
> — the DIR read-out, with `s_dir` reported alongside;
> (c) declare the state × vol interaction in scope for the DIR family and defend it against
> §2.2's anti-fooling clause, which would also require saying why it belongs in DIR rather than
> MAG.

### N.1.2 Option (c) — REJECTED

Declaring the `a_t·z_t` interaction in scope for DIR requires an affirmative defence against
§2.2 anti-fooling clause 1 ("any input available to S is available to D … the single easiest way
to fake a positive"), because both `z_t` and `a_t` are `F_t`-measurable and both are, in the
relevant sense, available to a network trained on the same information set — `z_t` literally
(it is a coarse-branch channel D receives byte for byte), `a_t` in the weaker but real sense that
a flexible baseline could in principle learn its own conditional-dispersion forecast from the
identical inputs the generator uses to produce one. §G.7 item 6 already named the failure mode
this would licence: *"a REJECT could still be driven by vol-modulated momentum that needs no
simulation at all."* The evidence for taking that risk seriously has only grown since it was
written. `CONTROL_ONLY z_t vs D` — arm D's 60-minute forecast error regressed on the trailing
block return alone — measured `t = +2.155` at run 2 (§I.4) and **`t = +2.431` at run 3** (§L.6
item 2), on two independent generator draws, both replications in the same direction and both
growing. Arm D under-fitting `z_t` is not a one-off artefact; it is the single most-replicated
finding in the gate stage. Declaring the interaction in scope for DIR would mean the frozen
protocol's REJECT criterion could fire on exactly the pattern this finding predicts — a baseline
weak on vol-modulated momentum, "beaten" by a signal built from that same momentum — with no
transport step required to produce it. No affirmative defence against that has been offered in
five sections, and none is offered here.

### N.1.3 Option (b) — kept as a reported statistic, demoted from primary

`s_shape` is attractive on resolution grounds alone: it already clears the design's own V2c⊥
criterion at `N = 256` with margin at both measured generators (run 2: λ⊥ 0.9458, `N*` = 93;
run 3: λ⊥ 0.9279, `N*` = 127 — against `s_dir`'s failing 0.835 / 0.800), and it is an exact
per-event algebraic decomposition, not a regression residual, so it carries no new estimator
risk. But promoting it to the *primary* DIR read-out repeats, by a different mechanism, exactly
the move A5 already considered and rejected. A5's alternative (i) — standardising both laws
before transport — was rejected in these words (`design.md` §10/A5):

> *"This removes `s_disp` by construction but also removes `s_loc`, collapsing `s_dir` to a pure
> shape statistic and discarding the location content that is the directional signal's main
> substance. Rejected: it changes the estimand rather than the test."*

`s_shape` is `s_dir` net of **both** `s_loc` and `s_disp`, by the same decomposition
(`design.md` §4.1/A5). Making it the primary DIR statistic discards exactly the location content
A5 refused to discard, via subtraction rather than pre-standardisation — the mechanism differs,
the estimand change is identical. The (uncitable, noise-level, per §J.3.3) ablation ordering in
the dev P1 diagnostic — S⁻ (|t| 1.65/1.17) > S (1.47/0.16) > S_shape (1.11/1.27 across runs 2–3,
§I.4/§L.6) — is at minimum not a reason to prefer it either. `s_shape` remains cheap, already
built, the one DIR-family arm resolvable today, and a genuine cross-check; it is reported
alongside the primary statistic in every run, never in place of it.

### N.1.4 Option (a) — SELECTED as PRIMARY / binding

Three independent reasons, stated in order of how much weight each carries.

**1. It completes an action A5 already committed to, rather than adopting new philosophy.**
A5's own justification for controlling anything at all was: *"vol content belongs to the MAG
family, where `s^mag` tests it directly and where the collinearity does not arise
(`corr(s^mag, z_t) = −0.002` as measured)"* (`design.md` §10/A5) — i.e. the design already
decided that dispersion-modulated content should be removed from the DIR read-out. §H.3.3
showed the linear `z_t` control does not achieve that: it removes the part of `s_disp` that is
linear in `z_t` alone and leaves behind `a_t·z_t`, which is 99.9 % of what a null model's
residual contains. Extending the control set to `[z_t, a_t, a_t·z_t]` is not a new stance; it is
fixing an implementation gap in a stance the design already took.

**2. The algebra is exact, not approximate.** `s_disp = −(1 − a_t)·z_t = −z_t + a_t·z_t`
(`design.md` §10/A5, F.5). This is an identity: `s_disp` lies *exactly* in the linear span of
`{z_t, a_t·z_t}`. A regression control on `[z_t, a_t, a_t·z_t]` therefore removes `s_disp` from
`s_dir` **exactly**, not merely its linear-in-`z_t` component, leaving `s_loc + s_shape` (plus
whatever residual leakage the two carry through non-linear dependence on `a_t` or `z_t`, which
`a_t` is included to help absorb — kept in the control set even though it is not required to
span `s_disp`, in the same conservative spirit `design.md` §7.4(b) item 2 already uses:
*"both choices are made here in the direction that makes the gate harder to pass."*) `s_loc` and
`s_shape` are precisely the two components A5's own rejected alternative (i) said carry "the
directional signal's main substance" and "the shape" respectively — nothing that survives option
(a)'s control was, in A5's own account, dispensable.

**3. It closes the one confound that has been measured, replicated, and never closed.** §N.1.2's
evidence (arm D under-fitting `z_t`, `t = 2.155 → 2.431` across independent draws) is a concrete,
replicated reason to worry that a `z_t`-only-controlled REJECT would be uninterpretable. Option
(a) removes that specific risk from the decision rule mechanically, by construction, rather than
leaving it as a caveat attached after the fact.

**The honest cost, stated plainly and not minimised.** This makes the resolution problem harder,
not easier. The V2c⊥ criterion already fails under the weaker `z_t`-only control (§L.7: λ⊥ 0.7997
against 0.868, `N*` = 442) and at most 10.8–13.5 % of what it resolves is transport content
(§N.1.1). Under option (a)'s exact control, the residual shrinks further — to something between
`s_loc` alone (sd 0.138–0.151, the most pessimistic reading) and `s_loc + s_shape` combined
(unmeasured at the real generator; §N.1.6). `N*` is expected to rise, possibly substantially, or
the criterion may fail to clear at any GPU-affordable `N`, which would be a genuine §7.6(i)
INCONCLUSIVE rather than a defect to engineer around. **This is the correct trade to make
deliberately.** It is exactly what design §2.1 already anticipated: *"the most likely real-world
outcome is L1 ✓, L2 ✓, L3 ✗ — a positive that means much less than it looks"* — a test that is
harder to pass because it has been purged of shared content is doing its job; a test that is easy
to pass because the confound survives inside it is not.

### N.1.5 Decision, stated as a rule

**PRIMARY / BINDING**, replacing `design.md` §5.1's A5-frozen `[z_t]` control wherever it
appears: the P1 encompassing regression and the P2 `ΔR²_OOS` comparison are run with control set
`[z_t, a_t, a_t·z_t]`, i.e.

    Y_{t+h} − f^D_t  =  α + γ₁ z_t + γ₂ a_t + γ₃ (a_t·z_t) + β s_t + u_{t+h}     [P1, amended]
    ΔR²_OOS = R²_OOS(f^D, z_t, a_t, a_t·z_t, s_t) − R²_OOS(f^D, z_t, a_t, a_t·z_t)   [P2, amended]

with `β`/`ΔR²` on the **full** `s_dir` (not `s_shape` alone — `s_loc` stays in the estimand,
per §N.1.3) the binding DIR read-out for §7.6. V2c is re-stated on this residual, and `N` is
re-derived from it, not from the `[z_t]`-only figures in §D–§M.

**Reported, always alongside, never binding:** (i) the A5 `[z_t]`-only statistic, for continuity
with §D–§M; (ii) `s_shape` under option (b)'s construction; (iii) the raw uncontrolled `s_dir`
statistic. This "report every option, bind one" structure is not adopted because a compelling
case for a single option is absent — §N.1.4 makes one — it is adopted because it is this
document's own established discipline (`design.md` §5.1 already keeps the uncontrolled statistic
"nested under `uncontrolled`… reported but cannot be mistaken for the read-out"; the same
convention now applies one control-set deeper.

This resolves `design.md` §10/A6 from an open amendment into a settled, dated design decision.
The `design.md` edit implementing it is recorded in §N.5.

### N.1.6 What this decision requires before it can be exercised

The one number this decision needs and does not yet have: **the sd, and the V2c⊥ resolution
(λ⊥, `N*`), of `s_dir`'s residual on `[1, z_t, a_t, a_t·z_t]` at a real, trained generator.**
§H.3.3 measured this only for the zero-velocity null (residual sd 0.0413, by definition mostly
noise); §I.2/§L.3 bound it only indirectly, via `s_loc`'s sd under the weaker `[z_t]`-only
control. Neither is the number the amended P1/P2/V2c now need. It requires `dev_signals.npz`,
which has been asked for in six sections (§D.7, §E.5, §G.8, §I.6.3, §K.4, §L.7) and is still not
committed (`git ls-files` on this branch shows only `dev_smoke_signals.npz`). It is the first
item in §N.3's plan.

## N.2 The DIR / MAG scope decision

### N.2.1 Why this is not a resource contest between two tracks

Both families are currently blocked by the identical two INCONCLUSIVE triggers, on the identical
generator: §7.6(iv) (fidelity criterion (b), failing for the third consecutive run, §L.4) and
§7.6(i) (V2 resolution, §L.7/§M.7 — now four of five binding V2 flags fail). Neither family can
receive a verdict — DIR *or* MAG — until both clear, regardless of which is "prioritised." A
"pivot to MAG" and "continue on DIR" are not two different GPU-spend tracks; they are the same
generator and the same gates, with a downstream choice of which pre-registered target family the
eventual OOS regression is read against.

It is also important not to over-read what MAG's one positive result actually establishes.
`skill_d4`'s **+0.787 %** primary skill (CI [0.215, 1.305], `p_le_zero = 0.00275`, DM `t = 2.66`,
§L.1.3/§M.1) is, on §L.2.2's own words, *"a property of the GENERATOR, not of the transport
functional… It says nothing about L2/L3 for `s^mag`"* — it says the generator is not marginally
uninformative; it says nothing about whether the *transport statistic* `s^mag` adds anything over
arm D, which is the actual MAG-family hypothesis (`design.md` §2.2, §3.5). MAG is therefore not
"further along" toward answering its own commissioning question than DIR is toward answering
its — both are gated on the identical generator-quality problem, and neither transport-specific
signal (`s^dir` or `s^mag`) has been tested against arm D in a form that clears the design's own
gates.

### N.2.2 The case against pivoting the primary hypothesis to MAG

`design.md` §2.2 pre-registers DIR as *"the user's hypothesis. Primary"* and MAG as *"Secondary
**and positive control**."* Changing that now, after seeing which family happens to have a
*generator-level* positive result, is the family-level version of exactly the move this document
has caught and refused at the statistic level five times over (§E.2/§F.3's ACF tolerance-band
refusal, §G.6's `n_paths`-coupling fix, §H.2's disagreement-⇒-INCONCLUSIVE rule, §K.1.1's R3
pre-registration, and most recently §L.7/§M.7's *"no promotion of `s_shape` to the DIR read-out
because it clears V2c⊥"*). A late reclassification of which family is primary, made because MAG
is where the easy win currently sits, is the same threshold-shopping at a coarser grain and is
rejected on the same grounds.

The DIR-specific evidence, read correctly (§M.3, §M.7), does not support treating DIR as a dead
end either. Three consecutive runs of zero *positive* DIR evidence on the (uncitable) dev P1 is a
real, cumulative, bearish update on the *prior* — that much is not in dispute — but the one
instrument built to look at direction directly (`skill_d4`'s location channel) found the observed
CRPS penalty **2.2–3.3 σ below** what a purely uninformative location shift of the same magnitude
would cost (§M.3), implying a raw `ρ(m̂_t, Y) ≈ 0.035–0.048` — **above** `ρ_floor = 0.025`, not
below it — read together with `DIR:Sminus_vs_D`'s `ρ_partial = −0.046`, which is the signature of
content that is real but already duplicated by arm D (L3 redundancy), not of content that is
absent. Abandoning DIR now would mean walking away from the actual commissioning question at the
exact moment its own best diagnostic pointed at a specific, cheap, and as-yet-unrun test
(§N.3 item 1) rather than at a dead end.

Finally, MAG's own instrument is not in better shape to receive fresh investment than DIR's.
`s^mag`'s estimator carries four open V2b defects (§L.5, §M.5): the gate selects on one
seed-averaged bias statistic and grades on a noisier single-seed one; the bias screen is graded
against the **unsmoothed** analytic `AW₂²`, which systematically disadvantages `σ > 0` and has
left the frozen pair at `σ = 0` — de-selecting, in `design.md` §1.2's own words, *"the single most
important technical change in this design pass"*; `V2b_monotone_pass` now fails outright
(0.9589 against 0.99, a 2.29× resolution asymmetry); and the 5 % bias screen is itself applied to
a statistic whose seed-level sd is 3.5 %. "Pivoting to MAG" would mean pivoting into a transport
signal whose estimator has, if anything, more unresolved problems right now than `s_dir`'s.

### N.2.3 What the MAG result does earn

None of §N.2.2 is a reason to discount `skill_d4`. It is the first unambiguously positive finding
in the whole of problem 8, and it earns two concrete consequences that are adopted here regardless
of which family is primary. First, it reweights the fidelity-gap diagnosis: §L.4/§M.7 both note
that *"a model under-fit enough to lose 40 % of within-hour volatility clustering is an odd model
to deliver decisive conditional-scale-or-shape content"* — i.e. `skill_d4`'s pass makes the
"structural to marginal-velocity flow matching" explanation for the ACF amplitude deficit *more*
credible relative to plain under-fitting, which changes how the next fidelity experiment should be
read, not just run. Second, it means the generator-quality track (fidelity, calibration, V2) is
worth continuing to fund even on a pure DIR-only reading of the evidence, because the same
generator that would carry a DIR test has now been shown, independently, to be more than the
zero-velocity null it could otherwise have been mistaken for.

### N.2.4 Decision

1. **DIR remains the pre-registered primary hypothesis, unchanged.** No family-level pivot.
2. **MAG-specific estimator repair (the four V2b defects, reinstating the smoothed-AW basis) is
   deferred**, not abandoned. It does not gate any DIR-track work, so it should not consume
   attention or GPU time until a MAG-specific verdict is actually being finalised — i.e. after the
   shared fidelity/V2/capacity-ladder track below has run its course.
3. **The near-term work queue is shared infrastructure, not a MAG-vs-DIR resourcing choice**,
   because the same two gates (fidelity, V2 resolution) block both families identically. It is
   ordered by (i) what is free or cheap, (ii) what resolves a currently-live blocker for both
   families, and (iii) — among ties — what most directly tests the single highest-value open DIR
   question (L3-redundancy vs. absence of content). See §N.3.
4. **When the shared gates eventually clear, both families are tested together**, exactly as
   `design.md` §2.2 pre-registers two target families from one frozen protocol. There is no
   scientific or budgetary reason to compute only one once the generator, the OOS event stream and
   the surrogate nulls already exist for both; the marginal cost of the second family's regression
   is near zero next to the cost of getting there.

## N.3 Concrete next-step plan

Nothing below should be executed by this task — it is documentation/design work only, per the
governing instructions; items marked GPU require a separate RunPod process.

| # | action | cost | rationale |
|---|---|---|---|
| 1 | **Commit `dev_signals.npz`** (asked for in six prior sections) and run five free CPU measurements: (i) `ρ(m̂_t, Y)` directly — turns §M.3's z-score inference into a measured raw correlation; (ii) the shrunk-location CRPS scan over `λ ∈ [0,1]`; (iii) **the N.1.6 number** — `s_dir`'s residual sd and V2c⊥ (λ⊥, `N*`) on `[1, z_t, a_t, a_t·z_t]` at the real generator, under option (a)'s now-binding control; (iv) re-score `R5` at `ŝ_t/sd(W)` plus the level-optimised `R3` lower bound (§M.2), to settle the scale/shape attribution; (v) regress arm D's own residual on `a_t·z_t` to test directly whether the replicated arm-D `z_t` under-fit (§N.1.2) is sufficient by itself to produce the `S`-vs-`D` gap seen in the dev P1 table | minutes, CPU | zero-cost, and (iii) is the input the A6 decision has been waiting six sections for and has never been computed at a real generator |
| 2 | **Epoch-checkpoint the ACF amplitude at 10/20/40 epochs** (§J.3.4 item 2, still unbuilt) | ~1 GPU-h | the only cheap discriminator left between "under-fit" (ladder is the lever) and "structural" (a design change is needed) for the fidelity blocker **shared by both families** — run this regardless of the DIR/MAG weighting, since it gates both |
| 3 | **Capacity ladder (§3.3, 18 runs) — conditional on item 2.** Run only if item 2 shows the ACF amplitude rising with epoch count. If it is flat, do **not** spend the 12 GPU-h; instead scope a design-change amendment (stochastic-volatility or heavier-tailed reference measure, or a per-path latent) as its own design pass — out of scope for a parameter sweep | ~12 GPU-h, conditional | §L.4/§M.7 already identify this fork; `skill_d4` (§N.2.3) shifts the prior toward "structural," which makes the conditioning explicit rather than spending unconditionally |
| 4 | **`N ∈ {256, 512, 1024, …}` sweep, at two generator seeds, per readout coordinate** (§L.3, §M.6) — **re-derived under the option-(a) control set's residual** (item 1(iii)'s output), not the `[z_t]`-only `N*` = 340–442 already measured, which no longer describes the binding statistic | <1 GPU-h, after item 1 | the A6 resolution changes what this sweep is measuring; reusing the old numbers would size `N` for the wrong estimand |
| 5 | **MAG-specific V2b repair** (§L.5's three defects + §M.5's noisy bias screen; amend §7.2 so the bias target is the *smoothed* analytic `AW₂^{(σ)}`, or select `σ` on stated other grounds) | ~1 h + 10 GPU-min | deferred per §N.2.4 item 2 — needed only once a MAG-specific verdict is being finalised, not before |
| 6 | **V0 (recovery), V1 (size/sharp control), V4 (surrogate size), and the V3 re-run** on the final measured geometry | few GPU-h | required by `design.md` §7.6 clause 1 regardless of which family is reported; still entirely unrun since the design's inception |
| 7 | **The frozen multi-instrument protocol** — both DIR (primary, under the option-(a) control set) and MAG (secondary + positive control) computed from the same OOS pass, per §2.2 | 60–120 GPU-h | only after 1–6 clear; **do not rent the instance before then** |

## N.4 What remains genuinely open, stated honestly

- **Whether option (a)'s residual clears V2c⊥ at any GPU-affordable `N` is not known.** It has
  been measured only on the zero-velocity null (where the answer is definitionally near-pure
  noise) and bounded only indirectly on the trained generators. This is the reason item 1 in
  §N.3 is first, not a gap papered over by the decision in §N.1.
- **Whether the §7.4(b) fidelity deficit is under-fitting or structural to marginal-velocity flow
  matching is undetermined.** §L.4/§M.7 say `skill_d4` "shifts weight" toward structural; that is
  a qualitative update on a prior, not a measurement, and the only run that would measure it
  directly (§N.3 item 2) has not happened.
- **The raw `ρ(m̂_t, Y) ≈ 0.035–0.048` figure is an inference from a CRPS-penalty back-solve under
  an assumed parametric noise model, not a direct measurement** — §M.3 flags this explicitly, and
  it should be verified by the direct regression in §N.3 item 1(i) before it is treated as
  established rather than suggestive.
- **Whether the transport-specific statistics `s^dir` or `s^mag` add anything over arm D has not
  been tested for either family**, at any control set, at any generator. `skill_d4` is a
  generator-fidelity finding; the L2/L3 test for both signals is still entirely downstream of the
  gates this section leaves open.

## N.5 What this section changes procedurally

This section resolves `design.md` §10/A6 (control set — settled in favour of option (a), primary,
with (b) and the raw statistic reported; see the corresponding dated resolution added to
`design.md` §10) and answers the DIR/MAG scope question `gate_stage_results.md` §L.7/§M.7 raised
alongside it (DIR remains primary; MAG-specific repair deferred; shared infrastructure work
proceeds regardless — §N.2.4). `ROADMAP.md`'s "Next step" table is updated to `design.md` §N.3's
ordering. No code was changed and no GPU was used to produce this section; `dev_signals.npz`
remains uncommitted and is the first action in the plan above, to be run by whoever next has
RunPod access.
# O. `dev_signals.npz` completed, the four free measurements built, and two V2b/design
defects fixed (2026-08-11, code only)

**This section is a changelog, not a measurement**, in the same sense §K was: it implements
§M.7's action item 1 (the four free CPU-only measurements, on top of a genuinely complete
`dev_signals.npz`) and two further defects the design flagged for a fix pass — the V2b bias
screen's blindness to its own estimation noise (§M.5) and the bias screen's use of an invalid
target for smoothed (`sigma > 0`) candidates (§L.5 item 2, §M.4 item 2). **No GPU run was made,
no real market data was loaded or touched, and no number in this section is a property of the
generator, the real BTCUSDT data, or a real V2 sweep.** Every number quoted below is either (a)
reproduced from a toy/synthetic self-test with known ground truth, or (b) from small,
explicitly-labelled local GPU toy checks on synthetic Gaussian/Brownian data (the same class of
object `p8_gate_v2.py`'s own toy functions already use) run to sanity-check a mathematical
argument — never on real prices, never training or sampling the generator. Code:
`research/problem8_synthetic_transport/p8_gate_run.py`, `p8_gate_v2.py`, `p8_skill.py` (all
modified), `p8_dir_clarify.py` (new). All self-tests below are re-run with `python p8_skill.py`,
`python p8_gate_v2.py selftest`, and `python p8_dir_clarify.py selftest` — all CPU-only except
one already-existing tiny GPU integration check in `p8_gate_v2.py`'s own module, seconds each.

## O.1 The premise in the task that produced this section was half right — the save call already
existed; two of the fields it needed did not

`cmd_dev` already ended with `np.savez_compressed(OUT / f"{out_tag}_signals.npz", **sig,
blocks=b_te)` before this pass — the *code path* that writes a `_signals.npz` file is not new.
What is true, and is exactly why `git ls-files` shows only `results/dev_smoke_signals.npz`
committed and never `results/dev_signals.npz` (asked for in **six** prior sections: §D.7, §E.5,
§G.8, §I.6.3, §K.4, §L.7/§M.7): **the realised outcome `Y` was computed locally inside `cmd_dev`
(`y = s.targets(b_te)`, used to build `e_dir`/`e_mag` and the `dev_p1_diagnostic` block) but was
never added to the `sig` dict that gets saved** — so every one of the three real dev-scale runs
so far would have written a `_signals.npz` missing the one array all four of the free
measurements need. `w_tr` (the training-region shape-reference atoms `ShapeCRPS` is built from)
had the same gap. Both are local variables in `cmd_dev` already; the fix is additive (new keys on
an existing save call), not a new save mechanism.

## O.2 Task A — what `cmd_dev` now saves

`np.savez_compressed` at the end of `cmd_dev` (`p8_gate_run.py`) now additionally writes:

| key | what | why the four measurements need it |
|---|---|---|
| `Y_ret`, `Y_rv`, `Y_logrv` | `s.targets(b_te)`'s three target series, raw units | the realised outcome every measurement is scored against |
| `w_tr` | the training-region pooled standardised outcome atoms `ShapeCRPS` is built from | rebuilds the exact CRPS reference family (R3/R4/R5) offline, without reloading any bar data |
| `atom_sd` | `w_tr.std()` | the §M.2 R5 fix; also a same-run cross-check against `p8_skill.ShapeCRPS.atom_sd` |
| `H`, `train_block_lo/hi`, `eval_block_lo/hi`, `rho_floor` | scalars | make the npz self-describing without parsing `gate_dev.json` |

Everything already being saved (`s_dir_a/b`, `s_mag_a/b`, `s_static`, `s_minus`, `z_t`, `a_t`,
`s_loc`, `s_disp`, `s_shape_a/b`, `D_ret`, `D_lrv`, `sigma`, `mu_mean`, `mu_sd`, the `crps_*`
arrays, `pit`, `cov50`, `cov90`, `blocks`) is unchanged. `p8_dir_clarify.load()` checks for the
full required field set and raises a specific, actionable error naming exactly this fix if an
older-format npz is ever pointed at it.

## O.3 The R5 fix (§M.2), implemented at the source rather than only in the analysis script

`p8_skill.ShapeCRPS` gains `self.atom_sd = float(w.std())`. `cmd_dev`'s R5 computation —
previously `shape_ref.crps(y_np, m_hat, s_hat)`, whose effective width is `atom_sd * s_hat` (not
`s_hat`, because `w_tr`'s atoms are not standardised: `atom_sd ≈ 1.19` on real BTCUSDT per §M.2)
— is now `shape_ref.crps(y_np, m_hat, s_hat / shape_ref.atom_sd)`, whose law has sd exactly
`s_hat`, matching design amendment A7's stated definition of R5 ("location **and scale** from the
generator"). The pre-fix value is retained as `crps_ref_shape_locscale_unstd` (a new saved field)
so the correction's effect size is always re-derivable, never silently overwritten; a new
`skill_d4.shape_reference.r5_correction` block in `gate_dev.json` reports both means directly.
`p8_skill._t_shape_locscale_standardised` is a new self-test: it confirms `crps(y, loc,
s/atom_sd)` on the raw (non-unit-sd) atom set is bit-identical to `crps(y, loc, s)` on a
pre-standardised copy of the same atoms (the two must define the same law), and that the old and
new calls differ by exactly `atom_sd` **at the one point where CRPS is exactly proportional to
scale** (`y == loc`, where `(y-loc)/scale = 0` for every scale, so the estimator's nonlinear term
drops out and the ratio is provably exact rather than approximate). `d4_report`'s
`locscale_vs_location` (scale channel) and `model_vs_locscale` (shape channel) comparisons pick up
the fix automatically, since `cmd_dev` passes the corrected array under the same dict key `d4_report`
already reads.

**What this does not do.** It fixes the array `cmd_dev` computes prospectively; it does not
retroactively correct the committed `results/gate_dev.json` from run 3, whose R5-derived numbers
(§M.2's own re-derivation from raw CRPS means) remain the authoritative record of what that run
showed. The next `dev` run will compute R5 correctly from the start.

## O.4 Task B — `p8_dir_clarify.py`, the four measurements

New file, CPU-only, no GPU/torch import at all. Consumes `results/dev_signals.npz` (falls back to
a clear, actionable `FileNotFoundError` naming the exact command to run first if it is absent —
which, as of this commit, it still is). Four functions, one per measurement named in §L.7/§M.7's
action item 1:

1. **`measurement_1_rho_mhat_y`** — `rho(m_hat, Y)` directly (moving-block bootstrap CI, block =
   24 events, matching `p8_skill.py`'s own inference discipline), plus the **partial** version
   `rho(m_hat, Y - D_ret)`, which is what separates "no directional content" from the **L3
   redundancy** reading §M.3 flagged as the live DIR failure mode (`DIR:Sminus_vs_D`'s already-
   negative partial rho in the run-3 `gate_dev.json`).
2. **`measurement_2_shrunk_location_scan`** — scores `lambda * m_hat` against R3 for a grid of
   `lambda` (default −0.3 to 1.5) and reports the skill-maximising `lambda*`. An **interior**
   optimum (0 < lambda* < 1, beating both `lambda = 0` and `lambda = 1`) is the direct,
   measured version of §L.1.4(b)/§M.3's inferred shrinkage coefficient (`beta = (P-p)/2P`, which
   was derived from an *assumed* pure-noise CRPS penalty rather than measured).
3. **`measurement_3_residual_on_controls`** — OLS of `s_dir` (both the single-draw and the
   two-draw mean, the latter matching V2c-real's own denoising convention) on the nested control
   sets `[]`, `[z_t]`, `[z_t, a_t]`, `[z_t, a_t, a_t*z_t]`, reporting residual sd and R² at each
   stage against `s_loc`'s own sd as the benchmark. This is §H.3.3's computation
   (`p8_review_fixes.py` block G.4d), which only ever ran on a **symbolic zero-velocity null**,
   now built to run on the **real trained generator's saved output** — exactly the missing input
   design.md §10/A6's control-set decision has been waiting for since §H.4.
4. **`measurement_4_r5_rescore`** — recomputes R3/R4/R5 (both the pre- and post-§M.2-fix versions)
   from the raw saved ingredients, independent of which `cmd_dev` version wrote the npz; reports
   the corrected scale-channel and shape-channel skill splits side by side with the pre-fix
   numbers; and computes the **level-optimised R3 lower bound** §M.2/§M.7 asks for — fits a single
   scalar `lambda` to `lambda * sigma_hat*sqrt(H) * W`'s own **level** (not just its shape) by
   minimising mean CRPS on the eval window, then re-scores the model against that stricter
   reference. If the primary `model_vs_marginal_shape` skill survives against this bound, that is
   materially stronger evidence of real conditional content than survival against the un-optimised
   R3; if it collapses, most of the headline is explained by train→eval level drift.

**Self-tests** (`python p8_dir_clarify.py selftest`, all passing, toy data with known ground
truth, no GPU): `measurement_1` recovers a planted `m_hat`-vs-`Y` correlation with a CI excluding
zero, returns a CI straddling zero when `m_hat` is independent noise, and correctly shows the L3
signature (large `rho_raw`, `rho_vs_D_residual` collapsing to ≈0) when arm D is constructed to
already know `m_hat` exactly; `measurement_2` finds an interior shrinkage optimum for a
deliberately overconfident (SNR = 0.4) `m_hat` and finds the optimum at/beyond `lambda = 1` for a
well-calibrated one; `measurement_3` shows the residual sd collapsing toward `s_loc`'s own scale
when `s_dir` is built with known `z_t`/`a_t*z_t` structure, and staying flat when it is built with
none; `measurement_4` confirms the R5 fix changes the scale-channel number (by a factor
matching the planted `atom_sd`) while leaving the primary `model_vs_marginal_shape` comparison
untouched (it never references R5), and recovers a planted train→eval level-drift factor via the
level-optimisation grid search to within the grid's resolution.

**Exactly what to run once `dev_signals.npz` exists** (§O.7 below spells out the full sequence):

```
python p8_dir_clarify.py
```

writes `results/dir_clarify.json` and prints it. Runtime: seconds, CPU-only, on ~3,000 events.

## O.5 Task C(i) — the V2b bias screen now accounts for its own estimation uncertainty

**Finding, confirmed and unchanged from §M.5**: the admissibility screen in `p8_gate_v2.select_v2b`
compared a raw point estimate (`bias_abs`, the seed-mean of `rel_bias_at_1p4`) against the design's
5% tolerance with no reference to its own noise, even though `_cell_stats` never even computed that
noise. At the run-3 selected cell the per-seed biases spanned `[−0.066, +0.011]` — a seed-to-seed
sd of ~3.5%, **larger than the 5% tolerance being checked against** — so cells were being excluded
at well under one standard error beyond the tolerance (`(16, 0.5)` at 0.59 SE, `(24, 0.5)` at
0.89 SE, per §M.5).

**Fix.** `_cell_stats` now reports `bias_sd`/`bias_se` alongside `bias`/`bias_abs`. A new
`_bias_admissible(cell_stats, tol, confidence)` implements a **one-sided test at a stated
confidence level** (`SEL_BIAS_CONFIDENCE = 0.90`, a Student-t critical value at `n_seeds − 1`
degrees of freedom — conservative for the small seed counts this gate uses, and it correctly
degrades to the raw point-estimate comparison when `n_seeds <= 1`, since there is no SE to test
against with a single draw): a cell is excluded only if there is at least 90% one-sided confidence
its **true** bias exceeds the tolerance, not merely because its point estimate does. This is the
same "give near-ties the benefit of the doubt" principle A8 already applied to the *resolution*
statistic (`SEL_TIE_SE`), now applied to the statistic that actually gates admission. The screen
still has real power: a cell that is confidently over tolerance (small SE) is still excluded —
verified by a dedicated self-test pair (`noisy_over_tol` admitted, `confident_over_tol` excluded,
same point-estimate bias, different SE).

**A second, related defect from §L.5 item 1 is fixed in the same pass**, because leaving it would
have kept the newly-SE-aware screen disconnected from the number the verdict block reports:
`V2b_bias_pass` used to read `aw_rate(B, SG)`'s N=256 row — 24 replications, a *different* seed and
a *different* statistic than the 48-reps-×-4-seeds figure `select_v2b` actually screened on, which
is exactly why the two could (and did, at ~3σ) disagree. `V2b_bias_pass` now reads `pick["bias"]`/
`pick["bias_se"]` — the **same** statistic the selection used — graded by the same one-sided test,
so a `pass` here can never again be inconsistent with what was actually selected. `aw_rate`'s
N=256 row is retained as `v2b_rate_bias_at_256_cross_check` for comparison, not as the graded
value. The flag's `consequence` string is also corrected: it no longer unconditionally claims "no
configuration in the sweep met it" on a failure (§M.5's second bullet: that string was already
false in the run-3 output, since two cells did meet the raw 5% tolerance).

**Self-tests** (`python p8_gate_v2.py selftest`): the pre-existing worked examples (§J.1's numbers,
tie-breaking, decisive-margin override, ladder widening, instability audit) are replayed at
`sigma = 0`, where the screen is a valid test (moved from `sigma = 0.5` — see §O.6 for why); two
new tests confirm the SE-aware admission/exclusion behaviour directly. All pass.

## O.6 Task C(ii) — the s_mag/aw2_smoothed finding is CONFIRMED, not a misreading, and now has a
proof, not just a circumstantial argument

**Question posed**: is `aw2_smoothed` silently failing to apply real smoothing, or was §L.5/§M.4's
finding a misreading?

**Answer: the finding was correct, and the numerical mechanism is not the defect.** Read directly
(`p8_transport.aw2_smoothed`), `sigma > 0` genuinely draws fresh Gaussian noise (device-independent,
per amendment A8) and adds it to both the simulated and realised paths before the nested solver
runs — confirmed by a small local GPU toy check (`aw_run` at the design's actual `N=256, K=128`
operating point, reduced replications, no real data): `sigma ∈ {0.0, 0.25, 0.5}` produce
numerically different outputs at every bin count tried, and the direction (`rel_bias` trending less
positive / more negative as `sigma` rises, e.g. at `bins=16`: −0.013, +0.005, −0.047 over 16 reps —
noisy at this rep count, but the same sign pattern §4.2/§M.4's higher-powered 48-rep×4-seed sweep
found) is consistent with, not contrary to, what follows. **The actual defect is exactly where
§L.5 item 2 and §M.4 item 2 located it: the *target* the bias screen grades a smoothed estimator
against is invalid, not the estimator itself** — and this pass adds a proof of that, not just the
circumstantial evidence (differing bias signs across bin counts, the observed direction) §L.5/§M.4
already had.

**Proof.** For equal-`sigma` Gaussian smoothing applied independently to two path laws `mu`, `nu`,
`AW_2^{(sigma)}(mu, nu) <= AW_2(mu, nu)` — smoothing can only weaken an adapted-Wasserstein
distance between two laws, never strengthen it, when both sides are smoothed by the *same* kernel.
*Construction*: take any bicausal coupling of `mu` and `nu` that achieves `AW_2(mu, nu)`, and
independently couple the two (same-scale, independent) smoothing kernels comonotonically (i.e.
apply the *same* realised noise draw to both the simulated and realised legs at each step — a
valid choice since both kernels have the identical law `N(0, sigma^2)` at each step, and this
choice is itself causal/adapted, since it depends on nothing beyond the current step). This is one
*feasible* bicausal coupling of the smoothed laws `mu*K_sigma` and `nu*K_sigma`, so the smoothed
distance — the infimum over ALL couplings — is at most this feasible coupling's cost, which is
identical to the unsmoothed coupling's cost (the shared noise term cancels exactly in the position
difference at every step). Hence `AW_2^{(sigma)}(mu, nu) <= AW_2(mu, nu)`, with equality only in
degenerate cases. **A smoothed estimator reading below `aw2_analytic` — exactly what the run-3
sweep showed at every bin count where the bias was negative — is therefore the mathematically
expected direction of a correct estimator, not evidence of an error**, and grading it as biased
for doing so — which is precisely what a screen that always compares against the *unsmoothed*
`aw2_analytic` does — structurally disadvantages smoothing regardless of how well the estimator
performs. This confirms §L.5/§M.4's diagnosis on first-principles grounds rather than only on the
observed (and, at small sample, noisy) sign pattern.

**What this proof does not establish**, stated so it is not mistaken for more than it is: the
*exact* finite-`(N, K, bins)` value a correctly-smoothed estimator should converge to. The
estimator, as implemented, adds *independent* per-atom noise to two *position-binned* empirical
clouds — the Hou / Larsson–Park–Wiesel construction that is consistent for `AW_2^{(sigma)}(mu, nu)`
as `N, K -> infinity`, but deriving its exact closed form at the design's actual, finite `(N, K,
bins)` is a separate, harder problem (the smoothing genuinely interacts with the bin-conditioning
DP recursion, which — unlike the `sigma = 0` case, where the raw position process is Markov — no
longer conditions on a sufficient statistic once `sigma > 0`, since a fresh, non-cumulative noise
term is added independently at every step). **This pass does not attempt that derivation**;
guessing at a new closed form inside frozen gate code, under time pressure, was judged a worse risk
than leaving the target undefined and honestly exempting `sigma > 0` from the test it does not have
a valid target for. This is explicitly option (ii) of the two `gate_stage_results.md` §M.4 itself
named: *"select sigma on a criterion other than bias against an unsmoothed target, and say so."*

**Fix, matching the option chosen.** `_cell_stats` gains `bias_screen_applicable =
(sigma == 0.0)`. `_bias_admissible` always returns `True` for cells where this is `False`: `sigma >
0` candidates no longer compete on bias against a target that is not valid for them, and instead
compete purely on **resolution** (`res_25pct`) and, unaffected by any of this, **monotonicity**
(`V2b_monotone_pass`, a same-sigma same-estimator rank-ordering check that does not need an
absolute target). A dedicated self-test confirms the mechanism: two `sigma = 0.5` cells with a
~9× bias difference (the exact §J.1 numbers, replayed at `sigma = 0.5`) are now **both** admitted,
and the winner is decided by resolution alone; a mixed sweep confirms a `sigma = 0` cell with the
same bias is still excluded while its `sigma = 0.5` counterpart is not.

**Consequence for the next real sweep, stated honestly**: this fix does not predict that the next
V2b sweep will select a smoothed pair — `(16, 0.0)` might still win on resolution once freed to
compete honestly, and given §L.4's finding that discretisation is not what is limiting the
generator, there is no strong prior either way. What the fix changes is that the *choice* will now
be made on grounds that are actually valid for every candidate, rather than one that structurally
excludes half the design space (`sigma > 0`) on a test result that a correct estimator is expected
to produce.

## O.7 Exactly what the next GPU run needs to do differently

In order, on a fresh RunPod (or any CUDA) instance, from `research/problem8_synthetic_transport/`:

```
# 1. Regenerate gate_v2.json with the C(i)/C(ii) fixes active (~10-15 GPU-minutes,
#    per §K.2.4's cost estimate -- the sweep itself is unchanged, only the
#    selection/grading logic is).  This MAY select a different (bins, sigma)
#    pair than run 3's (16, 0.0) -- that is expected and is the point.
python p8_gate_v2.py

# 2. Run `dev` against the freshly-resolved config.  This is the FIRST run that
#    will write a COMPLETE results/dev_signals.npz (Y_ret/Y_logrv/Y_rv, w_tr,
#    atom_sd now included; see §O.2) and the FIRST run whose R5-derived numbers
#    (skill_d4's scale/shape channels) are computed with the §M.2 fix.
python p8_gate_run.py dev

# 3. IMMEDIATELY run the four free measurements against the saved signals.
#    CPU-only, seconds -- no reason to wait for a separate session.
python p8_dir_clarify.py

# 4. Commit the results.  dev_signals.npz is NOT gitignored (only *_models.pt
#    and *.lock are, per .gitignore) -- check its size before committing; if it
#    is large, that is expected (it now carries w_tr, ~O(10^4) floats, on top
#    of the ~25 per-event arrays already saved) and should still be committed,
#    since retrieving/regenerating it is precisely what six prior sections
#    could not do.
git add results/gate_v2.json results/gate_dev.json results/dev_signals.npz \
        results/dir_clarify.json
git commit -m "..."
```

**Then, a human/adversarial-verification session should**: (a) re-run the arithmetic in
`results/dir_clarify.json` by hand against the raw npz, in the style of every prior adversarial
pass in this document; (b) feed measurement 3's residual-on-controls result into design.md §10/A6's
still-open control-set decision (options a/b/c), which per §L.7/§M.7 has been deferred through six
sections and is a **commissioning decision for the user**, not something this pass or any future
automated pass should take unilaterally; (c) feed measurement 1/2's results into whether the DIR
family's L3-redundancy reading (§M.3) is confirmed or overturned; (d) check whether `gate_v2.json`'s
newly-resolved `(bins, sigma)` pair changed at all, and if it did, note that every `s_mag`-derived
number needs re-reading against the new pair per amendment A1's discipline.

## O.8 What this pass explicitly does not do

- **No GPU run was made.** Every number in this section is either a toy self-test result or a
  small, explicitly-labelled local sanity check on synthetic data — never real BTCUSDT prices,
  never a trained generator. `results/dev_signals.npz` still does not exist; §O.7 is what creates
  it.
- **The exact closed-form smoothed-`AW_2` target is not derived** (§O.6). `sigma > 0` candidates
  are exempted from the bias screen, not given a corrected one. This remains open.
- **V2b's monotonicity check is not folded into the selection's admissibility stage** (§L.5 item 3:
  `V2b_monotone_pass` failed at the run-3 frozen pair). This pass does not touch it — it is a
  separate, not-yet-diagnosed defect in the monotonicity check's own construction (the analytic
  target it correlates against is *also* the unsmoothed one, so the same invalidity may apply
  there too; that has not been established and is flagged rather than guessed at).
- **The A6 control-set decision is still open**, and remains explicitly a decision for the user
  (§J.4, §L.7, §M.7) — this pass builds the measurement (measurement 3) that decision has been
  waiting for, but does not take the decision.
- **The capacity ladder, V0, V1, V4, and the re-run of V3 remain unrun**, exactly as §L.7/§M.7 left
  them, and remain gated behind the A6 decision per §L.7's item 5 / §M.7's item 5.
- **No tolerance band on §7.4(b), no movement of `rho_detectable`, no promotion of `s_shape` to the
  DIR read-out, and no quoting the scale/shape attribution of `skill_d4` without the R5 fix
  applied** — all standing prohibitions from §E.2/§F.3/§I.3/§J.4/§M.7 continue to hold.

---

# P. Fourth dev-scale round — the first DIRECT DIR measurements, and the arm-D finding that re-reads §D–§N (2026-08-11)

**This interprets `results/dir_clarify.json`, `results/dev_signals.npz` and `results/gate_dev.json`
at commit `a99d238`** — the fourth dev-scale round, and the first with (i) the A6-resolved wider
control set, (ii) the two §O V2b fixes active, (iii) a genuinely complete `dev_signals.npz` (asked
for in **eight** prior sections: §D.7, §E.5, §G.8, §I.6.3, §K.4, §L.7, §M.7, §N.3), and (iv) §O's
four measurement scripts executed against it for the first time.

**Verdict up front, because it inverts the reading the raw numbers invite.** Measurement 1's
"significantly negative residual-vs-D" is **not evidence about direction in either sign**: it is
**96 % a measurement of how much arm S's location prediction agrees with arm D's**, in a run where
**arm D's return head has an out-of-sample R² of −0.41** — worse than forecasting zero. Measurement
3's "3.45×, transport content survives the full controls" is **true, correct, and not in tension
with A6** — what survives is `s_shape`, which the symbolic null-model calculation A6 partly rested
on could not have contained, because that calculation was performed on an affine map where
`s_shape ≡ 0` by construction. The two measurements tell **one consistent story**: transport-
specific *variation* is real and resolvable; transport-specific *predictive content* is zero to the
resolution available.

Every number below is re-derived independently of `p8_dir_clarify.py` and `p8_gate_run.py` by
`research/problem8_synthetic_transport/p8_verify_section_P.py` (new, read-only, numpy-only, ~20 s,
prints `ALL CHECKS PASS`; 21 assertions, all passing). It consumes only the two committed artefacts.

| block | run 3 (§L) | run 4 (this) | verdict |
|---|---|---|---|
| `calibration.pass` | true (disp 0.976, paired ODE drift 2.85 %) | **true** (disp 0.977, cov90 0.894, cov50 0.544, paired drift **2.36 %**) | **PASS** |
| `skill_d4.pass` | true | **true** (primary +0.852 %, CI [+0.253, +1.420], `p_le_zero` 0.0015, DM t 2.79) | **PASS** |
| `skill_d4.directional_component_significant` | false (loc −0.572 %) | **false** (loc **−0.577 %**, CI [−1.032, −0.173]) | replicated |
| `v2c_real_s_dir.pass` (⊥ on `[z]`) | false, λ⊥ 0.7997, `N*` 442 | **false**, λ⊥ **0.8257**, `N*` 366 | **FAIL by 4.9 %** |
| **`v2c_real_s_dir` on the A6 control set** | *(never measured)* | **false**, λ **0.8214**, `N*` **377** | **FAIL by 5.4 %** — §N.1.6's missing number |
| `v2c_real_s_shape.pass` | true, λ⊥ 0.9279 | **true**, λ⊥ 0.9382, `N*` 107 | **PASS** |
| `v2c_real_s_mag.pass` | true | **true**, λ⊥ 0.9775, `N*` 37 | **PASS** (new smoothed estimator) |
| `fidelity.pass` | false, 1/10 lags | **false, 1/10 lags** (lag 9 only), legs agree | **FAIL**, 4th consecutive |
| V2b frozen pair | (16, 0.0) — unsmoothed | **(24, 0.25) — SMOOTHED** | §O.6's fix works (§P.4.3) |
| dev P1, DIR:S_vs_D | t = +0.16 | t = **−1.38** | sign flipped again (§P.4.5) |
| dev P1, MAG:S_vs_D | t = 2.19 | t = **2.81** | first crossing of the design's own operating level — **and artefactual** (§P.4.2) |

---

## P.1 Measurement 1 — "raw ≈ 0, residual-vs-D significantly negative" is a fifth pattern, and it is about arm D

### P.1.1 The statistic is not quite what its name says, and the difference is the whole finding

`measurement_1_rho_mhat_y` reports two numbers:

| quantity | value | 95 % CI | abs(z) |
|---|---|---|---|
| `rho_raw` = `corr(m̂_t, Y_{t+h})` | **+0.0038** | [−0.048, +0.055] | 0.14 |
| `rho_vs_D_residual` = `corr(m̂_t, Y_{t+h} − f^D_t)` | **−0.0729** | [−0.145, −0.0086] | 2.10 |

The second is described in `p8_dir_clarify.py`'s own docstring as "the **partial** version", and the
task that commissioned this section describes it as "the correlation **after controlling for** what
the comparison forecaster D already predicts". **Neither description is accurate, and the
inaccuracy is load-bearing.** It is not a partial correlation and nothing is residualised on
`f^D`. It is the correlation of `m̂_t` with the *differenced* series `Y − f^D`, i.e. with `f^D`'s
coefficient **forced to exactly 1**. That is deliberate — it is precisely the moment design §5.1's
primary test P1 is built on, `E[(Y_{t+h} − f^D_t)·s_t] = 0` — but it means the statistic inherits
every property of `f^D`, including its errors.

### P.1.2 The exact decomposition — 96 % of the negative number is agreement with arm D

Since `Cov(m, Y − D) = Cov(m, Y) − Cov(m, D)`, the reported statistic decomposes **exactly** (not
approximately; it closes to 1e−6):

    rho(m, Y−D)  =  rho(m,Y)·sd(Y)/sd(Y−D)   −   rho(m,D)·sd(D)/sd(Y−D)
      −0.072876  =        +0.003203          +        −0.076079

with `rho(m̂, f^D) = +0.1424`, `sd(Y) = 0.006831`, `sd(f^D) = 0.004327`, `sd(Y−f^D) = 0.008098`.

**96.0 % of the statistic's magnitude is the second term** — the term that contains no information
about the market at all. It measures how much the generator's conditional-mean prediction agrees
with the baseline forecaster's point forecast. Two networks with the same backbone, the same `F_t`,
the same seeds and the same training budget (design §3.2 specifies exactly this matching) will
agree; here they agree at ρ = 0.14. The "truth" term — the only part that is about `Y` — is
**+0.0032**, i.e. one twenty-third of the headline and of the *opposite* sign.

### P.1.3 The reason the agreement term is not harmless: arm D's return head has OOS R² = −0.41

| arm D, **return** head (the DIR baseline) | value |
|---|---|
| `sd(f^D) / sd(Y)` | **0.633** |
| `rho(f^D, Y)` | **−0.0032** |
| OOS `R² = 1 − MSE/Var(Y)` | **−0.4059** |
| optimal shrinkage `Cov(f^D,Y)/Var(f^D)` | **−0.0050** |
| `rho(Y − f^D, f^D)` (0 for an efficient forecast) | **−0.5370** |
| arm D, **log-RV** head (the MAG baseline), for contrast | |
| `rho(f^D_lrv, Y_logrv)` / OOS `R²` / optimal shrinkage | **+0.594 / +0.285 / +0.695** |

**Arm D's directional head emits a forecast with 63 % of the outcome's amplitude and essentially
zero correlation with it.** Its out-of-sample MSE is **1.41× the unconditional variance**; the
best linear use of it is to multiply it by ≈ 0. This is not a marginal calibration wobble — it is a
baseline that is *worse than a constant*, and it is the object every `S vs D` statistic in §D, §I,
§L, §M and §N has been measured against.

The contrast with the same network's log-RV head is the diagnosis: the architecture, the data, the
training loop and the information set are all fine — the **conditional-mean head over-fits**. That
is a *predicted* failure. Design §3.3 computed 9.41 parameters per independent sample at the `mid`
rung, called it "on the wrong side of the over-fitting rule of thumb", and stated that the rung
"is validation-selected rather than asserted" and that `small` is "a live candidate and not a
formality". **The capacity ladder has never been run** (§D.6, unchanged through five sections);
`mid` was asserted in all four runs. This is the first measurement that shows the asserted rung
actually costing something, and it costs it on the baseline rather than on the generator.

### P.1.4 Ruling out the alternatives the pattern could have been

The commissioning question asks whether this is a real negative effect, or an artefact of how D
relates to `m̂`, or a sign/construction issue, or residualisation over-fitting. Taking them in turn,
with evidence rather than plausibility:

- **"A real, if small, negative effect once redundancy with D is accounted for" — REFUTED.** A real
  negative effect requires `rho(m̂, Y) < 0`. It is **+0.0038**, and the CI [−0.048, +0.055] is
  centred on zero. The negativity exists only in the differenced series, and §P.1.2 shows where it
  comes from. A signal cannot be anti-informative about an outcome it is uncorrelated with.
- **"An artefact of how D itself relates to `m̂`" — CONFIRMED, and quantified exactly.**
  `rho(m̂, f^D) = +0.1424`; the term it generates is −0.0761 against an observed −0.0729.
- **"A sign or construction issue" — NO.** The decomposition is an algebraic identity and closes to
  1e−6; `p8_dir_clarify.py`'s implementation is a plain `np.corrcoef` on `Y − D_ret` and matches.
- **"Over-fitting in the residualisation, given 3,000 events and a nonlinear D" — not in the
  literal sense, but the deeper version is right.** There *is* no residualisation on `f^D` in
  measurement 1 — that is the point of §P.1.1. But the underlying concern (a nonlinear network
  fitted on the same `F_t`, entering a low-`n` comparison) is exactly what §P.1.3 measures, and the
  fix costs one degree of freedom out of 3,000:

**Enter `f^D` as a free regressor rather than differencing it out, and every DIR statistic in the
run collapses to noise:**

| signal | P1 as designed: `e ~ s + [z, a, a·z]` | P1 with `f^D` free: `e ~ s + [z, a, a·z] + f^D` |
|---|---|---|
| `m̂_t` | t = **−2.673**, ρ = −0.0709 | t = **+0.245**, ρ = **+0.0057**, CI [−0.043, +0.053] |
| `s_minus` (= S⁻) | t = −2.135, ρ = −0.0581 | t = +0.707, ρ = +0.0165, CI [−0.034, +0.064] |
| `s_loc` | t = −1.693, ρ = −0.0413 | t = +0.778, ρ = +0.0159 |
| `s_dir` (primary) | t = −1.572, ρ = −0.0485 | t = −0.467, ρ = **−0.0120**, CI [−0.064, +0.045] |
| `s_shape` | t = −0.816, ρ = −0.0309 | t = −0.583, ρ = −0.0170, CI [−0.072, +0.042] |

Note also that even *before* the correction, `|t| = 2.10` (bootstrap) / `2.673` (NW, A6 controls)
does not reach the design's own operating level `|t| ≥ 2.4977` at `α = 0.0125` under the bootstrap
inference the design makes primary — §E.1's third correction, applied for the fourth time.

### P.1.5 The consequence for the design: P1's null is invalid whenever `f^D` is inefficient — this needs an amendment

This is a specification defect, not a measurement artefact, and it is the same *class* of defect
design §1.1 rejected Giacomini–White for.

> **The null `E[(Y_{t+h} − f^D_t)·s_t] = 0` is the orthogonality condition of an *efficient*
> forecast.** It holds under "s carries no incremental content" **only if** `f^D`'s error is already
> orthogonal to every `F_t`-measurable variable. When `f^D` is inefficient, the null is false *a
> priori* for essentially every `F_t`-measurable `s` that correlates with `f^D` — and it fails in
> whichever direction that correlation happens to point. P1 as written cannot distinguish
> "s has incremental content" from "s agrees with a bad baseline".

§1.1 replaced GW because "a GW rejection here would be uninterpretable — it could be rejecting the
MDS property rather than equal accuracy". The replacement has the identical structure: a P1
rejection here is equally consistent with rejecting `f^D`'s efficiency rather than `β = 0`. The
document has been reading a symptom of this for four runs without naming it: `CONTROL_ONLY z_t vs
D` at t = +2.155 → +2.431 → +2.044, described as "arm D under-fits short-horizon momentum" and
promoted in §N.1.2 to "the single most-replicated finding in the gate stage". Decomposed:

    rho(e, z_t) = rho(Y,z)·sd(Y)/sd(e)  −  rho(D,z)·sd(D)/sd(e)
      +0.07029  =      +0.02096         +        +0.04933

`rho(Y, z_t) = +0.0249` — there *is* a little real momentum — but **70.2 % of the replicated
statistic is arm D's own spurious −0.092 loading on `z_t`**, not unexploited momentum. "D
under-fits momentum" should be corrected to "**D mis-fits momentum, with the wrong sign, at ~4× the
magnitude the data supports**". The conclusion §N.1.2 drew from it (reject A6 option (c)) survives
and is if anything strengthened — `rho(Y, a_t·z_t) = +0.0369` is above `ρ_floor`, so a signal built
from the interaction genuinely could "predict" with no transport step — but the stated mechanism
was wrong.

> **Proposed amendment A10 (for `design.md` §10, to be written before any OOS number exists).**
> §5.1's P1 is re-stated in the Chong–Hendry / Fair–Shiller form, with the baseline forecast
> entered as a **free regressor** rather than differenced out at a coefficient of 1:
>
>     Y_{t+h} = α + δ·f^D_t + γ₁ z_t + γ₂ a_t + γ₃ (a_t·z_t) + β s_t + u_{t+h}
>
> Null unchanged (`β = 0`); `ρ̂` is the partial correlation of `s_t` given `[f^D, z_t, a_t, a_t·z_t]`.
> The differenced form (`δ ≡ 1`) is **reported alongside, never binding**, under the same "report
> every option, bind one" discipline §5.1 already applies to the uncontrolled statistic and §N.1.5
> applies to the A5 control set. The estimated `δ̂` is reported in every run as a **baseline-health
> diagnostic**: `δ̂` far from 1 is a statement about `f^D`, and `δ̂ ≈ 0` (as here) means the DIR
> comparison has no baseline at all. **P2 (`ΔR²_OOS`) needs no amendment** — it already estimates
> every coefficient freely and recursively, so it is immune to this defect. The design therefore
> has one sound and one unsound primary statistic, and only one of them has ever been computed.

---

## P.2 Measurement 3 — the "contradiction" with A6's symbolic basis dissolves, and A6 option (a) is confirmed

### P.2.1 What survives the full control set is `s_shape`, not leakage

Measurement 3, verified exactly:

| controls | resid sd (two-draw mean) | R² |
|---|---|---|
| `[1]` | 0.50868 | 0 |
| `[1, z_t]` | 0.47874 | 0.114 |
| `[1, z_t, a_t]` | 0.47639 | 0.123 |
| **`[1, z_t, a_t, a_t·z_t]`** | **0.47254** | **0.137** |
| benchmark `sd(s_loc)` | 0.13692 | — ratio **3.451** |

Decomposing the surviving residual against the design's own `s_dir = s_loc + s_disp + s_shape`
identity (§4.1/A5):

| component | sd | sd of its residual on `[1, z_t, a_t, a_t·z_t]` | variance share of the residual |
|---|---|---|---|
| `s_disp` | 0.8990 | **1.92 × 10⁻⁸** | 0.000 |
| `s_shape` | 0.8406 | 0.4596 | **0.946** |
| `s_loc` | 0.1369 | 0.1356 | 0.082 |

`corr(resid s_dir, resid s_shape) = +0.939`; `corr(resid s_dir, resid s_loc) = +0.301`.

**So the 3.45 ratio says: what survives is the entropic map's non-affine remainder.** It is not
`a_t·z_t` leakage, and it is not `s_loc` — it is `s_shape`, at 95 % of the residual's variance.

### P.2.2 Why this does not contradict the symbolic finding A6 partly rested on

§H.3.3's calculation (`p8_review_fixes.py` block G.4d) found that adding `[a_t, a_t·z_t]` to a
`z_t`-only control took the residual R² from 0.238 to **0.9995** — "99.9 % of the residual is the
interaction". That calculation was performed on a **zero-velocity null with an affine map**, i.e.
on a constructed `s_dir = s_loc + s_disp` in which **`s_shape ≡ 0` by construction**. It could not
have found `s_shape` because there was none. Its actual claim is therefore narrower than it reads:
*of the affine part of `s_dir`, the piece the linear `z_t` control leaves behind is 99.9 % the
`a_t·z_t` interaction*. **That claim is confirmed here, exactly**, by the 1.92 × 10⁻⁸ residual of
`s_disp` on the extended control set.

The document already knew the affine approximation had broken down at real generators and did not
follow it through. §I.5, run 2: *"`s_disp` (sd 0.934) and `s_shape` (sd 0.862) substantially cancel
to give `s_dir`'s 0.541 — i.e. the entropic map is materially non-affine at this generator … a
point in favour of `s_shape` being a real object rather than a numerical remainder."* Run 4
reproduces that exactly (0.899 / 0.841 → 0.509). **The 3.45 result is the arithmetic consequence of
a fact recorded two sections ago, not a new contradiction.**

### P.2.3 A6 option (a) is confirmed, and its stated "honest cost" was over-pessimistic

§N.1.4's decision rests on three arguments. Their status after measurement 3:

1. *"It completes an action A5 already committed to"* — unaffected, a statement about intent.
2. *"The algebra is exact: `s_disp = −z_t + a_t·z_t` lies exactly in the span"* — **numerically
   confirmed to 1.9 × 10⁻⁸.** This was the load-bearing argument and it is now measured, not
   asserted. It was never a claim that *nothing* survives.
3. *"It closes the one confound that has been measured and replicated"* — **partially withdrawn.**
   The confound it closes is the trailing-state one, and it closes that exactly. But §P.1.5 shows
   the replicated arm-D finding is 70 % a property of `f^D` rather than of `z_t`, and adding
   `[z_t, a_t, a_t·z_t]` does *not* remove it: `rho(m̂, e)` moves only −0.0729 → −0.0709 across the
   whole control ladder, and collapses to +0.0057 only when `f^D` itself is entered. **The A6
   control set and amendment A10 close different confounds and both are needed.**

§N.1.6 named one missing number: the sd and V2c resolution of the residual on the A6 control set at
a real generator. It is now measured (gate convention, `σ_noise` = one draw = 0.294502):

| control set | `σ_signal` | `λ_att` | vs 0.868 | attenuated floor | `N*` |
|---|---|---|---|---|---|
| `[z_t]` (A5, what `gate_dev.json` reports) | 0.4311 | 0.8257 | FAIL by 4.9 % | 0.02064 | 365 (gate: 366) |
| **`[z_t, a_t, a_t·z_t]` (A6, binding)** | **0.4242** | **0.8214** | **FAIL by 5.4 %** | 0.02054 | **377** |
| §N.1.4's stated worst case (`s_loc` alone) | **0.000** | 0 | unresolvable at any `N` | — | ∞ |

§N.1.4 predicted the cost honestly and in the right direction — the criterion does get harder — but
the realised cost is **+3 % on `N*`, not the order-of-magnitude blow-up its "most pessimistic
reading" allowed for.** The A6 estimand is resolvable on the same budget as the A5 one. That is a
favourable, and previously unavailable, input to a decision that was taken without it.

### P.2.4 Reconciling the two measurements: they are consistent, and the resolution is the existence/usefulness distinction

They answer different questions, and the commissioning question's own framing of the distinction is
the right one:

- **Measurement 3 answers an *existence and magnitude* question about variance.** Does `s_dir`
  contain variation that is not a deterministic function of the trailing state? **Yes**: sd 0.473,
  3.45× `s_loc`'s scale, 94.6 % of it `s_shape`, of which 81 % is signal rather than Monte-Carlo
  noise (the residualised two-draw half-difference has sd 0.204 against the residual's 0.473).
  There is a real, resolvable, transport-specific object here.
- **Measurement 1 answers a *usefulness* question.** Does the generator's directional prediction
  carry predictive content? **No**, to a resolution of ±0.05.

Nothing requires these to agree, and a variance statistic cannot certify a predictive one. The
document has made the same distinction before in the other direction: §L.2.2 and §N.2.1 both insist
that `skill_d4` "is a property of the GENERATOR, not of the transport functional". This is the dual
of that — measurement 3 is a property of the *statistic*, not of its predictive value.

The clean way to see they are one story: **residualise `s_dir` on the A6 control set and correlate
it with `Y` directly**. That combines exactly what measurement 3 constructs with what measurement 1
asks, needs no baseline at all, and gives **ρ = −0.0120, CI [−0.064, +0.045], |z| = 0.42**. The
surviving transport-specific variation exists, is resolvable, and predicts nothing.

---

## P.3 The DIR verdict — direct, baseline-free evidence for the first time

### P.3.1 Every DIR-family signal, correlated with the outcome, with no baseline involved

This is the cleanest statement the gate stage can make about the user's hypothesis, and it has
never been computed before because `dev_signals.npz` was never committed. It is immune to arm D's
condition, to the P1 mis-specification of §P.1.5, and to the A6 control-set question:

| signal | `rho(s, Y)` | 95 % CI | `rho(s, Y)` partial on `[z_t, a_t, a_t·z_t]` | 95 % CI | abs(z) |
|---|---|---|---|---|---|
| `s_dir` (**primary**) | +0.0017 | [−0.056, +0.057] | **−0.0120** | [−0.064, +0.045] | 0.42 |
| `s_shape` | −0.0429 | [−0.111, +0.044] | −0.0170 | [−0.073, +0.046] | 0.55 |
| `s_loc` | +0.0119 | [−0.036, +0.057] | +0.0158 | [−0.025, +0.056] | 0.77 |
| `s_minus` (S⁻) | +0.0145 | [−0.042, +0.067] | +0.0164 | [−0.032, +0.064] | 0.67 |
| `s_static` (plain OT) | +0.0488 | [−0.034, +0.142] | +0.0277 | [−0.042, +0.109] | 0.70 |
| `m̂_t` | +0.0038 | [−0.052, +0.056] | +0.0057 | [−0.042, +0.052] | 0.24 |
| *(`s_disp`, the trailing-state restatement)* | *+0.0407* | *[−0.055, +0.114]* | *+0.0734* | *[−0.047, +0.180]* | *1.21* |

**Not one of the seven reaches its own CI's edge. The largest is the component that is by
construction a restatement of the trailing state.**

### P.3.2 §M.3's indirect positive inference is not corroborated by the direct measurement

§M.3 back-solved an implied `rho(m̂, Y) ≈ 0.035–0.048` from the CRPS location penalty under an
assumed pure-noise model, called it *"2.2–3.3 σ away from pure noise"* and *"the single most
DIR-relevant number produced in three runs"*, and §N.2.2 made it one of two pillars of the decision
not to abandon DIR. §N.4 flagged it correctly: *"an inference … not a direct measurement — it
should be verified by the direct regression before it is treated as established rather than
suggestive."*

Verified. **The direct measurement is +0.0038**, about one twelfth of the inferred value.
Measurement 2 agrees independently: the shrunk-location CRPS scan puts `λ* = 0.1` (against §M.3's
back-solved `β = 0.24–0.29`), with skill +1.36 × 10⁻⁴ and `p_le_zero = 0.273` — an interior optimum
by the flag's construction, but **not significantly better than `λ = 0`**, and implying
`ρ ≈ √(2 × 1.36e−4) = 0.017`, below `ρ_floor`.

The honest statement of strength: the direct CI [−0.048, +0.055] does **not exclude** the 0.035–0.048
range, so §M.3 is *not corroborated* rather than *refuted*. But three independent estimators
(`ρ(m̂,Y)`; `λ*`; `ρ(m̂, e | f^D free)`) now put the location content at 0.004–0.017 where the
inference put it at 0.035–0.048, and the inference's own premise — that the observed CRPS penalty
being below the pure-noise expectation implies partial informativeness — is exactly what a
correlated-with-`f^D`, uninformative-about-`Y` location predictor also produces. **§M.3's z-scores
should be treated as superseded by direct measurement, and §N.2.2's second pillar is gone.**

### P.3.3 What can and cannot be concluded

**Can be concluded, and should be stated plainly.** Across four dev-scale rounds and three
independent instruments — the raw correlation, the shrinkage scan, and the encompassing regression
with a properly-specified baseline — **the transport signal's directional content is measured at
zero, with a resolution of roughly ±0.05.** The one prior piece of positive DIR-relevant evidence
was an indirect inference and is not corroborated. The apparent *negative* result is an artefact
of a broken baseline and is not evidence against direction either. Every ablation rung — S, S⁻,
S_static, S_shape — sits inside its own confidence interval.

**Cannot be concluded, and the reasons are the design's own, not squeamishness.**

1. **Resolution.** ±0.05 is ~2.2× `ρ_floor = 0.025`. The study is powered for 0.025 at a pooled
   `n_eff ≈ 24k`, where the resolution would be ≈ ±0.018. A directional effect of exactly the size
   the design targets is **invisible at dev scale by construction**. This is the same arithmetic
   §L.1.4(c) established for the CRPS location channel; it applies to the direct correlation too.
2. **The design forbids the label.** §7.6's FAIL-TO-REJECT branch requires *"all gates passed,
   including V2 and the positive control — so the study demonstrably had the power and the
   resolution to see the effect it was looking for"*. §7.6(iv) fires (fidelity (b), 1/10 lags, 4th
   consecutive run, legs agreeing, discretisation excluded at 4× steps: excess ratio 1.017–1.107)
   and §7.6(i) is not cleared (λ 0.8214 on the binding control set). §7.6(iv) is explicit that a
   fidelity failure means *"the hypothesis was not tested"*, **never** evidence against H0.
3. **The comparison arm does not currently exist.** L2 and L3 are defined *relative to a matched
   direct forecaster*. Arm D's return head has OOS R² = −0.41. "Incremental over a baseline that is
   worse than a constant" is not a meaningful bar in either direction.
4. **Linearity.** Every statistic above is a linear correlation. A nonlinear relationship between
   the transport signal and the outcome would be invisible to all of them. The design never
   pre-registered a nonlinear read-out, so this is a scope limit, not a gap.

**The design-compliant label for DIR is therefore still INCONCLUSIVE — and the scientific prior is
now decisively bearish in a way it was not at §M.7.** Those are different statements and §6.3's
"two pre-registered verdicts" discipline requires keeping them apart. What changed at this round is
that the bearishness is now supported by *direct* evidence about the signal itself rather than by
an accumulation of null P1 statistics on a contaminated tail.

---

## P.4 What else run 4 settles

### P.4.1 Measurement 4 — §M.2's R5 defect is real, is fixed, and the scale/shape attribution is now determined

`atom_sd = 1.18638`, and the pre-/post-fix R5 ratio is **1.0453** — the correction is real and
material. §M.7's standing prohibition (*"do not quote the scale/shape attribution of `skill_d4`
until R5 is re-scaled"*) is **discharged**:

| channel | pre-fix (§L.1.3's numbers) | **post-fix (§M.2's specification)** | CI | `p_le_zero` |
|---|---|---|---|---|
| location (R4/R3) | −0.572 % | **−0.577 %** | [−1.032, −0.173] | 0.9965 |
| scale (R5/R4) | +0.990 % | **+0.723 %** | [+0.278, +1.158] | 0.00075 |
| residual shape (model/R5) | +0.435 % | **+0.703 %** | [+0.440, +0.977] | 0.0 |
| **primary (model/R3)** | — | **+0.852 %** | [+0.253, +1.420] | 0.0015 |
| second binding (model/R1) | — | +1.917 % | [+1.271, +2.533] | 0.0 |

§M.2 was right that the artefact was "the same size as the entire shape channel and up to 58 % of
the scale channel", and right that the split was not determined. **It is now: both channels are
positive and significant, at roughly equal size** — conditional scale +0.72 %, conditional shape
+0.70 %. §L.1.3's "conditional SCALE information is established, decisively" was correctly
withdrawn by §M.2; the corrected statement is *conditional scale **and** shape information are both
established, at about half the size §L attributed to scale alone*.

**§M.2's train→eval level-drift objection is also answered, and negatively for the objection.** The
level-optimised R3 lower bound — R3's own level fitted to the eval window before the model is scored
against it — gives **+0.753 %, CI [+0.164, +1.306]**, at an optimal level `λ = 0.92`. The primary
skill survives the stricter reference with its CI still excluding zero. Only ~0.10 pp of the
+0.852 % is attributable to level drift. §L.1.3's worry was legitimate and is now bounded.

### P.4.2 The MAG family's one significant statistic is the same artefact as §P.1

`MAG:S_vs_D` has risen monotonically across four independent generators — t = 1.50 → 1.94 → 2.19 →
**2.81** — and run 4 is the first time it crosses the design's own `|t| ≥ 2.4977` operating level.
It does not survive §P.1.5's correction:

| statistic | value | 95 % CI | abs(z) |
|---|---|---|---|
| `rho(s_mag, Y_logrv − f^D_lrv)` — P1 as designed | **+0.0470** | [+0.017, +0.079] | 2.98 |
| `rho(s_mag, Y_logrv − f^D_lrv)` with `f^D_lrv` free — A10 form | **−0.0393** | [−0.073, −0.009] | 2.39 |
| baseline-free `rho(s_mag, Y_logrv)` | **−0.1900** | [−0.249, −0.135] | — |

The mechanism is identical and milder: `f^D_lrv`'s optimal shrinkage is 0.695, not 1, so
differencing at δ ≡ 1 over-subtracts; `s_mag` correlates −0.294 with `σ̂_t` while `f^D_lrv`
correlates +0.628 with it, and the forced coefficient converts that into a spurious positive.
**With the baseline weighted properly, `s^mag` adds nothing positive over arm D.** MAG's status
therefore reverts to §L.2.2's first caution, which was right: `skill_d4` is a *generator* result;
the *transport statistic* has still never shown incremental content in either family.

**One new anomaly, flagged not diagnosed.** `rho(s_mag, Y_logrv) = −0.190`: the magnitude signal is
**negatively** correlated with its own pre-registered target. Design §4.2 defines `s^mag` as an
unsigned regime gauge targeting realised volatility. A sign this large in the wrong direction is
either a real property of the functional (the simulated-vs-trailing displacement is largest when
volatility is *falling* relative to trailing) or a defect. This is the first run in which the
quantity has been computable — `dev_signals.npz` did not exist before — and it must be resolved
before any MAG number is reported.

### P.4.3 The §O V2b fixes worked, and the smoothed estimand is back

The V2b sweep selected **(bins = 24, σ = 0.25)** — the first smoothed pair in the project's history,
against (16, 0.5) → (12, 0.5) → (16, 0.0) in runs 1–3. §O.6's A9(ii) exemption of `σ > 0` from a
bias screen graded against the *unsmoothed* analytic `AW₂²` is what changed, exactly as designed,
and it restores design §1.2's Larsson–Park–Wiesel `n^{−1/2}` basis for `s^mag` that §L.5 item 2
found had been silently de-selected. §O.6 explicitly declined to predict this outcome; it happened.
`v2c_real_s_mag` passes with the widest margin yet (λ⊥ 0.9775, `N*` 37).

**Not fixed, and unchanged:** `gate_v2.json`'s verdict block still fails four of five binding flags
(`V2a_joint_rate_pass`, `V2b_bias_pass`, `V2b_monotone_pass`, `V2c_toy_pass`), and
`V2b_selection_stable` has gone **false** where run 3 had it true — the selection moved bin count as
well as σ. §L.5 item 3's monotonicity defect is untouched per §O.8. §M.5's second bullet still
stands: §7.6(i) is not cleared on V2a either, independently of V2c.

### P.4.4 Fidelity — a fourth identical failure, and the structural reading strengthens

1 of 10 lags inside the CI (lag 9 only), `acf_legs_agree = true`, sim lag-1 excess over the iid
floor 0.0552 against the market's 0.0915 — ratio **0.60**, the same value as runs 2 (0.598) and 3
(0.594) on three further independent generators. The paired 4×-step ACF gives excess ratios
1.017–1.107, i.e. **4× the step count buys ~2.4 % of a needed ~66 %** — §L.4's closure of the
discretisation branch replicates. §J.3.4 item 2 (checkpoint the ACF at 10/20/40 epochs), the only
cheap discriminator between under-fitting and structural, remains unbuilt after four sections.

### P.4.5 Seed instability, now on four draws

`DIR:S_vs_D` across four independent training draws of the identical procedure, same window, same
regime: t = −2.03 (uncontrolled) → −1.47 → +0.16 → **−1.38**. §L.6 item 1's finding — *"the DIR
statistic is not stable to the generator's training draw alone, at fixed window and fixed
regime"* — replicates on a fourth draw and is now the best-evidenced property of the dev P1 table.
`N_for_lambda_0868` across the three comparable draws: 342 / 442 / 366, consistent with §M.4's
σ ≈ 21 % rather than §L.3's over-precise "450 ± 150". §D.4's five reasons, §E.1's sixth and this,
the seventh, all stand: **the dev P1 table is noise and must never be cited.**

---

## P.5 Verdict and recommendation

### P.5.1 Answers to the four commissioned questions, in order

1. **Measurement 1's pattern means "the generator's location prediction agrees with the baseline's,
   and the baseline is broken".** It is not a negative directional effect (that would require
   `rho(m̂,Y) < 0`; it is +0.0038), not a sign error (the decomposition is exact), and not
   residualisation over-fitting (there is no residualisation). It is 96 % the `m̂ ↔ f^D` agreement
   term, measured against a baseline with OOS R² = −0.41, and it vanishes (+0.0057, CI [−0.043,
   +0.053]) the moment `f^D` is given a free coefficient. It is a **fifth** pattern the
   pre-registration did not enumerate, and what it diagnoses is arm D and design §5.1's P1 form,
   not the market.
2. **Measurement 3 is not in tension with A6, and "survives the controls" is orthogonal to
   "predictively useful".** The symbolic calculation A6 partly relied on was run on an affine map
   where `s_shape ≡ 0`; what survives at the real generator is 94.6 % `s_shape`, which that
   calculation could not have contained. Its actual claim — that `s_disp` lies exactly in the span
   of the extended control set — is confirmed to 1.9 × 10⁻⁸, and that was A6 option (a)'s
   load-bearing argument. The two measurements are **consistent**: transport-specific variation
   exists and is resolvable (λ 0.821, `N*` 377, only +3 % over the A5 estimand rather than the
   blow-up §N.1.4 allowed for); its correlation with the outcome is −0.012, CI [−0.064, +0.045].
   **A6 option (a) stands, and its one un-measured input is now measured and is favourable.**
3. **The DIR hypothesis has a real, direct-evidence-based finding but not a design-admissible
   verdict.** Finding: *the transport signal's directional content is measured at zero, ρ within
   ±0.05, on every signal in the ablation ladder, by three independent estimators, with the one
   prior positive inference not corroborated.* Not a verdict: the resolution is 2.2× `ρ_floor`,
   §7.6(iv) and §7.6(i) both fire, and the baseline arm the hypothesis is *defined against* does
   not currently work. Genuine uncertainty remains only in the band ρ ∈ (0.018, 0.05], and only at
   full protocol scale — which is not purchasable while the gates fail.
4. **This is the right place to stop the hypothesis-testing investigation — after two cheap
   corrective items that must happen regardless, because they change what §D–§N mean.**

### P.5.2 What to do, and what not to

| # | action | cost | why |
|---|---|---|---|
| 1 | **Write amendment A10** (§P.1.5): P1 in the Chong–Hendry form with `f^D` free and `δ̂` reported as a baseline-health diagnostic; the differenced form reported, never binding. | none, documentation | The current P1's null is invalid whenever `f^D` is inefficient — the same class of defect §1.1 rejected Giacomini–White for. It is a specification change and must be dated **before** any OOS number exists. It is free and it is not optional. |
| 2 | **Diagnose arm D's return head**, then re-score every `S vs D` statistic in §D–§N against the corrected baseline. Start with the `small` rung — §3.3's ladder, never run, predicted exactly this at 9.41 params/independent sample. | CPU + ~1 GPU-h for the DIR half of the ladder | Every `S vs D` number in this document was measured against a forecaster with OOS R² = −0.41. This does not rescue DIR — a *working* baseline makes L3 strictly harder — but it is required for the record to be honest, and it is the only outstanding item that invalidates prior conclusions rather than merely extending them. |
| 3 | **Resolve `rho(s_mag, Y_logrv) = −0.190`** (§P.4.2) before any MAG number is reported. | CPU, hours | The magnitude signal points the wrong way against its own pre-registered target. First computable this run. |
| 4 | **Then conclude**, on the record above: DIR **INCONCLUSIVE** by §7.6's own rule, with the direct null measurement stated as the substantive finding; MAG's generator-level `skill_d4` result stated as the one positive; the transport functional's incremental content untested in both families and unlikely on this evidence. | none | §7.6's INCONCLUSIVE branch is a complete, reportable outcome under the commissioning instruction's "no partial complete", precisely because it is evaluable before any OOS number exists — which is what four rounds have now done. |

**Do not** buy the capacity ladder in full, V0/V1/V4, the V3 re-run, the `N ∈ {256, 512, 1024}`
sweep, or the 60–120 GPU-h frozen protocol. The `N`-sweep in particular is now clearly the wrong
purchase: it would raise resolution on a statistic measured at ρ = −0.012 ± 0.055, and §P.2.4 shows
resolution is not what is binding. The single decisive fact is baseline-free and needs no more
compute: **the transport-specific component of the primary signal, at four independent generators,
does not correlate with the outcome.**

**Standing prohibitions, all still in force and none violated by this section:** no tolerance band
on §7.4(b); no movement of `ρ_detectable` or `ρ_floor`; no promotion of `s_shape` to the DIR
read-out because it clears V2c⊥ (it clears it again this run, λ⊥ 0.9382, and is again not promoted);
and — discharged this run rather than violated — the scale/shape attribution of `skill_d4` is quoted
only after the R5 fix (§P.4.1). One is added: **`ρ(m̂, Y − f^D)` and every P1 statistic computed at
δ ≡ 1 against the current arm D may not be cited as evidence about direction in either sign.**

---

# Q. Adversarial verification of §P (2026-08-11, independent pass)

**Verdict on §P: CONFIRMED.** Every headline number in §P was re-derived from the committed
artefacts alone by code written independently of both `p8_dir_clarify.py` (which produced them) and
`p8_verify_section_P.py` (which §P wrote to check itself) — own OLS, own Newey–West sandwich, own
moving-block bootstrap, `p8_verify_section_P.py` neither imported nor its assertions reused. **All
of §P's arithmetic reproduces**, in several places to machine precision, and §P's three substantive
judgements — that measurement 1 is a statement about arm D rather than about direction, that
measurement 3 does not contradict A6, and that the DIR label stays INCONCLUSIVE while the
scientific prior turns decisively bearish on *direct* evidence — all survive. Its recommendation to
stop after a short corrective list is **justified on the evidence, not anchored** (§Q.6).

Six localised corrections and additions follow. **None changes any conclusion in §P**; two of them
(§Q.4.1, §Q.4.2) are things §P should have carried and did not, and two (§Q.5, §Q.6.1) convert §P's
own open items into settled ones at zero cost.

Re-runnable: `research/problem8_synthetic_transport/p8_verify_section_Q.py` (new, read-only,
numpy + scipy, ~30 s, prints `ALL CHECKS PASS`; 30 assertions). It consumes only
`results/dev_signals.npz`, `results/dir_clarify.json`, `results/gate_dev.json`,
`results/gate_v2.json`.

## Q.1 Measurement 1 — the negative number is not a construction artefact, and three separate ways it could have been are ruled out

The commissioning question asked this to be scrutinised hardest. Taking the candidate defects in
turn, with evidence rather than plausibility:

| candidate defect | verdict | evidence |
|---|---|---|
| **residualisation over-fitting** at n = 3,000 with a nonlinear D | **impossible, not merely absent** | The statistic is `np.corrcoef(m̂, Y − f^D)`. `f^D` enters at a **forced coefficient of 1**; *zero* degrees of freedom are estimated. §P.1.1 is right that the docstring's word "partial" is wrong, and right that the inaccuracy is load-bearing — but the direction of the inaccuracy is that the statistic is **less** flexible than its name, not more. |
| **a sign error** | **no** | The decomposition `ρ(m,Y−D) = ρ(m,Y)·sd(Y)/sd(e) − ρ(m,D)·sd(D)/sd(e)` closes at **1.4 × 10⁻¹⁷** in my recomputation (§P reports 1e−6). |
| **a units mismatch between `f^D` and `Y`** | **no** | Recomputed entirely in `σ̂_t` units: `sd(f^D/σ̂)/sd(Y/σ̂) = 0.6319` against the raw-unit 0.6334, `corr(f^D/σ̂, Y/σ̂) = +0.0341`, R² = **−0.357**. The defect is present in both coordinate systems. |
| **a lag/index bug in arm D** (e.g. forecasting the *current* block) | **no** | `corr(f^D, z_t) = −0.0923`. A one-block look-back would put this near 1. `corr(f^D, a_t) = +0.0573`. |
| **arm D's forecast is a constant bias × `σ̂_t`**, so the negative R² is a scaling artefact | **no** | `R²` of `f^D` on `[1, σ̂_t]` is **0.0008**. `mean(f^D/σ̂) = +0.213` against `sd(f^D/σ̂) = 5.699`, i.e. `|mean|/sd = 0.037`. The head genuinely varies with `F_t`; it is simply wrong. |

**Arm D's health reproduces exactly**: OOS R² = **−0.405926**, `sd(f^D)/sd(Y)` = 0.633360,
`ρ(f^D, Y)` = −0.003160, optimal shrinkage −0.004991, `ρ(Y−f^D, f^D)` = −0.536971; log-RV head
+0.594492 / +0.285056 / +0.694772. All to 6 s.f.

**One corroboration §P does not use, and it is the sharpest available.** The *generator's own*
location head — same `F_t`, same backbone, same seeds, same training budget, design §3.2's literal
matching requirement — is **properly shrunk where arm D's is not**:

| | `sd(·)/sd(Y)` | OOS R² as a forecast |
|---|---|---|
| arm S's `m̂_t` | **0.121** | **−0.014** (essentially the zero forecast) |
| arm D's `f^D_t` | **0.633** | **−0.406** |

That is a 5.25× difference in emitted amplitude on an identical information set. It rules out the
one alternative that would have made the finding uninteresting — *"the 60-minute return is simply
unforecastable, so any arm looks bad"* — because one of the two arms handles exactly that situation
correctly. The mechanism is visible in the design: the flow's reference measure anchors `μ̂_t`'s
location, so a learned velocity field contributing nothing leaves `m̂_t` near zero; arm D's free
quantile head has no such anchor and fits noise at full amplitude. **This localises the defect to
arm D's head specifically, and it also means the capacity ladder (§P.5.2 item 2) is a reasonable
first lever but not obviously the right one — shrinkage / early stopping / validation-based
regularisation for arm D is never specified anywhere in the design, and §3.3's ladder does not
supply it.**

### Q.1.1 One cosmetic correction to §P.1.2

§P.1.2 writes *"96.0 % of the statistic's magnitude is the second term"*. Measured:
`|agreement| / |statistic|` = **104.4 %** — the statistic is *smaller* than the agreement term,
because the truth term has the opposite sign to it. **96.0 %** is
`|agreement| / (|truth| + |agreement|)`, the agreement term's share of the decomposition's total
absolute magnitude, which is a defensible statistic but not the one the sentence describes. The
substantive point is unaffected and is if anything understated: the truth term is **+0.0032**, of
the *wrong sign* to explain a negative statistic and 1/23 its size.

## Q.2 Measurement 3 — confirmed, but §P.2.1's component table mixes sampling draws

`p8_gate_run.cmd_dev` writes `z_t`, `a_t`, `s_loc` and `s_disp` **only under `if tag == "a"`**
(line ~457) — one draw — while `s_dir` and `s_shape` are saved per draw and §P decomposes their
**two-draw means**. The consequence is checkable and fails:

```
max|s_loc + s_disp + s_shape_a - s_dir_a|  = 7.15e-07   <- exact, as design §4.1/A5 requires
max|s_loc + s_disp + s_shape_b - s_dir_b|  = 4.45e+00   <- NOT exact
max|s_loc + s_disp + s_shape_2 - s_dir_2|  = 2.22e+00   <- NOT exact, and this is what §P.2.1 used
```

So §P.2.1's shares are not a decomposition of the thing they are shares *of*, which is why they sum
to 1.028 rather than 1. Redone consistently on draw a, where the identity holds and the residuals
are therefore exactly additive (`max|r_dir − (r_loc + r_disp + r_shape)| = 6.2 × 10⁻⁷`):

| | §P.2.1 (mixed draws) | **draw a (consistent)** |
|---|---|---|
| `s_shape` variance share of the residual | 0.946 | **0.899** |
| `s_loc` variance share | 0.082 | **0.076** |
| cross term | *(not reported)* | **0.025** |
| **sum** | **1.028** | **1.0000** |
| ratio resid(`s_dir`) / sd(`s_loc`) | 3.451 | 3.583 |

**§P's conclusion is unchanged and the consistent version is cleaner**: what survives the A6
control set is the entropic map's non-affine remainder `s_shape`, not `a_t·z_t` leakage. Everything
else in measurement 3 reproduces exactly — residual sd 0.472537, ratio 3.45121, and the
load-bearing one, **`s_disp`'s residual on `[1, z_t, a_t, a_t·z_t]` = 1.92 × 10⁻⁸**, confirming
§N.1.4's exact-span argument numerically. The signal share of the surviving residual is
**81.4 %** (§P: 81 %). V2c on the A6 control set: λ = **0.821429**, `N*` = 377–378 (§P: 0.8214,
377).

§P.2.2's resolution of the apparent contradiction — that §H.3.3's symbolic calculation ran on an
affine map where `s_shape ≡ 0` by construction and therefore could not have contained what
survives — is correct, and §I.5 did record the non-affinity two sections earlier.

## Q.3 P.1.4, P.1.5, P.3.1 — every table reproduces

The `f^D`-free collapse reproduces to three decimal places on every row (`m̂`: t = −2.673 → +0.245,
ρ = −0.0709 → +0.0057; `s_minus` −2.135 → +0.707; `s_loc` −1.693 → +0.778; `s_dir` −1.572 →
−0.467; `s_shape` −0.816 → −0.583). The `CONTROL_ONLY z_t` decomposition reproduces exactly:
+0.07029 = +0.02096 (truth, `ρ(Y,z) = +0.0249`) + +0.04933 (arm D's spurious −0.0923 loading),
**70.2 %** from the `f^D` leg. `ρ(Y, a_t·z_t) = +0.0369`. §P.1.5's correction of the
four-times-replicated *"arm D under-fits momentum"* to *"arm D **mis**-fits momentum, with the
wrong sign, at ~4× the magnitude the data supports"* is right, and §N.1.2's conclusion from it
(reject A6 option (c)) does survive it, as §P says.

The whole of §P.3.1's baseline-free table reproduces (`s_dir` +0.0017, `s_shape` −0.0429, `s_loc`
+0.0119, `s_minus` +0.0145, `s_static` +0.0487, `m̂` +0.0038, `s_disp` +0.0407; A6-partials −0.0120,
−0.0170, +0.0158, +0.0164, +0.0277, +0.0057, +0.0734), with CIs agreeing to bootstrap-seed noise.

**On A10.** §P.1.5's diagnosis is correct and the proposed amendment is the standard fix — the
Chong–Hendry / Fair–Shiller encompassing regression with the baseline entered freely. Two notes
that should travel with it. (i) The structural parallel to §1.1's rejection of Giacomini–White is
exact and is stated correctly: `E[(Y − f^D)s] = 0` is the orthogonality condition of an *efficient*
forecast, so the null is false a priori for any `F_t`-measurable `s` correlated with an inefficient
`f^D`. (ii) §P is right that **P2 needs no amendment** — `PL.delta_r2_oos` estimates every
coefficient freely and recursively — so the design does have one sound primary statistic, and it is
the one that has never been computed.

## Q.4 Two things §P should have carried and did not

### Q.4.1 §N.1.5's A6 decision is not in the pipeline

`gate_dev.json`'s `dev_p1_diagnostic` reports **`n_controls = 1`** on every DIR row — the A5
`[z_t]`-only control. §N.1.5 states that P1 and P2 "are run with control set `[z_t, a_t, a_t·z_t]`",
and `design.md` §5.1/§7.2/§7.6 were amended to match, but `cmd_dev` still passes
`controls=sig["z_t"]` at all three call sites. The A6 statistic exists only in §P's offline
recomputation and in the V2c re-statement. Not an error in §P — but a live implementation gap that
belongs next to A10 on the documentation list, and it is the reason §P.4.5's quoted `DIR:S_vs_D`
t = −1.38 is an A5 number.

### Q.4.2 The plug-in CRPS sensitivity, which §L.1.5 made a standing condition

§L.1.5 established, and the standing-prohibitions list has carried since, that *"roughly half of
the +0.787 % is the `E|X−X′|/(2N)` correction, and that should be stated whenever the primary skill
is quoted"*. §P.4.1 quotes the primary (+0.852 %) and the corrected channel split without it.
Measured for run 4:

| estimator | primary (model ÷ R3) | 95 % CI | `p_le_zero` |
|---|---|---|---|
| fair (binding, pre-registered) | **+0.8515 %** | [+0.250, +1.413] | 0.0015 |
| **plug-in** | **+0.4586 %** | **[−0.142, +1.022]** | **0.0675** |
| plug-in, vs R1 | +1.5288 % | [+0.874, +2.162] | 0.0 |

**The primary binding comparison still would not pass under the plug-in estimator**, replicating
run 3 (+0.394 %, p = 0.094). The pass stands — the fair estimator is correct, and §K.1.3
pre-registered it before any number existed — but 46 % of the headline is the finite-ensemble
correction and the sensitivity must be quoted with it. §P.4.1's other numbers all reproduce
exactly: location −0.5775 %, corrected scale +0.7230 %, corrected shape +0.7029 %, R1 +1.9175 %,
`atom_sd` 1.186378, R5 ratio 1.045270, level-optimised bound +0.7530 % at `λ = 0.92`.

## Q.5 §P's `ρ(s_mag, Y_logrv) = −0.190` work item is answerable from the committed artefact, and it is a functional property, not a defect

§P.4.2 flags the magnitude signal pointing the wrong way against its own pre-registered target,
offers two branches ("a real property of the functional" or "a defect"), declines to choose, and
makes resolving it a blocking item costing "CPU, hours" before any MAG number may be reported. It
takes one line on the npz §P itself is reading:

```
rho(s_mag, log sigma_hat)   = -0.4294
rho(Y_logrv, log sigma_hat) = +0.5721
  product                   = -0.2457     vs an observed marginal of -0.1900
PARTIAL rho(s_mag, Y_logrv | log sigma_hat) = +0.0751      <- POSITIVE, the right sign
rho(s_mag, a_t) = -0.4302
```

**The wrong sign is entirely `σ̂_t`-mediated, and the conditional relation has the right sign.**
`s^mag` is an *unsigned* distance between a conditional law scaled by `σ̂_t` and a pooled trailing
law that is not, so it is large exactly when current volatility is low relative to trailing — hence
its −0.43 correlation with the dispersion ratio `a_t` — and low current volatility predicts low
future realised volatility. This is §P's first branch, now measured. It is **not** a defect in the
estimator; it *is* a real limitation of `s^mag` as design §4.2's "unsigned regime gauge", and it
reads directly onto §L.5 item 3's independently-found resolution asymmetry (the estimator resolves
a 40 % narrowing at 63 above the identical-laws floor against a 40 % widening at 144). Downgrade
§P.5.2 item 3 from a blocking hours-of-work item to a one-line finding, now recorded.

## Q.6 Is the recommendation to stop justified, or anchored?

**Justified.** Tested against the specific failure mode the commissioning question names — a
document four rounds deep talking itself into being finished — §P shows the opposite profile at
every point where the two diverge:

1. **It does not upgrade the label.** DIR stays **INCONCLUSIVE** under §7.6's own rule, exactly as
   §L.7 and §M.7 concluded. A motivated stop would have promoted the measured null to a
   FAIL-TO-REJECT; §P explicitly refuses, on §7.6(iv)'s text and on the resolution arithmetic.
2. **It withdraws its own side's best evidence.** §M.3's 2.2–3.3 σ inference — which this same
   document had called *"the single most DIR-relevant number produced in three runs"* and which
   §N.2.2 made a pillar of the decision **not** to abandon DIR — is retired on direct measurement.
   That is anti-motivated reasoning, in the direction that makes the programme's own prior worse.
3. **Every item it does keep costs work and invalidates prior conclusions.** A10 is a specification
   defect in the design's *primary test*; the arm-D diagnosis invalidates every `S vs D` number in
   §D–§N. Neither is what a document looking for an exit adds to its own list.
4. **The purchases it declines are declined on a correct argument.** The `N`-sweep buys
   *path-count* resolution, i.e. it lowers the Monte-Carlo attenuation λ = 0.821; de-attenuating the
   measured A6-partial ρ = −0.0120 by that factor gives −0.0146, well inside a CI of ±0.05. It
   cannot move the answer. (**A precision note**: §P.3.3 item 1 says the ±0.05 *event-count*
   resolution **is** binding — correctly, since the CI covers `ρ_floor` = 0.025 — while §P.5.2 says
   "resolution is not what is binding". Both are right about different quantities; the two senses
   of "resolution" should be distinguished in the write-up.)
5. **Its one load-bearing "cannot rescue" claim is quantitatively true, not merely asserted.** §P
   says fixing arm D cannot rescue DIR. The suppression bound is
   `ρ_partial(s, Y | f^D) = [ρ_sY − ρ_sD·ρ_DY] / √((1−ρ_sD²)(1−ρ_DY²))`. Even at an implausible
   repaired `ρ(f^D, Y) = 0.10` with `ρ(s_dir, f^D) = 0.30`, the partial is **−0.030** — inside the
   CI and of the wrong sign for H1. At a realistic `ρ(f^D,Y) ≤ 0.05` it is ≥ −0.014.

### Q.6.1 §P.3.3 item 4's linearity scope-limit is closable, and closing it strengthens §P

§P correctly flags that every statistic in §P.3.1 is a linear correlation and that a nonlinear
relation would be invisible to all of them, then leaves it as a declared scope limit. Probed:

| signal | Pearson | Spearman (p) | Kendall | sign-agreement |
|---|---|---|---|---|
| `s_dir` | +0.0017 | +0.0034 (0.854) | +0.0020 | 0.4993 |
| `s_shape` | −0.0429 | +0.0290 (0.112) | +0.0195 | 0.5080 |
| `s_loc` | +0.0119 | +0.0303 (0.097) | +0.0203 | 0.5067 |
| `s_minus` | +0.0145 | +0.0309 (0.090) | +0.0209 | 0.5027 |
| `s_static` | +0.0487 | −0.0133 (0.467) | −0.0096 | 0.4987 |
| `m̂_t` | +0.0038 | +0.0255 (0.163) | +0.0172 | 0.5020 |

**The monotone-nonlinear channel is null too** — largest |Spearman| = 0.031, smallest p = 0.090,
every sign-agreement rate within 0.008 of a coin flip. It is not a *general* nonlinearity check (a
non-monotone relation would still escape), but the natural alternative to a linear read-out is
closed, and §P.3.3's finding is stronger than §P claims.

### Q.6.2 One place §P.3.3 over-reaches, in the other direction

§P.3.3 opens *"Across four dev-scale rounds and three independent instruments…"*. The three
instruments are real, but all three (the raw correlation, the shrinkage scan, and the `f^D`-free
encompassing regression) were computable **only in run 4** — `dev_signals.npz` did not exist
before. So the direct null is **one evaluation window at one generator training draw**, and
§P.4.5's own best-evidenced finding — that the DIR statistic is not stable to the training draw at
fixed window and fixed regime — applies to it. The two *sampling* draws differ by only 0.0079 in
`ρ(s_dir, Y)`, so the Monte-Carlo component is small; the training-draw component is unmeasured and
is **additional** to the ±0.05 bootstrap CI. This does not change the label — INCONCLUSIVE either
way — but the finding should be stated as *"measured at zero on this generator and this window"*
rather than as an accumulation across four rounds.

## Q.7 Final status of the DIRECTION hypothesis, stated as plainly as the evidence allows

**Not refuted, not supported, and — by the design's own rule — not tested. The scientific prior is
now decisively bearish, and for the first time that bearishness rests on direct evidence about the
signal rather than on an accumulation of null statistics against a baseline.**

*The substantive finding.* Measured directly and baseline-free for the first time, on the frozen
`m = 3` readout at the design's own operating point: **`ρ(s_dir, Y_{t+h}) = +0.0017`, 95 % CI
[−0.058, +0.059]**; under the A6-binding control set, **−0.0120, CI [−0.063, +0.043]**. Every rung
of the ablation ladder — `s_dir`, `s⁻`, `s_static`, `s_shape`, `s_loc`, `m̂` — sits inside its own
confidence interval, on Pearson, Spearman and Kendall alike. The single prior positive
DIR-relevant number (§M.3's inferred `ρ ≈ 0.035–0.048`) is **not corroborated**: three independent
direct estimators put it at 0.004–0.017. It is **not refuted** either — the direct CI does not
exclude that range.

*What is not evidence.* The one apparently significant DIR statistic in the run,
`ρ(m̂, Y − f^D) = −0.073` [−0.145, −0.009], is **96 % the `m̂ ↔ f^D` agreement term** measured
against a baseline whose return head has out-of-sample **R² = −0.406** — worse than forecasting a
constant, with an optimal shrinkage of −0.005. It vanishes to +0.0057 [−0.043, +0.053] the moment
`f^D` is given a free coefficient. It may not be cited as evidence about direction in either sign,
and neither may any P1 statistic computed at δ ≡ 1 against this arm D.

*Why it is not a verdict, in the design's own terms and not out of caution.*
**(i) Resolution** — ±0.05 is 2.2× `ρ_floor = 0.025`; the pre-registered effect size is invisible
at dev scale by construction, and would need the full protocol's `n_eff ≈ 24 k` (≈ ±0.018) to be
excluded. **(ii) Gates** — §7.6(iv) fires for the fourth consecutive run (fidelity criterion (b),
1 of 10 lags, both legs agreeing on the verdict, discretisation excluded at 4× steps) and §7.6(i)
is not cleared (λ = 0.8214 on the binding control set; four of five binding V2 flags fail
independently, and `V2b_selection_stable` has now gone false). §7.6(iv)'s text is explicit that a
fidelity failure means *"the hypothesis was not tested"*, never evidence against H0.
**(iii) The comparison arm does not exist** — L2 and L3 are defined relative to a *matched direct
forecaster*, and arm D's return head is worse than a constant, so neither has ever been
meaningfully tested in either direction. Note the sharper consequence for the frozen protocol,
which §I.4 anticipated and this run makes concrete: with `R²(f^D) = −0.41`, §7.6 clause 3's
`ΔR²_OOS(S vs D) > 0` guard is currently **un-protective** — almost any signal would clear it — so
had the 60–120 GPU-h protocol been bought before this measurement, a REJECT could have been
manufactured by the baseline's condition alone. **(iv) Scope** — one instrument, one horizon, one
generator family, one evaluation window, one training draw, and a linear-or-monotone read-out.

*The honest one-line summary.* **Genuine uncertainty about the DIRECTION hypothesis now lives only
in the band `ρ ∈ (0.018, 0.05]`, and only at full protocol scale — which the design's own gates
forbid buying.** Everything larger is excluded by direct measurement; everything smaller was never
economically or scientifically in scope (`ρ_floor = 0.025`, measured maker break-even 0.0414).

## Q.8 Recommendation

**Endorse §P.5.2 as written, with four amendments.** In order:

| # | action | change vs §P.5.2 | cost |
|---|---|---|---|
| 1 | Write **amendment A10** (P1 in Chong–Hendry form, `f^D` free, `δ̂` reported as a baseline-health diagnostic; differenced form reported, never binding) | unchanged — free, mandatory, must precede any OOS number | none |
| 1b | **Record the §Q.4.1 implementation gap** alongside it: §N.1.5's A6 control set is in `design.md` but not in `cmd_dev`, which still passes `controls=z_t` | **new** | none |
| 2 | **Diagnose arm D's return head** and re-score every `S vs D` statistic in §D–§N against the corrected baseline | keep, but widen the lever: the ladder is *a* remedy, not the indicated one. Arm S's own location head is properly shrunk at the identical capacity (§Q.1), so the asymmetry is between an anchored head and a free one — **shrinkage / early stopping / validation-selected regularisation for arm D is nowhere in the design and should be scoped with the rung** | CPU + ~1 GPU-h |
| 3 | ~~Resolve `ρ(s_mag, Y_logrv) = −0.190`~~ | **struck — done in §Q.5.** It is `σ̂_t`-mediated; the partial given `log σ̂_t` is **+0.075**, the right sign. Record it as a limitation of `s^mag` as an unsigned regime gauge, alongside §L.5 item 3's resolution asymmetry | none |
| 3b | **Carry the plug-in CRPS sensitivity** with every future quote of `skill_d4` (+0.4586 %, CI [−0.142, +1.022], p = 0.068 — the primary would not pass under it) | **new**, restoring §L.1.5's standing condition | none |
| 4 | **Then conclude**, on the record in §Q.7 | unchanged | none |

**Do not** buy the capacity ladder in full, V0/V1/V4, the V3 re-run, the `N ∈ {256, 512, 1024}`
sweep, or the frozen protocol. §P's argument against the `N`-sweep is quantitatively correct
(§Q.6 item 4).

**Standing prohibitions, all still in force and none violated by §P or §Q:** no tolerance band on
§7.4(b); no movement of `ρ_detectable` or `ρ_floor`; no promotion of `s_shape` to the DIR read-out
because it clears V2c⊥ (it clears again, λ⊥ 0.9382, and is again not promoted); no quoting
`skill_d4`'s scale/shape attribution without the R5 fix (discharged in §P.4.1); and §P's own
addition — `ρ(m̂, Y − f^D)` and every δ ≡ 1 P1 statistic against the current arm D may not be cited
as evidence about direction in either sign. **One is added here: `skill_d4`'s primary skill may not
be quoted without its plug-in sensitivity, per §L.1.5.**
