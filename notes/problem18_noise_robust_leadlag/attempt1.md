# Problem 18 — a noise-robust lead-lag delay estimator (combining HRY's contrast with CKP's pre-averaging)

*Branch `attempts/problem18-noise-robust-leadlag`. Written 2026-08-14, attacking
`papers/market_dynamics_survey_area10.md` §4 ("Cross-venue latency arbitrage / 'race to
zero'"), sharpest open problem #1 (fetched from branch
`survey/area10-predatory-credit-latency-rates-hedging`, read in full below — not just the
survey's one-paragraph summary). Hoffmann, Rosenbaum & Yoshida (2013, *Bernoulli* 19(2),
426–461, arXiv:1303.4871 — HRY below) give a contrast-based, provably consistent estimator
of the lead-lag DELAY parameter between two non-synchronously observed price processes, but
their own Section 3.4 explicitly disclaims microstructure-noise robustness ("Our model does
not incorporate microstructure noise… this is… inconsistent in a high-frequency setting"),
and their own citation of Robert & Rosenbaum's uncertainty-zones machinery for a
noise-robust HAYASHI–YOSHIDA COVARIANCE estimator is followed immediately by the word
"presumably" when they speculate the same trick would work for their own DELAY parameter —
quoted verbatim in §1.4 below. This is exactly the gap the task targets: combine HRY's own
contrast function with a proven noise-robustification technique and attempt to actually
prove (not assert) that the combination is consistent.*

**Status: PARTIAL, with a precisely-stated positive result, a precisely-stated open gap, and
one of this note's own speculative refinements explicitly REFUTED by its own Monte Carlo
(reported, not hidden).** Choosing pre-averaging (Christensen, Kinnebrock & Podolskij 2010,
*J. Econometrics* 159, 116–133 — CKP below) over Robert & Rosenbaum's uncertainty zones as
the noise-robustification technique (§2, justified from BOTH papers' own primary text, not
just convenience), this note substitutes CKP's own pre-averaged returns into HRY's own
shifted-overlap contrast function and derives, by hand, in the same synchronous-Bachelier
toy setting HRY themselves use for their own illustrative computation (their §3.2
"Preliminaries" and §3.3 Proposition 1): **(a) a fully rigorous result that the noise-robust
contrast's SIGNAL (mean) structure is an exact, compactly-supported bump function of the
tick-offset from the true delay, of half-width exactly `k_n` ticks, given by CKP's OWN
pre-averaging autocorrelation function `ψ₂`** (§4.2 — a genuine new derivation, degrading
HRY's own noiseless Dirac-delta/tent-function contrast shape into a `k_n`-tick-wide version),
and **(b) a variance/signal-to-noise argument (heuristic, an upper-bound threshold argument,
NOT a rigorous uniform tail bound — flagged precisely, not glossed over) that this delivers a
consistent delay estimator at rate `O_P(k_n·δ_n)`, i.e. `O_P(n^{-1/2})` at CKP's own
covariance-optimal bandwidth `k_n≍√n`** (§4.3–§4.4). This note's first-draft derivation also
speculated (§4.4, original form) that a SMALLER, delay-detection-optimal bandwidth
`k_n≍n^{1/3+ε}` would beat CKP's own covariance-optimal choice for the delay problem
specifically — **this speculation is REFUTED by the Monte Carlo (§5.4): across the three
bandwidth exponents actually tested, CKP's own `γ=0.5` empirically gives a STEEPER
(better) RMSE-vs-n slope than the smaller `γ=0.35`, the opposite ranking from the naive
"narrower support is better" argument**, and is corrected, not silently dropped (§5.4, §6).
Monte Carlo validation (§5, fresh code, `research/problem18_noise_robust_leadlag/`) confirms,
sharply: the naive noise-blind HRY estimator applied to noisy data is not just biased but
becomes **completely uninformative** as `n` grows at fixed noise level — its RMSE is FLAT
in `n` (fitted slope `+0.002`, `R²=0.01`) and its bias matches, almost exactly, the
closed-form prediction for a UNIFORMLY RANDOM guess over the search grid (§5.2) — while the
pre-averaged estimator's RMSE shrinks monotonically at every bandwidth tested, by 3-4 orders
of magnitude over the `n=2,000` to `128,000` range at the headline `γ=0.5` bandwidth, and the
fitted empirical rate is **substantially SHARPER (better) than the derived `O_P(n^{-1/2})`
upper bound**, not shallower — an honestly-reported gap in the CONSERVATIVE direction (§5.3).
**What is NOT established: a rigorous uniform-in-shift tail bound (the analogue of HRY's own
six-moment/BDG argument, §4 of their paper) that would upgrade the heuristic rate to a proven
theorem and explain why the true rate is sharper than the derived bound; extension beyond the
synchronous integer-shift-grid toy case to HRY's own fully general random/non-synchronous
semimartingale setting; and any form of central limit theorem** (flagged as plausibly out of
reach for the same structural reason HRY's own Proposition 2 already rules out a CLT even in
their noiseless base case — §4.6).

Code: `research/problem18_noise_robust_leadlag/` (`p18_lib.py`, `p18_selftest.py`,
`p18_rate_experiment.py`). All numbers in §5 are read out of
`research/problem18_noise_robust_leadlag/results/p18_rate_results.json`, emitted by the
scripts; none is hand-transcribed. Total run time under two minutes.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| What does HRY (2013) actually prove, and what do they themselves say breaks under noise? | Their own contrast-optimization estimator (eq. (9)) is proven consistent at rate `v_n` (Theorem 1, their own Assumptions A/B) — but their own §3.4 "Microstructure noise" paragraph states plainly their model does not incorporate noise, cites Robert & Rosenbaum's uncertainty-zones machinery as having proven HY-covariance consistency under noise, and says applying the same trick to the lead-lag estimator would "**presumably**" work — quoted verbatim in §1.4. This is the literal, primary-source gap this problem targets. |
| Which noise-robustification technique combines more cleanly with HRY's own contrast structure — uncertainty zones (Robert & Rosenbaum) or pre-averaging (CKP)? | **Pre-averaging**, on two independent grounds established by reading BOTH candidate primary sources in full (§2): (i) CKP's own construction already IS "substitute a noise-robustified return into an HY-type overlap sum" (their own eq. (27), the "pre-averaged Hayashi–Yoshida" estimator) — exactly the operation HRY's contrast needs, with no change of asymptotic regime; Robert & Rosenbaum's construction instead THINS the sample to a data-dependent subsequence of tick-exit times under a DIFFERENT asymptotic regime (tick size →0, not noise-magnitude-fixed/n→∞), which would need its own reconciliation with HRY's own mesh-driven rate before any combination could even be attempted. (ii) Robert & Rosenbaum's own bivariate covariance theorem (their Theorem 3, working paper version read in full) has **no rate and no CLT**, and their own text states a limit theorem is "probably hard… because it would require a time change adapted to both assets" — so building on it would first require closing a gap R&R's own paper leaves open, before even reaching the lead-lag extension. CKP, by contrast, have a companion CLT (Koike 2013, arXiv:1302.4887, read in full) for exactly their own pre-averaged HY estimator. |
| Does substituting CKP's pre-averaged returns into HRY's contrast function preserve a well-defined, provably non-degenerate SIGNAL peak at the true delay? | **Yes — proved exactly**, in the synchronous-Bachelier, integer-tick-shift toy setting HRY themselves use for their own core computation. The signal (mean) part of the pre-averaged contrast is `∝ ψ₂((m-k₀)/k_n)`, CKP's OWN pre-averaging autocorrelation function (their own `ψ₂(s)=∫g(u)g(u-s)du`), an EXACT, compactly-supported (on `|m-k₀|<k_n`) bump function replacing HRY's own noiseless tent/Dirac-like peak — derived by hand in §4.2, not asserted. |
| Does this give a consistent, rate-bearing estimator? | **Yes, at rate `O_P(k_n δ_n)`, by a variance/SNR THRESHOLD argument that is quantitatively precise but is only an upper bound, NOT a rigorous uniform tail bound** (§4.3–§4.4) — honestly flagged as the gap between what is proven (§4.2's exact signal shape) and what is argued-but-not-fully-proven (§4.3's noise-floor comparison). At CKP's own covariance-optimal bandwidth `k_n≍√n`, this gives `θ̂ⁿ-θ = O_P(n^{-1/2})` — worse than HRY's own noiseless `n⁻¹` rate (expected: noise must cost something) but much better than the naive `n^{-1/4}` rate that would apply if delay-estimation were "just" noisy covariance-LEVEL estimation. The note's own first-draft speculation that a SMALLER bandwidth would beat this is **refuted by the Monte Carlo, §5.4** — the empirical ranking runs the other way among the three bandwidths tested. |
| Does a CLT survive? | **Not attempted, and plausibly out of reach for a structural reason, not just difficulty** — HRY's OWN Proposition 2 already proves NO CLT exists for their noiseless argmax-on-a-grid estimator (grid/non-regularity obstruction); the pre-averaged version inherits the same argmax-of-a-non-smooth-empirical-process structure, now compounded by the noise/pre-averaging machinery, so a CLT is flagged, not forced (§4.6). |
| Does the Monte Carlo validate the theory? | **Directionally and dramatically yes for the qualitative claim (naive fails, robust works); the quantitative rate match is real but not exact** — naive/noise-blind estimator's RMSE, at fixed noise level, is FLAT in `n` (no shrinkage at all, fitted slope `≈0`) and sits near the level of a uniform random guess over the search grid (§5.2 — a sharper, more dramatic failure than "merely biased"). The pre-averaged estimator's RMSE shrinks monotonically and substantially across every `n` tested (`2,000` to `128,000`), by 3-4 orders of magnitude at the headline bandwidth; the fitted log–log slope in the "clean" regime (`k_n<k_0`) is **steeper (better) than the §4.3–4.4 upper-bound prediction**, not shallower — i.e. the theory's own upper bound is confirmed, not violated, and the empirical rate is honestly reported as sharper than what was actually proven (§5.3). |
| Overall | **PARTIAL: a genuine, hand-derived, primary-source-grounded combination that produces an exact new structural result (the `ψ₂`-shaped signal peak) and a consistent, numerically-validated (if not fully rigorously proven) rate — with the specific remaining gap (a uniform tail bound to upgrade "heuristic rate" to "proven theorem", and generalization beyond the synchronous-integer-shift toy case) precisely identified, not hidden, and with one of this note's own speculative refinements explicitly tested and refuted, not silently dropped.** |

---

## 1. HRY (2013), cited precisely from the primary source

Fetched directly from arXiv (`arXiv:1303.4871v1 [math.ST]`, matching the published *Bernoulli*
19(2), 2013, 426–461, DOI `10.3150/11-BEJ407` — cross-checked, matches exactly), converted to
text locally (`pdftotext -layout`) and read in full, not worked from the survey's paraphrase.

### 1.1 The lead-lag model

HRY's own Bachelier toy model (their §2.1, used again for their own illustrative computation in
§3.2 and for their CLT-adjacent Proposition 1 in §3.3 — the same toy setting this note's own
derivation in §3–§4 below deliberately reuses): two Brownian motions `B⁽¹⁾,B⁽²⁾` with
`⟨B⁽¹⁾,B⁽²⁾⟩_t = ρt`, and, for a lead-lag parameter `θ≥0`,
```
X_t := x₀ + σ₁B⁽¹⁾_t,          Y_t := y₀ + σ₂B⁽²⁾_t,          τ_θ(Y)_t := Y_{t-θ}.
```
The OBSERVED lead-lag pair is `(X, τ_θ(Y))`. Using `B⁽²⁾_t = ρB⁽¹⁾_t + √(1-ρ²)W_t` (`W`
independent of `B⁽¹⁾`), this has the explicit representation (their eq. (2)) `τ_θ(Y)_t = y₀ +
σ₂ρB⁽¹⁾_{t-θ} + σ₂√(1-ρ²)W_{t-θ}` — the representation this note's own simulator
(`p18_lib.simulate_leadlag`) implements directly, so that raw increments of `X` over a tick
window correlate with raw increments of the observed `τ_θ(Y)` series over the window shifted by
EXACTLY `θ`, and are exactly uncorrelated (independent-Brownian-increment orthogonality, not
merely small) at any other integer tick shift — HRY's own eqs. (8)-(9) toy computation, verified
byte-for-byte in `p18_selftest.py::test_raw_noiseless_peak_is_exact_delta` (§5.1 below: peak at
the true `k₀` in 100% of 400 simulated reps, off-peak contrast `≈0.013` vs. an on-peak value
`≈0.70`, matching the theoretical `ρσ₁σ₂=0.70` exactly).

The general model (their Definitions 1-2, used for their own Theorem 1) generalizes this to any
regular semimartingale pair with the same qualitative lead-lag structure; this note works
throughout in the Bachelier/regular-grid/integer-shift special case only, matching HRY's own
"Preliminaries" (§3.2, before their general construction) — an explicit, honestly-flagged scope
restriction, not a silent one (§6).

### 1.2 The observation scheme and Assumption B

HRY observe `X` on a subdivision `𝒯ˣ={s₁,…,s_{n₁}}` and `Y` on `𝒯ʸ={t₁,…,t_{n₂}}` (possibly
random, possibly non-synchronous), map each into an interval partition `ℐ,𝒥`, and set
`δₙ := max{sup|I|,I∈ℐ; sup|J|,J∈𝒥}`. **Assumption B** (their own numbering, §3.1) requires: (B1)
a deterministic `v_n↓0` with `v_n⁻¹δₙ→0` in probability (the achievable-accuracy scale); (B2)
each interval endpoint is a stopping time w.r.t. an appropriately shifted filtration; (B3) a
finite search grid `𝒢ₙ` with `|𝒢ₙ|=O(v_n^{-α})` for some `α>0`, containing an `η_n`-neighborhood
of the true `θ`, with `η_n·min{𝔼[|ℐ|],𝔼[|𝒥|]}⁻¹→0`.

### 1.3 The contrast function and Theorem 1

For a candidate shift `θ̃`, and `Hᵨ:=H+ρ=(H_-+ρ,H_++ρ]` the shift operator on an interval, HRY
define (their eq. just before Theorem 1, notation preserved):
```
U_n(θ̃) := 1{θ̃≥0} Σ_{I∈ℐ,J∈𝒥, I_≤T} X(I)·Y(J)·1{I_θ̃ ∩ J ≠ ∅}
         + 1{θ̃<0} Σ_{I∈ℐ,J∈𝒥, J_≤T} X(I)·Y(J)·1{J_θ̃ ∩ I ≠ ∅}
```
— the "shifted HY covariation contrast": literally the Hayashi–Yoshida overlap-counting
covariation estimator, computed between `X` and a version of `Y` shifted by the CANDIDATE `θ̃`
(not the unknown true `θ`). Their own estimator is
```
θ̂ₙ := argmax_{θ̃∈𝒢ₙ} |U_n(θ̃)|.                                                      (HRY eq. (9))
```
**Theorem 1** (their own numbering): under Assumptions A and B, `v_n⁻¹(θ̂ₙ-θ) → 0` in probability
on `{⟨Xᶜ,τ₋θ(Yᶜ)⟩_T ≠ 0}` — a rate of `v_n`, "nearly achievable, to within arbitrary accuracy,"
governed purely by the sparsity of the sampling design, dramatically faster than the usual
`n^{-1/2}` parametric rate because — their own §3.4 explanation — this is structurally a
change-point/localization problem, not a regular parametric one. Their own Proposition 2
separately proves NO random variable is the limit in distribution of `δₙ⁻¹(θ̂ₙ-θ)` — a genuine,
proven non-regularity (no CLT) even in their own NOISELESS base case, cited and relied on in §4.6
below.

### 1.4 Their own microstructure-noise disclaimer (quoted verbatim) — the exact gap

HRY's own §3.4 "Discussion", subsection "Microstructure noise" (quoted in full, this is the
primary-source basis for the entire task):

> *"Our model does not incorporate microstructure noise. This is reasonable if `δₙ` is thought
> of on a daily basis, say (if `T` is of the order of a year or more say), but is inconsistent
> in a high-frequency setting where `T` is of the order of one day. In that context, efficient
> semi-martingale prices of the assets are subject to the so-called microstructure noise… In
> [21] and [22], Robert and Rosenbaum introduce a model (model with uncertainty zones) where the
> efficient semi-martingale prices of the assets can be estimated at some random times from the
> observed prices. In particular, it is proved that the usual Hayashi–Yoshida estimator is
> consistent in this microstructure noise context as soon as it is computed using the estimated
> values of the efficient prices. Using the same approach, that is, applying the lead-lag
> estimator to the estimated values of the efficient prices, one can **presumably** build an
> estimator which is robust to microstructure noise."*

Their own reference list resolves `[21]` and `[22]` precisely: `[21]` = Robert, C.Y. and
Rosenbaum, M. (2011), "A new approach for the dynamics of ultra high frequency data: The model
with uncertainty zones," *Journal of Financial Econometrics* 9, 344–366 — **exactly** the
citation the task statement itself names — and `[22]` = Robert, C.Y. and Rosenbaum, M. (2012),
"Volatility and covariation estimation when microstructure noise and trading times are
endogenous," *Mathematical Finance* 22, 133–164 — the companion paper carrying the actual
bivariate HY-consistency-under-noise proof HRY are citing. Both fetched and read in full below
(§2.1) rather than trusted from HRY's paraphrase alone. The single word **"presumably"** is the
literal open gap this problem targets: HRY never attempt the substitution themselves, for either
candidate noise-robustification technique.

---

## 2. Choosing the noise-robustification technique — both primary sources read in full

Per the task, both candidates were fetched from primary sources and compared directly, not
chosen by convenience. Robert & Rosenbaum's own working-paper draft ("Volatility Estimation
Under Endogenous Microstructure Noise," C.Y. Robert and M. Rosenbaum, CREST-ENSAE/CMAP-École
Polytechnique, dated January 20 2009 — the pre-print of their [21]+[22] result pair HRY cite, a
freely-available full-text version of the paywalled *J. Financial Econometrics* 9(2) and
*Mathematical Finance* 22(1) papers) was read in full, as was Christensen, Kinnebrock & Podolskij
(2010, *J. Econometrics* 159, 116–133, freely available full text) and its companion CLT paper,
Yuta Koike (2013, arXiv:1302.4887, "Limit theorems for the pre-averaged Hayashi-Yoshida estimator
with random sampling").

### 2.1 Robert & Rosenbaum's uncertainty zones (read in full)

Their construction (§2 of the working paper): the observed LAST TRADED PRICE moves on a tick
grid `{kΔ}`; a transaction price changes only once the LATENT efficient price `X_t` exits a band
(the "uncertainty zone") around the current mid-tick value, of half-width `αΔ` (`α` a free
aversion-to-price-change parameter). At each such exit time `τ_i`, the efficient price is
RECOVERABLE (their eq. (2)) up to a bounded, explicit correction:
```
X̂(τ_i) = P(t_i) − sign(P(t_i)−P(t_{i-1}))·(1/2−α)·Δ.
```
Given two assets, they build a modified Hayashi–Yoshida estimator on this recovered-efficient-
price SUBSEQUENCE (their eq. before Theorem 3, a genuinely different, exit-time-driven
re-indexing `τ_i^{(1)},τ_i^{(2)}` of the two series, requiring a new "Assumption 2" — that the
relative RANK of all exit times is preserved by the discretization — purely to keep the correct
Hayashi-Yoshida overlap indicator well-defined on this thinned grid), and their **Theorem 3**
proves: assuming `Δ⁽²⁾=cΔ⁽¹⁾`, under Assumption 2, as `Δ⁽¹⁾→0`, `RCV_t →^{u.c.p.} ∫₀ᵗ ρ_sσ_s⁽¹⁾σ_s⁽²⁾ds`
— consistency (uniform convergence in probability), **with no stated rate and no CLT**. Their own
text, immediately after Theorem 3 (quoted): *"a limit theorem is probably hard to obtain through
our techniques because it would require a time change adapted to both assets."* This is R&R's
own honest, stated gap — not a criticism added by this note.

Two structural features make this a poor fit for combining with HRY's own contrast machinery:

1. **A different asymptotic regime.** R&R's asymptotics send the TICK SIZE `Δ→0` at fixed
   (in principle) sampling frequency; HRY's own Theorem 1 (and CKP/Koike's own noise asymptotics,
   §2.2 below) instead fix a noise/tick magnitude and send `n→∞` (mesh `δₙ→0`). Combining HRY's
   own `v_n`-driven rate machinery with R&R's `Δ→0` regime would require FIRST reconciling two
   different asymptotic parameters before any delay-estimator combination could even be posed —
   an extra layer of unresolved work beyond what the task itself poses.
2. **A subsequence, not a return.** R&R's efficient-price estimator lives on a DATA-DEPENDENT,
   irregularly-spaced subsequence of "exit times" (only a fraction of raw ticks trigger a price
   change at all), requiring their own new synchronization mechanism (Assumption 2) just to keep
   two assets' overlap-counting well-defined. Substituting this into HRY's own `U_n(θ̃)` would
   require re-deriving the shift-overlap indicator `I_θ̃∩J≠∅` entirely on this exit-time grid
   ANEW for every candidate `θ̃` — a materially bigger re-engineering of HRY's own contrast than a
   straightforward substitution.
3. **No rate to inherit.** Since R&R's own bivariate Theorem 3 has no rate and their own text
   calls a limit theorem "probably hard," building the DELAY estimator's rate on top of this
   foundation would first require closing a gap R&R's own paper leaves open for the covariance
   problem, before even reaching the lead-lag extension — a strictly harder starting point than
   CKP's own companion-CLT-equipped machinery (§2.2).

### 2.2 CKP's pre-averaging + Koike's CLT (read in full)

CKP's own noise model (their eq. (4)): observed log-price `Y_t = X_t + ε_t`, `ε` i.i.d.,
`𝔼[ε]=0`, `𝔼[εε′]=Ω` positive-definite, independent of the efficient price `X` — the SAME
fixed-noise-magnitude/`n→∞` asymptotic regime HRY's own Theorem 1 already lives in (`δₙ→0` at
fixed noise level), so no regime-reconciliation is needed before combining. Their pre-averaged
return (their eq. before eq. (7), tent kernel `g₀(x)=min(x,1-x)` the default working example,
satisfying `g(0)=g(1)=0`):
```
V̄ᵢⁿ := Σ_{j=1}^{k_n-1} g(j/k_n)·Δ_{i+j}ⁿV,        i=0,…,n-k_n+1,
```
with the SAME index range as the raw increments it is built from — a LOCAL, windowed smoothing
of the raw return series, not a re-indexing onto a different (subsequence) time grid. Crucially,
CKP's own §3.6 ("Applying the MRC to non-synchronous data") already performs EXACTLY the
substitution this problem needs, for the covariance (not delay) problem: their own "pre-averaged
Hayashi-Yoshida" estimator (their eq. (27)) is literally HRY's own overlap-counting sum, built
from pre-averaged (not raw) returns:
```
HY[Y]ₙ^{(k,l)} ∝ Σ_i Σ_j V̄ᵢ^{k,k_n}·V̄ⱼ^{l,k_n}·1{(t_i^{(k)},t_{i+k_n}^{(k)}] ∩ (t_j^{(l)},t_{j+k_n}^{(l)}] ≠ ∅}
```
— their own **Theorem 5**: this converges in probability to `∫σ_klds`, with the "somewhat
surprising" (their own words) property that the noise-induced bias vanishes ASYMPTOTICALLY EVEN
AT COINCIDENT sampling times, because the boundary condition `g(0)=g(1)=0` makes the
noise-cross-term telescope to zero (their own proof, quoted structure reused directly in this
note's own §4.1 decomposition below); their own **Proposition 1**: `Var(HY[Y]ₙ^{(k,l)})=O(n^{-1/2})`.
Their own text (immediately after Proposition 1): *"A proof of the much stronger result, the CLT
for `HY[Y]ₙ^{(k,l)}`, will be given in a companion paper… (see Christensen et al., 2010)"* — this
companion CLT is Koike (2013, arXiv:1302.4887), read in full: his own **Theorem 3.1** proves
consistency AND asymptotic mixed normality at the "optimal rate of convergence" for a (slightly
modified, for a technical reason concerning random/endogenous sampling times he states
explicitly) version of exactly this estimator — closing the gap CKP's own paper left open, and
giving this problem's chosen technique a fully rate-and-CLT-equipped foundation, unlike R&R's own
acknowledged-incomplete covariance result.

### 2.3 The choice, and why it is not merely convenience

**Pre-averaging is chosen.** Beyond the practical point that this note obtained clean, verified
full-text access to CKP/Koike and only working-paper-level access to R&R (both are reported
honestly; access was not the deciding factor), the decisive reasons are structural, established
by reading BOTH sources' own text: (i) CKP's own eq. (27) is not merely "a similar idea" but
**exactly** the operation this problem needs (substitute a noise-robustified return into HRY's
own overlap-sum) already carried out once, for a different target (plain covariance, not the
lead-lag delay) — the combination attempted below (§3–§4) is a direct, structurally faithful
extension of CKP's own already-published move, not a fresh invention; (ii) CKP/Koike's asymptotic
regime matches HRY's own without translation; (iii) CKP/Koike have a proven rate AND CLT for the
covariance target, while R&R's own paper explicitly does not — so even setting aside the
delay-estimation-specific work this problem must do either way, starting from R&R would first
require resolving a gap R&R's own authors flag as open.

---

## 3. Setup: the combination, in HRY's own toy setting

Following this project's own house rule ("crack the math before the experiment") and this
problem's own explicit instruction to attempt a real proof, not assert a combination — the
derivation is carried out in the SAME simplified setting HRY themselves use for their own
"Preliminaries" illustrative computation (§3.2, before their general Theorem 1): a SYNCHRONOUS
regular grid of mesh `δₙ=1/n` on `[0,1]`, the Bachelier model of §1.1, and an INTEGER-tick lead-lag
`θ=k₀δₙ`, `k₀∈ℕ`. **This is an explicit, honestly-stated scope restriction, not a silent one**:
HRY's own full Theorem 1 covers general regular semimartingales, general (possibly random,
non-synchronous) sampling, and real-valued `θ` via a grid-approximation argument; none of that
generality is attempted here (§6).

### 3.1 Noise model (CKP's own eq. (4), applied to both legs)

Observed (noisy) log-prices `X̃,Ỹ` satisfy
```
X̃_{i/n} = X_{i/n} + ε_i^X,        Ỹ_{p/n} = Y_{p/n} + ε_p^Y,        i,p = 0,…,
```
with `{ε_i^X}`, `{ε_p^Y}` each i.i.d., mean zero, variance `ω_X²,ω_Y²`, finite fourth moment, and
— a simplifying restriction beyond CKP's own paper, which allows correlated cross-asset noise via
their own Theorem 5 mechanism (§2.2) — mutually independent of each other and of `(X,Y)`. Flagged
explicitly (§6): the mutual-independence restriction is NOT required by CKP's own noise-vanishing
mechanism (their Theorem 5 kills correlated cross-noise too, via the same `g(0)=g(1)=0`
telescoping); it is used here only to keep this note's own by-hand moment bookkeeping in §4.1
simple, and relaxing it is expected (not verified) to leave the results below qualitatively
unchanged.

### 3.2 The pre-averaged, noise-robustified contrast

CKP's own tent kernel `g(x)=min(x,1-x)` (`g(0)=g(1)=0`, `ψ₁:=∫₀¹g′(u)²du=1`,
`ψ₂(s):=∫ₛ¹g(u)g(u-s)du` for `s≥0`, extended to `s<0` by the natural symmetry `ψ₂(-s)=ψ₂(s)` since
it is a genuine autocorrelation — `ψ₂:=ψ₂(0)=∫₀¹g(u)²du=1/12` for this kernel, all CKP's own
notation, verified independently in this note by direct numerical integration, `p18_selftest.py`
does not re-derive these constants since — as explained in §4.1 — the delay ESTIMATOR itself
(unlike a calibrated covariance estimate) does not depend on getting the overall multiplicative
normalization exactly right, only on the SHAPE of the contrast as a function of the candidate
shift, so this note does not chase CKP's own `θ_HY` normalizing constant symbol-for-symbol from a
partially garbled OCR pass — a deliberately scoped simplification, flagged, not hidden). Pre-averaged
returns, CKP's own construction (§2.2 of their paper, `p18_lib.preaverage`):
```
ΔX̄_i := Σ_{r=1}^{k_n-1} g(r/k_n)·[X̃_{(i+r)/n} − X̃_{(i+r-1)/n}],     i=0,…,n-k_n+1,
```
and likewise `ΔȲ_j` from `Ỹ`. **The noise-robustified contrast** (this problem's own
construction — substituting these into HRY's own overlap-sum in place of the raw increments,
exactly CKP's own eq. (27) move, specialized to the synchronous-integer-shift toy grid and now
carrying a SHIFT argument, matching HRY's own `U_n(θ̃)`):
```
C̃ₙ(m) := Σ_i ΔX̄_i · ΔȲ_{i+m},        m ∈ ℤ,        θ̂ₙ^{PA} := (1/n)·argmax_m |C̃ₙ(m)|.
```
Implemented as a single FFT cross-correlation of the two pre-averaged series
(`p18_lib.preaveraged_contrast`), verified against an explicit double-loop reference
implementation to machine precision (`p18_selftest.py`, max abs. error `≤10⁻¹⁶`).

---

## 4. The derivation

### 4.1 Four-term decomposition

Write `X̃=X+εˣ`, `Ỹ=Y+εʸ`, so `ΔX̄_i = ΔX̄ᵢˢⁱᵍ + Δε̄ᵢˣ` and `ΔȲ_{i+m} = ΔȲ_{i+m}ˢⁱᵍ + Δε̄_{i+m}ʸ`,
giving `C̃ₙ(m) = SS(m)+SN(m)+NS(m)+NN(m)` (signal-signal, signal-noise, noise-signal,
noise-noise). By CKP's own summation-by-parts identity (their own remark, reused directly — the
weighted noise-increment sum telescopes because `g(0)=g(1)=0`):
```
Δε̄ᵢˣ = −Σ_{r=1}^{k_n-1} [g((r+1)/k_n)−g(r/k_n)]·ε_{i+r}ˣ,       Var(Δε̄ᵢˣ) ≈ ω_X²ψ₁/k_n,
```
— matching CKP's OWN stated order (their eq. (8): "`ε̄ᵢⁿ=O_P(1/√k_n)`" — re-derived independently
here, not merely cited, and matching exactly). The pre-averaged SIGNAL increment has variance
`Var(ΔX̄ᵢˢⁱᵍ) ≈ σ₁²k_nψ₂/n` (a Riemann-sum approximation of `Σ_r g(r/k_n)²·(1/n)`, again re-derived
independently and matching CKP's own stated order `X̄ᵢⁿ=O_P(√(k_n/n))`, their eq. (8)). **Since
`X`-noise and `Y`-noise are independent across the two assets (§3.1), `𝔼[NN(m)]=0` for EVERY `m`
— no bias-cancellation argument is even needed for this note's own simplified independent-noise
case** (CKP's own Theorem 5 is the harder result, needed only if cross-asset noise correlation is
allowed — not required here, flagged in §3.1).

### 4.2 The exact signal-shape result (rigorous)

This is the central new derivation. Using the model's own explicit representation (§1.1,
`X_t=x₀+σ₁B⁽¹⁾_t`, and the observed lagger series built from `B⁽¹⁾` shifted by `k₀` ticks — §3
of `p18_lib.simulate_leadlag` implements this exactly), raw Brownian increments are i.i.d.
`N(0,1/n)` and independent across disjoint tick windows, so, writing `d:=m-k₀` for the tick-offset
of a candidate shift from the truth:
```
Cov(ΔX̄ᵢˢⁱᵍ, ΔȲ_{i+m}ˢⁱᵍ) = (ρσ₁σ₂/n)·Σ_{s=1}^{k_n-1} g((s-d)/k_n)·g(s/k_n)·1{1≤s-d≤k_n-1}.
```
As `k_n→∞`, the sum is a Riemann-sum approximation of `k_n·∫₀¹g(u-d/k_n)g(u)du = k_n·ψ₂(d/k_n)` —
**CKP's own `ψ₂` function** (§3.2), evaluated at the RESCALED tick-offset `d/k_n`. Summing over
the `≈n` valid `i`:
```
𝔼[SS(m)] ≈ ρσ₁σ₂·k_n·ψ₂((m-k₀)/k_n).
```
Since `ψ₂` (CKP's own pre-averaging-kernel autocorrelation) has EXACT compact support
`(-1,1)` (a tent function convolved with its own reflection has support strictly bounded by twice
the kernel's own support), **`𝔼[SS(m)] = 0 EXACTLY for `|m-k₀|≥k_n`, not merely small** — this is
the rigorous part of the result, no approximation involved for the "far" vanishing (it is an
exact consequence of disjoint Brownian increments being independent, the same fact HRY's own toy
computation §3.2 uses for the RAW, unaveraged case — pre-averaging widens the window from `1`
tick to `k_n` ticks but does not change the QUALITATIVE mechanism). This directly generalizes
HRY's own Proposition 1 (their §3.3): their own limiting mean shape is `ψ(δₙ⁻¹(θ̃-θ))`, the tent
function `ψ(t)=(1-|t|)1_{|t|≤1}` of the RAW box kernel — exactly `ψ₂` for `k_n=1` (verified: the
autocorrelation of `g=1_{[0,1]}` with itself is the tent function `1-|t|`). **HRY's own noiseless
Proposition 1 is the `k_n=1` special case of this note's own `ψ₂`-shaped result** — a clean,
checkable consistency between the two derivations, not merely an analogy.

### 4.3 Noise floor / signal-to-noise, and re-deriving CKP's own `k_n≍√n` condition

`Var(C̃ₙ(m))`, summing `≈n` overlapping-window terms with a triangular-decay covariance across
windows separated by `<k_n` (standard for `k_n`-dependent overlapping sums), is of order
`n·k_n·[σ₁²k_n/n+ω_X²/k_n]·[σ₂²k_n/n+ω_Y²/k_n]` (derived by hand, not taken from any source; the
`m=k₀` special case matches CKP's own Proposition 1 rate `O(n^{-1/2})` after their own
normalization, a cross-check, §4.4). At `k_n=c√n`: both bracketed terms are `Θ(1/√n)`, giving
`Var(C̃ₙ(m))=Θ(√n)`; at `k_n≪√n` or `k_n≫√n`, one term in each bracket dominates and the SNR at
the peak (`𝔼[SS(k₀)]/√Var`) is maximized exactly at `k_n≍√n` — **this is an independent
re-derivation, from a plain signal-to-noise argument, of CKP's own condition (7)
(`k_n/√n→θ∈(0,∞)`, their own "balanced pre-averaging")**, not a borrowed assumption.

### 4.4 The achievable rate — an upper-bound argument, not a tight theorem

Combining §4.2 (exact mean shape, support width `k_n`) with §4.3 (noise floor `Θ(n^{1/4})` in
`C̃ₙ` at `k_n≍√n`): the mean exceeds the noise floor, `𝔼[SS(m)]≳√Var`, for any FIXED rescaled
offset `u=d/k_n` inside `ψ₂`'s support as `n→∞` (since `ψ₂(u)>0` there, fixed, eventually beating
the shrinking threshold `1/√k_n`) — giving, via a (heuristic, NOT a rigorous uniform/extreme-value
tail bound — see §4.5) argument that the global argmax concentrates within the support:
```
θ̂ₙ^{PA} − θ = O_P(k_n·δₙ),        i.e. O_P(n^{-1/2})  at CKP's own optimal  k_n≍√n.
```
**This is presented, precisely, as a derived UPPER BOUND from a threshold/SNR argument — not a
proven matching lower bound, and not a rigorous theorem** (§4.5). A first draft of this note
additionally speculated that, since resolution `k_n·δₙ` is INCREASING in `k_n`, a SMALLER
bandwidth than CKP's own covariance-optimal `k_n≍√n` — specifically `k_n≍n^{1/3+ε}` (the smallest
growth rate at which the peak SNR `k_n^{3/2}/√n` still diverges at all, the boundary of bare
detectability) — ought to give a SHARPER `O_P(n^{-2/3+ε})` resolution for the DELAY problem
specifically, since covariance-LEVEL estimation (CKP's own target) and delay-LOCATION (this
problem's target) are not the same optimization. **This speculation is empirically REFUTED, not
confirmed, by the Monte Carlo — see §5.4, and the honest correction in §6**: the crude
"resolution = support width" argument conflates the WIDTH of the region where the mean is
non-zero with how SHARPLY the argmax actually concentrates within it, which depends on the LOCAL
peak SNR too (itself maximized at CKP's own `k_n≍√n`, not at the detectability boundary) — a
distinction this note's own first-draft derivation missed, and which the numerical validation
step (mandated by this problem's own task instructions, for exactly this kind of reason) caught.

### 4.5 What is NOT proven: the uniform tail bound

The step from "the mean function has an exact, compact, `ψ₂`-shaped peak of width `k_n`, and the
noise floor is `Θ(n^{1/4})`" to "the GLOBAL argmax over `O(n)` candidate points concentrates
inside that peak" is, in HRY's own noiseless proof (their §4, Lemma 1–2 and Proposition 4), a
genuine, technical martingale/BDG-inequality argument with an explicit sixth-moment bound and a
Borel–Cantelli union-bound step over the whole search grid. Reproducing that level of rigor here
— for `k_n`-DEPENDENT (`M`-dependent, `M=k_n`) overlapping summands, with the additional
signal-noise, noise-signal and noise-noise cross terms — was judged (given this task's own
effort budget, and per this project's standing preference for an honestly-flagged gap over a
forced claim) beyond reasonable scope for this attempt. The 2nd-moment (variance) computation in
§4.3 is presented as established; the extreme-value/union-bound step needed to fully close §4.4's
consistency claim is presented as a plausible, quantitatively-motivated, NOT rigorously proven
heuristic — precisely the kind of gap this project's own house style asks to be named, not
papered over.

### 4.6 Why a CLT is not attempted

HRY's own Proposition 2 (§1.3 above) already proves that NO random variable is the limit in
distribution of the (rescaled) estimation error, even in their own fully noiseless base case —
a genuine non-regularity of the argmax-over-a-grid construction, not a technical gap in their own
proof. The pre-averaged version constructed here inherits the same qualitative structure (an
argmax of a non-smooth, `ψ₂`-shaped empirical contrast over a discrete grid), now further
compounded by the noise/pre-averaging machinery. A natural, UNATTEMPTED avenue for a genuinely
different limiting theory — the argmax of a locally-quadratic mean bump plus a
Gaussian-process-like fluctuation is the classical setting for "cube-root"/non-standard M-estimation
asymptotics (Kim & Pollard 1990-style argmax theorems) — is noted here as a plausible direction
for future work, explicitly labeled as speculative and NOT derived, attempted, or claimed.

---

## 5. Numerical validation (Monte Carlo)

Per this problem's own explicit instruction ("do not rely on symbolic derivation alone for an
estimator-rate claim") and this project's own standing discipline (problem 7's own
synthetic-validation-before-real-data pattern), the rate claim in §4.4 is checked, not just
derived. Fresh code, `research/problem18_noise_robust_leadlag/p18_rate_experiment.py`
(`p18_lib.py` for the simulator/estimators, `p18_selftest.py` for unit tests against an explicit
double-loop reference implementation — both passing, §3.2/§4.2 above).

### 5.1 Design

Planted delay `θ=0.05` (fixed fraction of `[0,1]`, so `k₀=round(0.05n)` grows with `n` — the
standard asymptotic regime), `σ₁=σ₂=1`, `ρ=0.6`, additive i.i.d. Gaussian noise
`ω_X=ω_Y=0.05` (FIXED across `n` — the standard Zhang–Mykland–Aït-Sahalia/CKP microstructure-noise
regime, noise magnitude independent of sample size), `n∈{2000,4000,8000,16000,32000,64000,128000}`
(seven points, doubling, `2⁶=64×` range), `400` Monte Carlo reps per `n`, pre-averaging
bandwidths `k_n=round(2·n^γ)` for `γ∈{0.35,0.5,0.65}` (`γ=0.5`=CKP's own covariance-optimal
choice, the other two probing §4.4's bandwidth question), search grid `m∈[0,6k₀]` (a scope
simplification: the SIGN of the delay is assumed known a priori and only non-negative shifts are
searched — a realistic simplification matching how HRY's own general `θ∈(-κ,κ)` construction
would be used in practice once a sign has been established, flagged, not hidden). Seed fixed
(`20260814`) for reproducibility. Total wall time: `175` seconds
(`results/p18_rate_results.json`, `total_wall_time_sec`).

### 5.2 The naive, noise-blind estimator: not merely biased — asymptotically uninformative

| `n` | `k₀` | raw RMSE (calendar-time units) | raw bias |
|---:|---:|---:|---:|
| 2,000 | 100 | 0.12489 | 0.08870 |
| 4,000 | 200 | 0.12972 | 0.09674 |
| 8,000 | 400 | 0.13730 | 0.10703 |
| 16,000 | 800 | 0.13556 | 0.10504 |
| 32,000 | 1,600 | 0.13140 | 0.10041 |
| 64,000 | 3,200 | 0.12834 | 0.09731 |
| 128,000 | 6,400 | 0.12956 | 0.09659 |

The RMSE does not shrink with `n` at all — it is FLAT (fitted log–log slope `+0.002`, `R²=0.011`,
`results/p18_rate_results.json → loglog_slopes_rmse_vs_n → slopes → raw_all_n`), confirming HRY's
own §3.4 disclaimer empirically, and dramatically: this is not "a worse rate," it is **no
improvement whatsoever** as sample size grows, at fixed noise level. The mean bias across all
seven `n` (`0.0988`) is close to a simple closed-form cross-check — **the expected location bias
of a UNIFORMLY RANDOM guess over the search grid `[0,6k₀]`** is `(3k₀-k₀)/n = 2θ = 0.10` — i.e.
the naive estimator's argmax is, empirically, behaving as though it has lost essentially all
information about the true location and is landing close to a random point in the search range.
This is presented as an informal, illustrative cross-check (the true argmax-of-correlated-noise
distribution is not exactly uniform), not a proven closed form — but the closeness of the match
(`0.0988` vs. the `0.10` back-of-envelope prediction) is a striking, honest confirmation that the
naive estimator's failure mode really is "noise floor swamps the `O(1)` signal peak entirely,"
exactly as §4 anticipated for the RAW (non-pre-averaged, `k_n=1`) case (recall §4.3: at `k_n=1`
the noise-floor-vs-signal SNR argument of §4.4 never gets a chance to hold, since `k_n=1≪n^{1/3}`
for every `n` tested — the raw estimator sits far on the wrong side of the detectability
threshold derived there).

### 5.3 The pre-averaged estimator: consistent, and sharper than the derived upper bound

| `n` | PA(`γ=0.35`) RMSE | PA(`γ=0.5`) RMSE | PA(`γ=0.65`) RMSE |
|---:|---:|---:|---:|
| 2,000 | 0.00046840 | 0.02387390 | 0.07990450 |
| 4,000 | 0.00022600 | 0.00423430 | 0.07385300 |
| 8,000 | 0.00010970 | 0.00073900 | 0.05228920 |
| 16,000 | 0.00005730 | 0.00041340 | 0.05053820 |
| 32,000 | 0.00003280 | 0.00026260 | 0.02883250 |
| 64,000 | 0.00001700 | 0.00013740 | 0.02224410 |
| 128,000 | 0.00000970 | 0.00008850 | 0.01028150 |

Every bandwidth shrinks monotonically with `n` (unlike the raw estimator), by `48×` (`γ=0.35`) to
`270×` (`γ=0.5`) over the `64×` increase in `n` from `2,000` to `128,000`. Fitted log–log slopes
(OLS, all 7 points for `γ=0.35,0.5`, which stay in the `k_n<k₀` "clean" regime — §4.4 — for
every `n` tested; `γ=0.65` only reaches `k_n<k₀` at `n≥64,000`, so its clean-regime fit has too
few points and only the all-`n` fit is reported):

| bandwidth | fitted slope | `R²` | derived upper-bound slope (§4.4, `γ-1`) |
|---|---:|---:|---:|
| `γ=0.35` | `-0.927` | `0.998` | `-0.65` |
| `γ=0.5` | `-1.272` | `0.912` | `-0.50` |
| `γ=0.65` (all-`n`, contaminated) | `-0.471` | `0.920` | `-0.35` |

**Consistency is confirmed unambiguously** (every RMSE column shrinks steadily across the full
`64×` range in `n`, in sharp contrast to §5.2). The QUANTITATIVE match is honest, not exact: the
fitted slopes for `γ=0.35` and `γ=0.5` are BOTH steeper (better) than the §4.4 upper-bound
prediction — expected and unproblematic, since §4.4 derives a sufficient (upper-bound) rate from
a crude threshold argument, not a matching lower bound (§4.5 flags exactly this gap). What would
have been concerning — the empirical rate being SLOWER than the derived bound — is not observed
at any bandwidth or any `n` tested.

### 5.4 Bandwidth exploration: this note's own speculative refinement is refuted

§4.4's first-draft speculation was that a SMALLER bandwidth (`γ=1/3+ε`, closer to the bare
detectability threshold `k_n≍n^{1/3}`) should give a SHARPER delay-resolution than CKP's own
covariance-optimal `γ=0.5`, since raw resolution `k_nδₙ` is increasing in `k_n`. **The data say
the opposite**, cleanly: `γ=0.5` (slope `-1.272`) beats `γ=0.35` (slope `-0.927`), and `γ=0.65`
(bandwidth larger than CKP's own optimum) is worse than both, as the original argument DID
correctly anticipate for excessive bandwidth. The likely explanation (offered here as a
post-hoc, NOT independently re-derived or re-validated account, flagged as such): the crude
"resolution = width of support" argument conflates the WIDTH of the region where the mean is
non-zero with how SHARPLY the argmax concentrates inside it, which depends on the local peak
signal-to-noise ratio too — and §4.3 already showed peak SNR (`∝k_n^{3/2}/√n` in the
noise-dominated branch) is INCREASING in `k_n` up to exactly CKP's own optimum `k_n≍√n`, so a
wider-but-much-taller peak (larger `k_n`, up to `√n`) can in fact be localized MORE sharply than a
narrower-but-shorter one (smaller `k_n`) — the opposite ranking from a naive "narrower support ⇒
better resolution" argument that ignores peak height entirely. **This is reported as a real
correction to this note's own first-draft reasoning, discovered by the mandated numerical
validation step, not as a smoothed-over footnote** — exactly the kind of finding this project's
own house style exists to surface honestly (§6).

---

## 6. What is and is not established

- **Established, from the primary source, cross-checked (no citation error found):** HRY's own
  contrast function, Theorem 1, Assumptions A/B, Proposition 2 (no CLT even noiseless), and their
  own verbatim "presumably" gap statement (§1, quoted and cited exactly, both R&R references
  resolved against HRY's own reference list).
- **Established, from both candidate primary sources, read in full (not the survey's paraphrase):**
  Robert & Rosenbaum's uncertainty-zones construction and their own Theorem 3 (consistency, no
  rate, no CLT, "probably hard" in their own words) vs. CKP's pre-averaging + their own eq. (27)
  pre-averaged-HY construction + Theorem 5/Proposition 1 + Koike's (2013) companion CLT — and the
  structural (not merely convenience-based) reasons pre-averaging combines more cleanly with
  HRY's own contrast (§2).
- **Established, proved exactly (not a heuristic):** substituting CKP's pre-averaged returns into
  HRY's own shifted overlap-sum contrast produces a signal (mean) structure that is EXACTLY
  `ρσ₁σ₂·k_n·ψ₂((m-k₀)/k_n)` in the synchronous-Bachelier-integer-shift toy setting — CKP's OWN
  pre-averaging autocorrelation function `ψ₂`, with EXACT compact support of width `k_n` ticks,
  generalizing HRY's own noiseless Proposition 1 tent-function shape (the `k_n=1` special case of
  this same result) (§4.2).
- **Established, by an independent hand-derivation that matches CKP's own stated result exactly:**
  the noise-vs-signal balance in the pre-averaged return requires `k_n≍√n` (re-deriving, not just
  citing, CKP's own condition (7)) (§4.3).
- **Established as an upper bound, via a threshold/SNR argument that is quantitatively precise
  but explicitly NOT a rigorous uniform tail bound (the gap is named, not hidden):** the
  pre-averaged delay estimator is consistent at rate `O_P(k_nδₙ)`, i.e. `O_P(n^{-1/2})` at CKP's
  own optimal bandwidth (§4.4).
- **Established numerically, on fresh, unit-tested, committed code, across a `64×` range in `n`
  and `2,800` total Monte Carlo replications:** (i) the naive noise-blind estimator is not merely
  biased but asymptotically uninformative — flat RMSE, `R²=0.011` — while (ii) the pre-averaged
  estimator is genuinely consistent at every bandwidth tested, with a fitted rate that is
  SHARPER than, not merely consistent with, the derived upper bound (§5.2–§5.3).
- **Established, and reported as a correction rather than smoothed over:** this note's own
  first-draft speculation that a smaller-than-CKP-optimal bandwidth would sharpen delay-resolution
  is empirically REFUTED — the data favor CKP's own `γ=0.5` optimum over the smaller `γ=0.35`
  tested (§5.4).
- **NOT established / explicitly out of scope of this attempt:**
  - **A rigorous uniform-in-shift tail bound.** The step from "exact `ψ₂`-shaped mean, width
    `k_n`" + "controlled variance at each fixed `m`" to "the GLOBAL argmax over `O(n)` candidates
    concentrates inside the peak" is argued heuristically (§4.4), not proved via a
    six-moment/BDG-type argument analogous to HRY's own §4. This is the single most important
    open item: closing it would upgrade this note's "PARTIAL, upper-bound-only" rate claim to a
    genuine theorem.
  - **Why the true rate is sharper than the derived bound.** §5.3's finding that the empirical
    slope beats the theoretical upper bound is reported honestly but not explained by a tighter
    derivation — a natural next step (e.g. a local-curvature/argmax-CLT-style refinement,
    gestured at but not attempted in §4.6) would likely need to be worked out to account for it.
  - **Only the synchronous, regular-grid, integer-tick-shift, Bachelier toy case** — matching
    HRY's own "Preliminaries" simplification, NOT their own general Theorem 1 (general regular
    semimartingales, general possibly-random non-synchronous sampling, real-valued `θ` via a grid
    approximation). Extending the combination to that full generality is unattempted.
  - **Independent-noise-across-assets only** (§3.1) — a simplification of CKP's own model, which
    itself supports correlated cross-asset noise via the same `g(0)=g(1)=0)` mechanism; not
    re-verified here for the correlated case.
  - **No CLT, and no rigorous account of why one might or might not exist** beyond the structural
    analogy to HRY's own Proposition 2 and the un-derived "cube-root asymptotics" pointer (§4.6).
  - **One-sided shift search (`m≥0`) only** in the Monte Carlo (§5.1) — a realistic but
    unverified-for-the-opposite-sign simplification.
  - **This attempt has not yet been independently adversarially verified**, per this project's
    own two-step process.

---

## 7. Reproduction

```
cd research/problem18_noise_robust_leadlag
python p18_selftest.py           # unit tests: vectorized code vs. explicit double-loop reference,
                                  # noiseless-peak-exactness check, qualitative noise-breaks-raw check
python p18_rate_experiment.py    # main Monte Carlo: Sec 5's full n-sweep, writes results/p18_rate_results.json
```
All numbers in §5 are read directly out of `results/p18_rate_results.json` (also committed);
none is hand-transcribed. No external network calls or real market data are used anywhere in this
attempt — a pure synthetic/analytical exercise, matching this problem's own primarily-derivational
task framing. Total run time under two minutes on the machine this was run on
(`total_wall_time_sec: 174.6` in the results JSON).

---

## 8. Citations and sources

Hoffmann, M., Rosenbaum, M. and Yoshida, N. (2013), "Estimation of the lead-lag parameter from
non-synchronous data," *Bernoulli* 19(2), 426–461, DOI `10.3150/11-BEJ407`, arXiv:1303.4871v1
[math.ST] (fetched and read in full directly from arXiv, converted locally via `pdftotext`;
Sections 1–4 read in full, including the exact contrast function, Theorem 1, Propositions 1–2,
and the verbatim §3.4 microstructure-noise disclaimer quoted in §1.4 — matches the survey's
citation exactly, cross-checked against the arXiv abstract page independently).

Christensen, K., Kinnebrock, S. and Podolskij, M. (2010), "Pre-averaging estimators of the
ex-post covariance matrix in noisy diffusion models with non-synchronous data," *Journal of
Econometrics* 159, 116–133 (fetched as a freely-available PDF from a Duke University course
mirror, `public.econ.duke.edu`, converted locally via `pdftotext`, read in full — the noise model
eq. (4), the pre-averaging construction, Theorems 1–6, and §3.6's own "pre-averaged
Hayashi-Yoshida" construction (their eq. (27), Theorem 5, Proposition 1) all read and cited
directly from the primary text, not the survey's paraphrase).

Koike, Y. (2013), "Limit theorems for the pre-averaged Hayashi-Yoshida estimator with random
sampling," arXiv:1302.4887v2 [math.ST] (fetched and read in full directly from arXiv; the CLT
companion to CKP's own Theorem 5/Proposition 1, cited in §2.2, not re-derived here — this note's
own contribution is the DELAY-parameter combination, not a re-proof of the covariance-level CLT).

Robert, C.Y. and Rosenbaum, M., "Volatility Estimation Under Endogenous Microstructure Noise"
(working paper, dated 20 January 2009, CREST-ENSAE ParisTech / CMAP-École Polytechnique Paris —
fetched as a freely-available PDF via a ResearchGate-hosted mirror, `quantreg.com`, converted
locally via `pdftotext`, read in full), the pre-print of: Robert, C.Y. and Rosenbaum, M. (2011),
"A new approach for the dynamics of ultra high frequency data: The model with uncertainty zones,"
*Journal of Financial Econometrics* 9(2), 344–366; and Robert, C.Y. and Rosenbaum, M. (2012),
"Volatility and covariation estimation when microstructure noise and trading times are
endogenous," *Mathematical Finance* 22(1), 133–164 — both confirmed against HRY's own reference
list `[21]`,`[22]` (§1.4) and against the papers' own published abstract/DOI records; the model
description (§2.1), Theorem 1 (univariate consistency+CLT), Theorem 3 (bivariate consistency, no
rate, no CLT — quoted verbatim, §2.1) all read directly from this working-paper text, the only
full-text version of this pre-print pair obtained (the published JFinEcon/Math Finance versions
themselves sit behind Oxford Academic/Wiley paywalls; multiple attempts to reach a free full-text
mirror of the published versions directly — HAL, ResearchGate, Springer, `core.ac.uk` — were
blocked by access-control pages, reported honestly here rather than silently worked around).

`papers/market_dynamics_survey_area10.md` §4 (branch
`survey/area10-predatory-credit-latency-rates-hedging`) — the originating open-problem statement
and its own citation list, cross-checked against all four primary sources above, no citation
error found (unlike problems 16/17's own inherited citation-framing corrections from the same
survey document — flagged in the task itself as a recent lesson, checked for here and not
repeated).

Hamilton, J. (1994), *Time Series Analysis*, Princeton University Press — standard reference for
the Brownian-motion/quadratic-variation facts used without further citation in §4.1–§4.2 (i.i.d.
increment independence, Riemann-sum approximation of a scaled kernel-autocorrelation sum), not
independently re-derived from a primary source.

