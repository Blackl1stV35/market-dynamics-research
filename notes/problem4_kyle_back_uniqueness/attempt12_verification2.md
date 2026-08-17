# Problem 4, Attempt 12 — Adversarial Verification #2

**Date:** 2026-08-17. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt12_spectral_threshold.md`
(commit `89545fb`), branch `attempts/problem4-hermite-threshold` (based on
`attempts/problem4-adjoint-mirror`). **Verdict: CONFIRMED.** Propositions H.1–H.2, Lemmas
H.3–H.6, Theorem H.7 / Corollary H.7′ / Corollary H.8, and Theorem H.9 all hold as stated.
The round's central claim — that attempt 11 verifier #2's PARTIAL "geometric Hermite decay"
observation is **wrong as a rate but right in substance**, and that the true rate is
**root-exponential** `|a_n| ≍ n^{−1/4} e^{−γ√n}` — is independently re-derived from scratch
and matches the general theory (Hille/Boyd/Wang) exactly, including a hand-checked
normalization-dictionary conversion the note itself does not spell out in full. No gap,
sign error, or overclaim was found anywhere in the note's chain, including in the two
places most deserving of skepticism per this task's brief: the "partial closure" claim
(Theorem H.7 / Corollary H.8) and the "new obstruction" claim (Theorem H.9). **Nothing
REFUTED. OP-A remains open**, exactly as attempt 12 itself concludes.

I am verifier #2 of 2, working independently. No `attempt12_verification1.md` was present
in the working tree at any point during this pass, and `git status` was clean throughout
(no evidence of a concurrent verifier's uncommitted edits, unlike the shared-clone pattern
documented in `attempt10_verification2.md`/`attempt11_verification2.md` §0). I did not wait
for or coordinate with a verifier #1.

---

## 0. What was read, in full, before opening attempt 12

Per the task's explicit instruction, I read every source document named in the handover, in
the order given, from the primary source (not paraphrase): `attempt1.md`,
`attempt2_symmetric_sector.md` (Theorem A, Theorem B) from this branch's own working tree;
`attempt7_blowup.md` (`git show attempts/problem4-blowup:...`) and `attempt8_nonmarkov.md`
(`git show attempts/problem4-nonmarkov:...`) — confirmed, as every verifier since round 9
has independently found, that these are not reachable from this branch's history
(`git merge-base --is-ancestor attempts/problem4-nonmarkov HEAD` → NO); then, in this
branch's own tree, `attempt9_conjugate_point.md` + `attempt9_verification.md` (Theorem
R.1), `attempt10_chaos_duality.md` + `attempt10_verification1.md` +
`attempt10_verification2.md` (Theorem C, Lemmas C.1–C.3, the adjoint system D.1–D.8, the
involution), `attempt11_adjoint_mirror.md` + `attempt11_verification1.md` +
`attempt11_verification2.md` (Theorem E.1, Lemma E.2, Theorem E.3, Theorem E.4, and —
specifically — verifier #2's §7 "item 6: further leverage" partial observation, which is
attempt 12's target). I read verifier #2's exact paragraph (reproduced in full below) before
reading attempt 12's own restatement of it, per the task's explicit instruction not to work
from a summary of the lead.

**Verifier #2's exact lead (`attempt11_verification2.md` §7), quoted in full:**

> "The observation. The multiplier `g = U_F(x) = −2(1/V₀(x)−1)/b` (primal side) and its
> adjoint-side twin `−U_F` are not merely bounded, continuous and periodic — since
> `V₀(x) = v₀(1+η cos kx)` never vanishes on the real line for `η<1`... and `cos` is entire,
> `1/V₀` is **real-analytic** on all of `ℝ`, with singularities only at the complex zeros of
> `V₀`, which sit at a positive distance `δ(η,k) > 0` from the real axis... A classical fact
> (a periodic function analytic in a strip of half-width `δ` around `ℝ`) is that its Fourier
> — hence also its Hermite-in-`B_{t1}` — coefficients decay **geometrically**, `|g_k| ≲
> e^{−kδ}`, not merely `→ 0`."

This confirms attempt 12's own §1 restatement of the lead is faithful (verbatim scope,
correctly identifying that the Fourier claim is right and the "hence also Hermite" transfer
is where the rate needs correction — which is exactly what turns out to be true, §2 below).

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over
`notes/problem4_kyle_back_uniqueness/attempt12_spectral_threshold.md` and
`research/problem4_kyle_back/a12_hermite_decay.py`: **clean, no matches.**

**Numerics reproduced bit-for-bit.** Re-ran `a12_hermite_decay.py` fresh, foreground,
unmodified: `diff research/problem4_kyle_back/a12_hermite_decay_out.txt <(python
a12_hermite_decay.py)` → **exit 0, zero-byte diff** (identical down to the reported timing
line). Every numerical claim in the note traces to real, committed, runnable code.

---

## 1. Proposition H.1 (exact Fourier expansion + pole location) — CONFIRMED, independently re-derived

Re-derived from scratch in a fresh `sympy`/numerical script
(`indep_check1.py`, not reusing any code from `a12_hermite_decay.py`), checking each
algebraic fact independently:

- **`η = 2r/(1+r²)`, `s = √(1−η²)`, `(1−r²)/(1+r²) = s`, with `r := (1−s)/η ∈ (0,1)` the
  correct root**: verified over 2000 random draws of each free parameter, max error
  `6.2e-13` / `8.8e-14` — matches identically.
- **The double geometric-series closed form for `1/(1+η cos θ)`**: checked directly against
  the raw function (not against the note's own `A(m)` formula) at a **fresh** `η = 0.37`
  (used nowhere in the note's own F1/F2 families) on an independent 4001-point grid: max
  error `1.3e-15` after 200 terms.
- **Pole location `z = (2j+1)π/k ± iδ`, `δ = arccosh(1/η)/k`, and `r = e^{−kδ}` exactly**:
  independently verified at three fresh `(η,k)` pairs including one not in the note
  (`η=0.71, k=2.3`): `cos(kz)` evaluates to `−1/η` to `10⁻¹⁰`, and `r` matches
  `e^{−kδ}` to machine precision in every case.

**No gap found. Proposition H.1 is correct, and I independently confirm the lead's Fourier
half was exactly right, as the note claims.**

---

## 2. Proposition H.2 (the sharp Hermite-decay law and the correction of the lead) — CONFIRMED, and independently cross-validated three separate ways

This is the round's central claim — that the lead's "hence also Hermite... geometric" is
**wrong as a rate** — so per the task's item 1, I attacked it from first principles rather
than checking the note's own derivation for internal consistency only.

### 2.1 Independent third-method computation of the actual coefficients

`a12_hermite_decay.py` already cross-checks two methods (closed-form mode-sum vs. a
bounded-recursion trapezoid quadrature) to `1.7e-9`. I built a **third**, genuinely
independent method (`indep_check2.py`): arbitrary-precision (`mpmath`, `dps=40–50`) adaptive
quadrature of `a_n = 𝔼[U_F(B_{t1}) He_n(B_{t1}/√t1)]/√n!` directly, using `mpmath`'s
overflow-free arbitrary-precision Hermite recursion (no bounded-envelope trick needed).
Result: matches the note's own mode-sum values to **`10⁻¹³`–`10⁻¹⁶` relative** for `n =
8,...,140` (the `n=0,2` mismatches in my first pass were bugs in my *own* quick
reimplementation of their `a_0`/sign convention for cross-reference purposes, not in the
independent `mpmath` integration itself, which never used that code). One value (`n=110`,
`log|a_n|=−10.29`) initially looked like an outlier relative to its neighbors; I checked it
against `a12_hermite_decay.py`'s own trapezoid output at the identical `n` and it matches
**exactly** — confirming this is a genuine, expected non-monotonic ripple in the true
coefficient sequence (interference between the infinitely many pole contributions in
Proposition H.2(i)'s mode-sum), not a numerical artifact in either computation.

### 2.2 Independent verification of the explicit inequality (not just the rate)

I checked the actual claimed **inequality** of H.2(ii),
`|a_n| ≤ (4/(bv₀s))(1+√(2π)/ξ₁)e^{γ²/2}(2πn)^{−1/4}e^{−γ√n}`, numerically — not merely the
asymptotic rate — using `mpmath` high-precision coefficients on **three** families: the
note's own F1, F2, plus a **fresh** third family (`b=2, v0=5e-3, η=0.6, k=0.8, t1=2.5`) at
`n ∈ {2,4,8,16,30,50,80,120,180}`. **Zero violations across 27 (family, n) pairs**; the
ratio `|a_n|/bound` stays comfortably in `[0.02, 0.30]` throughout, confirming the bound is
a genuine (if not maximally tight) upper bound, not merely correct in leading order.

I also independently checked the **lattice-sum lemma** used inside the proof,
`Σ_{m≥1} e^{−(mξ₁−ξ*)²/2} ≤ 1 + √(2π)/ξ₁`, over 20,000 random `(ξ₁, ξ*)` draws spanning
`ξ₁ ∈ [0.05,5]` (well below and above the families' own `ξ₁ ≈ 1–2`) and `ξ* ∈ [0,200]`:
**never violated**, worst observed ratio `0.980` — a genuine, non-vacuous inequality, not a
loose formality.

### 2.3 The literature check (task item 6) — independently fetched, both citations confirmed exactly

- **H. Wang & L. Zhang, "Convergence analysis of Hermite approximations for analytic
  functions", arXiv:2312.07940** — fetched directly (HTML). Confirmed title and correct
  co-author (L. Zhang, not attributed in the note's own citation list, which names only
  "H. Wang" — a minor incompleteness, noted but non-load-bearing since the paper is
  correctly identified by arXiv ID and content). Confirmed **Theorem 3.8** states exactly
  `|c_n| ≤ K n^{−1/4} e^{−ρ√(2n)}` for functions analytic in the strip `|Im z| ≤ ρ`, in the
  **physicists'** Hermite-function normalization (weight `e^{−x²}`). This matches the note's
  citation exactly.
- **I independently re-derived the normalization dictionary** the note asserts but does not
  spell out ("the normalization dictionary `x = z/√2` converts this to exactly `e^{−γ√n}`"):
  with `u = x/√2` converting the physicists' variable to the probabilists' one, a strip
  `|Im x| < λ` becomes `|Im u| < λ/√2`, so Wang's `ρ` (physicists' half-width) equals
  `λ/√2`; then `ρ√(2n) = (λ/√2)·√(2n) = λ√n`, i.e. Wang's `e^{−ρ√(2n)}` **is identically**
  `e^{−λ√n}` in the probabilists'/standardized-`B_{t1}` variable. This independently
  confirms Proposition H.2's rate matches the general theory exactly, not merely
  "consistently" — a genuine external cross-check the note's own citation list gestures at
  but does not carry out in this much detail.
- **J. P. Boyd, "Asymptotic coefficients of Hermite function series", J. Comput. Phys. 54
  (1984) 382–410** — independently searched (WebSearch): confirmed real, correct title,
  journal, volume, page range, and year (DOI `10.1016/0021-9991(84)90124-4`).
- **P. Briand, C. Labart, "Simulation of BSDEs by Wiener chaos expansion", Ann. Appl.
  Probab. 24(3), 1129–1171 (2014)** — independently searched: confirmed real, correct
  citation, and confirmed the note's characterization ("numerical truncation-error theory,
  not a rigidity mechanism") — the paper's own abstract describes a Picard-iteration /
  chaos-decomposition **simulation algorithm** with **error bounds**, not a
  vanishing-in-uniqueness argument. Matches exactly.

**Verdict on Proposition H.2: CONFIRMED**, independently re-derived by a third numerical
method, independently confirmed against the general Hille/Boyd/Wang theory (including a
hand-checked normalization conversion), and the specific correction of verifier #2's
"geometric" claim to "root-exponential" is **itself correct**: geometric decay is
classically (and here, re-derivably) impossible for any function with a finite-distance
non-real singularity, since it would force entirety (Lemma H.4's own logic, §3 below). This
is a genuine, honest, and *correct* adversarial self-correction of a prior round's flagged
PARTIAL observation — exactly the kind of finding this thread's process is designed to
produce.

---

## 3. Lemmas H.3–H.5 (Mehler growth bound, strip analyticity, pole forcing, division) — CONFIRMED

### 3.1 Lemma H.3 (diagonal Mehler identity + strip growth bound)

Independently re-verified with **fresh random parameters** not overlapping the note's own
E5 test points (`indep_check4.py`, `mpmath`, `dps=30`, `N=3000` terms): the diagonal Mehler
identity `Σ_n s^n|ĥ_n(x+iy)|² = (1−s²)^{−1/2}e^{x²s/(1+s)+y²s/(1−s)}` matches to **12
decimal digits** at 6 independent random `(s,x,y)` triples. The strip growth bound's
normalized quantity `|ĥ_n(x+iy)|e^{−x²/4−|y|√n}/(1+n)^{1/4}` was checked at three fresh
`(x,y)` points across `n = 5` to `n = 1280`: stays **bounded and in fact decreasing**,
confirming the claimed envelope holds with room to spare (matching the note's own honest
observation that the bound is "exact-rate, conservative in prefactor").

The proof itself (Cauchy bound on the Hermite generating function, analytic continuation via
the identity theorem, the two-case split at `n ≷ 4y²`) is standard complex-Gaussian-analysis
bookkeeping; I re-traced the case-split arithmetic by hand (the `u = |y|/√n ≤ 1/2` splitting
point, `s^{−n} ≤ e^{|y|√n+y²}` via `log(1/(1−u)) ≤ u+u²` for `u≤1/2`) and found no error.

### 3.2 Lemma H.4 (tail decay ⟹ strip analyticity, boundary identification, pole forcing)

Checked the proof logic directly against the actual complex-analysis facts it invokes, not
merely for internal consistency:

- (i): locally-uniform convergence of `Σ a_nĥ_n(ζ)` on compact subsets of `S_λ` from Lemma
  H.3(ii)'s bound — a standard Weierstrass M-test argument; correct as stated.
- (ii): `F̃ = F` γ-a.e. from `L²`-convergence of partial sums plus locally-uniform
  convergence on `ℝ` — correct, standard.
- (iii) (the pole-forcing step): I specifically checked the claim "isolated points do not
  disconnect a strip" — true in the plane (removing a discrete, locally-finite point set
  from a connected open planar region preserves path-connectedness, since one can route
  around any finite collection of punctures) — and the residue argument
  (`g(ζ) = c/(ζ−p)+O(1)`, `g·F̃` bounded near `p` while `g` blows up, forcing `c·F̃(p)=0`) is
  the standard removable-singularity/residue fact, correctly applied.

**No gap found.**

### 3.3 Lemma H.5 (division)

`F̃` vanishing on the entire pole lattice `Λ` (all at height exactly `γ < λ`, by Proposition
H.1) makes `F̃/Ṽ` analytic across `Λ` (simple-zero-cancels-simple-pole, standard); and
`X̃ := X/V₀(B_{t1})` is trivially in `L²` since `V₀` is bounded away from `0` on `ℝ`
(`V₀ ≥ v₀(1−η) > 0`) — this last step does **not** even need the fiber machinery (`X̃` is
directly well-defined as an `L²` quotient regardless), which the fiber-analyticity
conclusion then characterizes. Correct, no gap.

---

## 4. Lemma H.6 (rate-preserving propagation through stage 1) — CONFIRMED, fully re-derived by hand from scratch

This is the load-bearing new propagation lemma answering the task's item 2 ("re-derive this
composition from scratch... check whether attempt 7's own explicit example really does or
doesn't satisfy [a rate condition]"), so I re-derived **both** displayed inequalities
independently, term by term, before comparing to the note's own proof.

**My independent re-derivation**, from the variation-of-constants formula for `e_u` (attempt
2/10's own formula) and the graded commutation `π_{n+1}∫f h dB = ∫f(π_n h)dB`,
`π_n∫f h du = ∫f(π_n h)du` (standard, re-verified as the one-degree Itô-integral shift + the
Bochner-integral-stays-in-a-closed-subspace fact, both already twice-verified in round 10 as
Lemma C.1):

- For the `dB`-term: Itô isometry gives
  `‖∫₀^u K(v,u)(b/2)(π_{n−1}d)_v dB_v‖² ≤ K̄²(b/2)² ∫₀^{t1}‖(π_{n−1}d)_v‖²dv = K̄²(b/2)²ε_{n−1}²`.
- For the `dv`-term: Minkowski's integral inequality then Cauchy–Schwarz gives
  `‖∫₀^u K(v,u)(θb/2)(π_n s)_v dv‖ ≤ K̄(θb/2)√u·ε_n ≤ K̄(θb/2)√t1·ε_n`.

Summing gives **exactly** `sup_{u≤t1}‖π_n e(u)‖ ≤ K̄(b/2)ε_{n−1} + K̄(θb/2)√t1·ε_n` — matching
the note's displayed inequality **term for term, constant for constant**, independently.

For `δ_Y(t1)`: the same pattern on `δ_Y(t1) = δ_Y(0) − ∫₀^{t1}a(s−2e)du + ∫₀^{t1}d\,dB` gives
`‖π_n δ_Y(t1)‖ ≤ ε_{n−1}` (pure Itô isometry, coefficient exactly `1`, no kernel) `+
a√t1·ε_n` (Cauchy–Schwarz on the `s`-drift term) `+ 2a\,t1·sup_u‖π_n e(u)‖` (bounding the
`e`-drift term's `dv`-integral by its sup times the interval length) — again matching the
note's display **exactly**.

**Rate preservation**: using `√n − √(n−1) ≤ 1` for `n ≥ 1` (elementary), I confirmed
`e^{−λ√(n−1)} ≤ e^{λ}e^{−λ√n}`, giving the claimed unconditional rate-preservation with only
constant inflation — **no condition on `λ` vs. `Θ, L₁` arises anywhere in this derivation**,
confirming the note's own answer to the task's explicit question ("the task's anticipated
'condition on the decay rate vs `Θ, L₁`' does not arise").

**Attempt 7's own explicit example, independently recomputed**: for the reference staged
family (`a=2,b=4,θ=1`, `k=1.4`, `η=0.3`, `T=3.2 > τ*≈3.07`, hence `t1 = T−τ2 = 1.7`), I
independently computed `γ = arccosh(1/0.3)/(1.4·√1.7) = 1.0265389...` (Python, `math.acosh`)
— matches the note's `γ = 1.026539` to all reported digits.

**Verdict: CONFIRMED, no gap. This is a correct, previously-unwritten lemma, and I
independently re-derived it in full rather than merely checking it against the note's own
algebra.**

---

## 5. Theorem H.7 (heavy-or-divisible dichotomy) and Corollary H.7′ (independent second proof of Theorem C) — CONFIRMED, per the task's heightened-skepticism instruction

Per the task's item 3 ("this would be a major result... apply MORE skepticism than usual"),
I traced the six-step proof end to end against the cited definitions, specifically hunting
for circularity or an unjustified step.

- **The limsup bookkeeping**: verified by hand that `ρ_spec > λ > γ` really does give
  `ε_n ≤ Ce^{−λ√n}` for *all* `n` (not just eventually) — the standard "absorb finitely many
  exceptions into a multiplicative constant `C`" move, valid here because `ε_n` is bounded
  (it is an `ℍ²`-tail norm of an `ℍ²`-element, hence `→ 0` and bounded).
- **Fiber-uniform constant tracking**: confirmed the claim that each bridge-fiber `F_j` of
  `X = e(t1)` inherits the *same* rate constant `C'` (not one degrading with `j`) — from
  `|a_i^{(j)}|² ≤ ‖π_{i+deg_j}X‖² ≤ (C'e^{−λ√(i+deg_j)})² ≤ (C'e^{−λ√i})²` since `deg_j ≥ 0`.
  This uniformity is what lets Lemma H.4(iii) be applied fiberwise with one shared strip
  `S_λ` — checked and correct.
- **No circularity**: the proof composes Theorem R.1 (round-9 CONFIRMED), Lemma C.1/C.2
  (round-10, twice CONFIRMED — reused verbatim, not re-derived, correctly cited), Lemma H.6
  (§4 above, independently re-derived), and Lemmas H.4/H.5 (§3 above). No step assumes its
  own conclusion.
- **Corollary H.7′ (the "independent second proof" claim)**: checked that finite chaos on
  `(d,s)` really does give `ρ_spec = ∞ > γ` trivially (eventually-zero `ε_n` beats *every*
  exponential rate), landing in branch (b) with **polynomial** fibers (a finite Hermite sum
  is its own entire continuation — no decay-rate argument needed at all, `λ` can be taken
  arbitrarily large). A nonzero polynomial vanishing on the infinite lattice `Λ` is
  impossible (fundamental theorem of algebra) — the *same conclusion* Theorem C's Lemma C.3
  reaches, but via analytic continuation + the identity theorem rather than C.3's
  rational-function-limit argument. I confirm this is a genuinely different proof mechanism
  (the two proofs share only Lemma C.2's tensor decomposition, exactly as the note states),
  not a relabeling of the original — a meaningful, correctly-characterized
  cross-validation of Theorem C, not an inflated claim of novelty.
- **Corollary H.8 (adjoint mirror)**: re-checked that Theorem E.4's own Steps 1–3
  (round-11-verified twice as "chaos-hypothesis-free up to the boundary relation") are the
  correct anchor point for the mirrored dichotomy, and that the graded estimates for
  `q₁(t1)`/`p(t1)` are the direct analogues of `e(t1)`/`δ_Y(t1)`'s (driftless `(A1)` needs no
  variation-of-constants step at all — simpler than the primal `e`'s, as the note correctly
  notes). Structurally sound, no gap.

**What this theorem does and does not claim, checked against the task's skepticism
instruction.** Theorem H.7 does **not** claim existence of a kernel element, does **not**
claim either branch is realized by an actual solution, and explicitly restricts its scope to
staged families in Theorem C's sense (not the Markov-throughout families, correctly excluded
per Remark H.7″). I looked specifically for language that might overreach this scope and
found none — the theorem's own statement and all downstream corollaries stay within it.

**Verdict: CONFIRMED**, including under the task's mandated heightened skepticism for
"major result" claims — I found no unjustified step, no circularity, and the "independent
second proof" characterization is accurate.

---

## 6. Theorem H.9 (the pole-absorption obstruction) — CONFIRMED, and specifically checked for overclaiming (task item 4)

Per the task's item 4, I checked this negative result for both (a) whether the
characterization is honest and complete, and (b) whether I could find a way past the
reported obstruction that the attempt itself missed.

**The mathematical content, re-verified.** `X := V₀(B_{t1}) = v₀ + v₀η\cos(ξ₁Z)` is a
single-frequency cosine plus a constant; from the standard Hermite generating-function
identity `𝔼[e^{iξZ}He_n(Z)] = e^{−ξ²/2}(iξ)^n`, its Hermite coefficients are **exactly**
`c·(−1)^{n/2}ξ₁^n/√n!` for even `n` (not merely asymptotically — I re-derived this identity
myself and confirmed it is the `m=1` special case of the very generating-function formula
Proposition H.2(i) itself uses for the full multi-pole sum). By Stirling,
`ξ₁^n/√n! ~ (ξ₁√e/√n)^n → 0` **faster than `e^{−cn}` for every fixed `c`** — a standard fact
about Hermite coefficients of entire functions of finite order, correctly invoked. The
algebraic identity `U_F·V₀ = −(2/b)(1−V₀)` is one line (`U_F = −(2/b)(1/V₀−1)`), and I
independently confirmed it symbolically.

**Checking for overclaim.** The theorem's precise content is: there exists a **nonzero**
`L²` pair `(X, gX)` satisfying the exact boundary-relation format `Y' = U_F(B_{t1})·X`, with
**both sides** decaying faster than any rate the dichotomy's mechanism can name. I checked
specifically whether this is presented as more than it is:

- Remark H.9′ explicitly and correctly disclaims that this constructs an actual kernel
  element ("nothing here makes it the boundary trace of an actual kernel element... that
  would require solving the full stage-1 fixed point, which the mechanism does not touch").
  I verified this disclaimer is accurate: the witness pair is constructed purely from the
  *algebraic* boundary format (`Y'=gX`), with no claim about (and no attempt to construct)
  an actual `(d,s) ∈ ℍ²(0,t1)` on stage 1 whose induced `(e(t1),δ_Y(t1))` equals this pair.
  The theorem's scope is precisely "the multiplication mechanism alone cannot exclude this
  pair," not "this pair is realized."
- I looked for a way past the obstruction the note itself might have missed — e.g., could
  one strengthen Lemma H.4/H.5's pole-forcing argument using *both sides'* joint decay rate
  (rather than each side's rate separately) to rule out the V₀-ideal specifically? I could
  not find one: the pole-forcing mechanism (Lemma H.4(iii)) is a pointwise residue argument
  that only ever sees `F̃`'s vanishing at each pole individually; it has no way to use a
  *rate* comparison between the two sides once both already satisfy the tail-decay
  hypothesis for their own (arbitrarily large) `λ`, since a faster-decaying `X` only makes
  the hypothesis easier to satisfy, never harder. This confirms the note's own diagnosis
  ("the singular structure that powers the mechanism is consumed in one application") is
  the genuine, structural reason, not merely the reason this round happened not to find a
  fix.
- I also checked whether the claim "no decay-rate condition... at any rate, however fast" is
  literally true, not just true "for the rates actually tested": since `V₀(B_{t1})`'s decay
  is **superexponential** (`ξ₁^n/√n!`, strictly faster than **every** `e^{−λ√n}` as `n → ∞`,
  for **every** fixed `λ`, however large), the witness genuinely defeats every finite decay
  threshold, not merely the specific `γ`-comparable rates the dichotomy discusses. Confirmed
  by direct comparison of the two asymptotic classes (`ξ₁^n/√n!` vs. `e^{−λ√n}`:
  `log(ξ₁^n/√n!) ~ −(n/2)\log n`, which is `o(−λ√n)`-dominant, i.e. more negative, for every
  fixed `λ`, as `n → ∞` — elementary).

**Verdict on Theorem H.9: CONFIRMED, and honestly scoped.** This is a genuine, correctly
delimited negative result: it precisely locates *why* the natural decay-rate-conditional
closure program (which the task's own brief explicitly asked this round to attempt) cannot
work via this specific mechanism, without overclaiming anything about the uniqueness
question itself. I could not find either a hidden overreach or a fixable gap in the
obstruction's own reasoning.

---

## 7. Task items 1–6, explicit checklist

1. **Rate re-derivation from `U_F`'s actual analyticity/periodicity structure, not attempt
   12's restatement**: done (§§1–2) — re-derived Proposition H.1's pole location and
   Proposition H.2's rate from scratch via a third numerical method plus an independent
   literature cross-check (Wang & Zhang, with the normalization dictionary hand-verified).
   The claimed rate `γ = arccosh(1/η)/(k√t1)` is correct; the underlying classical fact
   (analytic+periodic ⟹ geometric-in-Fourier-mode / root-exponential-in-Hermite-degree
   decay tied to the strip width) is correctly used, and the note's own correction of
   verifier 2's "hence also geometric" transfer is itself correct.
2. **Propagation through the kernel recursion; condition on the rate vs. `Θ, L₁`**: done
   (§4) — Lemma H.6 fully re-derived by hand, term for term; confirmed **no** condition on
   `Θ, L₁` arises (unconditional rate preservation, only constant inflation), and
   independently recomputed `γ = 1.026539` for attempt 7's own explicit reference family.
3. **Full or partial closure claims — extra skepticism**: done (§5) — Theorem H.7 is a
   genuine partial result (a strict generalization of Theorem C with an honest,
   correctly-scoped "either heavy or divisible" dichotomy, **not** a closure), traced for
   circularity and overreach; none found.
4. **New obstruction — honest and complete? way past it the attempt missed?**: done (§6) —
   Theorem H.9 is honest, correctly delimited, and I could not construct a way past it; the
   obstruction is structural (the pole-forcing mechanism cannot use a joint-rate comparison
   once both sides individually satisfy the hypothesis).
5. **Independent numerical reimplementation**: done — three genuinely independent
   computations (a fresh `sympy` re-derivation of H.1's algebra with an untested `η=0.37`;
   `mpmath` arbitrary-precision adaptive quadrature as a third method for H.2's coefficients,
   cross-checked against a fresh third parameter family; a fresh Mehler-identity/strip-bound
   check at random `(s,x,y)` not in the note's own E5). All match.
6. **Citation check**: done (§2.3) — Wang & Zhang arXiv:2312.07940 (Theorem 3.8, fetched and
   quoted directly), Boyd 1984 (WebSearch, bibliographic details confirmed), Briand–Labart
   2014 (WebSearch, confirmed and correctly characterized as non-load-bearing numerics
   literature). One minor, non-load-bearing incompleteness noted (§2.3: the note's citation
   list credits only "H. Wang", omitting co-author L. Zhang) — flagged, not fixed, since it
   does not affect any conclusion and the paper is unambiguously identified by its arXiv ID.

**TODO/PLACEHOLDER/NotImplemented grep**: clean, as stated in §0. **Every numerical claim
traces to real, committed, runnable code** (`a12_hermite_decay.py`, bit-for-bit reproduced),
consistent with this project's own standing concern about uncommitted "verified" numbers.

---

## 8. What I did not push further

- I did not attempt to resolve the "sharpness at the threshold `ρ_spec = γ` exactly"
  question the note itself flags as untreated (§9.3 item 3 of the note) — this is honestly
  labeled as an unaddressed measure-zero boundary case, and resolving it was out of scope
  for a verification pass focused on the claims actually made.
- I did not attempt the "divisible branch is now a dynamics question" handover item (§9.3
  item 1 of the note) — a genuine next-round research direction, not a verification task.
- E6 (the Krawtchouk/tree bridge) and E7 (the divisible-signature comparison) are numerical
  illustrations the note itself labels as qualitative/consistency-only; I confirmed via the
  bit-for-bit script reproduction that they trace to real code and did not independently
  re-derive the Krawtchouk-weight algebra, since no theorem in the note rests on either.

---

## 9. Overall verdict

**CONFIRMED.** Every load-bearing claim in `attempt12_spectral_threshold.md` was
independently re-derived from source — not from the note's own restatement — and holds:

- **Proposition H.1** (exact Fourier expansion, pole location, `r=e^{−kδ}`): re-derived from
  scratch, confirmed at fresh parameters.
- **Proposition H.2** (the sharp, corrected Hermite-decay law): independently computed by a
  third method to `10⁻¹³`–`10⁻¹⁶` agreement; the explicit inequality (not just the rate)
  verified numerically with zero violations across three families; independently
  cross-checked against the general literature (Wang & Zhang, with a hand-verified
  normalization dictionary) — the correction of verifier 2's "geometric" claim to
  "root-exponential" is itself **correct**.
- **Lemma H.3** (Mehler growth bound): independently reverified to 12 digits at fresh random
  parameters.
- **Lemmas H.4–H.5** (strip analyticity, pole forcing, division): standard complex analysis,
  correctly and carefully applied; no gap found on direct attack.
- **Lemma H.6** (rate-preserving propagation): fully re-derived by hand from scratch,
  matching the note's stated inequalities term for term and constant for constant; confirmed
  the claimed absence of any `Θ, L₁`-dependent condition.
- **Theorem H.7 / Corollary H.7′ / Corollary H.8** (the heavy-or-divisible dichotomy, its
  independent second proof of Theorem C, and its adjoint mirror): traced end to end under
  the task's mandated heightened skepticism for "major result" claims; no circularity, no
  overreach, correctly scoped to staged families.
- **Theorem H.9** (the pole-absorption obstruction): checked specifically for overclaiming
  and for a missed way past it; found neither — the negative result is genuine, structural,
  and honestly delimited to defeating a specific proof *strategy*, not the uniqueness
  question itself.
- **Numerics**: the committed script reproduces bit-for-bit; every reported number traces to
  real, runnable code.

**Nothing REFUTED.** One minor, non-load-bearing citation-completeness flag (§2.3: Wang &
Zhang's co-author L. Zhang is not credited in the note's own citation list) is recorded but
not fixed, since it changes no conclusion and the source is unambiguously identified.

**OP-A remains open**, exactly at the boundary attempt 12 itself draws: beyond `τ*`, for the
staged family, a kernel element on either side of the duality pairing must now be
**infinite-chaos** (Theorems C/E.4, rounds 10–11) **and** either **spectrally heavy**
(stage-1 chaos tails decaying no faster in limsup rate than `U_F`'s own sharp spectrum,
`e^{−γ√n}`) **or boundary-divisible** (its boundary trace lying in the `V₀`-ideal, with
strip-analytic bridge-fibers) — and the natural strategy for closing either subsector by a
decay-rate argument alone is now provably a dead end (Theorem H.9), so any further progress
must come from the stage-1 dynamics (the divisible branch, now a genuinely regular-weight
problem) or an entirely new idea (the heavy branch). No object, mechanism, or numerical
trace populating either subsector exists anywhere across rounds 9–12.

---

## 10. Numerics/checks index (this pass)

| what | how | result |
|---|---|---|
| `a12_hermite_decay.py` | fresh foreground re-run, diffed against committed `_out.txt` | bit-for-bit identical (exit 0) |
| Prop. H.1 (Fourier expansion, pole location, `r=e^{-k\delta}`) | fresh `sympy` + independent numerics at untested `η=0.37`, `(η,k)=(0.71,2.3)` | exact match, `10^{-13}`–`10^{-15}` |
| Prop. H.2 coefficients | 3rd method: `mpmath` (dps 40–50) arbitrary-precision adaptive quadrature | matches note's mode-sum to `10^{-13}`–`10^{-16}` |
| Prop. H.2(ii)'s explicit inequality | direct numerical check, 3 families (incl. 1 fresh), 9 `n`-values each | 0/27 violations |
| Lattice-sum lemma inside H.2's proof | 20,000 random `(ξ₁,ξ*)` draws + per-family sweep | never violated, worst ratio 0.980 |
| Lemma H.3 (diagonal Mehler + strip bound) | fresh random `(s,x,y)`, `mpmath` dps=30, N=3000 | 12-digit match; bound holds with margin |
| Lemma H.6 | full hand re-derivation from the variation-of-constants formula, Itô isometry, Minkowski/Cauchy–Schwarz | matches note's display exactly, term for term |
| `γ` for attempt 7's reference family | independent Python recomputation | `1.026539`, matches |
| Wang & Zhang arXiv:2312.07940 | WebFetch, direct | Theorem 3.8 confirmed exactly as cited |
| Boyd 1984, Briand–Labart 2014 | WebSearch, fresh | both confirmed real, correctly characterized |
| TODO/PLACEHOLDER/FIXME/NotImplemented | grep, note + `a12_*.py` | clean |
