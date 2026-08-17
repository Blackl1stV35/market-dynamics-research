# Problem 4, Attempt 12 — the spectral threshold: U_F's sharp Hermite-decay law, the heavy-or-divisible dichotomy, and the pole-absorption obstruction

**Date:** 2026-08-17. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in attempts 1–11.
Code (all new this round, in `research/problem4_kyle_back/`): `a12_hermite_decay.py`
(seven experiments E1–E7: exact Fourier closed form; two independent computations of U_F's
Hermite spectrum; the rate adjudication root-exponential-vs-geometric on two parameter
families; the threshold mechanism and the pole-absorption witness pair; the diagonal Mehler
identity and the strip growth bound; the Krawtchouk/tree bridge; the V₀-divisible spectral
signature → `a12_hermite_decay_out.txt`).

**Task, as set for this round.** Attempt 11's verifier #2 (`attempt11_verification2.md` §7,
"item 6 — further leverage") reported, as an explicitly PARTIAL observation, that the staged
family's multiplicative boundary weight

> `U_F(x) = −(2/b)(1/V₀(x) − 1)`,  `V₀(x) = v₀(1 + η cos kx)`,  `0 < η < 1`,

— the bounded, periodic, non-constant function whose multiplication-out-of-finite-chaos
property is the engine of both Theorem C (attempt 10) and Theorem E.4 (attempt 11) — is
real-analytic with complex singularities at a positive distance `δ(η,k)` from the real
axis, and that "its Fourier — hence also its Hermite-in-`B_{t1}` — coefficients decay
**geometrically**, `|g_k| ≲ e^{−kδ}`", flagging this as "the natural quantitative handle
for the decaying-chaos-tail extension attempt 10 itself already flagged as unattempted"
(attempt 10, Remark R4). The brief: make the decay claim fully precise and prove it with
the actual rate for this specific `U_F`; work out how the rate propagates through the
kernel's recursive structure and whether a contraction/summability argument closes (and
under what condition vs. `Θ, L₁`); give an honest verdict on whether this closes, partially
closes, or newly obstructs the infinite-chaos sector; cross-check numerically against the
thread's own machinery; search the literature.

---

## 0. Summary of results

**Verdict in one paragraph.** The lead's core intuition — analyticity of `U_F` gives a
strong quantitative handle — is real, and this round extracts everything it contains. But
its specific rate claim is **wrong and is corrected here** (Proposition H.2: the Hermite
decay is **root-exponential**, `|a_n| ≍ n^{−1/4} e^{−γ√n}` with the exact constant
`γ = arccosh(1/η)/(k√t1)`, not geometric — geometric Hermite decay is *impossible* for any
function with a finite-distance complex singularity); the hoped-for decay-rate-conditional
closure of the infinite-chaos sector is **provably impossible in its natural form**
(Theorem H.9: an explicit nonzero witness pair — the "pole-absorption family" — satisfies
every decay-rate constraint, at every rate, however fast); and what the mechanism actually
delivers at its sharp threshold is a genuinely new **partial result** (Theorem H.7, the
heavy-or-divisible dichotomy): every hypothetical kernel element beyond τ\* either has
stage-1 chaos tails decaying **no faster (in limsup rate) than U_F's own spectrum** — which
is exactly the task's conjectured spectral lower bound — or its boundary trace `e(t1)` is
**divisible by `V₀(B_{t1})`** in a precise fiberwise-analytic sense. The dichotomy strictly
generalises Theorem C (which becomes its polynomial special case, with a new, independent
second proof), mirrors to the adjoint side (Corollary H.8), and re-partitions the open
sector into two structurally characterised subsectors, in neither of which any candidate
object exists anywhere in this thread. **OP-A remains open.**

Item by item:

1. **(Proposition H.1 — exact Fourier expansion of `U_F`; PROVEN.)** In closed form:
   `U_F(x) = A₀ + Σ_{m≥1} A_m cos(mkx)` with `A_m = −(4/(b v₀ s))(−r)^m`,
   `s := √(1−η²)`, `r := (1−s)/η ∈ (0,1)` — and `r = e^{−kδ}` **exactly**, where
   `δ = arccosh(1/η)/k` is the height of `V₀`'s complex zeros. So the Fourier half of
   verifier 2's observation is exactly right, with an explicit geometric ratio (numerically
   confirmed to 1.4e−16, E1).

2. **(Proposition H.2 — the sharp Hermite law; PROVEN, and a CORRECTION.)** The Hermite
   coefficients `a_n` of `U_F(B_{t1})` (normalized probabilists' basis in
   `B_{t1}/√t1`) satisfy, for even `n` (odd vanish):
   > `|a_n| ≤ C(family) · n^{−1/4} e^{−γ√n}`,  **`γ = arccosh(1/η)/(k√t1)`**,
   with explicit `C`, and the rate is **exactly sharp**:
   `limsup_n n^{−1/2} log|a_n| = −γ`. The "hence also Hermite" transfer in verifier 2's
   observation degrades the rate from geometric-in-Fourier-mode to root-exponential-in-
   Hermite-degree, because Hermite degree `n` is resolved by frequencies `~√n`, not `~n`.
   Geometric Hermite decay would force `U_F` to be entire (Lemma H.4), which its poles
   forbid. Numerics: fitted slope vs `−γ` agrees to **1.2%** (reference family) and
   **0.46%** (second family); the geometric hypothesis fails the curvature and
   windowed-slope tests decisively (E3). This corrects the PARTIAL observation *as stated*
   while vindicating its substance. Consistent with the classical Hille/Boyd theory and
   the recent sharp treatment (arXiv:2312.07940), independently re-derived here in the
   exact normalization this thread uses.

3. **(Lemmas H.3–H.5 — the analytic machinery, self-contained; PROVEN.)** A growth bound
   for normalized Hermite polynomials in horizontal strips,
   `|ĥ_n(x+iy)| ≤ C(y)(1+n)^{1/4} e^{x²/4} e^{|y|√n}`, proved from the **diagonal Mehler
   identity** `Σ_n s^n|ĥ_n(x+iy)|² = (1−s²)^{−1/2} exp[x²s/(1+s) + y²s/(1−s)]` (itself
   proved from Mehler's formula by analytic continuation, and numerically verified to
   1e−10, E5). Consequences: chaos tails `≤ Ce^{−λ√n}` ⟹ every bridge-fiber extends
   analytically to the strip `|Im ζ| < λ`; and a multiplicative identity `G = gF` with `g`
   meromorphic forces the fibers of `F` to vanish at `g`'s poles inside the strip.

4. **(Lemma H.6 — rate-preserving propagation; PROVEN.)** Through the stage-1 dynamics
   (constant coefficients `(a,b,θ)`), the chaos-graded maps `(d,s) ↦ e(t1), δ_Y(t1)`
   preserve the `e^{−λ√n}` rate class exactly — only constants (explicit in
   `a, b, θ, t1`, hence in `Θ, L₁`) inflate. **The task's anticipated "condition on the
   decay rate vs Θ, L₁" does not arise**: the propagation step is unconditionally
   rate-preserving, and the only threshold anywhere in the problem is the comparison of
   the element's own rate `λ` with the boundary weight's `γ` — for attempt 7's own
   family (`Θ=2, L₁=4`, horizon `T = 3.2 > τ*`), `γ = 1.0265`.

5. **(Theorem H.7 — the heavy-or-divisible dichotomy; PROVEN. The round's positive
   result.)** For the staged family at **any** horizon (including `T > τ*`): every
   primal kernel element `y ∈ 𝒦₀` satisfies exactly one of
   - **(a) spectrally heavy:** its stage-1 `(d,s)` chaos tails decay no faster, in
     limsup rate, than `e^{−γ√n}` — i.e. **no faster than `U_F`'s own Hermite spectrum**
     (this is precisely the task's conjectured "kernel spectrum lower bound tied to
     `U_F`'s decay", now a theorem *on this branch of the dichotomy*); or
   - **(b) boundary-divisible:** `e(t1) = V₀(B_{t1})·X̃` with `X̃ ∈ L²` whose every
     bridge-fiber is analytic in the strip `|Im ζ| < λ` and `e(t1)`'s fibers vanish on
     the entire pole lattice of `U_F` — the boundary trace **absorbs the poles**.
   Corollary: Theorem C is the special case "finite chaos ⟹ rate ∞ ⟹ branch (b) with
   polynomial fibers ⟹ fibers vanish on an infinite set ⟹ ≡ 0", giving an independent
   second proof of C's Step 3 by the Mehler/strip machinery (a cross-validation of the
   twice-verified original). **Corollary H.8:** the identical dichotomy for
   `𝒜₄`-adjoint kernel elements (Theorem E.4's class), with `q₁(t1)` in place of
   `e(t1)` and weight `−U_F`.

6. **(Theorem H.9 — the pole-absorption obstruction; PROVEN. The round's negative
   result, equally load-bearing.)** The explicit nonzero pair
   > `X = V₀(B_{t1})`, `U_F(B_{t1})·X = −(2/b)(1 − V₀(B_{t1}))`
   has **both** sides of **superexponentially** decaying chaos (single-frequency:
   `≍ ξ^n/√n!`, far below every geometric rate), and more generally the whole "V₀-ideal"
   `{V₀(B_{t1})·Q(B_{t1}) : Q polynomial}` sits inside branch (b) with superexponential
   tails. Consequently **no decay-rate condition on the boundary pair, at any rate
   however fast, is self-contradictory**: the multiplication-by-`U_F` mechanism — the
   entire engine of Theorems C and E.4 — cannot exclude *any* chaos class beyond the
   polynomials. The ambitious program in this round's brief (a contraction/fixed-point
   closure of the full infinite-chaos sector conditional on a decay rate vs `Θ, L₁`) is
   **provably impossible in its natural form**, and the failure point is precisely
   located: not the propagation step (H.6 — rate-preserving, unconditional), not a rate
   comparison, but the boundary multiplication step, whose kernel-compatible family is
   exactly the V₀-divisible sector. After the substitution `X = V₀·X̃`, the boundary
   weight becomes the **entire** function `−(2/b)(1−V₀)`: the singular structure is
   consumed, and any further progress on branch (b) must come from the stage-1
   *dynamics* (the fixed-point structure), which the multiplication mechanism does not
   see. **This is a proof-strategy obstruction, not a multiplicity construction**: no
   kernel element is built here (the witness pair satisfies the boundary format, not the
   full system), exactly parallel to attempt 7's "kills the architecture, not the
   statement."

7. **(Numerics — NUMERICAL, all seven experiments in one committed script.)**
   (E1) closed-form Fourier vs FFT: 1.6e−7 relative above the noise floor, `r = e^{−kδ}`
   to 6 digits. (E2) two genuinely independent computations of the Hermite spectrum
   (exact mode-sum vs trapezoid quadrature of the weighted integrand): agree to 1.7e−9
   (reference family); odd coefficients vanish to 3.6e−15. (E3) rate adjudication on two
   parameter families: fitted `√n`-slope = `−γ` to 1.2% / 0.46%; the geometric
   alternative shows the predicted curvature signature and its windowed apparent slopes
   shrink by 1.59×/2.11× between early and late windows (root-exponential predicts
   1.84×; geometric predicts 1.00×). (E4) threshold mechanism: a non-divisible product
   `U_F·cos(0.4kx)` decays at the same `γ`-law (slope to 3.8%/2.4%); the pole-absorption
   pair decays superexponentially (closed-form `log|a_100| = −129` vs the `γ`-law's
   `−11`). (E5) the diagonal Mehler identity verified to 1e−10 at three `(s,z)`; the
   strip bound's normalized sup *decays* with `n` (the envelope `e^{|y|√n}` is exact-rate
   but conservative in prefactor). (E6) the Krawtchouk/Walsh-degree spectrum of
   `U_F(B_leaf)` on a depth-64 tree follows the same `γ`-law (slopes to 7.3%/1.9%,
   scatter from the same lattice beating as the continuum). (E7) the V₀-divisible
   spectral signature: a divisible boundary trace with slowly-varying analytic factor
   carries ≈ **3.6e−2** of its mass outside chaos degree 0, versus the measured
   near-kernel direction's committed **3.5e−6** (attempt 10 §5) — the measured
   near-degeneracy is four orders of magnitude away from the *divisible* kernel shape,
   and (being finite-degree-like) is excluded from the *heavy* shape too: consistent
   with, and sharpening, rounds 9–11's "no kernel forming" reading.

8. **(Literature — checked, nothing pre-empts.)** Hille's classical strip theory for
   Hermite expansions and Boyd (J. Comput. Phys. 54, 1984) establish root-exponential
   decay `e^{−ρ√(2n)}` (physicists' normalization) governed by the singularity's height;
   the recent sharp treatment (arXiv:2312.07940) matches; the dictionary to this
   thread's probabilists'/variance-`t1` normalization gives exactly `e^{−γ√n}`. The
   BSDE-chaos literature (Briand–Labart, Ann. Appl. Probab. 24, 2014 and follow-ups)
   uses chaos expansions for *numerics* (truncation error bounds), not as a rigidity
   mechanism; nothing found supplies or pre-empts H.7/H.9.

**Nothing in attempts 1–11 or their verifications is refuted.** Verifier 2's observation
is corrected in rate but vindicated in substance; Theorems C/E.4 are strictly extended;
rounds 9–11's numerical lean is quantitatively sharpened. **OP-A remains open** — §9 for
the honest account of exactly what moved.

---

## 1. Setup and the lead

Standing objects as in attempts 7–11 (`(F)+(B−)+(B+)` at the `N = 2` symmetric freeze;
`𝒦₀` = kernel elements; the staged family of attempt 7 Lemma 5.1 with constants
`(a,b,θ) = (2,4,1)`, `k = 1.4`, `v₀ = 10⁻²`, `η = 0.3`, `τ₂ = T − t1 = 1.5`; Markov field
blow-up at `τ* ≈ 3.07`; Theorem R.1's reduction of `𝒦₀` to the stage-1 problem with
boundary `δ_Y(t1) = U_F(B_{t1})·e(t1)`, `σ_Y(t1) = 0`; Theorem C and Theorem E.4's
finite-chaos exclusions on the primal and adjoint sides).

Conventions for this round. `Z := B_{t1}/√t1` (standard Gaussian); `ĥ_n := He_n/√n!`
(normalized probabilists' Hermite polynomials, orthonormal in `L²(γ)`,
`γ = N(0,1)`); the *Hermite coefficients* of a variable `W ∈ L²(σ(B_{t1}))` are
`a_n(W) := 𝔼[W ĥ_n(Z)]`. For `X ∈ L²(ℱ_{t1})`, its *bridge-fiber decomposition*
(attempt 10 Lemma C.2, twice adversarially verified) is `X = Σ_j F_j(B_{t1})Ξ_j` with
`F_j(B_{t1}) = 𝔼[XΞ_j | B_{t1}]`, `{Ξ_j}` an orthonormal basis of the bridge σ-field of
definite chaos degree `deg_j`; the chaos degree of `ĥ_i(Z)Ξ_j` is exactly `i + deg_j`,
so `‖π_n X‖² = Σ_{i+deg_j=n} |a_i^{(j)}|²` where `a_i^{(j)}` are `F_j`'s Hermite
coefficients. Multiplication by a bounded `σ(B_{t1})`-measurable `g` acts fiberwise:
the fibers of `gX` are `gF_j` (round-10-verified).

**The lead, verbatim scope.** Verifier 2's §7: real-analyticity + periodicity of `U_F`
⟹ "Fourier — hence also Hermite-in-`B_{t1}` — coefficients decay geometrically". The
Fourier half is exactly right (§2 makes it exact). The Hermite half is where the rate
changes (§4), and the intended application is where the obstruction lives (§7).

---

## 2. Proposition H.1 — the exact Fourier expansion of U_F

**Proposition H.1 (PROVEN).** Let `0 < η < 1`, `s := √(1−η²)`, `r := (1−s)/η`. Then
`r ∈ (0,1)`, and for all real `θ`:

> `1/(1 + η cos θ) = (1/s)[1 + 2 Σ_{m≥1} (−r)^m cos mθ]`,

hence

> `U_F(x) = A₀ + Σ_{m≥1} A_m cos(mkx)`,
> `A₀ = −(2/b)(1/(v₀ s) − 1)`,  `A_m = −(4/(b v₀ s))(−r)^m  (m ≥ 1)`.

Moreover the complex zeros of `1 + η cos kz` are exactly the simple zeros

> `z_{j}^{±} = (2j+1)π/k ± iδ`,  `j ∈ ℤ`,  **`δ := arccosh(1/η)/k`**,

and the Fourier ratio satisfies **`r = e^{−kδ}` identically** — the geometric Fourier
decay rate *is* the strip width, with no slack.

*Proof.* `η = 2r/(1+r²)` has the unique root `r = (1−s)/η ∈ (0,1)` (the quadratic
`r² − (2/η)r + 1 = 0`; the product of its roots is 1, and `(1−s)/η < 1 ⟺ 1−η² < (1... )`
— directly: `(1−s)/η < 1 ⟺ 1−s < η ⟺ (1−η)(1−...)` — since `s > 1−η` for `η ∈ (0,1)`,
as `s² − (1−η)² = (1−η)(1+η) − (1−η)² = 2η(1−η) > 0`). Then

`1 + η cos θ = (1 + r² + 2r cos θ)/(1+r²) = (1+re^{iθ})(1+re^{−iθ})/(1+r²)`,

and expanding the two geometric series and multiplying,
`1/[(1+re^{iθ})(1+re^{−iθ})] = Σ_{m∈ℤ} (−r)^{|m|} e^{imθ}/(1−r²)`. Since
`(1−r²)/(1+r²) = s` (direct computation from `η = 2r/(1+r²)`), the display follows;
`U_F = −(2/b)[(1/v₀)(1/(1+η cos kx)) − 1]` gives the coefficients. Zeros: `cos w = −1/η`
with `w = u+iv` requires `sin u sinh v = 0` and `cos u cosh v = −1/η`; `v = 0` is
impossible (`|cos u| ≤ 1 < 1/η`), so `sin u = 0`, `u = lπ`, and `(−1)^l cosh v = −1/η`
forces `l` odd, `cosh v = 1/η`, `v = ±arccosh(1/η)`. Simplicity: the derivative
`−ηk sin kz` at these points equals `∓iηk sinh(arccosh(1/η)) ≠ 0`. Finally
`e^{−arccosh(1/η)} = 1/η − √(1/η² − 1) = (1−s)/η = r`. ∎

*(E1 confirms the closed form against an FFT to 1.6e−7 relative above the noise floor and
`r = e^{−kδ}` to 6 digits on both test families.)*

---

## 3. The analytic machinery: Mehler growth bound, strip analyticity, pole forcing

Everything in this section is one-dimensional Gaussian analysis, self-contained modulo
Mehler's formula (textbook; also verified numerically to 1e−10 in E5).

**Lemma H.3 (strip growth of normalized Hermite polynomials — PROVEN).**
(i) *(Diagonal Mehler identity.)* For `0 < s < 1` and `z = x + iy`:

> `Σ_{n≥0} s^n |ĥ_n(z)|² = (1−s²)^{−1/2} · exp[ x²s/(1+s) + y²s/(1−s) ]`.

(ii) *(Growth bound.)* For every `y ≠ 0` there is `C(y) < ∞` (explicit below) with

> `|ĥ_n(x+iy)| ≤ C(y) (1+n)^{1/4} e^{x²/4} e^{|y|√n}`  for all `n ≥ 0, x ∈ ℝ`.

*Proof.* (i) Mehler's formula for the probabilists' orthonormal system reads, for real
`u, v`:
`Σ_n s^n ĥ_n(u)ĥ_n(v) = (1−s²)^{−1/2} exp[ −(s²(u²+v²) − 2suv)/(2(1−s²)) ]`.
Both sides are entire in `(u,v)` for fixed `s < 1`: the right side manifestly; the left
because, by the Cauchy bound on the generating function `e^{tz−t²/2} = Σ t^nHe_n(z)/n!`
with `|t| = √n`, `|ĥ_n(z)| ≤ (c n)^{1/4} e^{√n|z|}` for an absolute constant, so the
series converges locally uniformly on `ℂ²`. Two entire functions agreeing on `ℝ²` agree
identically (identity theorem in each variable). Substituting `u = z`, `v = z̄` and using
`ĥ_n(z̄) = \overline{ĥ_n(z)}` (real coefficients) gives the left side
`Σ s^n|ĥ_n(z)|²`; for the right side, `z² + z̄² = 2(x² − y²)` and `zz̄ = x² + y²` reduce
the exponent to `[s(x²+y²) − s²(x²−y²)]/(1−s²) = x²s/(1+s) + y²s/(1−s)`.

(ii) From (i), for every `s ∈ (0,1)` and every `n`:
`|ĥ_n(z)|² ≤ s^{−n} (1−s²)^{−1/2} e^{x²/2} e^{y²s/(1−s)}` (using `s/(1+s) ≤ 1/2`).
**Case `n ≥ 4y²`:** choose `s = 1−u`, `u := |y|/√n ≤ 1/2`. Then
`s^{−n} = e^{n log(1/(1−u))} ≤ e^{n(u+u²)} = e^{|y|√n + y²}` (valid for `u ≤ 1/2`),
`y²s/(1−s) ≤ y²/u = |y|√n`, and `(1−s²)^{−1/2} ≤ u^{−1/2} = (√n/|y|)^{1/2}`. Hence
`|ĥ_n(z)| ≤ e^{y²/2} |y|^{−1/4} n^{1/8} e^{x²/4} e^{|y|√n}`.
**Case `n < 4y²`:** finitely many `n`; the crude bound above gives
`|ĥ_n(z)| ≤ (cn)^{1/4} e^{√n(|x|+|y|)} ≤ (cn)^{1/4} e^{n} e^{x²/4} e^{|y|√n}` (using
`√n|x| ≤ x²/4 + n`), and `e^n ≤ e^{4y²}` is absorbed into `C(y)`. ∎

*(E5 verifies (i) to 1e−10 at three `(s, z)` and confirms (ii)'s envelope: the
normalized sup over `x` in fact decays slowly with `n` — the `e^{|y|√n}` rate is exact,
the prefactor conservative.)*

**Lemma H.4 (tail decay ⟹ strip analyticity, boundary identification, pole forcing —
PROVEN).** Let `F ∈ L²(γ)` with `sup_n |a_n(F)| e^{λ√n} < ∞` for some `λ > 0`. Then:

(i) `F̃(ζ) := Σ_n a_n ĥ_n(ζ)` converges locally uniformly on the strip
`S_λ := {|Im ζ| < λ}` and defines an analytic function there;
(ii) `F̃|_ℝ` is continuous and `F̃ = F` γ-a.e. on `ℝ`;
(iii) if `G ∈ L²(γ)` also has `sup_n |a_n(G)|e^{λ√n} < ∞` and `G = g·F` γ-a.e. for a
function `g` that is continuous on `ℝ` and extends meromorphically to `S_λ` with
(isolated) pole set `P ⊂ S_λ`, then `G̃ = g·F̃` on `S_λ ∖ P`, and **`F̃(p) = 0` at every
simple pole `p ∈ P`**.

*Proof.* (i) On a compact `K ⊂ S_λ` with `y_K := sup_K |Im| < λ` and `x` bounded,
Lemma H.3(ii) gives `|a_nĥ_n| ≤ C_K (1+n)^{1/4} e^{−(λ−y_K)√n}`, summable; a locally
uniform limit of polynomials is analytic. (ii) Partial sums converge to `F` in `L²(γ)`
and locally uniformly on `ℝ` to `F̃`; an a.e.-convergent subsequence identifies
`F̃ = F` a.e.; continuity from uniform convergence on compacts. (iii) `g·F̃` and `G̃`
are both continuous on `ℝ` and agree γ-a.e. (γ has full support), hence agree everywhere
on `ℝ ∖ P`; both are analytic on the connected open set `S_λ ∖ P` (isolated points do
not disconnect a strip) and agree on a set with accumulation points, hence agree on
`S_λ ∖ P` (identity theorem). Near a simple pole `p`, `g(ζ) = c/(ζ−p) + O(1)` with
`c ≠ 0` while `g·F̃ = G̃` stays bounded; multiplying by `(ζ−p)` and letting `ζ → p`
gives `c·F̃(p) = 0`, so `F̃(p) = 0`. ∎

**Lemma H.5 (division — PROVEN).** In the setting of H.4(iii) with
`g(ζ) = U_F(√t1·ζ)` (so `g` is meromorphic on all of `ℂ` with simple poles exactly at
the lattice `Λ := {(2j+1)π/(k√t1) ± iγ : j ∈ ℤ}`, `γ := δ/√t1`, by Proposition H.1),
suppose `λ > γ`. Then `F̃` vanishes on all of `Λ`, and `F̃/Ṽ` is analytic on `S_λ`,
where `Ṽ(ζ) := V₀(√t1 ζ)` (entire, zeros exactly `Λ`, simple). Consequently
`X := F(Z)` satisfies `X = V₀(B_{t1})·X̃` with `X̃ := X/V₀(B_{t1}) ∈ L²` (as
`V₀ ≥ v₀(1−η) > 0` on `ℝ`) and `X̃`'s continuous version on `ℝ` is the restriction of
the analytic function `F̃/Ṽ`.

*Proof.* All of `Λ` lies at height exactly `γ < λ`, so H.4(iii) applies at every lattice
point. `F̃/Ṽ` is analytic off `Λ`; at each `p ∈ Λ`, `Ṽ` has a simple zero and `F̃(p)=0`,
so the quotient extends analytically. Boundedness of `1/V₀` on `ℝ` gives `X̃ ∈ L²`. ∎

---

## 4. Proposition H.2 — the sharp Hermite-decay law for U_F (the corrected lead)

**Proposition H.2 (PROVEN).** Let `a_n` be the Hermite coefficients of `U_F(B_{t1})`,
and `γ = arccosh(1/η)/(k√t1)`, `ξ₁ := k√t1`. Then:

(i) `a_n = 0` for odd `n`, and for even `n ≥ 2`:
> `a_n = (−1)^{n/2} Σ_{m≥1} A_m e^{−ξ_m²/2} ξ_m^n / √n!`,  `ξ_m := m ξ₁`
(exact; from H.1 and `𝔼[e^{iξZ}ĥ_n(Z)] = e^{−ξ²/2}(iξ)^n/√n!`, the Hermite generating
function).

(ii) **Upper bound (full proof):**
> `|a_n| ≤ (4/(b v₀ s)) · (1 + √(2π)/ξ₁) · e^{γ²/2} · (2πn)^{−1/4} · e^{−γ√n}`.

(iii) **Sharpness:** `limsup_n n^{−1/2} log|a_n| = −γ` exactly.

(iv) **Correction of the lead as stated:** geometric decay is impossible —
`sup_n |a_n| e^{cn} = ∞` for every `c > 0`. Indeed geometric decay implies the
hypothesis of Lemma H.4 for *every* `λ`, making `U_F(√t1·)` entire, contradicting its
poles at height `γ`.

*Proof.* (i) Parity: `U_F` is even; the mode formula is termwise, `|A_m|`-dominated,
absolutely convergent.

(ii) With `ψ(ξ) := −γξ − ξ²/2 + n log ξ` (so the `m`-th term's magnitude is
`(4/(bv₀s)) e^{ψ(ξ_m)}/√n!`, using `r^m = e^{−γ·ξ_m·√t1/√t1} = e^{−γξ_m}` by H.1):
`ψ` is strictly concave with `ψ'' = −n/ξ² − 1 ≤ −1`, so for the maximizer `ξ*`
(`ξ*² + γξ* = n`), `ψ(ξ_m) ≤ ψ(ξ*) − (ξ_m − ξ*)²/2` and

> `Σ_m e^{ψ(ξ_m)} ≤ e^{ψ(ξ*)} Σ_m e^{−(ξ_m−ξ*)²/2} ≤ e^{ψ(ξ*)} (1 + √(2π)/ξ₁)`

(the lattice sum against a unit Gaussian). For `ψ(ξ*)`: from `ξ*² = n − γξ*`,
`−ξ*²/2 − γξ* = −n/2 − γξ*/2`; and
`n log ξ* = (n/2)log(n − γξ*) ≤ (n/2)log n − γξ*/2` (using `log(1−x) ≤ −x`); hence
`ψ(ξ*) ≤ (n/2)log n − n/2 − γξ*`, and `ξ* = √(n + γ²/4) − γ/2 ≥ √n − γ/2` gives
`ψ(ξ*) ≤ (n/2)log n − n/2 − γ√n + γ²/2`. Dividing by
`√n! ≥ (2πn)^{1/4}(n/e)^{n/2}` (Stirling's lower bound) yields the display.

(iii) `≤` is (ii). For `≥`: if `limsup n^{−1/2}log|a_n| < −γ`, pick `λ ∈ (γ, −limsup)`:
then `sup_n |a_n|e^{λ√n} < ∞`, and Lemma H.4(i)–(ii) produce an analytic `F̃` on `S_λ`
agreeing with the real-analytic function `U_F(√t1·)` on `ℝ`. By uniqueness of analytic
continuation, `F̃` coincides on `S_λ ∖ Λ` with the meromorphic continuation
`ζ ↦ U_F(√t1 ζ)`, which blows up at the lattice points at height `γ < λ`; but `F̃` is
analytic (hence locally bounded) there. Contradiction. (iv) is the same argument with
every `λ`. ∎

**Remark H.2′ (what exactly was wrong, and what was right, in the lead).** The Fourier
decay is geometric with ratio exactly `e^{−kδ}` (H.1 — the lead's `|ĝ_k| ≲ e^{−kδ}` is
right, and sharp). The transfer "hence also Hermite" fails *as a rate*: the Hermite
coefficient of degree `n` is dominated by Fourier modes of frequency `ξ ≈ √n` (the
maximizer above), so the geometric penalty `e^{−γξ}` is only ever charged at `ξ ≈ √n`,
giving `e^{−γ√n}`. The observation's *use* — a quantitative handle on the multiplier —
survives with the corrected rate; its hoped-for *strength* does not (§7).

*(E2–E3: two independent computations agree to 1.7e−9; fitted slopes `−1.0390` vs
`−γ = −1.0265` (1.2%) and `−1.3230` vs `−1.3170` (0.46%) on the two families; the
windowed-slope discriminator matches the root-exponential prediction and excludes the
geometric one.)*

---

## 5. Lemma H.6 — rate-preserving propagation through stage 1

Define, for `y ∈ 𝒦₀` with stage-1 data `(d, s)` (attempt 8 class (H4)),
`ε_n := ‖π_n d‖_{ℍ²(0,t1)} + ‖π_n s‖_{ℍ²(0,t1)}`, where `π_n` is the projection onto the
`n`-th chaos of the Wiener space of `(B_u)_{u≤t1}`.

**Lemma H.6 (PROVEN).** On stage 1 (deterministic constants `a ∈ [0,Θ]`, `b ∈ (0,L₁]`,
`θ`, `κ = θ(θ−b)`, `K̄ := e^{|κ|t1}`), for every `n ≥ 1`:

> `sup_{u ≤ t1} ‖π_n e(u)‖_{L²} ≤ K̄ (b/2) ε_{n−1} + K̄ (θb/2) √t1 · ε_n`,
> `‖π_n δ_Y(t1)‖_{L²} ≤ ε_{n−1} + a√t1 ε_n + 2a t1 · sup_{u≤t1}‖π_n e(u)‖`,

and consequently, for every `λ > 0`,

> `sup_n ε_n e^{λ√n} < ∞ ⟹ sup_n ‖π_n e(t1)‖ e^{λ√n} < ∞` and
> `sup_n ‖π_n δ_Y(t1)‖ e^{λ√n} < ∞`,

with constants explicit in `(a, b, θ, t1)` — the rate `λ` itself is preserved exactly.
The same holds fiberwise: each bridge-fiber `F_j` of `e(t1)` (resp. `δ_Y(t1)`)
satisfies `|a_i^{(j)}| ≤ ‖π_{i+deg_j} e(t1)‖ ≤ C e^{−λ√i}` uniformly in `j`.

*Proof.* The variation-of-constants formula (attempt 10, Theorem C Step 2; constants
`K(u,t) = e^{−κ(t−u)} ≤ K̄`):
`e_u = ∫₀^u K(v,u)(b/2) d_v dB_v − ∫₀^u K(v,u)(θb/2) s_v dv`. The graded refinement of
Lemma C.1 (visible in its proof: the Itô integral of an adapted chaos-`n` process with
deterministic kernel lands in chaos `n+1` *with the same multiple-integral kernels*, so
projections commute: `π_{n}∫ f h dB = ∫ f (π_{n−1}h) dB`, `π_n ∫ f h du = ∫ f (π_n h) du`)
plus the Itô isometry and Cauchy–Schwarz give the first display. The second is the same
applied to `δ_Y(t1) = δ_Y(0) − ∫₀^{t1} a(s − 2e) du + ∫₀^{t1} d dB` (`δ_Y(0)` is
deterministic, contributing only to `n = 0`). Rate preservation: `ε_{n−1} ≤
(sup_m ε_m e^{λ√m}) e^{−λ√(n−1)} ≤ e^{λ} (sup…) e^{−λ√n}` since `√n − √(n−1) ≤ 1`.
Fiber inheritance: `|a_i^{(j)}|² ≤ ‖π_{i+deg_j}X‖²` from the orthogonal decomposition,
and `e^{−λ√(i+deg_j)} ≤ e^{−λ√i}`. ∎

**Remark (answer to the task's "condition on `Θ, L₁`").** No condition arises here or
anywhere: propagation is rate-preserving unconditionally, with only constant inflation
(bounded by `e^{|κ|t1}` factors, `|κ| ≤ Θ(Θ+L₁)`). The single threshold in the whole
problem is `λ` vs `γ` at the boundary — and there the mechanism yields *structure*
(§6), not contradiction (§7). For attempt 7's own family at `T = 3.2` (`t1 = 1.7`):
`γ = 1.0265`; at `T ↓ τ* ≈ 3.07` (`t1 ↓ 1.57`): `γ ↑ 1.068`.

---

## 6. Theorem H.7 — the heavy-or-divisible dichotomy (and Theorem C re-derived)

**Theorem H.7 (PROVEN).** Fix a staged family in Theorem C's scope (attempt 7 Lemma 5.1,
periodic non-constant profile `V₀(x) = v₀(1+η cos kx)`, `0 < η < 1`), any stage boundary
`0 < t1 < T`, **any** horizon `T` — including `T > τ*`, where no decoupling field exists
in any class. Let `y ∈ 𝒦₀` with stage-1 tails `ε_n` as in §5, and define its
**spectral rate** `ρ_spec := −limsup_n n^{−1/2} log ε_n ∈ [0, ∞]` (with `ρ_spec := ∞`
if `ε_n = 0` eventually). Then exactly one of:

- **(a) (spectrally heavy)** `ρ_spec ≤ γ`: the chaos tail of `(d,s)` on stage 1 decays
  no faster, in limsup rate, than `U_F`'s own Hermite spectrum (Proposition H.2(iii));
- **(b) (boundary-divisible)** `ρ_spec > γ`: for every `λ ∈ (γ, ρ_spec)`, every
  bridge-fiber of `X := e(t1)` extends analytically to `S_λ` and vanishes on the entire
  pole lattice `Λ` of `U_F(√t1·)`; equivalently

  > `e(t1) = V₀(B_{t1}) · X̃`,  `X̃ ∈ L²(ℱ_{t1})`,

  with every bridge-fiber of `X̃` analytic in `S_λ`; and then automatically
  `δ_Y(t1) = −(2/b)(1 − V₀(B_{t1}))·X̃`.

*Proof.* Suppose `ρ_spec > γ` and fix `λ ∈ (γ, ρ_spec)`; then `ε_n ≤ Ce^{−λ√n}` for all
`n` (definition of limsup; finitely many exceptions absorbed into `C`). By Theorem R.1
(round-9-verified), `y|_{[0,t1]}` solves the stage-1 system with boundary
`δ_Y(t1) = U_F(B_{t1}) e(t1)`, `σ_Y(t1) = 0`. By Lemma H.6, `X := e(t1)` and
`Y' := δ_Y(t1)` have chaos tails `≤ C'e^{−λ√n}`, and every bridge-fiber `F_j` of `X`
and `G_j` of `Y'` satisfies `sup_i |coef_i| e^{λ√i} ≤ C'` uniformly in `j`. The fibers
of `Y' = U_F(B_{t1})X` are `G_j = g·F_j` γ-a.e. with `g := U_F(√t1·)` (bounded,
`σ(B_{t1})`-measurable — the round-10-verified pull-out). `g` is continuous on `ℝ` and
meromorphic on `ℂ` with simple poles exactly `Λ`, all at height `γ < λ`
(Proposition H.1). Lemma H.4(iii) applied fiber-by-fiber forces `F̃_j = 0` on `Λ`;
Lemma H.5 gives the division, fiberwise and in `L²`. The final display is algebra:
`U_F·V₀ = −(2/b)(1−V₀)`. ∎

**Corollary H.7′ (Theorem C re-derived — a second, independent proof of its Step 3;
PROVEN).** If `(d,s)` has finite chaos order on stage 1, then `ε_n = 0` for large `n`,
so `ρ_spec = ∞` and branch (b) holds with *polynomial* fibers (finite Hermite
expansions are entire, and H.4's series is the polynomial itself). A polynomial
vanishing on the infinite set `Λ` is identically zero, so every `F_j ≡ 0`, i.e.
`e(t1) = 0`; then `δ_Y(t1) = 0`, and attempt 2 Theorem A kills stage 1, attempt 8
Theorem 3.1 (with R.1's stage-2 field) kills stage 2 — Theorem C's own Steps 4–5. This
route replaces Lemma C.3's rational-function-limit argument by the Mehler/strip
machinery; the two proofs share only Lemma C.2's tensor decomposition. ∎

**Corollary H.8 (adjoint mirror — PROVEN).** For every `𝒜₄`-adjoint solution on
`[0,T]` with `q₁(0) = q₂(0) = 0`, `p_T = 0` (Theorem E.4's class), define
`ε_n^* := ‖π_n q₂‖_{ℍ²(0,t1)} + ‖π_n P‖_{ℍ²(0,t1)}` and
`ρ_spec^* := −limsup n^{−1/2} log ε_n^*`. Then either `ρ_spec^* ≤ γ`, or
`q₁(t1) = V₀(B_{t1})·(L²-variable with strip-analytic fibers)` and
`p(t1) = +(2/b)(1−V₀(B_{t1}))·(same variable)`.

*Proof.* Theorem E.4's Steps 1–3 (round-11-verified twice) are chaos-hypothesis-free up
to the boundary relation `p(t1) = −U_F(B_{t1}) q₁(t1)`: Step 1's graded estimate is
`‖π_n q₁(u)‖ ≤ a‖π_{n−1}q₂‖_{ℍ²} + (b/2)‖π_{n−1}P‖_{ℍ²}` (driftless (A1), Itô
isometry), and Step 2's is the variation-of-constants analogue for `p(t1)` (constant
`κ`; the `dv`-integral of `q₁` and the `dB`-integral of `P`, exactly as in H.6) — both
rate-preserving with explicit constants. The boundary weight is `−g`; its poles, `Λ`,
and their height are identical. H.4/H.5 run verbatim. ∎

**Remark H.7″ (scope).** As with C and E.4: staged families only (the reduction R.1 is
the door); the Markov-throughout blow-up families of attempt 7 §3/§4.4 remain outside.
Branch (b) is a *structure* theorem, not a vanishing theorem — deliberately: §7 shows
vanishing is not obtainable from this mechanism.

---

## 7. Theorem H.9 — the pole-absorption obstruction

**Theorem H.9 (PROVEN).** Let `ξ₁ = k√t1` and consider

> `X := V₀(B_{t1}) ≠ 0`,  `Y' := U_F(B_{t1})·X = −(2/b)(1 − V₀(B_{t1}))`.

(i) Both `X` and `Y'` are single-frequency variables whose Hermite coefficients satisfy
the **superexponential** law `|a_n| = c·ξ₁^n/√n!` (even `n`; `c = v₀η e^{−ξ₁²/2}` for
`X`, `(2v₀η/b)e^{−ξ₁²/2}` for `Y'`) — faster than `e^{−cn}` for every `c`, hence faster
than every rate the dichotomy can name. More generally, for every polynomial `Q`, the
pair `(V₀(B)Q(B), −(2/b)(1−V₀(B))Q(B))` has the same property.

(ii) Consequently, **no decay-rate hypothesis on the boundary pair
`(e(t1), δ_Y(t1))` alone — at any rate, however fast — is self-contradictory**: the
multiplicative mechanism that proves Theorems C, E.4, and H.7 admits an explicit,
infinite-dimensional family of nonzero pairs compatible with the boundary relation
`δ_Y(t1) = U_F(B_{t1})e(t1)` and with arbitrarily fast two-sided chaos decay. The
finite-chaos arguments survive precisely because polynomials have finitely many zeros
and cannot vanish on the infinite lattice `Λ`; every larger decay class contains the
V₀-ideal, which vanishes on `Λ` by construction.

(iii) Therefore the decay-conditional closure of the infinite-chaos sector contemplated
by this round's brief — "the same mechanism, pushed via a contraction/fixed-point
argument on the full chaos expansion, kills infinite-chaos elements under a condition
on the decay rate relative to `Θ, L₁`" — is **impossible in its natural form**. The
failure point is precisely located: not propagation (H.6 — rate-preserving,
unconditional in `Θ, L₁`), not the rate comparison (H.2/H.7 — sharp at `γ`), but the
boundary multiplication step, whose kernel-compatible sector is exactly branch (b).
And branch (b) cannot be iterated away: after `X = V₀·X̃` the boundary relation reads
`δ_Y(t1) = −(2/b)(1−V₀(B))·X̃` with an **entire**, superexponentially-decaying weight —
the singular structure that powers the mechanism is consumed in one application.

*Proof.* (i) `V₀(B) = v₀ + v₀η cos(ξ₁ Z)` and `cos(ξZ)` has coefficients
`(−1)^{n/2}e^{−ξ²/2}ξ^n/√n!` (even `n`); multiplying by a polynomial `Q(B)` shifts
degrees by `deg Q` and leaves the factorial decay. `X ≠ 0` since `η ≠ 0`. The product
identity `U_F·V₀ = −(2/b)(1−V₀)` is algebra. (ii) and (iii) are direct readings of (i)
against H.7's proof: every step of that proof is used at its full strength by the
witness family, and the conclusion (b) is attained, not improvable. ∎

**Remark H.9′ (what this does and does not say — the honest boundary).** H.9 defeats a
*proof strategy*, not the uniqueness statement: the witness pair satisfies the boundary
format and the decay constraints, but nothing here makes it the boundary trace of an
actual kernel element (that would require solving the full stage-1 fixed point, which
the mechanism does not touch, and which rounds 9–11's numerics — and E7's new signature
comparison — continue to indicate has no nonzero solution). The situation is exactly
parallel to attempt 7's Theorem 5.2 ("the architecture fails; the statement is
unaddressed") one level up: the *chaos-multiplication architecture* provably cannot
close the infinite-chaos sector; whether that sector is empty is untouched. Equally:
the task's conjectured spectral lower bound ("a kernel element's spectrum must decay no
faster than a rate tied to `U_F`'s decay") is **true on branch (a) by definition of the
dichotomy, and provably not provable outright by this mechanism** — the divisible
sector is an irremovable exception clause.

---

## 8. Numerics (NUMERICAL; `a12_hermite_decay.py` → `a12_hermite_decay_out.txt`)

Two parameter families: F1 = the reference staged family at `T = 3.2` (`η = 0.3`,
`k = 1.4`, `t1 = 1.7`, `γ = 1.026539`); F2 = (`η = 0.5`, `k = 1.0`, `t1 = 1.0`,
`γ = 1.316958`) to test that the law tracks `γ` across parameters.

| exp | claim tested | result |
|---|---|---|
| E1 | H.1 closed form; `r = e^{−kδ}` | rel err 1.6e−7 / 6.1e−7 above FFT noise floor; `r` matches to 6 digits, both families |
| E2 | mode-sum vs independent trapezoid quadrature | max rel diff 1.7e−9 (F1), 4.3e−7 (F2, at the e−20-scale tail); odd coefficients ≤ 7.3e−15 |
| E3 | H.2's rate | `√n`-slope `−1.0390` vs `−γ = −1.0265` (**1.21%**); F2: `−1.3230` vs `−1.3170` (**0.46%**); geometric fit shows the predicted curvature (+1.2/+1.8) and its windowed slopes shrink 1.59×/2.11× early→late (root-exp predicts 1.84×, geometric predicts 1.00×) |
| E4(i) | non-divisible product keeps the `γ`-law | `U_F·cos(0.4kx)`: slope dev 3.8% / 2.4% |
| E4(ii) | the pole-absorption pair | quadrature of the literal product `g·V₀` matches the closed form of `−(2/b)(1−V₀)` to 1.2e−9; closed-form `log|a₁₀₀| = −129.2` (F1) vs the `γ`-law's `−11.4` — the witness pair decays 10⁵¹× below the threshold law at `n = 100` |
| E5 | H.3's identity and bound | diagonal Mehler verified to 1e−10 at three `(s,z)`; normalized strip sup decays with `n` (envelope exact-rate, prefactor conservative) |
| E6 | the discrete (tree) shadow of the law | Krawtchouk/Walsh-degree spectrum of `U_F(B_leaf)` at depth `N = 64`: slope `−1.102` vs `−1.027` (7.3%, F1), `−1.292` vs `−1.317` (1.9%, F2); scatter (R² ≈ 0.65–0.69) from the same lattice beating as the continuum |
| E7 | the divisible spectral signature vs the measured near-kernel | a V₀-divisible trace with slowly-varying analytic factor carries **3.6e−2** of its mass outside degree 0; attempt 10's committed measurement of the near-null direction: **3.5e−6** — four orders of magnitude below the divisible shape (and its finite-degree profile excludes the heavy shape) |

Honest notes. All numbers were produced by direct foreground runs of the committed
script; every table entry appears verbatim in the committed output file. The E4(ii)
rows at `n ∈ {60,100}` are *closed-form* values because the true coefficients lie below
the double-precision quadrature floor (~e^{−45}) — itself a demonstration of how far
below the `γ`-law the witness pair sits; the `n = 20` row is measured and matches the
closed form to 3 digits. E6 is a qualitative bridge (finite-`N` Krawtchouk deviates
from Hermite as `d/N` grows) and is labelled as such. E7 compares against attempt 10's
committed output (not re-run); its "divisible signature" bound is for a slowly-varying
analytic factor and is a consistency illustration, not a theorem (the signature
degrades as the factor's own strip constants grow — see H.4's dependence on `C`).

---

## 9. Consequences for OP-A, and what moved

### 9.1 Status

> Beyond τ\*, for the staged family, a kernel element on either side of the duality
> pairing must be: **infinite-chaos** on stage 1 (Theorems C / E.4, rounds 10–11), and
> now additionally **either spectrally heavy** (stage-1 chaos tails decaying no faster
> in limsup rate than `e^{−γ√n}` — `U_F`'s own sharp spectral law, Prop. H.2) **or
> boundary-divisible** (boundary trace in the V₀-ideal, with strip-analytic fibers —
> Theorem H.7 / Corollary H.8). The measured near-null directions of rounds 9–11 sit in
> *neither* subsector (finite-degree-like spectra; divisible signature absent by four
> orders of magnitude, E7). No object, mechanism, or numerical trace populating either
> subsector exists anywhere in this thread. Simultaneously, the natural program for
> *closing* the remaining sector by decay-rate conditions is **provably dead**
> (Theorem H.9): the multiplication mechanism's power is exactly exhausted by the
> dichotomy, and further progress on the divisible branch must come from the stage-1
> dynamics, on the heavy branch from something entirely new. **OP-A remains open**,
> unchanged in formal status; the open region is again strictly smaller and now carries
> a quantitative spectral geography it did not have.

### 9.2 What moved

- **New:** Proposition H.1/H.2 — the lead made exact: closed-form Fourier expansion;
  the sharp root-exponential Hermite law with explicit `γ`; the correction of
  verifier 2's "geometric" claim (an honest adversarial correction of a PARTIAL
  observation, in the tradition of this thread).
- **New (the round's positive core):** Theorem H.7 + Corollary H.8 — the first
  quantitative statement about the *infinite*-chaos sector on either side of the
  pairing; strictly generalises Theorems C/E.4; supplies an independent second proof of
  Theorem C's Step 3.
- **New (the round's negative core):** Theorem H.9 — the pole-absorption obstruction;
  the decay-conditional closure hoped for by the brief (and by attempt 10's own
  Remark R4) is impossible in its natural form; the failure point is precisely located
  and the surviving content (the dichotomy) is exactly delimited.
- **New (numerical):** the sharp-law adjudication on two families; the witness-pair
  contrast; the tree-side Krawtchouk bridge; the divisible-signature comparison against
  the committed near-kernel measurements.
- **Checked:** Hille/Boyd/Wang literature for the decay law (consistent; nothing
  pre-empting H.7/H.9); the BSDE-chaos-expansion literature (numerical truncation
  theory only — no rigidity mechanism).
- **Unchanged:** everything on the standing list — the two new subsectors are open;
  attempt 8 §5.5's equilibrium-realisation gap; `(Q3)`; attempt 2 §4.4's borderline
  sliver; the Markov-throughout families; OP-B.

### 9.3 The handover (where a next round could actually bite)

1. **The divisible branch is now a dynamics question.** After `X = V₀·X̃` the boundary
   is entire; the remaining question is whether the stage-1 linear system's fixed-point
   structure admits a solution whose boundary trace lies in the V₀-ideal. This is the
   first reformulation of the beyond-τ\* kernel question in which the boundary weight
   is *regular* — plausibly amenable to energy methods that the singular weight
   blocked, e.g. a weighted version of attempt 2's Theorem A machinery on stage 1 with
   the (bounded, small-oscillation) weight `−(2/b)(1−V₀)`.
2. **The heavy branch** has a measurable signature (`limsup`-rate ≥ `−γ` along a
   subsequence): the discrete near-null spectra of rounds 9–11 could be re-examined at
   higher depth for *any* mass migration toward the `e^{−γ√d}` profile — E6 now
   provides the exact discrete law to compare against.
3. **Sharpness at the threshold itself** (`ρ_spec = γ` exactly) is untreated — a
   measure-zero boundary case, noted for completeness.

---

## 10. Honest self-assessment

**What I am confident in.** H.1 is classical algebra, machine-confirmed. H.3's proof
is self-contained modulo Mehler's formula (textbook, and numerically verified to
1e−10); the strip bound's constant-tracking was done twice (once in the physicists'
normalization as a cross-check — the `√2`'s cancel, and E3's measured slopes adjudicate
the normalization empirically: `−γ√n`, not `−γ√(2n)` or `−(γ/√2)√n`). H.2's upper
bound is a three-line concavity estimate with explicit constants; sharpness leans on
H.4, whose own proof is short. H.6 is bookkeeping on round-10-verified graded maps.
H.7/H.8 are compositions of the above with R.1/E.4-machinery that has five verification
passes behind it. H.9's witness is a two-line computation.

**Where a verifier should push hardest.**
1. **Lemma H.3(i)'s analytic-continuation step** — the claim that Mehler's real-variable
   identity extends to `ℂ²` needs the locally-uniform convergence of the left side on
   complex domains; I use the crude Cauchy bound `|ĥ_n(z)| ≤ (cn)^{1/4}e^{√n|z|}`.
   Re-derive that bound (generating function + `|t| = √n` circle) and check the
   double-series justification.
2. **Lemma H.4(ii)'s identification** (`F̃ = F` a.e.) and **(iii)'s** "continuous
   functions agreeing γ-a.e. agree everywhere" — elementary, but they carry the bridge
   from `L²` data to pointwise complex analysis; check no completeness/support subtlety
   is skipped.
3. **The uniqueness-of-continuation step in H.2(iii)/H.7** — `F̃` agreeing with
   `U_F(√t1·)` on `ℝ` is claimed to coincide with its meromorphic continuation on
   `S_λ ∖ Λ`; this is the identity theorem on a connected open set containing `ℝ`;
   check the connectivity and the blow-up-vs-bounded contradiction at the lattice.
4. **H.6's graded commutation** (`π_n` through Itô/Bochner integrals with
   deterministic kernels) — inherited from Lemma C.1's proof; re-derive the kernel
   bookkeeping once independently.
5. **Corollary H.8's two graded estimates** (adjoint side) are stated with a proof
   sketch; write them out and confirm no use of `q₂`'s own equation (the same
   circularity check round 11's verifier ran for E.4 Step 1).
6. **The E7 signature comparison** is deliberately labelled a consistency illustration —
   check the note nowhere leans on it as evidence of a theorem's truth.
7. **Scope discipline:** confirm the note nowhere claims H.7/H.8/H.9 for the
   Markov-throughout blow-up families, and that H.9 is nowhere read as a multiplicity
   construction.

**The one place I would bet against myself.** If anything is wrong it is most likely a
constant in H.3(ii)'s case split (`n < 4y²`) or an absorbed factor in H.2(ii)'s lattice
sum — none of which would move the *rate* `γ` (which three independent computations
and the E3/E6 fits pin down), only a prefactor. A rate-level error would have to
survive the mode-sum/quadrature agreement (1.7e−9) *and* the slope fits on two
families *and* the Hille/Boyd/Wang literature — I consider that effectively excluded.

**What is numerical only.** §8 in its entirety. No theorem in this note rests on any
numerical result; E1–E6 corroborate proven statements, E7 is labelled a consistency
illustration.

---

## 11. Verification checklist for the adversarial pass

1. Re-run `a12_hermite_decay.py`; confirm bit-for-bit reproduction of
   `a12_hermite_decay_out.txt`. Re-derive H.1 by hand (the `r`-quadratic, the double
   geometric series, `(1−r²)/(1+r²) = s`, `e^{−arccosh(1/η)} = r`).
2. Attack §10 items 1–4 in order; they are the load-bearing analytic steps.
3. Independently re-derive H.2(ii)'s three-line estimate (`ψ(ξ*) ≤ (n/2)log n − n/2
   − γξ*` via `log(1−x) ≤ −x`, then `ξ* ≥ √n − γ/2`), and check the lattice-sum
   constant `1 + √(2π)/ξ₁`.
4. Check H.7's proof consumes `λ < ρ_spec` correctly (limsup bookkeeping; finitely
   many exceptional `n` absorbed) and that branch (b)'s conclusion is stated for every
   `λ ∈ (γ, ρ_spec)`, not just one.
5. Verify H.9(i)'s closed forms (single-frequency Hermite coefficients) against E4(ii)'s
   measured `n = 20` row, and confirm the `U_F·V₀ = −(2/b)(1−V₀)` identity.
6. Probe the dichotomy's boundary: is anything sayable at `ρ_spec = γ` exactly? (The
   note claims nothing there — confirm it doesn't.)
7. Literature guard: (a) confirm the Hille/Boyd attributions against the sources cited
   below; (b) check whether the "heavy-or-divisible" structure (a multiplication
   operator by a strip-meromorphic symbol partitioning its L²-kernel-compatible data
   into sub-threshold-decay and divisibility classes) appears in the Gaussian-analysis
   or Toeplitz/de-Branges literature — if it does, H.7 gains a citation; its content
   here is self-contained either way.

---

## Citations (checked against primary sources as noted)

- Attempts 1–11 of this thread and their verifications, as cited inline. Load-bearing
  imports: attempt 2 Theorem A; attempt 7 Lemma 5.1/§2.2; attempt 8 Theorem 3.1;
  attempt 9 Theorem R.1 (CONFIRMED); attempt 10 Lemmas C.1–C.2, Theorem C (CONFIRMED
  twice); attempt 11 Theorem E.4 and its Steps 1–3 (CONFIRMED twice); attempt 11
  verification #2 §7 (the lead this round makes precise and corrects).
- E. Hille — the classical result that the convergence domain of a Hermite expansion is
  a horizontal strip whose half-width is set by the function's analyticity, with
  root-exponential coefficient decay (Hille's Hermitian-series papers, late
  1930s–1940s; also credited in the modern treatments below). Checked this round at the
  level of the modern literature's attribution (WebSearch; the originals are
  paywalled), and — more importantly — re-proved self-contained here (Lemmas H.3–H.4,
  Proposition H.2) in the exact normalization used, so no step of this note rests on
  the citation.
- J. P. Boyd, *Asymptotic coefficients of Hermite function series*, J. Comput. Phys.
  54 (1984) 382–410 — steepest-descent/residue asymptotics for Hermite coefficients;
  the singularity-dominated regime matches H.2. (Abstract/secondary-source level check
  this round; same non-load-bearing status.)
- H. Wang, *Convergence analysis of Hermite approximations for analytic functions*,
  arXiv:2312.07940 — fetched this round (HTML): Theorems 3.4/3.8 give
  `|c_n| ≲ n^{−1/4} e^{−ρ√(2n)}` for functions analytic in a strip of half-width `ρ`
  (weight `e^{−x²}` normalization), crediting Hille and Boyd as above; the
  normalization dictionary (`x = z/√2`) converts this to exactly `e^{−γ√n}` in this
  note's variables — an independent cross-check of Proposition H.2's rate.
- P. Briand, C. Labart, *Simulation of BSDEs by Wiener chaos expansion*, Ann. Appl.
  Probab. 24 (2014) — checked this round (search level): the BSDE-chaos literature is
  numerical (truncation-error) theory; no rigidity-by-chaos-decay mechanism appears
  there or in its follow-ups.
- Mehler's formula (probabilists' form) — textbook (e.g. any treatment of the
  Ornstein–Uhlenbeck semigroup / Gaussian Hilbert spaces); used in Lemma H.3 and
  verified numerically to 1e−10 (E5).
