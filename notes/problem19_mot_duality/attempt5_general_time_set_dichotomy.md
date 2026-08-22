# Problem 19 — SMOT/MOT, layer 5: the general time set `T`, and an exact dichotomy at right-isolated points

**Attempt 5.** Branch `attempts/problem19-general-time-set-dichotomy`, written 2026-08-22.
Continues attempt 1 (`attempt1_smot_full_marginals_first_duality.md`: Kantorovich duality
`P = D1` for supermartingale optimal transport on `D([0,1],R)` with a continuum of marginals),
attempt 2 (`attempt2_smot_semistatic_superhedging_duality.md`: `P = D1 = D2ˢ = D3ˢ`), attempt 3
(`attempt3_rd_worstof_put_reduction.md`: the whole package in `R^d`, worst-of puts), attempt 4
(`attempt4_mixed_cone_identification_trichotomy.md`: the general-cone identification
trichotomy). All four are CONFIRMED by two independent adversarial verifications each.

This round closes **the oldest unclosed item in the thread**, flagged in attempt 1's
Remark 5.4 and carried unchanged as "explicitly out of scope" through attempts 2, 3 and 4:
the general-`T` reduction, at time sets `T` with RIGHT-ISOLATED points.

---

This round's scoped target and result, in one paragraph:

> **Result (headline).** The general-`T` question splits cleanly into two halves, and BOTH are
> settled here. **(1) EXISTENCE and CLOSEDNESS: an exact dichotomy, and the obstruction is
> REAL.** Call `t ∈ T` a *right-accumulation point* if `t = 1` or `T ∩ (t, t+ε) ≠ ∅` for every
> `ε > 0`, and write `T^ra` for the set of these. Then for every `T ⊆ [0,1]` with `{0,1} ⊆ T`:
> `M(µ)` (resp. `𝒮(µ)`) is `S`-closed for **every** càdlàg peacock `µ` on `T`, and a primal
> optimizer exists for every peacock and **every bounded `S`-continuous** cost, **if and only
> if** `T^ra = T`. Sufficiency is Theorem A; necessity is Theorem E, an explicit two-line
> counterexample at any right-isolated point, with a **bounded `S`-continuous** cost — so
> attempt 1's Remark 5.4 is upgraded from "a proof-gap observation, not a counterexample" to a
> genuine mathematical obstruction, at least for the attainment half. Theorem A is a strict
> improvement on [GTT, Lem. 3.7(ii)/Prop. 3.15(ii)], whose hypothesis is `T₀ = T`
> (right-CONDENSATION: `[t,t+ε) ∩ T` uncountable) — strictly stronger than `T^ra = T`, which
> fails to be implied by nothing more than nonemptiness; e.g. `T = Q ∩ [0,1]` has `T^ra = T`
> but `T₀ = {1}`. The engine of the improvement is a new device, the **time-averaged sandwich**
> (§3): test the limit against `ω ↦ ∫ρ(t)φ(ω_t)dt`, which is `S`-CONTINUOUS with **no
> exceptional set at all**, instead of against `ω ↦ φ(ω_t)` at a single "good" time — this
> deletes Jakubowski's countable exceptional set `𝒯` from the identification argument, and
> deleting `𝒯` is exactly what turns "uncountably many times to the right" into "one time to
> the right". **(2) The VALUE reduction (`[GTT, Prop. 3.15(i)]`, the statement whose proof
> attempt 1 found gapped) is TRUE for ARBITRARY `T`** — Theorem D — as soon as the cost obeys a
> one-sided **forward-freeze modulus (FM)** at right-isolated times, a localized, grid-free form
> of [GTT]'s own Assumption 3.10(1). Since [GTT]'s Theorem 3.16 (the general-`T` duality that
> Prop. 3.15(i) exists to serve) already requires Assumption 3.10(1) at every grid in order to
> have the finite-`T` duality it quotes, **the downstream duality theorem is unaffected by the
> gap**: the located gap is real, and it is repairable exactly where it is used. Combining:
> **every duality proved in attempts 1–4 — `P = D1 = D2ˢ = D3ˢ`, in `R^d`, for every closed
> convex cone, supermartingale and martingale — now holds for an ARBITRARY marginal time set
> `T ⊆ [0,1]` with `{0,1} ⊆ T`**, with primal attainment additionally available exactly when
> `T^ra = T`. The residual open case is narrow and precisely located: general `T` with
> right-isolated points and a cost that is `S*`-usc and bounded above but violates (FM).
> Five numerical experiments (§9), run before the proofs, include a 990-instance LP check that
> the achievable law immediately after a right-isolated time is **exactly** the order interval
> `[µ_{t*}, µ_{σ(t*)}]` in the order dual to the model cone.

**Status labels** (house convention, unchanged): PROVEN (full proof written here),
PROVEN-modulo (relies on a precisely-cited external theorem used as a black box),
NUMERICAL (machine-checked on discretized instances), OPEN (precisely stated, unresolved).

Code: `research/problem19_mot_duality/p19_generalT_lp.py`; results
`research/problem19_mot_duality/results/p19_generalT_results.json` and
`.../p19_generalT_run_log.txt`.

---

## 0. Scope

**In scope.** An ARBITRARY marginal time set `T ⊆ [0,1]` with `{0,1} ⊆ T`, WLOG closed under
the lower-limit (Sorgenfrey) topology as [GTT, §2.1] observe; `Ω = D([0,1], R^d)` for every
`d ≥ 1`; both the martingale class `ℳ` (order `≤_cx`) and the supermartingale class `𝒮`
(componentwise, order `≤_cd`), and more generally the `K`-supermartingale class of attempt 4
for any pointed closed convex cone `K ⊆ R^d` (order `≤_K`); costs `ξ` that are `S*`-upper
semicontinuous and bounded from above. The single question: for which `T` do
**(a)** closedness of the feasible set, **(b)** primal attainment, and **(c)** the
continuum-to-finite value reduction `lim_n P(µ|T_n) = P(µ)` hold — the three ingredients that
attempts 1–4 needed and could only supply for `T₀ = T` (a,b) or `T = [0,1]` (c).

**Explicitly out of scope** (queued, unchanged from attempts 1–4): uniqueness; quasi-sure /
merely-measurable costs; [BDN]'s unbounded quadratic-variation cost family; the "K-shaving"
second-layer duality for a pointed cone `K ⊆ R^d_+` that is not a coordinate face (attempt 4's
side quest). None is touched below. The one place this round brushes attempt 4 is §5's
observation that when `µ_{t*}` and `µ_{σ(t*)}` have equal means the martingale and
supermartingale order intervals coincide — a local instance of attempt 4's collapse theorem,
recorded because experiment G5 ran into it, not pursued.

**What this round reuses rather than reproves.** Everything analytic below is built on
already-proven machinery from attempts 1–4 and is careful to say so at point of use:
Jakubowski's `S`-tightness criterion in its native `R^d` supermartingale form
([GTT, Thm A.1], attempt 1 (J1)–(J3)); the one-sided truncation/closedness theorem for the
model class itself (attempt 1's Thm 4.3, attempt 3's Prop. 6.1) — i.e. that a `⇒*_D`-limit of
(super)martingale measures is a (super)martingale measure — which is **not** where the gap
lives and is imported wholesale; the endpoint moment and downward-tail bounds (attempt 1's
Lem. 4.2, attempt 3's Lem. 2.4); the identification theorems (attempt 1's put sandwich,
attempt 3's worst-of puts Thm 4.2, attempt 4's `K*`-worst-of trichotomy Thm 4.3/4.7); the
`R^d` supermartingale Strassen/Kellerer theorems (attempt 3's Prop. 5.2, Cor. 6.3); the
time-change lemma (attempt 1's Prop. 6.2(i), attempt 2's Lem. 3.1: any nondecreasing
deterministic time change preserves (super)martingality). **Nothing in §§3–7 re-derives any of
these.** The round's own content is exactly: which time-set structures the package extends to,
and one new technical device (§3).

## 1. The gap, re-extracted from [GTT]'s own source

The arXiv LaTeX source of [GTT] (`arxiv.org/e-print/1507.01125` → `MT21.tex`, 2459 lines) was
downloaded again this round and the relevant passages read verbatim, not via attempt 1's
paraphrase. Line numbers are from that file. Everything quoted here is `R^d`-valued in the
source (`Ω := D([0,1],R^d)`, line 465), so the discussion is dimension-free from the start.

**1.1 The definitions (lines 483, 490, 709).** A `T`-peacock is `µ = (µ_t)_{t∈T}` with
`µ_s ⪯ µ_t` for `s ≤ t` in `T`; it is **càdlàg** if `t ↦ µ_t` is càdlàg on `T` for weak
convergence, and `𝒫^T_⪯` denotes the càdlàg peacocks (so weak right-continuity of `t ↦ µ_t`
along `T` is standing, exactly as in attempt 1's PCOCD definition). WLOG `T` is closed under the
lower-limit topology (line 490). And
`T₀ := {t ∈ T : t = 1, or [t, t+ε) ∩ T is uncountable for every ε > 0}` (line 709) — the
right-**condensation** points.

**1.2 Lemma 3.7 (`lemm:S_tight`, lines 711–780), verbatim structure.** For `P_n ∈ ℳ(µ^n)` with
`µ^n → µ` in `W1^T`: **(i)** `(P_n)` is `S`-tight and every limit point is a martingale measure;
**(ii)** *"Assume in addition that `T₀ = T`, then `P ∈ ℳ(µ)`."* The proof of (ii) is three
lines and is exactly where `T₀ = T` is spent:

> *"When `t ∈ T \ 𝒯`, by the convergence (3.2) and the fact that `µ^n → µ`, it follows that
> `P ∘ X_t^{-1} = µ_t`. Further, notice that `T₀ = T`, then for every `t ∈ T`, there exists a
> sequence `(t_i) ⊆ T \ 𝒯` decreasing to `t`. Using again the right continuity of `X`, we
> conclude `P ∘ X_t^{-1} = lim_i P ∘ X_{t_i}^{-1} = µ_t`."*

Here `𝒯 ⊆ [0,1)` is the **countable** exceptional set supplied by Jakubowski's theorem
(line 733 ff.: finite-dimensional convergence holds along any finite set of times in
`[0,1] \ 𝒯`), and it is **not under the prover's control** — it comes with the extracted
subsequence. The argument therefore needs `T ∩ (t, t+ε)` to be big enough to survive removal of
an arbitrary countable set, i.e. **uncountable**; that is precisely `T₀ = T`.

**1.3 Example 3.8 (`example:closeness`, lines 783–793): closedness genuinely fails.** `T = {0,1}`,
`µ_0 = δ_0`, `µ_1 = (δ_{-1}+δ_1)/2`, `P_n = law(Y·1_{[1/n,1]})` with `P(Y = ±1) = 1/2`. Each
`P_n ∈ ℳ(µ)`; the limit has `X_t = X_0` for all `t` with `law(X_0) = µ_1 ≠ µ_0`. The time-0
constraint escapes through the window `(0, 1/n)`. Note `0` is **right-isolated** in `T = {0,1}`.

**1.4 Proposition 3.15(i) (`th:approximation`, lines 870–903): the gapped statement.** Verbatim:

> *"Let `ξ` be `S*`-upper semicontinuous and bounded from above. For all `µ ∈ 𝒫^T_⪯`:
> (i) Assume that there exists an increasing sequence of finite sets `{T_n}` such that
> `1 ∈ T_n ⊆ T` for all `n` and `∪_n T_n` is dense in `T` under the lower limit topology. Then
> `lim_n P(µ^n) = P(µ)` with `µ^n := (µ_t)_{t∈T_n}`."*

and its proof, verbatim in full:

> *"It follows by the definition of `µ^n` that `P(µ^n)` is non-increasing with respect to `n`.
> Take a sequence `(P_n)` such that `P_n ∈ ℳ(µ^n)` and `P(µ) ≤ lim_n P(µ^n) = lim_n E^{P_n}[ξ]`.
> By Lemma 3.7 (i), there is a convergent subsequence `(P_{n_k})` with some limit `P ∈ ℳ`.
> **It follows by the same arguments in the proof of Lemma 3.7 that `P ∈ ℳ(µ)`** and, the upper
> semicontinuity of `ξ` yields `lim_n P(µ^n) = lim_k E^{P_{n_k}}[ξ] ≤ E^P[ξ] ≤ P(µ)."*

**No `T₀ = T` hypothesis appears in (i)** — it appears only in (ii), the existence statement.
The bolded sentence is the gap, and it is worse than a mere reuse of a hypothesis, in two
distinct ways that this round separates carefully:

- **(G-a) the marginal families are restrictions, not approximations.** Lemma 3.7's own
  identification step "`t ∈ T \ 𝒯` ⟹ `P∘X_t^{-1} = µ_t`" reads off the constraint from
  `µ^n_t → µ_t`; but in Prop. 3.15(i) the family `µ^n = (µ_t)_{t∈T_n}` is a **restriction** of
  `µ` to a finite `T_n`, so `µ^n_t` does not exist at all for `t ∉ T_n`, and `P_n` carries **no**
  constraint there. For `t ∈ S := ∪_n T_n` the constraint holds for all large `n` and the step
  survives; for `t ∈ T \ S` it does not even typecheck. (This is exactly what attempt 3's
  verifier #2 re-derived independently from the source.)
- **(G-b) the countable exceptional set.** Even at `t ∈ S`, identification needs `t ∉ 𝒯`; and
  `S` is countable (an increasing union of finite sets) while `𝒯` is countable, so `S ⊆ 𝒯` is
  not excluded a priori. Lemma 3.7(ii)'s repair — take `t_i ∈ T \ 𝒯` decreasing to `t` — needs
  `T ∩ (t, t+ε)` uncountable, which lower-limit density of `S` in `T` does **not** give.

**1.5 What the gap does and does not threaten.** Theorem 3.16 (`coro:duality`, lines 911–930)
derives the general-`T` dualities from Prop. 3.15(i) plus the finite-`T` dualities; so
Prop. 3.15(i) is load-bearing for the general-`T` duality but for nothing else in [GTT]. Their
Prop. 3.15(ii) (existence) is correctly hypothesized (`T₀ = T`) and is not affected.

**1.6 Fresh literature sweep (2026-08-22).** Searched for any paper since [GTT] patching this
specific point, and for general-index-set existence/duality results in the broader (non-finance)
multi-marginal optimal transport literature that could transfer. Nothing found: the
continuous-time multi-marginal MOT/SMOT line (Cheridito–Kiiski–Prömel–Soner Math. Ann. 2021;
Källblad–Tan–Touzi AAP 2017; Henry-Labordère–Tan–Touzi SPA 2016; Bayraktar–Deng–Norgilas 2023;
Deng–Guo–Norgilas 2026) either fixes `T = [0,1]`, or works with two/finitely many marginals, or
routes through Skorokhod embedding; the general multi-marginal OT literature that does treat
arbitrary index sets (unified Kantorovich duality, multimarginal `c`-convexity, dynamical MMOT)
carries no order/martingale constraint linking the marginals, and it is exactly the
`order + càdlàg` interaction that produces the right-isolated-point phenomenon. No erratum for
[GTT] exists. The gap has stood since 2017 and this note is, as far as this round could
determine, the first treatment of it.

## 2. What attempt 3 actually fixed, and why it worked — precisely

The brief asks first for an exact account of attempt 3's own side-effect fix (its Rmk 6.5(i)),
including whether the technique is intrinsically more robust or whether `T = [0,1]`'s
connectedness was load-bearing. The answer is sharp, and it is **not** the Sion-minimax route.

**2.1 Two independent things happen in attempt 3, and only one of them touches the gap.**
Attempt 3 contains (a) a Sion-minimax proof of the `R^d` supermartingale **Strassen** theorem
(its Prop. 5.2) supplying one-period *nonemptiness*, and (b) a **continuum-to-finite reduction**
(its Thm 6.2) whose identification step is a *worst-of-put sandwich*. The gap of §1 lives in the
identification step, i.e. in (b), and (a) plays no role in it beyond guaranteeing the grid
problems are nonempty. So: the Sion route is **not** what closes the gap, and the question "does
minimax robustness extend to general `T`?" is a false lead. The correct answer to the brief's
question 1 is: attempt 3 avoided [GTT]'s Lemma 3.7(ii) machinery because it replaced the
*constraint-reading* identification (`µ^n_t → µ_t`, needs `t` constrained) by a *two-sided
squeeze* between constrained times (`µ_a(φ) ≤ E[φ(X_τ)] ≤ µ_b(φ)` with `a,b` grid points),
which needs no constraint at `τ` at all — thereby repairing (G-a) but not (G-b).

**2.2 The exact scope of what attempt 3 fixed.** Its Thm 6.2 identification step needs, for each
test function `φ` in the order cone and each `τ` in a co-countable set:

  (i) `a, b ∈ S = ∪_m G_m` with `a ≤ τ ≤ b`, `a ↑ τ` and `b ↓ τ` — i.e. **`S` accumulates at
      `τ` from BOTH sides**;
  (ii) `τ ∉ 𝒯` — the exceptional-set condition (G-b) is **still there**, and is what forces the
      conclusion to be stated only for co-countably many `τ`, then propagated to all `t` by
      right-continuity of paths;
  (iii) `t ↦ µ_t(φ)` continuous at `τ` — automatic off a countable set, by monotonicity.

Attempt 3's own Rmk 6.5(i) already noted, correctly, that `|G_m| → 0` is not what is used;
what is used is (i). For `T = [0,1]` with lower-limit-dense `S`, (i) holds at every
`τ ∈ (0,1)` and there are co-countably many `τ` satisfying (ii)–(iii), and every `t ∈ [0,1]` is
a decreasing limit of such `τ`. **That is the whole of the `T = [0,1]` fix, and it is a fix of
(G-a) only.** Connectedness of `[0,1]` is load-bearing in exactly one place — clause (i)'s
LEFT-accumulation requirement — and clause (ii) survives untouched.

**2.3 Why (i) blocks the naive extension, and why it is the wrong thing to attack.** Take
`T` right-accumulated everywhere but countable, e.g. `T = Q ∩ [0,1]`, or take `T` with
`T ∩ (t, t+ε) = {s_1 > s_2 > … ↓ t}` discrete. In the second case no `τ ∈ (t, t+ε) \ S` is
left-accumulated by `S`, so clause (i) fails at every unconstrained `τ` there; the only usable
`τ` are the `s_k` themselves, which are constrained (so no squeeze is needed) but may all lie
in `𝒯` (so clause (ii) fails). Attacking (i) is therefore pointless: **the binding constraint
at general `T` is (ii), the exceptional set** — and §3 removes it outright, at which point (i)
also becomes unnecessary, because at a constrained time one does not need a squeeze at all.

**2.4 Summary table (what was true before this round).**

| statement | `T` finite | `T = [0,1]` | `T₀ = T` | general `T` |
|---|---|---|---|---|
| limit of models is a model (`P ∈ ℳ` / `𝒮`) | ✓ [GTT L3.7(i)] / att.1 Thm 4.3 | ✓ | ✓ | ✓ (never gapped) |
| `ℳ(µ)`/`𝒮(µ)` closed | ✗ (Ex. 3.8) | ✓ | ✓ [GTT L3.7(ii)] | **?** |
| primal attainment | ✗ | ✓ att.1 Cor 5.2 | ✓ | **?** |
| reduction `lim_n P(µ|T_n) = P(µ)` | trivial | ✓ att.3 Rmk 6.5(i) | **gapped** | **gapped** |

The two `?` rows and the two `gapped` cells are this round's targets.

## PLACEHOLDER — 3. The time-averaged sandwich

## PLACEHOLDER — 4. Theorem A: identification at right-accumulation points

## PLACEHOLDER — 5. Theorem C: the order sandwich at right-isolated points, and its sharpness

## PLACEHOLDER — 6. Theorem B/E: the dichotomy — closedness and existence

## PLACEHOLDER — 7. Theorem D: the value reduction for arbitrary T under a freeze modulus

## PLACEHOLDER — 8. What this buys downstream

## PLACEHOLDER — 9. Numerics

## PLACEHOLDER — 10. Honest audit and soft spots

## PLACEHOLDER — 11. What remains

## PLACEHOLDER — References
