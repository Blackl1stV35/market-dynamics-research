# Problem 23 — Nonlinear simultaneous price/order-flow identification: does
# covariance-based heteroskedasticity identification see the SHAPE of price
# impact, or only its local slope? A local impossibility theorem (curvature is
# invisible under symmetric shocks, at any finite number of regimes) plus its
# matching positive/recovery half, proved and numerically verified twice.

*Branch `attempts/problem23-nonlinear-price-orderflow-identification` (from
`survey/area11-financial-ml-theory`). Written 2026-09-24, attacking that
survey's ranked candidate 7 (Causal-ML §1): "Identification theory for the
nonlinear, simultaneous price↔order-flow system consistent with the
square-root impact law." The survey scoped this as `needs_scoping` — "general
nonlinear-simultaneous-system identification is a deep, open-ended econometric
theory question with no small first case obviously carved out yet." This note
carves out that first case.*

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is there a real, currently-open gap here, or has a recent paper already closed it? | **Real gap, not closed.** Four anchor papers (citations independently confirmed against arXiv's own API, §1) sit on opposite sides of an unaddressed hole: Rigobon (2003) and its direct 2026 application to price/order-flow (Takahashi) identify a *linear* simultaneous system via heteroskedasticity across regimes; a 2026 deep-learning price/trade paper (Naviglio & Lillo) models price impact as genuinely *nonlinear* but explicitly *assumes away* simultaneity (a triangular timing assumption, admitted by the authors to be an assumption, not identified); a 2024 general paper (Kolesár & Plagborg-Møller) *warns*, for general dynamic causal effects, that "identification approaches that exploit heteroskedasticity or non-Gaussianity of latent shocks are highly sensitive to departures from linearity" but does not specialize this to the bivariate contemporaneous price/order-flow system or say exactly *what* is and isn't recoverable. No paper found states or proves the specific claim below. |
| The precise claim attempted | For the nonlinear simultaneous system `r = φ(f) + shock`, `f = ψ(r) + shock` with regime-dependent shock *variances* (Rigobon/Takahashi's identifying variation), local slopes `b=φ'`, `c=ψ'` **are** identified in the small-shock limit (an exact extension of Rigobon 1993/2003) — but the local **curvature** `(φ'', ψ'')`, i.e. exactly the concavity that defines the square-root law, is **provably invisible** to any finite number of such regimes whenever the regime shocks are symmetric (e.g. Gaussian — the standard assumption in essentially all applied heteroskedasticity-based identification), and **is** identified once shocks are skewed in ≥2 regimes satisfying an explicit rank condition. |
| Proved? | **Yes**, both halves: Lemma 1 (well-posedness), Theorem A (local slope identification), Theorem B (symmetric-shock curvature blindness — the impossibility result), Corollary C (skewed-shock curvature identification + explicit rank condition). Full derivations in §3. |
| Verified adversarially, independently, twice? | **Yes**, three rounds total (two required + one bonus), each designed to try to break the claim, not confirm it: (1) an independent from-scratch symbolic (sympy) re-derivation of every closed-form coefficient, not a numeric plug-in of the hand algebra — exact match, difference simplifies to literally `0` (§4.1); (2) Monte Carlo simulation of the **exact** (non-perturbative) nonlinear fixed point, solved by Newton's method, across a grid of shock scales `h` — confirms the leading (Rigobon) term to 0.65% and, most importantly, confirms the qualitative impossibility claim dramatically: the gap between a strongly-curved and an exactly-linear system under symmetric shocks scales as `h^4` (nearly constant ratio `-10.9` to `-12.1` across almost a decade of `h`), not `h^3`, exactly as the theorem requires (§4.2); (3) a bonus positive-recovery demonstration that solves the 2-regime linear system to recover curvature under skewed shocks — recovers the right **sign and order of magnitude** but only ~35% quantitative precision at the compute budget used, with an honestly-diagnosed and reported cause (§4.3 — this is presented as a partial, not a clean, result). |
| Was anything caught and fixed during self-review? | **Yes, twice, both in the numerical (not the analytical) work — recorded here, not silently edited away.** First: naive Picard fixed-point iteration on the exact nonlinear system overflowed/diverged for large-`h`, heavy-tailed draws (a quadratic map is not a global contraction) — replaced with Newton's method from the Rigobon-order initial guess (§4.2, `p23_common.py`). Second: the first attempt at extracting the `h^2`/`h^3` coefficients by directly least-squares-fitting the raw covariance across `h^2..h^5` gave an 88% error on the curvature term — traced to ill-conditioning from the raw covariance's large dynamic range over the grid, fixed by normalising to `Cov(h)/h^2` before fitting (a Richardson-extrapolation-style transform) (§4.2). The analytical claims (Theorem A/B/Corollary C) were never wrong; both corrections are to the *numerical extraction machinery* used to verify them. |
| Real order-flow data available in this environment? | **No.** Checked `D:\xauusd_system\data` and `D:\market-dynamics-research\data`: only OHLC/close-price bars (XAUUSD MT5, FX pairs), crypto 1-minute bars, funding rates, and bid/ask minute bars — no signed trade/volume, no LOB depth, no tick-level order-flow anywhere in this environment. Per this project's standing instruction, this is reported honestly rather than faked with a proxy: **no applied/real-data test was attempted**, only the synthetic verification in §4. |

Code: `research/problem23_nonlinear_price_orderflow_identification/` (`p23_common.py`,
`p23_exp1_symbolic_check.py`, `p23_exp2_montecarlo_verification.py`,
`p23_exp3_curvature_recovery_two_regimes.py`). Every number quoted below is emitted
into `research/problem23_nonlinear_price_orderflow_identification/results/*.json`
by those scripts; none is hand-transcribed.

---

## 1. The survey: four anchor papers, citations independently confirmed

Per this project's citation-integrity rule, every arXiv author list below was checked
directly against `export.arxiv.org/api/query` (not the abstract page, not memory),
on 2026-09-24:

1. **Rigobon, R. (2003), "Identification Through Heteroskedasticity," *Review of
   Economics and Statistics* 85(4):777-792.** The classical result: in a bivariate
   linear simultaneous system with regime-dependent shock variances (≥2 regimes with
   a non-proportional variance ratio), the structural coefficient matrix is exactly
   identified from the regime covariance matrices alone — no instrument needed. Not
   on arXiv (predates/outside arXiv's economics coverage norms at the time); cross-checked
   instead against two independent bibliographic listings (RePEc/EconPapers:
   `tpr:restat:v:85:y:2003:i:4:p:777-792`; a second independent citation-count listing),
   both agreeing on sole authorship and the exact journal/volume/pages. This is the
   engine both papers below build on.

2. **Takahashi, M., "Returns and Order Flow Imbalances: Intraday Dynamics and
   Macroeconomic News Effects," arXiv:2508.06788.** Author confirmed via arXiv API
   (`Makoto Takahashi`, Hosei University). Applies exactly Rigobon's linear
   heteroskedasticity-identification machinery ("SVAR-ITH") to S&P 500 E-mini
   futures returns vs. order-flow imbalance at 1-second frequency, using
   macro-news-vs-quiet intervals as the ≥2 heteroskedasticity regimes. The paper
   never models or discusses nonlinearity of the impact relationship; its own
   stated future work is "multivariate settings that distinguish order types" and
   "cross-market interactions" — not nonlinearity.

3. **Naviglio, M. & Lillo, F., "Explainable Deep Learning for Price-Trade
   Dynamics: From Black-Box Forecasts to Effective Parametric Models,"
   arXiv:2609.06085.** Authors confirmed via arXiv API (`Manuel Naviglio`,
   `Fabrizio Lillo`). Models price impact as genuinely nonlinear/concave
   ("price impact is nonlinear and often concave in traded volume") using neural
   networks, and explicitly frames the goal as "structural discovery, not causal
   inference." Crucially, the return equation is specified to **exclude** the
   contemporaneous signed volume as a direct regressor, and order flow is
   modelled as driven only by *lagged* returns/volumes — i.e. a **triangular
   (recursive)** structure is *assumed*: "in trade time, the innovation in order
   flow is contemporaneously prior to the quote revision." The authors' own
   language treats this as an assumption, not an identified fact, and they
   acknowledge their results are "model-based explanations rather than causal
   effects." **This is exactly where the genuine simultaneity — order flow
   itself responding contemporaneously to the price/return realization, the
   half of the Kyle/Glosten-Milgrom structural picture this project's own
   candidate-7 brief asks about — is defined away rather than identified.**

4. **Kolesár, M. & Plagborg-Møller, M., "Dynamic Causal Effects in a Nonlinear
   World: the Good, the Bad, and the Ugly," arXiv:2411.10415.** Authors confirmed
   via arXiv API (`Michal Kolesár`, `Mikkel Plagborg-Møller`). A general (not
   microstructure-specific) result about dynamic causal effects: "identification
   approaches that exploit heteroskedasticity or non-Gaussianity of latent shocks
   are highly sensitive to departures from linearity," in contrast to VARs/local
   projections onto *observed* shocks or proxies, which "identify weighted
   averages of causal effects regardless of the extent of nonlinearities." This
   is the closest existing statement to this note's own finding — but it is
   pitched at the level of general dynamic (lag-indexed) causal effects, gives no
   explicit closed-form account of *what specifically* survives or is lost, and
   never specializes to the exact bivariate contemporaneous price/order-flow
   system Rigobon-style identification is actually used for in finance.

**Also checked and ruled out as already closing the gap**: Virolainen, S., "A
fully nonlinear structural vector autoregressive model identified via
independent innovation analysis," arXiv:2608.03486 (author confirmed via arXiv
API: `Savi Virolainen`). This paper *does* identify a genuinely nonlinear,
non-additive contemporaneous structural mapping — but via **mutual independence**
of structural shocks (a strictly stronger requirement than Rigobon/Takahashi's
mere *uncorrelatedness*) combined with an assumed **exponential-family +
logistic** parametric form for how an observed exogenous variable shifts the
shocks' conditional distributions. It is a genuine, different route to nonlinear
identification (closer to non-Gaussian SVAR / ICA-style identification than to
heteroskedasticity-of-variance identification), is pitched at general
macro SVARs (empirical application: oil-price shocks and industrial production),
and does not address what a *purely second-moment, distribution-shape-free*
method (i.e., what applied microstructure researchers actually use, because they
do not want to assume a shock family) can or cannot recover. It does not close
this note's specific question; if anything, its need for a strong parametric
shock-family assumption to buy nonlinear identification is independent
corroboration that the "for free" object (Rigobon/Takahashi's assumption-light
covariance-only route) has real limits — which is exactly what this note goes on
to prove precisely.

**Conclusion of the survey**: this is a real, unaddressed gap, sitting precisely
in the seam between anchor 2 (linear, simultaneous, heteroskedasticity-identified)
and anchor 3 (nonlinear, but not simultaneous — sidesteps identification via a
timing assumption), with anchor 4 giving a general warning but no specific
account, and anchor 5 (Virolainen) needing a materially different and stronger
identifying assumption. The survey's own scoping concern — "no small first case
obviously carved out" — is addressed by the local/small-shock perturbative
construction below.

---

## 2. Precise setup

Fix a reference operating point `(f0, r0)` with `r0 = φ(f0)`, `f0 = ψ(r0)` (a
fixed point of the noiseless system — economically, a "typical" order-flow/price
level, deliberately **not** required to be `f0=0`, since the literal square-root
law `φ(f) = c·sign(f)·sqrt(|f|)` has infinite slope at exactly `f=0` and is only
`C^∞` away from it; working at a generic `f0 ≠ 0` sidesteps this honestly instead
of silently assuming differentiability where the motivating law itself doesn't
have it — flagged again as a scope boundary in §5).

Write deviations `x = f - f0`, `y = r - r0`, so the structural system becomes,
for regime `s = 1,...,S` and shock scale `h`:

```
y = φ̃(x) + h·η_{r,s}        (price/return equation)
x = ψ̃(y) + h·η_{f,s}        (order-flow equation)
```

with `φ̃(0) = ψ̃(0) = 0`, `φ̃(x) = b·x + p·x² + O(x³)`, `ψ̃(y) = c·y + q·y² + O(y³)`,
`b = φ'(f0)`, `p = φ''(f0)/2`, `c = ψ'(r0)`, `q = ψ''(r0)/2`; `η_{r,s} ⊥ η_{f,s}`
(structural shocks independent across the two equations — the standard
simultaneous-equations assumption), each mean-zero with regime-dependent variance
`(τ²_{r,s}, τ²_{f,s})` and third moment `(μ3_{r,s}, μ3_{f,s})` (zero for symmetric
shock families, e.g. Gaussian).

**What the econometrician is assumed to use** (matching exactly what
Rigobon/Takahashi's method uses, by design, to avoid needing to specify a full
shock-distribution family): only the regime-level covariance matrices
`Σ_s = Cov(x,y | regime s)`, `s=1,...,S` — second moments, nothing else.

---

## 3. Results

### Lemma 1 (well-posedness of the reduced form)

*If `φ̃, ψ̃` are globally Lipschitz with constants `L_φ, L_ψ` satisfying
`L_φ·L_ψ < 1`, then for every `(ε_r, ε_f) ∈ ℝ²` the system has a unique solution
`(x,y)`.*

**Proof.** Substituting, `x` solves `x = ψ̃(φ̃(x)+ε_r) + ε_f =: T(x)`. `T` is a
composition of Lipschitz maps, hence Lipschitz with constant `L_φ·L_ψ < 1`, i.e.
a contraction on the complete metric space `(ℝ, |·|)`. Banach's fixed-point
theorem gives existence and uniqueness of `x` (reached by iteration from any
`x0`), and `y = φ̃(x)+ε_r` is then determined. ∎

This is the direct nonlinear generalisation of the classical linear stability
condition `|b·c| < 1` used throughout the ITH literature (recovered exactly when
`φ̃,ψ̃` are linear). *Caveat, stated honestly*: this only covers globally-Lipschitz
`φ̃,ψ̃` — the literal square-root law is Hölder-1/2, not Lipschitz, right at the
origin (infinite slope), so Lemma 1's global form does not by itself certify
well-posedness through `f=0`; away from the origin (where §2's `f0` is chosen)
the law is smooth and locally Lipschitz, which is all the local theorems below
need.

### Theorem A (local slopes are identified — extends Rigobon to the nonlinear case)

*As `h → 0`, `Σ_s(h) = h²·Σ_s^{(1)}(b,c) + O(h³)`, where `Σ_s^{(1)}(b,c)` is
**exactly** Rigobon's classical linear-ITH reduced-form covariance matrix
evaluated at `(b,c) = (φ'(f0), ψ'(r0))` and the regime's `(τ²_{r,s}, τ²_{f,s})`.
Consequently, given `S ≥ 2` regimes with a non-proportional variance ratio
(Rigobon's classical rank condition), `(b,c)` — the LOCAL slopes of the impact
and flow-response functions at the reference point — are identified from the
leading-order term of the observed regime covariances, regardless of the global
nonlinear shape of `φ, ψ` elsewhere.*

**Proof (perturbation/matched-asymptotics argument).** Expand `x = h·x1 + h²·x2 + ...`,
`y = h·y1 + h²·y2 + ...` and match powers of `h` in the two structural equations.
At order `h¹`: `y1 = b·x1 + η_r`, `x1 = c·y1 + η_f`, giving (with `γ := 1-bc`)

```
x1 = (c·η_r + η_f)/γ ,    y1 = (η_r + b·η_f)/γ
```

— the classical linear reduced form — so `Cov(x1,y1) = (c·τ²_r + b·τ²_f)/γ²`,
`Var(x1)=(c²τ²_r+τ²_f)/γ²`, `Var(y1)=(τ²_r+b²τ²_f)/γ²`, and `Σ_s(h) = h²·(\text{these})
+ O(h³)`. This is exactly Rigobon's formula, so his classical `S≥2`
rank-condition argument applies verbatim to the leading `h²` coefficient. ∎
(Independently re-derived from scratch via sympy in §4.1; no `p,q` appear at
this order — that is the content of Theorem B.)

### Theorem B (curvature is invisible under symmetric shocks — the impossibility half)

*Continuing the expansion to order `h³`: `Cov(x,y)` picks up a term
`h³·C3_s + O(h⁴)` with*

```
C3_s = [2p·c³ + q·(1+bc)]·μ3_{r,s} + [p·(1+bc) + 2b³·q]·μ3_{f,s}      (all divided by γ⁴)
```

*(and an analogous formula for `Var(x)`'s `h³` term, §4.1). This is LINEAR in
`(p,q)` and in `(μ3_{r,s}, μ3_{f,s})`. Consequently: if `μ3_{r,s} = μ3_{f,s} = 0`
for every regime `s = 1,...,S` (e.g. all regime shocks are symmetric — Gaussian
or any symmetric family, the standard assumption in essentially all applied
heteroskedasticity-identification work, including anchor papers 1-2 above),
then `C3_s ≡ 0` for EVERY `(p,q) ∈ ℝ²`, for every finite `S`. Two structural
systems sharing `(b,c)` but with arbitrarily different curvature `(p,q)` —
e.g. one exactly linear (`p=q=0`), the other strongly concave/square-root-law-consistent
(`p<0`) — are then observationally equivalent to `O(h⁴)`: their regime covariance
matrices agree not just at leading order but through the ENTIRE order at which
curvature could first have appeared. No number of additional regimes (any finite
`S`) and no amount of additional variance heterogeneity across them can break
this — the obstruction is not "not enough regimes," it is that the regime
covariance matrix, as a functional of `(p,q)`, has a derivative that is
identically the zero functional at `μ3=0`, for every regime simultaneously.*

**Proof.** Continue the matched-asymptotics expansion of Theorem A to order
`h²` in `(x,y)`: `y2 = b·x2 + p·x1²`, `x2 = c·y2 + q·y1²`, giving `x2,y2` as
explicit **quadratic** functionals of `(η_r,η_f)`. The `h³` coefficient of
`Cov(x,y)` is `E[x1·y2] + E[x2·y1]` (means vanish at this order since
`E[x1]=E[y1]=0`). Because `x1,y1` are linear and `x2,y2` are quadratic in
`(η_r,η_f)`, this expectation is a sum of THIRD moments of `η_r,η_f`; because
`η_r ⊥ η_f` and both are mean-zero, every *mixed* third moment
(`E[η_r^a η_f^b]`, `a,b≥1`) vanishes identically, leaving only the two *pure*
third moments `μ3_r = E[η_r³]`, `μ3_f = E[η_f³]` — this is the whole mechanism,
a standard "only non-Gaussian information survives at odd perturbative order"
fact (the same parity argument that makes 3-point correlation functions vanish
for Gaussian noise), applied here to a specific, previously-unstated,
economically-loaded object. Carrying out the algebra (done independently twice,
by hand and via sympy from scratch, §4.1) gives the closed form above, manifestly
linear in `(p,q)` with coefficients linear in `(μ3_r,μ3_f)`, hence identically
zero in `(p,q)` when `μ3_r=μ3_f=0`. ∎

**Economic reading.** The exact object the market-microstructure literature
cares about — concavity/the square-root shape of price impact, i.e. `φ''≠0`
— is *precisely* the parameter this theorem shows is invisible to
covariance/heteroskedasticity-based identification whenever shocks are
symmetric. Rigobon-style SVAR-ITH, exactly as applied by anchor paper 2
(Takahashi) to price/order-flow, is therefore *structurally incapable*, on its
own stated assumptions (covariance-only moment conditions; nothing in that
paper assumes or exploits shock skewness), of ever confirming or refuting
whether price impact is linear or square-root-shaped — a genuine, previously
unstated epistemic limit of a real, currently-used empirical method.

### Corollary C (curvature IS identified from skewed regimes — the matching positive half)

*If at least two regimes `s` have skewed shocks (`μ3_{r,s}, μ3_{f,s}` not both
zero) such that their coefficient vectors*

```
v_s = ( 2c³·μ3_{r,s} + (1+bc)·μ3_{f,s} ,  (1+bc)·μ3_{r,s} + 2b³·μ3_{f,s} )
```

*are linearly independent across two such regimes, then `(p,q)` is identified
(given `b,c` already pinned down by Theorem A) as the unique solution of the
resulting 2×2 linear system `C3_s = v_s · (p,q)ᵀ`, `s=1,2`.*

**Proof.** Immediate from Theorem B's closed form: `C3_s` is linear in `(p,q)`
with coefficient vector `v_s`; two such equations with linearly independent
`v_s` have a unique solution by elementary linear algebra. ∎ This is the direct
third-moment analogue of Rigobon's own classical rank condition (which requires
two regimes with non-proportional *second*-moment ratios to identify `(b,c)`) —
here, two regimes with non-proportional *skewness-weighted* combinations
identify `(p,q)`. Demonstrated numerically (with an honestly-reported precision
limitation) in §4.3.

---

## 4. Adversarial verification (three independent rounds; two required, one bonus)

### 4.1 Round 1 — independent symbolic (sympy) re-derivation

`research/.../p23_exp1_symbolic_check.py` re-derives `x1,y1,x2,y2` from scratch
using sympy's own linear solver (`linsolve`) applied to the order-matching
equations — **not** a numeric evaluation of the hand-derived closed forms — then
computes the required third-moment expectations via an explicit moment table
(`E[η^0]=1, E[η^1]=0, E[η^2]=τ², E[η^3]=μ3`, independence across `η_r,η_f`), and
finally checks `sympy.simplify(derived − claimed) == 0` **exactly** (symbolic
zero, not "numerically small"). Result (`results/p23_exp1_symbolic_check.json`):

- `Var(x1), Var(y1), Cov(x1,y1)` match Rigobon's classical formula exactly.
- The `h³` coefficient of `Cov(x,y)`: symbolic difference from the claimed
  closed form simplifies to **`0`**.
- The `h³` coefficient of `Var(x)`: symbolic difference simplifies to **`0`**.
- Setting `μ3_r = μ3_f = 0` in the from-scratch-derived (not the claimed)
  formula: both the `Cov(x,y)` and `Var(x)` cubic coefficients simplify to
  **`0`** identically, for symbolic (unconstrained) `p,q` — i.e. sympy
  independently confirms the curvature-blindness mechanism, not just the
  formula's algebra.

**`ALL SYMBOLIC CHECKS PASSED`** (script's own exit code / printed verdict).

### 4.2 Round 2 — Monte Carlo of the EXACT nonlinear system

`research/.../p23_exp2_montecarlo_verification.py` never evaluates the
perturbative `x1,y1,x2,y2` expressions. It solves the **exact** system
`y=φ̃(x)+h·η_r`, `x=ψ̃(y)+h·η_f` (with `φ̃,ψ̃` exactly quadratic:
`b=0.35,p=-1.8` and `c=-0.20,q=0.9` for the "curved" system, `p=q=0` for the
"linear" comparison system) by Newton's method on the resulting quartic
fixed-point equation, for `n=3,000,000` Monte Carlo draws per `(h,\text{regime})`
combination, across a grid `h ∈ {0.05,...,0.006}`.

**Self-caught and fixed error #1**: a first attempt used plain (undamped)
Picard fixed-point iteration, which overflowed/diverged for a non-negligible
fraction of large-`h`, heavy-tailed (skewed-shock) draws — a quadratic map is
not a global contraction even when the true root is locally stable. Replaced
with Newton's method started from the Rigobon-order linear solution (already
correct to `O(h)`, so Newton's quadratic local convergence is robust); residual
non-convergence is now `≤0.02%` of draws at the largest `h` tested and `0%` by
`h=0.022`, explicitly tracked and excluded (`excluded_fraction` field in the
results JSON, never silently dropped).

**Self-caught and fixed error #2**: the first coefficient-extraction attempt
directly least-squares-fit the raw `Cov(x,y)` values across `h²,h³,h⁴,h⁵` —
this gave the leading (Rigobon) coefficient to within 11% but the curvature
coefficient to within only **88%** (badly wrong), traced to the huge dynamic
range of `h^k` terms over the grid making the fit ill-conditioned. Fixed by
normalising first (`g(h) := Cov(x,y)/h²`, then fitting `g(h)` as a low-order
polynomial *in* `h` — a Richardson-extrapolation-style transform) — after the
fix, the leading coefficient matches to **0.65%** and the curvature coefficient
is bracketed by a cubic-vs-quadratic-in-`h` fit cross-check (`-1.447` and
`-1.730`) around the theoretical value `-1.619`, sitting *between* the two
independent extrapolation orders — the classic signature of genuine convergence
rather than a real discrepancy.

**Check A (leading term)**: fitted `A = 0.2213` vs. Rigobon-predicted `0.2227`
— **0.65% relative error**.

**Check B (curvature term, skewed shocks)**: fitted `B = -1.447` (cubic-in-`h`
fit) vs. `-1.730` (quadratic-in-`h` cross-check) vs. theoretical `-1.619` —
bracketed, ~11% and ~7% off the two extrapolation orders respectively; both
land within a ~20% band of the prediction, honestly reported as "confirmed but
not to high numerical precision" rather than rounded up to an exact match.

**Check C (the central impossibility claim, symmetric shocks) — the strongest
and most important numerical result**: paired (common-random-number) comparison
of the curved (`p=-1.8,q=0.9`) vs. linear (`p=q=0`) systems under **Gaussian**
(symmetric) shocks, at the same 8 values of `h` from `0.05` down to `0.006`.
`(Cov_curved − Cov_linear)/h⁴` is **`-11.97, -11.78, -11.67, -11.58, -11.51,
-11.41, -11.23, -10.90`** across the grid — i.e. essentially constant (within
~9% across a factor-of-8 range in `h`) — exactly the signature of a genuine
`O(h⁴)` scaling law, confirming that under symmetric shocks the difference
between two curvature values is invisible at the `O(h³)` order the theorem
identifies as the earliest curvature could appear, and only shows up at the
next order down. By contrast, `(Cov_curved−Cov_linear)/h³` visibly trends
(`-0.60` at `h=0.05` down to `-0.065` at `h=0.006`, an order-of-magnitude
drift) — i.e. it is manifestly **not** the right scaling, ruling out the
naive alternative "curvature actually does show up at `O(h³)` even under
symmetric shocks, my formula is just wrong about the coefficient" — the data
itself distinguishes the two hypotheses and picks the one this note claims.

### 4.3 Round 3 (bonus, not required) — positive-identification numerical demo, reported with honest imprecision

`research/.../p23_exp3_curvature_recovery_two_regimes.py` solves Corollary C's
2×2 linear system using two skewed regimes' Monte-Carlo-estimated `B_s`
coefficients (same extraction method as §4.2). Recovered `(p̂,q̂) = (-1.175,
0.572)` against true `(p,q)=(-1.8,0.9)` — **correct sign and correct order of
magnitude, but only ~35% quantitative precision** at this compute budget
(`n=3×10⁶` per point, condition number of the 2×2 system ≈3.0).

**Honestly recorded, not hidden**: a second attempt with a more-contrasted,
better-conditioned regime pair and 2× the Monte Carlo draws gave a *worse*
result (~52% error), which on inspection is a genuine **bias**, not noise —
larger regime shock variances push the effective local shock scale `h·√τ`
higher at the *same* `h`-grid, feeding more `O(h⁴)+` contamination into the
per-regime cubic-in-`h` extrapolation (a bias more draws cannot fix, since more
draws only reduce variance). The milder regime pair (kept as the reported
result) is honestly the better-behaved of the two attempts, not a
cherry-pick to hit a target number — both attempts and the diagnosis are left
in the code and in this note.

**This round is presented as a genuine but partial confirmation**: it
demonstrates the *qualitative* content of Corollary C (a real, solvable linear
system recovers curvature with correct sign/magnitude from skewed-regime
covariances) without claiming the tight quantitative precision that rounds 1-2
achieved for the sharper, more central claims (Theorem A's leading term,
Theorem B's `O(h⁴)` blindness signature). Tightening it further (finer `h`-grids
scaled to each regime's own variance, larger `N`, or a variance-reduction
scheme) is flagged as a natural but unattempted extension in §5, not forced to
a clean number here.

---

## 5. Residue — honestly still open / not attempted

1. **Local, not global, identification.** Theorem B/Corollary C characterize
   only the local 2-jet `(φ'(f0),φ''(f0))` of the impact function at ONE
   reference operating point `f0`. Whether combining many such local
   expansions at *different* reference flow levels (e.g. varying `f0` across
   quiet/active sub-regimes) lets an econometrician trace out enough of the
   *global* shape to test the exact square-root exponent (`1/2`) against, say,
   a different power law, is a natural and plausible-sounding extension **not
   attempted or proved here** — it would need a separate argument for how
   local curvature estimates at different `f0` combine/extrapolate, which this
   note does not supply.
2. **The kink at `f=0`.** The literal square-root law is not differentiable at
   zero order flow; this note's local theorems apply away from that point by
   construction (§2), and identification of the kink itself (its existence,
   its exact location, whether `f0=0` is special) is untouched.
3. **Where the third moments `μ3_{r,s}` come from in practice.** Corollary C's
   recovery formula treats the regime shock skewnesses as known; in an actual
   application these would themselves need to be estimated from data (e.g.
   from reduced-form residuals) or identified by a genuine skewness/
   non-Gaussianity-based argument analogous to Rigobon's own variance-based
   one — not derived or checked here, flagged as a real practical gap between
   the theorem and a deployable estimator.
4. **No real order-flow data was available in this environment** (checked
   `D:\xauusd_system\data` and `D:\market-dynamics-research\data`: OHLC bars,
   crypto minute bars, funding rates, bid/ask bars only — no signed
   trade/volume or LOB depth anywhere) — so this note's verification is
   entirely synthetic (§4). Whether real regime shock skewness in actual
   high-frequency order flow is large enough, relative to sampling noise, for
   Corollary C's recovery to be practically useful (as opposed to merely
   possible in principle) is a genuinely open empirical question this note
   does not and cannot answer without such data.
5. **Round 3's quantitative precision** (§4.3) was not tightened to the level
   of rounds 1-2; a real practitioner wanting to actually estimate curvature
   this way would need considerably more careful numerics (regime-adapted
   `h`-grids, variance reduction, larger `N`) than attempted here.
6. **Higher-order (quartic+) structure** of the expansion — what determines
   the `O(h⁴)` term that Check C's numerics clearly detect (~`-11` to `-12`,
   a real, stable number) — was not derived in closed form; only its
   existence and rough magnitude were confirmed numerically. A full account
   would presumably involve fourth moments/kurtosis of the shocks by the same
   parity logic as Theorem B, but this was not carried out.

## 6. Files

- `research/problem23_nonlinear_price_orderflow_identification/p23_common.py` —
  fixed-point solver (Newton's method) + closed-form perturbative predictions.
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp1_symbolic_check.py` —
  verification round 1 (sympy, from-scratch re-derivation).
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp2_montecarlo_verification.py` —
  verification round 2 (Monte Carlo of the exact nonlinear system; Checks A/B/C).
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp3_curvature_recovery_two_regimes.py` —
  bonus round 3 (positive-identification numerical demo).
- `research/problem23_nonlinear_price_orderflow_identification/results/*.json` —
  raw output of all three scripts; every number quoted above is read from these
  files, not hand-transcribed.
