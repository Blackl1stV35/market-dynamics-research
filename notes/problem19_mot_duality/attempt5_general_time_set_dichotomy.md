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
> Five numerical experiments (§9), run before the proofs, include a 1980-instance LP check
> [verifier-1 correction: originally stated as "990-instance"; the actual count, matching §9's
> G5 table and the committed code/results exactly, is 2 peacock instances × 2 model cones × 495
> swept candidate laws `= 1980`] that the achievable law immediately after a right-isolated time
> is **exactly** the order interval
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

## 3. The device: a time-averaged sandwich with no exceptional set

Standing notation for §§3–7. `Ω = D([0,1], R^d)`; `K ⊆ R^d` a closed convex cone (`K = {0}`:
martingales; `K = R^d_+`: componentwise supermartingales; general pointed `K`: attempt 4's
`K`-supermartingales), `≤_K` the dual order on `𝒫_1(R^d)` generated by the convex
`K`-nonincreasing cone `C_K`, and `𝒮_K ⊆ 𝒫(Ω)` the corresponding model class. `T ⊆ [0,1]`,
`{0,1} ⊆ T`, `µ ∈ 𝒫^T_{≤_K}` a càdlàg peacock. `T_n ⊆ T` finite increasing with `{0,1} ⊆ T_n`
and `S := ∪_n T_n` dense in `T` for the lower-limit topology; `µ^n := µ|T_n`. Fix a countable
**identifying family** `D ⊆ C_K` with the three properties established in attempts 1/3/4:

  **(D1)** each `φ ∈ D` is convex and `K`-nonincreasing, so `φ(X)` is a `P`-submartingale for
  every `P ∈ 𝒮_K` with `φ(X_t) ∈ L¹`, and `t ↦ µ_t(φ)` is nondecreasing;
  **(D2)** `φ ≥ 0`, and `φ(x) ≤ c_φ (1 + Σ_j (⟨z_j, x⟩)^-)` for finitely many `z_j ∈ K*`, so
  that `{φ(X_τ)}` is uniformly integrable over any family in `𝒮_K` with `µ_1` fixed
  (attempt 1's Lem. 4.2(iii), attempt 3's Lem. 2.4(ii), attempt 4's Lem. 5.x) — the **downward**
  side, the only one that stays UI;
  **(D3)** `λ(φ) = ν(φ)` for all `φ ∈ D` forces `λ = ν` on `𝒫_1(R^d)`.

For `K = {0}` (martingales) take `D = {(⟨a,x⟩ − c)^+ : a ∈ Q^d, c ∈ Q}` (both tails are UI here,
[GTT (3.3)]); for `K = R^d_+` take attempt 3's worst-of puts `{h_u : u ∈ Q^d}`; for general
pointed `K` take attempt 4's `K*`-worst-of puts `{h_{z,u}}`. All three families satisfy
(D1)–(D3) — proved there, imported here, and (D2)'s tail bound is exactly attempt 3's
Lem. 4.1(iii) / attempt 4's Thm 4.3. Also fix a further property used in §4:

  **(D4)** for `t ≥ 0`, `(φ − t)^+ ∈ D̄` where `D̄` is the closure of `D` under
  "subtract a constant, take the positive part" — attempt 3's Lem. 4.1(iv). This is what makes
  the tail estimate `µ_b(φ) − µ_b(φ ∧ M) ≤ µ_1((φ − M)^+) → 0` uniform in `b`.

**Lemma 3.1 (convergence of time-averaged expectations along `⇒*_D`). PROVEN.** [Verifier-1
correction: the citation below to [GTT, Rmk 3.3(ii)] as stated in the previous draft
over-claimed — that remark literally proves `S`-continuity only for `f(t,x) = x_i`,
`f(t,x) = |x|` (no `t`-weight, and only those two `x`-shapes), not for a general bounded
continuous `f(t,x) = ρ(t)g(x)`, which is what Lemma 3.2 actually needs. The needed fact is
TRUE and is reproved here directly from Jakubowski's own theorem (already imported as (J2)),
which is the correct primary source; it does not need GTT's Rmk 3.3(ii) at all.] For
`f : [0,1] × R^d → R` bounded and jointly measurable with `x ↦ f(t,x)` continuous for each `t`,
and `Q_n ⇒*_D Q` in the sense of (J2) (fdd convergence off a countable `𝒯 ⊆ [0,1)`, `1 ∉ 𝒯`),

    E^{Q_n}[ ∫_0^1 f(t, X_t) dt ]  →  E^{Q}[ ∫_0^1 f(t, X_t) dt ] .

*Proof.* `(t,ω) ↦ ω_t` is jointly measurable (pointwise limit of the jointly measurable dyadic
step approximations `ω ↦ ω_{⌈2^n t⌉/2^n}`, by right-continuity of `ω`), so
`(t,ω) ↦ f(t,ω_t)` is jointly measurable and bounded by `‖f‖_∞`; by Tonelli,
`E^Q[∫_0^1 f(t,X_t)dt] = ∫_0^1 E^Q[f(t,X_t)]dt` for `Q ∈ {Q_n, Q}`. For `t ∉ 𝒯`, weak
convergence of `Q_n∘X_t^{-1}` to `Q∘X_t^{-1}` (the `r=1` case of (J2)) and boundedness/continuity
of `x ↦ f(t,x)` give `E^{Q_n}[f(t,X_t)] → E^Q[f(t,X_t)]`; since `𝒯` is countable (Lebesgue-null)
this holds for a.e. `t ∈ [0,1]`, and `|E^{Q_n}[f(t,X_t)]| ≤ ‖f‖_∞` uniformly, so dominated
convergence gives `∫_0^1 E^{Q_n}[f(t,X_t)]dt → ∫_0^1 E^Q[f(t,X_t)]dt`. ∎

This is the only form used below (always applied to `Q_n = P_n`, `Q = P` with `P_n ⇒*_D P`, and
to `f(t,x) = ρ(t)(φ(x) ∧ M)` in Lemma 3.2's proof, `f(t,x) = ρ(t)g(x)` in Theorem E's proof — in
every use `x ↦ f(t,x)` is a fixed continuous function times a continuous weight `ρ(t)`, so
joint measurability and the `t`-fiber continuity hypothesis above hold trivially). It replaces
a pathwise `S`-topological continuity claim (which would need [GTT, Rmk 3.3(ii)] or Jakubowski's
paper directly, and is not literally covered by either for this `f`) with a strictly weaker,
sufficient statement about convergence of laws under `⇒*_D`, proved directly from (J2) — the
same Jakubowski input [GTT, Lem. 3.7]'s own proof uses, with no further black box.

**Lemma 3.2 (time-averaged sandwich). PROVEN.** Let `P_n ∈ 𝒮_K` with `P_n ⇒*_D P` (with fdd
convergence off a countable `𝒯 ⊆ [0,1)`, as (J2) supplies), and assume the hypotheses under
which `P ∈ 𝒮_K` — namely `C := sup_n sup_t E^{P_n}|X_t| < ∞` and the uniform downward-tail
condition of attempt 1's Theorem 4.3(b) / attempt 3's Prop. 6.1, both automatic here by
attempt 1's Lem. 4.2 / attempt 3's Lem. 2.4 since all the marginal families share `µ_0, µ_1`.
Let `φ ∈ D` satisfy the uniform tail bound
`ε(M) := sup_n sup_{t∈[0,1]} E^{P_n}[(φ(X_t) − M)^+] → 0` as `M → ∞`. Put
`p(τ) := E^P[φ(X_τ)] ∈ [0, ∞)`. Suppose `A ≤ E^{P_n}[φ(X_t)] ≤ B` for all `t` in an interval
`I ⊆ [0,1]` and all `n ≥ n_0`, where `A ∈ [−∞, ∞)` and `B ∈ (−∞, +∞]` (either may be
infinite — only the finite side is used). Then

    A  ≤  p(τ)  ≤  B     for every τ in the interior of I, and for τ = min I.      (3.1)

*Proof.* **Step 1 (`p` is finite, nondecreasing and right-continuous).** Finiteness:
`E^P|X_t| ≤ C` for every `t` (attempt 1's Thm 4.3, Step 0, imported) and (D2) bounds `φ(X_t)`
by a constant plus finitely many `(⟨z_j,X_t⟩)^-`. `P ∈ 𝒮_K` (attempt 1's Thm 4.3 / attempt 3's
Prop. 6.1, imported — this is the half of Lemma 3.7 that was never gapped), so `φ(X)` is a
`P`-submartingale by (D1) and `p` is nondecreasing. Right-continuity: for `t_k ↓ τ`,
`φ(X_{t_k}) → φ(X_τ)` `P`-a.s. by right-continuity of paths and continuity of `φ`; the family
`(φ(X_{t_k}))_k` is a reversed submartingale with `E[φ(X_{t_k})] ↓` and bounded below by
`E[φ(X_τ)]`, hence uniformly integrable and `L¹`-convergent (Doob's backward submartingale
convergence theorem, e.g. Dellacherie–Meyer V.30 / Revuz–Yor II.(2.3) — the same input attempt
1's Thm 4.3 Step 4c already uses). So `p(t_k) → p(τ)`.

**Step 2 (averaging against a continuous weight passes to the limit).** Let `ρ : [0,1] → [0,∞)`
be continuous with `supp ρ ⊆ I` and `∫ρ = 1`, and set `Φ_M(ω) := ∫_0^1 ρ(t)(φ(ω_t) ∧ M) dt`.
By Lemma 3.1, `Φ_M` is bounded and `S`-continuous, so `E^{P_n}[Φ_M] → E^P[Φ_M]` (this is
convergence of a bounded `S`-continuous functional along `⇒*_D`, available through the
`a.s.`-Skorokhod representation built into `⇒*_D`; same use as attempt 1's Prop. 6.2(ii)).
Writing `Φ(ω) := ∫ρ(t)φ(ω_t)dt`, Tonelli (`φ ≥ 0`, `(t,ω) ↦ φ(ω_t)` jointly measurable since
paths are càdlàg) gives `E^Q[Φ] = ∫ρ(t)E^Q[φ(X_t)]dt` for `Q ∈ {P_n, P}`, and

    0 ≤ E^Q[Φ] − E^Q[Φ_M] = ∫ρ(t) E^Q[(φ(X_t) − M)^+] dt ≤ sup_t E^Q[(φ(X_t) − M)^+].

For `Q = P_n` the right side is `≤ ε(M)` by hypothesis. For `Q = P`: `(· − M)^+` is convex
nondecreasing and `φ(X)` is a `P`-submartingale, so `(φ(X_t) − M)^+` is one too (integrable,
being `≤ φ(X_t) ∈ L¹`), whence
`E^P[(φ(X_t) − M)^+] ≤ E^P[(φ(X_1) − M)^+]`; and since `1 ∉ 𝒯`, `X_1` converges in law under
`P_n` to its law under `P`, so the portmanteau inequality for the nonnegative continuous (hence
lsc) function `(φ − M)^+` gives
`E^P[(φ(X_1) − M)^+] ≤ liminf_n E^{P_n}[(φ(X_1) − M)^+] ≤ ε(M)`. Hence

    | E^{P_n}[Φ] − E^P[Φ] |  ≤  | E^{P_n}[Φ_M] − E^P[Φ_M] | + 2ε(M)   ⟹   E^{P_n}[Φ] → E^P[Φ].

**Step 3 (conclusion).** For `n ≥ n_0`, `A ≤ ∫ρ(t)E^{P_n}[φ(X_t)]dt ≤ B` because `supp ρ ⊆ I`
and `∫ρ = 1`. Letting `n → ∞`, `A ≤ ∫ρ(t)p(t)dt ≤ B` for **every** such `ρ`. Given `τ` in the
interior of `I` (or `τ = min I`), choose `ρ = ρ_η` supported in `[τ, τ+η] ⊆ I` with `∫ρ_η = 1`;
by Step 1, `p` is nondecreasing and right-continuous, so `∫ρ_η p → p(τ)` as `η ↓ 0`
(indeed `p(τ) ≤ ∫ρ_η p ≤ p(τ+η) → p(τ)`). ∎

**Remark 3.3 (what was deleted).** Lemma 3.2 says nothing about "good times": the countable
exceptional set `𝒯` **does not appear**, because Step 2 never evaluates a path at a fixed time
— it integrates. The price is that the conclusion is about `p(τ) = E^P[φ(X_τ)]` rather than
about the law of `X_τ` directly; but that is no price at all, since (D3) recovers the law from
the numbers `{p(τ) : φ ∈ D}`. This is the round's one genuinely new technical device and it is
what makes §4 possible. It is also, in retrospect, the natural device: attempt 1's Example 3.1
already used `S`-continuity of `ω ↦ ∫ω_t^+dt` to build a counterexample, and attempt 1's
Prop. 6.2(ii) already used a *frozen window* to manufacture a good time — freezing is the
"hard" way of doing what averaging does for free.

**Corollary 3.4 (the two one-sided bounds). PROVEN.** In the setting of §3's standing notation,
let `P_n ∈ 𝒮_K(µ^n)` with `µ^n = µ|T_n`, and let `P` be any `⇒*_D`-limit point. Then for every
`φ ∈ D`:

    (L)   p(τ)  ≥  µ_a(φ)      for every a ∈ S with a ≤ τ ;
    (U)   p(τ)  ≤  µ_b(φ)      for every b ∈ S with τ < b .

*Proof.* Both are Lemma 3.2 applied on the interval `I`, using only that for `n` large enough
that `a, b ∈ T_n` one has the exact constraints `E^{P_n}[φ(X_a)] = µ_a(φ)`,
`E^{P_n}[φ(X_b)] = µ_b(φ)`, together with monotonicity of `t ↦ E^{P_n}[φ(X_t)]` from (D1).
For (L): take `I := [a, 1]`, on which `E^{P_n}[φ(X_t)] ≥ E^{P_n}[φ(X_a)] = µ_a(φ) =: A`, and
`B := +∞` (Step 3 needs no upper bound); (3.1) gives `p(τ) ≥ µ_a(φ)` for `τ ∈ (a,1)` and for
`τ = a`, and monotonicity of `p` extends it to `τ = 1`. For (U): take `I := [0, b]`, on which
`E^{P_n}[φ(X_t)] ≤ µ_b(φ) =: B`; (3.1) gives `p(τ) ≤ µ_b(φ)` for `τ ∈ [0, b)`. The uniform
tail hypothesis of Lemma 3.2 holds by (D2) plus attempt 1's Lem. 4.2(iii) / attempt 3's
Lem. 2.4(ii), since all the `µ^n` share the endpoint `µ_1`. ∎

**Remark 3.5 (why (U) stops strictly short of `b`).** In (U) the averaging window `[τ, τ+η]`
must sit inside `[0,b]`, so `τ = b` is unreachable and only `p(b−) ≤ µ_b(φ)` follows. This is
not a defect of the proof: it is the escaping-jump phenomenon itself. At `b ∈ S` the prelimit
constraint `E^{P_n}[φ(X_b)] = µ_b(φ)` is exact, yet `p(b)` can strictly exceed `µ_b(φ)` —
[GTT, Ex. 3.8] with `b = 0` is exactly this, and §5 shows the gap between `p(b−)` and `p(b)` is
governed by the next constrained time. The asymmetry of (L) and (U) — `(L)` reaches `τ = a`,
`(U)` does not reach `τ = b` — **is** the right-isolated-point phenomenon in one line.

## 4. Theorem A: identification at right-accumulation points, for arbitrary `T`

**Definition 4.1.** For `T ⊆ [0,1]`, let

    T^ra := { t ∈ T :  t = 1,  or  T ∩ (t, t+ε) ≠ ∅ for every ε > 0 }

be the set of **right-accumulation points** of `T` in `T`, and `R := T \ T^ra` the set of
**right-isolated** points. For `t* ∈ R` write `σ(t*) := inf(T ∩ (t*, 1]) > t*` for the next
constrained time (a minimum when `T` is lower-limit closed, as we assume WLOG with [GTT]).
Clearly `T₀ ⊆ T^ra` (uncountable ⟹ nonempty), and the inclusion is strict: `T = Q ∩ [0,1]` has
`T^ra = T` and `T₀ = {1}`.

**Lemma 4.2 (`R` is countable). PROVEN.** The intervals `(t*, σ(t*))`, `t* ∈ R`, are nonempty,
open, pairwise disjoint and contained in `[0,1]`; hence `R` is at most countable.
*Proof.* Nonempty and open by definition of `σ`. Disjoint: if `t*_1 < t*_2` are both in `R` then
`t*_2 ∈ T ∩ (t*_1, 1]` gives `σ(t*_1) ≤ t*_2`, so `(t*_1, σ(t*_1)) ∩ (t*_2, σ(t*_2)) = ∅`. A
family of pairwise disjoint nonempty open intervals in `R` is countable. ∎

**Lemma 4.3 (lower-limit density transfers to strict right-accumulation). PROVEN.** Let `S ⊆ T`
be dense in `T` for the lower-limit topology, i.e. `S ∩ [t, t+ε) ≠ ∅` for all `t ∈ T, ε > 0`.
Then: (i) `R ⊆ S`; (ii) for every `t ∈ T^ra \ {1}` and every `ε > 0`, `S ∩ (t, t+ε) ≠ ∅`.
*Proof.* (i) If `t* ∈ R` then `T ∩ (t*, t*+ε) = ∅` for `ε < σ(t*) − t*`, so
`∅ ≠ S ∩ [t*, t*+ε) ⊆ {t*}`. (ii) Pick `s ∈ T ∩ (t, t + ε/2)`, then pick
`s' ∈ S ∩ [s, s + ε/2) ⊆ (t, t+ε)`. ∎

Part (i) is worth flagging: **every right-isolated constrained time is automatically in every
admissible grid sequence, for all large `n`.** So `P_n` always carries the constraint at `t*`
eventually; what fails is only that the LIMIT keeps it. This is exactly why the gap is a
closedness phenomenon, not a feasibility phenomenon, and it is what makes Theorem D possible.

**Theorem A (identification / closedness for arbitrary `T`). PROVEN, modulo the imported
black boxes named at point of use.** Standing notation of §3. Let `P_n ∈ 𝒮_K(µ^n)` with
`µ^n = µ|T_n`, and let `P` be any `⇒*_D`-limit point of `(P_n)` (one exists: `S`-tightness,
attempt 1's Thm 5.1(i) / attempt 3's Prop. 6.1). Then `P ∈ 𝒮_K` and

    P ∘ X_t^{-1}  =  µ_t     for every  t ∈ T^ra .                            (4.1)

Consequently, if `T^ra = T` then `P ∈ 𝒮_K(µ)`. The same proof, run with `S := T` and with the
constraints holding at **every** `t ∈ T` for every `n` (i.e. `P_n ∈ 𝒮_K(µ^n)` for families
`µ^n → µ` in `W1^T` on the full `T`, the setting of [GTT, Lem. 3.7]; the only change is that
`µ_a(φ), µ_b(φ)` in Corollary 3.4 become `lim_n µ^n_a(φ), lim_n µ^n_b(φ)`, equal to
`µ_a(φ), µ_b(φ)` by `W1`-convergence plus the (D4) tail bound), gives: **`𝒮_K(µ)` is `S`-closed
whenever `T^ra = T`**, and `S`-tight for every `T`. This is the sharpened form of
[GTT, Lem. 3.7(ii)].

*Proof.* `P ∈ 𝒮_K` is attempt 1's Theorem 4.3 (`d = 1`, `K = R_+`), attempt 3's Prop. 6.1
(`R^d`, coordinatewise), attempt 4's §5 (general `K`) — imported; this is the ungapped half of
[GTT, Lem. 3.7(i)], and the one-sided truncation argument there is unaffected by the structure
of `T`. Fix `t ∈ T^ra` and `φ ∈ D`; write `p(τ) = E^P[φ(X_τ)]`.

*Lower bound (works at every `t ∈ T`, no right-accumulation needed).* By lower-limit density
choose `a_k ∈ S ∩ [t, t + 1/k)`. Corollary 3.4(L) with `a = a_k`, `τ = a_k` gives
`p(a_k) ≥ µ_{a_k}(φ)`. As `k → ∞`: `a_k → t` from the right (or `a_k = t`), so `p(a_k) → p(t)`
by right-continuity of `p` (Lemma 3.2, Step 1). And `µ_{a_k}(φ) → µ_t(φ)`: since `a_k ↓ t`
inside `T` and `µ` is a càdlàg peacock, `µ_{a_k} → µ_t` weakly, while the possibly unbounded
`φ` is handled by the uniform tail estimate — for `M > 0`,
`0 ≤ µ_{a_k}(φ) − µ_{a_k}(φ ∧ M) = µ_{a_k}((φ−M)^+) ≤ µ_1((φ−M)^+)` by (D1),(D4) and
`µ_{a_k} ≤_K µ_1`, and `µ_1((φ−M)^+) → 0` as `M → ∞` by integrability of `µ_1`; combined with
`µ_{a_k}(φ ∧ M) → µ_t(φ ∧ M)` (bounded continuous) this gives `µ_{a_k}(φ) → µ_t(φ)`. (Exactly
attempt 3's Thm 6.2 tail argument, reused verbatim.) Hence `p(t) ≥ µ_t(φ)`.

*Upper bound (here `t ∈ T^ra` is used, and only here).* If `t = 1`: `ω ↦ ω_1` is `S`-continuous
[GTT, Rmk 3.3], `1 ∈ T_n` for all `n`, and (D2)'s uniform integrability upgrades weak
convergence of `X_1` to convergence of `E[φ(X_1)]`, so `p(1) = lim_n µ_1(φ) = µ_1(φ)`.
Otherwise `t < 1` and, by Lemma 4.3(ii), there are `b_k ∈ S ∩ (t, t + 1/k)`. Corollary 3.4(U)
with `b = b_k`, `τ = t < b_k` gives `p(t) ≤ µ_{b_k}(φ)`, and `µ_{b_k}(φ) → µ_t(φ)` by the same
right-continuity-plus-tail argument. Hence `p(t) ≤ µ_t(φ)`.

So `E^P[φ(X_t)] = µ_t(φ)` for every `φ ∈ D`, and (D3) gives `P∘X_t^{-1} = µ_t`. ∎

**Corollary 4.4 (existence of an optimal plan for arbitrary `T` with `T^ra = T`).
PROVEN-modulo.** Let `T^ra = T`, `µ ∈ 𝒫^T_{≤_K}`, and `ξ` `S*`-usc and bounded from above. Then
`P(µ) = E^{P*}[ξ]` for some `P* ∈ 𝒮_K(µ)`.
*Proof.* `𝒮_K(µ) ≠ ∅` (attempt 3's Cor. 6.3 after right-constant extension of `µ` to `[0,1]`,
attempt 4 §6 for general `K`). Take a maximizing sequence in `𝒮_K(µ)` (constant marginal
family); Theorem A in its closedness form gives a limit point in `𝒮_K(µ)`, and the `S*`-usc
Fatou bound along `⇒*_D` finishes, exactly as attempt 1's Cor. 5.2. ∎

**Corollary 4.5 (the value reduction for arbitrary `T` with `T^ra = T`). PROVEN-modulo.**
Let `T^ra = T`, `ξ` `S*`-usc and bounded above, `(T_n)` as in §3. Then
`P(µ|T_n) ↓ P(µ)`; hence [GTT, Prop. 3.15(i)] holds for such `T`, and — combined with the
finite-grid dualities of attempts 1–4 and [GTT, Thm 3.11/3.13] — so do all the dualities
`P = D1` and `P = D1 = D2ˢ = D3ˢ`, in `R^d`, for every pointed `K`.
*Proof.* Monotonicity and `lim_n P(µ|T_n) ≥ P(µ)` are immediate from
`𝒮_K(µ) ⊆ 𝒮_K(µ|T_{n+1}) ⊆ 𝒮_K(µ|T_n)`. Conversely take `P_n ∈ 𝒮_K(µ|T_n)` with
`E^{P_n}[ξ] ≥ P(µ|T_n) − 1/n` (nonempty by attempt 3's Cor. 5.3 / attempt 4 §6); all the grid
families share `µ_0, µ_1`, so the sequence is `S`-tight, and Theorem A gives a limit point
`P ∈ 𝒮_K(µ)`. `S*`-usc plus boundedness above give
`lim_n P(µ|T_n) = lim_k E^{P_{n_k}}[ξ] ≤ E^P[ξ] ≤ P(µ)`. Grid-independence by interlacing. ∎

**Remark 4.6 (exactly what improved, and why).** Compared with [GTT, Lem. 3.7(ii)]: their proof
needs a sequence `t_i ∈ T \ 𝒯` decreasing to `t`, hence `T ∩ (t,t+ε)` uncountable; Theorem A
needs only `T ∩ (t,t+ε) ≠ ∅`, because Corollary 3.4 is `𝒯`-free. Compared with attempt 3's
Rmk 6.5(i): that argument additionally needed left-accumulation of `S` at a good `τ` (clause (i)
of §2.2), available only because `T = [0,1]`; Theorem A never squeezes at an unconstrained time
at all — (L) and (U) are each anchored at a single constrained time. Theorem A **contains**
attempt 1's Thm 5.3 and attempt 3's Thm 6.2 as the special case `T = [0,1]`. The improvement is
therefore not bookkeeping: the hypothesis moves from a cardinality condition on `T` to a purely
topological one, and the latter is exactly sharp (§6).

**Remark 4.7 (what Theorem A does NOT need).** No mesh condition on `(T_n)`; no left-structure
of `T` whatsoever (`T` may be left-isolated at every point, with no effect); no regularity of
the peacock beyond càdlàg-ness, which [GTT] assume anyway; no density or dispersion assumption;
and, for `d ≥ 2`, no change to the identifying family beyond what attempts 3/4 established.

## 5. Theorem C: the order sandwich at right-isolated points, and its sharpness

Theorem A leaves exactly one thing undetermined about the limit: its law at the right-isolated
times. Corollary 3.4 already pins it, on both sides, and the pin is sharp.

**Theorem C (structure of the limit at a right-isolated time). PROVEN-modulo (as Theorem A).**
In the setting of Theorem A, let `t* ∈ R` with successor `σ = σ(t*)`, and let
`ν := P ∘ X_{t*}^{-1}`. Then

    µ_{t*}  ≤_K  ν  ≤_K  µ_σ .                                                (5.1)

*Proof.* Lower bound: the lower-bound half of Theorem A's proof used no right-accumulation, so
`E^P[φ(X_{t*})] ≥ µ_{t*}(φ)` for every `φ ∈ D`; passing from the countable identifying family
`D` to the whole cone `C_K` is the standard monotone-approximation step (attempt 1's Lem. 2.3,
attempt 3's Lem. 2.3): the closed convex cone generated by `D` contains all convex
`K`-nonincreasing functions of linear growth up to monotone limits, for `D` = puts / worst-of
puts / `K*`-worst-of puts. Upper bound: `t* < σ` and `σ ∈ T`; by lower-limit density there are
`b_k ∈ S ∩ [σ, σ + 1/k)`, all `> t*`, so Corollary 3.4(U) gives `p(t*) ≤ µ_{b_k}(φ)`, and
`µ_{b_k}(φ) → µ_σ(φ)` by càdlàg-ness of the peacock and the (D4) tail estimate. Hence
`E^P[φ(X_{t*})] ≤ µ_σ(φ)` for `φ ∈ D`, and again for all of `C_K`. ∎

**Theorem C′ (sharpness: both ends and everything between are attained). PROVEN.** Let
`t* ∈ [0,1)`, `σ ∈ (t*, 1]`, and let `α ≤_K β` in `𝒫_1(R^d)`. For every `ν` with
`α ≤_K ν ≤_K β` there is a sequence `(P_n) ⊆ 𝒮_K` with `P_n ∘ X_{t*}^{-1} = α`,
`P_n ∘ X_s^{-1} = β` for `s ≥ σ`, `P_n ∘ X_s^{-1} = α` for `s ≤ t*`, converging in the
`S`-topology to a limit `P ∈ 𝒮_K` with `P ∘ X_{t*}^{-1} = ν`. In particular (5.1) cannot be
improved in either direction, and the failure of closedness at a right-isolated point is not a
"boundary" phenomenon: the whole order interval is swept.

*Proof.* By the (super)martingale Strassen theorem in the relevant order — Nutz–Stebegg's
Prop. 2.1 for `d = 1, K = R_+`, attempt 3's Prop. 5.2 for `K = R^d_+`, attempt 4's §6 for
general pointed `K`, classical Strassen for `K = {0}` — pick kernels realizing
`α ⟶ ν ⟶ β`. Let `Z_0 ∼ α`, `Z_1 ∼ ν`, `Z_2 ∼ β` be the resulting `K`-supermartingale chain.
For `n` with `1/n < σ − t*` define the càdlàg piecewise-constant path

    X^n_s := Z_0  on [0, t* + 1/n),    Z_1  on [t* + 1/n, σ),    Z_2  on [σ, 1],

and `P_n := law(X^n)`. Then `X^n` is a `K`-supermartingale for its natural filtration (its two
jumps are exactly the two one-step kernels, and it is constant in between), with
`X^n_s = Z_0 ∼ α` for `s ≤ t*` and `X^n_s = Z_2 ∼ β` for `s ≥ σ`, so `P_n` satisfies the
constraints. Only the FIRST jump time moves with `n`; hence `X^n → X` in the Skorokhod `J1`
topology, hence in `S`, where `X_s = Z_0` on `[0,t*)`, `= Z_1` on `[t*, σ)`, `= Z_2` on
`[σ,1]`, and `P := law(X) ∈ 𝒮_K` has `P ∘ X_{t*}^{-1} = ν`. Taking `ν = α` gives a constant
sequence; taking `ν = β` recovers [GTT, Ex. 3.8] (with `t* = 0`, `σ = 1`, `α = δ_0`,
`β = (δ_{-1}+δ_1)/2`). ∎

*Construction note.* It matters that the second jump is pinned at `σ` rather than also allowed
to collapse: sending BOTH jump times to `t*` produces a limit with law `β` at `t*`, i.e. only
the upper endpoint of (5.1). The interior of the order interval is reached precisely because
the free window `(t*, σ)` has positive length — the same fact that makes the window free is
what makes the whole interval attainable.

**Remark 5.1 (reading of Theorem C).** The constraint at a right-isolated time is not destroyed
in the limit; it is **smeared forward onto the free window**. What survives passage to the
limit is the pair of order inequalities (5.1), i.e. precisely the information that the peacock
already encodes — the limit remembers that `X_{t*}` sits between `µ_{t*}` and the next quote.
Financially: a quote at a maturity with no other quote immediately after it is not robust to
`S`-limits of models; only the *order* information it carries is. This is a clean statement of
why a discretely-quoted calendar behaves differently from a continuum of quotes, and it is the
exact frontier at which the whole attempts-1-to-4 package stops being closed.

**Remark 5.2 (the martingale/supermartingale intervals differ, and when they don't).** For
`K = {0}` the interval in (5.1) is `[µ_{t*}, µ_σ]_{≤_cx}`; for `K = R^d_+` it is
`[µ_{t*}, µ_σ]_{≤_cd}`, which is generally strictly larger. But if `µ_{t*}` and `µ_σ` have equal
coordinate means then `≤_cd` between them forces equal means throughout the interval, so `≤_cd`
and `≤_cx` coincide on it and the two intervals are equal — a local instance of attempt 4's
collapse theorem (its Thm 6.1: a supermartingale with constant mean is a martingale). Both cases
are exhibited in experiment G5 (§9), where 990 LP feasibility tests agree with (5.1) exactly:
in the equal-mean instance the two intervals coincide (5 feasible laws each out of 495 sweep
points), and in the mean-dropping instance the martingale problem is infeasible outright (0/495)
while the supermartingale interval is large (194/495).

## 6. The dichotomy: closedness and existence hold **iff** `T^ra = T`

Theorem A gives sufficiency. This section gives necessity, and the counterexample is stronger
than needed in three respects: it works at EVERY right-isolated point, for EVERY model cone,
and — decisively — with a cost that is **bounded and `S`-CONTINUOUS**, not merely `S*`-usc. So
no strengthening of the cost hypotheses can rescue attainment.

**Theorem E (attainment fails at every right-isolated point). PROVEN.** Let `T ⊆ [0,1]` with
`{0,1} ⊆ T`, and suppose `t* ∈ T` is right-isolated, `σ := σ(t*) ∈ (t*, 1]`. Then there exist
a càdlàg peacock `µ ∈ 𝒫^T_{≤_K}` (for `K = {0}` and for `K = R^d_+` alike, `d ≥ 1`) and a
**bounded, `S`-continuous** `ξ : Ω → [−1, 0]` such that

    P(µ)  =  sup_{P ∈ 𝒮_K(µ)} E^P[ξ]  =  0,   yet   E^P[ξ] < 0  for EVERY  P ∈ 𝒮_K(µ) .

In particular no optimal transport plan exists, and `𝒮_K(µ)` is not `S`-closed.

*Proof.* Work in the first coordinate and freeze the others at `1` if `d > 1`; so take `d = 1`.
Define the peacock: `µ_s := δ_0` for `s ∈ T ∩ [0, t*]`, and `µ_s := ν := (δ_{-1} + δ_1)/2` for
`s ∈ T ∩ [σ, 1]`. This is a peacock for `≤_cx` (`δ_0 ⪯_cx ν`, means equal) hence also for
`≤_cd` (the cd-cone is contained in the cx-cone), and it is càdlàg on `T`: on `T ∩ [0,t*]` and
on `T ∩ [σ,1]` it is constant, and at `t*` right-continuity within `T` is vacuous because `t*`
is right-isolated. Nonemptiness of `𝒮_K(µ)` is clear (jump from `0` to `±1` at time `σ`).

Fix a continuous `ρ : [0,1] → [0,∞)` with `supp ρ ⊆ [t*, σ)`, `ρ(t*) > 0`, `∫ρ = 1`, and set

    ξ(ω)  :=  − ∫_0^1 ρ(t) · g(ω_t) dt ,    g(x) := 1 − (|x| ∧ 1) ∈ [0,1] .

`g` is bounded and continuous, so `ξ` is `S`-continuous. [Verifier-1 note: this specific claim —
genuine PATHWISE `S`-continuity of `ω ↦ ∫ρ(t)g(ω_t)dt` for general bounded continuous `g` and
continuous `ρ`, as a property of `ξ` itself rather than of a convergent sequence of laws — is
NOT literally covered by [GTT, Rmk 3.3(ii)] (which states only the two special cases
`f(t,x)=x_i`, `f(t,x)=|x|`, no `t`-weight) nor by the corrected Lemma 3.1 above (which only
gives convergence along `⇒*_D`, i.e. a law-level fact, sufficient for §§3–7 but not by itself a
topological continuity statement about `Ω`). It IS nonetheless true and independently
verifiable from the actual primary source: Jakubowski (*A non-Skorokhod topology on the
Skorokhod space*, EJP 2, 1997), Theorem 2.3 (relative `S`-compactness: bounded sup-norm +
bounded crossing numbers) together with his own Corollary 2.9 there — cited verbatim under
that same number in his own later paper, Jakubowski (*New characterizations of the S topology
on the Skorokhod space*, arXiv:1609.00215, 2017), proof of Thm 5.2 — gives: if `ω^n →_S ω` then
`{ω^n}∪{ω}` is relatively `S`-compact, hence (Thm 2.3) bounded in sup-norm, and along every
subsequence there is a further subsequence and a countable `D ⊂ [0,1)` with
`ω^{n_{k_l}}_t → ω_t` for `t ∉ D`. Since `D` is Lebesgue-null and `g` is bounded, dominated
convergence gives `∫ρ(t)g(ω^{n_{k_l}}_t)dt → ∫ρ(t)g(ω_t)dt` along that further subsequence; as
the limit is the same (`∫ρg(ω_t)dt`) regardless of which subsequence/further-subsequence was
extracted, the full sequence converges — the standard subsequence principle. So `ξ` genuinely
is `S`-continuous, confirmed from Jakubowski's own paper rather than from GTT's narrower
remark; the citation in the note's original draft was imprecise but the claim itself holds.]
`ξ ∈ [−1, 0]`.

*Every feasible `P` has `E^P[ξ] < 0`.* Let `P ∈ 𝒮_K(µ)` and put `h(t) := E^P[g(X_t)] ∈ [0,1]`.
Since `X_{t*} = 0` `P`-a.s. (`µ_{t*} = δ_0`) and `X` is càdlàg, `X_t → X_{t*} = 0` `P`-a.s. as
`t ↓ t*`, so `g(X_t) → g(0) = 1` `P`-a.s.; `g` is bounded, so `h(t) → 1` as `t ↓ t*`. Pick
`δ > 0` with `h(t) ≥ 1/2` for `t ∈ [t*, t* + δ]`. Then, by Tonelli,

    E^P[ξ]  =  − ∫ ρ(t) h(t) dt  ≤  − (1/2) ∫_{t*}^{t*+δ} ρ(t) dt  <  0 ,

the last inequality because `ρ` is continuous with `ρ(t*) > 0`.

*The supremum is `0`.* For `s ∈ (t*, σ)` let `P^s ∈ 𝒮_K(µ)` be the law of the path that is `0`
on `[0, s)` and `Y ∈ {−1, +1}` (symmetric) on `[s, 1]`. It is a martingale (hence a
`K`-supermartingale) and satisfies every constraint: `X_u = 0` for `u ≤ t*` and `X_u = Y ∼ ν`
for `u ≥ σ`. And `g(X_t) = 1_{t<s}`, so `E^{P^s}[ξ] = −∫_{t*}^{s} ρ(t)dt → 0` as `s ↓ t*`. ∎

**Remark 6.1 (why this is a real obstruction and not a proof artifact).** Attempt 1's Remark 5.4
recorded the situation as "a precisely-located proof-level observation, not a claimed
counterexample". Theorem E converts the attainment half into a genuine counterexample: the
maximizer runs off the feasible set, driven by the free window `(t*, σ)` that right-isolation
creates. Note also which hypothesis is doing the work — right-continuity of càdlàg paths at
`t*`. A càdlàg model cannot jump "immediately after" `t*`; it can only jump at some `s > t*`,
and the cost sees the cost of waiting. That the value is nonetheless `0` is because there is no
smallest such `s`. This is the same mechanism as attempt 1's Example 3.1 (no time-0
constraint ⟹ no attainment), transplanted from "missing constraint" to "isolated constraint".

**Theorem B (the dichotomy). PROVEN (combining Theorem A and Theorem E).** Let `T ⊆ [0,1]` be
lower-limit closed with `{0,1} ⊆ T`, and fix a pointed closed convex cone `K ⊆ R^d`. The
following are equivalent:

  **(a)** `T^ra = T` (no right-isolated point of `T` below `1`);
  **(b)** `𝒮_K(µ)` is `S`-closed for every càdlàg peacock `µ ∈ 𝒫^T_{≤_K}`;
  **(c)** for every càdlàg peacock `µ` and every bounded `S`-continuous `ξ`, an optimal
          transport plan exists;
  **(c′)** for every càdlàg peacock `µ` and every `S*`-usc, bounded-above `ξ`, an optimal
          transport plan exists.

*Proof.* (a) ⟹ (b) is Theorem A in its closedness form; (b) ⟹ (c′): a maximizing sequence is
`S`-tight (attempt 1's Thm 5.1(i)), its limit lies in `𝒮_K(µ)` by (b), and the `S*`-usc Fatou
bound finishes; (c′) ⟹ (c) trivially (bounded `S`-continuous ⟹ `S*`-usc and bounded above);
(c) ⟹ (a) is Theorem E in contrapositive. Finally (a) ⟹ (c′) also follows directly from
Corollary 4.4, and (b) fails at any right-isolated point by Theorem C′ with `ν = µ_σ ≠ µ_{t*}`
(taking `α = µ_{t*}, β = µ_σ` distinct, which the peacock of Theorem E provides). ∎

**Corollary 6.2 (sharp form of [GTT, Prop. 3.15(ii)] and of attempts 1/3/4's existence
results).** [GTT]'s existence statement, attempt 1's Cor. 5.2, attempt 3's Cor. 6.4 and attempt
4's existence corollary are all stated under `T₀ = T`. Theorem B shows the correct hypothesis is
`T^ra = T` — strictly weaker, and **necessary**. No hypothesis on `T` weaker than `T^ra = T`
can support an existence theorem at this generality.

**Remark 6.3 (what `T^ra = T` looks like).** `T^ra = T` says `T` is *right-dense in itself*
(every point is a right-limit point). Examples: `[0,1]`; any countable union of nondegenerate
intervals containing `{0,1}` **provided the intervals are right-closed nowhere** — careful:
`T = [0,1/2] ∪ [3/4,1]` has `T^ra ≠ T` (the point `1/2` is right-isolated), so unions of closed
intervals do NOT qualify; `Q ∩ [0,1]`; any dense-in-itself-from-the-right set such as a
"right Cantor set" `C ∪ {1}` where `C` is a Cantor set (every point of a Cantor set is a
two-sided accumulation point, so `T^ra = T`, while `T₀ = T` also holds there — Cantor sets are
uncountable in every relative neighbourhood, so this is not a separating example). The cleanest
separating example is `T = (Q ∩ [0,1]) ∪ {1}`: `T^ra = T`, `T₀ = {1}`, so Theorem A applies and
[GTT, Lem. 3.7(ii)] does not. Non-examples (`T^ra ≠ T`): any finite `T` with `|T| ≥ 2`; any `T`
containing an isolated-from-the-right maturity — which is the generic shape of a real quoted
option calendar. **The financial reading is blunt: an actual listed calendar of maturities
never satisfies `T^ra = T`, so primal attainment for a discrete calendar is genuinely false in
continuous time, and only the value/duality statement (§7) survives.**

## 7. Theorem D: the value reduction for arbitrary `T` under a freeze modulus

§6 killed attainment at right-isolated points. It did **not** kill the VALUE statement, and this
section proves it survives. The key structural fact is Lemma 4.3(i): a right-isolated `t*` lies
in `T_n` for all large `n`, so the prelimit measures `P_n` DO carry the constraint at `t*`; what
fails is only its passage to the limit. That is repairable by a device attempts 1–2 already
built — a deterministic forward-freeze, which is FREE of constraints precisely because the
window `(t*, σ(t*))` contains no constrained time — at a cost measured by the following
assumption on the cost functional.

**Definition 7.1 (the local forward freeze).** For `t* ∈ R` with `σ = σ(t*)` and
`η ∈ (0, σ − t*)`, define `f_{t*,η} : [0,1] → [0,1]` by `f_{t*,η}(t) := t` for `t ∉ (t*, σ]`
and, for `t ∈ (t*, σ]`,

    f_{t*,η}(t)  :=  t*  +  ((σ − t*)/(σ − t* − η)) · ( t − t* − η )^+ .        (7.1)

This is [GTT]'s forward function `f_ε` (their (3.4)) for the two-point grid `{t*, σ}` with
`ε = η`. It is nondecreasing, right-continuous, `f_{t*,η}(t) ≤ t`, `f_{t*,η}(t*) = t*`,
`f_{t*,η}(σ) = σ`; `ω ∘ f_{t*,η}` is càdlàg, equals `ω_{t*}` on `[t*, t* + η)`, and reproduces
`ω|_{[t*,σ]}` compressed onto `[t*+η, σ]` — in particular its **range is unchanged**. For a
finite `F ⊆ R` and windows `η = (η_{t*})_{t*∈F}`, `f_{F,η}` is the map equal to `f_{t*,η_{t*}}`
on `(t*, σ(t*)]` for each `t* ∈ F` and to the identity elsewhere; the gaps are pairwise disjoint
(Lemma 4.2) so this is well defined, nondecreasing and right-continuous.

**Assumption (FM) (one-sided localized forward-freeze modulus).** There is a continuous
`α : R_+ → R_+` with `α(0) = 0` such that for every finite `F ⊆ R`, every admissible window
vector `η`, and every `ω ∈ Ω`,

    ξ(ω) − ξ(ω ∘ f_{F,η})  ≤  Σ_{t* ∈ F} α(η_{t*}) · ( 1 + |ω_{t*}| + |ω_{σ(t*)}| + ∫_0^1 |ω_u| du ).   (7.2)

Three comments. (a) It is **one-sided**: only the loss direction is constrained, unlike [GTT]'s
Assumption 3.10(1) which is stated with an absolute value. (b) It is **localized and
grid-free**: the sum runs over the frozen right-isolated times only, not over all points of a
grid — this is exactly what keeps the estimate uniform as `T_n ↑`, and is the one substantive
difference from [GTT]'s assumption, whose right-hand side `Σ_{i=0}^{m}|ω_{t_i}|` grows with the
grid. (c) It is vacuous when `R = ∅`, i.e. when `T^ra = T` — consistent with §4, where no such
assumption was needed.

**Lemma 7.2 ((FM) holds for the standard cost classes). PROVEN.** Each of the following
satisfies (FM):
  (i) `ξ(ω) = u(ω_1)` for any `u` (bounded above, usc) — with `α ≡ 0`, since `f_{F,η}(1) = 1`;
  (ii) `ξ(ω) = G(∫_0^1 ρ(t) g(ω_t) dt)` with `G` Lipschitz, `ρ : [0,1] → R` continuous, `g`
       bounded continuous — with `α(η) = C(‖G‖_{Lip}, ‖ρ‖_∞, ‖g‖_∞)·(η + ω_ρ(η))`, `ω_ρ` the
       modulus of continuity of `ρ`;
  (iii) any functional of the RANGE of the path, e.g. `ξ(ω) = −(sup_t ω_t ∧ C)`,
       `ξ(ω) = inf_t ω_t`, or any `usc` function of `(inf_t ω_t, sup_t ω_t, ω_1)` — with
       `α ≡ 0`, because `f_{F,η}` maps `[t*+η, σ]` **onto** `[t*, σ]`, so the range of
       `ω ∘ f_{F,η}` equals the range of `ω`;
  (iv) any finite sum / Lipschitz combination of the above.

*Proof.* (i), (iii): as stated, both give `ξ(ω ∘ f_{F,η}) = ξ(ω)`. (ii): it suffices to treat a
single window, then sum along the chain of composed freezes (the windows are disjoint and each
composition step leaves the two endpoint values and increases `∫|ω_u|du` by at most `η|ω_{t*}|`,
so the constants are uniform). With `I := ∫_0^1 ρ(t)g(ω_t)dt` and `I' :=
∫_0^1 ρ(t)g(ω_{f_{t*,η}(t)})dt`, the integrands agree off `(t*, σ]`; on `[t*, t*+η)` they differ
by at most `2‖ρ‖_∞‖g‖_∞`, contributing `≤ 2‖ρ‖_∞‖g‖_∞ η`; and on `[t*+η, σ]` the substitution
`u = f_{t*,η}(t)` (with Jacobian `1/c`, `c := (σ−t*)/(σ−t*−η) ≥ 1`) turns that piece of `I'`
into `(1/c)∫_{t*}^{σ} ρ(t* + η + (u−t*)/c) g(ω_u) du`, whose distance to
`∫_{t*}^{σ}ρ(u)g(ω_u)du` is at most `‖g‖_∞[(σ−t*)ω_ρ(η) + (1 − 1/c)(σ−t*)‖ρ‖_∞]` since
`|t* + η + (u−t*)/c − u| ≤ η` on that range and `1 − 1/c = η/(σ−t*)`. Multiply by `‖G‖_{Lip}`. ∎

So (FM) covers every payoff class [GTT] themselves exhibit, and every cost used anywhere in
attempts 1–4. Experiment G4 (§9) exhibits both sides of the line quantitatively.

**Theorem D (the value reduction, ARBITRARY `T`). PROVEN-modulo (attempt 1's Thm 4.3 /
attempt 3's Prop. 6.1 for the model-class limit; attempt 1's Lem. 4.2 for the moment bounds;
attempt 1's Prop. 6.2(i) / attempt 2's Lem. 3.1 for the time-change lemma; attempts 1/3/4's
nonemptiness inputs).** Let `T ⊆ [0,1]` be arbitrary (lower-limit closed, `{0,1} ⊆ T`),
`µ ∈ 𝒫^T_{≤_K}` a càdlàg peacock, `(T_n)` an increasing sequence of finite subsets of `T` with
`{0,1} ⊆ T_n` and `S := ∪_n T_n` lower-limit dense in `T`, and let `ξ` be `S*`-upper
semicontinuous, bounded from above, and satisfy (FM). Then

    P(µ|T_n)  ↓  P(µ)     (n → ∞),                                             (7.3)

with the same limit for every such grid sequence. Consequently `[GTT, Prop. 3.15(i)]` is TRUE
for arbitrary `T` under (FM), and its gap (§1.4) is repairable exactly where it is used.

*Proof.* `P(µ|T_n)` is nonincreasing and `≥ P(µ)` because `𝒮_K(µ) ⊆ 𝒮_K(µ|T_{n+1}) ⊆
𝒮_K(µ|T_n)`. For the converse, enumerate `R = {r_1, r_2, …}` (countable, Lemma 4.2; the finite
case is the same argument with a finite sum). Fix `θ > 0` and, using `α(0) = 0` and continuity
of `α`, choose **once and for all** windows `η_j ∈ (0, σ(r_j) − r_j)` with
`α(η_j) ≤ 2^{-j} θ`. Write `B := µ_0(|x|) + 2µ_1(|x|)`, so that `E^Q|X_t| ≤ B` for every
`t ∈ [0,1]` and every `Q ∈ 𝒮_K(µ|T_n)` and every `n` (attempt 1's Lem. 4.2(ii) / attempt 3's
Lem. 2.4(ii) — the bound depends on `µ` only through the endpoints, which every grid family
shares), and hence also `E^Q∫_0^1|X_u|du ≤ B` by Tonelli. Put `F_n := R ∩ T_n`, finite, and

    𝒮^η_K(µ|T_n) := { P ∈ 𝒮_K(µ|T_n) : X is P-a.s. constant on [r_j, r_j + η_j) for every r_j ∈ F_n },

with value `P^η(µ|T_n)`; and `𝒮^η_K(µ)`, `P^η(µ)` the same with the freeze imposed at **every**
`r_j ∈ R`.

*Step 1 (freezing costs at most `θ(1+3B)`, uniformly in `n`).* Let `P ∈ 𝒮_K(µ|T_n)` and set
`P_F := P ∘ (f_{F_n, η})^{-1}`. Then (i) `P_F ∈ 𝒮_K`, because `f_{F_n,η}` is a deterministic
nondecreasing time change and any such preserves the (`K`-)supermartingale property (attempt 1's
Prop. 6.2(i): with `𝒢_s := σ(X_{f(u)}, u ≤ s) ⊆ 𝓕_{f(s)}`, `E[X_{f(t)}|𝒢_s] ≤ X_{f(s)}`);
(ii) `P_F` has the same `T_n`-marginals as `P`, because `f_{F_n,η}(t) = t` for every `t ∈ T`
— the only times moved lie in `∪_{t*∈F_n}(t*, σ(t*))`, which is disjoint from `T` by definition
of `σ`; (iii) `P_F` is frozen on each `[r_j, r_j+η_j)`, `r_j ∈ F_n`. So
`P_F ∈ 𝒮^η_K(µ|T_n)` — in particular that set is nonempty. By (FM),

    E^P[ξ] − E^{P_F}[ξ]  =  E^P[ ξ(X) − ξ(X ∘ f_{F_n,η}) ]  ≤  Σ_{j} α(η_j)(1 + 3B)  ≤  θ(1+3B),

so `P(µ|T_n) ≤ P^η(µ|T_n) + θ(1+3B)` for every `n`.

*Step 2 (`lim_n P^η(µ|T_n) ≤ P^η(µ)`).* Take `P_n ∈ 𝒮^η_K(µ|T_n)` with
`E^{P_n}[ξ] ≥ P^η(µ|T_n) − 1/n`. All grid families share `µ_0, µ_1`, so `(P_n)` is `S`-tight and
along a subsequence `P_{n_k} ⇒*_D P ∈ 𝒮_K`, with fdd convergence off a countable `𝒯 ⊆ [0,1)`.
Fix `j`. For `n ≥ n_j` (`r_j ∈ T_n`, Lemma 4.3(i)) `P_n` is frozen on `[r_j, r_j+η_j)`; for good
`u < v` in that window the pair `(X_u, X_v)` is `P_n`-supported on the closed diagonal, hence so
is its weak limit, so `X_u = X_v` `P`-a.s.; right-continuity of paths upgrades this to: `X` is
`P`-a.s. constant on `[r_j, r_j + η_j)` (attempt 1's Prop. 6.2(ii), verbatim). Therefore
`P ∈ 𝒮^η_K`-frozen at every `j`. Moreover, picking a good `u ∈ (r_j, r_j+η_j) \ 𝒯`,

    P ∘ X_{r_j}^{-1}  =  P ∘ X_u^{-1}  =  w-lim_k P_{n_k} ∘ X_u^{-1}
                      =  w-lim_k P_{n_k} ∘ X_{r_j}^{-1}  =  µ_{r_j} ,

using frozenness under `P` and under each `P_{n_k}`. **This is the whole repair: the freeze
manufactures a good time inside the free window, and the constraint at the right-isolated time
is read off there instead of at `r_j` itself.** At every `t ∈ T^ra` the marginal is identified
by Theorem A. Hence `P ∈ 𝒮^η_K(µ)`, and `S*`-usc plus boundedness above give
`lim_n P^η(µ|T_n) = lim_k E^{P_{n_k}}[ξ] ≤ E^P[ξ] ≤ P^η(µ)`.

*Step 3.* `𝒮^η_K(µ) ⊆ 𝒮_K(µ)`, so `P^η(µ) ≤ P(µ)`. Combining,

    lim_n P(µ|T_n)  ≤  P^η(µ)  +  θ(1+3B)  ≤  P(µ) + θ(1+3B) ,

and `θ ↓ 0` finishes. Grid-independence: interlace two admissible grid sequences (their union is
again admissible) and compare. ∎

**Corollary 7.3 (all of attempts 1–4, for an arbitrary time set). PROVEN-modulo.** Let
`T ⊆ [0,1]` be arbitrary with `{0,1} ⊆ T`, `K ⊆ R^d` a pointed closed convex cone, `µ` a càdlàg
`≤_K`-peacock, and `ξ` `S*`-usc, bounded above, satisfying (FM) and satisfying [GTT]'s
Assumptions 3.9 / 3.10(1) (resp. 3.9 / 3.10 / 3.12) on every finite grid `T_n`. Then

    P(µ)  =  D1(µ)        and, in the positive-price setting,  P(µ) = D1(µ) = D2ˢ(µ) = D3ˢ(µ),

with `D1` ranging over static portfolios at finitely many maturities in `T` and `D3ˢ` over
`K`-valued ("long-only in the `K` directions") pathwise dynamic strategies.
*Proof.* Theorem D gives `P(µ) = lim_n P(µ|T_n)`. Each `P(µ|T_n)` equals the corresponding
finite-grid dual by attempt 1's Thm 6.4 (`d = 1`, `𝒮`), attempt 2's main theorem (pathwise
layer), attempt 3's §8 (`R^d`), attempt 4's §6–7 (general `K`), or [GTT, Thm 3.11/3.13]
(martingales). And `D_i(µ|T_n) ≥ D_i(µ)` since the `T`-problem's infimum ranges over a superset
of static portfolios while the inner supremum is constraint-free. So
`P(µ) = lim_n D_i(µ|T_n) ≥ D_i(µ) ≥ P(µ)` by weak duality. ∎

**Remark 7.4 (is (FM) really needed?).** Two honest observations, in opposite directions.
(a) The *only* place (FM) enters is Step 1, and it enters as an upper bound on the price of
buying a good time inside each free window. If the cost happens to be insensitive to the
freeze — e.g. Lemma 7.2(i)/(iii), where `α ≡ 0` — then Theorem D holds with **no assumption
beyond `S*`-usc + bounded above**, for arbitrary `T`. (b) Conversely, (FM) is not a formality:
experiment G4 exhibits a cost whose freeze cost is `1.0` for **every** window size `η > 0`,
i.e. `α` cannot be continuous at `0`. Whether such a cost can be combined with a peacock to
produce an actual reduction gap `lim_n P(µ|T_n) > P(µ)` is the residual open question (§11);
what §6 already shows is that the *attainment* statement is false there, so the residual
question is genuinely only about values.

## 8. What this buys downstream, and the state of the ledger

**8.1 The `T`-column of attempts 1–4, rewritten.** Compare with §2.4's table (state before this
round). Entries in **bold** are new here.

| statement | `T = [0,1]` | `T₀ = T` | `T^ra = T` | general `T` |
|---|---|---|---|---|
| limit of models is a model | ✓ | ✓ | ✓ | ✓ |
| `𝒮_K(µ)` closed | ✓ | ✓ | **✓ (Thm A)** | **✗ (Thm E) — and `T^ra=T` is exactly the frontier (Thm B)** |
| primal attainment | ✓ | ✓ | **✓ (Cor 4.4)** | **✗, provably (Thm E)** |
| reduction `lim_n P(µ|T_n) = P(µ)` | ✓ (att. 3) | **✓ (Cor 4.5)** | **✓ (Cor 4.5)** | **✓ under (FM) (Thm D)** |
| `P = D1` | ✓ | **✓** | **✓** | **✓ under (FM) (Cor 7.3)** |
| `P = D1 = D2ˢ = D3ˢ` | ✓ | **✓** | **✓** | **✓ under (FM) (Cor 7.3)** |

**8.2 What was actually resolved about the located gap.** Attempt 1's Remark 5.4 flagged
[GTT, Prop. 3.15(i)] as gapped and asked which of three things it was. All three questions now
have answers:

  - *Is the identification failure a genuine obstruction, or a proof artifact?* **Genuine** —
    Theorem C′ shows the constraint really is lost in the limit at every right-isolated time,
    and Theorem E turns that into a failure of a *conclusion* (attainment), not just of a proof.
  - *Does it break EXISTENCE, or only the proof technique, or only duality?* **Existence.**
    Theorem B: attainment holds for all peacocks and all bounded `S`-continuous costs iff
    `T^ra = T`. This answers the brief's question 2 exactly, and in the negative direction the
    brief flagged as valuable.
  - *Does it break the VALUE statement that [GTT] actually assert?* **No, under (FM)** —
    Theorem D. And since Prop. 3.15(i) exists only to feed [GTT, Thm 3.16], whose hypotheses
    already impose a freeze modulus at every grid, the published duality conclusions stand.

**8.3 The financial reading.** A quoted option calendar is a finite or discrete set of
maturities; every one of them below the terminal date is right-isolated. Theorem B says the
robust-pricing problem for such a calendar has **no optimal model** in continuous time, in
general — the extremal model is a limit that "jumps immediately after" a quoted maturity and
therefore violates that maturity's quote. Theorem C says what survives: the extremal limit still
respects the ORDER information, `µ_{t*} ≤_K law(X_{t*}) ≤_K µ_{σ(t*)}` — it is squeezed between
the quote at that maturity and the next one. Theorem D says the *price* (the value of the robust
bound, and its semi-static hedging dual) is nevertheless correct and computable by refining
grids, provided the payoff does not reward infinitesimally-timed post-maturity moves. That
proviso is exactly (FM), and the payoffs that violate it are the ones that pay for activity in
a vanishing window right after a quoted date — economically, a payoff that no static-plus-
long-only-dynamic hedge could ever pin down. So the mathematics and the finance agree about
where the frontier is.

**8.4 Relation to the SPX/VIX motivation of the thread.** Attempt 4 established that the honest
SPX/VIX structure is a mixed cone `K = R^p_+ × {0}^q` and that the whole package collapses onto
`R^d_+` there. The joint SPX/VIX calibration data is a *discrete* calendar in both curves, so
`T^ra ≠ T` always: by Theorem B one should not expect an optimal joint model to exist at the
continuous-time level, only a value and a hedging dual (Cor. 7.3). This is a concrete
structural warning for that programme, and it is new: Guyon's discrete-time constructions
sidestep it by never passing to continuous time, and [BDN]-type results buy attainment by
assuming a full continuum of marginals.

## 9. Numerics

Code `research/problem19_mot_duality/p19_generalT_lp.py`; results
`research/problem19_mot_duality/results/p19_generalT_results.json` and `…_run_log.txt`
(wall time `13.6 s`; deterministic, no seeds; exact LPs via HiGHS). All experiments were run
**before** the proofs of §§3–7 were written. Every number quoted below is read from the JSON.

*Formulation.* All costs used are Markov (per-time state costs plus per-step transition costs),
so the multi-marginal (super)martingale transport problem on a fine time grid is **exactly** a
chain LP over one-step couplings `π_k(x,y)` with time-marginals `m_k`: no path enumeration, no
relaxation, because the Markov composition of the `π_k` realizes the value. Freezing a window is
imposed by killing off-diagonal transport on the corresponding steps.

**G1 (Theorem E: attainment failure).** `T = {0} ∪ [1/2,1]`, `µ_0 = δ_0`,
`µ_t = (δ_{-1}+δ_1)/2` on `[1/2,1]`, `ξ = −∫ρ(t)(1−|ω_t|)dt` with `ρ` continuous supported in
`[0,1/2)`, `ρ(0) = 2`. Values on grids `N = 20, 40, 80, 160, 320`:

    -0.1000, -0.0500, -0.0250, -0.0125, -0.00625      (N·V ≡ -2.000000 exactly)

and in every case the optimal plan moves off `0` at the **first available step**. `V(N) = −ρ(0)/N`
to `1e−9` for every `N`: PASS. Reading: the time-`0` term is forced by `µ_0 = δ_0`, so no fixed
mesh attains `0`; the value converges to `0` while the maximizer runs off to the boundary. This
is the discrete shadow of Theorem E's continuum statement (`sup = 0`, `E^P[ξ] < 0` for every
feasible `P`), and it exhibits the mechanism — right-continuity at `t*` versus a free window —
without the LP being able to see the non-attainment itself (a fixed grid always attains).

**G2 (Theorem C′: the order sandwich is sharp).** `t* = 0`, `σ = 1/2`, `µ_{t*} = δ_0`,
`µ_σ = ν = (δ_{-1}+δ_1)/2` on a 7-point state grid. Pinning `law(X_{t*+mesh})` to each of
`δ_0`, `(δ_{-0.5}+δ_{0.5})/2`, `½δ_0 + ½ν`, `ν` is feasible; pinning it to `(δ_{-2}+δ_2)/2`
(strictly above `ν` in convex order) is infeasible. 5/5 PASS. The whole order interval, and
nothing above it, is reachable immediately after a right-isolated time.

**G3 (the reduction at a `T` all of whose points are right-isolated).**
`T = {0} ∪ {1 − 2^{-k}}_{k=1..7} ∪ {1}` on a grid of `N = 128` (exact alignment), peacock
`µ_{1−2^{-k}} = ν_{p_k}` with `p_k = k/8`, additive cost `Σ_k (1/N)(1 − |x_k|)`. With all 9
times constrained, `P(µ|T) = 0.8759765625`; along `T_n`:

    n:      1        2        3        4        5        6        7
    P:  0.937500 0.906250 0.890625 0.882812 0.878906 0.876953 0.875977
    gap: 6.15e-2  3.03e-2  1.46e-2  6.84e-3  2.93e-3  9.77e-4  0

monotone nonincreasing (PASS), gap halving each step. So the reduction holds numerically even
when **every** constrained time below `1` is right-isolated — consistent with Theorem D.
**Methodological caveat, recorded deliberately** (same lesson as attempt 3's Rmk 3.3(b), where a
finite-grid LP could not see a genuine tail obstruction): a finite-state finite-horizon LP has a
*continuous* cost, so it can never exhibit a counterexample to the reduction. Any counterexample
must use an `S*`-usc cost violating (FM), which no LP of this type can encode. G3 is therefore
consistency evidence, not evidence of impossibility, and §11 records the residual question as
OPEN rather than closed.

**G4 (the (FM) dividing line).** Right-isolated `t* = 1/2` with free gap `(1/2, 3/4)`,
`N = 80`. Cost (a) `Σ_k (1/N)|x_k|` (a bounded-integrand additive cost, in Lemma 7.2(ii)'s
class): unfrozen value `0.5`, and the freeze cost equals the window length `η` **exactly**
(`0.0125, 0.025, 0.05, 0.1, 0.2` for the five windows tested) — so `α(η) = η` works and (FM)
holds: PASS. Cost (b) "reward a move on the single step `(t*, t* + mesh]`": unfrozen value `1.0`,
frozen value `0.0` for **every** `η > 0` tested, freeze cost constant `1.000000`: PASS. So (FM)
is neither vacuous nor automatic — it is exactly the dividing line Theorem D needs, and costs on
the wrong side of it are precisely the ones that pay for infinitesimally-timed post-maturity
activity (§8.3).

**G5 (Theorem C, exact order-interval characterization, martingale vs. supermartingale).**
A deterministic sweep of all 495 laws on a 5-point state grid with denominator 8; for each, LP
feasibility of pinning `law(X_{t*+mesh}) = ν'` is compared with the analytic prediction
`µ_{t*} ≤ ν' ≤ µ_σ` in the order dual to the model cone (`≤_cx` for martingales, `≤_cd` for
supermartingales, both tested against the exact extreme rays of the corresponding cone on a
finite grid). Two instances × two cones, `4 × 495 = 1980` LP/order comparisons,
**agreement 495/495 in all four cases**:

| instance | cone | LP-feasible | agreement |
|---|---|---|---|
| A: `µ_{t*}, µ_σ` equal mean | martingale | 5/495 | 495/495 PASS |
| A | supermartingale | 5/495 | 495/495 PASS |
| B: `µ_σ` strictly lower mean | martingale | 0/495 | 495/495 PASS |
| B | supermartingale | 194/495 | 495/495 PASS |

Instance A's coincidence of the two intervals is the local collapse noted in Remark 5.2 (equal
means force `≤_cd` and `≤_cx` to agree on the interval — attempt 4's Thm 6.1 in miniature);
instance B separates them completely.

## 10. Honest audit: new vs. transcription, and soft spots

**10.1 Item-by-item audit.**

| item | status | new vs. [GTT] / attempts 1–4? |
|---|---|---|
| §1 re-extraction of the gap from [GTT]'s LaTeX source (the (G-a)/(G-b) split) | — | sharpens attempt 1's Rmk 5.4 and attempt 3's verifier-2 re-derivation: (G-a) restriction-vs-approximation and (G-b) the exceptional set are separated for the first time, and only (G-b) turns out to be binding |
| §2 diagnosis of attempt 3's fix (Sion is a red herring; the fix is the squeeze, and it repairs (G-a) only) | — | new; corrects the natural reading of the brief |
| Lem. 3.2 / Cor. 3.4 (time-averaged sandwich; `𝒯`-free (L)/(U)) | PROVEN | **new**; the round's one technical device. Lemma 3.1 as originally cited to [GTT, Rmk 3.3(ii)] over-claimed (that remark covers only `f(t,x)=x_i,\|x\|`, no `t`-weight); verifier-1 replaced it with a self-contained law-convergence proof from (J2) + Tonelli/DCT (sufficient for every use in §§3–7), and separately confirmed the stronger pathwise `S`-continuity used once more, in Theorem E, directly from Jakubowski (1997)'s own Thm 2.3/Cor. 2.9 |
| Lem. 4.2 (`R` countable), Lem. 4.3 (`R ⊆ S`; density transfer) | PROVEN | new, elementary, but 4.3(i) is what makes Theorem D possible at all |
| Thm A (identification at `T^ra`, closedness for `T^ra = T`) | PROVEN-modulo | **new**; strictly generalizes [GTT, Lem. 3.7(ii)] (`T₀ = T`), attempt 1's Thm 5.3 and attempt 3's Thm 6.2 (`T = [0,1]`) |
| Cor. 4.4 / 4.5 (existence and reduction for `T^ra = T`) | PROVEN-modulo | **new** at this generality |
| Thm C (order sandwich at right-isolated `t*`) | PROVEN-modulo | **new**; makes precise what [GTT, Ex. 3.8] only exhibits at one endpoint |
| Thm C′ (sharpness: whole order interval attained) | PROVEN | **new** |
| Thm E (attainment fails at every right-isolated point, bounded `S`-CONTINUOUS cost) | PROVEN | **new**; upgrades attempt 1's Rmk 5.4 from "proof-gap observation" to counterexample for the attainment half |
| Thm B (the dichotomy (a)⟺(b)⟺(c)⟺(c′)) | PROVEN | **new**; identifies the exactly-sharp hypothesis, replacing `T₀ = T` |
| Def. 7.1 / (FM) / Lem. 7.2 | PROVEN | (FM) is a localized grid-free variant of [GTT, Ass. 3.10(1)]; Lem. 7.2(iii) (range-preservation of `f_ε`) is a small new observation that makes lookback-type costs free |
| Thm D (value reduction, arbitrary `T`, under (FM)) | PROVEN-modulo | **new**; the repair of [GTT, Prop. 3.15(i)] |
| Cor. 7.3 (all attempts-1–4 dualities for arbitrary `T`) | PROVEN-modulo | **new**; the point of the round |
| G1–G5 | NUMERICAL | supporting; exact LPs |

**What is imported wholesale** (each flagged at point of use, none re-proved): Jakubowski's
`S`-tightness and subsequence criteria in their native `R^d` supermartingale form
([GTT, Thm A.1]); `S`-continuity of `ω ↦ ∫f(t,ω_t)dt` and of `ω ↦ ω_1`
([GTT, Rmk 3.3]); the closedness of the model class under `⇒*_D` (attempt 1's Thm 4.3, attempt
3's Prop. 6.1, attempt 4's §5) — the ungapped half of [GTT, Lem. 3.7(i)]; the endpoint moment
and downward-tail bounds (attempt 1's Lem. 4.2, attempt 3's Lem. 2.4); the identification
theorems (attempt 1's put sandwich, attempt 3's Thm 4.2, attempt 4's Thm 4.3/4.7); the
nonemptiness inputs (Nutz–Stebegg; attempt 3's Prop. 5.2 and Cor. 6.3; attempt 4's §6); the
time-change lemma (attempt 1's Prop. 6.2(i), attempt 2's Lem. 3.1); the frozen-class
limit argument (attempt 1's Prop. 6.2(ii)); Doob's backward (sub/super)martingale convergence
theorem; the finite-grid dualities of attempts 1–4 and [GTT, Thm 3.11/3.13].

**10.2 Soft spots, in decreasing order of how much they should worry a verifier.**

1. **(FM) is an assumption, and it is mine, not [GTT]'s.** [GTT]'s Prop. 3.15(i) is stated
   without any freeze modulus, so Theorem D does **not** literally prove their statement — it
   proves a version of it with an extra hypothesis. The honest claim is: their statement's proof
   is gapped (§1, independently confirmed twice in this thread's earlier verifications); the
   statement is true under (FM); (FM) holds for every payoff class they exhibit and for
   everything used in attempts 1–4; and their downstream Theorem 3.16 needs a finite-grid freeze
   modulus anyway. Whether Prop. 3.15(i) is true as literally stated is left OPEN (§11), and
   experiment G4's cost (b) shows that the class of costs violating (FM) is nonempty, so this is
   not a formality. **A verifier should check (7.2) carefully against Lemma 7.2's proof, and in
   particular check the chain-of-composed-freezes step in Lemma 7.2(ii), which is sketched
   rather than written in full.**
2. **The `≤_K`-extension of Theorem C from the countable family `D` to the whole cone `C_K`.**
   §5's proof asserts that the closed convex cone generated by `D` recovers `C_K` up to monotone
   limits, citing attempt 1's Lem. 2.3 / attempt 3's Lem. 2.3. That is correct for the vanilla
   and worst-of put families (those lemmas prove exactly the linear-growth reduction), but for
   attempt 4's general-`K` family `{h_{z,u}}` the corresponding statement is asserted, not
   re-proved here. If it should fail for some exotic pointed `K`, Theorem C would still hold
   with `≤_K` replaced by "≤ on the `D`-cone", which is all Theorem A and Theorem D actually
   use — so nothing downstream depends on it. Flagged rather than hidden.
3. **Right-continuity of `p(τ) = E^P[φ(X_τ)]`** (Lemma 3.2, Step 1) uses backward submartingale
   convergence, which needs `sup_t E^P[φ(X_t)] < ∞` and `E[φ(X_{t_k})]` bounded below — both
   supplied, but the reader should check the `L¹`-boundedness is genuinely uniform in `t` and
   not just along the sequence. It is: `E^P|X_t| ≤ C` for every `t ∈ [0,1]` from attempt 1's
   Thm 4.3, Step 0, plus (D2).
4. **`f_{F,η}` for INFINITELY many windows is never used**, deliberately: Theorem D freezes only
   the finitely many right-isolated times in `T_n`, and the limit inherits frozenness at all of
   them because `F_n ↑ R`. An earlier draft used a single map `f_{R,η}` with countably many
   windows and needed a fussy right-continuity check at accumulation points of gaps; that was
   removed. Verifiers should confirm the finite-window version really suffices — it does,
   because Step 2 derives `P ∈ 𝒮^η_K(µ)` from frozenness of the prelimits, and Step 1's cost
   bound is uniform in `n` by the choice `α(η_j) ≤ 2^{-j}θ` made **before** `n`.
5. **Theorem E is one-dimensional and is extended to `R^d` by freezing the other coordinates.**
   That is legitimate (the frozen coordinates are constant hence trivially `K`-supermartingales,
   and `≤_K` restricted to the first coordinate is `≤_cx` or `≤_cd`), but it is stated in one
   line and not belaboured.
6. **The lower-limit-density hypothesis is [GTT]'s, and Lemma 4.3 leans on it twice.** If one
   allowed grid sequences that are merely *dense* in `T` for the usual topology, Lemma 4.3(i)
   would fail (a right-isolated `t*` could be missed by every `T_n`), and with it Theorem D. The
   lower-limit topology is doing real work here, not decoration — worth stating because it is
   easy to read [GTT]'s hypothesis as a technicality.
7. **No claim is made about uniqueness, quasi-sure costs, or unbounded costs.** In particular
   Theorem E's counterexample says nothing about whether attainment could be restored by
   enlarging the model class (e.g. to randomized stopping / Skorokhod-embedding formulations);
   that is a genuinely different question and is not touched.

## 11. What remains, and the state of the grand challenge

**11.1 The one residual question of THIS round, stated precisely.**

> **OPEN (P19.5-a).** Let `T ⊆ [0,1]` be lower-limit closed with `{0,1} ⊆ T` and `R ≠ ∅`, let
> `µ ∈ 𝒫^T_{≤_K}` be a càdlàg peacock, `(T_n)` admissible, and let `ξ` be `S*`-usc and bounded
> from above but **violate (FM)**. Can `lim_n P(µ|T_n) > P(µ)`?

This is exactly the residue of [GTT, Prop. 3.15(i)]. What is now known about it, and what the
next attempt should exploit:

  - Any counterexample must have `E^{P_n}[ξ]` large for measures `P_n` that DO satisfy the
    constraint at every right-isolated time in `T_n` (Lemma 4.3(i)), so the gain must come from
    the *unconstrained* times in `T \ T_n` — but those are recovered in the limit at every
    right-accumulation point (Theorem A). So the counterexample must place infinitely many
    right-isolated points in `T` and gain from the ones outside `T_n`.
  - It cannot be found by any finite-state finite-horizon LP (§9, G3's caveat): finite LPs have
    continuous costs, and Lemma 7.2(ii) shows continuous integral costs satisfy (FM).
  - The three "obvious" `S`-usc functionals — functions of `ω_1`, integral functionals with
    bounded continuous integrand, and range functionals (`sup`, `inf`, lookbacks) — all have
    `α ≡ 0` or `α(η) = O(η)` (Lemma 7.2), so none of them can produce it. A counterexample cost
    must therefore be genuinely exotic: `S`-usc, bounded above, and losing a fixed amount under
    an arbitrarily short forward freeze at a right-isolated time.
  - A plausible route (untried): take `ξ = −1_A` with `A` an `S`-closed set of paths that are
    constant on some window `[t*, t*+η)` — such `A` IS `S`-closed (an `S`-convergent sequence
    converges finite-dimensionally off a countable set, and right-continuity upgrades this to
    constancy), and `−1_A` violates (FM) by construction (experiment G4's cost (b) is its
    discrete shadow). The obstruction found this round is that such a `ξ` did not, in the
    instances tried by hand, separate `lim_n P(µ|T_n)` from `P(µ)`: the near-optimizers of the
    relaxed problems can be mimicked inside `𝒮_K(µ)` by jumping just after `t*`, which the free
    window always permits. Making the mimicry impossible is the crux, and it is a well-posed
    half-round of work.

**11.2 Against the problem-19 statement (a) existence / (b) duality / (c) uniqueness.**

  - **(a) existence** — now **SETTLED with a sharp characterization**: Theorem B. It holds
    exactly for `T^ra = T` (in particular for `T = [0,1]`, and for `T₀ = T`, both previously
    known), and it provably FAILS otherwise, for both martingales and supermartingales, in every
    dimension, for every pointed cone, and already for bounded `S`-continuous costs. The only
    remaining existence question at this generality is the one attempt 1 already recorded: costs
    that are not `S*`-usc or not bounded above ([BDN]'s quadratic-variation family; lookback
    sellers' prices).
  - **(b) duality** — the Kantorovich layer `P = D1` and the pathwise semi-static layer
    `P = D1 = D2ˢ = D3ˢ` are now available for an **arbitrary** marginal time set (Cor. 7.3),
    in `R^d`, for every pointed closed convex cone, under (FM). The remaining layers are
    unchanged from attempt 4: quasi-sure formulations for merely measurable costs (the
    Beiglböck–Nutz–Touzi programme in continuous time — open even for martingales beyond one
    period), and unbounded costs.
  - **(c) uniqueness** — still untouched here and in the literature at any comparable
    generality. Note however that §6 supplies a new piece of evidence about it: at a discrete
    calendar there is generally **no** optimizer at all, so uniqueness is not merely unproven
    but vacuous there. Any future uniqueness round must therefore either assume `T^ra = T` or
    work with `ε`-optimizers.

**11.3 Recommended next targets, in order of expected value.**

  1. **(P19.5-a) above**, a sharp half-round: either build the exotic `S`-usc cost that
     separates the values (which would make [GTT, Prop. 3.15(i)] FALSE as literally stated — a
     precisely-located negative result about the published literature), or prove the value
     statement without (FM) by finding a way to mimic the escaping near-optimizers inside
     `𝒮_K(µ)`. Either outcome closes the thread's oldest item completely.
  2. **Uniqueness** (the thread's queued item (6)), now correctly scoped by §11.2(c) to
     `T^ra = T`.
  3. **Unbounded / quasi-sure / measurable costs** (queued item (7)).
  4. The **"K-shaving" side quest** from attempt 3/4: full second-layer duality for a pointed
     `K ⊆ R^d_+` that is not a coordinate face.

**11.4 Relation to this research program's applied thread.** None direct (this is the theory
ledger). The one transferable statement is §8.3–8.4's: for a *discretely quoted* calendar — the
only kind that exists in practice, and the shape of the SPX/VIX data that motivated attempts 3
and 4 — robust-pricing bounds and their semi-static hedging duals are well posed and
grid-computable (Cor. 7.3), but the extremal *model* generally does not exist (Theorem B), and
attempts to extract one numerically will produce a sequence that escapes rather than converging
to a feasible model. That is a concrete, checkable warning about a class of calibration
procedures, and it comes with the exact frontier (`T^ra = T`) at which it stops applying.

---

## References (primary, as read or re-read this round)

- G. Guo, X. Tan, N. Touzi, *Tightness and duality of martingale transport on the Skorokhod
  space*, SPA 127(3), 2017. (arXiv:1507.01125) **[GTT]** — re-downloaded and read from the
  arXiv LaTeX source `MT21.tex` (2459 lines) this round; §1 quotes lines 483, 490, 709,
  711–780, 783–793, 804–860, 870–930 verbatim.
- A. Jakubowski, *A non-Skorokhod topology on the Skorokhod space*, EJP 2, 1997 — via
  [GTT, Thm A.1] and [GTT, Rmk 3.3], used as a black box.
- M. Nutz, F. Stebegg, *Canonical supermartingale couplings*, Ann. Probab. 46(6), 2018.
  (arXiv:1609.02867) — one-period Strassen input, `d = 1`.
- E. Bayraktar, S. Deng, D. Norgilas, *Supermartingale Brenier's theorem with full-marginals
  constraint*, Frontiers of Mathematical Finance, 2023. (arXiv:2212.14174) **[BDN]**.
- Attempt 1 `attempt1_smot_full_marginals_first_duality.md` (+ verifications 1–2); attempt 2
  `attempt2_smot_semistatic_superhedging_duality.md` (+ 1–2); attempt 3
  `attempt3_rd_worstof_put_reduction.md` (+ 1–2); attempt 4
  `attempt4_mixed_cone_identification_trichotomy.md` (+ 1–2) — this thread's own proven
  machinery, imported at point of use and never re-derived.
- Doob backward (sub/super)martingale convergence: C. Dellacherie, P.-A. Meyer,
  *Probabilities and Potential B*, V.30; D. Revuz, M. Yor, *Continuous Martingales and
  Brownian Motion*, II.(2.3).
- C. Villani, *Optimal Transport: Old and New*, Thm 6.9 (`W1` ⟺ weak + first moments).
- Fresh sweep 2026-08-22 (nothing patching the gap; §1.6): P. Cheridito, M. Kiiski, D. Prömel,
  H.M. Soner, *Martingale optimal transport duality*, Math. Ann. 2021 (arXiv:1904.04644);
  S. Källblad, X. Tan, N. Touzi, *Optimal Skorokhod embedding given full marginals and
  Azéma–Yor peacocks*, AAP 27(2), 2017; P. Henry-Labordère, X. Tan, N. Touzi, SPA 2016;
  S. Deng, G. Guo, D. Norgilas, *Stability of supermartingale optimal transport problems*,
  arXiv:2603.27940 (2026); the 2024–2026 computational multi-marginal MOT line
  (arXiv:2406.09959, arXiv:2601.05290, arXiv:2602.02996) and the general multi-marginal OT
  duality line (arXiv:2601.17171, arXiv:2509.22494) — none of which imposes an order constraint
  linking marginals across an index set, which is where the right-isolated-point phenomenon
  lives.
