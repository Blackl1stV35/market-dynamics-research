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
> half-space barriers at cost `d/R`, and `d/R` is exactly attained** (Lemma 7.3 + experiment
> R6 — the union bound is sharp, not lossy); the affine-tail static class needs box cutoffs
> rather than ball cutoffs and a gradient in `R^d_+` (Proposition 7.6); the killing device kills
> at the exit time from a box (Lemma 7.7). Seven numerical experiments (§9) were run before the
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
they do not prove but cite (their remark `rem:Kellerer`, lines 495–507: *"When `T = [0,1]`,
`M(µ)` is nonempty by Kellerer's theorem, see e.g. Hirsch & Roynette [HR, HR2] and Kellerer"*).
The supermartingale analogue of that citation does not exist, which is why §5–§6 below must
supply it rather than quote it.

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
`𝒮(µ)`, so `D` must consist of functions bounded below (Lemma 4.1(iii) below).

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

*Proof.* For fixed `a ∈ R^d_+ \ {0}` the function `K ↦ λ((K − a·x)^+) = ∫_{−∞}^K P_λ(a·X ≤ s)ds`
is convex with right derivative `P_λ(a·X ≤ K)`; equality of the put functions therefore forces
equality of the distribution functions of `a·X`, i.e. equality of the laws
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
`t ≥ 0`. In particular at `t = 0`, `P_λ(Z > 0) = P_ν(Z > 0)`, i.e. by Lemma 4.1(v)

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
(Proposition 3.1), because those prices amount to nothing more than the family of one-dimensional
projections `a·X` indexed by directions `a` in the nonnegative orthant. This is a clean multi-asset-options statement and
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
set `H`. *(Verification note, round-1 adversarial review: this is where a topology on `H` must
be fixed for Sion's usc-in-`h` hypothesis to make sense, and the write-up as first drafted did
not name one — flagged independently below and by this note's own §10 soft-spot 2. Take on `H`
the topology of pointwise convergence on `R^d`. For fixed `π`, if `h_n → h` pointwise with
`‖h_n‖_∞ ≤ 1`, then `h_n(X(ω))·(Y(ω)−X(ω)) → h(X(ω))·(Y(ω)−X(ω))` `π`-a.s. and is dominated by
`|Y−X| ∈ L¹(π)`, so `Ψ(π,h_n) → Ψ(π,h)` by dominated convergence: `Ψ(π,·)` is continuous —
hence both usc and quasi-concave — in this topology, for every `π` simultaneously. `H` is
convex under pointwise operations, and no compactness of `H` is needed since only `Π(µ,ν)` is
required compact in Sion's theorem.)* Sion's minimax theorem applies:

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
`g` is proper, and `µ(g) ∈ R`: it is `< +∞` because `g ≤ −ϕ + h(x)·x ∈ L¹(µ)` by the display
below, and `> −∞` because `µ(g) = −∞` would force `ν(g) = −∞` (by the `≤_cd` inequality applied
to `−g`) hence `ν(ψ) = −∞`, contradicting `ψ ∈ L¹(ν)`. Now `−g` is convex componentwise
nonincreasing, so `µ ≤_cd ν` gives
`ν(g) ≤ µ(g)`, and `ψ ≤ g` gives `ν(ψ) ≤ ν(g)`. Since `h(x) ∈ R^d_+` with `|h(x)| ≤ 1`,
`ψ^◦(h(x)) + h(x)·x ≥ g(x)`, i.e. `ϕ(x) ≤ −g(x) + h(x)·x`. Hence

    µ(ϕ) + ν(ψ)  ≤  µ(h(x)·x) − µ(g) + ν(ψ)  ≤  µ(h(x)·x) − µ(g) + ν(g)  ≤  µ(h(x)·x).

Taking the supremum over admissible pairs, `min_π E^π[h(X)·Y] ≤ E^µ[h(X)·X]`, i.e.
`min_π Ψ(π,h) ≤ 0`.

*Step 4.* By (5.1) there is `π* ∈ Π(µ,ν)` with `sup_{h∈H} Ψ(π*,h) ≤ 0`; by Step 1,
`π* ∈ S(µ,ν)`. ∎

**Corollary 5.3 (finite-grid nonemptiness). PROVEN-modulo (Proposition 5.2).** For finite
`T = {0 = t_0 < … < t_m = 1}` and `µ ∈ 𝒫^T_cd`, `𝒮(µ|T) ≠ ∅`: compose the one-period kernels of
Proposition 5.2 between consecutive marginals into a Markov chain `(X_{t_i})_i`, and extend it
to a piecewise-constant càdlàg path (equal to `X_{t_i}` on `[t_i, t_{i+1})`, so that the
continuous-time supermartingale inequality between any `s ≤ t` reduces to the discrete one
between the last grid times at or before `s` and `t`). Under the standing positive-price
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
both of its verifications). Two scope points. First, the proof of Theorem 6.2 never uses
`|G_m| → 0` as such: it uses only that `∪_m G_m` accumulates at every `τ ∈ (0,1)` **from both
sides**, which is exactly what [GTT]'s own hypothesis (`∪_n T_n` dense in `T` for the lower-limit
topology, with `T = [0,1]`) delivers — apply lower-limit density on `[τ−ε, τ)` and on
`[τ+ε/2, τ+ε)`. So the statement closed here is [GTT, Prop. 3.15(i)] verbatim in the case
`T = [0,1]`. Second, the general-`T` case remains OPEN, unchanged: at a right-isolated `t* ∈ T`
there is nothing to squeeze against on the right, and no amount of test-function engineering
helps.
(ii) *Kellerer.* Corollary 6.3 is the supermartingale counterpart of Hirsch–Roynette's `R^d`
peacock theorem; it is strictly weaker than theirs in one respect (it assumes weak
right-continuity of `t ↦ µ_t`, which they do not) and strictly stronger in another (it produces
a **càdlàg** process, on the canonical Skorokhod space, which is what a transport problem needs).
For `d = 1` it re-proves the nonemptiness half of the Ewald–Yor characterization cited by [BDN].
(iii) *No new existence assumption is ever needed downstream.* Every theorem in §8 has
nonemptiness built in rather than assumed.

## 7. Attempt 2's devices in R^d

Throughout §§7–8 we are in [GTT]'s positive-price setting, which is `R^d` in their paper:
`Ω⁺ := {ω ∈ Ω : ω_0 = 1 = (1,…,1), ω_t ∈ R^d_+ ∀t}`, `𝒮⁺ := {P ∈ 𝒮 : P(Ω⁺) = 1}`, standing
marginal condition `µ_0 = δ_1`, `supp µ_t ⊆ R^d_+`. `‖ω‖ := sup_{t} max_j ω^j_t`.

### 7.1 The dual classes and the long-only admissibility class

`𝒜ˢ` = the `F`-adapted `H : [0,1] × Ω⁺ → R^d` with `t ↦ H_t(ω)` left-continuous of bounded
variation and `(H·X)` (the pathwise integration-by-parts integral, [GTT (2.7)], already vector
valued there) a `P`-supermartingale for every `P ∈ 𝒮⁺`; `D2ˢ, D3ˢ` are defined from `𝒜ˢ` and
from `𝒮𝓂ˢ_0` exactly as in attempt 2, Definition 2.2.

**Proposition 7.1 (`𝒜ˢ` is exactly "long only in every asset"; attempt 2's Prop. 2.4 in `R^d`).
PROVEN.** (i) If `H` is adapted, left-continuous of bounded variation, bounded, `H ≥ 0`
componentwise, and `(H·X)` is bounded below, then `H ∈ 𝒜ˢ`. (ii) Conversely, if `H ∈ 𝒜ˢ` then
`H_s(ω) ∈ R^d_+` for every `s ∈ (0,1]` and every componentwise nonincreasing `ω ∈ Ω⁺`.

*Proof.* (i) Under `P ∈ 𝒮⁺`, Doob–Meyer coordinatewise gives `X^j = M^j − A^j` with `A^j`
predictable nondecreasing, `A^j_0 = 0`; `H` is predictable and locally bounded, so
`(H·X) = Σ_j (H^j·M^j) − Σ_j (H^j·A^j)`, a local martingale minus a nondecreasing process
(`H^j ≥ 0`, `dA^j ≥ 0`); bounded below, hence a supermartingale (Fatou).
(ii) Fix `j` and `s`, and let `ω ∈ Ω⁺` be constant `= 1` on `[0,s)` and drop only in coordinate
`j` at time `s`: `ω_s = 1 − c e_j`, `c ∈ (0,1]`, then constant. `ω` is componentwise
nonincreasing and nonnegative, so `δ_ω ∈ 𝒮⁺`, under which the supermartingale property of
`(H·X)` says that `t ↦ (H·ω)_t` is nonincreasing; its jump at `s` is
`H_s(ω)·(ω_s − ω_{s−}) = −c H^j_s(ω) ≤ 0`, so `H^j_s(ω) ≥ 0`. Iterating over the jump times and
coordinates of a general componentwise nonincreasing path gives the claim. ∎

**Remark 7.2 (attempt 2's located obstruction survives verbatim).** Attempt 2's Theorem 4.1 —
[GTT, Prop. 4.4]'s normalization `λ ↦ λ − L(1 + 1·x)` is free for martingales and costs
`L Σ_i (d − 1·m_i)` for supermartingales, `m_i := µ_{t_i}(x) ∈ R^d_+` — transfers with `1·x` now
the sum of the `d` coordinates and `sup_{P∈𝒮⁺} E^P[1·X_{t_i}] = d` attained at `ω ≡ 1`. It is
free for every `λ, ξ, L` **iff** every coordinate mean is constant `= 1`, i.e. iff `µ` is a
convex-order (martingale) peacock. Nothing dimension-specific enters; §7.3 supplies the same
replacement as attempt 2 did.

### 7.2 The long-only pathwise Doob inequality in `R^d`: `d` barriers, and `d/R` is sharp

The `d = 1` device (attempt 2, Lemma 5.1) buys `1/R` units of the asset at time `0` and
liquidates at the first touch of the level `R`. The naive `R^d` guess is a *sphere* barrier
`|X_t| ≥ R`; the right construction is simpler and stays inside the cone: **`d` independent
half-space barriers, one per asset**, whose union bound turns out to be exactly tight.

For `R > 1` let `τ^j_R := inf\{t : X^j_t ≥ R\}` (`:= +∞` if never), a stopping time for the
right-continuous filtration, and

    H^R := (1/R) Σ_{j=1}^d e_j · 1_{(0, τ^j_R ∧ 1]} .

**Lemma 7.3 (long-only barrier hedge in `R^d`). PROVEN.** `H^R ∈ 𝒜ˢ`, `H^R ≥ 0`, and for every
`ω ∈ Ω⁺`

    d/R + (H^R·ω)_1  ≥  1_{\{‖ω‖ ≥ R\}} .                                              (7.1)

Consequently `D3ˢ(µ, 1_{‖X‖≥R}) ≤ d/R` for every `µ`, and this is **sharp**:
`sup_{P ∈ 𝒮⁺} P(‖X‖ ≥ R) = min(d/R, 1)`.

*Proof.* Each component `H^{R,j} = (1/R)1_{(0,τ^j_R∧1]}` is nonnegative, of bounded variation,
left-continuous and adapted (`\{t ≤ τ^j_R\} ∈ F_{t−}`), and
`(H^R·ω)_t = (1/R) Σ_j (ω^j_{t∧τ^j_R} − 1) ≥ −d/R` because `ω ≥ 0`; so `H^R ∈ 𝒜ˢ` by
Proposition 7.1(i). For (7.1): if `‖ω‖ < R` then every `τ^j_R > 1` and
`(H^R·ω)_1 = (1/R)Σ_j(ω^j_1 − 1) ≥ −d/R`, so the left side is `≥ 0`. If `‖ω‖ ≥ R` then
`τ^{j_0}_R ≤ 1` for some `j_0`, and `ω^{j_0}_{τ^{j_0}_R} ≥ R` (càdlàg paths hit the closed set
`[R,∞)` at the hitting time), so the `j_0` term contributes `≥ (R−1)/R` and each of the other
`d−1` terms `≥ −1/R`; the total is `≥ (R−d)/R` and adding `d/R` gives `≥ 1`.
*Sharpness.* `≤`: each `X^j` is a nonnegative càdlàg supermartingale with `X^j_0 = 1`, so
Doob's maximal inequality gives `P(sup_t X^j_t ≥ R) ≤ 1/R`; a union bound over `j` and the
trivial bound `1` give `≤ min(d/R,1)`. `≥`: for `R ≥ d`, let `A_1,…,A_d` be disjoint events of
probability `1/R` each and let `X` jump at `0+` to `R e_j` on `A_j` and to `0` on the remaining
event, then stay. Each coordinate has `E[X^j_t] = R·(1/R) = 1 = X^j_0` (a martingale, hence a
supermartingale), paths are nonnegative and start at `1`, so `P ∈ 𝒮⁺`, and
`P(‖X‖ ≥ R) = Σ_j P(A_j) = d/R`. For `R < d` use probabilities `p_j ≤ 1/R` summing to `1`. ∎

**Remark 7.3′ (verification note, round-1 adversarial review: a knife-edge in "for every
`ω ∈ Ω⁺`", inherited unchanged from attempt 2's `d = 1` Lemma 5.1).** Under the standard
Skorokhod-space convention (e.g. Billingsley, *Convergence of Probability Measures*, Ch. 3) a
path `ω ∈ D([0,1],R^d)` need only be right-continuous with left limits on `[0,1)`; the terminal
value `ω_1` carries no continuity constraint relative to `ω_{1-}`, so `ω_1` may differ from it
arbitrarily. Consequently a path can have `sup_t ω^j_t = R` *without ever attaining it*: e.g.
`d=1`, `ω_t := 1 + (R-1)t` for `t < 1`, `ω_1 := 0`. Then `‖ω‖ = R` (the supremum, unattained)
so `1_{‖ω‖≥R}(ω) = 1`, yet `τ_R(ω) = +\infty` (no actual time has `ω_t ≥ R`), so
`H^R \cdot ω)_1 = (0-1)/R = -1/R` and the left side of (7.1) is `1/R - 1/R = 0 < 1`: the
inequality fails at this single knife-edge path. This does not touch any downstream use —
Corollary 7.4 and Theorem 8.3(a) only ever send `R \to \infty` — and is repaired at zero cost by
running the same construction at level `R - \varepsilon` for the hitting time
(`\tau^j_{R-\varepsilon}`) while keeping the indicator at `R`: for every `ω` with `‖ω‖ \ge R`,
some coordinate actually exceeds `R - \varepsilon` at an attained time (the sup exceeds
`R-\varepsilon` strictly, which — unlike equality — forces attainment), so
`d/(R-\varepsilon) + (H^{R-\varepsilon}\cdot ω)_1 \ge 1_{\{‖ω‖\ge R\}}(ω)` holds for *every*
`ω \in Ω^+` with no exceptional path, giving `D3^s(µ,1_{‖X‖\ge R}) \le d/(R-\varepsilon)` for
every `\varepsilon>0`, hence `\le d/R` in the limit — the stated bound and its sharpness survive
unchanged. The same patch repairs attempt 2's original `d=1` Lemma 5.1.

**Corollary 7.4 (reduction to boundedly supported costs in `R^d`). PROVEN.** For measurable
`0 ≤ ζ ≤ 1` and `ζ_R := ζ · χ_R(‖·‖)`, `Dˢ(ζ_R) ≤ Dˢ(ζ) ≤ Dˢ(ζ_R) + d/R`, so
`Dˢ(ζ) = lim_{R→∞} Dˢ(ζ_R)`. (`ζ_R ≤ ζ ≤ ζ_R + 1_{‖ω‖≥R}` pointwise; `Dˢ` is monotone and
subadditive; Lemma 7.3.) The constant degrades from `1/R` to `d/R` and nothing downstream cares:
only `→ 0` is used.

**Remark 7.5 (why the sphere barrier is the wrong idea, and why sharpness matters).** A single
barrier at `\{|X_t| ≥ R\}` (`|·|` Euclidean) would need a hedge that is long in the *radial*
direction, i.e. `H` proportional to `X_{τ}/|X_{τ}|` — still in `R^d_+` on `Ω⁺`, but the pathwise
inequality then loses a factor `√d` and, worse, the stopped position is not of bounded variation
in a way that survives [GTT]'s pathwise integral without extra work. The `d`-barrier version
needs none of that. Its union bound looks lossy; Lemma 7.3's sharpness statement says it is not
— the extremal model spends its `d` independent "Doob budgets" on *disjoint* events, one per
asset. Experiment R6 reproduces `min(d/R,1)` as the exact LP value of both the primal and the
long-only pathwise hedge for `d = 2`, `R ∈ \{3,4\}`, alongside the single-coordinate value `1/R`.

### 7.3 The affine-tail static class: boxes, not balls

**Definition.** `Λ^T_aff` is the set of `λ ∈ Λ^T` such that each `λ_{t_i}` is Lipschitz on
`R^d_+` and coincides with an affine function `a_i + b_i·x` with **gradient `b_i ∈ R^d_+`**
outside a box `[0,R_0]^d`.

**Proposition 7.6 (attempt 2's Prop. 5.3 in `R^d`). PROVEN.** `D1(µ) = inf_{λ ∈ Λ^T_aff} J(λ)`.

*Proof.* "≤" is trivial. For "≥" fix `λ ∈ Λ^T` and `ε > 0`.
*Step 1 (Lipschitz).* `λ^k_{t_i}(x) := sup_{y ∈ R^d_+}\{λ_{t_i}(y) − k|x−y|\}` is finite for
`k` above the linear-growth constant, `k`-Lipschitz, `≥ λ_{t_i}`, of the same linear growth, and
decreases pointwise to `λ_{t_i}`; dominated convergence gives `µ(λ^k) → µ(λ)` and `λ^k ≥ λ`
gives `I(λ^k) ≤ I(λ)`. Choose `k` with `J(λ^k) ≤ J(λ) + ε/2` and rename.
*Step 2 (affine tail, box cutoff).* On `R^d_+` one has `|x| ≤ 1·x`, so a linear-growth constant
`C'` gives `λ_{t_i}(x) ≤ C'(1 + 1·x)` there. Let `χ_R(x) := χ(max_j x^j)` with `χ ∈ C(R_+;[0,1])`
equal to `1` on `[0,R]` and `0` on `[R+1,∞)`, and put

    λ^{(R)}_{t_i}(x) := C'(1 + 1·x) + ( λ_{t_i}(x) − C'(1 + 1·x) )·χ_R(x),   x ∈ R^d_+.

Since the bracket is `≤ 0` and `χ_R ≤ 1`, `λ^{(R)} ≥ λ` pointwise, so `I(λ^{(R)}) ≤ I(λ)`;
`λ^{(R)}` is Lipschitz and equals `C'(1 + 1·x)` outside the box `[0,R+1]^d`, with gradient
`C'·1 ∈ R^d_+`; hence `λ^{(R)} ∈ Λ^T_aff`. Finally
`µ(λ^{(R)}) − µ(λ) ≤ Σ_i ∫_{\{max_j x^j > R\}} 2C'(1 + 1·x) dµ_{t_i} → 0` as `R → ∞` by
integrability of the `µ_{t_i}`. ∎

**Why the box.** The cutoff shape is not cosmetic. Proposition 7.9(a) below needs
`g(x ∧ R·1) ≤ g(x)` for the truncated payoffs, where `∧` is componentwise. If the affine region
were the complement of a **ball**, a point `x` outside the ball could have `x ∧ R·1` inside it,
where no structure is available. With a **box**: either every coordinate of `x` is `≤ R`, in
which case `x ∧ R·1 = x`; or some coordinate exceeds `R ≥ R_0`, in which case both `x` and
`x ∧ R·1` lie outside `[0,R_0]^d`, `g` is affine at both with gradient `b ∈ R^d_+`, and
`x ∧ R·1 ≤ x` gives `g(x ∧ R·1) ≤ g(x)`. This is the one place in the whole `R^d` transfer where
a geometric choice made for convenience in `d = 1` (an interval is both a box and a ball) has to
be resolved in favour of the order structure rather than the metric one.

### 7.4 The killing device: kill at the exit time from a box

**Lemma 7.7 (attempt 2's Lemma 5.6 in `R^d`). PROVEN.** Let `P ∈ 𝒮⁺`, `R > 1`,
`τ := inf\{t : max_j X^j_t ≥ R\}` (the first exit from `[0,R)^d`), and `Y_t := X_t 1_{\{t<τ\}}`.
Then (i) `Y` is a càdlàg `P`-supermartingale with `Y_0 = 1`, `0 ≤ Y ≤ X`, `‖Y‖ ≤ R`;
(ii) `P(τ ≤ 1) ≤ d/R`; (iii) `P∘Y^{-1} ∈ 𝒮⁺`, carried by `\{‖ω‖ ≤ R\}`.

*Proof.* `Y = X^τ − K` with `K_t := X_τ 1_{\{t ≥ τ\}}`. `X^τ ∈ 𝒮⁺` (optional stopping,
coordinatewise); `K` is adapted, componentwise nonnegative and nondecreasing in `t`, `K_0 = 0`
(as `τ > 0` because `X_0 = 1 < R·1` and `X` is right-continuous), and integrable since
`E[X^j_τ 1_{τ≤1}] ≤ E[X^j_0] = 1` by optional sampling for the nonnegative supermartingale `X^j`.
A supermartingale minus an adapted integrable componentwise-nondecreasing process null at `0` is
a supermartingale. `max_j Y^j_t < R` for `t < τ` by definition of `τ`, and `Y ≡ 0` afterwards.
(ii) is the union bound of Lemma 7.3's sharpness proof. ∎

Killing preserves `𝒮⁺` and destroys the martingale property — the same one-sided asymmetry
attempt 2 exploited, unchanged in `R^d`.

### 7.5 The analytic core in `R^d`: the cube `[0,n]^d` and everything GTT already did vectorially

**Theorem 7.8 (one-sided Föllmer–Kramkov penalization in `R^d`). PROVEN-modulo
([FK, Ex. 2.3 + Prop. 4.1], in the componentwise/order-interval form they state).** On [GTT]'s
discretized countable path space `Ω̂^{(n)} ⊆ Ω⁺` with dominating measure `P̂`, replace their ball
`\{‖ĥ‖ ≤ n\}` by the **cube** `Ĥ^{(n),s} := \{ĥ` `F̂`-predictable`: 0 ≤ ĥ ≤ n·1\} = [0,n]^d`.
Then for bounded `ζ ≥ 0`

    D̂^{(n),s}(ζ) = sup_{Q ∈ P̂} E^Q\big[ ζ(X) − n Σ_{k} Σ_{j=1}^d ( b^j_k(Q) )^+ \big],   (7.2)

where `b_k(Q) := E^Q[X_{τ̂_k}|F_{τ̂_k−}] − X_{τ̂_{k−1}} ∈ R^d`.

*Proof.* The upper variation process of `S = \{r·X : r ∈ H\}` under `Q` is
`Ã_S = ∫ δ_H(dB/d|B|) d|B|` where `δ_H` is the support function of the constraint set and
`X = M + B` is the canonical decomposition ([FK, Lemma 2.1 + Ex. 2.3], whose Example 2.3 is
stated precisely for the order interval `\{r : −q' ≤ r ≤ q\}`). For the cube `[0,n]^d`,
`δ_{[0,n]^d}(y) = n Σ_j (y^j)^+`, giving `Ã_S(1) = n Σ_k Σ_j (b^j_k)^+`. [FK, Prop. 4.1]
identifies the constrained hedging value with `sup_Q E^Q[ζ − Ã_S(1)]`, its hypotheses holding
because `ζ ≥ 0` is bounded; as in [GTT], `P_S` may be replaced by all of `P̂` since `P̂` charges
every atom. (Comparison: [GTT] use the **ball**, `δ(y) = n|y|`, hence a two-sided penalty
`n Σ_k |b_k|` that drives near-optimal `Q` to martingale measures; the **cube** penalizes only
the upward drift of each coordinate and drives them to `R^d_+`-supermartingale measures.) ∎

**Lemma 7.9 (one-sided Doob–Meyer split; attempt 2's Lemma 6.2, coordinatewise). PROVEN.** For
`Q ∈ P̂` with `κ := E^Q[Σ_k Σ_j (b^j_k)^+] < ∞`, write `X = M^Q − A^Q` and split each coordinate
`A^{Q,j} = A^{+,j} − A^{-,j}` with `dA^{+,j}_k := (b^j_k)^-`, `dA^{-,j}_k := (b^j_k)^+`. Then
`Y := M^Q − A^+ = X − A^-` satisfies: `Y` is a `Q`-supermartingale with `Y_0 = X_0 = 1`;
`0 ≤ X − Y = A^-` is componentwise nondecreasing with `E^Q[Σ_j A^{-,j}_1] = κ`; `E^Q[(Y^j_t)^-]
≤ κ` and `sup_t E^Q|Y_t| ≤ d + 2κ`; and `Q[‖X − Y‖ ≥ √κ] ≤ √κ`. *Proof:* attempt 2's Lemma 6.2
applied to each coordinate, summing the `κ`-budgets. ∎

**Proposition 7.10 (the rest of [GTT §5] is already `R^d`). PROVEN-modulo ([GTT §§5.4.2, 5.5];
[DS, Lem. 3.5–3.6]).** The primal half (attempt 2's Prop. 6.3), the pathwise lifting `π̂`
(attempt 2's Prop. 6.5) and the `δ`-extension layer (attempt 2's Prop. 6.6) transfer verbatim:
[GTT]'s §5.4.2 builds `H_t(ω) := Σ_k ĥ_{τ̂_{k+1}(ω)}(π̂ω) 1_{(τ_k,τ_{k+1}]}(t)` from an
`R^d`-valued `ĥ` and its estimates `ρ_T(ω,π̂ω) ≤ C2^{-n}(1+‖ω‖)`,
`|(H·ω)_1 − (ĥ(π̂ω)·π̂ω)_1| ≤ Cn2^{-n}`, `‖π̂ω‖ ≤ ‖ω‖` are stated for `R^d`; `ĥ ≥ 0` still gives
`H ≥ 0` componentwise, hence `H ∈ 𝒜ˢ` by Proposition 7.1(i); [GTT §5.5] (their Lemmas 5.10–5.12)
is pure path-space/S-topology; the time changes of attempt 2's Lemma 3.1 are deterministic
reparametrizations and preserve the componentwise supermartingale property by the same tower
argument. The only two `R^d`-specific checks inside attempt 2's Prop. 6.3 are that
`E^{P_n}[(X^j_t)^-] ≤ κ_n → 0` for each `j` (Lemma 7.9) — which is what upgrades the limit to
`Ω⁺` — and that the limit's frozen initial window forces `X_0 = 1 ∈ R^d`; both are coordinatewise
restatements. ∎

## 8. Main results

**Lemma 8.1 (positivity, the `𝒮⁺`-reduction of `D1`, and the weak-duality chain in `R^d`).
PROVEN.** Under the standing conditions of §7: (i) `𝒮(µ) = 𝒮⁺(µ)`; (ii) `D1(µ)` may be computed
with the inner supremum over `𝒮⁺` only; (iii) `P(µ) ≤ D1(µ) ≤ D2ˢ(µ) ≤ D3ˢ(µ)`.

*Proof.* (i) `X_1 ≥ 0` a.s. (its law is `µ_1`, carried by `R^d_+`), so
`X_t ≥ E^P[X_1|F_t] ≥ 0` componentwise for every `t`; right-continuity makes the null set
`t`-independent, and `X_0 = 1` since `µ_0 = δ_1`. (ii) and (iii) are attempt 2's Lemma 2.3(ii),
(iii) verbatim: the minimax inequality plus the first duality for (ii); for `D1 ≤ D2ˢ`,
`E^P[S_1] ≤ S_0 = 0`; for `D2ˢ ≤ D3ˢ`, `(H·X) ∈ 𝒮𝓂ˢ_0` by definition of `𝒜ˢ`. ∎

**Theorem 8.2 (first duality in `R^d`, finitely many marginals and the continuum).
PROVEN-modulo ([GTT, Thm A.2] dual-space identification, stated for `M(R^d)`; Fenchel–Moreau;
the inputs of Proposition 6.1).**
(i) Let `T` be finite with `\{0,1\} ⊆ T`, `µ ∈ 𝒫^T_cd` on `R^d`, and `ξ` bounded from above and
satisfying [GTT]'s Assumptions 3.9 and 3.10(1). Then `P(µ) = D1(µ)`.
(ii) Let `T = [0,1]`, `µ ∈ 𝒫^{[0,1]}_cd` on `R^d`, and let `ξ` be bounded above, `S*`-usc, and
satisfy those assumptions for every grid of one mesh-vanishing refining sequence. Then
`P(µ) = D1(µ)`, and an optimal `P* ∈ 𝒮(µ)` exists.

*Proof.* (i) is attempt 1's Theorem 6.4 with `R^d` substituted throughout: Proposition 6.2 there
(`W1^T`-upper semicontinuity of `µ ↦ P(µ)`) uses only the forward-freeze time change, which
preserves the componentwise supermartingale property (attempt 2's Lemma 3.1, dimension-free),
Proposition 6.1 above, and Lemma 2.4(ii)'s constants; Lemma 6.3 there (concavity of `P̃` and
closedness of `𝒫^T_cd`) uses the linear reformulation of the supermartingale property, which is
coordinatewise, and Lemma 2.3 above; the Fenchel–Moreau step is applied in `(M^T(R^d), Λ`-weak`)`
whose dual is `Λ^T` by [GTT, Thm A.2], stated on `R^d`. (ii) `D1(µ|G_m) ≥ D1(µ)` for every grid,
so Theorem 6.2 plus (i) give
`P(µ) = lim_m P(µ|G_m) = lim_m D1(µ|G_m) ≥ D1(µ) ≥ P(µ)`. Attainment is Corollary 6.4. ∎

**Theorem 8.3 (unconstrained pathwise duality in `R^d`, bounded and affine-tail costs).
PROVEN-modulo ([FK, Ex. 2.3 + Prop. 4.1]; [GTT §§5.4.2, 5.5]/[DS]; Proposition 6.1).** Write
`Pˢ(ζ) := sup_{P∈𝒮⁺}E^P[ζ]` and `Dˢ(ζ) := inf\{z : ∃H ∈ 𝒜ˢ, z + (H·ω)_1 ≥ ζ(ω) ∀ω ∈ Ω⁺\}`.
(a) If `ζ` is bounded and satisfies [GTT]'s Assumptions 3.9, 3.10(1)+(2), 3.12, then
`Pˢ(ζ) = Dˢ(ζ)`.
(b) If `ζ(ω) = ζ_0(ω) − Σ_{i=0}^m g_i(ω_{t_i})` with `ζ_0` bounded and as in (a), and each `g_i`
Lipschitz on `R^d_+` and affine with gradient in `R^d_+` outside a box, then `Pˢ(ζ) = Dˢ(ζ)`.

*Proof.* (a) is attempt 2's Theorem 7.1 with three substitutions: Corollary 7.4 (cost `d/R`
instead of `1/R`) reduces to boundedly supported `ζ`; Theorem 7.8 and Lemma 7.9 replace the
one-dimensional cone by the cube `[0,n]^d`; Proposition 7.10 supplies the (unchanged) lifting
and `δ`-extension layers. (b) is attempt 2's Proposition 7.2 with `ζ^{(R)}(ω) := ζ_0(ω) −
Σ_i g_i(ω_{t_i} ∧ R·1)`: step (a) there needs `g_i(x ∧ R·1) ≤ g_i(x)`, which is exactly what the
**box** exit region delivers (the argument in §7.3, "Why the box"), and its Assumptions 3.10(1),
(2) are inherited because `f_ε(t_i) = b_ε(t_i) = t_i` leaves `Σ_i g_i(ω_{t_i} ∧ R·1)` invariant;
step (b) there is the killing bound, now `Pˢ(ζ^{(R)}) ≤ Pˢ(ζ) + (2c_1 + c_2)·d/R` by Lemma 7.7,
with `c_2 := Σ_i sup_{x ∈ R^d_+}(g_i(0) − g_i(x))^+ < ∞`; let `R → ∞`. ∎

**Theorem 8.4 (semi-static superhedging duality in `R^d`, finitely many marginals).
PROVEN-modulo (as Theorem 8.3, plus Theorem 8.2(i)).** Let `T = \{0=t_0<…<t_m=1\}` be finite,
`µ ∈ 𝒫^T_cd` on `R^d` with `µ_0 = δ_1` and `supp µ_{t_i} ⊆ R^d_+`, and let `ξ` be bounded and
satisfy [GTT]'s Assumptions 3.9, 3.10(1)+(2), 3.12. Then

    P(µ) = D1(µ) = D2ˢ(µ) = D3ˢ(µ).                                                    (8.1)

*Proof.* `P = D1` is Theorem 8.2(i); by Lemma 8.1(iii) it remains to prove `D3ˢ ≤ D1`. Fix
`ε > 0`; by Proposition 7.6 choose `λ ∈ Λ^T_aff` with `µ(λ) + I(λ) ≤ D1(µ) + ε` and set
`ζ := ξ − λ(X)`, which is of the form required by Theorem 8.3(b). Hence
`Dˢ(ζ) = Pˢ(ζ) = I(λ)`; pick `H ∈ 𝒜ˢ` and `z ≤ I(λ) + ε` with `z + (H·ω)_1 ≥ ξ(ω) − λ(ω)` for
**every** `ω ∈ Ω⁺`, and absorb the cash into `λ_{t_0}` (`µ_0 = δ_1`). Then `D3ˢ(µ) ≤ µ(λ) + z ≤
D1(µ) + 2ε`. ∎

**Theorem 8.5 (`R^d` SMOT with a full continuum of marginals — the round's headline).
PROVEN-modulo (as above, plus Theorem 6.2 and Corollary 6.4).** Let `T = [0,1]`,
`µ ∈ 𝒫^{[0,1]}_cd` on `R^d` with `µ_0 = δ_1` and `supp µ_t ⊆ R^d_+` for all `t`, and let `ξ` be
bounded, `S*`-upper semicontinuous, and satisfy [GTT]'s Assumptions 3.9, 3.10(1)+(2), 3.12 for
every grid of one mesh-vanishing refining sequence `(G_m)` with `\{0,1\} ⊆ G_m`. Then

    P(µ) = D1(µ) = D2ˢ(µ) = D3ˢ(µ),

and an optimal transport plan `P* ∈ 𝒮⁺(µ)` exists.

*Proof.* Theorem 6.2 gives `P(µ|G_m) ↓ P(µ)`; Theorem 8.4 gives `P(µ|G_m) = D3ˢ(µ|G_m)`; every
`(λ,H)` feasible for the `G_m`-problem is feasible for the `[0,1]`-problem, so
`D3ˢ(µ) ≤ D3ˢ(µ|G_m)`. Hence
`P(µ) = lim_m D3ˢ(µ|G_m) ≥ D3ˢ(µ) ≥ D2ˢ(µ) ≥ D1(µ) ≥ P(µ)` by Lemma 8.1(iii). Attainment is
Corollary 6.4 together with Lemma 8.1(i). ∎

**Financial reading (and the SPX/VIX motivation).** Given a continuum of quoted **joint**
vanilla surfaces on `d` underlyings that are only supermartingales — a dividend/carry-bearing
index together with a volatility future, say — the model-independent price of a bounded
path-dependent claim on the pair equals the cheapest pathwise semi-static superhedge: finitely
many *joint* vanillas at finitely many maturities plus a **long-only position in each
underlying**, dominating the claim on every trajectory. Two structural points specific to the
multi-asset case: (a) the no-short-selling constraint is per-asset and is *forced* by the model
class, not imposed (Proposition 7.1(ii)); (b) the marginal information that actually drives the
continuum-to-finite reduction is carried by **rainbow (worst-of) quotes**, not by basket/index
quotes — Proposition 3.1 says index quotes alone leave the joint law undetermined however many
strikes and weights are quoted, while Theorem 4.2 says worst-of quotes pin it exactly. This is
the honest statement of what a "joint SPX/VIX calibration" needs in order to be a well-posed
transport problem in the sense of problem 19; it is not what a basket-only quote set provides.

## 9. Numerics (run BEFORE the proofs were written)

Code `research/problem19_mot_duality/p19_rd_lp.py`; every number below is read from
`results/p19_rd_results.json` (wall time `83.8 s`; deterministic — the only randomness is R7's
explicit seed `20260822`).

**R1/R2 (the identification question on a finite grid).** On the `7 × 7` grid
`\{−3,…,3\}^2` (`49` points), the price map `λ ↦ (λ(φ))_φ` has **full column rank `49`** both for
the `225` worst-of puts `h_u`, `u ∈ \{−3.5,…,3.5\}^2`, and for the `1225` basket puts
`(K − a·x)^+`, `a = (cos φ, sin φ)` with `φ ∈ [0,π/2]`. So on a bounded state space **both**
families identify — a direct machine confirmation of Proposition 3.2, and a warning that the
obstruction of Proposition 3.1 is invisible to discretized search.

**R3 (the continuum counterexample, and its discretization artefact).** With
`θ̂ = ` a `C^∞` bump of radius `7` centred at `(8,−8)` plus its reflection (support strictly
inside the mixed-sign quadrants), `θ := F^{-1}θ̂` is real to `1.8 × 10^{-19}`, has total mass
`−4.1 × 10^{-21}`, and decays to `3.1 × 10^{-7}` of its maximum at the boundary of the
`[−20,20]^2` box (figures for `N = 1024`). Normalizing `λ := θ^+/m`, `ν := θ^-/m` — both of mass
`1.000000`, with first moments agreeing to all `16` printed digits, as they must, since every
coordinate projection of `θ` vanishes — and scanning `31` nonnegative directions × `241` strikes:

    N (grid)   max basket-put gap   max worst-of-put gap   ratio vs previous N
     256        2.5142e-03           0.038610               —        /  —
     512        4.7991e-04           0.035501               5.24     /  1.09
    1024        1.0929e-04           0.035544               4.39     /  1.00

The exact statement is Proposition 3.1 (the basket gap is *zero* in the continuum); the residual
is pure aliasing — the discretized measure's Fourier transform is the periodization of `θ̂`,
which does place spurious copies of the bump inside the orthants at frequency `2π/dx`, and a
put's Fourier weight decays like `t^{-2}`, giving an `O(dx^2)` artefact. The observed ratios
`5.24`, `4.39` per doubling match `dx^2` (`= 4`); the worst-of gap converges to `0.0355`, three
orders of magnitude above it. So the two families are numerically separated exactly as the two
propositions predict.

**R4 (Theorem 6.2 in microcosm, `d = 2`).** Times `0..3`, per-asset grid `\{0,1,2\}` (so `9`
joint states, `729` paths, `91` history nodes), marginal family = the flow of an explicit
**dependent-coordinate** nonnegative supermartingale kernel (common down-shock `0.25`,
idiosyncratic up-shocks `0.15` each, `0` absorbing per coordinate; machine-checked
`max` conditional drift `= 0.0`), coordinate means
`m_t = (1, .90, .8025, .7121)` in each coordinate. Values along the nested grids
`\{0,3\} ⊂ \{0,2,3\} ⊂ \{0,1,2,3\}`:

    0.296052  ↓  0.215956  ↓  0.172790          (monotone: PASS)

**R5 (Theorem 8.4 in microcosm, `d = 2`).** On the full grid, the pathwise semi-static
superhedging LP — minimize `z + Σ_t µ_t(λ_t)` over `z`, `λ_t : {9 joint states} → R` free, and
`H ∈ R^2_+` adapted (`182` slots), subject to domination on **every one of the `729` paths** —
returns `D3ˢ = 0.17278990549380313` against the SMOT primal `P = 0.17278990549380316`: gap
`2.8 × 10^{-17}`. The optimal hedge has `H ∈ [0, 0.08316]` with `18` of `182` slots active.
Re-solving with `H` unconstrained in sign makes the LP **unbounded below** (HiGHS status `3`):
its dual is `R^2`-martingale transport with these marginals, infeasible because both coordinate
means strictly decrease. The sign constraint is per-asset and load-bearing, exactly as in
attempt 2's `d = 1` experiment E4.

**R6 (Lemma 7.3: `d` barriers, and `d/R` is sharp).** Cheapest **long-only** superhedge using
`H ≥ 0` and **no options at all**, on `\{0,…,4\}^2`, `2` steps, `625` paths:

    R    payoff                     long-only hedge     primal sup over 𝒮⁺    analytic
    3    1_{max_t max_j X^j ≥ 3}    0.6666666667        0.6666666667          d/R = 2/3
    3    1_{max_t X^1 ≥ 3}          0.3333333333        0.3333333333          1/R = 1/3
    4    1_{max_t max_j X^j ≥ 4}    0.5                 0.4999999999          d/R = 1/2
    4    1_{max_t X^1 ≥ 4}          0.25                0.25                  1/R = 1/4

Both the pathwise hedge and the primal attain `d/R` exactly: the union bound over the `d`
half-space barriers is **sharp**, not lossy, and the `d = 1` rows recover attempt 2's `1/R`.

**R7 (Proposition 5.2: `R^d` supermartingale Strassen).** `100` random pairs `(µ,ν)` on the
`3 × 3` grid `\{0,1,2\}^2` (half unrelated Dirichlet pairs, half `ν = µK` for a random
supermartingale kernel). For each pair, an LP tests feasibility of a one-period supermartingale
coupling and a second LP maximizes `Σ_x v_x(µ_x − ν_x)` over the exact cone of convex
componentwise-nonincreasing functions on the grid (`v` with subgradients `p_x ≤ 0`,
`v_y ≥ v_x + p_x·(y−x)`, `|v| ≤ 1`). Result: **`100/100` agreement** (`56` feasible with
cd-violation `≤ 1.1 × 10^{-16}`, `44` infeasible with strictly positive violation, e.g. `0.9352`,
`0.3019`). As always, the LP-level statement is a formulation check, not evidence for the
continuous-time theorem; what it certifies is that the `R^d` order/coupling correspondence of
Proposition 5.2 is the right one.

## 10. Honest scope audit

| item | status | new vs. attempts 1–2 / [GTT]/[BDN]/[NS]/[HR] |
|---|---|---|
| §1 audit: [GTT] (incl. Thm A.1 Jakubowski, Ass. 3.9/3.10/3.12, §§5.4.2/5.5, Thm A.2) is already `R^d` | verified from the arXiv LaTeX source | removes the bulk of the anticipated work; not a mathematical contribution |
| Lemma 2.3, 2.4 (`R^d` cd-cone; one-sided transforms; endpoint bounds) | PROVEN | routine `R^d` restatement, but Lemma 2.3's conjugate argument replaces attempt 1's `d=1` supporting-line construction |
| Prop. 3.1 (basket puts do NOT identify, `d ≥ 2`) | PROVEN | **new**; turns attempt 1's Remark 6.6 assertion into a theorem with an explicit counterexample |
| Prop. 3.2 (…but they DO identify laws with an exponential moment) | PROVEN | **new**; sharpens the diagnosis — the obstruction is a pure tail phenomenon |
| Rmk 3.3(d) (the basket cone = nonnegative rank-one Hessian directions only) | PROVEN (one-line) | **new**; explains *why* the class is too small |
| Lemma 4.1, **Thm 4.2 (worst-of puts identify)** | PROVEN | **new; the round's core**. Reduces to attempt 1's put argument at `d = 1` |
| Prop. 5.2 (**supermartingale Strassen in `R^d`**) | PROVEN-modulo (Sion; Kantorovich duality) | **new**; the literature has only `d = 1` ([NS, Prop. 2.1], verbatim "on `R`") |
| Prop. 6.1 (tightness/closedness in `R^d`) | PROVEN-modulo ([GTT, Thm A.1]) | coordinatewise transfer of attempt 1's Thm 4.3/5.1 |
| **Thm 6.2 (`R^d` continuum-to-finite reduction)** | PROVEN-modulo | **new; the round's headline mechanism** |
| Cor. 6.3 (**supermartingale Kellerer in `R^d`**, right-continuous cd-peacocks) | PROVEN-modulo | **new**; [HR] covers only the martingale/convex-order case |
| Cor. 6.4 (existence of an optimal `R^d` SMOT plan) | PROVEN-modulo | **new** at this generality |
| Rmk 6.5(i) (closes [GTT, Prop. 3.15(i)]'s gap for `T=[0,1]`, martingales included) | PROVEN-modulo | **new**; attempt 1 located the gap, this round closes the `T=[0,1]` case of it |
| Prop. 7.1 (`𝒜ˢ` = long-only per asset), Rmk 7.2 (normalization failure) | PROVEN | coordinatewise transfer |
| **Lemma 7.3 (`d`-barrier long-only Doob, `d/R`, SHARP)** | PROVEN | **new**; the sharpness half has no `d = 1` counterpart to transfer |
| Prop. 7.6 (affine-tail class), Lemma 7.7 (killing) | PROVEN | reformulated: **box** cutoffs and box exit times, gradient in `R^d_+` — a genuine (if small) change of construction, §7.3 "Why the box" |
| Thm 7.8 (one-sided FK with the cube `[0,n]^d`), Lemma 7.9 | PROVEN-modulo ([FK]) | attempt 2 predicted this is dimension-free; verified against [FK]'s own order-interval statement |
| Prop. 7.10 (GTT §5 lifting/`δ`-layer already `R^d`) | PROVEN-modulo | verification, not new mathematics |
| **Thms 8.2, 8.4, 8.5 (`P = D1 = D2ˢ = D3ˢ` in `R^d`, finite `T` and the continuum)** | **PROVEN-modulo** | **new; the round's deliverable** |
| R1–R7 | NUMERICAL | supporting; R1/R2 and R3 also carry a methodological lesson |

**Imported wholesale, each flagged at point of use:** Jakubowski's `S`-tightness criterion in its
native `R^d` supermartingale form and [GTT, Thm A.1(ii)]; [GTT, Thm A.2] (dual space of `M`);
Fenchel–Moreau; [FK]'s constrained optional decomposition (Example 2.3, Prop. 4.1); [GTT §5.4.2,
§5.5] and [DS, Lem. 3.5–3.6]; Sion's minimax theorem; Kantorovich duality (Villani, Thm 5.10);
Doob's maximal and optional-sampling theorems for nonnegative supermartingales; attempts 1–2's
Theorems 4.3, 6.4, 7.1–7.3 and Lemmas 3.1, 5.6, 6.2 as templates.

**Residual soft spots, stated plainly.**
1. Everything above inherits attempts 1–2's standing "measure-theoretic hygiene" from [GTT §5]
   (measurable `ε`-optimal selections on `Ω̂`, replacing [FK]'s `P_S` by all of `P̂`, the
   aggregation issue [GTT, Rmk 2.4] flags for `D2`). Not re-derived; same rigour as the source.
   That is why the labels are PROVEN-modulo.
2. Proposition 5.2 is proved here rather than cited, and its proof uses two standard but
   non-trivial black boxes (Sion, Kantorovich duality for linear-growth costs). A referee would
   want the `c`-concavity/integrability bookkeeping in Step 3 written out at full length; it is
   sketched at the level of "why each term is finite", not at the level of a measurable-selection
   argument for the optimal `h`.
3. `ξ` must be BOUNDED for the second layer (as in attempt 2), only bounded above for the first.
4. Everything is for the **componentwise** supermartingale order. A different cone (e.g. `X` a
   supermartingale only in one coordinate and a martingale in the other — arguably the honest
   SPX/VIX structure) changes `≤_cd` into the order dual to that cone; Proposition 5.2's proof is
   written so that only "the polar of the cone" enters (Remark 5.4), but Theorem 4.2's
   identification would have to be redone for the corresponding test cone. This is a precisely
   located, and probably short, next step — see §11.
5. Attempt 2's Remark 5.5 (can the affine tails be dropped?) is untouched and still OPEN, now
   in `R^d` as well.

## 11. What remains

**Against problem 19's three items, after three rounds.**
- **(a) existence.** SETTLED for SMOT in `R^d`, any `d`, for `T_0 = T` (in particular the full
  continuum), `S*`-usc bounded-above costs, no marginal regularity (Corollary 6.4), together with
  the underlying nonemptiness (Corollary 6.3, a supermartingale Kellerer theorem in `R^d`). Still
  open: costs neither `S*`-usc nor bounded above ([BDN]'s quadratic-variation family; lookback
  seller's prices).
- **(b) duality.** BOTH layers now hold in `R^d` with a full continuum of marginals
  (Theorem 8.5). Remaining inside (b): the quasi-sure formulation for merely measurable costs
  (open in continuous time even for martingales, even for `d = 1`), and the aggregation problem
  separating `D2ˢ` from a genuine quasi-sure dual.
- **(c) uniqueness.** Untouched, here and in the literature at comparable generality.

**Recommended next-round targets, in order of expected value.**
1. **Mixed cones (the honest SPX/VIX structure).** Soft spot 4 above: index-like coordinates are
   supermartingales (dividends/carry), a VIX future is arguably a martingale, and a
   short-sale-constrained coordinate is a supermartingale in one direction only. Each choice
   gives a closed convex cone `K ⊆ R^d`, an order `≤_K` on measures dual to it, an admissible
   hedge class `K` (Proposition 7.1 generalizes: `𝒜` is exactly the `K`-valued strategies), and
   an FK penalty `δ_K(b)`. The only thing that must be redone from scratch is the **identification
   class**: which countable family of `K`-decreasing convex functions, bounded below along the
   directions in which uniform integrability survives, determines a law on `R^d`? For
   `K = R^d_+` the answer is the worst-of puts; for `K = R^d` (martingales) it is the basket
   calls in all directions; the mixed case interpolates and is, this round's judgement, a short
   sharp round.
2. **General `T` with right-isolated points** (attempt 1's Rmk 5.4). Remark 6.5(i) closed the
   `T = [0,1]` half of that gap in `R^d`; the general-`T` statement of [GTT, Prop. 3.15(i)] is
   still unproved as written, for martingales and supermartingales alike.
3. **Attempt 2's Remark 5.5** (bounded static portfolios) — a clean yes/no about a structural
   MOT/SMOT difference.
4. Unbounded / non-`S*`-usc costs, to make contact with [BDN]'s family; then uniqueness.

**Two meta-lessons worth carrying forward.** (i) *A correctly located obstruction can still
indict the wrong object.* Attempt 1's Remark 6.6 named the right failure (basket puts do not
identify — Proposition 3.1 proves it) but drew the wrong conclusion (that the reduction technique
must be replaced), because it identified "the `R^d` analogue of a put" with the basket put. The
actual analogue is the worst-of put, and with it attempt 1's own proof runs verbatim. The
diagnostic question that unlocked the round was not "how do I replace the sandwich?" but "what
does the sandwich actually deliver?" — **equality on a cone, not a one-sided order** — after
which the search was for the smallest countable subcone that is simultaneously
identifying and one-sidedly integrable. (ii) *Discretized search can be structurally blind.*
R1/R2 show basket puts identifying perfectly on every finite grid, because of Proposition 3.2;
this programme's habit of "LP first, proof second" would have produced a confident wrong answer
here. The habit is still right — R4–R7 all earned their keep — but it needs the companion
question "could this phenomenon exist on a compact state space at all?".

**Relation to this research program's applied thread:** none direct (this is the theory ledger).
The one transferable statement is the last paragraph of §8: multi-asset robust pricing under
one-sided frictions is long-only semi-static superhedging *per asset*, and the marginal data that
makes such a problem well posed is rainbow, not basket.

---

## References (primary, as read or re-read this round)

- G. Guo, X. Tan, N. Touzi, *Tightness and duality of martingale transport on the Skorokhod
  space*, SPA 127(3), 2017. (arXiv:1507.01125) **[GTT]** — re-read this round from the arXiv
  e-print source `MT21.tex` (2459 lines), specifically for its `R^d` statements: lines 465, 473–
  477, 521, 540, 577–586, 932, 959–975, 1682, 2051–2082 (Theorem A.1).
- F. Hirsch, B. Roynette, *On `R^d`-valued peacocks*, ESAIM P&S 17, 2013, 444–454. **[HR]** —
  the multi-dimensional Kellerer theorem for the convex order (martingale case); checked this
  round to have no supermartingale counterpart.
- F. Hirsch, B. Roynette, *A new proof of Kellerer's theorem*, ESAIM P&S 16, 2012, 48–60.
- H. Föllmer, D. Kramkov, *Optional decompositions under constraints*, PTRF 109, 1–25, 1997.
  **[FK]** — re-read this round from the authors' PDF; Example 2.3 is stated for the order
  interval `\{r : −q' ≤ r ≤ q\}`, whose `R^d` specialization to the cube `[0,n]^d` is Theorem 7.8.
- M. Nutz, F. Stebegg, *Canonical supermartingale couplings*, Ann. Probab. 46(6), 2018.
  (arXiv:1609.02867) **[NS]** — re-read from the arXiv source; their Proposition 2.1 is stated
  verbatim for "finite measures on `R`" (line 583), which is what Proposition 5.2 lifts to `R^d`.
- E. Bayraktar, S. Deng, D. Norgilas, *Supermartingale Brenier's theorem with full-marginals
  constraint*, Frontiers of Mathematical Finance, 2023. (arXiv:2212.14174) **[BDN]** — `d = 1`.
- Y. Dolinsky, H. M. Soner, *Martingale optimal transport and robust hedging in continuous time*,
  PTRF 160, 2014. **[DS]** — the path-discretization lemmas [GTT §5.4.2] imports.
- V. Strassen, *The existence of probability measures with given marginals*, Ann. Math. Statist.
  36(2), 1965 — the `d = 1` / Banach-space ancestor of Proposition 5.2.
- A. Jakubowski, *A non-Skorokhod topology on the Skorokhod space*, EJP 2, 1997.
- C. Villani, *Optimal Transport: Old and New*, Thm 5.10 (Kantorovich duality), Thm 6.9 (`W1`).
- M. Sion, *On general minimax theorems*, Pacific J. Math. 8, 1958.
- Attempt 1: `notes/problem19_mot_duality/attempt1_smot_full_marginals_first_duality.md`;
  attempt 2: `notes/problem19_mot_duality/attempt2_smot_semistatic_superhedging_duality.md`
  (both CONFIRMED by two independent adversarial verifications each).
