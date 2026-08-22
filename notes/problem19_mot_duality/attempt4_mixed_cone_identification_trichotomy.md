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
because `K` pointed ⟺ `span K* = R^d`; the legs are *fixed*, so the family below is countable
whatever they are). If `λ, ν ∈ 𝒫_1(R^d)` satisfy `λ(h_{z,u}) = ν(h_{z,u})` for every `u ∈ Q^d`,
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

Attempt 3's closing note claims "every piece is written cone-generically except Theorem 4.2".
The brief asked for this claim to be *verified*, not assumed. It is checked here item by item.
The verdict: **true for six of the seven load-bearing devices, false for the seventh** (the
killing device, §5.6). One further structural fact emerges: the compatibility condition between
the drift cone and [GTT]'s positive-price state space is exactly

    {0} ⊆ K ⊆ R^d_+ ,                                                              (5.1)

and this range — not "all pointed `K`" — is where §§5.1–5.5 hold verbatim.

### 5.1 Tightness, closedness, moments, and the first-duality layer

For `K ⊆ R^d_+`, every `K`-supermartingale is a **componentwise** supermartingale
(drift `∈ −K ⊆ −R^d_+`), so:
- **attempt 3's Lemma 2.4 (one-sided transforms, endpoint moment bounds) holds verbatim**, since
  its test functions `(x^j)^-`, `((x^j)^- − R)^+` are convex componentwise-nonincreasing, hence
  convex `K`-nonincreasing (§2: `K ⊆ R^d_+` ⟹ more test functions, not fewer), and `E X^j_t ≤
  E X^j_0` is the coordinate supermartingale property;
- **attempt 3's Proposition 6.1 (`S`-tightness + closedness under `⇒*_D`) holds verbatim**, since
  its only inputs are [GTT, Thm A.1] (stated for `R^d`-valued **componentwise** supermartingales)
  and coordinatewise truncation. One extra check is needed and is immediate: the *limit* is again
  a `K`-supermartingale, not merely a componentwise one, because for each `z` in a countable
  dense subset of `K* ∩ S^{d−1}` the real process `⟨z,X⟩` is a supermartingale under each `P^n`
  (Lemma 3.1) and the same Steps 1–4 of attempt 1's Theorem 4.3, applied to `⟨z,X⟩` (whose
  downward tails are controlled by Lemma 4.2(v)), give `E^P[⟨z,X_t⟩|F_s] ≤ ⟨z,X_s⟩`; a.s.
  simultaneously in `z` by continuity, hence `E^P[X_t|F_s] − X_s ∈ −K**= −K` by bipolarity;
- **attempt 3's Theorem 8.2 (first duality `P_K = D1_K`, finite `T` and continuum) holds
  verbatim**: Proposition 6.2 there (`W1^T`-usc of the value map) uses only the forward-freeze
  time change, which preserves the `K`-supermartingale property by the same tower argument
  (`𝒢_s ⊆ F_{f_ε(s)}`, and `−K` is convex and closed so conditional expectations of `−K`-valued
  variables stay in `−K`); Lemma 6.3 there (concavity, closedness of `𝒫^T_K`) uses the linear
  reformulation `E^P[1_A ⟨z, X_t − X_s⟩] ≤ 0` for `z ∈ K*`, `A ∈ F_s`, which is again linear in
  `P`, plus Lemma 2.3 above; the Fenchel–Moreau step is unchanged.

*(For `K ⊄ R^d_+` the same statements are expected but need a different tightness input: the
coordinates `X^j` are then differences of supermartingales, i.e. quasimartingales with
conditional variation bounded through a `K*`-basis, so one must invoke Jakubowski's criterion in
its native quasimartingale form rather than [GTT, Thm A.1]'s supermartingale specialization, and
one must re-choose the state-space cone, since Lemma 8.1(i) — `X_t ≥ E[X_1|F_t] ≥ 0` — genuinely
needs `K ⊆ R^d_+`. Flagged, not done; see §10.)*

### 5.2 Strassen: cone-generic exactly as attempt 3 predicted

**Proposition 5.1 (`K`-supermartingale Strassen in `R^d`). PROVEN-modulo (Sion's minimax
theorem with the topology fix of attempt 3's verification 1; Kantorovich duality for continuous
costs of linear growth, Villani Thm 5.10).** For `µ,ν ∈ 𝒫_1(R^d)` and any closed convex cone
`K`, a coupling `π ∈ Π(µ,ν)` with `E^π[Y|X] − X ∈ −K` `π`-a.s. exists **iff** `µ ≤_K ν`.

*Proof.* Attempt 3's proof of its Proposition 5.2, with three substitutions, each of which is
exactly the "only the polar of the cone enters" remark it made in its Remark 5.4:
(1) the strategy class becomes `H := {h ∈ C_b(R^d; K*) : ‖h‖_∞ ≤ 1}` (convex under pointwise
operations, with the pointwise-convergence topology of the verification-1 patch, under which
`Ψ(π,·)` is continuous by dominated convergence);
(2) Step 1's conclusion `⟨z, E[Y|X] − X⟩ ≤ 0` for all `z` in a countable dense subset of
`K* ∩ B̄_1` upgrades, by continuity and bipolarity `(K*)^* = K`, to `E[Y|X] − X ∈ −K`;
(3) Step 3's concave envelope becomes `g(x) := inf\{ψ^◦(p) + ⟨p,x⟩ : p ∈ K*, |p| ≤ 1\}`, an
infimum of affine functions with slopes in `K*`, hence concave, usc and **`K`-nondecreasing**;
so `−g` is convex `K`-nonincreasing, `µ ≤_K ν` gives `ν(g) ≤ µ(g)`, and the final chain
`µ(ϕ) + ν(ψ) ≤ µ(⟨h(x),x⟩) − µ(g) + ν(g) ≤ µ(⟨h(x),x⟩)` is unchanged.
"⟹" is conditional Jensen against convex `K`-nonincreasing `φ` of linear growth, plus Lemma 2.3.
Compactness/continuity (Step 2) and the finiteness bookkeeping are verbatim. ∎

**Corollary 5.2 (finite-grid nonemptiness).** For finite `T` and `µ ∈ 𝒫^T_K`, `𝒮_K(µ|T) ≠ ∅`:
compose the one-period kernels into a Markov chain and extend piecewise-constantly and càdlàg,
exactly as attempt 3's Corollary 5.3 (freezing between grid times gives zero drift, which is in
`−K` for every cone). ∎

Machine check: experiment M5 tests Proposition 5.1 for the genuinely mixed cone
`K = R_+ × {0}` on the `3 × 3` grid `{0,1,2}^2` — LP feasibility of a one-period coupling with
`drift^0 ≤ 0` and `drift^1 = 0`, against an exact LP over the cone of convex `K`-nonincreasing
functions (subgradients `p` with `p_1 ≤ 0`, `p_2` **free**) — with `100/100` agreement,
`50` feasible.

### 5.3 The admissible hedge class is exactly `K*`

**Proposition 5.3 (`𝒜ˢ_K` = the `K*`-valued strategies; attempt 3's Prop. 7.1, cone-generic).
PROVEN.** Work in [GTT]'s positive-price setting `Ω⁺ = {ω : ω_0 = 1, ω_t ∈ R^d_+}` with
`K ⊆ R^d_+`, and let `𝒜ˢ_K` be the adapted, left-continuous, bounded-variation
`H : [0,1] × Ω⁺ → R^d` such that `(H·X)` is a `P`-supermartingale for every `P ∈ 𝒮_K⁺`.
(i) If `H` is bounded, adapted, left-continuous of bounded variation, `(H·X)` bounded below, and
`H_t(ω) ∈ K*` for all `(t,ω)`, then `H ∈ 𝒜ˢ_K`.
(ii) Conversely, if `H ∈ 𝒜ˢ_K` then `H_s(ω) ∈ K*` for every `s ∈ (0,1]` and every
`K`-nonincreasing `ω ∈ Ω⁺` (i.e. `ω_t − ω_{t'} ∈ K` for `t ≤ t'`).

*Proof.* (i) Under `P ∈ 𝒮_K⁺`, Doob–Meyer coordinatewise gives `X = M − A` with `A` predictable
of finite variation, `A_0 = 0`. **The vector compensator has `K`-valued increments:** for
`z ∈ K*`, `⟨z,X⟩ = ⟨z,M⟩ − ⟨z,A⟩` is the Doob–Meyer decomposition of the real supermartingale
`⟨z,X⟩` (Lemma 3.1), so by uniqueness `⟨z,A⟩` is nondecreasing; hence
`⟨z, A_t − A_s⟩ ≥ 0` for every `z ∈ K*` and `s ≤ t`, i.e. `A_t − A_s ∈ K** = K` (bipolar),
a.s. simultaneously for all rational `s ≤ t` and then for all `s ≤ t` by right-continuity. Then
`(H·X) = (H·M) − ∫⟨H_t, dA_t⟩`, a local martingale minus a nondecreasing process
(`⟨H_t, dA_t⟩ ≥ 0` since `H_t ∈ K*`, `dA_t ∈ K`), bounded below, hence a supermartingale.
(ii) Fix `s`, `k ∈ K \ {0}`, and let `ω ∈ Ω⁺` equal `1` on `[0,s)` and `1 − ck` on `[s,1]`, with
`c > 0` small enough that `1 − ck ∈ R^d_+` (possible since `k ∈ K ⊆ R^d_+`). `ω` is
`K`-nonincreasing so `δ_ω ∈ 𝒮_K⁺`, under which the supermartingale property of `(H·X)` says
`t ↦ (H·ω)_t` is nonincreasing; its jump at `s` is `⟨H_s(ω), −ck⟩ ≤ 0`, so `⟨H_s(ω), k⟩ ≥ 0`.
Ranging over `k ∈ K` gives `H_s(ω) ∈ K*`; iterating over jump times and directions gives the
claim for a general `K`-nonincreasing path. ∎

**Reading.** `K = R^d_+` ⟹ `K* = R^d_+`: attempt 3's "long only in **every** asset".
`K = {0}` ⟹ `K* = R^d`: no constraint, [GTT]'s martingale class. Product cone
`K = R^p_+ × {0}^q` ⟹ `K* = R^p_+ × R^q`: **long-only in the supermartingale coordinates,
unconstrained in the martingale coordinates** — one may short the VIX-type future but not the
carry-bearing index. This is exactly attempt 3's prediction, and it is confirmed as *sharp* by
experiment M3: with `H ∈ K* = R_+ × R` the pathwise LP returns `D3ˢ = P_K` to
`2.8 × 10^{-17}`; dropping the sign constraint on the **supermartingale** coordinate makes the
LP unbounded below (HiGHS status `3`), i.e. weak duality itself fails, and so does the variant
that constrains the wrong half (`H^0` free, `H^1 ≥ 0`).

### 5.4 The Föllmer–Kramkov penalty: `δ_{K* ∩ [−n,n]^d}`

**Proposition 5.4 (one-sided penalization, cone version). PROVEN-modulo ([FK, Ex. 2.3 +
Prop. 4.1], with attempt 3 verification 2's citation-precision caveat inherited verbatim).**
On [GTT]'s discretized countable path space, replace their ball `‖ĥ‖ ≤ n` by the convex body
`Ĥ^{(n),K} := K* ∩ [−n,n]^d`. Then for bounded `ζ ≥ 0`,

    D̂^{(n),K}(ζ) = sup_{Q} E^Q[ ζ(X) − Σ_k δ_{K*∩[−n,n]^d}( b_k(Q) ) ],   b_k(Q) := drift increments,

with `δ_C(y) := sup_{r ∈ C} ⟨r,y⟩` the support function. Specializations, all elementary:
`K = R^d_+` gives the cube `[0,n]^d` and `δ(y) = n Σ_j (y^j)^+` (attempt 3's Thm 7.8);
`K = {0}` gives the cube `[−n,n]^d` and `δ(y) = n Σ_j |y^j|` — a two-sided penalty driving
near-optimal `Q` to **martingale** measures; this is the cube variant of [GTT]'s own case (they
use the ball `‖ĥ‖ ≤ n`, penalty `n|b_k|`, equally two-sided); the product cone gives
`δ(y) = n Σ_{j≤p} (y^j)^+ + n Σ_{j>p} |y^j|`, **one-sided on the supermartingale block and
two-sided on the martingale block**, exactly as it must be.

**Lemma 5.5 (mixed Doob–Meyer split; attempt 3's Lemma 7.9, cone version — stated for the
product cone `K = R^p_+ × {0}^q` of §6). PROVEN.** For `Q`
with `κ := E^Q[Σ_k δ_{K*∩[−n,n]^d}(b_k)]/n < ∞`, write `X = M^Q − A^Q` and define
`Y := M^Q − A^+` where, coordinatewise, `dA^{+,j} := (b^j)^-` for `j ≤ p` and `A^{+,j} := 0`
(i.e. `Y^j := M^{Q,j}`) for `j > p`. Then `Y` is a `K`-supermartingale with `Y_0 = X_0`,
`X − Y` is a process of total variation with `E^Q‖X − Y‖ ≤ κ`, and
`Q[‖X − Y‖ ≥ √κ] ≤ √κ`. *Proof:* attempt 2's Lemma 6.2 applied to each coordinate, one-sidedly
for `j ≤ p` and two-sidedly for `j > p`; the `κ`-budgets add. ∎

*(For a general `K ⊆ R^d_+` the split is by `K`-projection rather than coordinatewise; that
version is not needed below and is not written out.)*

### 5.5 The `d`-barrier long-only Doob bound is cone-independent on the range (5.1)

Attempt 3's Lemma 7.3 (with `Remark 7.3′`'s knife-edge patch) buys `1/R` units of each asset at
time `0` and liquidates coordinate `j` at the first touch of level `R − ε`, giving
`Dˢ(1_{‖X‖≥R}) ≤ d/R`, and shows `d/R` is attained. Both halves survive for every `K` in the
range (5.1):
- **admissibility**: the hedge is `H^R = (1/R) Σ_j e_j 1_{(0, τ^j ∧ 1]}` and `e_j ∈ K*` for every
  `j` precisely because `K ⊆ R^d_+`; Proposition 5.3(i) applies;
- **Doob's maximal inequality** applies to each `X^j` because `K ⊆ R^d_+` makes it a nonnegative
  supermartingale with `X^j_0 = 1`;
- **sharpness**: attempt 3's extremal model (disjoint events `A_j` of probability `1/R`,
  `X` jumping to `R e_j` on `A_j` and to `0` otherwise) has **zero** drift in every coordinate,
  so it lies in `𝒮_K⁺` for **every** cone `K`. Hence `sup_{P∈𝒮_K⁺} P(‖X‖ ≥ R) = min(d/R,1)`
  for every `K` in the range (5.1).
Consequently attempt 3's Corollary 7.4 (reduction to boundedly supported costs, at cost `d/R`)
is cone-independent. Machine check: experiment M7 reproduces `d/R ∈ {2/3, 1/2}` as the exact LP
value of the mixed-cone primal, of the componentwise primal, and of the long-only pathwise hedge.

### 5.6 What genuinely breaks: the killing device

**Proposition 5.6 (attempt 3's Lemma 7.7 is NOT cone-generic). PROVEN.** Let `K ⊆ R^d_+`,
`P ∈ 𝒮_K⁺`, `τ` a stopping time, and `Y_t := X_t 1_{\{t < τ\}}` the killed process. Then `Y` is
a `K`-supermartingale for **every** such `P` and `τ` **iff** `K = R^d_+`.

*Proof.* **(⟸)** `K = R^d_+`: `Y = X^τ − Λ` with `Λ_t := X_τ 1_{\{t ≥ τ\}}`; `X^τ ∈ 𝒮⁺` by
optional stopping, and `Λ` is adapted, integrable, componentwise nondecreasing and null at `0`
because `X_τ ≥ 0` on `Ω⁺`, so `Y` is a componentwise supermartingale — attempt 3's Lemma 7.7.
**(⟹)** Suppose `K ⊊ R^d_+` and pick `x ∈ R^d_+ \ K`; since `R^d_+ \ K` is relatively open and
nonempty we may also assume `x ≠ 1`. For small `p ∈ (0,1)` set `y := (1 − p x)/(1 − p) ∈ R^d_+`
(true for `p` small) and let `P` be the law of: `X ≡ 1` on `[0,1/2)`; at `t = 1/2`, `X` jumps to
`x` with probability `p` and to `y` with probability `1 − p`, then stays. The jump has
conditional mean `p x + (1−p) y = 1`, so `X` is a **martingale**, hence `P ∈ 𝒮_K⁺` for **every**
cone `K`. Let `τ := inf\{t : X_t = x\}` (a stopping time; `= 1/2` on `\{X_{1/2} = x\}` and
`= +∞` otherwise — shrink `p` so that `y ≠ x`). Then `Y_t = X_t 1_{\{t<τ\}}` satisfies
`Y_{1/2} = 0` on `\{X_{1/2}=x\}` and `Y_{1/2} = y` otherwise, so

    E[Y_{1/2}] − Y_0 = (1−p) y − 1 = (1 − p x) − 1 = − p x ,

which lies in `−K` iff `x ∈ K` — false by choice of `x`. So `Y ∉ 𝒮_K`. ∎

For the product cone `K = R^p_+ × {0}^q` with `q ≥ 1` the failure is the transparent one:
killing sets the martingale coordinates to `0`, strictly decreasing their conditional
expectation, so `Y^j` (`j > p`) becomes a strict supermartingale.

Machine check (experiment M6, `d = 2`, `K = R_+ × {0}`, `R = 2`, barrier hit with probability
`0.525`): the original model has `max_h |drift^1_h| = 2.8 × 10^{-17}`; after **full** killing
`max_h |drift^1_h| = 0.500`, so the killed law is decisively outside `𝒮_K`; after **partial**
killing (§7.2) it is back to `2.8 × 10^{-17}`, with the supermartingale coordinate bounded by
`1.0 < R` and the martingale coordinate unbounded — which is precisely why §7.1's free
normalization is needed alongside.

**Why this matters and where.** Killing is used exactly once in the programme: in attempt 2's
Proposition 7.2(b) / attempt 3's Theorem 8.3(b), to show that the pathwise value of a cost with
**affine tails** is the limit of the values of its truncations. It is not needed for the first
duality, nor for bounded costs. Two consequences: (a) the marginal-constrained mixed-cone
duality can avoid it entirely, via §6; (b) the *unconstrained* affine-tail layer cannot, and
needs the repair of §7.

## 6. The product cone: a collapse theorem

Throughout this section `K = R^p_+ × {0}^q`, `d = p + q`, `p ≥ 1`, `q ≥ 0` (up to a permutation
of coordinates): coordinates `1,…,p` are supermartingales, coordinates `p+1,…,d` martingales,
with no cross-constraint. This is the honest SPX/VIX structure and the case the brief singled
out. Note `K* = R^p_+ × R^q` and `K^⊥ = {0}^p × R^q`.

**Theorem 6.1 (collapse). PROVEN.** Let `T ⊆ [0,1]` with `{0,1} ⊆ T` and let `µ ∈ 𝒫^T_K`. Then

    𝒮_K(µ) = 𝒮_{R^d_+}(µ) .                                                          (6.1)

In words: **once the joint marginals at `0` and `1` are quoted and are `≤_K`-ordered, the
martingale constraint on the last `q` coordinates is not an extra restriction** — every
componentwise supermartingale with those marginals is automatically a martingale in those
coordinates.

*Proof.* `⊆` is immediate from `K ⊆ R^d_+`. For `⊇` let `P ∈ 𝒮_{R^d_+}(µ)` and fix `j > p`.
Both `x ↦ x^j` and `x ↦ −x^j` are convex and `K`-nonincreasing: for `k ∈ K` one has `k^j = 0`,
so `±x^j` is `K`-invariant. Hence `µ ∈ 𝒫^T_K` gives `µ_0(x^j) ≤ µ_1(x^j)` and
`µ_0(−x^j) ≤ µ_1(−x^j)`, i.e.

    E^P[X^j_0] = µ_0(x^j) = µ_1(x^j) = E^P[X^j_1] .

Under `P` the real process `X^j` is a supermartingale, so `t ↦ E^P[X^j_t]` is nonincreasing on
`[0,1]`; being equal at the endpoints it is constant. A supermartingale with constant
expectation is a martingale: for `s ≤ t`, `Z := X^j_s − E^P[X^j_t|F_s] ≥ 0` a.s. with
`E^P[Z] = E^P[X^j_s] − E^P[X^j_t] = 0`, so `Z = 0` a.s. Thus `E^P[X^j_t|F_s] = X^j_s` for every
`j > p`, while `E^P[X^i_t|F_s] ≤ X^i_s` for `i ≤ p`; that is exactly
`E^P[X_t − X_s|F_s] ∈ −K`. ∎

**Corollary 6.2 (the whole attempt-3 package transfers to the product cone). PROVEN-modulo
(attempt 3's Theorems 8.2, 8.4, 8.5, Corollaries 6.3, 6.4 — i.e. the same imported black boxes
as attempts 1–3, no new ones).** Let `K = R^p_+ × {0}^q`, `µ ∈ 𝒫^T_K` with `µ_0 = δ_1` and
`supp µ_t ⊆ R^d_+`, `{0,1} ⊆ T`. Then:
(i) *(nonemptiness / a mixed Kellerer theorem)* if `T = [0,1]` and `µ` is `≤_K`-nondecreasing and
weakly right-continuous, `𝒮_K(µ) ≠ ∅`; i.e. **every right-continuous `≤_K`-peacock on `R^d` is
the marginal family of a càdlàg process that is a supermartingale in the first `p` coordinates
and a martingale in the last `q`**;
(ii) *(existence)* for `T_0 = T` and `ξ` `S*`-usc bounded above, `P_K(µ) = E^{P*}[ξ]` for some
`P* ∈ 𝒮_K(µ)`;
(iii) *(both duality layers)* for finite `T`, and for `T = [0,1]`, and `ξ` bounded satisfying
[GTT]'s Assumptions 3.9, 3.10(1)+(2), 3.12 (for one mesh-vanishing refining grid sequence in the
continuum case),

    P_K(µ) = D1_K(µ) = D2ˢ_K(µ) = D3ˢ_K(µ),

where `D2ˢ_K, D3ˢ_K` are formed from `𝒮_K⁺`-supermartingales and from the **`K*`-valued**
strategies of Proposition 5.3 respectively.

*Proof.* Since `≤_K` implies `≤_{R^d_+}` (fewer test functions), `µ ∈ 𝒫^T_K ⊆ 𝒫^T_{cd}`, so
attempt 3 applies to `µ`. (i) attempt 3's Corollary 6.3 gives `P ∈ 𝒮_{R^d_+}(µ)`; Theorem 6.1
puts it in `𝒮_K(µ)`. (ii) same substitution in attempt 3's Corollary 6.4, using
`P_K(µ) = P_{R^d_+}(µ)` from (6.1).
(iii) First, `𝒮_K(µ) = 𝒮_K⁺(µ)` (attempt 3's Lemma 8.1(i): `X_s − E^P[X_1|F_s] ∈ K ⊆ R^d_+`
and `X_1 ≥ 0` give `X_s ≥ 0`, and `X_0 = 1`), and `D1_K` may be computed with the inner
supremum over `𝒮_K⁺` only (attempt 2's Lemma 2.3(ii) verbatim, using §5.1's first duality
`P_K = D1_K`). By (6.1), `P_K(µ) = P_{R^d_+}(µ)`. Since `R^d_+ ⊆ K*`, every strategy admissible for
attempt 3's long-only class is `K*`-valued and hence in `𝒜ˢ_K` (Proposition 5.3(i)), so
`D3ˢ_K(µ) ≤ D3ˢ_{R^d_+}(µ)`. Weak duality for the cone `K` — for `H ∈ 𝒜ˢ_K` and `P ∈ 𝒮_K⁺`,
`E^P[(H·X)_1] ≤ 0` by definition of `𝒜ˢ_K`, and `E^P[λ(X)] = µ(λ)` — gives
`P_K(µ) ≤ D1_K(µ) ≤ D2ˢ_K(µ) ≤ D3ˢ_K(µ)` exactly as in attempt 3's Lemma 8.1(iii). Chaining,

    P_K(µ) ≤ D1_K(µ) ≤ D2ˢ_K(µ) ≤ D3ˢ_K(µ) ≤ D3ˢ_{R^d_+}(µ) = P_{R^d_+}(µ) = P_K(µ),

the penultimate equality being attempt 3's Theorem 8.4 (finite `T`) or 8.5 (`T = [0,1]`). All
terms coincide. ∎

**Remark (what is and is not trivial here).** The collapse is a statement about the **primal**
feasible sets. The **duals** are genuinely different objects — `D1_K` penalizes over the smaller
unconstrained class `𝒮_K` and `D3ˢ_K` allows the strictly larger hedge class `K* ⊋ R^d_+` — and
the point of the display above is that the sandwich closes anyway. The financial content is
worth stating plainly: **being allowed to short the martingale coordinates is worth exactly
nothing in the robust superhedge** of a marginal-constrained claim. Experiment M3 confirms this
to machine precision: with `H ∈ K*` the pathwise LP gives `D3ˢ − P_K = 2.8 × 10^{-17}`, with
`H ∈ R^2_+` it gives `−4.2 × 10^{-17}`, and the primals agree exactly (`gap = 0.0`), while
dropping the sign constraint on the supermartingale coordinate makes the LP unbounded.

**Theorem 6.3 (the collapse characterizes coordinate faces). PROVEN.** Let `K ⊆ R^d_+` be a
closed convex cone and set `J := \{j : ∃k ∈ K, k^j > 0\}` and `K_J := \{x ∈ R^d_+ : x^j = 0
∀ j ∉ J\}` (the smallest coordinate face of `R^d_+` containing `K`). Then:
(i) for every `T` with `\{0,1\} ⊆ T` and every `µ ∈ 𝒫^T_{K_J}`, `𝒮_{R^d_+}(µ) = 𝒮_{K_J}(µ)`;
(ii) if `K ⊊ K_J` there exist `T = \{0,1\}`, a family `µ ∈ 𝒫^T_K` with `µ_0 = δ_1` and
`supp µ_t ⊆ R^d_+`, and a plan `P ∈ 𝒮_{R^d_+}(µ) \ 𝒮_K(µ)`.
Hence the collapse `𝒮_{R^d_+}(µ) = 𝒮_K(µ)` holds for **all** `T ∋ 0,1` and all `µ ∈ 𝒫^T_K`
**iff `K = K_J`, i.e. iff `K` is a coordinate face of `R^d_+`** — equivalently, iff
`K = R^p_+ × {0}^q` up to a permutation of coordinates.

*Proof.* (i) is Theorem 6.1 applied to the coordinate face `K_J` (relabel `J` as the first `p`
coordinates).
(ii) Coordinates outside `J` are frozen in both classes by (i), so we may assume `J =
\{1,…,d\}`, i.e. `K ⊆ R^d_+` with full support and `K_J = R^d_+ ⊋ K`. Full support gives a
`k_0 ∈ K` with **all** coordinates `> 0` (sum finitely many elements of `K` covering every
coordinate; `K` is a convex cone). Pick `x ∈ R^d_+ \ K` — nonempty since `K ⊊ R^d_+` — and note
`t x ∉ K` for every `t > 0` (`K` is a cone), so with `c > 0` small and `t > 0` small we may fix
`a := t x` with `0 ≤ a ≤ c k_0` componentwise and `a ∉ K`, and `1 − c k_0 ∈ R^d_+`. Let
`µ_0 := δ_1`, `µ_1 := δ_{1 − c k_0}`, `T := \{0,1\}`. Then `µ ∈ 𝒫^T_K`: for convex
`K`-nonincreasing `φ`, `φ(1 − c k_0) ≥ φ(1)` since `c k_0 ∈ K`. Let `P := δ_ω` for the
deterministic path `ω` equal to `1` on `[0,1/2)`, to `1 − a` on `[1/2,1)` and to `1 − c k_0` at
`t = 1`. Its increments are `−a` and `−(c k_0 − a)`, both in `−R^d_+`, so `P ∈ 𝒮_{R^d_+}(µ)`;
but the first increment is not in `−K`, so `P ∉ 𝒮_K(µ)`. (Both classes are nonempty: the
straight path `1 → 1 − c k_0` lies in `𝒮_K(µ)`.) ∎

**Why `K_J` is the right object** (the mechanism behind (ii)). The information a marginal family
`µ ∈ 𝒫^T_K` transmits to a componentwise-supermartingale plan is: `drift ∈ −R^d_+` pointwise,
plus `E^P[⟨z,X_t⟩]` constant in `t` for every `z ∈ K^⊥` (Lemma 3.1). A mean-zero statement
upgrades to a **pointwise** one only when the integrand already has a sign, i.e. only for
`z ∈ L := K^⊥ ∩ R^d_+`. For `z ∈ R^d_+` and `k ∈ K ⊆ R^d_+`, `⟨z,k⟩ = Σ_j z^j k^j = 0` forces
`z^j k^j = 0` for every `j`; hence `L = \{z ∈ R^d_+ : z^j = 0 ∀ j ∈ J\}` and
`(−R^d_+) ∩ L^⊥ = −K_J`. So the strongest drift restriction the marginals can enforce is exactly
`−K_J`, and the collapse is available exactly when `K` already equals it.

*Explicit witness for the failure (and a machine check).* Take `d = 2`, `K = R_+·(1,1)` — the
"equal-drift" cone: both assets carry the same absolute dividend rate. Here `J = \{1,2\}`, so
`K_J = R^2_+ ⊋ K`, and `K^⊥ = span\{(1,−1)\}` contains no nonzero nonnegative vector, so the
mean-constancy of `⟨(1,−1),X_t⟩` yields no pointwise information whatsoever. Experiment M3b
builds an explicit non-degenerate `K`-supermartingale kernel on `\{0,…,4\}^2` (moves
`(−1,+1), (+1,−1), (−1,−1)` with probabilities `w_a, w_a, w_c`, drift `(−w_c,−w_c)`; verified
`max_x |drift^1_x − drift^2_x| = 1.1 × 10^{-16}`), takes `µ` to be its marginal flow (so
`µ ∈ 𝒫^T_K` by construction), and finds

    P_K(µ) = 0.716354940292499   <   P_{R^2_+}(µ) = 0.736753418572559 ,

a genuine gap of `2.04 × 10^{-2}`: **the collapse fails for the ray cone**, as Theorem 6.3(ii)
predicts — and it fails there with **every** time constrained (`T = \{0,1,2\}` = the whole
discrete time set), which is strictly more than the `T = \{0,1\}` witness constructed in the
proof. The same experiment finds `D3ˢ` with the half-space hedge class
`K* = \{y : y^1 + y^2 ≥ 0\}` equal to `P_K(µ)` to all printed digits, and `D3ˢ` with `R^2_+`
equal to `P_{R^2_+}(µ)` — see §8 and §10 for what that does and does not license.

**Remark 6.4 (the honest financial statement for SPX/VIX).** Suppose SPX-type coordinates carry
dividends/carry (supermartingales) and VIX-type futures are martingales, and suppose joint
vanilla surfaces are quoted for a continuum of maturities with `{0,1} ⊆ T`. Then:
(a) the robust price and the cheapest pathwise semi-static superhedge coincide (Corollary
6.2(iii)), the superhedge consisting of finitely many *joint* vanillas plus a dynamic position
that must be **long-only in the dividend-bearing coordinates** and is **unconstrained in the
martingale coordinates** (Proposition 5.3);
(b) the martingale property of the VIX-type coordinates adds nothing to the model class once
their vanilla curves are quoted (Theorem 6.1) — a modelling assumption that is, at this level of
generality, *already priced in* by the marginals;
(c) but if the market imposes a *shared* one-sided restriction that is not coordinatewise — a
common funding drag, or a short-sale ban on a basket rather than on each name — the cone is no
longer a coordinate face, the collapse genuinely fails (Theorem 6.3), and the model class is
strictly smaller than the componentwise one. Only in that case is the mixed problem more than
attempt 3's problem in disguise.

## 7. An independent route, and the unconstrained-cost layer

Corollary 6.2 proves the mixed-cone duality by *reducing* it to attempt 3. That route is short
and complete, but it says nothing about the **unconstrained** pathwise problem `Pˢ_K(ζ) =
Dˢ_K(ζ)` over `𝒮_K⁺` with no marginal constraint at all, where the collapse is unavailable
(`𝒮_K⁺ ⊊ 𝒮_{R^d_+}⁺` strictly, and both the primal and the dual move the *same* way when the
cone shrinks, so no sandwich closes). That layer needs the killing device, which §5.6 shows is
broken. This section supplies the repair — two devices with no counterpart in attempts 1–3 — and
with it an **independent** proof of Corollary 6.2(iii) that does not invoke Theorem 6.1.
Throughout, `K = R^p_+ × {0}^q`, `x = (u,v) ∈ R^p_+ × R^q_+`, `1_p := (1,…,1,0,…,0)`, and
`x ∧_p R := (u ∧ R·1, v)` truncates the **supermartingale block only**.

### 7.1 Device 1: the free martingale-block normalization

Attempt 2's Theorem 4.1 killed [GTT, Prop. 4.4]'s normalization `λ ↦ λ − L(1 + 1·x)`, which is
free for martingales and costs `L Σ_i (d − 1·m_i)` for supermartingales, `m_i := µ_{t_i}(x)`.
For a mixed cone that cost is `L Σ_i Σ_{j≤p} (1 − m^j_i)`: **the martingale block contributes
nothing**, because its coordinate means are pinned to `1` under *every* admissible model. That
observation is exactly enough.

**Lemma 7.1 (the martingale-block linear normalization is free). PROVEN.** Let `µ ∈ 𝒫^T_K` with
`µ_0 = δ_1`, `supp µ_t ⊆ R^d_+`, `T` finite, and put `J(λ) := µ(λ) + I_K(λ)`,
`I_K(λ) := sup_{P ∈ 𝒮_K⁺} E^P[ξ − λ(X)]`. For `L ∈ R` define `λ'` by
`λ'_{t_i}(x) := λ_{t_i}(x) − L(1 + Σ_{j>p} x^j)` for every `i`. Then `J(λ') = J(λ)`.

*Proof.* For `j > p` and any `P ∈ 𝒮_K⁺`, `X^j` is a martingale with `X^j_0 = 1`, so
`E^P[X^j_{t_i}] = 1` for every `i` and every `P` — a **model-independent** constant. Hence
`I_K(λ') = sup_P \{E^P[ξ − λ(X)] + L Σ_{i=1}^m (1 + Σ_{j>p} E^P[X^j_{t_i}])\} = I_K(λ) + Lm(1+q)`,
where `m` is the number of maturities carried by `λ`.
Also `µ_{t_i}(x^j) = 1` for `j > p` (test `±x^j`, which are `K`-invariant, against `µ_0 = δ_1`,
as in Theorem 6.1), so `µ(λ') = µ(λ) − Lm(1+q)`. Adding gives `J(λ') = J(λ)`. ∎

**Definition 7.2 (the mixed affine-tail static class).** `Λ^T_mix` is the set of `λ ∈ Λ^T` such
that each `λ_{t_i}` is Lipschitz on `R^d_+` and coincides, outside some box `[0,R_0]^d`, with a
single affine function `a_i + ⟨b_i, x⟩` whose gradient satisfies **`b_i ∈ R^p_+ × \{0\}^q`** —
affine tails in the supermartingale block only, and *no growth at all* in the martingale block.

**Proposition 7.3 (`Λ^T_mix` suffices; attempt 3's Prop. 7.6 sharpened by Lemma 7.1). PROVEN.**
`D1_K(µ) = inf_{λ ∈ Λ^T_mix} J(λ)`.

*Proof.* "≤" is trivial. For "≥" fix `λ ∈ Λ^T` and `ε > 0`.
*Step 1 (Lipschitz).* `λ^k_{t_i}(x) := sup_{y ∈ R^d_+}\{λ_{t_i}(y) − k|x−y|\}` is `k`-Lipschitz,
`≥ λ_{t_i}`, of the same linear growth, and decreases pointwise to `λ_{t_i}`; choose `k` with
`J(λ^k) ≤ J(λ) + ε/2` and rename.
*Step 2 (free normalization).* On `R^d_+`, `|x| ≤ 1·x`, so linear growth gives
`λ_{t_i}(x) ≤ C'(1 + 1·x)` there. Apply Lemma 7.1 with `L := C'`: the new
`λ'_{t_i}(x) = λ_{t_i}(x) − C'(1 + Σ_{j>p} x^j)` satisfies `λ'_{t_i}(x) ≤ C'(1_p · x)` on
`R^d_+`, is still Lipschitz of linear growth, and `J(λ') = J(λ)`.
*Step 3 (box cutoff).* With `χ_R(x) := χ(max_j x^j)`, `χ ∈ C(R_+;[0,1])`, `= 1` on `[0,R]`,
`= 0` on `[R+1,∞)`, set

    λ^{(R)}_{t_i}(x) := C'(1_p·x) + ( λ'_{t_i}(x) − C'(1_p·x) )·χ_R(x),   x ∈ R^d_+ .

The bracket is `≤ 0` and `χ_R ≤ 1`, so `λ^{(R)} ≥ λ'` pointwise and `I_K(λ^{(R)}) ≤ I_K(λ')`.
Outside the box `[0,R+1]^d`, `λ^{(R)}_{t_i} = C'(1_p·x)`, affine with gradient
`C'·(1,…,1,0,…,0) ∈ R^p_+ × \{0\}^q`; the bracket times `χ_R` is Lipschitz and boundedly
supported, so `λ^{(R)} ∈ Λ^T_mix`. Finally
`0 ≤ µ(λ^{(R)}) − µ(λ') ≤ Σ_i ∫_{\{max_j x^j > R\}} (C'(1_p·x) + |λ'_{t_i}|) dµ_{t_i} → 0` as
`R → ∞`, by integrability of the `µ_{t_i}`. ∎

### 7.2 Device 2: partial killing

**Lemma 7.4 (partial killing preserves `𝒮_K⁺`). PROVEN.** Let `P ∈ 𝒮_K⁺`, `R > 1`,
`τ := inf\{t : max_{j ≤ p} X^j_t ≥ R\}` (the first exit of the **supermartingale block** from
`[0,R)^p`), and `Y := ( U 1_{\{t<τ\}} , V )` — kill the supermartingale block at `τ`, leave the
martingale block untouched. Then (i) `Y` is a càdlàg `K`-supermartingale with `Y_0 = 1`,
`0 ≤ Y ≤ X`, and `sup_t max_{j≤p} Y^j_t ≤ R`; (ii) `P(τ ≤ 1) ≤ p/R`; (iii)
`P ∘ Y^{-1} ∈ 𝒮_K⁺`.

*Proof.* (i) For `j ≤ p`, `Y^j = (X^j)^τ − X^j_τ 1_{\{t≥τ\}}` is a supermartingale minus an
adapted, integrable, nonnegative, nondecreasing process null at `0` (`τ > 0` since `X_0 = 1 <
R·1` and `X` is right-continuous; `E[X^j_τ 1_{τ≤1}] ≤ E[X^j_0] = 1` by optional sampling for the
nonnegative supermartingale `X^j`), hence a supermartingale. For `j > p`, `Y^j = X^j` is
unchanged, hence a martingale. So the drift lies in `−R^p_+ × \{0\}^q = −K`. Boundedness of the
`u`-block is by construction. (ii) Doob's maximal inequality for each of the `p` nonnegative
supermartingales `X^j` (`j ≤ p`) with `X^j_0 = 1`, plus a union bound. (iii) is (i) plus
`Y ≥ 0`, `Y_0 = 1`. ∎

**Why both devices are needed together.** Partial killing bounds only the supermartingale block
— experiment M6 measures exactly this: after partial killing the supermartingale coordinate has
sup-norm `1.0 < R = 2` while the martingale coordinate still reaches `2.0`. The static hedge
must therefore have *no* tail growth in the martingale block, which is precisely what Lemma 7.1
and `Λ^T_mix` deliver. Neither device is useful without the other.

### 7.3 The unconstrained mixed-cone duality

**Lemma 7.5 (properties of the mixed affine-tail payoff class `𝒢_mix`). PROVEN.** Let
`g : R^d_+ → R` be Lipschitz and equal, outside a box `[0,R_0]^d`, to `a + ⟨b,x⟩` with
`b ∈ R^p_+ × \{0\}^q`. Then, for every `R ≥ R_0`:
(i) `inf_{R^d_+} g > −∞`;
(ii) `g(x ∧_p R) ≤ g(x)` for every `x ∈ R^d_+`;
(iii) `x ↦ g(x ∧_p R)` is bounded and Lipschitz on `R^d_+`;
(iv) `c_2(g) := sup\{ (g(0,v) − g(u,v))^+ : u ∈ R^p_+, v ∈ R^q_+ \} < ∞`, independently of `R`.

*Proof.* (ii) If every `u^j ≤ R` then `x ∧_p R = x`. Otherwise some `u^j > R ≥ R_0`, so both `x`
and `x ∧_p R` lie outside `[0,R_0]^d`; there `g` is affine with gradient `b`, and
`x ∧_p R − x = (u∧R − u, 0) ≤ 0` with `b ∈ R^p_+ × \{0\}^q`, so `⟨b, x∧_pR − x⟩ ≤ 0`.
(i) Outside the box `g = a + ⟨b,u⟩ ≥ a` (as `b ≥ 0`, `u ≥ 0`); inside, `g` is continuous on a
compact set.
(iii) If some `v^j > R_0`, then `x ∧_p R` is outside the box and `g(x ∧_p R) = a + ⟨b, u∧R⟩`,
bounded by `|a| + |b| R √p`. If `v ∈ [0,R_0]^q`, then either `x ∧_p R` is outside the box (same
bound) or it lies in the compact `[0,R_0]^d`, where `|g|` is bounded. Lipschitz because
`x ↦ x ∧_p R` is `1`-Lipschitz.
(iv) If some `v^j > R_0`, both `(0,v)` and `(u,v)` are outside the box and
`g(0,v) − g(u,v) = −⟨b,u⟩ ≤ 0`. If `v ∈ [0,R_0]^q`, then `g(0,v) ≤ M := sup_{[0,R_0]^q}|g(0,·)|
< ∞` and `g(u,v) ≥ inf_{R^d_+} g > −∞` by (i). ∎

**Theorem 7.6 (unconstrained pathwise duality for the mixed cone). PROVEN-modulo ([FK, Ex. 2.3 +
Prop. 4.1] with verification-2's caveat; [GTT §§5.4.2, 5.5] / [DS, Lem. 3.5–3.6]; §5.1's
tightness inputs).** Write `Pˢ_K(ζ) := sup_{P ∈ 𝒮_K⁺} E^P[ζ]` and
`Dˢ_K(ζ) := inf\{z : ∃ H ∈ 𝒜ˢ_K,  z + (H·ω)_1 ≥ ζ(ω) ∀ω ∈ Ω⁺\}`.
(a) If `ζ` is bounded and satisfies [GTT]'s Assumptions 3.9, 3.10(1)+(2), 3.12, then
`Pˢ_K(ζ) = Dˢ_K(ζ)`.
(b) If `ζ(ω) = ζ_0(ω) − Σ_{i=0}^m g_i(ω_{t_i})` with `|ζ_0| ≤ c_1` bounded and as in (a), and
each `g_i ∈ 𝒢_mix`, then `Pˢ_K(ζ) = Dˢ_K(ζ)`.

*Proof.* (a) Attempt 3's Theorem 8.3(a) with three cone substitutions, all supplied in §5:
Corollary 7.4 there (reduction to boundedly supported `ζ` at cost `d/R`) is cone-independent on
the range (5.1) by §5.5; the Föllmer–Kramkov step uses the convex body `K* ∩ [−n,n]^d` with
support function `n Σ_{j≤p}(y^j)^+ + n Σ_{j>p}|y^j|` (Proposition 5.4); the transfer to a
`K`-supermartingale measure uses the mixed Doob–Meyer split (Lemma 5.5); and the pathwise
lifting/`δ`-extension layer of [GTT §§5.4.2, 5.5] is a pointwise construction of `H` from `ĥ`,
so `ĥ ∈ K*` gives `H ∈ K*`, hence `H ∈ 𝒜ˢ_K` by Proposition 5.3(i).
(b) Put `ζ^{(R)}(ω) := ζ_0(ω) − Σ_i g_i(ω_{t_i} ∧_p R)` for `R > max(R_0,1)`.
*Step (a′): `ζ ≤ ζ^{(R)}` and `ζ^{(R)}` is admissible for part (a).* `ζ ≤ ζ^{(R)}` is Lemma
7.5(ii); boundedness is Lemma 7.5(iii); Assumption 3.9 holds because the `t_i`-coordinates
converge by hypothesis there; Assumptions 3.10(1)+(2) are inherited from `ζ_0` because
`f_ε(t_i) = b_ε(t_i) = t_i` leaves `Σ_i g_i(ω_{t_i} ∧_p R)` **exactly invariant**; 3.12 holds
because `|ω_{t_i} − ω'_{t_i}| ≤ ρ_T(ω,ω')` and `x ↦ g_i(x ∧_p R)` is Lipschitz. So
`Dˢ_K(ζ^{(R)}) = Pˢ_K(ζ^{(R)})`.
*Step (b′): partial-killing bound `Pˢ_K(ζ^{(R)}) ≤ Pˢ_K(ζ) + (2c_1 + c_2)·p/R`*, with
`c_2 := Σ_i c_2(g_i) < ∞` (Lemma 7.5(iv)). Take `P ∈ 𝒮_K⁺` with
`E^P[ζ^{(R)}] ≥ Pˢ_K(ζ^{(R)}) − ε`, let `Y` be its partial killing at level `R` (Lemma 7.4) and
`Q := P∘Y^{-1} ∈ 𝒮_K⁺`. On `\{τ > 1\}`, `Y = X` and the `u`-block stays `< R`, so
`ζ(Y) = ζ^{(R)}(X)`. On `\{τ ≤ 1\}` (probability `≤ p/R`),

    ζ(Y) − ζ^{(R)}(X) = [ζ_0(Y) − ζ_0(X)] + Σ_i [ g_i(X_{t_i} ∧_p R) − g_i(Y_{t_i}) ] ≥ −2c_1 − c_2,

because for `t_i < τ` the `i`-th bracket vanishes (`Y_{t_i} = X_{t_i}` with `u`-block `< R`),
while for `t_i ≥ τ` it equals `g_i(U_{t_i} ∧ R, V_{t_i}) − g_i(0, V_{t_i}) ≥ −c_2(g_i)` by
Lemma 7.5(iv). Hence `Pˢ_K(ζ) ≥ E^Q[ζ] = E^P[ζ(Y)] ≥ E^P[ζ^{(R)}] − (2c_1+c_2)p/R`.
*Step (c′).* `Dˢ_K(ζ) ≤ Dˢ_K(ζ^{(R)}) = Pˢ_K(ζ^{(R)}) ≤ Pˢ_K(ζ) + (2c_1+c_2)p/R`; let
`R → ∞` and combine with weak duality `Pˢ_K ≤ Dˢ_K`. ∎

**Theorem 7.7 (independent proof of the mixed semi-static duality). PROVEN-modulo (as Theorem
7.6, plus §5.1's first duality `P_K = D1_K`).** Let `T` be finite with `\{0,1\} ⊆ T`,
`µ ∈ 𝒫^T_K` with `µ_0 = δ_1`, `supp µ_{t_i} ⊆ R^d_+`, and `ξ` bounded satisfying [GTT]'s
Assumptions 3.9, 3.10(1)+(2), 3.12. Then `P_K(µ) = D1_K(µ) = D2ˢ_K(µ) = D3ˢ_K(µ)`; and for
`T = [0,1]` with `S*`-usc `ξ`, the same, via attempt 3's Theorem 6.2 run with the identifying
class of Theorem 4.7 (here, since `K ⊆ R^d_+`, attempt 3's own worst-of puts already lie in the
`K`-cone).

*Proof.* `P_K = D1_K` is §5.1. It remains to prove `D3ˢ_K ≤ D1_K`. Fix `ε > 0`; by Proposition
7.3 choose `λ ∈ Λ^T_mix` with `µ(λ) + I_K(λ) ≤ D1_K(µ) + ε`, and set `ζ := ξ − λ(X)`, of exactly
the form required by Theorem 7.6(b) (with `g_i := λ_{t_i} ∈ 𝒢_mix`). Hence
`Dˢ_K(ζ) = Pˢ_K(ζ) = I_K(λ)`; pick `H ∈ 𝒜ˢ_K` and `z ≤ I_K(λ) + ε` with
`z + (H·ω)_1 ≥ ξ(ω) − λ(ω)` for **every** `ω ∈ Ω⁺`, and absorb the cash into `λ_{t_0}`
(`µ_0 = δ_1`). Then `D3ˢ_K(µ) ≤ µ(λ) + z ≤ D1_K(µ) + 2ε`. ∎

**Remark 7.8 (what the two routes give, and why both are recorded).** Corollary 6.2(iii) and
Theorem 7.7 prove the *same* marginal-constrained statement by disjoint means — a reduction to
attempt 3 versus a from-scratch run of the attempt-2/3 machinery with two new devices — which is
a useful cross-check on both. But they are not interchangeable: only §7 yields the
*unconstrained* statement (Theorem 7.6), which the collapse cannot reach; and only §6 yields the
*sharp* characterization (Theorem 6.3) of when the mixed problem is a genuinely new problem.
Neither route survives for a cone `K ⊆ R^d_+` that is not a coordinate face: §6 fails by Theorem
6.3, and §7 fails because, after splitting off the coordinates outside `J` (which are martingale
coordinates in both classes), the remaining block has `K^⊥ ∩ R^J_+ = \{0\}` — the computation in
§6 — so Lemma 7.1 normalizes nothing there and there is no sub-block to kill partially. See §10.

## 8. Numerics (run BEFORE the proofs were written)

Code `research/problem19_mot_duality/p19_mixedcone_lp.py`; every number below is read from
`results/p19_mixedcone_results.json` (wall time `64.2 s`; deterministic — the only randomness is
M5's explicit seed `20260822`). The script imports attempt 3's `Tree2D` and `worst_of_put` from
`p19_rd_lp.py` and adds mixed-cone LP machinery (per-coordinate inequality/equality drift rows;
per-coordinate or polyhedral hedge constraints).

**M1 (the trichotomy is invisible on a grid — the methodological warning, reproduced in the
mixed setting).** `d = 3`, `K = R^2_+ × {0}`, `K* = R^2_+ × R`, grid `{−2,…,2}^3`
(`125` points). The price map has **full column rank `125`** both for the `216` `K*`-worst-of
puts and for the `2673` `K`-directional puts (`81` directions in `K*` × `33` strikes; all
directions machine-verified to lie in `K*`). Exactly as Remark 4.5 predicts: on a bounded state
space *both* families identify, so no discretized search can see the obstruction.

**M2 (the mixed-cone continuum counterexample, by tensorisation).** `K = R^2_+ × {0}` in
`d = 3`, so `K* ∪ (−K*)` misses the mixed-sign region of the first two coordinates. Take
`θ(x_1,x_2,x_3) := θ_2(x_1,x_2)·g(x_3)` with `θ_2` attempt 3's Fourier object (bump of radius `7`
at `(8,−8)` plus its reflection) and `g` a discretized Gaussian on the martingale coordinate;
`λ := θ^+/m`, `ν := θ^-/m`. For `a ∈ K*` the pushforward of `θ` under `⟨a,·⟩` is the convolution
of the (identically zero) `(a_1,a_2)`-pushforward of `θ_2` with a probability measure, hence
zero. The `K*`-worst-of price gap reduces exactly to a `g`-average of *shifted* two-dimensional
gaps, via `max(h_{u_1,u_2}(x), c) = c + h_{u_1−c, u_2−c}(x)` and `∫θ_2 = 0`:

    N (2-d grid)   max K-directional gap   max K*-worst-of gap   limiting spread-put gap   ratio
      256           2.5142e-03              0.037797              0.037786                  15.0
      512           4.4504e-04              0.034789              0.034780                  78.2
     1024           6.5592e-06              0.034808              0.034798                5306.7

The exact statement is Theorem 4.4: the directional gap is *zero* in the continuum; the residual
is aliasing (the discretized measure's Fourier transform is the periodization of `θ̂`, which
places spurious copies inside `K*`), and it collapses by three orders of magnitude over two
refinements. The worst-of gap converges to `0.0348` and — this is Remark 4.8, confirmed to five
significant digits at every resolution — **agrees with the limiting spread-put gap**
`∫(x_1−x_2)^+ dθ`, whose direction `e_1 − e_2` lies outside `K* ∪ (−K*)`.

**M3 (the hedge class is exactly `K*`, and the collapse).** `d = 2`, `K = R_+ × {0}`; a
genuinely dependent kernel on `{0,1,2}^2` (four joint shock events `w = (.20,.10,.05,.15)`
with `w_1+w_3 = w_2+w_4` and `w_1+w_2 > w_3+w_4`) whose coordinate 0 is a strict supermartingale
(means `1, .90, .79, .687`) and coordinate 1 an exact martingale (means `1,1,1,1`;
machine-checked `max_x |drift^1_x| = 0.0`). Times `0..3`, `729` paths, `91` history nodes, all
four times constrained, bounded path-dependent payoff. Results:

    primal, mixed cone K            P_K       = 0.06351805776810159
    primal, componentwise R^2_+     P_{R^2_+} = 0.06351805776810159   (collapse gap 0.0)
    D3^s with H in K* = R_+ x R                 0.06351805776810161   (gap  2.8e-17)
    D3^s with H in R^2_+ (long-only both)       0.06351805776810154   (gap -4.2e-17)
    D3^s with H in R^2 (unconstrained)          LP UNBOUNDED (HiGHS status 3)
    D3^s with H^0 free, H^1 >= 0 (wrong half)   LP UNBOUNDED (HiGHS status 3)

Three readings. (a) Theorem 6.1's collapse holds to the last bit. (b) The extra freedom to
**short the martingale coordinate** is worth exactly zero — the `K*` and `R^2_+` hedges have the
same value (Corollary 6.2's remark). (c) The sign constraint on the **supermartingale**
coordinate is the load-bearing one: dropping it destroys weak duality (unbounded LP), exactly as
Proposition 5.3(ii) says.

**M3b (the ray cone: the collapse genuinely fails).** `d = 2`, `K = R_+·(1,1)`; a non-degenerate
`K`-supermartingale kernel on `{0,…,4}^2` (moves `(−1,+1),(+1,−1),(−1,−1)` with probabilities
`.15,.15,.20`; machine-checked `max_x |drift^1_x − drift^2_x| = 1.1×10^{-16}`), `2` steps,
`625` paths, **every** time constrained:

    primal, ray cone K              P_K       = 0.716354940292499
    primal, componentwise R^2_+     P_{R^2_+} = 0.736753418572559     (gap 2.04e-02)
    D3^s with H in K* = {y^1+y^2 >= 0}          0.716354940292499     (= P_K, all digits)
    D3^s with H in R^2_+                        0.736753418572559     (= P_{R^2_+})

The first two lines are Theorem 6.3(ii) in action: coordinate faces are exactly the collapse
cones. The third line is *not* covered by any theorem in this note (the killing device is broken
for this cone and §7's repair does not apply) — the discrete LP nevertheless finds
`D3ˢ_{K*} = P_K` exactly, which is evidence that the general-`K` second duality is **true** and
that what is missing is a proof device, not the statement. Recorded as such in §10; an LP
identity on a finite tree is a formulation check, never evidence for a continuous-time theorem.

**M4 (mixed-cone continuum-to-finite reduction in microcosm).** Same instrument as M3, values
along the nested grids `{0,3} ⊂ {0,2,3} ⊂ {0,1,2,3}`:

    0.166097  ↓  0.103557  ↓  0.063518          (monotone: PASS)

**M5 (mixed-cone Strassen, Proposition 5.1).** `100` random pairs `(µ,ν)` on `{0,1,2}^2`
(half unrelated Dirichlet pairs, half `ν = µK_r` for a random kernel built to have `drift^0 ≤ 0`
and `drift^1 = 0` with genuinely dependent coordinate moves — a marginal-preserving random tilt
of the product coupling). For each pair, an LP tests feasibility of a one-period
`K`-supermartingale coupling (`drift^0 ≤ 0`, `drift^1 = 0`) and a second LP maximizes
`Σ_x v_x(µ_x − ν_x)` over the exact cone of convex `K`-nonincreasing functions on the grid
(subgradients `p_x` with `p_x^1 ≤ 0` and `p_x^2` **free** — the `−K*` condition of Lemma 2.3).
Result: **`100/100` agreement**, `50` feasible (violation `≤ 2.8×10^{-17}`), `50` infeasible
(violations up to `0.957`).

**M6 (the killing device breaks; partial killing repairs it).** Same `d = 2` mixed instrument,
`R = 2`, barrier hit with probability `0.525`. Conditional drifts in the original filtration:

    process                        max coord-0 drift    max |coord-1 drift|
    X (original)                        0.0                  2.8e-17
    full killing   (attempt 3 L7.7)     0.0                  0.500      -> leaves S_K
    partial killing (Lemma 7.4)         0.0                  2.8e-17    -> stays in S_K

After partial killing the supermartingale coordinate has sup-norm `1.0 < R` while the martingale
coordinate still reaches `2.0` — which is exactly why §7.1's free normalization (no affine tail
in the martingale block) is needed alongside it.

**M7 (the `d`-barrier Doob bound is cone-independent).** `{0,…,4}^2`, `2` steps, payoff
`1_{max_t max_j X^j_t ≥ R}`, no options:

    R    analytic d/R    primal (mixed cone)   primal (componentwise)   long-only hedge
    3    0.6666666667    0.6666666667          0.6666666667             0.6666666667
    4    0.5             0.5                   0.4999999999             0.5

Both primals and the pathwise hedge attain `d/R`: §5.5's claim that the barrier device and its
sharpness survive for every `K` in the range (5.1).

## 9. Honest scope audit

| item | status | new vs. attempts 1–3 / [GTT]/[NS]/[HR]/[FK] |
|---|---|---|
| Lemma 2.3 (`dom φ* ⊆ −K*` characterization; linear growth; `W1`-closedness) | PROVEN | routine cone restatement of attempt 3's Lemma 2.3 |
| Lemma 3.1 (`K*` = the supermartingale portfolios) | PROVEN (three lines) | **new as a stated lemma**; the organizing fact of the round |
| §3 structural diagnosis (what attempt 3's Thm 4.2 and GTT's Cramér–Wold each used) | — | **new**; reframing, not a theorem |
| Lemma 4.2 ((T1)–(T2) for both cone-adapted classes) | PROVEN | **new** |
| **Theorem 4.3 (`K*`-worst-of puts identify for every pointed `K`)** | PROVEN | **new**; reduces to attempt 3's Thm 4.2 by a linear change of variables, whose availability *is* pointedness |
| **Theorem 4.4 (directional puts identify ⟺ `dim K ≤ 1`)** | PROVEN | **new**, both directions; the counterexample generalizes attempt 3's Prop. 3.1 from `R^d_+` to an arbitrary cone |
| Remark 4.5 (the failure is a pure tail phenomenon) | PROVEN | cone version of attempt 3's Prop. 3.2 |
| Proposition 4.6 (non-pointed: no class identifies; `S`-tightness and attainment fail) | PROVEN | **new**; (ii) transplants attempt 1's Example 3.1 into a lineality direction |
| **Theorem 4.7 (the trichotomy)** | PROVEN | **new; the round's core**; answers attempt 3's §11 item 1 completely |
| Remark 4.8 (the extra power = spread options on `z_i − z_j`) | PROVEN + NUMERICAL (5 digits) | **new**; locates *why* case (c) needs rainbow quotes |
| §5.1 (tightness/closedness/first duality cone-generic on `{0} ⊆ K ⊆ R^d_+`) | PROVEN-modulo ([GTT, Thm A.1], Fenchel–Moreau) | audit of attempt 3's claim: **confirmed**, with the bipolar step made explicit |
| Proposition 5.1 (`K`-Strassen) | PROVEN-modulo (Sion; Kantorovich duality) | audit: **confirmed cone-generic**, as attempt 3's Rmk 5.4 predicted |
| **Proposition 5.3 (`𝒜ˢ_K` = `K*`-valued strategies)** | PROVEN | **new**; unifies "long-only per asset" (`K=R^d_+`) with "unconstrained" (`K={0}`); the `K`-valued-compensator step is made rigorous via `⟨z,A⟩` |
| Proposition 5.4 / Lemma 5.5 (FK penalty `δ_{K*∩[−n,n]^d}`; mixed Doob–Meyer split) | PROVEN-modulo ([FK], with verification-2's caveat) | audit: **confirmed**; the product-cone penalty is one-sided ⊕ two-sided |
| §5.5 (`d`-barrier Doob bound and its sharpness are cone-independent) | PROVEN | audit: **confirmed** on the range (5.1) |
| **Proposition 5.6 (the killing device is NOT cone-generic; works iff `K = R^d_+`)** | PROVEN | **new, and it corrects attempt 3's closing claim** |
| **Theorem 6.1 (collapse) + Corollary 6.2 (full package for the product cone)** | PROVEN / PROVEN-modulo (attempt 3's theorems) | **new**; the SPX/VIX case, settled |
| **Theorem 6.3 (collapse ⟺ `K` is a coordinate face)** | PROVEN | **new**; makes the scope of Theorem 6.1 sharp |
| Corollary 6.2(i) (**mixed Kellerer theorem**) | PROVEN-modulo | **new**; [HR] is the martingale case, attempt 3's Cor. 6.3 the supermartingale case |
| **Lemma 7.1 + Def. 7.2 + Prop. 7.3 (free martingale-block normalization; `Λ^T_mix`)** | PROVEN | **new device** |
| **Lemma 7.4 (partial killing)** | PROVEN | **new device** |
| Lemma 7.5, Theorem 7.6 (unconstrained mixed duality, bounded and mixed-affine-tail costs) | PROVEN-modulo ([FK]; [GTT §5]) | **new**; the layer the collapse route cannot reach |
| Theorem 7.7 (independent proof of the mixed semi-static duality) | PROVEN-modulo | **new**; cross-check of Corollary 6.2(iii) |
| M1–M7 | NUMERICAL | supporting; M2 and M3b carry independent content |

**Imported wholesale, each flagged at point of use:** attempt 3's Theorem 4.2 (inside Theorem
4.3) and its Theorems 8.2/8.4/8.5 and Corollaries 6.3/6.4 (inside Corollary 6.2); Jakubowski's
`S`-tightness criterion in [GTT, Thm A.1]'s supermartingale form; [GTT, Thm A.2] (dual of `M`);
Fenchel–Moreau; [FK]'s constrained optional decomposition (Ex. 2.3 + Prop. 4.1, with attempt 3
verification 2's precision caveat); [GTT §§5.4.2, 5.5] and [DS, Lem. 3.5–3.6]; Sion's minimax
theorem (with verification 1's topology fix); Kantorovich duality (Villani, Thm 5.10); Doob's
maximal and optional-sampling theorems; Cramér–Wold; the bipolar theorem.

**Residual soft spots, stated plainly.**
1. Everything inherits attempts 1–3's standing "measure-theoretic hygiene" from [GTT §5]
   (measurable `ε`-optimal selections, replacing [FK]'s `P_S` by all of `P̂`, the aggregation
   issue [GTT, Rmk 2.4] flags for `D2`). Not re-derived; same rigour as the source. That is why
   the labels are PROVEN-modulo.
2. §5.1 is written for `{0} ⊆ K ⊆ R^d_+`. For a general **pointed** `K ⊄ R^d_+` the
   identification theorem (§4) still applies verbatim, but two path-space inputs must be
   re-established: `S`-tightness (the coordinates are then quasimartingales, so one needs
   Jakubowski's criterion in its native form rather than [GTT, Thm A.1]'s supermartingale
   specialization) and the positive-price structure (attempt 3's Lemma 8.1(i),
   `X_t ≥ E[X_1|F_t] ≥ 0`, genuinely uses `K ⊆ R^d_+`). Not attempted.
3. Proposition 5.3(i)'s Doob–Meyer step assumes the decomposition exists in the relevant class
   (as attempt 3's Prop. 7.1(i) did); the new content — that the compensator has `K`-valued
   increments — is proved, the existence is inherited.
4. Theorem 7.6 needs `ζ` BOUNDED (part (a)) or bounded plus mixed-affine tails (part (b)), as in
   attempts 2–3; and `ξ` bounded for the whole second layer.
5. "`µ_{t_i}(x^j) = 1` for `j > p`", used in Lemma 7.1 and Theorem 6.1, needs `µ_0 = δ_1` and
   `{0,1} ⊆ T`; attempt 1's Example 3.1 already showed that dropping the time-`0` constraint is
   not cosmetic.

## 10. What remains

**Against problem 19's three items, after four rounds.**
- **(a) existence.** SETTLED for SMOT in `R^d`, any `d`, for `T_0 = T`, `S*`-usc bounded-above
  costs, no marginal regularity, and now for **every drift cone that is a coordinate face of
  `R^d_+`** — including the fully mixed SPX/VIX structure (Corollary 6.2(i)–(ii)), with the
  accompanying mixed Kellerer theorem. Still open: costs neither `S*`-usc nor bounded above.
- **(b) duality.** Both layers hold in `R^d` with a full continuum of marginals for every
  coordinate-face cone (Corollary 6.2(iii), Theorem 7.7), and the unconstrained pathwise layer
  too (Theorem 7.6). Remaining inside (b): the quasi-sure formulation; the aggregation problem;
  and the **non-face cones** below.
- **(c) uniqueness.** Untouched, here and in the literature at comparable generality.

**Newly opened, precisely stated.**
- **OPEN (this round's own residue): the second duality layer for a cone `K ⊆ R^d_+` that is
  not a coordinate face** (e.g. `K = R_+(1,1)`, an equal-carry constraint, or a basket-level
  short-sale ban). Everything up to and including the first duality `P_K = D1_K` is in place
  (§5.1 + Theorem 4.7 + Proposition 5.1), and so is the hedge class (`𝒜ˢ_K` = `K*`-valued,
  Proposition 5.3). What is missing is a substitute for the killing device: one needs, given
  `P ∈ 𝒮_K⁺` and `R`, a `K`-supermartingale modification with bounded paths that loses `O(1/R)`
  in the objective. Killing (`Y = X1_{t<τ}`) requires `X_τ ∈ K` (Proposition 5.6); stopping
  (`Y = X^τ`) preserves `𝒮_K⁺` but leaves the jump overshoot unbounded; partial killing (Lemma
  7.4) needs a coordinate block, which non-face cones lack. **The LP evidence (M3b) says the
  theorem is true**: `D3ˢ_{K*} = P_K` to all printed digits on the discrete instrument. The
  device that would settle it is a "`K`-shaving" operation — subtract an adapted `K`-valued
  nondecreasing process driving the path into a bounded set — which is available iff the state
  cone is `K`-absorbing, and that is exactly what fails for `K = R_+(1,1)` with state space
  `R^2_+`. This looks like the sharpest remaining sub-question in the cone direction.
- **OPEN: general pointed `K ⊄ R^d_+`** (§9 soft spot 2) — a tightness and state-space question,
  not an order question, since §4 already covers the identification.

**Recommended next-round targets, in order of expected value.**
1. **General `T` with right-isolated points** (attempt 1's Rmk 5.4; attempt 3's Rmk 6.5(i) closed
   only the `T = [0,1]` half, for martingales and supermartingales alike). Unchanged in priority
   by this round, and now the oldest unclosed item in the queue.
2. **The non-face cone gap above** — narrow, concrete, with numerical evidence pointing at a
   positive answer.
3. **Attempt 2's Remark 5.5** (are bounded static portfolios enough?) — Lemma 7.1 settles the
   *martingale-block* half of it for free, which is new information about that question: the
   obstruction lives entirely in the supermartingale block.
4. Unbounded / non-`S*`-usc costs ([BDN]'s family); then uniqueness.

**Meta-lessons worth carrying forward.** (i) Attempt 3's closing self-assessment ("every piece is
written cone-generically except Theorem 4.2") was mostly right and slightly wrong, and the wrong
part was not where anyone was looking: the identification theorem it flagged turned out to be the
*easiest* piece to generalize (Theorem 4.3 is a change of basis), while a device it did not flag
— the killing lemma — is the one that genuinely fails, for a reason (the killing jump must point
into the cone) that is invisible unless the cone condition is written out. The round's useful
habit was to *verify* the source's own genericity claim item by item rather than inherit it; two
of seven items came back different from advertised, one in a good direction (Prop. 5.3) and one
in a bad one (Prop. 5.6). (ii) The right answer to "prove the mixed case" turned out to be
"notice that the constrained mixed case is not a new case at all" (Theorem 6.1) — after which the
value of the round is concentrated in the *sharp converse* (Theorem 6.3), which says precisely
when that shortcut is unavailable. A result that dissolves its own problem is only worth as much
as the boundary it draws around the dissolution.

**Relation to this research program's applied thread:** none direct (this is the theory ledger).
The transferable statements are Remark 6.4(a)–(c) and Remark 4.9: multi-asset robust pricing
under one-sided frictions is `K*`-constrained semi-static superhedging; the marginal data that
makes such a problem well posed is rainbow-on-`K*`-portfolios rather than basket; and — the one
genuinely surprising item — imposing the martingale property on a coordinate whose vanilla curve
is already quoted adds nothing to the model class.

---

## References (primary, as read or re-read this round)

- G. Guo, X. Tan, N. Touzi, *Tightness and duality of martingale transport on the Skorokhod
  space*, SPA 127(3), 2017 (arXiv:1507.01125). **[GTT]** — re-consulted through attempts 2–3's
  line-referenced reading of the arXiv source `MT21.tex`.
- H. Föllmer, D. Kramkov, *Optional decompositions under constraints*, PTRF 109, 1–25, 1997.
  **[FK]** — Example 2.3 + Proposition 4.1; the support-function form used here is
  `δ_{K*∩[−n,n]^d}`, with attempt 3 verification 2's precision caveat (Ex. 2.3 is literally
  scalar; the convex-body/`R^d` instantiation is the same step [GTT §5.4.1] already relies on).
- M. Nutz, F. Stebegg, *Canonical supermartingale couplings*, Ann. Probab. 46(6), 2018
  (arXiv:1609.02867). **[NS]** — one-period, on `R`, `K = R_+`.
- E. Bayraktar, S. Deng, D. Norgilas, *Supermartingale Brenier's theorem with full-marginals
  constraint*, Frontiers of Mathematical Finance, 2023 (arXiv:2212.14174). **[BDN]** — `d = 1`.
- F. Hirsch, B. Roynette, *On `R^d`-valued peacocks*, ESAIM P&S 17, 2013, 444–454. **[HR]** —
  the martingale (`K = {0}`) Kellerer theorem in `R^d`; Corollary 6.2(i) is its mixed-cone
  counterpart.
- I. Pinelis, *Convex cones of generalized multiply monotone functions and the dual cones*,
  Banach J. Math. Anal. 10(4), 2016 (arXiv:1501.06599) — the closest classical relative of §4:
  one-dimensional, and about dual cones rather than determining subclasses.
- Y. Dolinsky, H. M. Soner, *Martingale optimal transport and robust hedging in continuous
  time*, PTRF 160, 2014. **[DS]**.
- A. Jakubowski, *A non-Skorokhod topology on the Skorokhod space*, EJP 2, 1997.
- C. Villani, *Optimal Transport: Old and New*, Thm 5.10 (Kantorovich duality), Thm 6.9 (`W1`).
- M. Sion, *On general minimax theorems*, Pacific J. Math. 8, 1958.
- R. T. Rockafellar, *Convex Analysis*, §§13–14 (support functions, bipolar theorem, dual cones).
- J. Guyon, *The joint S&P 500/VIX smile calibration puzzle solved* (SSRN 3397382; F&S 2024);
  J. Guyon, F. Bourgey (SSRN 4315084) — the SPX/VIX motivation; both impose the martingale
  property on every coordinate.
- Attempts 1–3 of this thread and their six verification reports:
  `notes/problem19_mot_duality/attempt{1,2,3}_*.md`, `attempt{1,2,3}_verification{1,2}.md`.
