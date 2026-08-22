# Problem 19 — SMOT, layer 3: the R^d extension (worst-of puts replace vanilla puts)

**Attempt 3.** Branch `attempts/problem19-rd-worstof-put-reduction`, written 2026-08-22.
Continues attempt 1 (`attempt1_smot_full_marginals_first_duality.md`: existence, the
continuum-to-finite reduction, and the Kantorovich duality `P = D1` for supermartingale optimal
transport on `D([0,1],R)`) and attempt 2 (`attempt2_smot_semistatic_superhedging_duality.md`:
the pathwise semi-static layer `P = D1 = D2ˢ = D3ˢ`). Both were `d = 1`; both closed by naming
the `R^d` extension as the top next target, and both located the single obstruction in the same
place — attempt 1's Remark 6.6, "the put-sandwich fails via Cramér–Wold on the nonneg cone".

This round's scoped target and result, in one paragraph:

> **Result (headline). PROVEN-modulo (the same class of imported black boxes as attempts 1–2,
> plus Sion's minimax theorem and Kantorovich duality for Proposition 5.2).** The entire
> attempt-1 + attempt-2 package transfers to `Ω = D([0,1], R^d)` for **every** `d ≥ 1`, with the
> componentwise supermartingale property and the componentwise convex-decreasing order: primal
> existence, the Kantorovich duality `P(µ) = D1(µ)`, and the pathwise semi-static superhedging
> duality `P(µ) = D1(µ) = D2ˢ(µ) = D3ˢ(µ)` with a dynamic hedge constrained to
> `H ∈ R^d_+` ("long only in every asset"), all for a full continuum of marginals `T = [0,1]`
> and with no regularity on the marginal curves. The single genuinely one-dimensional step —
> attempt 1's put-sandwich identification (its Theorem 5.3) — is repaired, not circumvented. The
> repair: the correct multi-dimensional analogue of a vanilla put is **not** the basket put
> `(K − a·x)^+`, `a ≥ 0`, but the **worst-of put**
>
>     h_u(x) := max_{1≤j≤d} (u^j − x^j)^+ = ( max_j (u^j − x^j) )^+,   u ∈ R^d,
>
> a *rainbow* option. Attempt 1's diagnosis is confirmed as a theorem but shown to indict the
> wrong class: basket puts genuinely fail to identify a law in `R^d`, `d ≥ 2` (Proposition 3.1,
> an explicit pair of Schwartz probability densities with identical basket-option prices in
> every nonnegative direction), yet they fail *only in the tails* (Proposition 3.2: they DO
> identify any law with a finite exponential moment — so the failure cannot be exhibited on a
> bounded state space, confirmed numerically in R2). The worst-of puts sit inside exactly the
> same one-sided, uniformly-integrable half of the test cone that attempt 1's puts did — they
> see only the DOWNWARD side, the side that survives the escaping-mass phenomenon of attempt 1's
> Example 3.2 — while their `u`-family recovers the joint **survival function**
> `P(X ≥ u)`, hence the joint law (Theorem 4.2). Three by-products fall out: (i) a
> **supermartingale Strassen theorem in `R^d`** (Proposition 5.2 — the one-period nonemptiness
> input, previously available only for `d = 1` via Nutz–Stebegg); (ii) a **supermartingale
> Kellerer-type existence theorem in `R^d`** (Corollary 6.3: every right-continuous
> `≤_cd`-peacock on `R^d` is the marginal family of a càdlàg supermartingale) — the
> supermartingale counterpart of Hirsch–Roynette's `R^d` martingale peacock theorem, which does
> not cover it; (iii) the same argument closes, for `T = [0,1]` and in `R^d`, the proof-level gap
> attempt 1 located in [GTT, Prop. 3.15(i)] — *for martingales too*. Attempt 2's three one-sided
> repair devices all survive: the long-only pathwise Doob inequality becomes a **union of `d`
> half-space barriers at cost `d/R`, and `d/R` is exactly attained** (Lemma 7.2 + experiment
> R6 — the union bound is sharp, not lossy); the affine-tail static class needs box cutoffs
> rather than ball cutoffs and a gradient in `R^d_+` (Proposition 7.3); the killing device kills
> at the exit time from a box (Lemma 7.4). Seven numerical experiments (§9) were run before the
> proofs were written.

**Status labels** (house convention, unchanged): PROVEN (full proof written here),
PROVEN-modulo (relies on a precisely-cited external theorem used as a black box),
NUMERICAL (machine-checked on discretized instances), OPEN (precisely stated, unresolved).

Code: `research/problem19_mot_duality/p19_rd_lp.py`; results
`research/problem19_mot_duality/results/p19_rd_results.json` and
`.../p19_rd_run_log.txt`.

---

## 0. Scope

**In scope.** `Ω = D([0,1], R^d)`, arbitrary `d ≥ 1`; the componentwise supermartingale property
(`E^P[X_t | F_s] ≤ X_s` in `R^d_+`-order); the componentwise convex-decreasing order; `T` finite,
then `T = [0,1]`; for the pathwise layer, GTT's positive-price setting `Ω⁺ = {ω : ω_0 = 1 :=
(1,…,1), ω_t ∈ R^d_+}` and costs satisfying [GTT]'s own Assumptions 3.9, 3.10(1)+(2), 3.12
(which are *already stated in `R^d`* in their paper — §1).

**Explicitly out of scope** (queued, per the brief and attempts 1–2): general `T` with
right-isolated points (attempt 1's Rmk 5.4, still OPEN for martingales too); uniqueness;
quasi-sure / merely-measurable costs; [BDN]'s unbounded quadratic-variation cost family;
attempt 2's Remark 5.5 (can the affine tails be dropped?). None of these is touched below.

**What "extend to `R^d`" costs, in one table.** Reading attempts 1–2 line by line against
`R^d`, exactly four things needed genuinely new mathematics; everything else is either
verbatim, coordinatewise, or already `R^d` in the source. This is the map of the round:

| ingredient | status in `R^d` | where |
|---|---|---|
| S-tightness + subsequential fdd convergence (Jakubowski, via [GTT, Thm A.1]) | **already `R^d` in the source** (verified from the arXiv LaTeX) | §1 |
| dual space `M* = Λ`, Fenchel–Moreau, [GTT] Ass. 3.9/3.10/3.12, §5.4.2 lifting, §5.5, `δ`-layer | **already `R^d` in the source** | §1, §7.5 |
| Lemmas 4.1–4.2, Thm 4.3 (one-sided truncation/closedness), Thm 5.1, Prop 6.2, Lem 6.3, Thms 6.4/6.5 of attempt 1 | coordinatewise, verbatim | §2, §8 |
| Lemma 3.1 (time changes), Prop 2.4 (long-only class), Thm 4.1 (normalization failure), Lem 6.2 (one-sided split) of attempt 2 | coordinatewise, verbatim | §7 |
| Föllmer–Kramkov one-sided penalty | cone `[0,n]^d`, support function `n Σ_j (b^j)^+` | §7.5 |
| **one-period nonemptiness (Strassen)** | **NEW** (`d = 1` only in the literature) | §5 |
| **the continuum-to-finite reduction / marginal identification** | **NEW** (the round's core) | §3, §4, §6 |
| **long-only Doob barrier hedge** | **NEW** (`d` half-space barriers, cost `d/R`, sharp) | §7.2 |
| **affine-tail static class + killing device** | reformulated (boxes, not balls) | §7.3, §7.4 |

## 1. Sources read this round, and what is already multi-dimensional in them

**1.1 [GTT] re-read from the arXiv LaTeX source (`arxiv.org/e-print/1507.01125` → `MT21.tex`,
2459 lines).** The decisive fact for this round, and it is a gift: **[GTT] is written in `R^d`
throughout.** Verbatim from the source:
`Ω := D([0,1], R^d)` (line 465); `P_1 := P_1(R^d)` and `µ ⪯ ν` defined by `µ(λ) ≤ ν(λ)` for every
convex `λ : R^d → R` (line 473–477); `Ω⁺ := {ω ∈ Ω : ω_0 = 1 and ω_t ∈ R^d_+ ∀t}` (line 540);
`Λ` = continuous `λ : R^d → R` with `sup_x |λ(x)|/(1+|x|) < ∞` (line 521); dynamic strategies
`H : [0,1] × Ω⁺ → R^d` left-continuous of bounded variation (line 577–586); the discretized
integrand `ĥ : [0,1] × Ω⁺ → R^d` with `‖ĥ‖ ≤ n` (line 1682); `M` = finite signed measures on
`R^d` with `∫(1+|x|)|µ|(dx) < ∞` and its dual identification (line 959–975); and, crucially,
their Appendix Theorem A.1 (Jakubowski) is stated for this `R^d`-valued canonical process:
(i) *"Let `(P_n) ⊆ P` be a sequence of probability measures such that `X` is a `P_n`-**super**martingale
for all `n ≥ 1`, then `sup_n sup_{0≤t≤1} E^{P_n}[|X_t|] < +∞ ⟹ (P_n)` is `S`-tight"*, and
(ii) `S`-tightness gives a subsequence with **joint** `R^d`-valued finite-dimensional
convergence off a countable `𝒯 ⊆ [0,1)`. So attempt 1's inputs (J1)/(J2) are available in `R^d`
with no work, in their native supermartingale form — the same "free lunch" attempt 1 exploited
for `d = 1`.

Consequence: **the whole functional-analytic and path-space transcription layer of attempts 1–2
is already multi-dimensional.** What is `d`-specific is only what *touches the order structure*
of the marginals: the identification of a limit marginal (attempt 1's put sandwich), the
one-period existence input, and the barrier/tail constructions of attempt 2 §5.

**1.2 [GTT]'s own remark on the multi-dimensional marginal problem** (line 932): *"In the
present setting, the marginal constraint `µ = (µ_t)_{t∈T}` is given by a family of joint
distributions `µ_t` on `R^d`. If we replace the probability distribution `µ_t` by, either `d`
marginal distributions `(µ^1_t, …, µ^d_t)` on `R`, or a joint distribution `µ⃗_{t⃗}` on
`R^{l×d}` …, then all the arguments still hold true."* Note what this does and does not say:
GTT's `R^d` results are for **joint** marginal constraints — which is exactly the SPX/VIX-type
constraint one wants — and their existence input for `T = [0,1]` is **Kellerer in `R^d`**, which
they cite (line 504, Remark 3.3(ii)) to Hirsch–Roynette.

**1.3 Hirsch–Roynette, *On `R^d`-valued peacocks* (ESAIM P&S 17, 2013, 444–454).** Checked this
round: they prove that an `R^d`-valued process is a peacock (increasing in the **convex** order)
if and only if it has the same one-dimensional marginals as an `R^d`-valued **martingale** —
the multi-dimensional Kellerer theorem. This is the martingale nonemptiness input; there is **no
supermartingale (convex-decreasing) counterpart in the literature**, and `Ω⁺`-valued and càdlàg
versions are not what their statement delivers. §6 supplies the supermartingale version as a
corollary of the reduction theorem (Corollary 6.3), for right-continuous `≤_cd`-peacocks.

**1.4 [FK] Föllmer–Kramkov, *Optional decompositions under constraints* (PTRF 109, 1997),
re-read this round from the authors' own PDF.** Their Example 2.3 is stated for a semimartingale
`X` and integrands constrained to `H = {r : −q' ≤ r ≤ q}` — an **order interval**, i.e. in the
vector case a box, read componentwise — with upper variation process `Ã_S = ∫q dB^+ + ∫q' dB^-`.
[GTT] apply this input in `R^d` already, with the *ball* `‖ĥ‖ ≤ n` (support function `n|b|`,
hence their penalty `n Σ_k |b_k|`). Attempt 2's move was `q = n, q' = 0` in `d = 1`; in `R^d`
the corresponding constraint set is the **cube** `[0,n]^d`, whose support function is
`δ(b) = n Σ_{j=1}^d (b^j)^+`. So the analytic core is dimension-free exactly as attempt 2's §10
predicted, and it is FK's own general statement, not an extension of it.

**1.5 [BDN], [NS], and a fresh sweep for multi-dimensional supermartingale transport
(2026-08-22).** Bayraktar–Deng–Norgilas is `D([0,1],R)`; Nutz–Stebegg's Proposition 2.1
(the Strassen-type one-period characterization `S(µ,ν) ≠ ∅ ⟺ µ ≤_cd ν`) is stated verbatim for
*"finite measures on `R`"* — re-read this round from their arXiv source, line 583: *"Let `µ,ν`
be finite measures on `R` with finite first moment and `µ(R) = ν(R)`."* Searches for
multi-dimensional supermartingale transport (`R^d`, convex-decreasing order, supermartingale
couplings, shadow couplings) return only one-dimensional work: Nutz–Stebegg 2018,
Bayraktar–Deng–Norgilas 2023, the supermartingale shadow-coupling line (arXiv:2207.11732,
arXiv:2108.03450), Deng–Guo–Norgilas 2026 (stability, two marginals on `R`). **No paper treats
the multi-dimensional supermartingale problem, even partially.** The `R^d` slot is open both at
the one-period level (Proposition 5.2 fills it) and at the continuum-marginal duality level
(§8 fills it).

## 2. The R^d setting

`Ω := D([0,1], R^d)`, canonical process `X = (X^1,…,X^d)`, `F = (F_t)` its natural filtration.
Vector inequalities are **componentwise**: `x ≤ y` iff `x^j ≤ y^j` for all `j`; `1 := (1,…,1)`.

**Definition 2.1.** `𝒮 ⊆ 𝒫(Ω)` is the set of `P` under which `X` is a `P`-supermartingale for
the componentwise order: `E^P|X_t| < ∞` and `E^P[X_t | F_s] ≤ X_s` for `s ≤ t`. Equivalently,
each coordinate `X^j` is a real `P`-supermartingale for the joint filtration.

**Definition 2.2 (the `R^d` convex-decreasing order).** For `µ, ν ∈ 𝒫_1(R^d)`, `µ ≤_cd ν` iff
`µ(φ) ≤ ν(φ)` for every `φ : R^d → R` that is convex and componentwise nonincreasing (values in
`(−∞,+∞]` allowed via monotone limits). `𝒫^T_cd` (PCOCDs) and the standing `{0,1} ⊆ T` are as
in attempt 1, Definition 2.2. *Orientation check, derived not recalled:* for `X ∈ 𝒮` and `φ`
convex nonincreasing, conditional Jensen gives `E[φ(X_t)|F_s] ≥ φ(E[X_t|F_s]) ≥ φ(X_s)`, the
second step because `E[X_t|F_s] ≤ X_s` componentwise and `φ` is nonincreasing for that order —
so `law(X_s) ≤_cd law(X_t)`. Taking `φ(x) = −x^j` shows every coordinate mean decreases.

**Lemma 2.3 (`R^d` version of attempt 1's Lemma 2.3). PROVEN.** `µ ≤_cd ν` holds as soon as
`µ(φ) ≤ ν(φ)` for every convex componentwise-nonincreasing `φ` of linear growth; consequently
`≤_cd` is closed under `W1 × W1` limits.

*Proof.* A convex lsc `φ : R^d → (−∞,+∞]` is componentwise nonincreasing iff its convex
conjugate `φ*` is `+∞` off `−R^d_+`; hence `φ = sup_{y ∈ −R^d_+} (⟨y,·⟩ − φ*(y))`. Let
`φ_k := sup{ ⟨y,·⟩ − φ*(y) : y ∈ −R^d_+, |y| ≤ k }`. Each `φ_k` is convex, componentwise
nonincreasing, of linear growth, `φ_k ↑ φ` pointwise; monotone convergence transfers the
inequality. Closedness: each `φ_k` is continuous of linear growth, so integrates continuously
along `W1` (Villani, Thm 6.9); pass to the limit and then let `k → ∞`. ∎

**Lemma 2.4 (one-sided transforms and endpoint bounds; attempt 1's Lemmas 4.1–4.2 in `R^d`).
PROVEN.** Let `P ∈ 𝒮`.
(i) If `φ : R^d → R` is convex and componentwise nonincreasing with `φ(X_t) ∈ L¹`, then `φ(X)`
is a `P`-**sub**martingale; if `φ` is concave and componentwise nondecreasing, `φ(X)` is a
`P`-supermartingale — in particular `X^j ∧ R` is, for every `j` and `R ∈ R`.
(ii) If moreover `P ∈ 𝒮(µ)` with `µ ∈ 𝒫^T_cd`, `{0,1} ⊆ T`, then for every `t ∈ [0,1]` and
every `j`: `E^P[(X^j_t)^-] ≤ µ_1((x^j)^-)`; `E^P|X^j_t| ≤ µ_0(|x^j|) + 2µ_1(|x^j|)`; and
`E^P[((X^j_t)^- − R)^+] ≤ µ_1(((x^j)^- − R)^+)` for `R ≥ 0`.

*Proof.* (i) is the Jensen computation of Definition 2.2, verbatim, plus its concave mirror
(`E[φ(X_t)|F_s] ≤ φ(E[X_t|F_s]) ≤ φ(X_s)`). (ii): the three test functions `x ↦ (x^j)^-`,
`x ↦ ±x^j`, `x ↦ ((x^j)^- − R)^+` are all convex and componentwise nonincreasing (the last is
the convex nondecreasing `(·−R)^+` composed with the convex nonincreasing `(x^j)^-`), except
`x ↦ x^j` which is used only through `E X^j_t ≤ E X^j_0`; apply (i) and evaluate at `t = 1`
resp. `t = 0`. ∎

Everything in attempt 1 §§4–6 and attempt 2 §§2–4, §6 is now available verbatim, coordinatewise:
the truncation argument of attempt 1's Theorem 4.3 truncates `X^j ∧ R` one coordinate at a time
and tests against bounded continuous functions of finitely many `R^d`-valued coordinates, and
the only uniform-integrability input it needs is the **downward** tail control of Lemma 2.4(ii),
which is exactly the side that survives (attempt 1's Example 3.2 — an escaping-mass example that
embeds in `R^d` by freezing the other `d−1` coordinates — still shows the upward side is not UI).
The rest of this note deals only with what does *not* transfer.

## 3. The Cramér–Wold diagnosis, made precise

Attempt 1's Remark 6.6 reads: *"in `R^d` the natural sandwich functionals (basket puts
`(K − c·x)^+`, `c ≥ 0`) pin only the laws of nonnegative linear functionals, and Cramér–Wold
along the nonnegative cone does not determine a joint law in general."* This section turns that
sentence into two theorems, and the second one shows the first is sharper than it looks.

**What the sandwich actually needs.** In attempt 1's Theorem 5.3, the near-optimal plans
`P^{m_k} ∈ 𝒮(µ|G_{m_k})` carry the constraint only at *grid* times. At an unconstrained time
`τ`, with `a ≤ τ ≤ b` grid times, `≤_cd`-monotonicity of `t ↦ E[φ(X_t)]` (Lemma 2.4(i)) gives,
for each test function `φ` in the cd-cone,

    µ_a(φ)  ≤  E^{P^{m_k}}[φ(X_τ)]  ≤  µ_b(φ),                                       (3.1)

and letting `a ↑ τ`, `b ↓ τ` at a continuity point squeezes `E^P[φ(X_τ)] = µ_τ(φ)`. So the
sandwich delivers **equality on a test class, not a one-sided order** — and the identification
question is: *which countable subclasses `D` of the convex-componentwise-nonincreasing cone
have the property that `λ(φ) = ν(φ) ∀φ ∈ D` forces `λ = ν`, subject to `φ(X_τ)` being uniformly
integrable along the sequence?* The UI side-condition is not optional: it is what makes the
middle term of (3.1) converge, and by attempt 1's Example 3.2 the upward tail is **not** UI over
`𝒮(µ)`, so `D` must consist of functions bounded below (Lemma 4.1(iv) below).

**Proposition 3.1 (basket puts genuinely do not identify, `d ≥ 2`). PROVEN.** There exist
`λ ≠ ν ∈ 𝒫(R^d)` with `C^∞` Schwartz densities (hence all moments finite) such that for every
`a ∈ R^d_+`, the laws of `a·X` under `λ` and under `ν` coincide. In particular
`λ((K − a·x)^+) = ν((K − a·x)^+)` for every `a ∈ R^d_+` and `K ∈ R`, and likewise for every
other basket payoff.

*Proof.* Let `O := {ξ ∈ R^d : ξ^1 > 0 > ξ^2}`, a nonempty open cone (here `d ≥ 2` is used and is
all that is used). Pick `ρ ∈ C_c^∞(R^d)`, `ρ ≢ 0`, with `supp ρ ⊂ O`, and set
`θ̂(ξ) := ρ(ξ) + ρ(−ξ)`: a real, even, `C_c^∞` function with `supp θ̂ ⊂ O ∪ (−O)`. Let `θ` be
its inverse Fourier transform; `θ̂` real and even makes `θ` real, and `θ̂ ∈ C_c^∞` makes `θ`
Schwartz, in particular integrable with all moments. Also `∫θ = θ̂(0) = 0` (as `0 ∉ supp θ̂`)
and `θ ≢ 0`, so `m := ∫θ^+ = ∫θ^- ∈ (0,∞)`. Put `λ := θ^+/m`, `ν := θ^-/m`: distinct
probability measures with `λ − ν = θ/m`. Fix `a ∈ R^d_+`. If `a = 0` both pushforwards are
`δ_0`. If `a ≠ 0`, the pushforward of `θ` under `x ↦ a·x` has characteristic function
`t ↦ θ̂(t a)`; for every `t ∈ R`, `t a ∈ R^d_+ ∪ (−R^d_+)`, and neither closed orthant meets
`O ∪ (−O)` (a point of `O` has `ξ^1 > 0` and `ξ^2 < 0`, so it is in neither orthant; same for
`−O`). Hence `θ̂(ta) = 0` for all `t`, the pushforward of `θ` is the zero measure, and `a·X` has
the same law under `λ` and `ν`. ∎

**Proposition 3.2 (…but the failure lives entirely in the tails). PROVEN.** Let
`λ, ν ∈ 𝒫(R^d)` both admit a finite exponential moment `∫ e^{ε|x|} d· < ∞` for some `ε > 0`
(in particular, if both are compactly supported). If `λ((K − a·x)^+) = ν((K − a·x)^+)` for every
`a ∈ R^d_+` and every `K ∈ R`, then `λ = ν`.

*Proof.* For fixed `a ∈ R^d_+ \ {0}` the function `K ↦ λ((K − a·x)^+)` is convex with right
derivative `P_λ(a·X < K)`; equality of the put functions therefore forces equality of the laws
of `a·X`, i.e. `θ̂(ta) = 0` for all `t ∈ R`, where `θ := λ − ν`. Thus `θ̂ ≡ 0` on
`R^d_+ ∪ (−R^d_+)`. Under the exponential-moment hypothesis, `θ̂` extends holomorphically to the
tube `{z ∈ C^d : |Im z| < ε}`, hence is real-analytic on `R^d`; a real-analytic function on the
connected set `R^d` vanishing on the set `R^d_+`, which has nonempty interior, vanishes
identically. So `θ̂ ≡ 0` and `λ = ν`. ∎

**Remark 3.3 (what this pair of statements does to attempt 1's diagnosis).** (a) The obstruction
is real — Proposition 3.1 is an actual counterexample, not a failure of proof, so attempt 1 was
right to refuse to claim `R^d`. (b) But it is a **tail** obstruction: by Proposition 3.2 it
cannot be produced on a bounded state space, and consistently, experiment R2 finds that on a
finite `d = 2` grid basket puts already have full rank, i.e. they *do* identify there. Any
purely discrete search for the obstruction is therefore doomed — a useful methodological note
for this programme, which habitually reaches for LP experiments first. (c) Both candidate
classes are equally safe on the UI side: `(K − a·x)^+ ≤ |K| + Σ_j a^j (x^j)^-` and
`h_u(x) ≤ |u|_∞ + Σ_j (x^j)^-` are both dominated by constants plus the *downward* tails
controlled in Lemma 2.4(ii). So the distinction between the two classes is purely one of
**identification power**, and the fix is to enlarge the class, not to change the estimate.
(d) The precise defect of the basket family is structural and worth recording: a basket put
`(K − a·x)^+` with `a ≥ 0` has distributional Hessian supported on a hyperplane with direction
matrix `a aᵀ`, `a ≥ 0`; the closed convex cone such functions generate consists of the convex
componentwise-nonincreasing functions whose second-order structure is carried by **nonnegative
rank-one directions only**, and this is a *strictly smaller* cone than the full
convex-nonincreasing cone. The function `x ↦ (1 − min(x^1,x^2))^+` is convex, componentwise
nonincreasing, bounded below, and has a kink along `{x^1 = x^2}` with gradient jump in the
direction `e_1 − e_2 ∉ R^2_+`: it is not in the basket cone. That function is (a special case of)
the repair.

## 4. The repair: worst-of puts

**Definition.** For `u ∈ R^d` the **worst-of put** is

    h_u(x) := max_{1≤j≤d} (u^j − x^j)^+ = ( max_{1≤j≤d} (u^j − x^j) )^+ ,   x ∈ R^d.

For `d = 1`, `h_u(x) = (u − x)^+` is exactly the vanilla put of attempt 1. For `u = K·1`,
`h_u(x) = (K − min_j x^j)^+` — a **put on the worst-of**, i.e. a rainbow option.

**Lemma 4.1 (the worst-of put lies in the good half of the cd-cone). PROVEN.**
(i) `h_u` is convex (a positive part of a max of affine functions) and componentwise
nonincreasing; hence `h_u(X)` is a `P`-submartingale for every `P ∈ 𝒮` with `h_u(X_t) ∈ L¹`
(Lemma 2.4(i)), and `t ↦ µ_t(h_u)` is nondecreasing for every PCOCD `µ`.
(ii) `h_u ≥ 0` and `h_u` is `1`-Lipschitz for `|·|_∞`; in particular it has linear growth.
(iii) `0 ≤ h_u(x) ≤ |u|_∞ + max_j (x^j)^- ≤ |u|_∞ + Σ_j (x^j)^-` — the bound involves the
**downward** coordinates only, so `{h_u(X_τ)}` is uniformly integrable along any family in
`𝒮(µ)` with `µ_1` fixed, by Lemma 2.4(ii).
(iv) For `t ≥ 0`, `(h_u − t)^+ = h_{u − t·1}`: the family `{h_u}_u` is closed under the
"subtract a constant and take the positive part" operation.
(v) `h_u(x) = 0` ⟺ `x ≥ u` componentwise.

*Proof.* (i) `max_j(u^j − x^j)` is a max of affine functions, each nonincreasing in `x`; a max
of convex nonincreasing functions is convex nonincreasing, and so is its positive part
(`max(·,0)` is convex nondecreasing). (ii)–(iii): `h_u(x) ≤ (max_j |u^j| + max_j(−x^j))^+ ≤
|u|_∞ + max_j (x^j)^-`. (iv) Write `M := max_j(u^j − x^j)`. If `M ≤ 0` then `(h_u − t)^+ =
(0 − t)^+ = 0` and `h_{u−t1}(x) = (M − t)^+ = 0`; if `M > 0` then `(h_u − t)^+ = (M − t)^+ =
h_{u−t1}(x)`. (v) immediate. ∎

**Theorem 4.2 (worst-of puts identify a law on `R^d`). PROVEN.** Let `λ, ν ∈ 𝒫_1(R^d)`. If
`λ(h_u) = ν(h_u)` for every `u ∈ Q^d`, then `λ = ν`.

*Proof.* Fix `u ∈ Q^d` and set `Z := h_u(X) ≥ 0`, which is `λ`- and `ν`-integrable by
Lemma 4.1(ii)–(iii). For rational `t ≥ 0`, Lemma 4.1(iv) gives `(Z − t)^+ = h_{u − t·1}(X)` with
`u − t·1 ∈ Q^d`, so the hypothesis yields `E_λ[(Z−t)^+] = E_ν[(Z−t)^+]` for all rational
`t ≥ 0`, hence for all real `t ≥ 0` (both sides are `1`-Lipschitz in `t`). The map
`t ↦ E[(Z−t)^+]` is convex with right derivative `−P(Z > t)`; two convex functions that agree
on `[0,∞)` have the same right derivative there, so `P_λ(Z > t) = P_ν(Z > t)` for every
`t ≥ 0`. Taking `t ↓ 0` (right-continuity of survival functions) gives `P_λ(Z > 0) =
P_ν(Z > 0)`, i.e. by Lemma 4.1(v)

    λ({x : x ≥ u})  =  ν({x : x ≥ u})   for every u ∈ Q^d.                            (4.1)

Now fix `v ∈ R^d` and choose `u_n ∈ Q^d` with `u_n ↓ v` and `u_n^j > v^j` for every `j` and `n`.
Then `{x ≥ u_n} ↑ {x > v}` (if `x > v` strictly then `x ≥ u_n` for large `n`; if `x^j = v^j` for
some `j` then `x^j < u_n^j` for every `n`), so (4.1) upgrades to `λ(∏_j(v^j,∞)) =
ν(∏_j(v^j,∞))` for every `v ∈ R^d`. The sets `∏_j(v^j,∞)`, `v ∈ R^d`, form a `π`-system
generating `B(R^d)` with `R^d = ∪_n ∏_j(−n,∞)`; two probability measures agreeing on such a
`π`-system are equal. ∎

**Remark 4.3 (the statement in words, and why it is the right one).** Equality of the prices of
all **rainbow** (worst-of) puts pins the joint law, because those prices *are* the joint
survival function `P(X ≥ u)` in disguise; equality of the prices of all **basket** puts does not
(Proposition 3.1), because those prices are only a one-parameter family of one-dimensional
projections along a half-space of directions. This is a clean multi-asset-options statement and
it matches the practitioners' folklore that basket/index quotes underdetermine the joint
dependence structure ("implied correlation is not identified") while worst-of/best-of quotes
carry the copula. What makes it *usable here* rather than merely true is Lemma 4.1(iii): the
worst-of put, like the vanilla put it generalizes, is bounded below and grows only along the
downward coordinates — the only side of the supermartingale problem that stays uniformly
integrable (attempt 1's Example 3.2). Both properties are needed and the worst-of family is,
as far as this round could determine, the smallest natural family that has both.

**Remark 4.4 (`d = 1` degeneracy check).** For `d = 1` the family `{h_u}` is exactly attempt 1's
`{φ_K}`, Theorem 4.2's proof degenerates to "`E(K−X)^+` determines the c.d.f.", and (4.1) is
the survival function. So §4 strictly contains attempt 1's Theorem 5.3 identification step, and
this round's `R^d` theorems specialize back to attempt 1's and attempt 2's without loss.

## 5. Nonemptiness in R^d: a supermartingale Strassen theorem

Attempt 1 obtained `𝒮(µ) ≠ ∅` from Nutz–Stebegg's one-period Prop. 2.1 (finite `T`) and
Ewald–Yor (`T = [0,1]`), **both stated on `R`** (§1.5). Neither has a published `R^d` version.
This section supplies the one-period input; §6 then gets the continuum case for free.

**Definition 5.1.** For `µ, ν ∈ 𝒫_1(R^d)`, `S(µ,ν)` is the set of couplings `π ∈ Π(µ,ν)` with
`E^π[Y | X] ≤ X` `π`-a.s. (componentwise), `(X,Y)` the canonical process on `R^d × R^d`.

**Proposition 5.2 (supermartingale Strassen in `R^d`). PROVEN-modulo (Sion's minimax theorem;
Kantorovich duality for continuous costs of linear growth).** For `µ, ν ∈ 𝒫_1(R^d)`,
`S(µ,ν) ≠ ∅` if and only if `µ ≤_cd ν`.

*Proof.* "⟹": for `π ∈ S(µ,ν)` and `φ` convex componentwise nonincreasing of linear growth,
conditional Jensen gives `ν(φ) = E[φ(Y)] = E[E[φ(Y)|X]] ≥ E[φ(E[Y|X])] ≥ E[φ(X)] = µ(φ)`;
Lemma 2.3 removes the linear-growth restriction.

"⟸": Let `H := {h ∈ C_b(R^d; R^d_+) : ‖h‖_∞ ≤ 1}` and, for `π ∈ Π(µ,ν)`,
`Ψ(π,h) := E^π[h(X)·(Y − X)]` (finite: `h` bounded, `X, Y` integrable).

*Step 1 (`Ψ ≤ 0` characterizes `S`).* If `Ψ(π,h) ≤ 0` for all `h ∈ H` then, taking
`h = g·e_j` with `g ∈ C_b(R^d;[0,1])`, `E^π[g(X)(Y^j − X^j)] ≤ 0`; since `Y^j − X^j ∈ L¹(π)` and
continuous `[0,1]`-valued functions approximate indicators of Borel sets in `L¹(µ)` (Lusin),
dominated convergence gives `E^π[1_A(Y^j − X^j)] ≤ 0` for all Borel `A`, i.e. `E[Y^j|X] ≤ X^j`.
The converse is immediate.

*Step 2 (compactness and continuity).* `Π(µ,ν)` is convex and weakly compact, and the family
`{|X| + |Y|}` is uniformly integrable over it (the marginals are fixed and have finite first
moments), so weak convergence inside `Π(µ,ν)` implies convergence of `∫f dπ` for every
continuous `f` with `|f(x,y)| ≤ C(1 + |x| + |y|)`. Since `(x,y) ↦ h(x)·(y−x)` is such an `f`,
`Ψ(·,h)` is weakly continuous on `Π(µ,ν)`, and it is affine; `Ψ(π,·)` is linear on the convex
set `H`. Sion's minimax theorem applies:

    min_{π ∈ Π(µ,ν)} sup_{h ∈ H} Ψ(π,h)  =  sup_{h ∈ H} min_{π ∈ Π(µ,ν)} Ψ(π,h).      (5.1)

(The left-hand minimum is attained: `π ↦ sup_h Ψ(π,h)` is a supremum of continuous functions,
hence lsc, on a compact set.)

*Step 3 (the right-hand side is `≤ 0`).* Fix `h ∈ H`. The cost `c(x,y) := h(x)·y` is continuous
and `≥ −|y|` with `|y| ∈ L¹(ν)`, so Kantorovich duality (Villani, *Optimal Transport*, Thm 5.10)
gives `min_{π∈Π(µ,ν)} E^π[c] = sup\{ µ(ϕ) + ν(ψ) : ϕ ∈ L¹(µ), ψ ∈ L¹(ν), ϕ(x) + ψ(y) ≤ h(x)·y \}`.
Let `(ϕ,ψ)` be admissible. Then `ϕ(x) ≤ inf_y (h(x)·y − ψ(y)) = −ψ^◦(h(x))` where
`ψ^◦(p) := sup_y (ψ(y) − p·y) ∈ (−∞,+∞]`. Define

    g(x) := inf_{ p ∈ R^d_+, |p| ≤ 1 } [ ψ^◦(p) + p·x ] .

As an infimum of affine functions with **nonnegative** slopes, `g` is concave, usc and
componentwise nondecreasing; and `g ≥ ψ` pointwise (take `y = x` in the definition of `ψ^◦`).
If `ψ^◦ ≡ +∞` on that compact set then `g ≡ +∞` and the inequality below is trivial; otherwise
`g` is proper. Now `−g` is convex componentwise nonincreasing, so `µ ≤_cd ν` gives
`ν(g) ≤ µ(g)`, and `ψ ≤ g` gives `ν(ψ) ≤ ν(g)`. Since `h(x) ∈ R^d_+` with `|h(x)| ≤ 1`,
`ψ^◦(h(x)) + h(x)·x ≥ g(x)`, i.e. `ϕ(x) ≤ −g(x) + h(x)·x`. Hence

    µ(ϕ) + ν(ψ)  ≤  µ(h(x)·x) − µ(g) + ν(ψ)  ≤  µ(h(x)·x) − µ(g) + ν(g)  ≤  µ(h(x)·x).

Taking the supremum over admissible pairs, `min_π E^π[h(X)·Y] ≤ E^µ[h(X)·X]`, i.e.
`min_π Ψ(π,h) ≤ 0`.

*Step 4.* By (5.1) there is `π* ∈ Π(µ,ν)` with `sup_{h∈H} Ψ(π*,h) ≤ 0`; by Step 1,
`π* ∈ S(µ,ν)`. ∎

**Corollary 5.3 (finite-grid nonemptiness). PROVEN-modulo (Proposition 5.2).** For finite
`T = {0 = t_0 < … < t_m = 1}` and `µ ∈ 𝒫^T_cd`, `𝒮(µ|T) ≠ ∅`: compose the one-period kernels of
Proposition 5.2 between consecutive marginals into a Markov chain, and extend it to a
piecewise-constant càdlàg path (constant on `[t_{i-1}, t_i)`). Under the standing positive-price
condition `µ_0 = δ_1`, `supp µ_{t_i} ⊆ R^d_+`, the coupling is automatically carried by
`R^d_+ × R^d_+` — indeed by Lemma 8.1(i) below, `𝒮(µ) = 𝒮⁺(µ)` — so the chain stays in `Ω⁺`.

**Remark 5.4 (why the minimax route rather than a shadow construction).** Nutz–Stebegg's
`d = 1` proof is constructive (the *shadow* of a measure, built from the total-order structure
of `R` and its potential functions); nothing in it survives the loss of a total order. The
argument above never orders `R^d`: it uses only (a) that the polar of `R^d_+` is `−R^d_+`, so
that the concave envelope produced by the dual is automatically **nondecreasing**, and (b) that
`≤_cd` is precisely the order dual to that cone. It therefore also re-proves Strassen's
martingale theorem in `R^d` if one replaces `H` by `{h ∈ C_b(R^d;R^d) : ‖h‖ ≤ 1}` (the polar is
then `{0}`, the envelope is affine, and the order becomes `≤_cx`). Machine check: experiment R7
tests the equivalence of Proposition 5.2 on `100` random pairs on a `d = 2` grid — LP
feasibility of a supermartingale coupling versus an exact LP over the cone of convex
componentwise-nonincreasing functions — with `100/100` agreement (`56` feasible, `44` not).

## 6. The R^d continuum-to-finite reduction, existence, and a supermartingale Kellerer theorem

**Proposition 6.1 (tightness and stability in `R^d`; attempt 1's Thm 4.3 + Thm 5.1).
PROVEN-modulo ([GTT, Thm A.1] = Jakubowski, in its native `R^d` supermartingale form).** Let
`(µ^n) ⊆ 𝒫^T_cd`, `µ^n → µ` in `W1^T`, `P^n ∈ 𝒮(µ^n)`. Then `(P^n)` is `S`-tight and every
`⇒*_D`-limit point lies in `𝒮`; if `T_0 = T` the limit points lie in `𝒮(µ)`.

*Proof.* Lemma 2.4(ii) bounds `sup_n sup_t E^{P^n}|X_t|` through `µ^n_0, µ^n_1` only, which
converge in `W1`; [GTT, Thm A.1(i)] — stated for `R^d`-valued supermartingales — gives
`S`-tightness, and A.1(ii) gives a subsequence with joint `R^d`-valued finite-dimensional
convergence off a countable `𝒯 ⊆ [0,1)`. Attempt 1's Theorem 4.3 now applies **coordinate by
coordinate**: for fixed `j`, truncate `X^j ∧ R` (a supermartingale by Lemma 2.4(i)), test
against `f(X_{u_1},…,X_{u_r})` with `f` bounded continuous on `(R^d)^r` and `f ≥ 0`, pass to the
limit by the same one-sided (generalized Fatou) argument — whose only integrability input is the
uniform integrability of `(X^j_t)^-`, supplied by Lemma 2.4(ii) — then untruncate by monotone
convergence and run Steps 4a–4d verbatim (backward supermartingale convergence and Lévy's
downward theorem are applied to each real coordinate `X^j`). This yields `E^P[X^j_t|F_s] ≤ X^j_s`
for all `j`, i.e. `P ∈ 𝒮`. The marginal identification under `T_0 = T` is attempt 1's Step 5,
which is dimension-free (right-continuity of paths plus weak right-continuity of `t ↦ µ_t`). ∎

**Theorem 6.2 (continuum-to-finite reduction in `R^d` — the round's core). PROVEN-modulo
(Proposition 6.1's inputs; Corollary 5.3 for nonemptiness of the grid problems).** Let
`T = [0,1]`, `µ ∈ 𝒫^{[0,1]}_cd` (marginals on `R^d`), and let `ξ` be `S*`-upper semicontinuous
and bounded from above. Let `(G_m)` be any increasing sequence of finite grids with
`{0,1} ⊆ G_m` and mesh `|G_m| → 0`. Then

    P(µ|G_m)  ↓  P(µ)      (m → ∞),                                                    (6.1)

with the same limit for every such grid sequence.

*Proof.* `𝒮(µ|G_{m+1}) ⊆ 𝒮(µ|G_m)` and `𝒮(µ) ⊆ 𝒮(µ|G_m)` give monotonicity and
`lim_m P(µ|G_m) ≥ P(µ)`. Conversely pick `P^m ∈ 𝒮(µ|G_m)` (nonempty by Corollary 5.3) with
`E^{P^m}[ξ] ≥ P(µ|G_m) − 1/m`. All grid families share the endpoints `µ_0, µ_1`, so
Proposition 6.1's tightness applies: along a subsequence `P^{m_k} ⇒*_D P ∈ 𝒮`, with joint
finite-dimensional convergence off a countable `𝒯 ⊆ [0,1)`.

*Identification `P ∈ 𝒮(µ)` by a **worst-of** sandwich.* Let `D := {h_u : u ∈ Q^d}`, a countable
subfamily of the convex componentwise-nonincreasing cone (Lemma 4.1(i)). Three facts:
(1) for each `u`, `t ↦ µ_t(h_u)` is nondecreasing on `[0,1]` (Definition 2.2), hence has at most
countably many discontinuities;
(2) under each `P^{m_k}`, `s ↦ E^{P^{m_k}}[h_u(X_s)]` is nondecreasing (Lemma 4.1(i), with
integrability from Lemma 2.4(ii));
(3) for fixed `u` and `τ`, `{h_u(X_τ)}_k` is uniformly integrable: by Lemma 4.1(iii),
`0 ≤ h_u(X_τ) ≤ |u|_∞ + Σ_j (X^j_τ)^-`, and `E^{P^{m_k}}[((X^j_τ)^- − R)^+] ≤
µ_1(((x^j)^- − R)^+) → 0` uniformly in `k` (Lemma 2.4(ii); the endpoint `µ_1` is FIXED here).
**This is the downward side — the one that stays uniformly integrable for supermartingales;
the escaping-mass phenomenon of attempt 1's Example 3.2 lives entirely on the upward side, which
worst-of puts, like vanilla puts, never see.**

Let `D_c ⊆ [0,1]` be the co-countable set of `τ` at which `t ↦ µ_t(h_u)` is continuous for every
`u ∈ Q^d`, and take `τ ∈ (D_c ∩ ([0,1] \ 𝒯)) ∪ {1}` — again co-countable. Fix `u ∈ Q^d`. For
`M ∈ N`, `ε > 0`, set `a := max(G_M ∩ [0,τ])` and pick `b ∈ (∪_m G_m) ∩ (τ, τ+ε]` if `τ < 1`,
`b := 1 =: a` if `τ = 1`. For all `k` with `a, b ∈ G_{m_k}`, fact (2) and the marginal
constraints give

    µ_a(h_u)  ≤  E^{P^{m_k}}[h_u(X_τ)]  ≤  µ_b(h_u).                                   (6.2)

Let `k → ∞`: at the good time `τ` the `R^d`-valued `X_τ` converges in law, `h_u` is continuous,
and fact (3) upgrades weak convergence to convergence of expectations, so the middle term tends
to `E^P[h_u(X_τ)]`. Then `M ↑ ∞`, `ε ↓ 0`: `a ↑ τ` gives `µ_a(h_u) → µ_{τ−}(h_u)` (monotone
limit; if `τ` is itself a grid point the limit is `µ_τ(h_u)`). For `b ↓ τ`, `h_u` is unbounded,
but its tails are cd-dominated uniformly in `b`: for `M > 0`,
`µ_b(h_u) − µ_b(h_u ∧ M) = µ_b((h_u − M)^+) = µ_b(h_{u − M·1}) ≤ µ_1(h_{u − M·1})` by
Lemma 4.1(i),(iv) and `µ_b ≤_cd µ_1`, and `µ_1(h_{u−M·1}) ≤ Σ_j µ_1((u^j − M − x^j)^+) → 0` as
`M → ∞` by integrability of `µ_1`; combined with `µ_b(h_u ∧ M) → µ_τ(h_u ∧ M)` (bounded
continuous, weak right-continuity of the PCOCD) this gives `µ_b(h_u) → µ_τ(h_u)`. Since
`τ ∈ D_c`, `µ_{τ−}(h_u) = µ_τ(h_u)` and the sandwich closes:

    E^P[h_u(X_τ)] = µ_τ(h_u)     for every u ∈ Q^d.                                    (6.3)

By **Theorem 4.2**, `P ∘ X_τ^{-1} = µ_τ` for every `τ` in a co-countable subset of `[0,1]`.
Finally, for arbitrary `t ∈ [0,1]` pick identified `τ_i ↓ t`; right-continuity of `X` under `P`
gives `X_{τ_i} → X_t` a.s., so `P∘X_t^{-1} = w\text{-}lim_i µ_{τ_i} = µ_t` by right-continuity of
the PCOCD. Hence `P ∈ 𝒮(µ)`.

*Conclusion.* `ξ` `S*`-usc and bounded above give, along `⇒*_D`,
`lim_m P(µ|G_m) = lim_k E^{P^{m_k}}[ξ] ≤ E^P[ξ] ≤ P(µ)`; grid-independence follows by
interlacing two grid sequences. ∎

**Corollary 6.3 (a supermartingale Kellerer theorem in `R^d`). PROVEN-modulo (as Theorem 6.2).**
Let `µ = (µ_t)_{t∈[0,1]}` be any family in `𝒫_1(R^d)` that is nondecreasing for `≤_cd` and
right-continuous for weak convergence. Then there exists a càdlàg `R^d`-valued supermartingale
whose one-dimensional marginals are exactly `µ`: `𝒮(µ) ≠ ∅`.

*Proof.* Take `ξ ≡ 0` (`S*`-continuous, bounded) in Theorem 6.2. Each grid problem is nonempty
(Corollary 5.3), so the proof of Theorem 6.2 produces `P ∈ 𝒮(µ)` outright. ∎

**Corollary 6.4 (existence of an optimal `R^d` SMOT plan). PROVEN-modulo (as above).** Let
`T ⊆ [0,1]` with `T_0 = T` (in particular `T = [0,1]`), `µ ∈ 𝒫^T_cd` on `R^d`, and `ξ` `S*`-usc
and bounded above. Then `P(µ) = E^{P*}[ξ]` for some `P* ∈ 𝒮(µ)`.

*Proof.* `𝒮(µ) ≠ ∅` by Corollary 6.3 (extend `µ` from `T` to `[0,1]` right-constantly, as in
attempt 1, Definition 2.4; the extension is again a PCOCD). Take a maximizing sequence and apply
Proposition 6.1 plus the `S*`-usc Fatou bound, exactly as attempt 1's Corollary 5.2. ∎

**Remark 6.5 (three things this buys beyond the SMOT programme).**
(i) *The martingale case.* Running the proof of Theorem 6.2 with `D` replaced by
`{(a·x − K)^+ : a ∈ Q^d, K ∈ Q}` and `≤_cd` by `≤_cx` gives the same conclusion for **martingale**
transport in `R^d` with `T = [0,1]`. In that case both tails are uniformly integrable
(`E[(a·X_τ − K)^+] ≤ µ_1((a·x−K)^+)` for every `a ∈ R^d`, the estimate (3.3) of [GTT]), so the
full sphere of directions is available and Cramér–Wold identifies the limit marginal directly —
no worst-of puts needed. This **closes, for `T = [0,1]` and in `R^d`, the proof-level gap
attempt 1 located in [GTT, Prop. 3.15(i)]** (whose identification step invokes "the same
arguments as Lemma 3.7", available only for `T_0 = T` and only when the constrained times can be
chosen outside the subsequence's countable exceptional set `𝒯` — see attempt 1's Remark 5.4 and
both of its verifications). The general-`T` case remains OPEN, unchanged.
(ii) *Kellerer.* Corollary 6.3 is the supermartingale counterpart of Hirsch–Roynette's `R^d`
peacock theorem; it is strictly weaker than theirs in one respect (it assumes weak
right-continuity of `t ↦ µ_t`, which they do not) and strictly stronger in another (it produces
a **càdlàg** process, on the canonical Skorokhod space, which is what a transport problem needs).
For `d = 1` it re-proves the nonemptiness half of the Ewald–Yor characterization cited by [BDN].
(iii) *No new existence assumption is ever needed downstream.* Every theorem in §8 has
nonemptiness built in rather than assumed.

## 7. Attempt 2's devices in R^d

## 8. Main results

## 9. Numerics

## 10. Honest scope audit

## 11. What remains

## References
