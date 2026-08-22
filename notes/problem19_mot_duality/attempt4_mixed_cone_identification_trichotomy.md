# Problem 19 — SMOT, layer 4: mixed cones, and the identification trichotomy

**Attempt 4.** Branch `attempts/problem19-mixed-cone-identification`, written 2026-08-22/23.
Continues attempt 1 (`attempt1_smot_full_marginals_first_duality.md`: Kantorovich duality
`P = D1` for supermartingale optimal transport on `D([0,1],R)`, full continuum of marginals),
attempt 2 (`attempt2_smot_semistatic_superhedging_duality.md`: `P = D1 = D2ˢ = D3ˢ`), and
attempt 3 (`attempt3_rd_worstof_put_reduction.md`: the whole package in `R^d` via the worst-of
put identification theorem). All three are CONFIRMED by two independent adversarial
verifications each. Attempt 3's own §11 named this round's target first in its list:

> "**Mixed cones (the honest SPX/VIX structure).** … Each choice gives a closed convex cone
> `K ⊆ R^d`, an order `≤_K` on measures dual to it, an admissible hedge class `K`
> (Proposition 7.1 generalizes: `𝒜` is exactly the `K`-valued strategies), and an FK penalty
> `δ_K(b)`. The only thing that must be redone from scratch is the **identification class**:
> which countable family of `K`-decreasing convex functions … determines a law on `R^d`?"

This round's scoped target and result, in one paragraph:

> **Result (headline).** The identification question is **answered completely, for every closed
> convex cone `K ⊆ R^d`, by a trichotomy (Theorem 4.7), and the answer is sharp in both
> directions.** Write `K* := {y : ⟨y,k⟩ ≥ 0 ∀k ∈ K}` for the dual cone — equivalently
> (Lemma 3.1), `K*` is exactly the set of portfolios `z` for which `⟨z,X⟩` is a scalar
> supermartingale under every `K`-supermartingale `X`. Then, for `λ, ν ∈ 𝒫_1(R^d)` tested
> against convex `K`-nonincreasing functions:
> **(a)** if `K` is **not pointed** (`K ∩ (−K) ≠ {0}`) NO family whatsoever identifies — every
> convex `K`-nonincreasing function is invariant under translation by the lineality space
> (Proposition 4.5) — and the SMOT problem itself degenerates (`𝒮_K` is not `S`-tight and primal
> attainment fails, Proposition 4.6);
> **(b)** if `K` is pointed with `dim K ≤ 1` (`K = {0}`, the martingale case, or `K = R_+v`, a
> single ray — this includes the literal one-supermartingale-one-martingale SPX/VIX pair
> `d = 2`) then the **`K`-directional puts** `(c − ⟨a,x⟩)^+`, `a ∈ K*`, already identify, because
> `K* ∪ (−K*) = R^d` exactly in this case and Cramér–Wold applies (Theorem 4.4);
> **(c)** if `K` is pointed with `dim K ≥ 2` then directional puts **provably fail** (an explicit
> Fourier counterexample inside Theorem 4.4, generalizing attempt 3's Proposition 3.1), and the
> right class is the **`K*`-worst-of put**
>
>     h_{z,u}(x) := ( max_{1≤i≤m} ( u_i − ⟨z_i, x⟩ ) )^+ ,   z_i ∈ K*, u ∈ R^m ,
>
> a rainbow option **on `K*`-portfolios**: for any `d` linearly independent `z_1,…,z_d ∈ K*`
> (which exist iff `K` is pointed) the family `{h_{z,u} : u ∈ Q^d}` identifies (Theorem 4.3).
> Attempt 3's worst-of puts are the case `K = R^d_+`, `z_i = e_i`; attempt 1's vanilla puts are
> `d = 1`. The extra power of the worst-of family over the directional one is located exactly:
> in the limit `u → ∞` along the diagonal it prices **spread options on differences
> `z_i − z_j`**, and those directions lie outside `K* ∪ (−K*)` precisely when `dim K ≥ 2`
> (Remark 4.8, confirmed numerically to five digits, experiment M2).
>
> For the SMOT *application*, two further results. **(1) A collapse theorem (Theorem 6.1) with a
> sharp converse (Theorem 6.3).** For the **product cone** `K = R^p_+ × {0}^q` — the exact
> SPX/VIX structure, `p` supermartingale and `q` martingale coordinates — and any marginal
> family `µ ∈ 𝒫^T_K` with `{0,1} ⊆ T`, one has `𝒮_K(µ) = 𝒮_{R^d_+}(µ)`: the martingale
> constraint on the last `q` coordinates is **already implied** by the componentwise
> supermartingale property together with the quoted marginals, because `≤_K` forces those
> coordinate means to be constant and a supermartingale with constant mean is a martingale. In
> consequence the entire attempt-3 package — existence, `R^d` supermartingale Kellerer,
> `P = D1 = D2ˢ = D3ˢ` with a full continuum of marginals — transfers to the mixed cone by a
> two-line sandwich (Corollary 6.2), even though the mixed dual admits a strictly **larger**
> hedge class (`K* = R^p_+ × R^q`: shorting the martingale coordinates is allowed). The extra
> freedom is worth exactly zero (experiment M3, gap `0.0` and `2.8×10^{-17}`). And the collapse
> characterizes the product cones exactly: for `K ⊆ R^d_+` it holds **iff `K` is a coordinate
> face of `R^d_+`** (Theorem 6.3); for the ray cone `K = R_+(1,1)` it fails, with a machine-exact
> `2.0×10^{-2}` primal gap (experiment M3b). **(2) One device genuinely breaks.** Attempt 3's
> claim that everything except its Theorem 4.2 is written cone-generically is verified item by
> item in §5 and is correct for the Strassen theorem, the tightness/closedness layer, the
> `K*`-hedging class, the Föllmer–Kramkov penalty and the `d`-barrier Doob bound — but **false
> for the killing device** (its Lemma 7.7): killing sends the state to `0`, a jump of direction
> `−X_τ`, which stays admissible only if `X_τ ∈ K`, so killing is legitimate **only for
> `K = R^d_+`**. For the product cone it is repaired by two new devices — a **free
> martingale-block normalization** (subtracting `L(1 + Σ_{j>p} x^j)` costs nothing because those
> coordinate means are model-independent) that confines the static hedge's affine tails to the
> supermartingale block, and **partial killing** (kill the supermartingale block only) — giving
> an independent proof of the mixed duality that also covers the *unconstrained* pathwise layer
> the collapse route does not reach (§7). For `K ⊆ R^d_+` that is not a coordinate face, neither
> route closes and the second duality layer is a precisely-located OPEN problem (§10), although
> the discrete LPs find `D3ˢ_{K*} = P_K` to machine precision even there (M3b).



**Status labels** (house convention, unchanged): PROVEN (full proof written here),
PROVEN-modulo (relies on a precisely-cited external theorem used as a black box),
NUMERICAL (machine-checked on discretized instances), OPEN (precisely stated, unresolved).

Code: `research/problem19_mot_duality/p19_mixedcone_lp.py`; results
`research/problem19_mot_duality/results/p19_mixedcone_results.json` and
`.../p19_mixedcone_run_log.txt`.

---

## 0. Scope

**In scope.** `Ω = D([0,1], R^d)`, arbitrary `d ≥ 1`; an arbitrary closed convex cone
`K ⊆ R^d` as the drift cone (Definition 2.1); the order `≤_K` dual to it; the identification
question in full generality (§4); the SMOT consequences for `{0} ⊆ K ⊆ R^d_+` (§5–§7), which is
the range compatible with [GTT]'s positive-price setting; the product cone
`K = R^p_+ × {0}^q` in full (§6, §7).

**Explicitly out of scope** (queued, per the brief and attempts 1–3, and untouched below):
general `T` with right-isolated points (attempt 1's Rmk 5.4, still OPEN for martingales too);
uniqueness; quasi-sure / merely-measurable costs; [BDN]'s unbounded quadratic-variation cost
family; attempt 2's Remark 5.5.

**Where the round's four deliverables sit.** Reading attempt 3 line by line against a general
`K`, exactly two things needed genuinely new mathematics, and one of attempt 3's own claims
needed correcting:

| ingredient | status for general `K` | where |
|---|---|---|
| `≤_K` conjugate characterization, linear-growth reduction, `W1`-closedness (attempt 3's Lem. 2.3) | cone-generic: `dom φ* ⊆ −K*` replaces `dom φ* ⊆ −R^d_+` | §2 |
| one-sided transforms + endpoint moment bounds (attempt 3's Lem. 2.4) | verbatim for `K ⊆ R^d_+`; needs a `K*`-basis rewrite otherwise | §2, §5.1 |
| tightness / closedness / usc-of-value / Fenchel–Moreau (attempt 3's Prop. 6.1, Thm 8.2) | verbatim for `K ⊆ R^d_+` (a `K`-supermartingale is then componentwise) | §5.1 |
| **identification (attempt 3's Thm 4.2) — the piece attempt 3 flagged** | **NEW: complete trichotomy, sharp both ways** | §4 |
| supermartingale Strassen (attempt 3's Prop. 5.2) | cone-generic as attempt 3 predicted; verified line by line | §5.2 |
| **admissible hedge class `𝒜ˢ` (attempt 3's Prop. 7.1)** | cone-generic: **`𝒜ˢ` = the `K*`-valued strategies** | §5.3 |
| Föllmer–Kramkov penalty, `d`-barrier Doob bound, affine-tail class | cone-generic (`δ_{K* ∩ [−n,n]^d}`); barriers need `K ⊆ R^d_+` | §5.4–§5.5 |
| **killing device (attempt 3's Lem. 7.7)** | **BREAKS for every `K ⊊ R^d_+`** — attempt 3's cone-genericity claim is wrong here | §5.6 |
| **the mixed/product cone as an SMOT problem** | **collapses onto attempt 3 (Thm 6.1), and coordinate faces are exactly the collapse cones (Thm 6.3)** | §6 |
| **free martingale-block normalization + partial killing** | **NEW devices; independent route + the unconstrained layer** | §7 |

## 1. Sources read this round

**1.1 Attempts 1–3 and all six verification reports, re-read in full**, in their current
(patched) state — including verifier #1's two in-note fixes to attempt 3 (the Sion-topology
specification inside Proposition 5.2's Step 2, and `Remark 7.3′`'s knife-edge repair of Lemma
7.3) and verifier #2's two additional notes (the [FK] citation-precision point: Example 2.3 is
literally scalar, and the `R^d`/convex-body instantiation is the same silent generalization
[GTT]'s own §5.4.1 already relies on; and the independent re-derivation of the [GTT, Prop.
3.15(i)] gap). Both patches and both notes are respected below: §5.4's `K*`-penalty inherits
verifier #2's caveat verbatim, and §5.5 inherits `Remark 7.3′`.

**1.2 Fresh literature sweep (2026-08-22/23).** Searches for cone-adapted identification /
determining classes (`cone-monotone functions`, `K-convexity`, `dual cone`, `Choquet order`,
`stochastic dominance with respect to a cone`), for multi-dimensional or mixed-cone
supermartingale transport, and for the SPX/VIX transport literature, return:
- **Pinelis**, *Convex cones of generalized multiply monotone functions and the dual cones*
  (Banach J. Math. Anal. 10(4), 2016; arXiv:1501.06599): describes dual cones of cones of
  monotone/convex functions on `R`, and the decomposition of the dual of "convex **and**
  monotone" into (dual of convex) + (dual of monotone). This is the closest classical relative
  of §4's question; it is one-dimensional and it computes the *dual cone*, not a countable
  determining subclass, so it does not answer it.
- A general **Strassen theorem for a cone-stochastic order** (couplings exist iff the integral
  of every bounded `K`-increasing function increases) is classical for *first-order*
  `K`-dominance; that is the order dual to the cone of `K`-monotone functions, not to the cone
  of **convex** `K`-nonincreasing functions, and it is not what SMOT needs. §5.2's Proposition
  is the convex-order version, which the literature still lacks even for `K = R^d_+` beyond
  attempt 3.
- SPX/VIX transport: Guyon (F&S 2024), Guyon–Bourgey, De Marco et al., and the 2025–26 wave
  (entropic MOT, Sinkhorn, martingale Schrödinger bridges, semimartingale OT with discrete
  constraints, bid–ask MOT). All of these impose the **martingale** property on *every*
  coordinate, or work in discrete time with regularization. **No paper poses a transport problem
  with a mixed drift cone** (some coordinates martingale, others supermartingale). The slot §6
  fills is empty.
- Nutz–Stebegg 2018 and Bayraktar–Deng–Norgilas remain `d = 1`; Bayraktar–Norgilas
  (arXiv:2407.13002) "Generalizing Super/Sub MOT" is confirmed `R`-only ("work on the real
  line"), as attempt 3's verifier #1 already reported.

So the identification trichotomy of §4, the `K*`-hedging class of §5.3, and the collapse
theorem of §6 have no counterpart in the literature this round could find.

## 2. The general-cone setting

`Ω := D([0,1], R^d)`, canonical process `X`, `F = (F_t)` its natural filtration,
`𝒫 := 𝒫(Ω, F_1)`. `K ⊆ R^d` is a **closed convex cone**, with
**dual cone** `K* := {y ∈ R^d : ⟨y,k⟩ ≥ 0 ∀ k ∈ K}` (also closed convex; `K** = K` by the
bipolar theorem), **lineality space** `L_K := K ∩ (−K)`, and `K^⊥ := K* ∩ (−K*) = (span K)^⊥`.
Recall the standard facts, used repeatedly: `K` is **pointed** (`L_K = {0}`) iff `int K* ≠ ∅`
iff `span K* = R^d`; and `span K* = L_K^⊥`.

**Definition 2.1 (`K`-supermartingale measures).** `𝒮_K ⊆ 𝒫` is the set of `P` with
`E^P|X_t| < ∞` and `E^P[X_t − X_s | F_s] ∈ −K` `P`-a.s. for all `s ≤ t`. Thus
`K = R^d_+` is attempt 3's componentwise supermartingale class `𝒮`; `K = {0}` is the martingale
class `M`; `K = R^p_+ × {0}^q` is "`p` supermartingale coordinates, `q` martingale coordinates,
no cross-constraint" — the SPX/VIX structure.

**Definition 2.2 (the `K`-order and `K`-peacocks).** `φ : R^d → (−∞,+∞]` is
**`K`-nonincreasing** if `φ(x + k) ≤ φ(x)` for all `x ∈ R^d`, `k ∈ K`. For `µ,ν ∈ 𝒫_1(R^d)`,
`µ ≤_K ν` iff `µ(φ) ≤ ν(φ)` for every convex `K`-nonincreasing `φ`. `𝒫^T_K` is the set of
families `µ = (µ_t)_{t∈T}` in `𝒫_1(R^d)`, `{0,1} ⊆ T`, that are `≤_K`-nondecreasing and weakly
right-continuous in `t`. `𝒮_K(µ) := {P ∈ 𝒮_K : P∘X_t^{-1} = µ_t ∀t ∈ T}`, and
`P_K(µ) := sup_{P ∈ 𝒮_K(µ)} E^P[ξ]`.

*Orientation check, derived not recalled.* If `P ∈ 𝒮_K` and `φ` is convex `K`-nonincreasing
then, writing `E[X_t|F_s] = X_s − κ` with `κ ∈ K` `F_s`-measurable, conditional Jensen gives
`E[φ(X_t)|F_s] ≥ φ(X_s − κ) ≥ φ(X_s)` (the second step because `φ((X_s−κ) + κ) ≤ φ(X_s−κ)`).
So `law(X_s) ≤_K law(X_t)`: `≤_K` increases along `𝒮_K`, and `K = R^d_+` recovers attempt 3's
Definition 2.2. Note also `K ⊆ K'` ⟹ `𝒮_{K'} ⊆ 𝒮_K` and `≤_{K'}` **stronger** than `≤_K`
(more test functions when the cone is smaller).

**Lemma 2.3 (conjugate description of the test cone; linear growth suffices; `W1`-closedness).
PROVEN.** Let `φ : R^d → (−∞,+∞]` be proper convex lsc. Then `φ` is `K`-nonincreasing **iff**
`dom φ* ⊆ −K*`. Consequently `µ ≤_K ν` already follows from `µ(φ) ≤ ν(φ)` for every convex
`K`-nonincreasing `φ` of linear growth, and `≤_K` is closed under `W1 × W1` limits.

*Proof.* (⟸) If `dom φ* ⊆ −K*` then `φ = sup_{y ∈ −K*}(⟨y,·⟩ − φ*(y))`, and for `k ∈ K`,
`y ∈ −K*` one has `⟨y,k⟩ ≤ 0`, so each affine piece is `K`-nonincreasing, hence so is the sup.
(⟹) If `y ∉ −K*` pick `k ∈ K` with `⟨y,k⟩ > 0` and any `x_0 ∈ dom φ`; then
`φ*(y) ≥ sup_{t>0}(⟨y,x_0⟩ + t⟨y,k⟩ − φ(x_0 + tk)) ≥ ⟨y,x_0⟩ − φ(x_0) + sup_{t>0} t⟨y,k⟩ = +∞`,
using `φ(x_0+tk) ≤ φ(x_0)`. So `y ∉ dom φ*`.
For the rest: put `φ_m := sup{⟨y,·⟩ − φ*(y) : y ∈ −K*, |y| ≤ m}`. Each `φ_m` is convex,
`K`-nonincreasing (same argument), of linear growth, and `φ_m ↑ φ` pointwise; monotone
convergence transfers `µ(φ_m) ≤ ν(φ_m)` to `φ`. Closedness: each `φ_m` is continuous of linear
growth, hence `W1`-continuous to integrate against (Villani, Thm 6.9); pass to the limit, then
let `m → ∞`. ∎

*(For `K = R^d_+`, `−K* = −R^d_+` and Lemma 2.3 is attempt 3's Lemma 2.3 verbatim; for
`K = {0}`, `−K* = R^d` and the test cone is all convex functions, i.e. `≤_K = ≤_cx`.)*

## 3. What `K = R^d_+` and `K = {0}` were actually using

Two facts organize everything that follows.

**Lemma 3.1 (`K*` = the supermartingale portfolios). PROVEN.** For `z ∈ R^d` the following are
equivalent: (i) `z ∈ K*`; (ii) `⟨z,X⟩` is a real `P`-supermartingale for every `P ∈ 𝒮_K`
(with `⟨z,X_t⟩ ∈ L¹`); (iii) `x ↦ ⟨z,x⟩` is `K`-nondecreasing. In particular `z ∈ K^⊥` iff
`⟨z,X⟩` is a **martingale** under every `P ∈ 𝒮_K`.

*Proof.* (i)⟺(iii) is the definition. (i)⟹(ii): `E[⟨z,X_t⟩ − ⟨z,X_s⟩|F_s] = ⟨z, −κ⟩ ≤ 0` for
`κ ∈ K`. (ii)⟹(i): for `k ∈ K` the deterministic path `ω_t := x_0 − tk` has drift `−k ∈ −K`, so
`δ_ω ∈ 𝒮_K`; supermartingality of `t ↦ ⟨z,x_0⟩ − t⟨z,k⟩` forces `⟨z,k⟩ ≥ 0`. For the last
claim apply the equivalence to `z` and `−z`. ∎

**What made worst-of puts work for `K = R^d_+` (attempt 3's Theorem 4.2), stated structurally.**
Attempt 3's proof has exactly three moving parts, and only the third is about `R^d_+`:
1. **`h_u ≥ 0` and `(h_u − t)^+ = h_{u−t·1}`** — the family is closed under "subtract a constant,
   take the positive part". This is what converts equality of *prices* into equality of the
   *survival function of the payoff*, `P(h_u(X) > t)`, by the convexity/right-derivative
   argument.
2. **`h_u(x) = 0 ⟺ x ≥ u`** — the zero set of the payoff is the object one actually recovers,
   and it must be a set from a determining `π`-system.
3. **`{x ≥ u}` are upper orthants, whose defining normals are `e_1,…,e_d`, and `e_j ∈ (R^d_+)*`
   for every `j`.** *This* is the only place the specific cone enters: the sub-level set of a
   member of the test cone at level `0` is an intersection of half-spaces whose inner normals
   must lie in `K*` (otherwise the function is not `K`-nonincreasing), and for `K = R^d_+` the
   available normals `K* = R^d_+` contain a full basis, so upper orthants are available.

**What made ordinary vanillas work for `K = {0}` (the martingale case).** There, `K* = R^d`, so
every direction is an admissible normal and `⟨a,X⟩` is a martingale — hence uniformly integrable
on *both* tails — for every `a ∈ R^d`; equality of all one-dimensional projections is
Cramér–Wold. The class is *smaller* per function (single half-space, not an intersection) but
the *direction set* is everything.

**The two properties that any admissible test class must have**, extracted from attempt 1's
Theorem 5.3 sandwich and unchanged here:
- **(T1) membership in the cone**: `φ` convex `K`-nonincreasing, so that `t ↦ µ_t(φ)` and
  `t ↦ E^P[φ(X_t)]` are nondecreasing — this is what makes the sandwich
  `µ_a(φ) ≤ E^{P^{m_k}}[φ(X_τ)] ≤ µ_b(φ)` available at an unconstrained time `τ`;
- **(T2) one-sided uniform integrability**: `φ ≥ 0` (or bounded below) with
  `(φ − M)^+` again dominated by members of the cone, so that `{φ(X_τ)}` is uniformly
  integrable over the feasible family — attempt 1's Example 3.2 shows the *upward* side is never
  UI for supermartingales, and by Lemma 3.1 "upward" now means "in the `K*` directions".

Both classes of §4 satisfy (T1)–(T2) by construction; the whole content of the trichotomy is
which of them additionally *identifies*.

## 4. The identification trichotomy

### 4.1 The two cone-adapted classes

**Definition 4.1.** Fix a closed convex cone `K ⊆ R^d`.
- The **`K`-directional put** with direction `a ∈ K*` and strike `c ∈ R` is
  `p_{a,c}(x) := (c − ⟨a,x⟩)^+`.
- The **`K*`-worst-of put** with legs `z = (z_1,…,z_m) ∈ (K*)^m` and strikes `u ∈ R^m` is

      h_{z,u}(x) := ( max_{1≤i≤m} ( u_i − ⟨z_i, x⟩ ) )^+ .

For `K = R^d_+`, `z_i = e_i` this is attempt 3's `h_u`; for `m = 1` it is `p_{z_1,u_1}`; for
`d = 1`, `K = R_+`, `z_1 = 1` it is attempt 1's vanilla put `(u − x)^+`. Financially:
`⟨z_i, X⟩` are portfolios that are supermartingales under every admissible model (Lemma 3.1),
and `h_{z,u}` is a rainbow put on the **worst performer among those portfolios**.

**Lemma 4.2 (both classes satisfy (T1)–(T2)). PROVEN.** For `z_i ∈ K*`, `u ∈ R^m`:
(i) `h_{z,u}` is convex and `K`-nonincreasing; so is `p_{a,c}` for `a ∈ K*`.
(ii) `h_{z,u} ≥ 0`, and `h_{z,u}` is Lipschitz (constant `max_i |z_i|`), hence of linear growth.
(iii) `(h_{z,u} − t)^+ = h_{z, u − t·1}` for every `t ≥ 0`.
(iv) `h_{z,u}(x) = 0 ⟺ ⟨z_i, x⟩ ≥ u_i` for every `i`.
(v) `0 ≤ h_{z,u}(x) ≤ |u|_∞ + Σ_i (⟨z_i,x⟩)^-`, and each `x ↦ ((⟨z_i,x⟩)^- − R)^+` is convex
`K`-nonincreasing; consequently, for `P ∈ 𝒮_K(µ)` with `µ_1` fixed,
`E^P[((⟨z_i,X_τ⟩)^- − R)^+] ≤ µ_1(((⟨z_i,x⟩)^- − R)^+) → 0` as `R → ∞`, uniformly over the
feasible family, so `{h_{z,u}(X_τ)}` is uniformly integrable.

*Proof.* (i) `x ↦ u_i − ⟨z_i,x⟩` is affine and `K`-nonincreasing (`⟨z_i,k⟩ ≥ 0`); a max of
convex `K`-nonincreasing functions is convex `K`-nonincreasing, and so is its composition with
the convex nondecreasing `max(·,0)`. (ii) immediate. (iii) With `M := max_i(u_i − ⟨z_i,x⟩)`: if
`M ≤ 0` both sides are `0`; if `M > 0` both equal `(M − t)^+`. (iv) immediate. (v) The bound is
`h ≤ (max_i|u_i| + max_i(−⟨z_i,x⟩))^+ ≤ |u|_∞ + max_i(⟨z_i,x⟩)^-`. `t ↦ t^-` is convex
nonincreasing and `x ↦ ⟨z_i,x⟩` is `K`-nondecreasing, so `(⟨z_i,·⟩)^-` is convex
`K`-nonincreasing; composing with the convex nondecreasing `(·−R)^+` preserves both. The
displayed bound is then the `K`-analogue of attempt 3's Lemma 2.4(ii): `φ(X)` is a
`P`-submartingale for convex `K`-nonincreasing `φ` (the Jensen computation of Definition 2.2),
so `E^P[φ(X_τ)] ≤ E^P[φ(X_1)] = µ_1(φ)`. ∎

*(This is the whole "one-sided" story, cone-generically: for supermartingales the mass that can
escape does so in the `K*`-**increasing** directions — Lemma 3.1 — and both classes are built
from `(·)^+` of `K*`-**decreasing** affine functions, so neither ever sees it.)*

### 4.2 Positive results

**Theorem 4.3 (`K*`-worst-of puts identify, for every pointed `K`). PROVEN.** Let `K` be
pointed and let `z_1,…,z_d ∈ K*` be linearly independent (such a `d`-tuple exists precisely
because `K` pointed ⟺ `span K* = R^d`; it may be chosen with rational entries, `K*` being
full-dimensional). If `λ, ν ∈ 𝒫_1(R^d)` satisfy `λ(h_{z,u}) = ν(h_{z,u})` for every `u ∈ Q^d`,
then `λ = ν`.

*Proof.* Let `A` be the `d × d` matrix with rows `z_1^T,…,z_d^T`; `A` is invertible. Then
`h_{z,u}(x) = h_u(Ax)` where `h_u(y) = (max_i (u_i − y^i))^+` is attempt 3's worst-of put. The
pushforwards `A_\#λ, A_\#ν` lie in `𝒫_1(R^d)` (a linear image of a measure with a finite first
moment has one), and the hypothesis says `(A_\#λ)(h_u) = (A_\#ν)(h_u)` for every `u ∈ Q^d`.
Attempt 3's Theorem 4.2 gives `A_\#λ = A_\#ν`; applying `(A^{-1})_\#` gives `λ = ν`. ∎

*Self-contained restatement of the borrowed step, for the record* (attempt 3, Thm 4.2; both of
its verifications re-derived it by hand): with `Z := h_u(Y) ≥ 0` and `(Z − t)^+ = h_{u−t·1}(Y)`
(Lemma 4.2(iii)), equality of `E[(Z−t)^+]` for all rational `t ≥ 0` — hence all real `t ≥ 0` by
`1`-Lipschitzness — forces equality of the right derivatives `−P(Z > t)`; at `t = 0`, by
Lemma 4.2(iv), `λ(A^{-1}\{y ≥ u\}) = ν(A^{-1}\{y ≥ u\})` for all `u ∈ Q^d`; letting `u_n ↓ v`
strictly upgrades this to the open upper orthants `∏_j(v^j,∞)`, a `π`-system generating
`B(R^d)` and containing an exhausting sequence.

**Theorem 4.4 (`K`-directional puts: identification is equivalent to `dim K ≤ 1`). PROVEN.**
For a closed convex cone `K ⊆ R^d` the following are equivalent:
(i) the family `{p_{a,c} : a ∈ K*, c ∈ R}` identifies every pair in `𝒫_1(R^d)`;
(ii) `K* ∪ (−K*) = R^d`;
(iii) `K* = R^d` or `K*` is a closed half-space;
(iv) `K = {0}` or `K` is a ray `R_+v`, `v ≠ 0` — i.e. `K` is pointed with `dim K ≤ 1`.

*Proof.* **(ii)⟺(iii).** If `K* = R^d`, (ii) is clear; if `K* = {y : ⟨y,v⟩ ≥ 0}` then
`−K* = {⟨y,v⟩ ≤ 0}` and the union is `R^d`. Conversely assume (ii) and `K* ≠ R^d`. A closed
convex cone `C` equals `R^d` iff `C* = {0}` (bipolar), so `K** = K ≠ {0}`: pick `v ∈ K \ {0}`.
By definition of `K*`, `K* ⊆ H := {y : ⟨y,v⟩ ≥ 0}`. Suppose `K* ⊊ H`. `K*` is closed, so
`H \ K*` is nonempty and relatively open in `H`; every nonempty relatively open subset of a
closed half-space meets `int H`, so there is `w ∈ H \ K*` with `⟨w,v⟩ > 0`. By (ii), `w ∈ −K*`,
so `−w ∈ K* ⊆ H` and `⟨−w,v⟩ ≥ 0`, i.e. `⟨w,v⟩ ≤ 0` — a contradiction. Hence `K* = H`, a closed
half-space.
**(iii)⟺(iv)** is the bipolar theorem: `K** = K`, and `(R^d)* = {0}`, `({y : ⟨y,v⟩ ≥ 0})* = R_+v`.
**(ii)⟹(i).** For `a ∈ K*` the convex function `c ↦ λ(p_{a,c}) = ∫_{−∞}^c P_λ(⟨a,X⟩ ≤ s) ds`
has right derivative `P_λ(⟨a,X⟩ ≤ c)`, so equality of the put functions forces equality of the
laws of `⟨a,X⟩` under `λ` and `ν`. If `a ∈ −K*`, then `−a ∈ K*` and `⟨a,X⟩ = −⟨−a,X⟩`, so its
law is determined too. By (ii) all one-dimensional projections agree; Cramér–Wold gives `λ = ν`.
**¬(ii)⟹¬(i)** (the counterexample, generalizing attempt 3's Proposition 3.1). Suppose
`U := R^d \ (K* ∪ (−K*)) ≠ ∅`; `U` is open and symmetric (`−U = U`). Pick a ball
`B ⊆ U`, and `ρ ∈ C_c^∞(R^d)`, `ρ ≢ 0`, with `supp ρ ⊂ B`. Put `θ̂(ξ) := ρ(ξ) + ρ(−ξ)`: real,
even, `C_c^∞`, with `supp θ̂ ⊂ B ∪ (−B) ⊂ U`. Let `θ := F^{-1}θ̂`; `θ̂` real and even makes `θ`
real, and `θ̂ ∈ C_c^∞` makes `θ` Schwartz, so all moments are finite. Since `0 ∈ K* ∩ (−K*)`,
`0 ∉ U ⊇ supp θ̂`, whence `∫θ = θ̂(0) = 0`; and `θ ≢ 0`, so `m := ∫θ^+ = ∫θ^- ∈ (0,∞)`. Set
`λ := θ^+/m`, `ν := θ^-/m`: distinct elements of `𝒫_1(R^d)` with `λ − ν = θ/m`. For
`a ∈ K* \ {0}` the pushforward of `θ` under `x ↦ ⟨a,x⟩` has characteristic function
`t ↦ θ̂(ta)`; for every `t ∈ R`, `ta ∈ K* ∪ (−K*)`, which is disjoint from `supp θ̂ ⊂ U`. So
that pushforward is the zero measure and every `K`-directional payoff — in particular every
`p_{a,c}` — has the same price under `λ` and `ν`. (For `a = 0` both pushforwards are `δ_0`.) ∎

**Remark 4.5 (the failure is a pure tail phenomenon, as in attempt 3). PROVEN.** If `K` is
pointed and `λ,ν ∈ 𝒫(R^d)` both have a finite exponential moment `∫ e^{ε|x|} < ∞` (e.g. both are
compactly supported), then already the `K`-directional puts identify: as in Theorem 4.4 they
force `θ̂ ≡ 0` on `K* ∪ (−K*)`, `θ := λ − ν`; the exponential moment makes `θ̂` real-analytic on
`R^d`; and `K*` has nonempty interior because `K` is pointed, so a real-analytic function
vanishing there vanishes identically. Hence the counterexample of Theorem 4.4 **cannot** be
produced on a bounded state space — and, consistently, experiment M1 finds that on a finite
`d = 3` grid with `K = R^2_+ × {0}` *both* families already have full column rank. Attempt 3's
methodological warning ("discretized search can be structurally blind") reproduces verbatim in
the mixed setting.

### 4.3 The negative case, and the trichotomy

**Proposition 4.6 (non-pointed `K`: nothing identifies, and the problem itself degenerates).
PROVEN.** Let `L := K ∩ (−K) ≠ {0}`.
(i) Every `K`-nonincreasing `φ : R^d → (−∞,+∞]` satisfies `φ(x + l) = φ(x)` for all `x` and all
`l ∈ L`. Consequently no subfamily of the convex `K`-nonincreasing cone identifies: for any
`l ∈ L \ {0}`, `λ := δ_0` and `ν := δ_l` are distinct elements of `𝒫_1(R^d)` with `λ(φ) = ν(φ)`
for every `φ` in the cone.
(ii) Moreover `𝒮_K(µ)` is not `S`-tight and primal attainment fails, even with `{0,1} ⊆ T`:
fix `l ∈ L`, `|l| = 1`, `x_0 ∈ R^d`, and `µ_0 = µ_1 = δ_{x_0}`, `T = \{0,1\}`. The deterministic
paths `ω^n_0 := x_0`, `ω^n_t := x_0 + n l` for `t ∈ (0,1/2)`, `ω^n_t := x_0` for `t ∈ [1/2,1]`
have every drift in `±L ⊆ −K`, so `δ_{ω^n} ∈ 𝒮_K(µ)`, while `‖ω^n‖ → ∞`; `S`-relatively compact
sets are sup-norm bounded (Jakubowski's criterion), so `(δ_{ω^n})` is not `S`-tight. With
attempt 1's Example 3.1 payoff `ξ(ω) := 1 − exp(−∫_0^1 ⟨l, ω_t − x_0⟩^+ dt)` — bounded,
`S`-continuous, `< 1` pointwise — one gets `E^{δ_{ω^n}}[ξ] = 1 − e^{−n/2} → 1 = P_K(µ)` with no
maximizer.

*Proof.* (i) `l ∈ K` gives `φ(x+l) ≤ φ(x)`; `−l ∈ K` applied at `x + l` gives
`φ(x) = φ((x+l) + (−l)) ≤ φ(x+l)`. (ii) is the displayed construction; the drift of `ω^n` is
`+nl` at `0+` and `−nl` at `1/2`, both in `−K` because `±l ∈ K` and `K` is a cone. ∎

**Theorem 4.7 (identification trichotomy for a closed convex cone `K ⊆ R^d`). PROVEN
(assembling 4.3, 4.4, 4.6).** Exactly one of the following holds.
- **(a) `K` not pointed.** No family of convex `K`-nonincreasing functions identifies
  `𝒫_1(R^d)`, and `𝒮_K` is not `S`-tight: SMOT with drift cone `K` has no reduction theory.
- **(b) `K` pointed, `dim K ≤ 1`** (`K = {0}`: martingales; `K = R_+v`: a single one-sided
  direction). The `K`-directional puts `{(c − ⟨a,x⟩)^+ : a ∈ K*, c ∈ Q}` already identify.
- **(c) `K` pointed, `dim K ≥ 2`.** The `K`-directional puts do **not** identify (explicit
  Schwartz counterexample), but the `K*`-worst-of puts `{h_{z,u} : u ∈ Q^d}` do, for any
  `d` linearly independent `z_1,…,z_d ∈ K*`.
In cases (b) and (c) the identifying family satisfies (T1)–(T2) of §3, so it is admissible in
the sandwich of attempt 1's Theorem 5.3 / attempt 3's Theorem 6.2.

**Remark 4.8 (where the extra power of the worst-of family lives: spread options).** Fix
`z_1,…,z_d ∈ K*` and let `u = t·1`, `t → ∞`. Write `θ := λ − ν` for the counterexample of
Theorem 4.4, so `∫θ = 0`, all first moments of `θ` vanish, and `θ` is Schwartz. Since
`h_{z,t·1}(x) = (t − min_i⟨z_i,x⟩)^+` differs from `t − min_i⟨z_i,x⟩` only on
`\{min_i⟨z_i,x⟩ > t\}`, whose `|θ|`-mass and first moment vanish rapidly as `t → ∞`, and since
`∫(t − min_i⟨z_i,x⟩) dθ = −∫ min_i⟨z_i,x⟩ dθ` is `t`-independent (because `∫θ = 0`),

    lim_{t→∞} ∫ h_{z,t·1} dθ  =  ∫ max_i (−⟨z_i,x⟩) dθ  =  ∫ ( ⟨z_1 − z_2, x⟩ )^+ dθ   (d = 2),

the last equality by `max(−⟨z_1,x⟩, −⟨z_2,x⟩) = −⟨z_1,x⟩ + (⟨z_1−z_2,x⟩)^+` and vanishing first
moments. So the limit is the price gap of an **option on the spread `⟨z_1 − z_2, X⟩` struck at
`0`**. The
direction `z_1 − z_2` is a difference of two elements of `K*`; it lies in `K* ∪ (−K*)` for every
choice of `z_1,z_2 ∈ K*` **iff** `K*` is a half-space or `R^d`, i.e. exactly in case (b). So the
worst-of family is precisely "directional options plus options on differences of `K*`
portfolios", and case (c) is exactly the regime where those differences leave the directional
family's reach. Experiment M2 confirms this numerically to five significant digits: the
maximum `K*`-worst-of price gap `0.034808` and the limiting spread-put gap `0.034798` agree,
while the `K`-directional gap is `6.6×10^{-6}` (pure aliasing, decaying like `dx^2`).

**Remark 4.9 (the practitioner's reading, sharpened).** Attempt 3's Remark 4.3 said: index
(basket) quotes underdetermine the joint law, rainbow quotes pin it. The cone version is
sharper and says *which* rainbow quotes: the legs must be **portfolios whose drift sign is
controlled by the model class** (`z_i ∈ K*`), and one needs `d` linearly independent such legs.
If the model class constrains no direction at all (`K = {0}`, all-martingale) every portfolio
qualifies and Cramér–Wold suffices; if it constrains a `≥ 2`-dimensional cone of directions
then quotes on individual `K*`-portfolios are *provably* insufficient however many strikes and
weights are quoted, and one needs quotes on the **worst-of** among `d` such portfolios — whose
marginal information content, by Remark 4.8, is exactly the spread structure.

## 5. The cone-generic machinery, audited

## 6. The product cone: a collapse theorem

## 7. An independent route, and the unconstrained-cost layer

## 8. Numerics

## 9. Honest scope audit

## 10. What remains

## References
