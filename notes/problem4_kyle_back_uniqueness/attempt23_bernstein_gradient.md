# Problem 4, Attempt 23 — a Bernstein estimate closes the gradient half of Conjecture R: an a priori exponential bound on ‖∂ₓu‖ along every classical branch, with the transport cross-term killed by the sum functional and the quasilinear terms capped by the branch's own order-preservation identity

**Date:** 2026-08-21. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–22. Code (all new this round, in `research/problem4_kyle_back/`):
`a23_bernstein_check.py` (S1 sympy guard for the closed forms of S = ∂ₓσ and R = ∂ₓX̄ by
implicit differentiation; S2 sympy guard for the Φ-evolution identity; S3 Monte-Carlo of
the assembled interior-max inequality plus the three structural facts it uses, 3·10⁴
draws per model over gradient magnitudes up to 10⁶ and gradient-derivative magnitudes up
to 10⁸; S4 logit-grid PDE solve of both benchmark branches — the first committed grid
that resolves the boundary layer — measuring sup|w| against the exact boundary-ODE trace
→ `a23_bernstein_check_out.txt`).

**Task, as set for this round.** Attempt 22 (twice CONFIRMED) reduced Gap G2 to (REG)
alone and left one precisely-stated quantitative question, its §6.3 **Conjecture R**:

> for admissible H ∈ C², locally uniformly convex on [−2, 2], the maximal classical
> branch has ‖∂ₓu(τ,·)‖_∞ ≤ C₁(H)e^{C₂(H)τ} for all τ — i.e. gradient growth is
> governed by the boundary ODEs and never blows up in finite time.

The brief: attack Conjecture R directly by a Bernstein-type estimate — differentiate
once more, run a maximum principle on the squared gradient (or an exponentially weighted
version), and either close it (globally or under a clearly-stated auxiliary condition),
refute it (an explicit faster-than-exponential blow-up), or land a genuinely sharper
partial result.

---

## 0. Summary of results

**Verdict in one paragraph.** The Bernstein estimate **closes**, and the closure is
clean enough to be uncomfortable — which is why the largest share of this note is spent
stress-testing it. **Theorem G.6 (PROVEN, new — the round's headline):** for N = 2 and
any admissible H ∈ C² with β₀ := inf_{[−2,2]}∂²H > 0, every branch satisfying (REG°) on
[0,T] obeys the *a priori* bound

> **‖∂ₓu(τ,·)‖_∞ ≤ √(2K)·e^{λτ/2} for all τ ∈ [0,T]**, with λ = λ(Θ, L₁, β₀) and
> K ≤ max{1, 2/(9e²Θ²)} fully explicit, independent of T and of the branch.

That is: **first-derivative finite-time blow-up along classical branches is impossible —
the qualitative content of Conjecture R, its "never blows up in finite time" clause, is
a theorem.** The mechanism is a Bernstein maximum principle for the *sum* functional
Φ := ½(w₁² + w₂²), and it closes for exactly three structural reasons, all of which
became available only in attempts 21–22: (i) *the sum functional kills the transport
cross-term* — the unbounded, both-gradients-carrying part of S = ∂ₓσ (the term attempt
22 §6.3 identified as the obstruction: "at an extremum of any scalar functional of
(g₁,g₂) the other gradient combination survives unsigned") enters the Φ-equation
*only* through the common transport coefficient multiplying ∂ₓΦ, which vanishes at an
extremum of Φ — while the individual gradients w_i′ do *not* vanish there, so the good
Bernstein term −½Σ(σw_i′)² survives intact to absorb everything else; (ii) *the
branch's own order-preservation identity caps every quasilinear coefficient* — under
the now-proven signs (Theorem S.1), Corollary S.2(iii)'s Ẑ¹ > Ẑ² is literally
**(|w₁| + w₂)·σ = 2 − (Ẑ¹−Ẑ²) < 2** (Lemma G.1): the product of the gradient size and
the diffusion is self-limiting, and this single inequality tames all the would-be
super-quadratic terms (a σ²M-coefficient cross term that defeats classical scalar
Bernstein becomes ≤ a bounded multiple of M|p|); (iii) *the weight ρ_gen ≥ 1 + β₀χM*
(local uniform convexity + signs) bounds the mismatched β-weighted terms. Every
surviving bad term is ≤ C·M|p| + C(1 + Φ) with C explicit in (Θ, L₁, β₀); Young against
−½|p|² leaves λΦ ≤ C₀ + C₁Φ at any interior max of e^{−λτ}Φ, and the boundary lines
carry the explicit ODE values of Lemma B.1. Machine guards: the two exact identities
(sympy, residuals identically 0) and the fully-assembled max-point inequality
(Monte-Carlo, 3·10⁴ draws per model over eight orders of magnitude, worst margin
positive, and the three structural facts verified on every draw). **What is NOT
proven:** the *sharp-rate* half of Conjecture R — the proven rate λ/2 is explicit but
enormously larger than the conjectured boundary rate max(q₀², q̃²); the numerics (S4,
the first boundary-layer-resolving grid in the thread) support the sharp form —
sup_x|w₁| tracks the boundary trace at ratio 1.005–1.022, peaking near τ ≈ 1 and
*decreasing* toward 1 as τ grows — and it is left as the (now purely quantitative)
open refinement. Consequences: (REG) loses its first-derivative clause (Corollary
G.8); the G2-failure channel narrows again — after Corollary S.4 removed sign-loss,
Corollary G.9 removes gradient blow-up: **an OP-A counterexample through G2 must now
be a second-derivative/classicality failure with signs AND first derivatives provably
tame up to it**; and the surviving analytic question is an intrinsic second-derivative
bound (‖σ∂ₓ²u‖_∞, the exact quantity attempt 21's field needs as û ∈ L^∞) plus
classical continuation — stated precisely, with the structural observation that makes
it look tractable (S and R are *algebraic* in (w, σw′), so the σw′-system closes),
in §7. **G2 is not resolved; OP-A remains open in both directions.**

Item by item:

1. **(Lemma G.1 — the self-limiting cap; PROVEN, one line from Corollary S.2(iii).)**
   Under (REG°): M·σ = 2 − (Ẑ¹−Ẑ²) < 2 where M := |w₁| + w₂; hence Ẑ_i ∈ [−2, 2]
   always (no no-bluffing needed), β^i := ∂²H(Ẑ_i) ∈ [β₀, L₁], and
   ρ_gen ≥ 1 + β₀χM. Three inequalities the whole round runs on.
2. **(Lemma G.4 — closed forms of S, R; PROVEN, machine-checked S1.)** The implicit-
   function derivatives of the consistency fixed point, in the form that isolates the
   gradient-derivative dependence: S = S₀ + χ(β¹p₁ − β²p₂)/ρ_gen with |S₀| ≤ 2Θ + L₁/2
   and p_i := σw_i′ the *intrinsic* first derivative of w (= attempt 21's û^i).
3. **(Lemma G.5 — the Φ-evolution identity; PROVEN, machine-checked S2.)** The exact
   equation for Φ = ½(w₁²+w₂²) given attempt 22's Lemma W.0, exhibiting: the good term
   −½(p₁²+p₂²); the transport term σ(S−X̄)∂ₓΦ (the *only* place the unbounded part of
   S multiplies a gradient); and zeroth-order terms.
4. **(Theorem G.6 — the a priori exponential gradient bound; PROVEN, new.)** Explicit
   constants; no lower ellipticity bound used anywhere (the estimate is
   degeneracy-robust); boundary handled by Lemma B.1's ODE traces.
5. **(Corollary G.7 — Conjecture R, qualitative half, resolved positively.)** No
   finite-time gradient blow-up on classical branches; growth at most exponential.
   The sharp-rate half (C₂ of the order of the boundary exponent) remains OPEN —
   supported by S4's converged measurements (ratio → 1 from ~1.02).
6. **(Corollaries G.8, G.9 — the reductions.)** (REG) = classicality + second-
   derivative bound (first-derivative clause deleted); the V.3/V.4 chain consumes only
   û = σ∂ₓ²u ∈ L^∞; failure ordering extends — gradient blow-up can never be the
   first failure either.
7. **(S4 numerics — NUMERICAL, first boundary-layer-resolving grid.)** Logit-uniform
   grid (= attempt 22 Prop R.2's chart used as a *mesh*): the reference branch's
   sup-gradient is grid-converged through τ = 4 and sits 0.5–2.2% above the boundary
   ODE trace with the excess *decaying* in τ; the Q(1,3) branch (boundary exponent
   e^{4τ}) is converged to τ ≈ 1 and honestly reported unresolved beyond; all
   structural invariants (D > 0, ρ_gen − 1 − 2β₀P ≥ 0, signs) hold on every grid.

**Nothing in attempts 1–22 or their verifications is refuted.** The one prior text
this round *sharpens* (not contradicts): attempt 22 §6.3's assessment listed the
natural Bernstein candidates as P = ½(g₂−g₁) and log ρ_gen and flagged the cross-term
obstruction; the resolution is that the right functional is the plain sum of squares
in the *unweighted* gradients, and the obstruction dissolves at extrema of the *pair*
rather than of any single scalar combination of the chart gradients. **OP-A remains
open in both directions.**

---
