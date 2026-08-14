# Problem 18, repair round — the true bandwidth-optimality condition and the corrected asymptotic rate

**Attempt 2.** Branch `attempts/problem18-noise-robust-leadlag`, written 2026-08-14 (same day as
`attempt1.md`, immediately following it). Three independent adversarial verifiers reviewed
`attempt1.md`; this note is the REPAIR round addressing their combined findings. It does **not**
edit `attempt1.md` in place — per this project's standing convention (problem 4's
`attempt2_symmetric_sector.md`, problem 7's `attempt2_hedgeratio.md`), `attempt1.md` stands as
written and is cross-referenced here, with every superseded claim marked explicitly below.

**What is corrected, in one line each:**

| attempt1 claim | verdict here |
|---|---|
| §4.3: "SNR ... maximized exactly at `k_n≍√n`" (CKP's own covariance-optimal bandwidth) | **WRONG for this problem — REPLACED.** That is the bandwidth that maximizes a *different* quantity (single-point detection SNR). The quantity that actually matters for delay **localization** is minimized as `k_n→` the *smallest* bandwidth that still clears a detectability floor, `k_n*≍n^{1/3}` — not `n^{1/2}` (§2). |
| §5.4: the Monte Carlo "refutes" the first-draft speculation that a smaller bandwidth sharpens delay-resolution | **BACKWARDS — the note's own prose misread its own already-committed numbers.** The smaller bandwidth (`γ=0.35`) has *lower* RMSE than `γ=0.5` at **every one of the 7 tested `n`**, by `7×`–`51×`, widening with `n`. Attempt1 only ever looked at the fitted *slope* (steeper for `γ=0.5`), which is a pre-asymptotic-contamination artifact, not a statement about which bandwidth gives lower error (§2, §3). |
| §5.3 headline rate: fitted slope `−1.272` (`γ=0.5`, all 7 points, `R²=0.91`) | **CONTAMINATED, not the asymptotic rate — REPLACED.** The two smallest-`n` points have `k_n/k_0=0.89` and `0.63`, nowhere near the `k_n≪k_0` regime the derivation assumes. A regime-filtered, freshly-extended re-measurement gives **`≈ −0.79`** (`γ=0.5`) and **`≈ −0.87`** (`γ=0.35`), both robust across three filtering thresholds, both safely inside HRY's own proven noiseless ceiling of `−1` (§3). Attempt1's own `−1.272`, and independently verifier 3's own fresh-Monte-Carlo all-8-point slope of `−1.695`, both *violate* that ceiling — a red flag neither attempt1 nor (on the raw fit) verifier 3's own first pass checked for. |
| §2.2: CKP's "companion paper" (promised after their Proposition 1) is Koike (2013) | **MIS-CITED — corrected.** CKP's own reference list resolves it to Christensen, Podolskij & Vetter (2010 working paper / 2013 *J. Multivariate Analysis*). Koike (2013) is real, on-topic, and kept as a separate reference, but is not the paper CKP's text names (§5). |
| §2.3/§3.2: "exactly CKP's own eq. (27) move... not a fresh invention" | **OVERSTATED — corrected.** CKP's eq. (27) is a double sum over overlapping-window index pairs; this note's own diagonal single-sum construction is structurally closer to CKP's *separate* univariate/synchronous MRC estimator (their eq. (9), Theorems 1–2). The combination is more novel than attempt1 claimed, and the rate cross-check is re-cited accordingly (§6). |
| §4.1 noise summation-by-parts formula; §4.2 exact-vanishing boundary | **Two minor transcription slips, fixed (§7).** Neither affects any downstream number (the code never used the hand-derivation directly). |

**Items 1 and 2 turn out to be *related but not identical* mistakes — see §4 for the explicit
argument, not asserted.**

Code added: `research/problem18_noise_robust_leadlag/p18_bandwidth_sweep.py` (fresh, independent
fixed-`n` bandwidth sweep, new seed `20260815`) and `p18_rate_repair.py` (regime-filtered
reanalysis of the existing committed data, plus a fresh large-`n` extension at `γ=0.5`, new seed
`20260816`). Results: `results/p18_bandwidth_sweep_results.json`,
`results/p18_rate_repair_results.json`. Nothing below is hand-transcribed from anywhere except
these two files and the already-committed `results/p18_rate_results.json`. Total added compute:
about 9.1 minutes (`155.4s` bandwidth-sweep total + `390.7s` rate-repair total, both read
directly out of the JSON files' own `total_wall_time_sec` fields — corrected from an earlier
draft that mistook the rate-repair script's own *largest single row* wall time, `~211s` for
`n=1{,}024{,}000`, for that script's total, an arithmetic slip independently caught by two of
three re-verifiers).

---

## 1. What the verifiers found and why it matters

Full detail is in the task brief and the three verifiers' own reports; the short version, needed
to follow §§2–3 below: verifier 1 re-examined attempt1's own already-committed
`results/p18_rate_results.json` (no new simulation) and found the smaller-bandwidth run
(`γ=0.35`) beats the larger one (`γ=0.5`, CKP's own choice) at **every single one of the 7 tested
`n`**, by a widening margin — the opposite of what attempt1's own prose concluded. Verifier 1 also
ran a fresh, fixed-`n=20{,}000` bandwidth sweep and found the RMSE-minimizing `k_n` sits near
`10`–`12` (a sharp detectability transition), not near `√n=141`. Verifier 3, independently, found
attempt1's headline rate fit is contaminated by two points where the pre-averaging window `k_n`
is not yet much smaller than the delay `k_0` itself (`k_n/k_0=0.89` and `0.63` at the two
smallest `n`), and that a fresh Monte Carlo of its own — different noise law, different delay,
different seed — shows the same contamination pattern even more starkly (an *impossible*
all-points slope of `−1.695`, steeper than HRY's own proven ceiling), while its own genuinely
asymptotic tail gives `−0.767`. The task brief flagged that items 1 and 2 might share a root
cause. Verifier 2's and the citation findings are addressed in §§5–7.

---

## 2. The true bandwidth-optimality condition for delay LOCALIZATION

### 2.1 What attempt1's §4.3 actually computed — and why it is the wrong target

Attempt1 §4.3 is not arithmetically wrong. Restated in closed form (symmetric case
`σ₁=σ₂=σ`, `ω_X=ω_Y=ω`, matching the Monte Carlo config), attempt1's own variance formula gives

```
σ_v(k_n) := √Var(C̃ₙ(m))  ≈  √(n·k_n) · ( σ²k_n/n + ω²/k_n ),
H(k_n)   := 𝔼[SS(k₀)]     ≈  A·k_n·ψ₂(0),      A := ρσ₁σ₂.
```

The **peak signal-to-noise ratio** `S(k_n) := H(k_n)/σ_v(k_n)` is, substituting `k_n = x√n` and
simplifying, `S ∝ x^{1.5}/(σ²x²+ω²)` (for fixed `n`) — maximizing over `x` by setting the
derivative to zero gives `x² = 3ω²/σ²`, i.e.

```
k_n(argmax S) = √3·(ω/σ)·√n     —  confirms attempt1's own k_n≍√n claim, taken on its own terms.
```

This calculation is **correct** — it is simply the answer to the wrong question. `S(k_n)` asks
"how confidently can a test distinguish the true peak from noise, AT the one known-correct
location `m=k₀`?" That is CKP's own question (they are estimating a *level*, `∫σ ds`, and want
the tightest confidence interval around it). The delay estimator instead asks "having to search
over `O(n)` unknown candidate locations, how far off will the arg-max land?" — a **localization**
question, not a detection-at-a-known-point question. Nothing in attempt1's derivation ever
computes this second, actually-relevant quantity; §4.4 instead silently substitutes the
`S`-maximizing `k_n=√n` into the (correctly derived, but merely upper-bound) resolution formula
`k_n·δ_n`, without ever checking that `k_n·δ_n` is itself minimized there. It is not.

### 2.2 The localization-resolution formula, derived here for the first time

Near the true peak the signal is, from attempt1's own exactly-proven §4.2 result,
`𝔼[SS(k₀+d)] = A·k_n·ψ₂(d/k_n)`, `d:=m-k₀`. Expanding `ψ₂` locally around its own maximum
(`ψ₂` is even and has a well-defined curvature at `0` away from its one non-smooth point),

```
𝔼[SS(k₀+d)]  ≈  A·k_n·ψ₂(0)  +  (A·ψ₂''(0)/2)·d²/k_n.
```

The curvature of the mean function *in tick units* is therefore `f''(0) ∝ A/k_n` — the bump gets
both taller (∝`k_n`) **and** proportionally flatter (curvature ∝`1/k_n`) as `k_n` grows. A
standard local-quadratic argmax perturbation argument (three-point interpolation near a smooth,
symmetric peak in additive noise of local standard deviation `σ_v`; the discrete analogue of
"argmax error ≈ noise / curvature") gives

```
d_err(k_n)  :=  std(m̂ - k₀)  ∝  σ_v(k_n) / |f''(0)|  ∝  k_n · σ_v(k_n).
```

This is the note's own new contribution — a distinct calculation from attempt1's §4.3–4.4, using
the SAME variance formula but asking the resolution question, not the detection question.
Substituting `σ_v(k_n)`:

```
d_err(k_n)  ∝  k_n·√(n·k_n)·(σ²k_n/n + ω²/k_n)   =   σ²·k_n^{2.5}/√n  +  ω²·√n·√k_n.
```

**Both terms are strictly increasing in `k_n` for every `k_n>0`.** Unlike `S(k_n)`, `d_err(k_n)`
has **no interior minimum** — resolution degrades monotonically across the *entire* range of
`k_n`, all the way down to the smallest `k_n` for which the estimator works at all. This is the
precise sense in which attempt1's §4.3 optimized the wrong objective: `S(k_n)` is unimodal with an
interior maximum at `k_n≍√n`; `d_err(k_n)` is monotone, with its minimum sitting at a **boundary**
— the detectability floor — not an interior point.

### 2.3 The detectability floor: `k_n* ≍ n^{1/3}`, not `n^{1/2}`

`d_err(k_n)` is not the whole story near the floor: the local-quadratic approximation above is
only valid once the peak has actually been found by the global argmax over `O(n)` candidates in
the first place. Below some threshold, `H(k_n)` fails to clear the background level `σ_v(k_n)` at
all and the estimator degenerates to (in effect) a uniform random guess over the search grid —
exactly the naive/noise-blind estimator's own observed failure mode (attempt1 §5.2). Requiring
the peak to clear the noise floor by a safety margin that (heuristically, not rigorously derived
here — the same honestly-flagged gap as attempt1's own §4.5) grows like `√(log n)` to account for
the argmax being taken over `Θ(n)` roughly-independent trial locations:

```
H(k_n) ≳ c·√(log n)·σ_v(k_n).
```

In the regime relevant near the floor (`k_n` small, so the `ω²/k_n` noise term dominates the
`σ²k_n/n` signal-variance term in `σ_v`), this gives `A·k_n·ψ₂(0) ≳ c√(log n)·ω²·√(n/k_n)`, i.e.

```
k_n*  ≍  [ ω²·√(log n) / (A·ψ₂(0)) ]^{2/3} · n^{1/3}.
```

**The dominant power is `n^{1/3}`, not `n^{1/2}`** — a slowly-growing `(log n)^{1/3}` correction
sits on top of it, which for practical purposes is exactly the shape of attempt1's own
first-draft speculation `k_n≍n^{1/3+ε}` (§4.4, original form) — the speculation attempt1 itself
concluded was refuted. **It was not refuted; attempt1's own Monte Carlo (§2.1 above, and §3
below) shows the opposite ranking from what attempt1's prose reported.** Combined with §2.2:
since `d_err(k_n)` is monotone increasing with no interior optimum, and detection is impossible
below `k_n*`, **the resolution-optimal bandwidth sits AT the detectability floor**,
`k_n ≍ n^{1/3}` (times a slow safety-margin factor) — this is the corrected condition, replacing
attempt1's `k_n≍√n`.

### 2.4 Fresh numerical validation — an independent bandwidth sweep

`p18_bandwidth_sweep.py`, new code, new seed (`20260815`, independent of the main experiment's
`20260814`), fixed `n=20{,}000` (`k₀=1{,}000`), same `σ₁=σ₂=1, ρ=0.6, ω=0.05` as the main
experiment, `500` reps per point, `34` log-spaced `k_n` values from `3` to `1600` — designed
before running to test exactly §2.2–2.3's predictions, and run once (no post-hoc grid tuning).
Full table in `results/p18_bandwidth_sweep_results.json`; the shape:

| `k_n` range | RMSE (ticks) | regime |
|---|---|---|
| `3–9` | `2624 → 259` | **undetected** — estimator ≈ random guess over the search grid, rapidly improving as `k_n` approaches the floor |
| `11` | `0.77` | **sharp transition** — RMSE crashes by `>300×` over one grid step |
| `14–29` | `0.66 → 0.59` | still improving slightly; **global minimum at `k_n=29`** |
| `36–422` | `0.65 → 12.85` | **monotonically increasing, zero violations** (`14` grid steps across this range, every single one worse than the last -- corrected from an earlier draft's overcount of `36`, a miscount independently caught by a re-verifier; the underlying zero-violations claim itself is unaffected) |
| `511–1600` | `132 → 1051`, non-monotone | a **second, qualitatively different** breakdown once `k_n` approaches/exceeds `k₀=1000` (§4 below) -- **caveat added after re-verification**: a re-verifier's own repeat of this sweep at a fresh seed found the breakdown's exact location and shape are seed-fragile (non-monotone across seeds, driven by rare large-error draws), so treat this specific table row as one noisy realization illustrating that a second regime exists, not as a stable, reproducible transition point |

Cross-checks against theory (`results/p18_bandwidth_sweep_results.json → analysis`):

- **Detectability transition** (empirical: between `k_n=9` and `k_n=11`) vs. the `√(log n)`-margin
  threshold `k_n*≈9.97` (§2.3 formula, this `n`, these parameters) — matches to within one grid
  step. The *bare* (no safety margin) threshold `k_n*≈3.68` under-predicts the transition by
  roughly `3×`, confirming a real, order-of-magnitude log/union-bound safety margin is needed —
  exactly the mechanism §2.3 flags as heuristic, not rigorously derived.
- **Resolution-minimizing `k_n`** (empirical: `29`) vs. `n^{1/3}=27.1` — matches to within `7%`,
  far closer than to `√n=141.4` (`4.9×` off).
- **Monotonicity past the minimum**: `0` violations from `k_n=29` up to `k_n=422` (`14`
  consecutive grid steps, every one worse than its predecessor -- corrected from an earlier
  draft's overcount of `36` steps, caught by a re-verifier; the qualitative claim itself is
  unaffected) — a direct, sharp confirmation of §2.2's "no interior optimum, resolution degrades
  monotonically" claim, at least in this sub-range (see the `511–1600` "second breakdown" row
  above and its seed-fragility caveat for where this stops holding).
- **Magnitude cross-check against verifier 1's own independent sweep** (different code, no
  code shared with this script): verifier 1 reported "roughly `4×` worse at `k_n=141` than at
  `k_n~25–30`" and "roughly `20×` worse at `k_n=400`." This script's own numbers:
  `RMSE(135)/RMSE(29) = 2.349/0.592 = 3.97×`; `RMSE(422)/RMSE(29) = 12.854/0.592 = 21.7×` — both
  match verifier 1's independently-obtained figures to within `10%`, from a wholly separate
  implementation and random seed.

### 2.5 Practical bandwidth recommendation

Use `k_n ≍ c·n^{1/3}` with a small constant `c` chosen to sit comfortably above the sharp
detectability transition (empirically `k_n* ≈ 10` at `n=20{,}000`, versus `n^{1/3}=27.1` — i.e.
the resolution optimum already carries roughly `2.7×` of margin over the bare transition without
any extra tuning) — **not** `k_n≍√n`. In the note's own `k_n = round(K·n^γ)` convention
(`p18_rate_experiment.py`), this means `γ≈1/3`, not `γ=0.5`. Attempt1's own Monte Carlo happened
to test `γ=0.35` — close to, though not exactly at, this now-derived optimum — which is *why* it
outperformed `γ=0.5` so clearly and increasingly with `n` (§3.2 below quantifies the growing gap).
This is a genuine, actionable correction: a practitioner deploying this estimator should target
`k_n` an order of `n^{1/3}`, and should expect CKP's own `√n` rule of thumb (correct for their own
covariance-level estimation problem) to give **detectably worse** delay-localization accuracy,
growing worse (not better) as `n→∞`, because the gap `k_n^{CKP}/k_n^{*} ≍ n^{1/2-1/3} = n^{1/6}`
grows without bound.

**What is NOT established here**: the safety-margin constant is fit to one `(n,\text{parameter})`
configuration only; the `√(log n)` union-bound mechanism is stated heuristically, not proven (the
same class of gap attempt1's own §4.5 already flags for the rate itself, now also present in the
bandwidth-choice derivation); and the second breakdown regime at `k_n\gtrsim k_0/2` (§2.4's last
row) is reported but not derived (§4 connects it to the same root issue as item 2, without fully
resolving it).

---

## 3. The corrected asymptotic rate

### 3.1 Why `k_n/k_0 < 1` is not a strict-enough regime filter

`p18_rate_experiment.py`'s own slope fit already tried to exclude "edge regime" points, but its
filter was `k_n < k_0` (strict inequality, ratio `<1`) — far too permissive. At `γ=0.5`, the two
smallest tested `n` have `k_n/k_0 = 0.89` (`n=2{,}000`) and `0.63` (`n=4{,}000`): the
pre-averaging window is *comparable in width* to the delay itself, nowhere near the `k_n≪k_0`
regime §4.2's exact `ψ₂`-bump derivation implicitly assumes for its Riemann-sum/compact-support
argument to be a clean, isolated feature (rather than one already interacting with the `m=0`
boundary of the one-sided search grid, or with its own reflection). This repair instead filters on
the **ratio** `k_n/k_0`, at three thresholds tested for sensitivity (not cherry-picked to produce
a target answer): `0.20`, `0.15`, `0.10`.

### 3.2 Reanalysis of the existing, already-committed data

Applied to `results/p18_rate_results.json` exactly as committed (`p18_rate_repair.py`, Part (a) —
no new simulation for this half):

| bandwidth | threshold `k_n/k_0≤` | points used (`n`) | slope | `R²` |
|---|---|---|---|---|
| `γ=0.35` | (none — original, all 7) | `2,000–128,000` | `−0.927` | `0.998` |
| `γ=0.35` | `0.20` | `4,000–128,000` (6 pts) | `−0.902` | `0.998` |
| `γ=0.35` | `0.15` | `8,000–128,000` (5 pts) | `−0.874` | `0.9993` |
| `γ=0.35` | `0.10` | `16,000–128,000` (4 pts) | `−0.862` | `0.9989` |
| `γ=0.5` | (none — original, all 7) | `2,000–128,000` | **`−1.272`** | `0.912` |
| `γ=0.5` | `0.20` | *(none — insufficient points)* | — | — |
| `γ=0.5` | `0.15` | *(none — insufficient points)* | — | — |
| `γ=0.5` | `0.10` | *(none — insufficient points)* | — | — |

**`γ=0.5`'s existing data cannot even produce a regime-filtered fit at any of the three
thresholds** — only `n=128{,}000` (`k_n/k_0=0.112`) clears even the loosest (`0.20`) bar, and a
slope needs at least 3 points. This by itself is direct, independent confirmation of verifier 3's
diagnosis: attempt1's headline `−1.272` number was fit almost entirely on pre-asymptotic points.
`γ=0.35`'s own filtered slopes (`−0.86` to `−0.93` depending on threshold — note these do **not**
match `−1.272` either, and are *closer to* but not identical to the eventual `γ=0.5` clean-regime
number below) confirm the direction of the correction using only already-committed numbers, no
new code required for this half.

### 3.3 Fresh extension: `γ=0.5` carried to `n=1{,}024{,}000`

Since `γ=0.5`'s own existing range never reaches the clean regime, `p18_rate_repair.py` Part (b)
draws **fresh, independently-seeded** (`20260816`, distinct from the main experiment's `20260814`)
simulations at `n \in \{128{,}000,\ 256{,}000,\ 512{,}000,\ 1{,}024{,}000\}`, `γ=0.5` only (raw and
the other two bandwidths are not needed for this specific fix), `300` reps per point (reduced from
`400` to keep the `n=1{,}024{,}000` point tractable — documented, not hidden; still ample for a
stable point estimate). Wall time `24.4s / 51.2s / 104.2s / 210.9s` respectively
(`results/p18_rate_repair_results.json`).

| `n` | `k_n` | `k_n/k_0` | RMSE |
|---:|---:|---:|---:|
| `128,000` (fresh draw) | `716` | `0.1119` | `0.00008395` |
| `256,000` | `1,012` | `0.0791` | `0.00005108` |
| `512,000` | `1,431` | `0.0559` | `0.00002731` |
| `1,024,000` | `2,024` | `0.0395` | `0.00001703` |

(The fresh `n=128{,}000` draw's RMSE, `0.00008395`, sits within `5.1\%` of the original run's
independent `0.00008848` at the same `n` and `k_n` — a direct noise-level cross-check confirming
the RMSE point estimates themselves are stable across independent seeds, not an artifact of one
particular draw.)

Combining these with the existing committed `γ=0.5` points (both `n=128{,}000` draws kept as
**separate** points — two independent noisy estimates of the same underlying quantity, not double
counting) gives, at last, enough clean-regime points for a real fit:

| threshold `k_n/k_0≤` | points used | slope | `R²` |
|---|---|---|---|
| `0.20` | `64,000` / `128,000`(×2) / `256,000` / `512,000` / `1,024,000` (6 pts) | `−0.772` | `0.997` |
| `0.15` | `128,000`(×2) / `256,000` / `512,000` / `1,024,000` (5 pts) | `−0.792` | `0.997` |
| `0.10` | `256,000` / `512,000` / `1,024,000` (3 pts) | `−0.792` | `0.993` |

**Stable across all three thresholds in this particular run** (`−0.77` to `−0.79`, a `2.5\%`
spread) — evidence this is a genuine asymptotic property, not a fitting artifact of any one
threshold choice. **Caveat added after re-verification**: this specific `2.5\%`-tightness figure
is somewhat parameter-dependent, not a universal constant -- one re-verifier's own independent
Monte Carlo (different noise law, delay, correlation/vol parameters, fewer reps at the largest
`n`) found a wider, shallower range (`−0.63` to `−0.72`) under otherwise-comparable
regime-filtering, while two other re-verifiers' independent designs landed closer to this note's
own bracket. The robust, well-triangulated claim across all reverification attempts (six
independent designs in total) is the qualitative one: the corrected rate sits somewhere in
roughly `[-0.9,-0.6]`, decisively not near attempt1's original `−1.272`, and safely inside HRY's
own proven `−1` ceiling -- treat the specific `2.5\%` figure as descriptive of this one run's
parameters, not as a precision claim that generalizes.

### 3.4 The corrected rate, and the ceiling check

Combining §3.2's `γ=0.35` numbers (`−0.86` to `−0.93` depending on threshold, tightening toward
`−0.86`/`−0.87` as more pre-asymptotic points are excluded) with §3.3's `γ=0.5` numbers (`−0.77`
to `−0.79`, essentially threshold-independent): **the honestly re-measured asymptotic rate is
approximately `−0.8`**, with the two bandwidth paths bracketing it from `≈−0.79` (`γ=0.5`) to
`≈−0.87` (`γ=0.35`). This is a **re-measurement**, not an adoption of any verifier's number
unchecked: it was obtained from this note's own regime-filter design (three thresholds, not
tuned to match anyone) and its own fresh, independently-seeded simulation extension. It happens to
land close to (though it does not exactly reproduce) the `≈−0.77` figure two of the three
verifiers converged on from two further independent simulation designs of their own (different
noise laws, different planted delays, different seeds) — four independent designs (attempt1's own,
verifier 1's, verifier 3's, and this repair's) now agreeing the honest rate sits in roughly
`[−0.9, −0.77]`, decisively rejecting attempt1's original `−1.272`.

**Ceiling check** (explicitly performed, as the task instructs, going forward): HRY's own primary
text (Section "About the rate of convergence," quoted verbatim, arXiv:1303.4871v1) states their
own *noiseless* raw contrast estimator attains rate `v_n` arbitrarily close to `n^{-1}` — "the
nearly obtained rate `δ_n=n^{-1}` is substantially better than the usual `n^{-1/2}`-rate," because
the contrast's limit is a non-regular, non-differentiable (change-point-type) object, not a
standard parametric one. No honestly-measured rate for the strictly-harder **noisy** pre-averaged
problem should therefore ever come out steeper than `−1`. All of §3.2–3.3's corrected numbers
(`−0.77` to `−0.93`) comfortably satisfy this. Attempt1's own original `−1.272` **violates** it (a
red flag attempt1 never checked for), and — an independent confirmation from outside this note
entirely — verifier 3's own fresh all-`8`-point Monte Carlo slope of `−1.695` violates it far more
severely, while verifier 3's own asymptotic-tail-only re-fit (`−0.767`) does not. This ceiling
check is now a standing item for any future rate claim in this line of work, per the task's own
instruction.

---

## 4. Are items 1 and 2 the same root cause?

**Related, but not identical — both traced explicitly here, not merely asserted.** Both findings
are symptoms of the same *unchecked* assumption: that once a point nominally satisfies "`k_n` is
asymptotically smaller than `k_0`," the leading-order formulas of §4.2–4.3 can be trusted
quantitatively at whatever finite `(n,k_n)` happens to be tested, with no explicit check of *how
far* into the assumed regime that particular point actually sits. Concretely:

- **Item 2's mechanism** is a **pure curve-fitting bug**: at small `n` with `γ=0.5`, `k_n` is not
  yet small relative to `k_0` (ratios `0.89`, `0.63`), so the finite-sample RMSE at those points
  does not yet track the clean asymptotic law, and including them inflates the fitted slope. This
  bug exists independent of any conceptual confusion about *which* bandwidth to prefer — it would
  occur even if attempt1 had never written §4.3's SNR argument at all.
- **Item 1's mechanism** is a **conceptual/optimization-target bug**: attempt1 maximized the wrong
  function (`S(k_n)`, point-SNR) instead of minimizing the right one (`d_err(k_n)`, localization
  error). This error exists at every `n`, including arbitrarily large `n` with `k_n/k_0` held
  arbitrarily small — it is not a finite-sample artifact at all, and would persist even with
  infinite data.

So the two are **not the same bug**. But §2.4's fresh bandwidth sweep turned up **independent,
direct evidence that the same `k_n/k_0`-not-small-enough contamination that drives item 2 also
shows up on the bandwidth axis**: the sweep's one monotonicity violation, and the order-of-
magnitude RMSE jump starting at `k_n=511` (`k_n/k_0≈0.51`), sits exactly where `k_n` stops being
small relative to `k_0=1{,}000` — the same qualitative boundary, now hit from the *large-`k_n`*
side rather than the *small-`n`* side. In other words: item 2 is "`k_n/k_0` too close to `1` because
`n` is too small (at fixed `γ`)"; the newly-observed second breakdown regime in §2.4 is
"`k_n/k_0` too close to (or past) `1` because `k_n` is too large (at fixed `n`)" — literally the
same ratio crossing the same danger zone from the other direction. **This is genuinely the same
underlying regime-boundary quantity (`k_n/k_0`) misbehaving in both places**, even though the
*consequence* attempt1 drew from it differs (a fitting artifact in one case, a wrong-optimum
conclusion in the other). The fix applied in both places here is the same in spirit: make the
`k_n/k_0` regime boundary an explicit, checked, reported quantity — never an implicit assumption —
before trusting any leading-order formula's numerical output. §2.2–2.3's derivation itself,
however, is a standalone correction that holds regardless of this connection; the connection is a
genuine, additional finding, not the sole explanation for item 1.

---

## 5. Citation fix: CKP's own "companion paper" is Christensen–Podolskij–Vetter, not Koike

Attempt1 §2.2 (and its Citations section, §8) states CKP's forward-referenced companion-paper CLT
is "Koike (2013, arXiv:1302.4887)." Re-checked directly against CKP's own full text
(`ckp2010_full.txt`, `pdftotext -layout` of the Duke-hosted freely-available copy of Christensen,
Kinnebrock & Podolskij (2010), *J. Econometrics* 159, 116–133), the sentence immediately after
their own Proposition 1 reads (verbatim, OCR-cleaned):

> *"A proof of the much stronger result, the CLT for `HY[Y]ₙ^{(k,l)}`, will be given in a companion
> paper to this one (see Christensen et al., 2010)."*

CKP's own reference list resolves this precisely (verbatim):

> *"Christensen, K., Podolskij, M., Vetter, M., 2010. A central limit theorem for the
> Hayashi–Yoshida estimator under microstructure noise and non-synchronous trading. Working
> Paper. University of Aarhus."*

— a **different** paper from Koike (2013). This working paper was later published as **Christensen,
K., Podolskij, M. & Vetter, M. (2013), "On covariation estimation for multivariate continuous Itô
semimartingales with noise in non-synchronous observation schemes," *Journal of Multivariate
Analysis* 120, 59–84** (title changed between the working-paper and journal versions — common in
this literature — confirmed via the Aarhus University institutional repository listing; same
authors, same journal/volume/pages the task brief specified). **Koike, Y. (2013,
arXiv:1302.4887, "Limit theorems for the pre-averaged Hayashi–Yoshida estimator with random
sampling")** is real, was read in full (confirmed again here), and genuinely modifies CKP's
estimator — proving consistency and asymptotic mixed normality at the optimal rate for a version
adapted to random/endogenous sampling times — but it is a **separate, later** paper, not the one
CKP's own text names. **Fix applied**: cite Christensen–Podolskij–Vetter (2010 WP / 2013 JMVA) as
CKP's own promised companion CLT; keep Koike (2013) as a correctly-characterized, separate,
additional reference. **Not load-bearing**: attempt1's own §4.6 never attempts or uses any CLT, so
no numerical or logical claim in either note depends on this citation.

---

## 6. Framing fix: this is not "exactly CKP's own eq. (27) move"

Attempt1 §2.3 states the combination attempted "is a direct, structurally faithful extension of
CKP's own already-published move, not a fresh invention," and §3.2 describes the note's
construction as "exactly CKP's own eq. (27) move." Re-checked directly against CKP's own eq. (27)
(`ckp2010_full.txt`, verbatim, their own notation, `HY_{k_n} := \int_0^1 g(x)\,dx`):

```
HY[Y]_n^{(k,l)} = (1/HY_{k_n}^2) · Σ_{i=0}^{n_k-k_n+1} Σ_{j=0}^{n_l-k_n+1} V̄_i^{k,n} V̄_j^{l,n} ·
                  1{ (t_i^{(k)}, t_{i+k_n}^{(k)}] ∩ (t_j^{(l)}, t_{j+k_n}^{(l)}] ≠ ∅ }
```

— a **double sum** over every pair `(i,j)` of pre-averaged-return windows (one from each series)
whose calendar-time supports **overlap** (an `O(k_n)`-neighbors-per-`i` overlap-counting
construction, purpose-built for genuinely non-synchronous data with possibly different index
sets, generalizing raw Hayashi–Yoshida). This note's own construction, `C̃ₙ(m) = Σᵢ ΔX̄ᵢ·ΔȲ_{i+m}`,
is a **single sum** over `i`, with exactly *one* `j=i+m` per `i` (the shift `m` is a single,
global translation applied to the whole series, not a per-`i` overlap test) — structurally
different from eq. (27).

The note's diagonal single-sum structure is, instead, essentially CKP's own **separate** eq. (9)
univariate/synchronous MRC estimator,

```
MRC[Y]_n = [n/(n-k_n+2)] · (1/(2k_n)) · Σ_{i=0}^{n-k_n+1} Ȳ_i^n (Ȳ_i^n)ᵀ      (CKP eq. 9)
```

— also a single sum over one common index `i` (assumes synchronous, contemporaneous sampling, no
overlap-indicator machinery at all), generalized here with HRY's own shift-search (`i↦i+m`) grafted
on top. CKP's own **Theorem 2** (the CLT for this estimator, `n^{1/4}(MRC[Y]_n - ∫σ\,ds)
\xrightarrow{d_s} N(0,\text{avarMRC})`, at their own balanced-pre-averaging bandwidth
`k_n≍θ√n` — confirmed directly from the primary text) is therefore the correct citation for the
`O(n^{-1/2})`-variance rate cross-check attempt1's own §4.3–4.4 uses, not Proposition 1 / eq. (27)
(a claim about the structurally different, non-synchronous, double-sum estimator).

**Net effect**: none of the note's actual mathematics changes — verifier 2 independently confirmed
`Var(C̃ₙ(k₀)/k_n)=Θ(n^{-1/2})` holds regardless of which CKP construction is used as the reference
point. What changes is the **citation** used for that cross-check (Theorem 1/2, not Proposition
1/eq. 27) and the **framing**: this note's actual combination — HRY's shift-search structure
grafted onto CKP's pre-averaged *returns*, via a diagonal (not double-sum/overlap-indicator)
contrast — sits structurally between CKP's own two separate estimators, and is more novel than
attempt1's "not a fresh invention" framing claimed. Attempt1's §2.3 and §3.2 language is
superseded by this paragraph; nothing else in attempt1 depended on the overstated framing.

---

## 7. Minor polish (item 5, both fixed)

**(a) Attempt1 §4.1's summation-by-parts formula was missing one boundary term.** Re-derived here
by hand, directly, from `Δε̄ᵢˣ = Σ_{r=1}^{k_n-1} g(r/k_n)\,(ε_{i+r}-ε_{i+r-1})`: reindexing the two
halves of this sum over a common index `j=0,\dots,k_n-1` and collecting terms gives

```
Δε̄ᵢˣ  =  −g(1/k_n)·εᵢˣ  −  Σ_{r=1}^{k_n-1} [g((r+1)/k_n) − g(r/k_n)]·ε_{i+r}ˣ,
```

i.e. attempt1's own sum **plus** one extra boundary term at `j=0`, coefficient `-g(1/k_n)=-1/k_n`
(using `g(x)=\min(x,1-x)`; the top-end boundary term attempt1's sum already captures correctly via
`g(k_n/k_n)=g(1)=0`). This extra term has the same `O(1/k_n)` order as every other term in the sum
(`g` is piecewise-linear with unit slope, so each bracketed difference is also `O(1/k_n)` by the
mean value theorem) — adding one more such term to a sum of `k_n-1` of them changes
`Var(Δε̄ᵢˣ)` by a relative `O(1/k_n)` correction, leaving the leading-order
`Var(Δε̄ᵢˣ)≈ω_X²ψ₁/k_n` attempt1 derived and used throughout §4.3–4.5 **unchanged**. Pure
transcription slip, as verifier 1 characterized it; does not touch any committed numerical result
(the actual code, `p18_lib.preaverage`, implements pre-averaging directly from CKP's eq. (6), never
via this by-hand identity at all).

**(b) Attempt1 §4.2's exact-vanishing threshold is off by one tick.** Re-derived here: the
covariance sum `Cov(ΔX̄ᵢˢⁱᵍ,ΔȲ_{i+m}ˢⁱᵍ) ∝ Σ_{s=1}^{k_n-1} g((s-d)/k_n)\,g(s/k_n)\cdot
\mathbb{1}\{1≤s-d≤k_n-1\}` (`d:=m-k_0`) requires the length-`(k_n-1)` integer intervals `[1,k_n-1]`
and `[d+1,d+k_n-1]` to overlap. Two intervals of that length overlap iff `|d|≤k_n-2`; hence the sum
— and `𝔼[SS(m)]` — is exactly zero once `|m-k_0|≥k_n-1`, not merely once `|m-k_0|≥k_n` as
attempt1's §4.2 states. The **qualitative** claim (exact, compact support, no approximation
involved in the "far" vanishing) is completely unaffected; only the precise boundary shifts by one
tick, confirming verifier 2's finding exactly.

Neither fix changes any number in attempt1 §5 or in this note's own §§2–3 (both were purely
hand-derivation bookkeeping, downstream of code that was already correct).

---

## 8. Updated verdict

Attempt1's own §0 verdict table and §6 "what is and is not established" list stand **except**
for the two rows corrected in this note's own opening summary table. Restated in full:

- **Still established, unchanged**: HRY's own contrast/Theorem 1/Proposition 2 and verbatim
  "presumably" gap (attempt1 §1); the primary-source-grounded choice of pre-averaging over
  uncertainty zones (attempt1 §2, modulo §5–6 above's citation/framing fixes); the exact `ψ₂`-shaped
  signal result (attempt1 §4.2, modulo §7(b)'s one-tick boundary correction); the
  `O_P(k_nδ_n)` **upper bound** derivation itself (attempt1 §4.4 — still a valid, if loose, upper
  bound; it is attempt1's claim about *which* `k_n` achieves the best version of it that is
  corrected here); the qualitative Monte Carlo finding that the naive noise-blind estimator is
  asymptotically uninformative while the pre-averaged estimator is genuinely consistent (attempt1
  §5.2–5.3, numbers unchanged).
- **Corrected here**: the bandwidth-optimality condition (`k_n≍n^{1/3}`, not `√n` — §2); the
  asymptotic rate (`≈−0.8`, not `−1.272` — §3); the companion-CLT citation (§5); the
  eq.-(27)-vs-eq.-(9) framing (§6); two minor hand-derivation transcription slips (§7).
- **Still NOT established** (unchanged from attempt1 §6, and not addressed by this repair): a
  rigorous uniform-in-shift tail bound upgrading either the original heuristic rate argument or
  this note's own detectability-threshold argument (§2.3's `√(log n)` margin) to a proven theorem;
  a rigorous account of why the corrected empirical rate (`≈−0.8`) sits strictly between the
  derived upper bound and HRY's own `−1` noiseless ceiling, rather than being derived directly;
  extension beyond the synchronous integer-shift toy case; any form of CLT; the precise constant
  multiplying `n^{1/3}` in the resolution-optimal bandwidth (fit to one parameter configuration
  only, here); and a full explanation (only a mechanistic connection is offered, §4) of the second,
  large-`k_n` breakdown regime this repair's own bandwidth sweep newly surfaced (§2.4's last row).
  **This repair has itself not yet been independently adversarially verified.**

---

## 9. Reproduction

```
cd research/problem18_noise_robust_leadlag
python p18_selftest.py              # unchanged from attempt1 -- unit tests still pass
python p18_rate_experiment.py       # unchanged from attempt1 -- reproduces the ORIGINAL (now
                                     # partly superseded) results/p18_rate_results.json
python p18_bandwidth_sweep.py       # NEW -- Section 2's fresh fixed-n=20,000 bandwidth sweep,
                                     # seed 20260815, ~155s, writes
                                     # results/p18_bandwidth_sweep_results.json
python p18_rate_repair.py           # NEW -- Section 3's regime-filtered reanalysis + fresh
                                     # large-n extension, seed 20260816, ~6.5 min, writes
                                     # results/p18_rate_repair_results.json
```
Every number quoted in §§2–4 above is read directly out of `results/p18_bandwidth_sweep_results.json`
and `results/p18_rate_repair_results.json`; none is hand-transcribed. Every number quoted from
CKP's primary text (§§5–6) is read directly out of a local `pdftotext -layout` extraction of the
freely-available Duke-hosted copy of Christensen, Kinnebrock & Podolskij (2010); every number
quoted from HRY (§1, §3.4) is read directly out of a local `pdftotext -layout` extraction of
arXiv:1303.4871v1, both re-fetched and re-extracted fresh for this repair (not reused from
attempt1's own session).

---

## 10. Citations and sources

Hoffmann, M., Rosenbaum, M. and Yoshida, N. (2013), "Estimation of the lead-lag parameter from
non-synchronous data," *Bernoulli* 19(2), 426–461, DOI `10.3150/11-BEJ407`, arXiv:1303.4871v1
[math.ST] — re-fetched and re-extracted directly from arXiv for this repair; the verbatim
"About the rate of convergence" passage (§3, above) and the verbatim microstructure-noise
disclaimer (already quoted in attempt1 §1.4, re-confirmed here byte-for-byte against a fresh
extraction) and the `[21]`/`[22]` reference-list entries (re-confirmed exactly matching attempt1's
own citation) are all read directly from the primary text.

Christensen, K., Kinnebrock, S. and Podolskij, M. (2010), "Pre-averaging estimators of the ex-post
covariance matrix in noisy diffusion models with non-synchronous data," *Journal of Econometrics*
159, 116–133 — re-fetched directly (freely-available PDF, `public.econ.duke.edu` mirror,
`ckp_pre_av_rcov_joe_10.pdf`) and re-extracted locally via `pdftotext -layout` for this repair
(a fuller, more complete extraction than attempt1's own partial/truncated read); eq. (9) (MRC,
§6 above), eq. (27) and the immediately-following companion-paper sentence (§5–6 above), and the
exact reference-list entry for "Christensen et al., 2010" (§5 above) are all read and quoted
directly from this fresh extraction, not from attempt1's own (partial) copy.

Christensen, K., Podolskij, M. and Vetter, M. (2010), "A central limit theorem for the
Hayashi–Yoshida estimator under microstructure noise and non-synchronous trading," Working Paper,
University of Aarhus — **the citation corrected onto, in place of Koike (2013), in §5 above**;
later published as Christensen, K., Podolskij, M. and Vetter, M. (2013), "On covariation
estimation for multivariate continuous Itô semimartingales with noise in non-synchronous
observation schemes," *Journal of Multivariate Analysis* 120, 59–84 (title change between working
paper and journal publication confirmed via the Aarhus University institutional repository
listing for this paper; not independently read in full here beyond the abstract/listing level —
flagged, not hidden: this repair confirms the correct citation target but does not itself read
this paper's own proofs, since attempt1's own §4.6 never used or needed its CLT).

Koike, Y. (2013), "Limit theorems for the pre-averaged Hayashi-Yoshida estimator with random
sampling," arXiv:1302.4887v2 [math.ST] — re-confirmed here (abstract and main-theorem structure)
as a real, separate, later paper that modifies CKP's estimator for random/endogenous sampling
times and correlated noise; kept as a correctly-characterized additional reference, not as CKP's
own promised companion paper (§5 above corrects attempt1's mis-citation).

`notes/problem18_noise_robust_leadlag/attempt1.md` — the note this repair corrects; every specific
claim superseded here is cross-referenced to its attempt1 section throughout §§2–7 above, per this
project's own standing convention for repair rounds (matching problem 4's
`attempt2_symmetric_sector.md` and problem 7's `attempt2_hedgeratio.md`).

The three independent adversarial verifier reports on `attempt1.md` — not committed to this repo
as separate files; their findings are summarized in the task brief this repair responds to and
addressed point-by-point in §§1–7 above (verifier 1: §§2, 4; verifier 2: §§6, 7(b); verifier 3:
§§3, 4).
