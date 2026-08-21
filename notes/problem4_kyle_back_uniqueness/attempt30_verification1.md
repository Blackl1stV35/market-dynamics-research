# Problem 4, Attempt 30 — Adversarial Verification #1 (the heat linearization)

**Verdict: CONFIRMED.** Lemma X.0, Theorem X.1 (the exact reciprocal linearization
u := χD ↦ heat equation, global closed-form solution), Theorem X.2 (polyhomogeneous
boundary regularity), Proposition X.3 (ceiling, algebraic floor, uniqueness of the
bounded classical solution, τ^{−1/2} large-τ asymptotics), Theorem X.4 (the lift solves
(P)+(C), satisfies every clause of (REG°)/(REG⁴) for every T, is the unique (REG°)-branch)
and Corollaries X.5–X.6 (the fully unconditional kernel-triviality theorem for Q(c,R),
plus equilibrium existence at every horizon, modulo cited-standard SDE inputs) hold as
stated. This closes both hypotheses — (REG⁴)-classicality and branch existence —
attempt 29 (twice CONFIRMED) left open, giving the composed chain
V.4 ← S.1 ← G.6 ← Z.6/Z.7/Z.8 ← Q.3 ← R.1/R.2/R.3 ← X.1–X.4 with **no residual
hypotheses** for the Q(c,R) family. Nothing in attempts 1–29 is refuted. OP-A itself
remains open (general admissible H, non-Markov equilibria, N ≥ 3) and the note is
explicit and correct about this everywhere it matters.

## What I independently re-derived by hand (not just re-ran)

1. **The linearization identity, from scratch, not from the note's L2 script.** Given
   x(η,τ) := ∫_{−∞}^η U(ς,τ)dς with U_τ = ½β²U_ηη, and u(τ,x) := U(η(x,τ),τ) defined
   via the inverse η(·,τ) := x(·,τ)^{−1}: I derived x_τ = ½β²U_η(η,τ) directly (differentiating
   the integral under the sign, using U_ς→0 at −∞), then η_τ|_x = −x_τ/x_η = −½β²U_η/U
   (implicit-function differentiation of 0 = ∂τ[x(η(x,τ),τ)]), then
   ∂τu|_x = U_τ + U_η·η_τ = ½β²(U_ηη − U_η²/U). Independently, u_x = U_η/U and
   u_xx = U_ηη/U² − U_η²/U³, giving ½β²u²u_xx = ½β²(U_ηη − U_η²/U) — **identical**. This
   is the round's single most load-bearing computation and it is correct.
2. **Lemma X.0's flux substitution**, u := χD: ∂τu = χ∂τD = ½β²D²χ²∂ₓ²(χD) =
   ½β²(χD)²∂ₓ²(χD) = ½β²u²∂ₓ²u — direct, confirmed.
3. **The initial-data match**, from primitives, not the note's claim: ∫_{−∞}^η ½sech²ς dς
   = ½(1+tanh η) = x₀(η), the logistic CDF; inverting, η₀(x) = arctanh(2x−1) =
   ½log(x/(1−x)); U₀(η₀(x)) = ½(1−tanh²η₀) = ½(1−(2x−1)²) = 2x(1−x) = 2χ(x) — exact,
   no fitting.
4. **The boundary-trace cross-check, by hand, against a24/a22's already-proven traces
   (not against attempt 30's own restatement).** From the mode series (independently
   summed: Σ2k(−1)^{k+1}z^k = 2z/(1+z)², matching ½sech²η at z=e^{2η} by direct algebra),
   integrating and inverting to second order gives u ≈ 2x − 2e^{4β²τ}x² + O(x³), hence
   D = u/χ ⟹ ∂ₓD(τ,0) = 2 − 2e^{4β²τ}. I then independently re-derived this same value
   from Lemma Z.1's cited trace ζ₁(τ,0) = −2e^{q₀²τ} (q₀ = 2β, attempt 24, twice
   CONFIRMED) via the collapse dictionary ζ₁ = −D + (1−x)∂ₓD ⟹ ∂ₓD(τ,0) = ζ₁(τ,0)+2 =
   2−2e^{q₀²τ}. **Both routes, computed independently, agree exactly** — a genuine
   cross-family check, not a restatement.
5. **Proposition X.3(ii)'s floor ODE**, solved by hand: Φ′ = −¼β²Φ³, Φ(0)=2 integrates
   (separable) to Φ(τ) = 2(1+2β²τ)^{−1/2}, matching the note; the ε-shifted touching
   argument (spatial min ⟹ ∂_y²D≥0, ∂τD ≥ −β²χD³ ≥ −¼β²Φ_ε³ > Φ_ε′ by the +ε margin)
   is a correct, standard barrier argument — no gap.
6. **Proposition X.3(iii)'s uniqueness comparison PDE**, re-derived for W:=D̃−D:
   F(D̃)L[D̃]−F(D)L[D] = F(D̃)L[W] + ½β²(D̃+D)L[D]·W — matches the note's display term
   for term; correct application of Phragmén–Lindelöf given L[D] bounded (from X.2) and
   D̃ merely bounded classical (the competitor's own hypothesis, nothing more consumed).
7. **X̄ ≡ 0 on the lift**, checked independently (not stated in the note as a separate
   fact but implicit): X̄ = xθ¹+(1−x)θ² = x·βu/x + (1−x)·(−βu/(1−x)) = βu−βu = 0
   identically — consistent with, and a clean corollary of, attempt 29's Z̄≡0 (since
   σX̄ = β²χDZ̄); sanity-confirms the construction sits exactly on the a29 manifold.

## What I ran fresh (not just read the committed output)

- `a30_linearization_checks.py`: fresh run, **all 8 checks (L1a/b, L2, L3a/b, L4a/b, L5)
  PASS, residual exactly 0**, matching committed output.
- `a30_series_check.py`: fresh run, **all 5 checks (L6a–e) PASS**, including L6b — the
  D-series, built purely from the heat-kernel mode inversion with no reference to the
  PDE, independently satisfies the nonlinear scalar law order-by-order through O(x⁴) —
  a strong non-circular cross-validation. Coefficients c1=2−2A², matching my hand
  derivation exactly.
- `a30_scalar_numerics.py` (all five sections, A–E, full ~8s run): output is **byte-for-byte
  identical** to the committed `a30_scalar_numerics_out.txt` (verified by diff; only
  stderr RuntimeWarnings from a masked-out divide-by-zero at machine-epsilon boundary
  points differ, cosmetic, results unaffected by the `np.where` masking). Independently
  confirmed: three-route agreement (heat kernel / independent nonlinear FD solver at two
  resolutions / attempt 29's already-committed primitive-solver min-D column) to all
  printed digits; FD-vs-heat sup-difference shrinks 6.7e-5→1.7e-5 under 4× resolution
  refinement (correct O(Δτ) convergence); τ=100 long-horizon run stable, min·D√τ→1.5893
  vs the proven constant 4/√(2π)=1.5958, monotone approach from below as X.3(iv) predicts;
  (P)-residuals of the lifted branch ~2e-5, halving under resolution refinement; the
  global boundary identity u₁(τ,0)=2τ=u₂(τ,1) to 10⁻⁴ relative at every tested τ.

## Circularity and scope audit

Checked explicitly (task item 3): §§2–5's construction (the linearization, the boundary
expansion, the barriers, the lift) uses **only** elementary calculus, the heat semigroup,
and Phragmén–Lindelöf — never G.6, Z.6, R.2, Q.3, or any Bernstein-type estimate that
presupposes classicality/(CAP) as a hypothesis. The one place an *earlier* theorem is
consumed inside the new proofs is Theorem R.1 (a29) inside X.4(ii)'s uniqueness argument
— and R.1's own proof (re-audited from source) needs only (REG°)+(UC) (S.1's
unconditional-in-(REG°) sign theorem plus Lemma G.1's confinement, itself unconditional
given R>2, part of the family's definition) — not (SGN₂)/(CAP)/(REG⁴), so no circularity.
I specifically checked a potential gap here: whether an *arbitrary* competing (REG°)-branch
(not the constructed one) is guaranteed to stay off the cap boundary so that Q.1's
exactly-quadratic B_i forms apply to it — resolved by Lemma G.1 (attempt 23, twice
CONFIRMED), which proves Ẑ_i ∈ [−2,2] ⊂ (−R,R) for *any* (REG°)-branch of the family
unconditionally (R>2 is part of the family's definition) — not merely for the constructed
branch. §6.2's DAG claim (X.1–X.4 at the root, no downstream theorem feeding back into
§§2–5) checked and confirmed against the actual dependency list in every proof.

## Minor observations, not load-bearing

- No TODO/PLACEHOLDER/FIXME/NotImplemented found by grep in any of the three scripts or
  the note.
- The B2 boundary-series probe at (τ,x)=(0.5, 3e-3) shows 22% relative error against the
  2-term truncation — correctly flagged in-note as expected truncation-order degradation
  at that (τ,x), not a red flag; the load-bearing L6b check (order-by-order PDE
  satisfaction) is exact, not approximate.
- Corollary X.6 is correctly and honestly labeled PROVEN-modulo cited-standard (weak SDE
  existence, Itô verification) — the only place anything outside the thread's own
  twice-verified corpus plus textbook heat/parabolic theory enters.
- §7's four remaining OP-A gaps (general H, non-Markov, N≥3, plus the honesty flag on
  X.6) are stated plainly and nothing is silently discharged beyond what §6's audit
  supports.

## Bottom line

Every piece of this round's own new mathematical content was independently re-derived
by hand from first principles (not from the note's restatement) and found exactly
correct; all three committed scripts were re-run fresh and reproduce PASS/residual-0/
byte-identical output; the composed chain's hypothesis-by-hypothesis audit was checked
against the primary texts and found genuinely (not just formally) satisfied, with the
one substantive circularity risk (cap-inactivity for arbitrary competing branches)
traced to and resolved by an already-twice-confirmed prior result. I found no gap, no
hidden hypothesis, and no scope overreach. **CONFIRMED.**

---

*Verification method: independent hand re-derivation of every load-bearing identity
(the reciprocal linearization, the flux substitution, the initial-data match, the
boundary-trace cross-check against attempt 22/24's independently-proven traces, the
floor ODE and touching argument, the uniqueness comparison PDE, and the X̄≡0 sanity
check) from the primitive definitions and from attempts 21–29's cited primary displays;
fresh execution of all three committed scripts (`a30_linearization_checks.py`,
`a30_series_check.py`, `a30_scalar_numerics.py`) with byte-for-byte / residual-exact-zero
agreement against committed output; an explicit circularity and cap-inactivity audit of
§§2–6 against the primary texts of attempts 21–24, 29.*
