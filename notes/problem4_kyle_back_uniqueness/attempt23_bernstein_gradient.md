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

## 1. The target and the standing frame (read from source)

### 1.1 The system (attempt 1 §7 / attempt 22 §2, thread normalization)

N = 2, values v = (+1, −1) (spread a = 2; general spreads rescale — attempt 22 Remark
2.3 applies verbatim, with the cap constant 2 in Lemma G.1 becoming a), H convex with
H(0) = 0, ∂zH(0) = 0, ‖∂zH‖_∞ = Θ, Lip(∂zH) = L₁, and this round's standing convexity
hypothesis (Conjecture R's own):

> **(UC)** H ∈ C² and β₀ := inf_{z ∈ [−2,2]} ∂²H(z) > 0.

Backward time τ = T − t, state x ∈ [0,1], χ := x(1−x):

> **(P)** ∂τu_i = ½σ²u_i″ − σX̄u_i′ + H(Ẑ_i), u_i(0,·) = 0, i = 1, 2,
> Ẑ_i = A_i + w_iσ, w_i := ∂ₓu_i, A₁ = 2(1−x), A₂ = −2x,
> θ^i := ∂zH(Ẑ_i), X̄ = xθ¹ + (1−x)θ², q := θ¹ − θ²,
> **(C)** σ = χ[∂zH(A₁ + w₁σ) − ∂zH(A₂ + w₂σ)] (= χq).

**(REG°)** is attempt 22 §2.2's classical reading of attempt 21's (REG), unchanged:
u_i(τ,·) ∈ C³([0,1]) with u_i, w_i, w_i′, w_i″ jointly continuous and bounded on
[0,T]×[0,1]; (P) and (C) pointwise; σ(τ,·) ∈ C¹ with S := ∂ₓσ jointly continuous;
R := ∂ₓX̄. Under (REG°), ∂τw_i exists, is continuous, and equals ∂ₓ(RHS of (P))
(attempt 22 §2.2's Schwarz step), giving attempt 22's Lemma W.0:

> **(W)** ∂τw_i = ½σ²w_i″ + σ(S − X̄)w_i′ − (SX̄ + σR)w_i + θ^i(−2 + w_iS + σw_i′).

### 1.2 What is available at the start of this round (used as proven)

By Theorem S.1 (attempt 22, twice CONFIRMED), (REG°) on [0,T] implies **(SGN)**:
w₁ ≤ 0 ≤ w₂ on [0,T]×[0,1]. By Corollary S.2: q ≥ 0, σ ∈ [0, 2Θχ], ρ_gen := 1 −
χ(β¹w₁ − β²w₂) ≥ 1 (β^i := ∂²H(Ẑ_i) ≥ 0), and — the fact this round elevates to
load-bearing status — **S.2(iii): Ẑ¹ > Ẑ² everywhere**. By Lemma B.1 (attempt 22 =
attempt 3 §6.1): on the boundary lines, w₁(·,1) ≡ 0 ≡ w₂(·,0) and

> w₁(τ,0) = (2/q₀)(1 − e^{q₀²τ}), q₀ := ∂zH(2) ≥ 0 (≡ 0 if q₀ = 0),
> w₂(τ,1) = (2/q̃)(e^{q̃²τ} − 1), q̃ := −∂zH(−2) ≥ 0 (≡ 0 if q̃ = 0).

### 1.3 The task's own framing, and what "closing" can and cannot mean

Conjecture R (attempt 22 §6.3) has two layers: (a) *qualitative* — the maximal
classical branch's gradient never blows up in finite time, growth at most exponential;
(b) *sharp-rate* — the exponent is of the order of max(q₀², q̃²), i.e. the boundary
ODEs govern. This round proves (a) with explicit constants (Theorem G.6) and leaves
(b) open with strong converged numerical support (§6). Since (REG) also contains a
second-derivative clause, closing (a) does **not** close (REG) — the honest
bookkeeping is in Corollary G.8 and §7.

---

## 2. The structural lemmas

### 2.1 Lemma G.1 — the self-limiting cap (PROVEN)

**Lemma G.1.** Assume (REG°) on [0,T] and (UC). Set M := |w₁| + w₂ = w₂ − w₁ ≥ 0.
Then, pointwise on [0,T]×[0,1]:

(i) **Mσ = 2 − (Ẑ¹ − Ẑ²) < 2** (equivalently qχM < 2, and D := Ẑ¹ − Ẑ² = 2 − Mσ > 0);

(ii) |w_iσ| ≤ Mσ < 2, hence **Ẑ¹ ∈ [A₁ − 2, A₁] ⊆ [−2, 2]** and
**Ẑ² ∈ [A₂, A₂ + 2] ⊆ [−2, 2]** — the operating points are confined to [−2, 2] with
no help from no-bluffing;

(iii) hence **β^i = ∂²H(Ẑ_i) ∈ [β₀, L₁]**, and (with (SGN))
**ρ_gen = 1 + χ(β¹|w₁| + β²w₂) ≥ 1 + β₀χM**;

(iv) the three service bounds used in §4:
**χM/ρ_gen ≤ 1/β₀**, **χΦ/ρ_gen ≤ M/(2β₀)** for Φ := ½(w₁² + w₂²) (using
Φ ≤ M²/2), and **q(ρ_gen − 1) ≤ L₁·qχM < 2L₁**.

*Proof.* (i): Ẑ¹ − Ẑ² = (A₁ − A₂) + (w₁ − w₂)σ = 2 − Mσ (signs give w₂ − w₁ = M);
positivity is Corollary S.2(iii). (ii): under (SGN), w₁σ ∈ [−Mσ, 0] and
w₂σ ∈ [0, Mσ]; A₁ ∈ [0,2], A₂ ∈ [−2,0]. (iii): (ii) puts Ẑ_i in [−2,2] where (UC)
applies; the ρ_gen display is Corollary S.2(i)'s with β^i ≥ β₀. (iv): t/(1+β₀t) ≤ 1/β₀
with t = χM; Φ ≤ M²/2 gives χΦ/ρ_gen ≤ ½χM²/(1+β₀χM) ≤ M/(2β₀); and
ρ_gen − 1 ≤ χL₁M so q(ρ_gen − 1) ≤ L₁(qχM) < 2L₁ by (i). ∎

**Remark G.2 (what (i) is).** Mσ < 2 is the *order-preservation identity of the
branch itself*: the market's two effective signals never cross, and the amount by
which they fail to cross is exactly 2 minus (gradient size × diffusion). Large
gradients therefore force a proportionally small diffusion — the quasilinearity is
self-limiting in precisely the product the Bernstein estimate needs. This is the
single new structural input of the round, and it is one line from Corollary S.2(iii);
its availability required the sign theorem (attempt 22), which required the
belief-monotonicity-only reduction (attempt 21) — which is the honest answer to "why
was this not done in round 3" (§8.1).

**Remark G.3 (no ellipticity is used).** Nothing below needs a lower bound on σ or q.
Attempt 22's Proposition R.1 (interior nondegeneracy) is *not* an input: the maximum
principle only ever uses ½σ²∂ₓ²Φ ≤ 0 at a max and pairs every bad term against the
good −½Σ(σw_i′)² with matching powers of σ. The estimate is degeneracy-robust, and
in particular is insensitive to the boundary degeneracy entirely (the boundary is
handled by Lemma B.1's pinned ODE values).

### 2.2 Lemma G.4 — closed forms of S and R (PROVEN, machine-checked S1)

Write p_i := σw_i′ (the intrinsic first derivative of w_i — identical to attempt 21's
field integrand û^i), |p| := (p₁² + p₂²)^{1/2}, b_x := xβ¹ + (1−x)β²,
b_w := xβ¹w₁ + (1−x)β²w₂, χ′ = 1 − 2x.

**Lemma G.4.** Under (REG°), pointwise on [0,T]×(0,1):

> **S = S₀ + S₁**, S₀ := [χ′q − 2χ(β¹ − β²)]/ρ_gen,
> S₁ := χ(β¹p₁ − β²p₂)/ρ_gen;
> **R = q − 2b_x + (xβ¹p₁ + (1−x)β²p₂) + b_w·S**;

with the bounds |S₀| ≤ 2Θ + L₁/2 =: C_S, |S₁| ≤ √2·L₁χ|p|/ρ_gen,
|q − 2b_x| ≤ 2Θ + 2L₁, |xβ¹p₁ + (1−x)β²p₂| ≤ √2·L₁|p|, |b_w| ≤ (ρ_gen − 1)/χ.

*Proof.* Implicit differentiation of (C) in x (exactly as in attempt 21 Theorem V.1 /
attempt 22's S-display, re-derived and machine-checked afresh: `a23_bernstein_check.py`
S1, residuals identically 0):

> S·ρ_gen = χ′q − 2χ(β¹ − β²) + χσ(β¹w₁′ − β²w₂′),

and χσw_i′ = χp_i gives the split. For R: ∂ₓX̄ = q + xβ¹∂ₓẐ¹ + (1−x)β²∂ₓẐ² with
∂ₓẐ_i = −2 + σw_i′ + w_iS = −2 + p_i + w_iS; collect. The bounds: |χ′| ≤ 1, q ≤ 2Θ,
χ ≤ ¼, |β^i| ≤ L₁, ρ_gen ≥ 1, and |β¹p₁ − β²p₂| ≤ L₁(|p₁| + |p₂|) ≤ √2L₁|p|. ∎

**Remark G.4′ (where the 22-round obstruction sits).** S₁ is the term attempt 22 §6.3
named as the obstruction: it is linear in *both* components' gradient derivatives, and
at an extremum of w₁ alone nothing controls p₂. The next lemma shows the Φ-equation
routes S₁'s appearance through exactly two channels: the common transport coefficient
(killed at extrema of Φ) and zeroth-order terms whose prefactors Lemma G.1 caps.

---

## 3. Lemma G.5 — the evolution identity for Φ (PROVEN, machine-checked S2)

**Lemma G.5.** Under (REG°), with Φ := ½(w₁² + w₂²), pointwise on [0,T]×(0,1):

> **∂τΦ = ½σ²∂ₓ²Φ − ½(p₁² + p₂²) + σ(S − X̄)·∂ₓΦ + Σ_i θ^i w_i p_i
> + S·Σ_i θ^i w_i² − 2Φ·(SX̄ + σR) − 2Σ_i θ^i w_i.**

*Proof.* Multiply (W) by w_i and sum, using Σw_iw_i″ = ∂ₓ²Φ − Σ(w_i′)² and
σ²Σ(w_i′)² = Σp_i². Machine check: `a23_bernstein_check.py` S2 verifies the identity
symbolically in the full jet (w_i, w_i′, w_i″) with S, R carried as *free symbols* —
the identity holds for any S, R, so no closed-form substitution can hide an error in
it. Residual identically 0. ∎

Two readings, both load-bearing. (a) The *only* term in which S multiplies a gradient
derivative of Φ is the transport σ(S − X̄)∂ₓΦ — at an interior extremum of Φ it
vanishes *whatever the size of S*, taking with it the p-quadratic content of S₁·(w_ip_i
sums) that defeats the single-component maximum principle. (b) The good term
−½(p₁² + p₂²) survives at extrema of Φ, because the first-order condition
∂ₓΦ = w₁w₁′ + w₂w₂′ = 0 does **not** force the individual w_i′ to vanish — this is
exactly what the single-component argument lacks (at an extremum of w₁, its own good
term −(w₁′)²-content is zero), and it is why the *pair* functional is the right one.

---

## 4. Theorem G.6 — the a priori exponential gradient bound (PROVEN)

### 4.1 Constants

For Θ, L₁, β₀ as above, define

> **C_S := 2Θ + L₁/2**,
> **Σ_c := Θ + 2√2·L₁ + (2√2·L₁/β₀)(Θ + L₁)**,
> **C₁ := 4Σ_c² + 4C_S(Θ + L₁) + 2Θ(Θ + L₁) + 4Θ**, **C₀ := Θ**,
> **λ := C₀ + C₁**,
> **K := max{ 1, sup_{s ≥ 0} e^{−λs}·Φ_∂(s) }**, where
> Φ_∂(s) := ½·max{ (2/q₀)²(e^{q₀²s} − 1)², (2/q̃)²(e^{q̃²s} − 1)² }
> (interpreting a q = 0 entry as 0).

Since (e^{q²s} − 1)/q ≤ qs·e^{q²s} ≤ Θs·e^{Θ²s} and λ − 2Θ² ≥ C₁ − 2Θ² ≥ 6Θ²
(C₁ ≥ 4ΘC_S ≥ 8Θ²), one has the crude closed bound
K ≤ max{1, 2Θ²·sup_s s²e^{−6Θ²s}} = max{1, 2/(9e²Θ²)}; in particular K = 1 whenever
Θ ≥ 0.158.

### 4.2 The theorem

**Theorem G.6.** Let H be admissible (convex, H(0) = 0, ∂zH(0) = 0, Θ, L₁ < ∞) with
(UC), and let (u₁, u₂, σ) satisfy (REG°) on [0,T]. Then, for every (τ, x) ∈
[0,T]×[0,1]:

> **Φ(τ,x) := ½(w₁² + w₂²)(τ,x) ≤ K·e^{λτ}**, hence
> **‖∂ₓu(τ,·)‖_∞ ≤ √(2K)·e^{λτ/2}**,

with λ, K as in §4.1 — explicit in (Θ, L₁, β₀) only, independent of T and of the
branch. In particular no classical branch has a finite-time first-derivative blow-up,
and the maximal-classical-horizon gradient growth is at most exponential at rate λ/2.

*Proof.* Fix τ̄ ∈ (0, T] and set φ := e^{−λτ}Φ on Q̄ := [0, τ̄]×[0,1]. Under (REG°),
φ is continuous on the compact Q̄ and attains its maximum at some (τ₀, x₀). Three
cases.

**(a) τ₀ = 0.** Φ(0,·) ≡ 0 (u_i(0,·) ≡ 0 ⟹ w_i(0,·) ≡ 0), so max φ = 0.

**(b) x₀ ∈ {0, 1}.** By Lemma B.1's explicit boundary values (w₂(τ,0) = 0 = w₁(τ,1)),
Φ(τ₀, x₀) ≤ Φ_∂(τ₀), so max φ ≤ e^{−λτ₀}Φ_∂(τ₀) ≤ sup_s e^{−λs}Φ_∂(s) ≤ K.

**(c) τ₀ > 0 and x₀ ∈ (0,1).** First-order conditions at the interior max: in x,
∂ₓΦ(τ₀,x₀) = 0 and ∂ₓ²Φ(τ₀,x₀) ≤ 0; in τ (global max in τ along x = x₀, τ₀ > 0),
∂τφ(τ₀,x₀) ≥ 0 (left derivative if τ₀ = τ̄), i.e. **∂τΦ ≥ λΦ** at the point. Evaluate
Lemma G.5's identity at (τ₀,x₀), dropping ½σ²∂ₓ²Φ ≤ 0 and the transport term
σ(S − X̄)∂ₓΦ = 0:

> λΦ ≤ ∂τΦ ≤ −½|p|² + T₁ + T₂ + T₃ + T₄,
> T₁ := Σθ^iw_ip_i, T₂ := S·J with J := Σθ^iw_i² − 2X̄Φ,
> T₃ := −2Φ·σR, T₄ := −2Σθ^iw_i,

all quantities evaluated at the point; M := |w₁| + w₂, so M² ≤ 2(w₁² + w₂²) = 4Φ and
|w_i| ≤ M.

*T₁:* |T₁| ≤ Θ(|w₁||p₁| + w₂|p₂|) ≤ **Θ·M|p|**.

*T₂:* |J| ≤ Θ·2Φ + 2Θ·Φ = 4ΘΦ. Split S = S₀ + S₁ (Lemma G.4):
|S₀J| ≤ **4ΘC_S·Φ**; and
|S₁J| ≤ (√2L₁χ|p|/ρ_gen)·4ΘΦ = 4√2ΘL₁·(χΦ/ρ_gen)·|p| ≤ 4√2ΘL₁·(M/2β₀)·|p|
= **(2√2ΘL₁/β₀)·M|p|** (Lemma G.1(iv)).

*T₃:* with σR = σ(q − 2b_x) + σ(xβ¹p₁ + (1−x)β²p₂) + σb_w·S (Lemma G.4):
— |2Φ·σ(q − 2b_x)| ≤ 2Φ·(Θ/2)(2Θ + 2L₁) = **2Θ(Θ + L₁)·Φ** (σ ≤ 2Θχ ≤ Θ/2);
— |2Φ·σ(xβ¹p₁ + (1−x)β²p₂)| ≤ 2Φσ·√2L₁|p| = √2L₁·(2σΦ)·|p| ≤ √2L₁·(σM²)·|p|
≤ **2√2L₁·M|p|**, using σM² = (Mσ)·M ≤ 2M by Lemma G.1(i) — this is the step where
the order-preservation cap replaces what would otherwise be a σ²-weighted
*quadratic-in-M* term, the classical failure mode of scalar Bernstein for
gradient-dependent diffusions;
— |2Φ·σb_w·S| ≤ 2Φ·q(ρ_gen − 1)·|S| ≤ 2Φ·2L₁·(C_S + √2L₁χ|p|/ρ_gen)
≤ **4L₁C_S·Φ** + 4√2L₁²·(χΦ/ρ_gen)|p| ≤ 4L₁C_SΦ + **(2√2L₁²/β₀)·M|p|**
(Lemma G.1(iv) twice).

*T₄:* |T₄| ≤ 2ΘM ≤ Θ(1 + M²) ≤ **Θ + 4Θ·Φ**.

Collecting the M|p|-terms: their total coefficient is
Θ + 2√2ΘL₁/β₀ + 2√2L₁ + 2√2L₁²/β₀ = Σ_c; Young (ab ≤ ¼a² + b², a = |p|, b = Σ_cM):

> Σ_c·M|p| ≤ ¼|p|² + Σ_c²M² ≤ ¼|p|² + 4Σ_c²·Φ.

Collecting the Φ-terms: 4ΘC_S + 2Θ(Θ+L₁) + 4L₁C_S + 4Θ = 4C_S(Θ+L₁) + 2Θ(Θ+L₁) + 4Θ.
Hence at (τ₀, x₀):

> λΦ ≤ −½|p|² + ¼|p|² + C₀ + C₁Φ ≤ C₀ + C₁Φ.

With λ = C₀ + C₁ this forces C₀Φ ≤ C₀, i.e. **Φ(τ₀,x₀) ≤ 1**, so max φ ≤ e^{−λτ₀} ≤ 1
≤ K.

In all three cases sup over Q̄ of e^{−λτ}Φ is ≤ K; τ̄ ∈ (0,T] was arbitrary. ∎

**Remark G.6′ (the estimate is exactly Lemma T.1's trick one derivative up).** Attempt
22's Theorem S.1 extracted the sign of σ at a w-extremum from the consistency fixed
point with no invariant; Theorem G.6 extracts the *size* cap Mσ < 2 at a Φ-extremum
from the same fixed point (via S.2(iii)) with no gradient hypothesis. Both are
instances of the same theme: the consistency root's own structure supplies, at
extremal points, exactly what the missing invariant used to.

**Remark G.6″ (machine guard for the assembled inequality).** The chain (c) above,
term by term, is exactly what `a23_bernstein_check.py` S3 tests numerically: on 3·10⁴
random draws per benchmark model — x ∈ (0,1), sign-respecting gradients with
magnitudes log-uniform in [10⁻², 10⁶], gradient derivatives with magnitudes up to
10⁸ (both with and without the orthogonality constraint, which the inequality itself
does not need — it is used only to kill the transport term), σ the exact consistency
root by bisection — the assembled inequality EX ≤ C₀ + C₁Φ holds with strictly
positive worst margin (3.21 and 3.13 on the two models), the cap 2 − Mσ stays
positive (worst 4.9·10⁻⁶ — approached, never crossed: the bound is tight), ρ_gen −
1 − β₀χM ≥ 0 to rounding, and max|Ẑ_i| ≤ 1.998 < 2. Sampling corroboration of a
proven display, not evidence for it.

---

## 5. Corollaries: what this does to Conjecture R, (REG), and the failure map

**Corollary G.7 (Conjecture R — qualitative half PROVEN, sharp-rate half OPEN).**
For every admissible H ∈ C² with (UC), the maximal classical branch of (P) satisfies

> ‖∂ₓu(τ,·)‖_∞ ≤ √(2K)·e^{(λ/2)τ} for all τ < τ_max,

with explicit T-independent constants. In particular the clause of Conjecture R that
carried its content for the failure map — *"never blows up in finite time"*, gradient
growth at most exponential — is a theorem. What is **not** proven is the conjectured
*rate*: λ/2 is far larger than the boundary exponent max(q₀², q̃²) (reference model:
λ/2 ≈ 9.0·10³ vs q₀² = 0.8; Q(1,3): λ/2 ≈ 6.6·10² vs q₀² = 4 — the 1/β₀² entering
through Σ_c² dominates). The sharp form — that the boundary ODEs govern the rate — is
supported by the converged S4 measurements (§6) and stays a conjecture (Conjecture
R′, §7.3).

**Corollary G.8 ((REG) loses its first-derivative clause).** Attempt 22 §6.3's
post-reduction (REG) asks: sup over [0,T] of ‖∂ₓu‖_∞ + ‖∂ₓ²u‖_∞ finite along the
maximal classical branch, for each T. By Theorem G.6 the first summand is finite
automatically. Hence

> **(REG) = classicality + a second-derivative bound**,

and — reading what attempt 21's chain actually consumes (V.3's field admissibility,
Definition 4.1: (U, û) ∈ L^∞ with û^i = σ∂ₓw_i) — the quantitative part can be
weakened to the *intrinsic* second derivative:

> **Corollary V.4 now holds conditional on: branch classicality (C³, per (REG°)) +
> ‖σ∂ₓ²u(τ,·)‖_∞ bounded on [0,T].**

(The unweighted ∂ₓ²u-bound of (REG)'s literal wording is sufficient but no longer
necessary; σ∂ₓ²u is the field integrand û itself.)

**Corollary G.9 (failure ordering, extended; the gradient-blow-up route is closed).**
Along any classical branch with maximal horizon τ_max: (SGN) holds and ρ_gen ≥ 1
(Corollary S.4), and now also ‖∂ₓu(τ)‖_∞ ≤ √(2K)e^{λτ/2} on [0, τ_max). Consequently
if τ_max < ∞ the first derivatives remain *bounded* up to the failure time:

> **first-derivative blow-up can never be the first failure either.** The only
> remaining G2-failure channel on the Markov realizable slice is a
> second-derivative/classicality blow-up (u″ or u‴ losing boundedness/continuity, or
> the branch losing C³) at finite τ_max **with signs and gradients provably tame up
> to it**.

Attempt 21 §8.2's route 1 read "loses belief-monotonicity or has gradient blow-up";
attempt 22's Corollary S.4 deleted the first half; this deletes the second. What
survives as the counterexample channel is strictly narrower than anything 23 rounds
have named — and, correspondingly, the positive direction's remaining analytic debt
is exactly the second-derivative question of §7.

---
