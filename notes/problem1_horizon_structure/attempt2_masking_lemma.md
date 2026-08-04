# OP1 attempt 2 — closing R1: a positive-kernel representation of A(ℓ) and a two-sided band-share lemma

**Date:** 2026-08-04.
**Status:** ATTEMPT (pre-verification). Per repo discipline every claim is labeled
PROVEN / VERIFIED-NUMERICALLY / ASSUMED / CONJECTURE.
**Target:** R1 of `attempt1.md` §8 — the *localization principle*: "wherever the local
spectral slope θ(ω) changes sign, A(ℓ) changes sign at a nearby horizon". Adversarial
verification of attempt 1 confirmed this is FALSE in general (the T4-A masking
counterexample) and left it as the single gap between "the spectrum has the multi-band
sign structure" (proven band-by-band) and "A(ℓ) flips at the stated horizons".
**Numerics:** `research/op1_numerics/attempt2_kernel.py` (shared machinery) and
`attempt2_step{1,...,7}_*.py` with committed `*_results.json`. Every number quoted
below is from those runs.

---

## 0. Summary of what is achieved

1. **Theorem 1 (positive-kernel representation) [PROVEN, exact, hypothesis-light].**

       A(ℓ) = − ℓ ∫₀^∞ S′(ω) N(ln ωℓ) dω  =  ℓ ∫_ℝ θ(m) σ(m) N(m + ln ℓ) dm,

   where m = ln ω, σ(m) = S(e^m), θ = −d ln S/d ln ω, and

       N(y) := (2/π) ∫_{e^y}^{2e^y} (1 − cos x) x^{−2} dx
             = (2/π)[ (1−cos X)/X − (1−cos 2X)/(2X) + Si(2X) − Si(X) ],  X = e^y,

   is **strictly positive**, with ∫N = ln 2 and πN(y)e^{|y|} → 1 as y → ±∞.
   The sign-indefinite oscillatory kernel B(ωℓ)/ω² of attempt 1 §2 is thereby replaced
   by an exponentially localized **positive window in log-frequency** acting on the
   *slope* of the spectrum. This single identity is the whole technical content of this
   attempt; everything below is a corollary or a quantification of it.

2. **The localization question becomes elementary and exactly answerable.** A(ℓ) is a
   *positively weighted average of the local slope*. Masking is then, exactly, the
   statement that a positive weighted average of θ can have the opposite sign to θ at
   the centre of the weight. The weight decays away from ω = 1/ℓ at rate (1+θ) toward
   high frequency and (1−θ) toward low frequency — in Hurst units **2H and 2(1−H)** per
   e-fold. This *is* attempt 1's diagnosed obstruction ("ℓ²-mass at ω ≪ 1/ℓ"), now with
   the rate.

3. **Theorem 4 (band-share criterion) [PROVEN; the answer to R1].**
   If J is a frequency band on which S is monotone, then

       ∫_J |S′(ω)| N(ln ωℓ) dω  >  ∫_{Jᶜ} |S′(ω)| N(ln ωℓ) dω   ⟹   sign A(ℓ) = sign θ|_J.

   Hypothesis-free, invariant under S ↦ S + const, and computed from a *positive*
   one-dimensional integral — never from A itself. On **748 band tests** across every
   configuration attempt 1 tested plus a 324-point parameter sweep it produced **zero
   violations of sufficiency** and only 4 conservative misses (0.5%).

4. **Theorem 5 (explicit width criterion) [PROVEN].** Under slope bounds it reduces to
   a closed-form condition on band geometry; for a band of log-width δ with in-band
   slope θ_in and neighbouring slope Θ the leading behaviour is

       δ  >  δ_c ≈ 2 ln(1 + Θ/θ_in)          [ideal-kernel leading form]

   — a **mild, verifiable** condition (0.5–1.5 decades for realistic slope ratios), not
   one that begs the question. The rigorous version overshoots the true threshold by
   ×1.15–2.1 for Θ ≤ 0.5, degrading to ×1.5–6.3 for Θ ≥ 0.7.

5. **Theorem 6 (single crossing) [PROVEN + VERIFIED-NUMERICALLY].** If θ changes sign
   only once, masking is **impossible**. Masking is therefore strictly a *sandwiched*-band
   phenomenon (≥ 3 bands). Consequence: attempt 1's Proposition 3 (the fast-layer first
   flip h₁\* ≈ τ_m) and the outermost long-reversal flip are unconditionally safe; only
   the interior bands of the full four-band model need the criterion.

6. **Sharpness / how bad masking is [VERIFIED-NUMERICALLY].** Masking is *not* a
   measure-zero pathology: every sandwiched band narrower than an explicit
   δ\*(θ_in, Θ) is masked, δ\* is measured on a 30-point grid (0.3–5.7 nats), masking
   survives smoothing of the band corners (it gets *worse*), and it fills **28.0 % of the
   stable, empirically plausible parameter box** of attempt 1's own model. Crucially,
   in that box the masked band is **always the momentum band, never the reversal band**
   (88/314 vs 0/314), and the masking rate is monotone in trend-follower gain
   (κ_f = 0.15 → 87 %, κ_f ≥ 0.55 → 0 %).

7. **Two numerical corrections to attempt 1** (§9): the four "A_flips: []" entries in its
   §7 sweep are an artifact of its sign-floor rule, not a real absence of flips; and the
   spurious T3b second flip flagged by the verification report is independently confirmed
   spurious.

**Net:** R1 is closed *as a conditional statement with a mild, checkable hypothesis*, and
the hypothesis is shown to be near-sharp. It is **not** closed as an unconditional claim —
and the honest headline is that the condition genuinely bites on an open, plausible,
non-negligible region of the theory's own parameter space, precisely in its most important
band.

---

## 1. Setting, and the gap being attacked

Notation follows attempt 1 §1–§2. r is a weakly stationary return process with spectral
density S ≥ 0, p its integral, and

    A(ℓ) := Cov(p_{t+ℓ} − p_t, p_{t+2ℓ} − p_{t+ℓ}) = (1/π)∫₀^∞ S(ω) B(ωℓ) ω^{−2} dω,
    B(x) = 2 cos x (1 − cos x) ∈ [−4, ½].

Attempt 1's Lemma 1 [PROVEN there, re-proven in §3 below] gives, for exact power laws
S = c ω^{−θ} with θ ∈ (−1,1), sign A(ℓ) = sign θ for every ℓ. Its *localization
principle* asserted the local version: if θ(ω) := −d ln S/d ln ω changes sign at ω\*,
then A changes sign near ℓ ≈ 1/ω\*. Attempt 1's own T4-A run refutes this in general:
θ has roots at horizons 3.90 / 30.14 / 224.87 but A changes sign only once, at 255.5 —
the sandwiched one-decade reversal band is present in the spectrum and absent from A.

The difficulty attempt 1 identified is real: B is not sign-definite, it has ℓ²-weight at
ω ≪ 1/ℓ, and "the far-band integral ∫(S − S_ref) is not sign-definite". The move made
here is to stop trying to bound that integral and instead **change the representation so
that the kernel is positive**.

Standing regularity assumptions for everything below:

- **(A1)** S : (0,∞) → [0,∞) is locally absolutely continuous.
- **(A2)** ∫₀¹ S(ω) dω < ∞ and ∫₁^∞ S(ω)ω^{−2} dω < ∞  (so A(ℓ) is finite; these are
  exactly the conditions under which Lemma 1's integral converges, i.e. the asymptotic
  slopes lie in (−1,1)).
- **(A3)** ω S(ω) → 0 as ω → 0 and S(ω)/ω → 0 as ω → ∞.
- **(A4)** ∫₀^∞ |S′(ω)| N(ln ωℓ) dω < ∞ for the ℓ under consideration.

(A1)–(A4) hold for every spectrum in attempt 1's model class. Note that no *global*
bound on |θ| is assumed — this matters, because sup|θ| exceeds 1 in attempt 1's own
working configurations (1.03 in T4B, 1.86 in T4A), so any lemma requiring sup|θ| < 1
would fail to cover the paper's own numerics.

---

## 2. Theorem 1 — the positive kernel

**Definition.** For y ∈ ℝ set X = e^y and

    N(y) := (2/π) ∫_X^{2X} (1 − cos x) x^{−2} dx.

**Lemma 2 (kernel properties).** [PROVEN; constants VERIFIED-NUMERICALLY]

(i) N(y) > 0 for every y, and N is real-analytic.
(ii) N(y) = (2/π)[(1−cos X)/X − (1−cos 2X)/(2X) + Si(2X) − Si(X)].
(iii) ∫_ℝ N(y) dy = ln 2. [numeric 0.69314718063 vs ln2 = 0.69314718056, rel. err 1.0e−10]
(iv) N(y) = (1/π)e^{y}(1 + O(e^{2y})) as y → −∞ and N(y) = (1/π)e^{−y}(1 + O(e^{−y}))
     as y → +∞. Writing ν(y) := πN(y)e^{|y|}, one has ν → 1 at both ends and
     **ν₋ := inf ν = 0.60818 (at y = 1.4964), ν₊ := sup ν = 1.81796 (at y = 0.78176)**,
     ν(0) = 0.82191. So

         (ν₋/π) e^{−|y|} ≤ N(y) ≤ (ν₊/π) e^{−|y|}   for all y.        (2.1)

(v) For |a| < 1, ∫_ℝ e^{−a y} N(y) dy = (2^a − 1)(2/π) C_{1+a} / a, with C_s as in
    attempt 1 Lemma 1. [PROVEN by Fubini; see (3.1).]
(vi) N is **not** log-concave: max (ln N)″ = +3.3·10⁴ (attained at y ≈ 9.69, at the
     kernel's oscillatory near-zeros), and 38 % of the sampled range is log-convex.
     Consequence: N is not a Pólya frequency function, so the classical
     variation-diminishing route to "A has at most as many sign changes as θ" is
     **unavailable**. [VERIFIED-NUMERICALLY]

*Proof of (i)–(iv).* (i) is immediate from 1 − cos x ≥ 0 with equality only on a null
set. (ii) is the antiderivative ∫(1−cos x)x^{−2}dx = −(1−cos x)/x + Si(x). (iii): with
w(t) := e^t W(e^t), W(x) := (4/π)sin²(x/2)x^{−2}, one has ∫_ℝ w = ∫₀^∞ W = 1 and
N(y) = ∫_y^{y+ln2} w(t)dt, so ∫N = ln 2 by Fubini. (iv): from (ii), for X large
Si(2X) − Si(X) = cos X/X − cos 2X/(2X) + O(X^{−2}) and the algebraic terms give
1/X − cos X/X − 1/(2X) + cos 2X/(2X), so the oscillations cancel at leading order and
πN e^{y} → 1; for X small the series gives πN e^{−y} → 1. ∎

**Theorem 1 (positive-kernel representation).** [PROVEN] Under (A1)–(A4), for every ℓ > 0

    A(ℓ) = − ℓ ∫₀^∞ S′(ω) N(ln ωℓ) dω.                                   (2.2)

Equivalently, in log-frequency m = ln ω with σ(m) = S(e^m), θ = −σ′/σ,

    A(ℓ) = ℓ ∫_ℝ θ(m) σ(m) N(m + ln ℓ) dm.                               (2.3)

*Proof.* N(ln ωℓ) is differentiable in ω with
d/dω N(ln ωℓ) = N′(ln ωℓ)/ω, and N′(y) = w(y + ln 2) − w(y) with
w(t) = (4/π) sin²(e^t/2) e^{−t}. Integrating the right-hand side of (2.2) by parts, and
using (A3) with the bounds N(y) ≲ e^{−|y|} of (2.1) to kill the boundary terms,

    −ℓ∫₀^∞ S′ N(ln ωℓ) dω = ℓ ∫₀^∞ S(ω) N′(ln ωℓ) ω^{−1} dω
      = (4/π) ℓ ∫₀^∞ S(ω) [ sin²(ωℓ)/(2ωℓ) − sin²(ωℓ/2)/(ωℓ) ] ω^{−1} dω
      = (1/π) ∫₀^∞ S(ω) [ 2 sin²(ωℓ) − 4 sin²(ωℓ/2) ] ω^{−2} dω
      = (1/π) ∫₀^∞ S(ω) [ (1 − cos 2ωℓ) − 2(1 − cos ωℓ) ] ω^{−2} dω
      = (1/π) ∫₀^∞ S(ω) B(ωℓ) ω^{−2} dω = A(ℓ),

using B(x) = −2(1−cos x) + (1−cos 2x) exactly as in attempt 1 (2.1). (2.3) follows from
σ′(m) = ω S′(ω) and dm = dω/ω. Absolute convergence of every step is (A4). ∎

**Where it comes from (for intuition).** V(ℓ) = Var(p_{t+ℓ}−p_t) and A(ℓ) = ½[V(2ℓ)−2V(ℓ)]
give A(ℓ) = ℓ[v(2ℓ) − v(ℓ)] with v(ℓ) := V(ℓ)/ℓ. In the scaled variable x = ωℓ,
v(ℓ) = ∫₀^∞ W(x) S(x/ℓ) dx with W a *probability density*; so v is a fixed positive
mollification of S in log-frequency, A is its dyadic increment, and differentiating the
mollification transfers the derivative onto S. N is precisely the ln2-smeared W.

### 2.1 Numerical validation of Theorem 1 [VERIFIED-NUMERICALLY]

`attempt2_step1_validate.py`:

- against attempt 1's closed form for exact power laws (θ = ±0.05 … ±0.8):
  relative error ≤ 5.5·10^{−9} for |θ| ≤ 0.6, 4.5·10^{−4} at θ = −0.8 (quadrature
  truncation of a slowly convergent tail);
- against a completely independent, direct oscillatory quadrature of
  (ℓ/π)∫[S(x/ℓ) − S_∞]B(x)x^{−2}dx (6·10⁶-point uniform grid to x = 4·10⁴, plus a
  log-refined grid on (0,1)) for the T3, T4A and T4B model spectra at seven horizons
  spanning ℓ = 0.5 … 2000: **relative error ≤ 5.6·10^{−5}, sign agreement 21/21.**

---

## 3. Immediate consequences

**Corollary 3.1 (Lemma 1's sign law, without power laws in the proof).** [PROVEN]
For S = cω^{−θ}, |θ| < 1, (2.3) gives

    A(ℓ) = c θ ℓ^{1+θ} ∫_ℝ e^{−θy} N(y) dy,                              (3.1)

and the integral is strictly positive because N > 0. Hence sign A = sign θ immediately —
no Mellin transform, no Γ-function sign chase. Evaluating the integral by Fubini
(Lemma 2(v)) reproduces attempt 1's constant (c/π)(2^{1+θ}−2)C_{1+θ} exactly, which is
the identity checked to 10 digits in §2.1.

**Corollary 3.2 (P1, white noise).** [PROVEN] S′ ≡ 0 for a constant, so by (2.2)
A is invariant under S ↦ S + const. Attempt 1 proved this by a cancellation of two
Mellin integrals; here it is visible.

**Corollary 3.3 (monotone rigidity, and the no-go in one line).** [PROVEN]
If S is non-increasing on (0,∞) then A(ℓ) ≥ 0 for every ℓ; if non-decreasing, A(ℓ) ≤ 0.
In particular attempt 1's Proposition 2 (scale-free no-go) needs no power-law algebra:
any *globally monotone* spectrum, power law or not, has constant-sign A. This is a
strict generalization of Prop 2's conclusion.

**Proposition 3.4 (exact anatomy of masking).** [PROVEN]
Define the probability weight ρ_ℓ(dm) ∝ σ(m)N(m + ln ℓ)dm — its total mass
∫σ(m)N(m+ln ℓ)dm = ∫S(ω)N(ln ωℓ)ω^{−1}dω is finite precisely under (A2), since
N(ln ωℓ) ≍ ωℓ/π at small ω and ≍ 1/(πωℓ) at large ω. Then by (2.3)

    sign A(ℓ) = sign E_{ρ_ℓ}[θ].

ρ_ℓ is centred at m = −ln ℓ (i.e. ω = 1/ℓ) and its log-density has derivative
−θ(m) − sgn(m + ln ℓ) + O(oscillation): the weight decays away from the probe frequency at
rate **(1 + θ)** toward high frequency and **(1 − θ)** toward low frequency. In Hurst
units (θ = 2H − 1) these rates are **2H** and **2(1 − H)**. Masking is exactly the event
that E_{ρ_ℓ}[θ] and θ(−ln ℓ) have opposite signs, which requires the weight to place more
mass on an oppositely-sloped neighbour than on the local band. The pathology attempt 1
identified — slow leakage toward ω ≪ 1/ℓ — is the case θ ↑ 1 (H ↑ 1), where the
low-frequency decay rate 2(1−H) vanishes.

**Remark 3.5 (a resolution limit, not a bug).** Proposition 3.4 says A(ℓ) is a
log-frequency band-pass detector with an *intrinsic resolution* of order one e-fold.
No estimator built from V(ℓ) at two dyadic horizons can do better. Practical corollary
for measurement: to detect narrow bands in real data, estimate θ(ω) directly (local
Whittle / log-periodogram regression) rather than variance ratios — the band structure is
in the spectrum, and the variance-ratio functional is a lossy read-out of it. [The
inference that this reconciles "band present, unconditional variance-ratio evidence weak"
is HEURISTIC.]

---

## 4. Theorem 4 — the band-share criterion (the answer to R1)

**Theorem 4.** [PROVEN] Let J ⊂ (0,∞) be an interval on which S is monotone (equivalently
θ has a constant sign s ∈ {+1,−1} on J). Fix ℓ > 0 and set

    R_in(ℓ)  := ∫_J   |S′(ω)| N(ln ωℓ) dω,
    R_out(ℓ) := ∫_{Jᶜ} |S′(ω)| N(ln ωℓ) dω.

If R_in(ℓ) > R_out(ℓ) then sign A(ℓ) = s.

*Proof.* By (2.2), A(ℓ)/ℓ = −∫_J S′N − ∫_{Jᶜ} S′N. On J, S′ has the constant sign −s, so
the first term equals s·R_in; the second is bounded in modulus by R_out. ∎

**Corollary 4.1 (localization: what "nearby" means).** [PROVEN] Let J₁, J₂ be adjacent
bands with opposite θ-signs, separated by a θ-zero at ω\*. If there exist probes
ℓ₁ ∈ 1/J₁ and ℓ₂ ∈ 1/J₂ at which Theorem 4's inequality holds, then A has a zero strictly
between ℓ₁ and ℓ₂ — i.e. **within the union of the two adjacent bands, never more than one
band away from 1/ω\***. This is the precise, correct form of attempt 1's localization
principle.

**Remarks.**

- The criterion is **invariant** under S ↦ S + const (it involves only S′), exactly as A
  is. This matters: attempt 1's numerics carry a white-noise floor S_ξ = 2 that changes
  θ pointwise but not A, so any criterion phrased in θ and σ separately is
  floor-dependent while this one is not.
- It **does not beg the question**: R_in, R_out are integrals of a *positive*, smooth,
  exponentially decaying kernel against |S′|. They need no oscillatory quadrature, no
  FFT and no evaluation of A. In attempt 1's framework S and S′ are available in closed
  form, so the criterion is a direct calculation from the primitives.
- It is *sufficient, not necessary*: it discards the cancellation available in
  ∫_{Jᶜ}S′N. Measured cancellation |∫_{Jᶜ}S′N| / ∫_{Jᶜ}|S′|N is 0.95–0.99 for the outer
  bands of T4A/T4B (criterion essentially tight) and 0.48–0.67 for the inner bands
  (criterion conservative by a factor ≈ 2).

### 4.1 Empirical discrimination [VERIFIED-NUMERICALLY]

`attempt2_step2_diagnostics.py` applies Theorem 4 to **all 16 configurations attempt 1
reported** (T3, T3b, T4A, T4B and the 12-point κ_f × τ_f × τ_G sweep), for every θ-band,
at two probes (band log-centre and best-in-band), with A recomputed independently from
(2.3):

> **120 band-probe tests: 0 cases of "criterion passes but A has the wrong sign"
> and 0 cases of "criterion fails but A has the right sign".** The criterion is exactly
> discriminating on attempt 1's entire numerical corpus.

The five bands it (correctly) rejects:

| config | band (horizons) | log-width δ (nats) | band sign | R_in/R_out | A sign correct? |
|---|---|---|---|---|---|
| T4A (the counterexample) | 3.90 – 30.14 | 2.04 | − (reversal) | 0.475 | no |
| sweep κ_f .2, τ_f 250, τ_G 15 | 75.4 – 423.4 | 1.73 | + (momentum) | 0.802 | no |
| sweep κ_f .2, τ_f 250, τ_G 40 | 114.6 – 394.7 | 1.24 | + | 0.324 | no |
| sweep κ_f .2, τ_f 500, τ_G 40 | 171.2 – 838.0 | 1.59 | + | 0.645 | no |
| sweep κ_f .3, τ_f 250, τ_G 40 | 91.8 – 466.4 | 1.63 | + | 0.882 | no |

Note the pattern already visible here and confirmed in §7: in the *full* model it is
usually the **momentum** band that is masked, not the short-reversal band of the
counterexample.

---

## 5. Theorem 5 — an explicit width criterion

Theorem 4 is sharp but requires the spectrum. R1 asked for something coarser: a condition
"band log-width × band strength ≳ neighbouring band strength × kernel leakage". That is
delivered here, with the leakage made explicit.

Work in log-frequency. Let J = [b₁, b₂], probe c ∈ J, d₁ = c − b₁, d₂ = b₂ − c, δ = d₁+d₂.
Assume (wlog a reversal band; the momentum case is the mirror image):

- **(H1)** θ ≤ −θ_in < 0 on J, and |θ| ≤ Θ_J on J;
- **(H2)** |θ| ≤ Θ_lk a.e. on Jᶜ  (leakage *amplitude*; may exceed 1);
- **(H3)** outward chord bound: ln σ(m) ≤ ln σ(b₁) + Θ_env(b₁ − m) for m < b₁ and
  ln σ(m) ≤ ln σ(b₂) + Θ_env(m − b₂) for m > b₂, with **Θ_env < 1**.

((H3) follows from (H2) with Θ_env = Θ_lk whenever Θ_lk < 1, but stating it separately is
essential in practice: real θ is spiky, and Θ_env ≪ Θ_lk. Θ_env < 1 is exactly the
convergence condition (A2), localized.)

Define the three exact kernel integrals (all computable to machine precision; each is an
incomplete Mellin transform of N):

    𝒥(a; d₁,d₂) = ∫_{−d₁}^{d₂} e^{−a|y|} N(y) dy,
    ℐ₊(a; d)    = ∫_{d}^{∞}  e^{ a(y−d)} N(y) dy,
    ℐ₋(a; d)    = ∫_{−∞}^{−d} e^{−a(y+d)} N(y) dy.

**Theorem 5.** [PROVEN] Under (A1)–(A4) and (H1)–(H3), A(e^{−c}) < 0 provided

    θ_in · 𝒥(Θ_J; d₁,d₂)  >  Θ_lk · [ e^{−θ_in d₁} ℐ₋(Θ_env; d₁)
                                     + e^{+Θ_J d₂} ℐ₊(Θ_env; d₂) ].     (5.1)

*Proof.* By (2.3), A/ℓ = ∫_J θσN + ∫_{Jᶜ} θσN. On J, (H1) gives
∫_J θσN ≤ −θ_in ∫_J σN and σ(m) ≥ σ(c)e^{−Θ_J|m−c|}, so ∫_J σN ≥ σ(c)𝒥(Θ_J;d₁,d₂).
Off J, |∫_{Jᶜ}θσN| ≤ Θ_lk ∫_{Jᶜ} σN, and by (H3), with y = m − c,
∫_{m<b₁}σN ≤ σ(b₁)ℐ₋(Θ_env;d₁) and ∫_{m>b₂}σN ≤ σ(b₂)ℐ₊(Θ_env;d₂). Finally (H1) forces
σ(b₁) ≤ σ(c)e^{−θ_in d₁} (σ falls by at least e^{θ_in d₁} going down to b₁) and
σ(b₂) ≤ σ(c)e^{Θ_J d₂}. Divide by σ(c) > 0. ∎

**Corollary 5.1 (closed form).** [PROVEN] Substituting (2.1) into Theorem 5 and using
∫_{−∞}^{−d}e^{−a(y+d)}e^{y}dy = ∫_d^∞ e^{a(y−d)}e^{−y}dy = e^{−d}/(1−a) for a < 1, a
sufficient condition is

    θ_in ν₋ (2 − e^{−(1+Θ_J)d₁} − e^{−(1+Θ_J)d₂})/(1+Θ_J)
        >  Θ_lk ν₊ [ e^{−(1+θ_in)d₁} + e^{−(1−Θ_J)d₂} ] / (1−Θ_env),      (5.2)

with ν₋ = 0.6082, ν₊ = 1.8180 from Lemma 2(iv). (The one-sided hypothesis (H3) allows σ to
*grow* outward at rate Θ_env on either side, whence 1/(1−Θ_env) on both terms; this is the
source of the ×6 looseness at Θ_env → 1 reported in §5.1.)

**Corollary 5.2 (the shape of the answer).** [PROVEN, leading order] For a symmetric
probe (d₁ = d₂ = δ/2) and small slopes, (5.2) reduces to
2θ_in ν₋(1 − e^{−δ/2}) > 2Θ_lk ν₊ e^{−δ/2}, i.e.

    δ  >  2 ln( 1 + (ν₊/ν₋)·Θ_lk/θ_in ),      ν₊/ν₋ = 2.99.

**Model computation 5.3 (the canonical three-band spectrum, ideal kernel).** If one drops
the envelope bound and computes directly with the exact piecewise-power-law profile
(θ = +Θ on both semi-infinite outer bands, −θ_in on a band of width δ, centre probe) and
the ideal kernel πN(y) = e^{−|y|}, the centre-probe condition A < 0 is *exactly*

    θ_in[ (1−p)/(1+θ_in) + (1−q)/(1−θ_in) ]  >  Θ[ p/(1−Θ) + q/(1+Θ) ],
    p := e^{−(1+θ_in)δ/2},   q := e^{−(1−θ_in)δ/2},                       (5.3a)

whose small-slope reduction is

    **δ_c ≈ 2 ln( 1 + Θ/θ_in )**.                                        (5.3)

The four exponential rates in (5.3a) are the content of the lemma: the in-band signal
saturates at rates (1±θ_in), the low-frequency leakage enters with the tail factor
1/(1−Θ) (slow — this is attempt 1's diagnosed ℓ²-mass obstruction) and the high-frequency
leakage with 1/(1+Θ), but multiplied by q = e^{−(1−θ_in)δ/2}, i.e. *amplified by the
band's own rise*. (5.3a) is not a theorem (πN ≠ e^{−|y|} exactly) but it is what the
"ideal-kernel" column of §5.1 evaluates, and it is the sharpest available guide.

Interpretation, and the answer to R1 as literally posed: the two leakage channels decay
as e^{−(1+θ_in)d₁} (low-frequency side: the band's own rise plus the kernel) and
e^{−(1−θ_in)d₂} (high-frequency side: the band's amplitude *helps* the neighbour, so this
side is the dangerous one when θ_in is large), while the in-band signal saturates at
θ_in·O(1). The competition is exactly "band width × band strength vs neighbour strength ×
kernel leakage", with leakage = e^{−(1∓θ)d}. R1's guessed form was right; (5.1)–(5.3)
supply the constants.

**Numbers.** With Θ_lk/θ_in = 1, δ_c ≈ 1.39 nats (0.60 decade); ratio 2 → 2.20 nats
(0.95 dec); ratio 5 → 3.58 nats (1.56 dec). **Mild** — half a decade to a decade and a
half of band width.

### 5.1 How lossy is Theorem 5? [VERIFIED-NUMERICALLY]

`attempt2_step3_sharpness.py` + `attempt2_step5_sharp_width.py` measure, on the canonical
three-band spectrum (θ = +Θ on both semi-infinite outer bands, −θ_in on a band of width δ),
the *true* threshold δ\* := inf{δ : ∃ probe with A < 0} by bisection on the exact kernel,
and compare with Theorem 5 (5.1):

| θ_in \ Θ | 0.1 | 0.2 | 0.3 | 0.5 | 0.7 | 0.9 |
|---|---|---|---|---|---|---|
| 0.1 | 1.30 (×1.16) | 2.02 (×1.15) | 2.54 (×1.29) | 3.46 (×1.39) | 4.38 (×1.48) | 5.74 (×1.60) |
| 0.2 | 0.80 (×1.25) | 1.32 (×1.25) | 1.74 (×1.28) | 2.44 (×1.55) | 3.18 (×1.71) | 4.34 (×1.93) |
| 0.3 | 0.60 (×1.27) | 1.02 (×1.31) | 1.34 (×1.37) | 1.96 (×1.63) | 2.60 (×1.94) | 3.64 (×2.30) |
| 0.5 | 0.40 (×1.29) | 0.70 (×1.43) | 0.96 (×1.52) | 1.44 (×1.79) | 1.98 (×2.55) | 2.86 (×3.47) |
| 0.7 | 0.30 (×1.31) | 0.54 (×1.50) | 0.74 (×1.69) | 1.16 (×2.05) | 1.62 (×3.99) | 2.38 (×6.32) |

(entries: δ\* in nats, with the factor by which Theorem 5's rigorous threshold exceeds it.)

So Theorem 5 is **sharp to within a factor 1.15–2.1 whenever the neighbouring slope
Θ ≤ 0.5**, and degrades to ×1.5–6.3 as Θ → 0.9 — where the worst-case chord envelope is a bad
model of the truth. Two further calibrations:

- A cruder variant that replaces σ by a single global envelope e^{Θ|m−c|} (i.e. discards
  the band's own attenuation) is much worse: ×1.2–1.9 for Θ ≤ 0.3 but ×15–24 at Θ = 0.9.
  Keeping the band attenuation, as (5.1) does, is what makes the criterion usable.
- The ideal-kernel centre-probe form (5.3a) tracks δ\* to within **−11 % / +27 %** across
  the whole table (it lies below δ\* in 6 of 30 cells, because πN(0) = 0.822 < 1 means the
  true kernel has *less* central mass than e^{−|y|}). It is therefore a good quantitative
  guide but **not a bound in either direction**, and not a theorem — only (5.1)/(5.2) are.
  The closed-form leading term (5.3) ranges over 0.70–1.09 × δ\*: it *under*shoots by up
  to 30 % when Θ ≥ 0.7 and must be quoted as an asymptotic, never as a sufficient
  condition.
- Internal check: the analytic expression (5.3a) for F(0) matches direct quadrature with
  the same (ideal) kernel to 0.2–1.7 %; the residual is Simpson error across the
  piecewise-constant θ's corner, consistent with the ±0.02-nat grid resolution of δ\*.

### 5.2 Where Theorem 5 is too crude [HONEST LIMITATION]

Applied to attempt 1's own T4A/T4B spectra with measured constants, (5.1) **fails to
certify even the bands that are demonstrably visible**:

| config, band | δ | θ_in(core) | Θ_J | Θ_lk | Θ_env | (5.1) | Theorem 4 | A correct? |
|---|---|---|---|---|---|---|---|---|
| T4B momentum 36.5–286.8 | 2.06 | 0.211 | 0.575 | 1.032 | 0.406 | ✗ | ✓ (2.31) | yes |
| T4B reversal 2.27–36.5 | 2.78 | 0.083 | 0.164 | 1.032 | 0.187 | ✗ | ✓ (2.16) | yes |
| T4A momentum 30.1–224.9 | 2.01 | 0.254 | 1.202 | 1.859 | 0.823 | ✗ | ✓ (2.11) | yes |
| T4A reversal 3.90–30.1 | 2.04 | 0.085 | 0.133 | 1.859 | 0.368 | ✗ | ✗ (0.44) | no |

The reason is structural and worth stating: in these models θ is **spiky**. Θ_lk = sup|θ|
off the band is attained on a narrow feedback-resonance peak (up to 1.86), while the
band's core slope is only 0.08–0.25 — a contrast ratio ≈ 12, demanding δ ≳ 5 nats by
(5.3), against actual widths of 2.0–2.8. Bounding the leakage by
sup|θ| × ∫_{Jᶜ}σN throws away the fact that the peak is narrow. The correct sharp object
is the leakage *integral* ∫_{Jᶜ}|θ|σN — which is exactly R_out. **Theorem 4 is therefore
not merely a stepping stone to Theorem 5; it is the criterion one should actually use,
and Theorem 5 is its coarse, geometry-only relaxation.**

---

## 6. Theorem 6 — masking requires a sandwiched band

**Theorem 6 (single crossing ⟹ no masking).** [PROVEN] Assume (A1)–(A4) and:

- **(U)** there is m\* with θ ≤ 0 a.e. on (−∞, m\*) and θ ≥ 0 a.e. on (m\*, ∞) — i.e. σ is
  unimodal in log-frequency with a maximum at ω\* = e^{m\*} — and σ is bounded;
- **(ND)** non-degeneracy at both ends: ∃ ρ± < 1, c > 0, M such that
  σ(m+1) − σ(m−1) ≥ c e^{ρ_- m} for m ≤ −M, and σ(m−1) − σ(m+1) ≥ c e^{−ρ_+ m} for m ≥ M.

Then A(ℓ) < 0 for all sufficiently large ℓ and A(ℓ) > 0 for all sufficiently small ℓ.
In particular A has at least one sign change: **masking cannot occur.**

*Proof.* Take L = ln ℓ large enough that −L + 1 < m\*. Split (2.3) at m\*.
The positive part is ∫_{m>m\*}(−σ′)N(m+L)dm; there m + L > 0, so by (2.1)
N(m+L) ≤ (ν₊/π)e^{−(m+L)} ≤ (ν₊/π)e^{−(m\*+L)}, and −σ′ ≥ 0 integrates to the total
variation σ(m\*) − σ(∞) ≤ σ(m\*). Hence the positive part is ≤ (ν₊/π)σ(m\*)e^{−m\*}·e^{−L}.
The negative part is −∫_{m<m\*}σ′N ≤ −∫_{|m+L|≤1}σ′N ≤ −(ν₋/(πe))[σ(−L+1) − σ(−L−1)]
≤ −(ν₋ c/(πe)) e^{−ρ_- L} by (ND). Since ρ_- < 1, the negative part dominates for L large
and A(ℓ) < 0. The ℓ → 0 statement is symmetric. ∎

(ND) is mild and is satisfied by attempt 1's fast layer: there the residual low-frequency
slope is θ_res(ω) = 2βc_β(ωτ_G)^β, so σ approaches its limit like ω^β with β = 0.25 < 1.

**Consequences for attempt 1.**

- **Proposition 3 (h₁\* ≈ τ_m, the first flip from the fast layer alone) is safe
  unconditionally.** The fast layer has a single θ-crossing, so no hypothesis beyond (ND)
  is needed for the flip to appear in A.
- Ordering II (sign(band) = sign(τ_m − τ_G)) likewise involves a single crossing: safe.
- **Masking is strictly a ≥ 3-band phenomenon.** In the four-band full model the outermost
  flip (long reversal) is protected by the one-sided version of the same argument; it is
  the two *interior* flips that need Theorem 4. This matches the counterexample exactly:
  T4A retains its outermost flip (255.5 vs θ-root 224.9) and loses only the interior pair.

**Numerical confirmation and the size of "nearby".** [VERIFIED-NUMERICALLY]
`attempt2_step6_single_crossing.py` runs all 50 two-band models with
θ_lo, θ_hi ∈ {±0.1,±0.3,±0.5,±0.7,±0.9} of opposite signs: **every one has exactly one
A-zero**, with the far-field signs matching the band signs in all 50. The offset
ln(ℓ_A) − ln(ℓ_θ) is:

- ≤ 0.28 nats (0.12 decade) in modulus for symmetric slopes |θ_lo| = |θ_hi|;
- up to 3.375 nats (1.47 decades) in the extreme asymmetric corner (0.1 vs 0.9).

On the multi-band models that pass Theorem 4, the offsets are small: T3 −0.12 nats,
T3b +0.37, T4B (−0.31, −0.20, +0.02). So where localization is certified, it is accurate
to ~0.1–0.4 nats ≈ 5–20 % in horizon — better than attempt 1's reported 10–30 %.

*Caveat, stated honestly:* Theorem 6 gives "at least one" sign change. "Exactly one" is
VERIFIED-NUMERICALLY only (50/50). The natural route to an upper bound on the number of
sign changes — the variation-diminishing property of a Pólya-frequency kernel — is
**blocked**, because N is not log-concave (Lemma 2(vi)). So the theory cannot currently
exclude *spurious extra* flips in A that have no counterpart in θ; none were observed.

---

## 7. Sharpness — how severe and how common is masking? (direction (b))

**(a) Masking is universal below an explicit width.** By construction δ\*(θ_in, Θ) > 0 for
all slope pairs (table in §5.1): *every* sandwiched band narrower than δ\* is masked. The
phenomenon is not a boundary case — it is what happens to all sufficiently narrow bands.

**(b) It is an open set, not a measure-zero pathology.** The masking condition
"F(L) ≥ 0 for all probes L in the band" is a family of non-strict inequalities on a
continuous parameter family, and strict masking is open. Directly verified: at
(θ_in, Θ, δ) = (0.3, 0.6, 1.4), **27 of 27 perturbations** with δθ_in = ±0.05,
δΘ = ±0.1, δδ = ±0.15 remain masked.

**(c) It is not an artifact of the piecewise-constant construction.** Replacing the sharp
band corners with logistic ramps of width 0.1 / 0.3 / 0.6 nats moves δ\* from 1.96 to
2.01 / 2.27 / 2.66 — smoothing makes masking **worse**, not better. Realistic (smooth)
spectra are therefore *more* susceptible than the idealized construction.

**(d) It occupies 28 % of attempt 1's own plausible parameter box.**
`attempt2_step7_parameter_sweep.py` sweeps the full model over
κ_f ∈ {0.15…0.65}, τ_f ∈ {125, 250, 500}, τ_G ∈ {10, 20, 40}, κ_v ∈ {0.5, 1, 2},
τ_m ∈ {2, 5} (324 stable configurations, 314 with the full three-root structure,
628 interior bands):

| quantity | value |
|---|---|
| configurations with ≥ 1 masked band | **88 / 314 = 28.0 %** |
| momentum bands masked | **88 / 314 = 28.0 %** |
| reversal bands masked | **0 / 314 = 0 %** |
| Theorem 4 agrees with the true A-sign | 624 / 628 = 99.4 % (all 4 disagreements conservative) |
| widest masked band | 2.07 nats |
| narrowest visible band | 1.56 nats |

Masking rate by parameter:

| κ_f | 0.15 | 0.25 | 0.35 | 0.45 | 0.55 | 0.65 |
|---|---|---|---|---|---|---|
| masked | 87 % | 57 % | 26 % | 9 % | 0 % | 0 % |

| κ_v | 0.5 | 1.0 | 2.0 |
|---|---|---|---|
| masked | 13 % | 26 % | 46 % |

| τ_G | 10 | 20 | 40 |
|---|---|---|---|
| masked | 20 % | 27 % | 37 % |

(τ_f and τ_m have weak effects: 33/29/22 % and 28/28 %.)

**Interpretation — this is the honest damage report.**

1. The band that gets masked in the *full* model is the **momentum band** — the theory's
   headline object, the one whose existence attempt 1's Proposition 5 gates — not the
   short-reversal band of the original counterexample. So the T4-A counterexample is
   atypical of the failure mode it exposes: the generic failure in this model class hits
   momentum, not reversal.
2. The masking region is exactly where attempt 1's momentum-band existence threshold
   [its eq. (5.2), κ_f-vs-βτ_G] is marginal: small κ_f, large κ_v, large τ_G. Attempt 1
   noticed the symptom ("visibility requires κ_f ≳ 0.3 at these separations", its §7.6)
   and flagged that its (5.2) is not sufficient for visibility in A. That flag is
   confirmed and quantified: **there are two distinct thresholds** — attempt 1's (5.2)
   for the momentum band to *exist in the spectrum*, and Theorem 4 / (5.1) above for it
   to be *visible in A* — and the second is strictly stronger.
3. Consequently attempt 1's Main Result (§6) must carry the extra hypothesis. Its stated
   proviso ("PROVIDED the localization principle applies") is now a checkable condition
   rather than a placeholder, but it is *not* automatic in the empirically relevant range.

**(e) Does it threaten the applied conclusions?** Partially, and specifically:

| attempt-1 claim | status after this attempt |
|---|---|
| Lemma 1, P1 (sign law, white-noise invariance) | reproved and generalized (Cor 3.1–3.2); no localization needed |
| Prop 2 (scale-free no-go, dimensional obstruction) | strengthened (Cor 3.3: any monotone spectrum); unaffected |
| Prop 3 (h₁\* ≈ τ_m, first flip) | **safe unconditionally** (Theorem 6, single crossing) |
| Ordering II classification sign(τ_m − τ_G) | **safe unconditionally** (Theorem 6) |
| Prop 4 (no exact multi-horizon efficiency) | unaffected (a statement about S, not A) |
| band-signs of θ (attempt 1 §4.2, §5.2), stability, factor monotonicities | unaffected (statements about θ) |
| long-reversal flip h₃\* | safe in every configuration tested (outermost band, one-sided argument) |
| **momentum band visible in A at [h₂\*, h₃\*]** | **conditional**: needs Theorem 4; fails on 28 % of the plausible box, systematically at low κ_f |
| Prop 5 threshold (attempt 1 eq. 5.2) as a criterion for a *measurable* momentum band | **insufficient**; must be conjoined with (5.1)/Theorem 4 |
| flip-horizon formulas (attempt 1 eqs. 4.1, 5.3) as statements about θ-roots | unaffected |
| the same formulas as statements about A-zeros | valid where Theorem 4 certifies; then accurate to 0.1–0.4 nats |

---

## 8. What is *not* claimed

- Theorem 4 is sufficient, not necessary. A precise necessary-and-sufficient criterion is
  the tautology sign(∫S′N) — no useful sharpening was found.
- Theorem 6 gives at least one crossing; "exactly one" is numerical only, and the
  Pólya-frequency route to an upper bound on the crossing count is blocked (Lemma 2(vi)).
- The δ\* table is computed for the canonical three-band profile with *semi-infinite*
  neighbours (worst case). Finite neighbouring bands are easier; no attempt was made to
  quantify how much easier.
- Nothing here addresses attempt 1's R2–R5 (zero counts, exogenous feedback parameters,
  linear-Gaussian closure, the imposed β = (1−γ)/2 balance).
- The 28 % figure is a property of the specific grid and box chosen; it is a
  representative order of magnitude, not a measure.

---

## 9. Two numerical corrections to attempt 1 [VERIFIED-NUMERICALLY]

1. **The "A_flips: []" entries in the §7.6 sweep are a reporting artifact.** Attempt 1's
   `sign_flips` treats |A| < 10^{−6}·max|A| as zero. Because |A| grows like ℓ^{1+θ}, the
   maximum over its grid (ℓ ≤ 2·10⁴) is 7 orders larger than |A| near the short-horizon
   flip. For the config κ_f = 0.2, τ_f = 250, τ_G = 15: max|A| = 2229, |A| at the flip
   ℓ ≈ 0.35 is 3.7·10^{−4}, ratio 1.67·10^{−7} < 10^{−6} — floored to zero and the flip
   suppressed. Recomputing with (2.3) gives a genuine sign change at ℓ = 0.352. This
   affects **all twelve** sweep rows — the short-horizon flip at ℓ ≈ 0.26–0.37 is missing
   from every published list — and in four of them it is the difference between "no flips"
   and one flip. **The masking conclusions are unaffected**: independent recomputation
   confirms masking in exactly the five bands of §4.1. But the sweep's flip *counts* as
   published understate the truth by one everywhere, and its interior-flip horizons differ
   from the finer recomputation by up to ~10 % (e.g. κ_f = 0.2, τ_f = 500, τ_G = 15:
   published [243.7, 398.3] vs recomputed [222.6, 435.2]).
2. **T3b's second flip at ℓ ≈ 17803 is confirmed spurious.** The verification report of
   2026-08-02 flagged it as a grid-edge artifact; independent recomputation via (2.3) on
   ℓ ∈ [0.02, 10⁶] finds exactly one flip (40.6). Confirmed.

---

## 10. Literature positioning [to be adversarially checked — no search was run this session]

- The identity A(ℓ) = ℓ[v(2ℓ) − v(ℓ)] with v = V(ℓ)/ℓ is the variance-ratio statistic
  (Lo–MacKinlay 1988); "the variance ratio is a weighted spectral average" is standard
  (Cochrane 1988). The step taken here — differentiating the mollification so that the
  kernel acts on **S′** and becomes **positive** — is elementary and may well be folklore,
  but I have not found it stated, and I did not find it used to control sign structure.
  A verification pass should check the variance-ratio and long-memory-testing literature
  before any novelty is claimed for Theorem 1.
- The general problem "transfer of local regular-variation behaviour through a kernel
  transform" is classical Tauberian theory (Wiener; Drasin–Shea 1976; Bingham–Goldie–
  Teugels, *Regular Variation*, ch. 4–5; Matuszewska–Orlicz indices). The classical
  obstruction there is **zeros of the kernel's Mellin transform**, and here the Mellin
  transform is M(θ) = (2^{1+θ} − 2)C_{1+θ}, whose unique zero on (−1,1) is at θ = 0 —
  exactly the point where the sign flips. So the classical machinery is silent precisely
  at the point of interest, which is a reasonable explanation for why the localization
  step had no off-the-shelf answer. Also, the classical results are asymptotic (ω → 0 or
  ∞); the question here is a *finite-band* sign transfer, which is a different and more
  quantitative object.
- Hypothesis (H3) (bounded outward chord slope, Θ_env < 1) is the statement that the
  Matuszewska–Orlicz indices of S off the band lie in (−1,1) — i.e. S is O-regularly
  varying with indices strictly inside the range where A converges. That is the natural
  home for this hypothesis and should be cited as such.

---

## 11. Honest self-assessment

**Proven and self-contained:** Theorem 1 and Lemma 2 (exact, elementary, validated to
5·10^{−5} against independent oscillatory quadrature and to 10^{−9} against attempt 1's
closed form); Corollaries 3.1–3.3 and Proposition 3.4; Theorem 4 and Corollary 4.1;
Theorem 5 and Corollaries 5.1–5.2; Theorem 6.

**Numerically established, not proven:** the δ\*(θ_in, Θ) table and the ×1.15–2.1 sharpness
of Theorem 5; the exact discrimination of Theorem 4 (748 tests, 0 sufficiency violations);
"exactly one crossing" in the single-crossing case; the 28 % parameter-box figure; the
0.1–0.4-nat accuracy of certified localization.

**What R1 asked for, and what it got.** R1 asked for a lemma of the form "each zero of θ
produces a zero of A within distance C(s)/σ, provided band width × band strength ≳
neighbouring strength × kernel leakage". Theorem 4 gives the criterion; Corollary 4.1
gives the localization ("within the two adjacent bands"); Theorem 5 / (5.3) give the
width-vs-strength inequality with explicit constants; §5.1 shows the inequality is sharp
to a small factor; and §7 shows the hypothesis is *necessary* — it fails on an open,
plausible, 28 %-sized region. I consider R1 **closed as a conditional lemma and quantified
as a limitation**, and *not* closed in the sense attempt 1 originally wanted (an
unconditional local-to-global principle), because no such principle is true.

**The residue.** (i) A necessary-and-sufficient computable criterion. (ii) An upper bound
on the number of A-crossings (blocked by the failure of log-concavity — is there a weaker
total-positivity property of N that suffices?). (iii) Theorem 5's factor-6 looseness at
Θ ≳ 0.7, and its inability to certify spiky-θ spectra (§5.2) — the right fix is presumably
to replace sup|θ| off the band by a weighted L¹ norm of θ, which is R_out, which is
Theorem 4; whether an intermediate *geometric* criterion exists is open. (iv) Everything
in attempt 1's R2–R6.
