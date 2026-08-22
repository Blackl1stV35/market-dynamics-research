# Problem 19, attempt 3 — independent adversarial verification 1

**Verifying:** `notes/problem19_mot_duality/attempt3_rd_worstof_put_reduction.md` (commits
`0c2bd87`..`cb46075` on `attempts/problem19-rd-worstof-put-reduction`, branched off
`attempts/problem19-smot-pathwise-superhedging`), plus its code
`research/problem19_mot_duality/p19_rd_lp.py`. This is verifier #1 of 2. I re-read attempt 1 and
attempt 2 in full first (their Theorems 5.3, 4.3, 6.4/6.5 and 6.1, and the three one-sided repair
devices), then attempt 3 line by line, re-deriving every non-trivial step by hand, independently
re-fetching every cited primary source, and independently reimplementing the load-bearing
numerics with fresh code.

## Verdict: **CONFIRMED**, with two precisely-located, minor, cleanly-fixable technical gaps
(both patched directly in the note — see `Remark 7.3′` and the inline note inside Proposition
5.2's proof). Neither gap changes the truth, scope, or statement of any headline theorem.

## What the round claims and what I checked

Attempt 3's headline: the whole attempt-1+attempt-2 SMOT package (existence, `P=D1`,
`P=D1=D2ˢ=D3ˢ`, full continuum of marginals) transfers to `Ω=D([0,1],R^d)`, any `d≥1`, by
replacing attempt 1's vanilla-put identification device with a **worst-of put**
`h_u(x)=max_j(u^j-x^j)^+`, plus a new one-period **supermartingale Strassen theorem in `R^d`**
(Proposition 5.2, via Sion's minimax) supplying the nonemptiness input that Nutz–Stebegg only
gave on `R`.

**Foundations re-derived by hand.** Attempt 1's Theorem 5.3 put-sandwich mechanism (squeeze
`E[φ_K(X_τ)]` between `µ_a(φ_K)` and `µ_b(φ_K)` at grid times straddling an unconstrained `τ`,
using only the *downward*-tail UI that survives Example 3.2's escaping mass) and attempt 1's
Theorem 4.3 (one-sided truncation/closedness) — confirmed as attempt 3 states them, and confirmed
attempt 3's Lemma 2.4/Proposition 6.1 really do run these coordinatewise with no new content.
Attempt 2's Theorem 6.1 (one-sided Föllmer–Kramkov penalty via the cone `q=n,q'=0` in [FK, Ex.
2.3]) — confirmed its claimed dimension-freeness: [FK, Ex. 2.3] is stated for a general order
interval, and the cube `[0,n]^d`'s support function is `δ(b)=nΣ_j(b^j)^+` (I recomputed this
directly: `sup_{y∈[0,n]^d} b·y` separates coordinatewise into `Σ_j sup_{y^j∈[0,n]} b^j y^j =
Σ_j n(b^j)^+`), exactly Theorem 7.8's claim.

**New mathematics in attempt 3, checked by hand:**

- **Proposition 3.1** (basket puts `(K-a·x)^+`, `a≥0`, do NOT identify a law on `R^d`, `d≥2`).
  Re-derived the Fourier construction from scratch: pick `θ̂∈C_c^∞` real, even, supported in the
  mixed-sign open cone `O∪(-O)` where `O={ξ^1>0>ξ^2}`; `θ:=F^{-1}θ̂` is real (Hermitian symmetry
  from real+even), Schwartz-decaying, `∫θ=θ̂(0)=0` since `0∉suppθ̂`. For any `a≥0`, the pushforward
  characteristic function of `θ` under `x↦a·x` is `t↦θ̂(ta)`, and `ta` stays in the closed orthant
  `R^d_+∪(-R^d_+)` for all `t`, which is disjoint from `O∪(-O)` — I checked this disjointness
  directly (a point of `R^d_+` has `ξ^2≥0`, excluded from `O`; of `-R^d_+` has `ξ^1≤0`, excluded
  from `O`; symmetric argument for `-O`). So every basket-put price of `λ:=θ^+/m` and `ν:=θ^-/m`
  agrees. **Confirmed correct.**
- **Proposition 3.2** (…but the failure needs unbounded tails: exponential-moment measures ARE
  identified by basket puts). Re-derived: equality of put functions forces equality of the laws
  of `a·X` for every `a∈R^d_+`, i.e. `θ̂≡0` on `R^d_+∪(-R^d_+)`; under a finite exponential moment
  `θ̂` extends holomorphically to a tube `|Im z|<ε` (standard Cramér-type fact), hence is
  real-analytic on connected `R^d`, and a real-analytic function vanishing on a set with nonempty
  interior vanishes identically. **Confirmed correct**, and it is the right explanation for why
  R1/R2's finite-grid experiments show BOTH families identifying (bounded state space ⟹ all
  moments finite ⟹ Proposition 3.2 applies, not Proposition 3.1) — a genuine and honestly-flagged
  methodological trap for this programme's "LP-first" habit.
- **Theorem 4.2** (worst-of puts DO identify a law on `R^d`) — the round's core mechanism. Full
  hand re-derivation: `Z:=h_u(X)≥0`; `(Z-t)^+ = h_{u-t·1}(X)` for `t≥0` (checked both cases
  `M:=max_j(u^j-x^j)≤0` and `>0` directly); equality of `E[(Z-t)^+]` for both laws at all rational
  `t≥0` forces equality of the (well-defined, since convex) right-derivatives, i.e. of the
  survival functions `P(Z>t)`; at `t=0` this is `P(X\ge u)` (using `h_u(x)=0 \iff x\ge u`);
  letting `u_n\downarrow v` strictly from above upgrades to agreement on all open upper orthants
  `\prod_j(v^j,\infty)`, a `\pi`-system generating the Borel `\sigma`-algebra. **Confirmed
  correct**, and I independently re-verified the identification claim numerically on a *fresh*
  `d=3` grid (not `d=2` as in the note's own R1/R2) with code written from scratch — full rank 64/64,
  and 200/200 random probability-vector pairs showed zero counterexamples to "worst-of-put
  agreement ⟹ equal laws."
- **Proposition 5.2** (supermartingale Strassen in `R^d`, via Sion's minimax + Kantorovich
  duality). Re-derived Steps 1–4; the "⟸" direction's use of the polar cone `(-R^d_+)` to build a
  concave nondecreasing envelope `g` from a Kantorovich potential is correct and elegant (I
  checked `g\ge\psi` and the sign bookkeeping in the final chain of inequalities term by term).
  **One real gap found**: the note invokes Sion's minimax theorem without specifying a topology on
  the strategy class `H`, and Sion's theorem (I fetched the exact 1958 statement) genuinely
  requires usc/quasi-concavity **in a topology on both sides**. I verified independently that the
  pointwise-convergence topology on `H` closes this — `\Psi(\pi,\cdot)` is continuous there by
  dominated convergence, since `\|h\|_\infty\le1` and `Y-X\in L^1(\pi)` — and inserted this as an
  inline fix directly into the note (the note's own §10 "residual soft spots" #2 had already
  flagged Step 3 as "sketched," so this was self-disclosed, not hidden).
- **Theorem 6.2** (`R^d` continuum-to-finite reduction) and **Corollary 6.3** (`R^d`
  supermartingale Kellerer theorem). Correct compositions of Theorem 4.2 (identification) with
  attempt 1's tightness/truncation machinery (Proposition 6.1, itself a faithful coordinatewise
  transfer). **Remark 6.5(i)**'s bonus claim — that running the same argument with basket calls
  instead of worst-of puts closes attempt 1's located gap in [GTT, Prop. 3.15(i)] for `T=[0,1]`
  — is correctly scoped: the note explicitly states the general-`T` (right-isolated points) case
  remains open, so this is legitimate in-scope fallout of Theorem 6.2, not scope creep into the
  queued "general-`T` reduction" round.
- **§7 devices in `R^d`** (long-only `d`-barrier Doob hedge at cost `d/R`, box-cutoff affine-tail
  class, box-exit killing device). All algebra checked (the union-bound sharpness construction —
  disjoint events `A_j` with `X` jumping to `Re_j`, each coordinate a fair jump — reproduces `d/R`
  exactly; I re-verified `d=3` versions of this construction directly, not just `d=2`). **One gap
  found, inherited not new**: Lemma 7.3's "for every `ω\in\Omega^+`" claim (7.1) fails at an exact
  knife-edge — a càdlàg path whose supremum equals `R` but is never attained, with the terminal
  value `\omega_1` (unconstrained by right-continuity, since `t=1` is the right endpoint) dropping
  below `R`. I constructed an explicit such path where the left side of (7.1) equals `0 < 1`. This
  defect is present **identically and unchanged** in attempt 2's already-twice-confirmed
  `d=1` Lemma 5.1 (same construction specializes there), so it is not introduced by this round.
  It costs nothing to repair (run the barrier at level `R-\varepsilon`, let `\varepsilon\to0`; every
  downstream use only needs `R\to\infty`), and I inserted the repair directly into the note as
  `Remark 7.3′`.
- **Theorems 8.2–8.5** (main `R^d` dualities). These are correct compositions of the above with
  attempt 1's Theorem 6.4/Fenchel–Moreau argument and attempt 2's Theorem 7.1/7.3 argument,
  substituting `R^d` inputs throughout; I checked each substitution point named in the proofs
  (freezing time-changes, the linear reformulation of the supermartingale property, the dual-space
  identification `M^T(R^d)^* = \Lambda^T`) is genuinely dimension-free as claimed, not glossed over.

## Numerics

Reran `p19_rd_lp.py` fresh end-to-end (`python p19_rd_lp.py`): output is **byte-identical** to the
committed `results/p19_rd_run_log.txt` except wall-clock time (83.59s vs 83.83s) — fully
deterministic as claimed, no hidden randomness beyond R7's declared seed. Independently
reimplemented (fresh code, different grids/seeds, in
`D:\Temp\...\scratchpad\indep_check.py`, not committed to the repo): (A) worst-of-put
identification on a fresh `d=3` grid — full rank, 0/200 counterexamples; (B) `R^2`
supermartingale-Strassen cross-check via a differently-coded LP plus 4000 random
convex-nonincreasing test functions per trial as an independent one-directional witness — 0/60
mismatches; (C) the `d/R` sharpness construction directly (non-LP) for `d=3`, `R\in\{3,4,5\}` —
exact match. No numerical claim in the note is unsupported or irreproducible.

## Citations

Fetched the actual arXiv e-print sources (not abstracts) and grepped for every quoted line.
[GTT] `MT21.tex` (2459 lines, confirmed): `\Omega=D([0,1],R^d)` verbatim at line 2051; `\Omega^+`
definition verbatim at line 540; `\Lambda` definition verbatim at 521–522; the Kellerer/
Hirsch–Roynette remark verbatim at 504; the `R^d`-marginal remark verbatim at 932 ("the marginal
constraint... is given by a family of joint distributions... on `R^{l\times d}`..."); Jakubowski's
Theorem A.1, both parts, verbatim at 2057–2077, confirming it is genuinely stated for
`R^d`-valued supermartingales as claimed — this is the round's central "free lunch" and it holds
up exactly. [Nutz–Stebegg] arXiv source: Proposition 2.1 verbatim at line 583, "finite measures on
`R`" — confirms the one-dimensional-only citation is accurate. [Hirsch–Roynette] abstract
confirmed via search: `R^d`-peacock `\iff` same marginals as an `R^d`-martingale (convex order
only) — martingale-only as claimed. Searched independently for any multi-dimensional
supermartingale transport paper (2025–2026 sweep, several query variants); found none — the
closest candidate, Bayraktar–Norgilas's "Generalizing Super/Sub MOT" (arXiv:2407.13002), is
confirmed one-dimensional ("work on the real line") — consistent with the note's own claim that
this literature slot is empty.

## Scope discipline

Confirmed the note stays inside "`R^d` extension only": no uniqueness claim, no quasi-sure/
measurable-cost claim, no unbounded-cost (BDN-family) claim, and the general-`T`
right-isolated-point case is explicitly and correctly left open (Remark 6.5(i) only closes the
`T=[0,1]` sliver, honestly labeled as such). `grep` for TODO/PLACEHOLDER/FIXME/NotImplemented in
both the note and the code: no matches.

## Fixes applied directly to the note (this round)

1. Proposition 5.2, Step 2: inserted the missing topology specification for `H` (pointwise
   convergence + dominated-convergence argument) that makes the Sion invocation rigorous.
2. Lemma 7.3: added Remark 7.3′ documenting the knife-edge counterexample to the literal
   "for every `\omega`" claim and its zero-cost repair (barrier at `R-\varepsilon`, `\varepsilon\to0`),
   noting the same defect and repair apply to attempt 2's original `d=1` Lemma 5.1.

Neither fix changes any theorem statement, numeral, or downstream consequence.

## Bottom line

This is careful, honest work. The identification of the "real" obstruction (attempt 1's Cramér–
Wold diagnosis) as a *correct-but-misattributed* obstacle — basket puts really do fail, but the
right multi-dimensional analogue of a put is the worst-of/rainbow option, not the basket — is the
genuine mathematical contribution of the round, and it is proved correctly. The new nonemptiness
input (Proposition 5.2) is a real theorem, not a citation, and its proof survives independent
re-derivation modulo the one topology gap (now closed). Both technical gaps found are minor,
boundary-case, and either self-disclosed by the note or inherited unchanged from already-confirmed
prior work; both are now patched. Verdict stands at **CONFIRMED**.
