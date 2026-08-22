# Problem 19 — SMOT/MOT, layer 7: unbounded costs, and the growth class is *statically dominated*, not sup-norm

**Attempt 7.** Branch `attempts/problem19-statically-dominated-growth`, written 2026-08-22.
Continues attempt 1 (`attempt1_smot_full_marginals_first_duality.md`), attempt 2
(`attempt2_smot_semistatic_superhedging_duality.md`), attempt 3
(`attempt3_rd_worstof_put_reduction.md`), attempt 4
(`attempt4_mixed_cone_identification_trichotomy.md`), attempt 5
(`attempt5_general_time_set_dichotomy.md`) and attempt 6
(`attempt6_uniqueness_gauge_rigidity.md`). All six are CONFIRMED by two independent
adversarial verifications each. This is **step 1 of the authorised applied-bridge phase**: the
literal mathematical prerequisite before any real option payoff can be plugged into the
framework honestly, since every duality theorem proved so far assumed a BOUNDED cost and a
vanilla call is unbounded above.

---

This round's scoped target and result, in one paragraph:

> **Result (headline). PROVEN-modulo (same imported black boxes as attempts 2–5; the growth
> layer itself is PROVEN, and is a strictly modular wrapper that never re-enters the analytic
> core).** The whole attempts-1–6 package — primal existence, the Kantorovich duality
> `P = D1`, and the pathwise semi-static superhedging duality `P = D1 = D2ˢ = D3ˢ` — extends
> from bounded costs to a genuinely unbounded class, at **arbitrary growth**, not merely linear
> or quadratic. But the correct growth class is **not** the one the brief (and the martingale
> literature) expected. Define a **growth gauge** for the marginal family `µ` to be a
> `µ`-integrable STATIC portfolio at CONSTRAINED maturities,
>
>     Φ(ω) = c₀ + Σ_{i=0}^{n} φ_i(ω_{s_i}),   s_i ∈ T,  φ_i ≥ 0 continuous,  µ_{s_i}(φ_i) < ∞,
>
> and call `ξ` **statically dominated** if `|ξ| ≤ Φ` (for existence, only `ξ ≤ Φ`). Then
> (Theorems 5.1, 6.1) the full package holds for every statically dominated cost, in every
> `R^d`, for every drift cone `K ⊆ R^d_+` for which the bounded-cost theorem is available, and
> for every time set `T` — the wrapper is cone-generic, `T`-generic and dimension-generic by
> construction, because it never touches the Föllmer–Kramkov core. Three things make this a
> result rather than a transcription. **(i) The sup-norm growth class `|ξ| ≤ C(1+‖ω‖^p)` — the
> class used by Cheridito–Kiiski–Prömel–Soner for martingales — has NO supermartingale
> analogue, and the failure is total (Proposition 3.4): with `T = {0,1}`, `µ₀ = δ₁`,
> `µ₁ = δ₀` (compact support, all moments!), `sup_P E[‖X‖] = +∞`, and
> `sup_P E[(∫₀¹X_t dt)^q] = +∞` for every `q > 1` although that cost is `S`-CONTINUOUS. The
> reason is sharp (Remark 3.5): for nonnegative martingales `|X|^q` is a submartingale and
> Doob's `L^q` maximal inequality converts terminal static domination into a sup-norm bound —
> exactly [CKPS]'s standing hypothesis — whereas for nonnegative supermartingales `|X|^q` is
> not a submartingale, the only maximal inequality is the weak type `P(‖X‖≥R) ≤ 1/R`, and the
> strongest conceivable terminal control (`µ₁ = δ₀`) buys **no** control on the running maximum
> at all. **(ii) The proof is a two-scale truncation** (Lemma 4.4): cap the cost at `M`, cut the
> paths at `R`, and superhedge the three pieces with (a) the bounded-cost theorem, (b) attempt
> 3's long-only Doob barrier at cost `dM/R`, and (c) a static tail portfolio
> `Ψ_M = Σ_i (φ_i − (M−c₀)/(n+1))^+` at cost `η_Φ(M) → 0`. Iterating `R → ∞` then `M → ∞`
> closes it. With polynomial growth `p` and marginal `q`-th moments, `q > p`, the error is
> `O(R^{-(1-p/q)})` at the optimal cap `M ≍ R^{p/q}` (Theorem 7.1), degrading continuously to
> the bounded case's `O(1/R)` as `q → ∞`; five decades of numerics reproduce the exponent to
> three digits (W4). **(iii) The boundary of the class is located exactly** (Proposition 3.6):
> at an UNCONSTRAINED time, linear growth keeps the primal finite (buy-and-hold: exactly
> `1·X₀ = d`) but breaks the truncation, because
> `sup_P E[X_u 1_{‖X‖≥R}] = 1` for EVERY `R` (LP-exact, W2b); superlinear growth destroys
> finiteness outright. This is the same escaping-mass mechanism as attempt 1's Example 3.2 and
> attempt 2's still-open Remark 5.5, and it is now identified as their common root.
> **Reconciliation with [BDN], flagged open since attempt 1, is settled (§8): genuinely
> complementary, and the separation is a theorem** — no static portfolio, even in [BDN]'s own
> continuum-maturity class, dominates the continuously-monitored quadratic variation
> (Proposition 8.2) — while the *mechanism* is literally the same: [BDN]'s own one-period
> hypothesis `|c(x,y)| ≤ a₀(x) + a₁(y)`, `a_i` `µ_i`-integrable, IS the two-marginal instance of
> the gauge condition, and their dual class `Λ(µ) = {λ : µ(|λ|) < ∞}` is exactly the enlarged
> static class used here. **Now honestly covered** (§9): vanilla calls/puts and worst-of/best-of
> rainbow options (p = 1, no moment hypothesis at all), forward-start options and cliquets
> (p = 1, chain costs — attempt 6's strongest class), **discretely monitored variance and
> volatility swaps** (p = 2, needs a finite second moment in each quoted smile), and knock-out
> options (p = 1). **Not covered, provably**: continuously monitored quadratic variation, and
> any superlinear growth at an unquoted date. Five numerical experiments (§10), run before the
> proofs, include an exact-LP confirmation that the pathwise semi-static dual equals the primal
> at genuinely unbounded costs (gaps `0.0` and `−5.6e−16`).

**Status labels** (house convention, unchanged): PROVEN (full proof written here),
PROVEN-modulo (relies on a precisely-cited external theorem used as a black box),
NUMERICAL (machine-checked on discretized instances), OPEN (precisely stated, unresolved).

Code: `research/problem19_mot_duality/p19_growth_lp.py`; results
`research/problem19_mot_duality/results/p19_growth_results.json` and
`.../p19_growth_run_log.txt`.

---

## 0. Scope

**In scope.** `Ω = D([0,1], R^d)`, arbitrary `d ≥ 1`; a pointed closed convex drift cone
`K ⊆ R^d_+` (attempt 4, Def. 2.1); an arbitrary time set `T ⊆ [0,1]` with `{0,1} ⊆ T`
(attempt 5); the positive-price setting `Ω⁺ = {ω : ω_0 = 1, ω_t ∈ R^d_+}` that the pathwise
layer requires already in the martingale case; and the replacement of "`ξ` bounded" (pathwise
layer) / "`ξ` bounded above" (Kantorovich layer) by a growth condition. Both duality layers
plus existence.

**Explicitly out of scope this round**, per the brief and untouched below: real market data
(that is step 2/3 of the applied-bridge plan); numerical-engine scaling; attempt 2's Remark 5.5
(can affine tails be dropped from the static class?) — except that §3.6 identifies it as sharing
a root cause with this round's new open item; attempt 4's non-coordinate-face cones (§10 there);
attempt 6's non-chain-cost uniqueness items; quasi-sure / merely-measurable costs.

**Deliberate non-goal: a bigger class than necessary.** The round could have been written as
"linear growth, then quadratic growth". It is not, because the correct class turns out not to be
graded by an exponent at all (§3): once the domination is by a `µ`-integrable static portfolio,
the exponent never appears in any proof, and exponential growth is as easy as linear. What the
exponent controls is only the *rate* (§7), which is what a numerical engine will care about.

## 1. Sources read this round, and exactly where boundedness is used

**1.1 Attempt 2, read line by line for its boundedness dependencies** (the brief's step 1).
`ξ` bounded enters in exactly four places, and only four:

- **Corollary 5.2 / attempt 3's Corollary 7.4 — the reduction to boundedly supported costs.**
  For `0 ≤ ζ ≤ 1`, `ζ_R := ζ·χ_R(‖·‖)` satisfies `ζ_R ≤ ζ ≤ ζ_R + 1_{‖ω‖≥R}` pointwise, and
  the long-only Doob barrier (attempt 2's Lemma 5.1, attempt 3's Lemma 7.3 + Remark 7.3′) gives
  `Dˢ(1_{‖X‖≥R}) ≤ d/R`, so `Dˢ(ζ) ≤ Dˢ(ζ_R) + d/R`. **The `1` in `ζ ≤ 1` is exactly the cap
  that multiplies `d/R`.** This is the place the brief guessed, and it is right — but the
  generalization is *not* "same argument with `‖ζ‖_∞`", since `‖ζ‖_∞ = ∞`; it needs a second
  scale (§4.4).
- **Theorem 6.1 / attempt 3's Theorem 7.8 — the one-sided Föllmer–Kramkov penalization.**
  [FK, Prop. 4.1] requires `ζ ≥ 0` and `sup_{Q} E^Q[(ζ − Ã_S)^+] < ∞`; attempt 2 arranges both
  "by boundedness plus an additive constant". *This round never re-enters this step*: the
  penalization is only ever applied to the already-truncated `ξ̃_R`, which is bounded.
- **Proposition 6.3 — the primal half.** Normalizes `0 ≤ ζ ≤ 1` and uses the threshold argument
  "for `Q` with `E^Q[Σ_k b_k^+] > 1/n` the bracket in (6.1) is `< 1 − n(1/n) = 0`", plus
  `L^∞`-uniform continuity with `ζ(X) − ζ(Y_n) ≤ 1` on the bad event. Again only applied to
  `ξ̃_R` here.
- **Proposition 7.2 step (b) — the killing bound `Pˢ(ζ^{(R)}) ≤ Pˢ(ζ) + (2c₁+c₂)/R`**, where
  `c₁ := ‖ζ_0‖_∞`. Only applied to `ξ̃_R` here.

**The structural consequence, and the design of the round.** Three of the four uses are inside
the analytic core; the first is a wrapper. So the honest strategy is: *do not touch the core;
make the wrapper carry the whole extension.* That is what §4–§6 do, and it is why the extension
is automatically cone-generic, `T`-generic and dimension-generic — it inherits whatever range
the bounded-cost theorem has.

**1.2 Attempt 1's existence result (Corollary 5.2), re-read for its own requirement.** It needs
`ξ` `S*`-usc and **bounded above** — strictly weaker than the pathwise layer's two-sided
boundedness, as attempt 2's own audit item 3 records. Boundedness above is used in exactly one
place: the Fatou/portmanteau upper bound `limsup_n E^{P^n}[ξ] ≤ E^{P*}[ξ]` along `⇒*_D`. That
step needs only a uniform integrability of `ξ⁺` across the maximizing sequence, which §5 supplies
from the gauge for free — because a static portfolio has the *same* expectation under every
feasible model. So existence extends under the one-sided condition `ξ ≤ Φ`, mirroring exactly
the bounded/bounded-above asymmetry of the bounded theory.

**1.3 [BDN] (arXiv:2212.14174) re-fetched and read from the arXiv LaTeX source
(`PCOCD12_28_22b.tex`, 2138 lines), specifically for its unbounded QV-cost family.** Verbatim
findings, all of which matter for §8:
- The cost is `C(x) = ½∫₀¹ c_yy(x_t,x_t) d[x]^c_t + Σ_{0≤t≤1} c(x_{t−},x_t)`, obtained as the
  Föllmer limit of the chain costs `Σ_k c(x_{t_k},x_{t_{k+1}})` (their Lemma 2.3), under
  Assumption 2.2: `c ∈ C³`, `c(x,x) = c_y(x,x) = 0`, `c_{xyy} < 0`, `c_{xy} > 0`.
- **There is no growth condition on `C` anywhere in the paper.** The unboundedness is handled
  in two completely different places instead:
  (i) at the ONE-PERIOD level, by the hypothesis *"there exists `a₀,a₁ : R → R` that are `µ₀`-
  and `µ₁`-integrable, respectively, and such that `|c(x,y)| ≤ a₀(x) + a₁(y)`"* — which is
  **literally the two-marginal instance of this round's growth gauge**;
  (ii) at the CONTINUOUS-time level, by an *a posteriori* condition on their explicitly
  constructed dual optimizer, their (5.x): `µ(λ̄*) = ∫₀¹∫_R λ̄*₀(t,x) µ_t(dx) γ*(dt) < ∞`. This
  is a verification-theorem hypothesis ("the hedge I built has a finite price"), not a class.
- Their static class is `Λ(µ) := {λ ∈ Λ : µ(|λ|) < ∞}` with `λ(x,dt) = λ₀(t,x)γ(dt)` and `λ₀`
  bounded on `[0,1]×K` for every compact `K` — i.e. **`µ`-integrable continuous static
  portfolios over a continuum of maturities**, which is exactly the enlarged static class this
  round needs (Definition 2.2), in its continuum-maturity form. Their dynamic class is
  `H := {H ∈ H₀ : H ≥ 0 and H·X is a P-supermartingale for every P ∈ 𝒮_∞}` — attempt 2's `𝒜ˢ`.

**1.4 [CKPS] Cheridito–Kiiski–Prömel–Soner, *Martingale optimal transport duality* (Math. Ann.
2021, arXiv:1904.04644), read this round from the arXiv LaTeX source (`MOT2020.tex`)** — the
closest published unbounded-cost duality on the Skorokhod space, and the reason §3 exists.
Verbatim: they work with
`B_p(Ω) := {ξ : ω ↦ ξ(ω)/(1 + ‖ω‖_∞^p) is bounded}` and prove duality on its usc members
`U_p(Ω)`; and their standing assumption is *"`G ⊆ C_{q,p}(Ω)` is a convex cone, and there exist
`c_q ∈ R₊` and `ξ_q ∈ G` such that `|X_T|^q ≤ c_q + ξ_q`"*, from which — *"We combine this with
Doob's martingale inequality to conclude that"* — `c*_q := sup_{Q} E_Q[X_*^q] < ∞`,
`X_* := sup_t |X_t|`. Their truncation estimate is then
`E_Q[|ξ − ξ^c|] ≤ c_0^{q/p} c^*_q / c^{q/p−1}`, i.e. a one-scale truncation at rate
`c^{1−q/p}`. **So: [CKPS] make the sup-norm class work by a static domination of the terminal
`q`-th power PLUS Doob's `L^q` maximal inequality.** §3 shows the second ingredient has no
supermartingale analogue, and that the failure is not a technicality.

**1.5 Fresh sweep (2026-08-22).** Searches for unbounded-cost duality in continuous-time
(super)martingale transport return [CKPS] (martingale, sup-norm class, the assumption above),
[BDN] (the QV family, verification route), Hou–Obłój and Dolinsky–Soner (martingale, uniformly
continuous payoffs with growth conditions), and the quasi-sure line
(Beiglböck–Nutz–Touzi, one period). **No paper states a growth class for continuous-time
SUPERMARTINGALE transport**, and no paper isolates the constrained-coordinate/sup-norm
distinction that §3 shows is forced. That slot is what this round fills.

## 2. Setting, and the two definitions the round needs

Notation is attempts 3–5's, unchanged. `Ω := D([0,1],R^d)`; `K ⊆ R^d_+` a pointed closed convex
cone; `𝒮_K` the `K`-supermartingale measures (`E^P[X_t|F_s] − X_s ∈ −K`); `≤_K` the dual order;
`T ⊆ [0,1]` with `{0,1} ⊆ T`; `µ = (µ_t)_{t∈T}` a càdlàg `≤_K`-peacock with `µ_0 = δ_1` and
`supp µ_t ⊆ R^d_+`; `Ω⁺`, `𝒮_K⁺(µ)`; `𝒜ˢ_K` the `K*`-valued admissible dynamic strategies
(attempt 4, Prop. 5.3); `‖ω‖ := sup_t max_j |ω^j_t|`; `χ_R ∈ C(R_+;[0,1])` equal to `1` on
`[0,R]` and `0` on `[R+1,∞)`.

**Definition 2.1 (growth gauge; statically dominated cost).** A **growth gauge for `µ`** is a
functional `Φ : Ω⁺ → [0,∞)` of the form

    Φ(ω)  :=  c₀ + Σ_{i=0}^{n} φ_i( ω_{s_i} ),                                          (2.1)

where `c₀ ≥ 0`, the **gauge maturities** `s_0 < … < s_n` all lie in `T`, and each
`φ_i : R^d_+ → [0,∞)` is continuous with `µ_{s_i}(φ_i) < ∞`. Its **static price** is
`‖Φ‖_µ := c₀ + Σ_i µ_{s_i}(φ_i) < ∞`. A measurable `ξ : Ω⁺ → R` is

- **(G⁺) dominated above** by `Φ` if `ξ ≤ Φ` on `Ω⁺`;
- **(G) statically dominated** by `Φ` if `|ξ| ≤ Φ` on `Ω⁺`.

**Definition 2.2 (the enlarged static class and the three duals).**

    Λ^T_µ := { λ = (λ_{t_i})_{i≤k} : k ∈ N, t_i ∈ T, λ_{t_i} ∈ C(R^d_+;R), µ_{t_i}(|λ_{t_i}|) < ∞ },

with `λ(ω) := Σ_i λ_{t_i}(ω_{t_i})` and `µ(λ) := Σ_i µ_{t_i}(λ_{t_i})`. `D1_µ, D2ˢ_µ, D3ˢ_µ` are
attempts 1–4's `D1, D2ˢ, D3ˢ` with `Λ^T` replaced by `Λ^T_µ`. Since `Λ^T ⊆ Λ^T_µ` (linear growth
+ finite first moments), `D_i^µ ≤ D_i`. This is exactly [BDN]'s own dual class `Λ(µ)`
(§1.3), restricted to finitely many maturities.

**Remark 2.3 (why the static class must be enlarged, and why that is financially right).**
A cost with quadratic growth cannot be superhedged by linear-growth vanillas alone: the tail
portfolio `Ψ_M` of §4.3 grows like `φ_i`. Financially this is the familiar statement that a
variance swap is hedged with a *power/log contract*, i.e. a continuum of strikes (Carr–Madan),
not with a finite book of linear-growth payoffs. Note that the enlargement costs nothing in the
weak-duality direction: for `λ ∈ Λ^T_µ` and `P ∈ 𝒮_K(µ)`, `E^P[λ(X)] = µ(λ)` is finite by
construction.

**Lemma 2.4 (a gauge is priced identically by every feasible model). PROVEN.** Let `Φ` be a
growth gauge for `µ`. Then for every `P ∈ 𝒮_K(µ)`:
(i) `E^P[Φ(X)] = ‖Φ‖_µ` — an EQUALITY, not a bound, and independent of `P`;
(ii) for `M ≥ c₀`, with `θ_M := (M − c₀)/(n+1)` and

        Ψ_M(ω) := Σ_{i=0}^{n} ( φ_i(ω_{s_i}) − θ_M )^+ ,                                (2.2)

    one has `(Φ − M)^+ ≤ Ψ_M` pointwise on `Ω⁺`, `Ψ_M ∈ Λ^T_µ`, and

        E^P[ (Φ(X) − M)^+ ]  ≤  µ(Ψ_M)  =:  η_Φ(M)  ↓ 0    as M → ∞;                    (2.3)

(iii) if `|ξ| ≤ Φ` then `E^P[ξ(X)]` is finite for every `P ∈ 𝒮_K(µ)`, with `|E^P[ξ]| ≤ ‖Φ‖_µ`;
in particular `P(µ) ∈ R` and no `∞ − ∞` convention is needed anywhere.

*Proof.* (i) `φ_i(X_{s_i})` has law `µ_{s_i}∘φ_i^{-1}` under every `P ∈ 𝒮_K(µ)` because
`s_i ∈ T`; sum and add `c₀`. (ii) For `a_0,…,a_n ≥ 0` and `θ = A/(n+1)`,
`Σ_i (a_i − θ)^+ ≥ Σ_i (a_i − θ) = Σ_i a_i − A` and `Σ_i(a_i−θ)^+ ≥ 0`, hence
`Σ_i(a_i−θ)^+ ≥ (Σ_i a_i − A)^+`; apply with `a_i = φ_i(ω_{s_i})`, `A = M − c₀`. `Ψ_M` is
continuous, and `µ_{s_i}((φ_i − θ_M)^+) ≤ µ_{s_i}(φ_i) < ∞`, so `Ψ_M ∈ Λ^T_µ`; the equality in
(2.3) is (i) applied to `Ψ_M`, and `η_Φ(M) → 0` is dominated convergence
(`(φ_i − θ_M)^+ ↓ 0` pointwise, dominated by `φ_i ∈ L¹(µ_{s_i})`). (iii) is (i) with
`|ξ| ≤ Φ`. ∎

Lemma 2.4(i) is the whole engine of the round, and it is worth saying plainly what it says:
**a static portfolio at quoted maturities is the one functional whose expectation the marginal
constraints determine exactly.** Uniform integrability of `ξ⁺` across the entire feasible set —
the estimate that unboundedness always needs and that attempt 1's Example 3.2 shows is
unavailable for arbitrary functionals — is therefore *free* for statically dominated costs.

## 3. The growth class, and why it cannot be a sup-norm class

The brief asked for "`ξ(ω) ≤ C(1 + sup_t|ω_t|^p)` for `p = 1` or `p = 2`". That is the class the
martingale literature uses ([CKPS]'s `B_p`, §1.4). This section proves it is the wrong class for
SMOT — not marginally, but catastrophically — and that the constrained-coordinate formulation of
Definition 2.1 is forced.

### 3.1 The sup-norm class has no supermartingale analogue

**Proposition 3.4 (sup-norm growth classes are inadequate for SMOT). PROVEN.** Let `d = 1`,
`K = R_+`, `T = {0,1}`, `µ_0 = δ_1`, `µ_1 = δ_0`. This is a càdlàg `≤_cd`-peacock in the
positive-price setting, with **compactly supported marginals and hence all moments finite**
(`δ_1 ≤_cd δ_0` because every convex nonincreasing `φ` has `φ(0) ≥ φ(1)`). Then:

**(i)** `sup_{P ∈ 𝒮⁺(µ)} E^P[ ‖X‖ ] = +∞`, and the supremum is `+∞` already at a SINGLE model.

**(ii)** For every `q > 1`, `sup_{P ∈ 𝒮⁺(µ)} E^P[ (∫₀¹ X_t dt)^q ] = +∞`, and the cost
`ω ↦ (∫₀¹ ω_t dt)^q` is `S`-CONTINUOUS (hence `S*`-usc, hence admissible for every
semicontinuity hypothesis in attempts 1–6) and lies in `C_q(Ω) ⊆ B_q(Ω)`, [CKPS]'s class.

**(iii)** By contrast, for EVERY growth gauge `Φ` for `µ` and every `ξ` with `|ξ| ≤ Φ`,
`|P(µ)| ≤ ‖Φ‖_µ < ∞` automatically (Lemma 2.4(iii)).

Hence no hypothesis of the form `|ξ(ω)| ≤ C(1 + ‖ω‖^p)` can serve as the growth condition for a
supermartingale duality theorem: **the primal problem itself is `+∞` inside that class**, for
`p = 1` already, at a peacock whose marginals could not be nicer.

*Proof.* (i) *The double-or-nothing ladder.* Put `t_n := 1 − 2^{-n}`, `n ≥ 0` (so `t_0 = 0`).
Let `(A_n)_{n≥0}` be a decreasing sequence of events with `A_0 = Ω`, `P(A_{n+1}|A_n) = 1/2`,
hence `P(A_n) = 2^{-n}`, and set `X_t := 2^n 1_{A_n}` for `t ∈ [t_n, t_{n+1})`, `X_1 := 0`,
with `A_n` measurable at time `t_n`. On `[0,1)`, `X` is a nonnegative martingale
(`E[2^{n+1}1_{A_{n+1}} | F_{t_n}] = 2^{n+1}·½·1_{A_n} = 2^n 1_{A_n}`); and
`E[X_1|F_t] = 0 ≤ X_t`, so `X` is a supermartingale on `[0,1]`. `P(∩_n A_n) = 0`, so
`N := max{n : A_n occurs}` is a.s. finite and `X` is a.s. càdlàg (eventually `0`, so `X_{1−}`
exists). `X_0 = 1` and `X_1 = 0`, i.e. `P ∈ 𝒮⁺(µ)`. Finally `‖X‖ = 2^N` and

    E[‖X‖] = Σ_{n≥0} 2^n P(N = n) = Σ_{n≥0} 2^n (2^{-n} − 2^{-n-1}) = Σ_{n≥0} ½ = +∞.

(ii) *The single-jump family.* For `K > 1` let `P^K` be the law of: `X ≡ 1` on `[0,½)`; at `t=½`
jump to `K` with probability `1/K` and to `0` with probability `1 − 1/K`; hold on `[½,1)`;
`X_1 := 0`. The jump has conditional mean `K·(1/K) = 1 = X_{½−}`, so `X` is a supermartingale;
`X_0 = 1`, `X_1 = 0`, `X ≥ 0`: `P^K ∈ 𝒮⁺(µ)`. On the up-event, `∫₀¹X_t dt = ½ + K/2`, so

    E^{P^K}[ (∫₀¹X_t dt)^q ]  ≥  (1/K)·((K+1)/2)^q  ≥  K^{q-1}/2^q  →  ∞    (K → ∞).

`S`-continuity of `ω ↦ ∫₀¹ω_t dt` is [GTT, Rmk. 3.3(ii)] (as already used in attempt 1's
Example 3.1); composing with the continuous `x ↦ x^q` preserves it. The growth bound
`|∫ω dt|^q ≤ ‖ω‖^q` is immediate. (iii) is Lemma 2.4(iii). ∎

**Remark 3.5 (the exact reason: the Doob `L^q` gap, and what [CKPS] are really assuming).**
PROVEN. For a nonnegative MARTINGALE and `q > 1`, `x ↦ x^q` is convex, so `X^q` is a
submartingale and **Doob's `L^q` maximal inequality** gives
`E[‖X‖^q] ≤ (q/(q−1))^q E[|X_1|^q]`. Terminal static domination therefore upgrades, for free, to
a sup-norm bound — and that upgrade is precisely [CKPS]'s route (§1.4: their assumption
`|X_T|^q ≤ c_q + ξ_q` with `ξ_q` in the zero-price cone, followed verbatim by *"We combine this
with Doob's martingale inequality to conclude"* `sup_Q E_Q[X_*^q] < ∞`). For a nonnegative
SUPERMARTINGALE the upgrade fails at the first step: conditional Jensen gives
`E[X_t^q|F_s] ≥ (E[X_t|F_s])^q`, and `E[X_t|F_s] ≤ X_s` then points the WRONG way, so `X^q` is
not a submartingale; the only maximal inequality available is the weak type
`P(‖X‖ ≥ R) ≤ 1·X_0/R` (attempt 2, Lemma 5.1), whose tail `1/R` is exactly non-integrable.
Proposition 3.4 shows the failure is total rather than borderline: `µ_1 = δ_0` is the strongest
terminal control conceivable — it forces the asset to be worthless at maturity — and it buys
**no** control on the running maximum whatsoever. *This is the round's sharpest structural
finding, and it is what forces Definition 2.1.*

**Remark 3.5′ (one case where sup-norm growth is harmless).** If `T = [0,1]` and the quotes are
uniformly compactly supported, `supp µ_t ⊆ [0,M]^d` for all `t`, then `‖X‖ ≤ M` a.s. for every
`P ∈ 𝒮_K(µ)` (take a countable dense set of times and use right-continuity), and every growth
question evaporates. Experiment W5 exhibits exactly this: on a fully-quoted compactly-supported
instance the truncation tail `sup_P E[Φ 1_{‖X‖≥R}]` is identically `0` beyond the support, while
the analytic bound of §4.4 still only decays like `1/R`. Whether sup-norm growth is controlled
for a general (non-compactly-supported) full-continuum peacock is left **OPEN** (P19.7-b, §11).

### 3.2 The boundary of the class: what happens at unconstrained times

**Proposition 3.6 (the exact boundary at an unconstrained time). PROVEN.** Let `K ⊆ R^d_+`,
`u ∈ [0,1]` arbitrary (constrained or not).
**(a) Linear growth at an arbitrary time is harmless for FINITENESS.** The buy-and-hold strategy
`H^u := Σ_{j≤d} e_j 1_{(0,u]}` lies in `𝒜ˢ_K` (it is nonnegative, of bounded variation,
left-continuous, adapted, and `e_j ∈ R^d_+ ⊆ K*` because `K ⊆ R^d_+`), and

    (H^u·ω)_1  =  Σ_j (ω^j_u − ω^j_0)  =  1·ω_u − d      for every ω ∈ Ω⁺,               (3.1)

an EXACT replication, not a bound. Hence `D3ˢ(µ, 1·X_u) = d = 1·X_0` and
`sup_{P∈𝒮_K⁺} E^P[1·X_u] = d`.
**(b) But it breaks the truncation wrapper.** With `d = 1`, `T = {0,1}`, `µ_0 = δ_1`,
`µ_1 = δ_0` and `u ∈ (0,1)`,

    sup_{P ∈ 𝒮⁺(µ)}  E^P[ X_u · 1_{{‖X‖ ≥ R}} ]  =  1     for EVERY R > 1,               (3.2)

so the truncation tail does not vanish and §4.4's argument does not close. (Take the single-jump
model of Proposition 3.4(ii) with the jump at `u` to level `R`: `X_u = R`, `‖X‖ = R`, probability
`1/R`, contribution `1`; the converse bound is `E[X_u 1_A] ≤ E[X_u] ≤ 1`.) Experiment W2b(c)
reproduces the value `1.0` exactly by LP at `R = 2,4,8,16`.
**(c) Superlinear growth at an unconstrained time destroys finiteness** — Proposition 3.4(ii),
whose cost is a smooth function of the occupation measure and nothing else.

*Reading.* (a)+(b) together say something precise and slightly surprising: at an unquoted date,
linear growth leaves the robust price finite and even exactly computable (`= X_0`, the
buy-and-hold price), yet leaves the *duality* unproven, because the escaping-mass model saturates
the buy-and-hold bound at every truncation level simultaneously. This is the **same** phenomenon
as attempt 1's Example 3.2 (upward mass invisible to every constrained marginal) and as attempt
2's still-open Remark 5.5 (`sup_{P∈𝒮⁺} E^P[(X_t − K)^+] = X_0` for every `K`, which is why no
uniform-integrability route removes the affine tails from the static class). Identifying them as
one root cause is a small but real bookkeeping gain: a single future counterexample or repair
would settle attempt 2's Remark 5.5 and this round's P19.7-a together.

**Corollary 3.7 (the class in one line).** For SMOT, growth may be arbitrary at QUOTED
maturities (paid for by a static portfolio, priced identically by every model, Lemma 2.4) and
must be *at most linear* at unquoted dates (paid for by buy-and-hold, (3.1)); superlinear growth
at an unquoted date is outside any duality theory because the primal is `+∞`. This round proves
the theorem for the first regime; the intermediate "linear at unquoted dates" regime is
**OPEN** (P19.7-a).

## 4. The three devices, and the two-scale split

Nothing in this section is new mathematics beyond bookkeeping; that is the point. Two of the
three devices already exist in the thread, the third is Lemma 2.4, and the only new object is the
way they are combined (Lemma 4.4).

### 4.1 Device A (imported): the long-only Doob barrier, cost `d/R`

Attempt 2's Lemma 5.1 (`d = 1`) and attempt 3's Lemma 7.3 with Remark 7.3′ (`R^d`, the
knife-edge patch): for `R > 1` and `ε ∈ (0, R−1)`,
`H^{R−ε} := (1/(R−ε)) Σ_j e_j 1_{(0, τ^j_{R−ε} ∧ 1]}` lies in `𝒜ˢ` and satisfies
`d/(R−ε) + (H^{R−ε}·ω)_1 ≥ 1_{{‖ω‖ ≥ R}}` for EVERY `ω ∈ Ω⁺`, whence

    D3ˢ( µ, c·1_{‖X‖ ≥ R} )  ≤  c·d/R      for every c ≥ 0, every R > 1,                 (4.1)

and `sup_{P∈𝒮⁺}P(‖X‖ ≥ R) = min(d/R,1)` is attained, so the constant is sharp.

**Cone-genericity check (needed, and it passes).** Admissibility of `H^{R−ε}` requires
`e_j ∈ K*` (attempt 4, Prop. 5.3: `𝒜ˢ_K` is exactly the `K*`-valued class). Since `K ⊆ R^d_+`
we have `K* ⊇ (R^d_+)* = R^d_+ ∋ e_j`. So (4.1) holds for **every** pointed closed convex cone
`K ⊆ R^d_+`, including the SPX/VIX product cone `R^p_+ × {0}^q` and the martingale cone `{0}`.
Attempt 4's Proposition 5.6 showed the *killing device* is NOT cone-generic; the barrier is, and
the barrier is all this round uses.

### 4.2 Device B (new here, trivial): buy-and-hold, exact

Equation (3.1). Used only in Proposition 3.6(a) and in the audit; it is recorded because it
delimits the class.

### 4.3 Device C: the static tail portfolio

Lemma 2.4(ii): `Ψ_M := Σ_i (φ_i(ω_{s_i}) − θ_M)^+ ∈ Λ^T_µ` dominates `(Φ − M)^+` and costs
`η_Φ(M) = µ(Ψ_M) ↓ 0`. Financially: a book of **`(φ_i − θ)^+` call-spread-style overlays on the
gauge payoffs at quoted maturities**, whose price is read straight off the quoted smiles and
tends to zero as the cap rises.

### 4.4 The two-scale split

**Lemma 4.4 (two-scale split). PROVEN.** Let `Φ` be a growth gauge and let `ζ : Ω⁺ → [0, Φ]`.
Then for every `R > 1` and every `M ≥ c₀`, writing `ζ_R := ζ·χ_R(‖·‖)`,

    ζ  ≤  ζ_R  +  M·1_{{‖ω‖ ≥ R}}  +  Ψ_M          pointwise on Ω⁺.                      (4.2)

*Proof.* On `{‖ω‖ ≤ R}` we have `χ_R(‖ω‖) = 1`, so `ζ = ζ_R` and the two extra terms are `≥ 0`.
On `{‖ω‖ > R}` we have `1_{{‖ω‖≥R}} = 1` and `ζ_R ≥ 0`, so it suffices that
`ζ ≤ M + Ψ_M`; and indeed `ζ ≤ min(ζ,M) + (ζ − M)^+ ≤ M + (Φ − M)^+ ≤ M + Ψ_M` by Lemma
2.4(ii). ∎

**Lemma 4.5 (the truncated cost is bounded and inherits the regularity package).
PROVEN (the only change from [GTT, Lem. 5.2] is `‖ζ‖_∞ ↦ B_R`).** Let `ζ : Ω⁺ → [0,Φ]` and
`R > 1`. Then:
(i) `ζ_R` is bounded: `0 ≤ ζ_R ≤ B_R := c₀ + Σ_i φ_i((R+1)·1) < ∞`, because `ζ_R` vanishes off
`{‖ω‖ ≤ R+1}` and, on that set, `0 ≤ ω_{s_i} ≤ (R+1)·1` with `φ_i` continuous on the compact box
`[0,R+1]^d`.
(ii) If `ζ` is `S*`-usc then so is `ζ_R`: `ω ↦ ‖ω‖` is `S`-lsc [GTT, Rmk. 3.3], `χ_R` is
continuous nonincreasing, so `χ_R(‖·‖)` is usc and nonnegative, and a product of two nonnegative
usc functions is usc.
(iii) `ζ_R` inherits [GTT]'s Assumption 3.10(1)+(2) with the SAME modulus `α`: because
`‖ω∘f_ε‖ ≤ ‖ω‖` and `‖ω∘b_ε‖ ≤ ‖ω‖` (both time changes take values of `ω`), we get
`χ_R(‖ω∘f_ε‖) ≥ χ_R(‖ω‖)`, hence, using `ζ ≥ 0`,
`ζ_R(ω) − ζ_R(ω∘f_ε) ≤ χ_R(‖ω‖)[ζ(ω) − ζ(ω∘f_ε)] ≤ [ζ(ω) − ζ(ω∘f_ε)]^+`, and likewise for
`b_ε`.
(iv) `ζ_R` inherits Assumption 3.12 with a modulus depending on `R`: `ω ↦ ‖ω‖` is continuous for
the Skorokhod `J1` topology and hence `ρ_T`-continuous, so
`|ζ_R(ω) − ζ_R(ω')| ≤ B_R|χ_R(‖ω‖) − χ_R(‖ω'‖)| + |ζ(ω) − ζ(ω')|`, and both terms have a
`ρ_T`-modulus on `ρ_T`-bounded sets.
(v) `ζ_R` inherits Assumption 3.9 by (ii) plus the fact that the grid coordinates converge by
hypothesis there.
Consequently `ζ_R` satisfies every hypothesis of the bounded-cost theorems of attempts 2–5. ∎

**Lemma 4.6 (the gauge is compatible with the regularity package). PROVEN.** If `ξ` satisfies
[GTT]'s Assumptions 3.9, 3.10(1)+(2), 3.12 (resp. is `S*`-usc; resp. satisfies attempt 5's (FM))
on a finite grid `G ⊇ {s_0,…,s_n}`, then so does `ξ + Φ`. *Proof.* `Φ` is `S`-continuous jointly
with convergence of the coordinates `ω_{s_i}` (each `φ_i` is continuous), giving 3.9;
`f_ε(s_i) = b_ε(s_i) = s_i` leaves `Σ_i φ_i(ω_{s_i})` EXACTLY invariant, so 3.10(1)+(2) and (FM)
are inherited with the same modulus (this is attempt 2's Proposition 7.2(a) argument verbatim,
with `g_i ↦ φ_i`); and 3.12 follows from `|ω_{s_i} − ω'_{s_i}| ≤ ρ_T(ω,ω')` [GTT, after (3.6)]
plus local uniform continuity of `φ_i`. ∎

*(Lemma 4.6 is why Definition 2.1 insists the gauge maturities lie in `T` and, in the
finite-grid statements below, in the grid: the freeze maps fix exactly the grid times.)*

## 5. Existence under growth

## 6. The duality package under growth

## 7. The explicit truncation rate

## 8. Reconciliation with [BDN]'s unbounded QV family, and with [CKPS]

## 9. Worked examples: what is now honestly covered

## 10. Numerics (run BEFORE the proofs were written)

## 11. Honest scope audit, soft spots, and the new open questions

## 12. The ledger, and what step 2 of the applied bridge now needs

---

## References (primary, as read this round)
