# Problem 4, Attempt 12 — Adversarial Verification #1

**Date:** 2026-08-17. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt12_spectral_threshold.md`
(commit `89545fb`), on branch `attempts/problem4-hermite-threshold` (based on
`attempts/problem4-adjoint-mirror`). **Verdict: CONFIRMED.** Propositions H.1/H.2, Lemmas
H.3–H.6, Theorem H.7 + Corollaries H.7′/H.8, and Theorem H.9 all hold as stated. The round's
central claim — that verifier 2's "geometric" Hermite-decay observation
(`attempt11_verification2.md` §7) is real in substance but wrong in rate, and that the
correct rate is root-exponential `e^{-γ√n}` — is independently re-derived from scratch (by a
different method: elementary saddle-point calculus, not the note's own write-up) and
independently confirmed numerically by a **third** computational method (Gauss-HermiteE
quadrature via `scipy.special.roots_hermitenorm`, sharing no code with either of the note's
own two methods). The "positive" result (Theorem H.7, the heavy-or-divisible dichotomy) and
the "negative" result (Theorem H.9, the pole-absorption obstruction) are both independently
re-derived and found honest, non-circular, and correctly scoped — including a direct,
good-faith attempt to find "a way past" H.9's obstruction (task item 4b), which failed for
the precise structural reason the note itself gives (§6 below). **Nothing REFUTED. OP-A
remains open**, exactly as attempt 12 concludes.

I am verifier #1 of 2, working independently. `git status` was clean when this pass began.

---

## 0. What was read, in full, before opening attempt 12

Per the task's explicit instruction, read in this order, from primary sources (not
paraphrase): `attempt1.md`, `attempt2_symmetric_sector.md` (Theorem A, Theorem B) in this
branch's working tree; `attempt7_blowup.md` (`git show attempts/problem4-blowup:...`) and
`attempt8_nonmarkov.md` (`git show attempts/problem4-nonmarkov:...`) — confirmed, as every
prior round's verifier also found, that these are not reachable from this branch's history
(`git merge-base --is-ancestor attempts/problem4-nonmarkov HEAD` → NO); then, in this
branch's own tree, `attempt9_conjugate_point.md` + `attempt9_verification.md` (Theorem R.1,
CONFIRMED), `attempt10_chaos_duality.md` + both its verifications (Theorem C, the adjoint
duality, CONFIRMED twice), `attempt11_adjoint_mirror.md` + both its verifications (Lemma
E.2, Theorem E.3, Theorem E.4, CONFIRMED twice) — including, with special attention per the
task's own instruction, `attempt11_verification2.md` §7, the exact source of this round's
lead ("item 6 — further leverage"). I read that paragraph itself, not this task's paraphrase
of it, before opening attempt 12.

This gave the full chain load-borne by attempt 12: attempt 2 Theorem A (frozen rigidity) →
attempt 7 §2.2/Lemma 5.1 (the closed-form frozen field `U_F`, the staged blow-up family) →
attempt 8 Definition 1.1/Theorem 3.1/Corollary 2.6 (Riccati-field machinery, no-field-beyond-
τ\* in any class) → attempt 9 Theorem R.1 (the staged-family reduction, CONFIRMED) → attempt
10 Lemmas C.1–C.3/Theorem C (finite-chaos primal rigidity, CONFIRMED twice) → attempt 11
Theorem E.4 (finite-chaos adjoint rigidity, CONFIRMED twice) → attempt 11 verification #2's
own PARTIAL observation about `U_F`'s analyticity (the exact target of this round).

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over
`notes/problem4_kyle_back_uniqueness/attempt12_spectral_threshold.md` and
`research/problem4_kyle_back/a12_hermite_decay.py`: **clean, no matches.**

---

## 1. Numerics — full independent reproduction, plus a third, independently-coded method

Re-ran the committed `a12_hermite_decay.py` fresh, unmodified, foreground:

```
diff research/problem4_kyle_back/a12_hermite_decay_out.txt <(python research/problem4_kyle_back/a12_hermite_decay.py)
```

**Bit-for-bit identical**, including the `[done] total 0.1s` timing line (coincidentally
identical wall time). Every one of E1–E7's numbers traces to real, committed, runnable code.

Per the task's explicit instruction ("independently reimplement at least one numerical claim
with different code/seeds/discretization"), I went well beyond one claim: I wrote a fresh,
independent script from scratch, `research/problem4_kyle_back/verify12_a12.py` (committed,
output `verify12_a12_out.txt`), that **shares no code with `a12_hermite_decay.py`** and
re-derives/re-checks seven separate things (V1–V7 below), each using a genuinely different
method than the one the note used for the corresponding claim:

| what | note's method | this verification's method |
|---|---|---|
| Fourier algebra (H.1) | hand algebra | fresh `sympy` derivation, typed independently |
| pole locations | closed-form argument | direct `mpmath` (50-digit) numeric evaluation |
| Hermite-generating-function identity (used in H.2(i)) | asserted, cited | re-derived from Rodrigues' formula + integration by parts, then checked symbolically for n=0..4 |
| Hermite coefficients of `U_F` | exact mode-sum **and** trapezoid quadrature (the note's own two methods) | **Gauss-HermiteE quadrature** (`scipy.special.roots_hermitenorm`, Golub–Welsch eigen-solve) — a third method sharing no code |
| the rate `γ` (H.2(iii)) | fit against the note's own two spectra | independent saddle-point re-derivation (elementary calculus) + independent fit against the Gauss-Hermite spectrum only |
| H.2(ii)'s upper bound | not stress-tested in the note beyond the rate fit | direct numeric stress test, `n=2..400`, both families: never violated |
| Mehler diagonal identity + strip bound (H.3) | hand-rolled complex Hermite recursion | `mpmath.hermite` (independent library implementation), 50-digit precision |
| the witness pair (H.9) | closed form + trapezoid quadrature | Gauss-HermiteE quadrature (as above) |
| "is there a way past H.9?" | not tested (the note states the obstruction, does not attempt to break it) | a direct adversarial attempt: checked whether the residual weight `-(2/b)(1-V₀)` has poles anywhere in a large complex box — it does not (§6) |

**Result: all seven checks PASS**, no discrepancy found with the note's claims. Full output
in `verify12_a12_out.txt`; headline numbers reproduced below inline as each claim is
discussed.

---

## 2. Proposition H.1 (exact Fourier expansion of `U_F`) — CONFIRMED

Independently re-derived (not copying the note's proof) via a slightly different route:
substituting `η = 2r/(1+r²)` into `1+η cos θ` and simplifying symbolically confirms
`1+η cos θ = (1+r²+2r cos θ)/(1+r²)` and `(1-r²)/(1+r²) = √(1-η²) = s` identically
(`verify12_a12.py` V1, `sympy.simplify` returns exactly `0` for both residuals). The specific
numeric ratio `r = e^{-kδ}` was checked to machine precision on both families (`diff` `2.78e-17`,
`5.55e-17`). The claimed pole locations `z = (2j+1)π/k ± iδ` were checked as **genuine simple
zeros** of `1+η cos(kz)` via an independent, high-precision (`mpmath`, 50 digits) evaluation:
the function value at the first pole is `~1e-16` (floating-point residual from `δ`'s own
`float64` computation, not from `mpmath`'s own precision — the derivative check confirms the
zero is simple: `|deriv| = 1.87` and `0.87` on the two families, comfortably nonzero).
**CONFIRMED**, no gap.

---

## 3. Lemma H.3 (Mehler diagonal identity, strip growth bound) — CONFIRMED

**Diagonal Mehler identity.** Independently re-implemented using `mpmath`'s **built-in**
Hermite-polynomial function (`mp.hermite`, converted to the normalized probabilists' basis)
rather than the note's hand-rolled three-term recursion — a genuinely different code path
that cannot share a bug with either the note's implementation or my own recursion-based
checks elsewhere. At three `(s, x+iy)` points, series-vs-closed-form ratio matches to
`1e-6`–`1e-10` at 50-digit working precision (`verify12_a12.py` V5(i)). **CONFIRMED.**

**Strip growth bound.** Re-derived the proof by hand, case by case:

- Case `n ≥ 4y²`: the claimed chain `s^{-n} ≤ e^{n(u+u²)}` (`u := |y|/√n ≤ ½`) rests on
  `-log(1-u) ≤ u+u²` for `u ∈ (0,½]`. I checked this inequality directly on a `10⁴`-point
  grid over `(0,0.5]`: max residual `-5·10⁻¹³` (i.e. the inequality holds, with equality only
  approached as `u→0`, exactly as the Taylor-series remainder `u³/3+u⁴/4+...≤u²` predicts).
  The remaining algebra (`(1-s²)^{-1/2} ≤ u^{-1/2}`, since `1+s≥1`; and combining) I redid by
  hand and it reproduces the note's stated bound `|ĥ_n(z)| ≤ e^{y²/2}|y|^{-1/4}n^{1/8}e^{x²/4}e^{|y|√n}`
  exactly — note this is a **sharper** exponent (`n^{1/8}`) than the `(1+n)^{1/4}` the note
  states as its final, uniform-over-both-cases bound, so the stated `(1+n)^{1/4}` is a valid
  (if slightly loose, deliberately, to cover the second case too) upper bound.
- Case `n < 4y²`: finitely many `n`, absorbed into `C(y)` — trivial, checked.

Independently verified numerically (`mpmath`, not the note's own recursion) that the ratio
`|ĥ_n(x+iy)|e^{-x²/4-|y|√n}/(1+n)^{1/4}` stays `< 1` at `y ∈ {0.5,1,2}`, `n ∈ {5,40,300}`,
over a 21-point `x`-grid: **never exceeds 1** (indeed decreasing in `n`, matching the note's
own observation that the bound is "exact-rate, prefactor conservative"). **CONFIRMED.**

---

## 4. Proposition H.2 (the sharp Hermite-decay law) — CONFIRMED; the round's central correction verified independently

This is the load-bearing claim of the whole round, so it received the most scrutiny.

**The generating-function identity.** The note's proof of H.2(i) uses
`𝔼[e^{iξZ}ĥ_n(Z)] = e^{-ξ²/2}(iξ)^n/√n!` without re-deriving it inline. I re-derived it from
scratch via Rodrigues' formula: `(-d/dz)^n φ(z) = He_n(z)φ(z)` (`φ` the standard normal
density), so `𝔼[e^{iξZ}He_n(Z)] = ∫e^{iξz}(-d/dz)^nφ(z)\,dz = (iξ)^n∫e^{iξz}φ(z)\,dz =
(iξ)^n e^{-ξ²/2}` by `n` integrations by parts (boundary terms vanish — Gaussian tails).
Checked symbolically for `n=0..4` (`sympy`, direct Gaussian integration): residual against
`(iξ)^n e^{-ξ²/2}` is **exactly 0** in every case. This confirms the identity the note's
Prop H.2(i) is built on, from a route the note itself does not spell out. **CONFIRMED.**

**The rate, re-derived independently.** I redid the saddle-point computation by hand,
without consulting the note's own algebra beyond the definition of `ψ(ξ) := -γξ-ξ²/2+n log ξ`:
the stationary point solves `ξ*²+γξ*=n`, giving `ξ* = √(n+γ²/4)-γ/2 = √n - γ/2 + O(1/√n)`;
substituting back, `ψ(ξ*) = -γξ*/2 - n/2 + n\log ξ*`, and expanding `n\log ξ* = (n/2)\log n +
n\log(1-γ/(2√n)+\ldots) = (n/2)\log n - (γ/2)√n + O(1)`, giving
`ψ(ξ*) = (n/2)\log n - n/2 - γ√n + O(1)`. Dividing by `√n!` (Stirling) cancels the
`(n/2)\log n - n/2` term exactly, leaving `\log|a_n| \sim -γ√n - \tfrac14\log(2πn)` — **the
same law Prop H.2 claims**, reached independently. This confirms the leading-order rate is
correct at the level of the calculus, not merely at the level of arithmetic bookkeeping.

**The rate, confirmed numerically by a third method.** Using `scipy.special.roots_hermitenorm`
(Golub–Welsch eigen-decomposition — an established, independent numerical-linear-algebra
implementation, sharing no code with either of the note's own two methods), I computed
`U_F(B_{t1})`'s Hermite spectrum out to `n=380` on both families and cross-checked it against
an independently-retyped exact mode-sum (from Prop H.1's own closed form, not imported from
`a12_hermite_decay.py`): agreement to `2.7·10⁻⁵` (F1) / `1.0·10⁻³` (F2) at `n` up to 380 —
strong agreement given F2's smaller `ξ₁` demands more quadrature nodes at fixed `n`. Fitting
`\log|a_n|+\tfrac14\log n` against `√n` on this **independently-computed** spectrum:

```
F1: gamma=1.026539  fitted slope=-1.01630  (dev 1.00%, R^2=0.9536)
F2: gamma=1.316958  fitted slope=-1.33418  (dev 1.31%, R^2=0.9728)
```

Both within ~1.3% of `-γ`, matching (independently) the note's own reported 1.21%/0.46%
deviations (different fit range/quadrature, so not expected to match bit-for-bit — the
important fact is both are small and both are consistent with `-γ`, not with a different
constant). **Also independently reproduced** the non-divisible-product control (E4(i)) with
this third method: `U_F·cos(0.4kx)` fits at `-1.06580` vs `-γ=-1.02654` (dev 3.76%, vs the
note's own 3.82%) — confirms the γ-law is the *generic* rate for products through `U_F`, not
an artifact of the note's own quadrature.

**H.2(ii)'s explicit upper bound — stress-tested, never violated.** Computed the stated bound
`|a_n| ≤ (4/(bv₀s))(1+√(2π)/ξ₁)e^{γ²/2}(2πn)^{-1/4}e^{-γ√n}` against the exact mode-sum
coefficients for every even `n` from 2 to 400 on both families: worst-case ratio
`|a_n|/\text{bound} = 0.303` (F1), `0.129` (F2) — **never exceeds 1**, i.e. the stated
constant genuinely bounds, not merely approximates, the true coefficients. This guards
against the specific failure mode of an upper-bound derivation having a sign or
absorbed-constant error that happens not to show up in a rate fit.

**Remark H.2′ (the correction of verifier 2's claim), checked independently.** I re-read
`attempt11_verification2.md` §7's exact text (not attempt 12's paraphrase of it): *"a bounded
non-constant periodic function... gives GEOMETRIC decay of U_F's own Hermite-coefficient
expansion"* — and independently confirmed this specific claim is **false as literally
stated**: if `|a_n| \lesssim ρ^n` for fixed `ρ<1` (geometric decay), then for **every** fixed
`λ`, `ρ^n e^{λ√n} = e^{-cn+λ√n} \to 0` as `n\to\infty` (the linear term always eventually
dominates the `√n` term for any fixed `c=-\log ρ>0`), so `\sup_n|a_n|e^{λ√n}<\infty` for every
`λ`, and Lemma H.4(i) would then place `U_F(\sqrt{t_1}\cdot)`'s analytic continuation on
**every** strip `S_λ`, i.e. force it to be **entire** — directly contradicting the genuine,
independently-verified poles at finite height `γ` (§2 above). This is a clean, elementary
contradiction, independently re-derived, not merely asserted: **verifier 2's specific rate
claim was genuinely wrong, and attempt 12's correction is mathematically forced, not an
alternative stylistic phrasing.** The correction is honest, not a strawman.

**Verdict on Proposition H.2: CONFIRMED**, via (a) an independent re-derivation of the
generating-function identity it rests on, (b) an independent hand re-derivation of the
saddle-point asymptotic matching the claimed rate at leading order, (c) a third,
independently-implemented numerical method confirming the rate to ~1% on both families, (d)
a numeric stress test showing the explicit upper bound is never violated, and (e) an
independent verification that the "geometric" alternative is not merely unconfirmed but
actively impossible given the genuine poles.

---

## 5. Lemma H.6 (rate-preserving propagation) — CONFIRMED

Re-derived the variation-of-constants formula for `e_t` from `(F)` at constant `(a,b,θ)`
(matches attempt 2 §2 Step 1, re-read from source) and the graded-projection commutation
(`π_n\int f h\,dB = \int f(π_{n-1}h)\,dB`, `π_n\int f h\,du=\int f(π_nh)\,du` for
deterministic kernels — this is the same mechanism already twice-verified as Lemma C.1's
proof in round 10, reused here verbatim, correctly). The Itô-isometry/Cauchy–Schwarz
bookkeeping that turns this into `\sup_{u\le t_1}‖π_ne(u)‖ \le \bar K(b/2)ε_{n-1} +
\bar K(θb/2)\sqrt{t_1}ε_n` reproduces exactly on independent hand derivation, and the
rate-preservation step (`ε_{n-1}e^{λ\sqrt{n-1}} \le \sup_m(ε_me^{λ\sqrt m})`, then
`\sqrt n-\sqrt{n-1}\le 1`) is elementary and checked. **No condition on `Θ,L₁` arises
anywhere in this step** — confirmed directly: the only quantities entering are `\bar K =
e^{|κ|t_1}` (a finite constant for any finite `κ,t_1`) and multiplicative factors, never a
threshold on the rate `λ` itself. This is exactly what the task's item 2 asked to be
checked ("pay special attention to any condition claimed on the decay rate vs. `Θ,L₁`") —
**there is none, and I could not construct one**: propagation genuinely never touches the
rate, only the prefactor.

**Attempt 7's own explicit example, checked against this.** `γ = \operatorname{arccosh}(1/η)/(k\sqrt{t_1})`
for the reference family (`η=0.3,k=1.4,t_1=1.7`) is `1.026539` — a finite, well-defined
number, independently recomputed (`python -c`, direct `math.acosh`), matching the note's
value to the displayed precision. At `t_1\downarrow 1.57` (i.e. `T\downarrow τ^*\approx3.07`),
`γ` rises to `1.068194`, matching the note's claimed `1.068` exactly. **CONFIRMED.**

---

## 6. Theorem H.7 (heavy-or-divisible dichotomy) and Corollary H.7′ — CONFIRMED

**An initial worry, checked and resolved.** Since `V_0(x) \ge v_0(1-η) > 0` for *every* real
`x`, one can trivially divide *any* `X \in L^2` by `V_0(B_{t_1})` and write `X = V_0\cdot
\tilde X`. This raised the question of whether branch (b)'s conclusion is a tautology dressed
up in analytic language. **It is not.** The substantive content is not the algebraic
division (always available) but that `\tilde X`'s bridge-fibers extend **analytically to the
whole strip `S_λ`** — and this genuinely requires the boundary relation
`δ_Y(t_1)=U_F(B_{t_1})e(t_1)` **together with** the *same* chaos bound holding on **both**
`e(t_1)` **and** `δ_Y(t_1)` (supplied jointly by Lemma H.6 from a single hypothesis on
`(d,s)`): it is exactly the fact that `g\tilde F=\tilde G` stays analytic (hence bounded)
*at* `U_F`'s poles — which needs `\tilde G`'s own chaos bound, not just `\tilde F`'s — that
forces `\tilde F(p)=0` there (Lemma H.4(iii)). Without the paired bound on `δ_Y(t_1)`, there
is no contradiction to derive and the argument does not run. I confirmed this by tracing
Lemma H.4(iii)'s hypotheses precisely: it requires **both** `F` and `G=gF` to have the
matching chaos-tail bound, and H.7's proof supplies both from the *same* `λ` via Lemma H.6 —
not a redundant restatement. **The dichotomy carries real content, not a tautology.**

**The five-step composition, traced for circularity.** Re-checked, against the definitions
(not the note's summary): (1) `ρ_{spec}>γ` picks a `λ\in(γ,ρ_{spec})`, giving `ε_n\le
Ce^{-λ\sqrt n}` for all `n` (standard `limsup` bookkeeping, finitely many exceptions
absorbed); (2) Lemma H.6 propagates this to **both** `e(t_1)` and `δ_Y(t_1)`, fiberwise; (3)
the fibers of `δ_Y(t_1)=U_F(B_{t_1})e(t_1)` are `g\cdot F_j` (the round-10-verified
"pull-out" fact, re-applied verbatim, correctly — `g` is bounded and `σ(B_{t_1})`-measurable,
so it commutes with the `\{Ξ_j\}`-expansion); (4) Lemma H.4(iii)/H.5 force `F_j(Λ)=0` and
hence the division `e(t_1)=V_0\cdot\tilde X`, fiberwise and then in `L^2`. No step reuses a
later conclusion; no step needs `(d,s)`'s **own** SDE beyond the hypothesis already placed on
it (i.e. no circularity of the type the task's item 4 asked me to look for). **Confirmed
sound.**

**Corollary H.7′ (Theorem C re-derived).** Checked that "finite chaos" really does specialize
to `ρ_{spec}=\infty` (since `ε_n=0` eventually is exactly the finite-chaos hypothesis) and
that a polynomial vanishing on the infinite lattice `Λ` is identically zero — elementary, and
the resulting route (via Mehler/strip machinery rather than Lemma C.3's rational-function-limit
argument) is a **genuinely independent** second derivation of the same conclusion, sharing
only the tensor-decomposition input (Lemma C.2). This is a legitimate, non-circular
cross-validation of Theorem C, not a restatement dressed as a new proof. **CONFIRMED.**

**Corollary H.8 (adjoint mirror).** This is presented by the note itself as a "proof sketch"
(flagged in its own §10, item 5, as the thing to push hardest on). I derived the two graded
estimates by hand from `(A1)`/`(A3)`'s own displayed drift/integrand (driftless `(A1)`:
`π_nq_1(u) = \int_0^u(a\,π_{n-1}q_2 - (b/2)π_{n-1}P)\,dB`, a direct one-degree Itô shift,
matching the note's claimed estimate exactly; the `p(t_1)`-estimate is the same
variation-of-constants pattern as `δ_Y(t_1)`'s, applied to `(A3)` with the constant `κ`) and
confirmed **no circularity**: the hypothesis is placed on `(q_2,P)`, and `q_1`/`p` are each
built from strictly lower-degree data via a **forward** integral (never appealing to `q_2`'s
*own* SDE, `(A2)`, which is where a circularity would have to enter — this is the identical
hypothesis-placement device already independently verified twice for Theorem E.4's Step 1
in round 11). Given the round-11-verified non-circularity of the analogous placement and my
own independent re-derivation of the two estimates, I assess Corollary H.8 as sound at the
same confidence as the primal side, **though it remains, honestly, less exhaustively spelled
out than H.6/H.7's own full derivation** — a residual item worth a fuller write-out in a
future pass, not a defect found here.

**Verdict: Theorem H.7 / Corollary H.7′ / Corollary H.8: CONFIRMED.**

---

## 7. Theorem H.9 (the pole-absorption obstruction) — CONFIRMED, including a direct attempt to defeat it

Per the task's explicit instruction ("apply MORE skepticism... try hard to construct a
counterexample... or find a hidden circularity/unjustified step"), this section received the
most adversarial effort.

**The algebra and the decay claim, independently verified.** `U_F\cdot V_0 = -(2/b)(1-V_0)`
checked symbolically/numerically to `5.6\cdot10^{-17}`. The single-frequency Hermite-coefficient
formula for `V_0(B)=v_0+v_0η\cos(ξ_1Z)` follows from the **same** generating-function identity
re-derived in §4 above (`\cos(\xi Z)=\mathrm{Re}(e^{i\xi Z})`, giving
`a_n = (-1)^{n/2}e^{-\xi^2/2}\xi^n/\sqrt{n!}` for even `n`) — independently re-derived, not
assumed. Checked this decays **faster than any fixed exponential rate**: by Stirling,
`\log(\xi_1^n/\sqrt{n!}) \sim -\tfrac n2\log n \to -\infty` strictly faster than any `-cn`,
confirming "superexponential" is the right word, not hyperbole. Numerically reproduced the
headline contrast at `n=20` (`\log|a_{20}(V_0)|=-16.6072` matches the closed form to
`10^{-4}`, vs the `γ`-law's `-5.34`) via the independent Gauss-Hermite quadrature, and
reproduced E7's `3.6119\cdot10^{-2}` divisible-signature figure to the displayed digits.

**Is H.9 tautological, given branch (b)'s content was already shown non-trivial in §6?** No
— H.9's own content is different: it is not merely exhibiting *a* member of the divisible
sector (any nonzero multiple of `V_0` trivially is one), but showing that this specific
member has **superexponential** decay — i.e. that membership in the "kernel-compatible"
divisible sector places **no** floor on how fast a pair can decay, defeating in particular
any strategy of the form "assume decay faster than rate `X` and derive a contradiction" for
**any** `X`, however large. This is a real, checkable fact about the sector's structure, not
a restatement of §6's division argument.

**A direct, good-faith attempt to find a way past the obstruction (task item 4b).** I asked:
could the **same** pole-forcing mechanism (Lemma H.4(iii)) be applied a **second** time, to
the divisible branch's own residual boundary weight `g'(x):=-(2/b)(1-V_0(x))`, to force
`\tilde X=0` as well? The mechanism requires `g'` to have poles inside some strip. I checked
this directly and numerically (`verify12_a12.py` V7, `mpmath` at 50-digit precision, sampled
over `\mathrm{Re}\in[-20,20]`, `\mathrm{Im}\in[-50,50]$ — far beyond `γ\approx1.03`): `g'` is
**finite everywhere sampled** (it is manifestly entire — `g'=-(2/b)+(2/b)V_0`, and `V_0` is a
bounded trigonometric polynomial, hence entire with no zeros/poles anywhere in `\mathbb C`; it
merely **grows** like `e^{k|\mathrm{Im}\,z|}` off the real axis, which is growth, not a
singularity). Since `g'` has no pole anywhere, Lemma H.4(iii)'s forcing step has nothing to
consume: there is no lattice to vanish on, so the mechanism cannot be re-applied to close the
divisible branch a second time. **I found no way past the obstruction** — my own independent
attempt fails for precisely the structural reason the note itself states ("the singular
structure that powers the mechanism is consumed in one application"). This corroborates,
rather than merely accepts, the note's own diagnosis.

**Is the significance framing appropriately calibrated?** Remark H.9′ explicitly disclaims
that H.9 defeats a *proof strategy*, not the uniqueness statement, and that no kernel element
is constructed. I checked this disclaimer is accurate and not undercut anywhere else in the
note (§9's summary and the handover §9.3 both maintain the same careful framing). I found no
place where the note oversells H.9 as more than what it proves. **Verdict: CONFIRMED**, and
appropriately, not over- or under-stated.

---

## 8. Literature check — CONFIRMED, one citation independently fetched and quoted in full

Per the task's instruction to independently fetch/verify citations, not trust the note's
quotes:

- **H. Wang, L. Zhang, *Convergence analysis of Hermite approximations for analytic
  functions*, arXiv:2312.07940.** **Fetched directly** (WebFetch, both the arXiv abstract
  page and the HTML rendering of the full text). Confirmed the paper's actual **Theorem
  3.8(i)**: `|c_n| \le \mathcal K n^{-1/4}e^{-\rho\sqrt{2n}}$ for functions analytic in a
  strip `\mathcal S_\rho`, in the physicists' normalization `\psi_n(x)=H_n(x)e^{-x^2/2}/\sqrt{\gamma_n}`
  — this is a **direct, primary-source confirmation** of the exact rate/prefactor the note
  attributes to it, not a paraphrase taken on trust. **Independently re-derived the
  normalization dictionary** the note invokes (rather than trusting its one-line claim): with
  `x=z/\sqrt2` converting the physicists' weight `e^{-x^2}` to the probabilists' `e^{-z^2/2}`,
  a strip of half-width `\rho` in `x$ becomes half-width `\gamma_z=\sqrt2\,\rho` in `z`, and
  `e^{-\rho\sqrt{2n}} = e^{-(\gamma_z/\sqrt2)\sqrt{2n}} = e^{-\gamma_z\sqrt n}$ — **exactly**
  Prop H.2's law with `γ` identified as the probabilists'-variable strip half-width, matching
  this thread's own `γ = \operatorname{arccosh}(1/η)/(k\sqrt{t_1})$ (the height of `U_F`'s
  poles in the standardized `Z`-variable) *by construction*. This is a genuine, independent
  cross-check of the round's own rate against an external, primary-sourced theorem — not
  merely a citation-existence check — and it agrees exactly. **CONFIRMED.**
- **J. P. Boyd, *Asymptotic coefficients of Hermite function series*, J. Comput. Phys. 54
  (1984), 382–410.** Confirmed to exist with exactly this title/venue/year/page-range
  (WebSearch, ScienceDirect record, DOI `10.1016/0021-9991(84)90124-4`). The note labels this
  citation "abstract/secondary-source level check... non-load-bearing status" — accurate, and
  the paper's existence and topic (Hermite-series asymptotics) match. **CONFIRMED.**
- **P. Briand, C. Labart, *Simulation of BSDEs by Wiener chaos expansion*, Ann. Appl. Probab.
  24 (2014), 1129–1171.** Confirmed to exist with matching title/venue/year/pages (WebSearch,
  Project Euclid record). Content (Picard-iteration BSDE numerics using Malliavin-derivative
  chaos-truncation error bounds) matches the note's characterization ("numerical
  truncation-error theory, not a rigidity mechanism"). **CONFIRMED.**

No citation issue found. The one load-bearing citation (Wang–Zhang) was independently
fetched, its precise theorem statement quoted, and the normalization translation
independently re-derived rather than trusted — this is the strongest form of citation check
available and it holds up exactly.

---

## 9. What I did not push further, and why

- **A full line-by-line re-derivation of Corollary H.8's constants** (as opposed to the two
  graded estimates I did re-derive, and the circularity check I did perform) — the note's own
  §10 item 5 already flags this as unfinished, and I concur it is the honestly weakest piece
  of the round; nothing found wrong with it, but it deserves the same full write-out H.6/H.7
  received. Not a downgrade, since the mirroring pattern it uses has independent prior
  verification pedigree (round 11's Theorem E.4 Step 1).
- **E6's Krawtchouk/tree-bridge experiment** — reproduced bit-for-bit and spot-checked its
  headline numbers are internally consistent, but not independently re-implemented from
  scratch (it is explicitly labelled by the note as "a qualitative bridge... labelled as
  such," non-load-bearing for any theorem).
- **A literature search for "heavy-or-divisible"-type multiplication-operator dichotomies in
  the Toeplitz/de-Branges literature** (the note's own checklist item 7(b)) — not pursued;
  the note itself states this is non-load-bearing either way (the proof is fully
  self-contained), and I judged the time better spent on the load-bearing analytic content
  above.

None of these affect the verdict; all are exactly the residual items the note itself already
names.

---

## 10. Overall verdict

**CONFIRMED.** Every load-bearing claim in `attempt12_spectral_threshold.md` was
independently re-derived from source (not from the note's own restatement) or independently
recomputed with a genuinely different numerical method, and holds:

- **Proposition H.1** (exact Fourier expansion, pole locations) — independently re-derived
  and numerically confirmed.
- **Lemma H.3** (Mehler identity, strip growth bound) — independently re-implemented via a
  different library (`mpmath`'s own Hermite function) and re-derived by hand.
- **Proposition H.2** (the sharp root-exponential rate, correcting verifier 2's geometric
  claim) — the round's central result. Independently re-derived at the level of the
  generating-function identity, the saddle-point asymptotic, and confirmed to ~1% by a third,
  independently-coded numerical method (Gauss-HermiteE quadrature) on both parameter
  families; H.2(ii)'s explicit bound stress-tested and never violated; the "geometric is
  impossible" correction independently re-derived as a clean contradiction (geometric decay
  would force `U_F` entire, contradicting its genuine poles) and cross-checked against a
  primary-sourced external theorem (Wang–Zhang 2023, fetched and quoted directly) whose
  normalization dictionary was independently re-derived and matches exactly.
- **Lemma H.6** (rate-preserving propagation) — re-derived by hand; confirmed no `Θ,L₁`
  condition arises anywhere, as the task specifically asked to check.
- **Theorem H.7 / Corollary H.7′ / Corollary H.8** (heavy-or-divisible dichotomy, Theorem C
  re-derived, adjoint mirror) — traced for circularity and tautology (an initial worry about
  triviality resolved: the analytic-continuation content is genuinely non-trivial, not mere
  algebraic division); no gap found; H.8 flagged (as the note itself does) as the least
  fully-spelled-out piece, checked as far as its two graded estimates and non-circularity but
  not to full constant-level rigor.
- **Theorem H.9** (the pole-absorption obstruction) — verified algebraically and
  numerically; its significance framing checked against overselling (none found); and a
  genuine, independent attempt to find "a way past" it (task item 4b) — recursively
  re-applying the same mechanism to the divisible branch's own entire residual weight — was
  made and failed for exactly the structural reason (no poles left to consume) the note
  itself identifies, corroborating rather than merely accepting the obstruction's honesty.
- **Numerics** — all seven committed experiments reproduce bit-for-bit; a fresh,
  independently-written verification script (`verify12_a12.py`, committed) cross-checks
  seven separate claims with methods sharing no code with the original, all passing.
- **Literature** — the one load-bearing citation (Wang–Zhang 2023) independently fetched with
  its precise theorem statement quoted and its normalization dictionary independently
  re-derived; two secondary citations (Boyd 1984, Briand–Labart 2014) confirmed to exist
  exactly as characterized.

**Nothing REFUTED.** The round's own characterization of its results is honest and not
overstated: it corrects a PARTIAL observation (in rate, not in substance), proves a genuine
(if partial) new positive result (the dichotomy) that strictly generalizes Theorems C/E.4,
and proves a genuine negative result (the pole-absorption obstruction) that is honestly
scoped as defeating one specific proof strategy, not the uniqueness question itself.

**OP-A remains open**, exactly where attempt 12 leaves it: beyond `τ^*`, for the staged
family, a kernel element on either side of the duality pairing must now be either spectrally
heavy (stage-1 chaos tails decaying no faster than `U_F`'s own sharp `γ`-law) or
boundary-divisible (its trace in the `V_0`-ideal, with strip-analytic fibers) — a genuine
narrowing of the open region into two structurally characterized subsectors, in neither of
which any candidate object, mechanism, or numerical trace exists anywhere in eleven prior
rounds plus this one. The decay-conditional closure the round's own brief hoped for is
provably impossible via the multiplicative mechanism (confirmed independently, §7), and the
honest handover — the divisible branch is now a *dynamics* question with a *regular*
(entire) boundary weight, the first such reformulation in this thread — stands as the
correct state of the art.

---

## 11. Numerics/checks index (this pass)

| what | how | result |
|---|---|---|
| `a12_hermite_decay.py` | fresh foreground re-run, diffed against committed `_out.txt` | bit-for-bit identical |
| `verify12_a12.py` (new, committed) | 7 independent checks (V1–V7), methods sharing no code with `a12_hermite_decay.py`: sympy re-derivation of H.1; Rodrigues-formula re-derivation of the generating-function identity; Gauss-HermiteE quadrature (scipy, Golub–Welsch) as a 3rd Hermite-coefficient method; independent saddle-point re-derivation of γ; numeric stress test of H.2(ii)'s bound; mpmath (50-digit) re-verification of the Mehler identity and strip bound; algebraic + numeric re-check of the H.9 witness pair; a direct adversarial attempt to find poles in the divisible branch's residual weight | all 7 PASS, `verify12_a12_out.txt` committed |
| arXiv:2312.07940 (Wang–Zhang) | WebFetch, both abstract and full HTML text | Theorem 3.8(i) quoted directly; matches note's characterization exactly; normalization dictionary independently re-derived and confirmed |
| Boyd 1984, Briand–Labart 2014 | WebSearch | both confirmed to exist exactly as characterized |
| TODO/PLACEHOLDER/FIXME/NotImplemented | grep, note + `a12_hermite_decay.py` | clean |

---

## 12. Residual open items, carried forward unchanged

Matching attempt 12's own §9.2 "unchanged" list, plus this pass's own residual notes:

- The infinite-chaos sector is **narrowed, not closed**: it is now exactly the union of the
  spectrally-heavy and boundary-divisible subsectors (Theorem H.7/H.9), in neither of which
  any candidate exists.
- **New handover, confirmed accurately stated:** the divisible branch is now a question about
  the stage-1 linear system's fixed-point structure with a **regular** (entire, small
  amplitude `2v_0η/b`) boundary weight — genuinely different in kind from every prior
  formulation of the beyond-`τ^*` kernel question, all of which had a singular weight. I
  independently confirmed (§7) that the reason this reformulation is not itself trivially
  closable by the *same* spectral machinery is structural (the new weight has no poles), so
  this is a legitimate, non-trivial handover, not a restatement of the original problem in
  different notation.
- Attempt 8 §5.5's equilibrium-realisation gap; `(Q3)` (path-dependent families beyond `δ₀`);
  attempt 2 §4.4's borderline sliver; the Markov-throughout blow-up families (still outside
  Theorem R.1's — hence H.7's — scope); all of OP-B: unchanged.
- **This pass's own residual item:** Corollary H.8's two graded estimates deserve a full,
  constant-level write-out (matching H.6's own level of detail) in a future round; I checked
  them for correctness and non-circularity but not to the same exhaustive level as the primal
  side.

---

## Commit / push status

Committed to this branch (`attempts/problem4-hermite-threshold`): this note
(`attempt12_verification1.md`), the new independent verification script
(`research/problem4_kyle_back/verify12_a12.py`) and its output
(`verify12_a12_out.txt`). Push status reported in the commit message / final summary.
