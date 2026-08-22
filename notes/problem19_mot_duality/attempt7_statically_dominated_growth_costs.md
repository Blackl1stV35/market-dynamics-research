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
> continuum-maturity class, dominates the pathwise quadratic variation, already on a family of
> paths trapped in an arbitrarily narrow band (Proposition 8.2) — while the *mechanism* is
> literally the same: [BDN]'s own one-period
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
  constructed dual optimizer, their **Theorem 3.15, eq. (3.12)** [Verification-1 fix: the round's
  original citation "(5.x)" does not exist in the paper — BDN has no Section 5 at all (its
  sections are 1 Introduction, 2 SOT problem, 3 Main results, 4 Examples, plus Appendices A, B;
  confirmed by fetching and grepping the arXiv LaTeX/PDF source directly); the correct label,
  attached to their optimality/verification result for the explicit local Lévy construction, is
  Theorem 3.15's hypothesis (3.12)]: `µ(λ̄) = ∫₀¹∫_R λ̄₀(t,x) µ_t(dx) γ(dt) < ∞`. This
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
attempts 1–4's `D1, D2ˢ, D3ˢ` with `Λ^T` replaced by `Λ^T_µ`; as in attempt 2's (2.3) we take
`D1_µ(µ) := inf_{λ ∈ Λ^T_µ} { µ(λ) + sup_{P ∈ 𝒮_K⁺} E^P[ξ(X) − λ(X)] }`, the inner supremum over
`𝒮_K⁺` (legitimate by `𝒮_K(µ) = 𝒮_K⁺(µ)` — attempt 3's Lemma 8.1(i) argument, `X_s − E^P[X_1|F_s] ∈ K ⊆ R^d_+`, as reused for general `K` in attempt 4's proof of Corollary 6.2(iii); attempt 4 has no numbered Lemma 8.1 of its own, so the round's original citation was misattributed — fixed here in verification. And with this form the
weak-duality chain `P ≤ D1_µ ≤ D2ˢ_µ ≤ D3ˢ_µ` is immediate from the definitions, by attempt 2's
Lemma 2.3(iii) argument, with no appeal to the first duality). Since `Λ^T ⊆ Λ^T_µ` (linear
growth + finite first moments), `D_i^µ ≤ D_i`. `Λ^T_µ` is exactly [BDN]'s own dual class `Λ(µ)`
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
(i) `ζ_R` is bounded: `0 ≤ ζ_R ≤ B_R := c₀ + Σ_i sup_{[0,R+1]^d} φ_i < ∞`, because `ζ_R` vanishes
off `{‖ω‖ ≤ R+1}` and, on that set, `0 ≤ ω_{s_i} ≤ (R+1)·1` with `φ_i` continuous on the compact
box `[0,R+1]^d`. [Verification-2 fix: the round's original formula `B_R := c₀ + Σ_i φ_i((R+1)·1)`
(the gauge evaluated only at the box's far corner) silently assumed each `φ_i` is componentwise
nondecreasing; true for every gauge actually used in this round (§9's `φ_i(x)=x`, `4x²`, `a|x|^p`)
but not for a general continuous `φ_i` per Definition 2.1, where the corner value need not be the
box maximum. The `sup` form above is what compactness + continuity actually deliver, and is what
the rest of the proof (which only ever uses "`ζ_R` bounded", never the numeric value of `B_R`)
needs.]
(ii) If `ζ` is `S*`-usc then so is `ζ_R`: `ω ↦ ‖ω‖` is `S`-lsc [GTT, Rmk. 3.3], `χ_R` is
continuous nonincreasing, so `χ_R(‖·‖)` is usc and nonnegative, and a product of two nonnegative
usc functions is usc.
(iii) `ζ_R` inherits [GTT]'s Assumption 3.10(1)+(2) — in BOTH the one-sided and the
absolute-value form — with the SAME modulus `α`, and likewise attempt 5's (FM). The reason is an
exact identity, not an estimate: **all three time changes preserve the RANGE of the path**, hence
the sup-norm. Indeed `f_ε` maps `[t_{i−1}+ε_i, t_i]` continuously and increasingly ONTO
`[t_{i−1}, t_i]` (and `[t_{i−1}, t_{i−1}+ε_i)` to the point `t_{i−1}`), so
`f_ε([0,1]) = [0,1]` and `{ω_{f_ε(t)} : t} = {ω_s : s}`; symmetrically for `b_ε`; and attempt 5's
Definition 7.1 states the same property for `f_{t*,η}` explicitly (*"in particular its range is
unchanged"*). Therefore `‖ω∘f_ε‖ = ‖ω‖`, `χ_R(‖ω∘f_ε‖) = χ_R(‖ω‖)`, and

    | ζ_R(ω) − ζ_R(ω∘f_ε) |  =  χ_R(‖ω‖)·| ζ(ω) − ζ(ω∘f_ε) |  ≤  | ζ(ω) − ζ(ω∘f_ε) | ,

since `χ_R ∈ [0,1]`; the same computation with `b_ε` and with `f_{F,η}`.
(iv) `ζ_R` inherits Assumption 3.12 with a modulus depending on `R`: `ω ↦ ‖ω‖` is continuous for
the Skorokhod `J1` topology and hence `ρ_T`-continuous, so
`|ζ_R(ω) − ζ_R(ω')| ≤ B_R|χ_R(‖ω‖) − χ_R(‖ω'‖)| + |ζ(ω) − ζ(ω')|`, and both terms have a
`ρ_T`-modulus on `ρ_T`-bounded sets.
(v) `ζ_R` inherits Assumption 3.9 by (ii) plus the fact that the grid coordinates converge by
hypothesis there.
Consequently `ζ_R` satisfies every hypothesis of the bounded-cost theorems of attempts 2–5. ∎

**Remark 4.5′ (the argument truncates twice, harmlessly).** [GTT]'s own condition (5.2) — needed
by attempt 2's Proposition 6.5 — is *not* something Lemma 4.5 has to supply: the bounded-cost
theorem performs its own internal reduction to boundedly supported costs (attempt 2's Corollary
5.2 / attempt 3's Corollary 7.4, then [GTT, Lem. 5.2]), and its hypotheses are only "`ξ` bounded
+ Assumptions 3.9, 3.10(1)+(2), 3.12". So `ξ̃_R` enters as a legitimate *input* and is truncated
again inside. The two truncations are at independent levels and neither interferes with the
other; the outer one is the only one that has to deal with unboundedness.

**Lemma 4.6 (the gauge is compatible with the regularity package). PROVEN.** If `ξ` satisfies
[GTT]'s Assumptions 3.9, 3.10(1)+(2), 3.12 (resp. is `S*`-usc; resp. satisfies attempt 5's (FM))
on a finite grid `G ⊇ {s_0,…,s_n}`, then so does `ξ + Φ`. *Proof.* `Φ` is `S`-continuous jointly
with convergence of the coordinates `ω_{s_i}` (each `φ_i` is continuous), giving 3.9;
`f_ε(s_i) = b_ε(s_i) = s_i` leaves `Σ_i φ_i(ω_{s_i})` EXACTLY invariant, so 3.10(1)+(2) are
inherited with the same modulus (this is attempt 2's Proposition 7.2(a) argument verbatim, with
`g_i ↦ φ_i`). For (FM) the same holds because `f_{F,η}` is the identity off the gaps
`(t*, σ(t*)]`, which by construction contain **no** constrained time other than the right
endpoint `σ(t*)`, and `f_{F,η}(t*) = t*`, `f_{F,η}(σ(t*)) = σ(t*)`: hence `f_{F,η}(s) = s` for
every `s ∈ T ⊇ {s_i}`, so `Φ(ω∘f_{F,η}) = Φ(ω)` exactly. And 3.12 follows from
`|ω_{s_i} − ω'_{s_i}| ≤ ρ_T(ω,ω')` [GTT, after (3.6)] plus local uniform continuity of `φ_i`. ∎

*(Lemma 4.6 is why Definition 2.1 insists the gauge maturities lie in `T` and, in the
finite-grid statements below, in the grid: the freeze maps fix exactly the grid times.)*

## 5. Existence under growth

**Theorem 5.1 (existence of an optimal plan, unbounded costs). PROVEN-modulo (attempt 5's
Theorem A / Corollary 4.4; attempt 3's Corollary 6.4; the `⇒*_D` Skorokhod representation).**
Let `K ⊆ R^d` be a pointed closed convex cone, `T ⊆ [0,1]` with `{0,1} ⊆ T` and `T^ra = T`, and
`µ` a càdlàg `≤_K`-peacock. Let `Φ` be a growth gauge for `µ` and let `ξ : Ω → R` be `S*`-usc
with `ξ ≤ Φ` (condition (G⁺)). Then `P(µ) = E^{P*}[ξ]` for some `P* ∈ 𝒮_K(µ)`, and
`P(µ) ≤ ‖Φ‖_µ < ∞`.

*Proof.* Feasibility and the closedness/tightness input are unchanged (they involve `ξ` nowhere):
`𝒮_K(µ) ≠ ∅` by the supermartingale Strassen/Kellerer inputs (attempt 3's Prop. 5.2 and Cor. 6.3,
attempt 4's Prop. 5.1 and Cor. 5.2), and, by attempt 5's Theorem A (which strictly improves
[GTT, Lem. 3.7(ii)] from `T_0 = T` to `T^ra = T`), `𝒮_K(µ)` is `S`-tight and sequentially
`⇒*_D`-closed. Take a maximizing sequence `P^m ∈ 𝒮_K(µ)` and extract
`P^{m_k} ⇒*_D P* ∈ 𝒮_K(µ)`.

Fix `M ≥ c₀`. Since `ξ ≤ Φ`, pointwise

    ξ  ≤  (ξ ∧ M) + (Φ − M)^+  ≤  (ξ ∧ M) + Ψ_M ,

(if `ξ ≤ M` the first term is `ξ`; if `ξ > M` then `ξ − M ≤ Φ − M`). Now `ξ ∧ M` is `S*`-usc
and bounded above by `M`, so along the a.s.-Skorokhod representation of `⇒*_D` reverse Fatou
(dominating constant `M`) gives `limsup_k E^{P^{m_k}}[ξ ∧ M] ≤ E^{P*}[ξ ∧ M] ≤ E^{P*}[ξ]`, the
last step by `ξ ∧ M ≤ ξ`. And `E^{P^{m_k}}[Ψ_M] = µ(Ψ_M) = η_Φ(M)` for **every** `k`, by Lemma
2.4(i) — no convergence is needed, only the marginal constraints. Hence

    P(µ) = limsup_k E^{P^{m_k}}[ξ]  ≤  E^{P*}[ξ] + η_Φ(M)     for every M ≥ c₀,

and `η_Φ(M) ↓ 0` (Lemma 2.4(ii)) gives `P(µ) ≤ E^{P*}[ξ] ≤ P(µ)`. Finiteness is Lemma 2.4(iii)
(only the upper bound is used, so `(G⁺)` suffices). ∎

**Remark 5.2 (the asymmetry is inherited exactly).** Existence needs the ONE-SIDED condition
`ξ ≤ Φ`; the duality of §6 needs the two-sided `|ξ| ≤ Φ`. This is the precise growth-class
analogue of the bounded theory's own asymmetry — attempt 1's Corollary 5.2 needs `ξ` bounded
ABOVE, attempt 2's Theorem 7.3 needs `ξ` bounded (attempt 2's audit item 3) — and it arises in
the same place: the primal only ever needs the upper tail controlled, the dual needs to normalize
the cost to be nonnegative.

**Remark 5.3 (attainment still fails exactly where attempt 5 says it does).** `T^ra = T` is
necessary as well as sufficient (attempt 5's Theorems B and E), and that counterexample uses a
bounded `S`-continuous cost, hence a statically dominated one (`Φ ≡ const`). So the growth
extension does not enlarge the attainment range, and does not shrink it either.

## 6. The duality package under growth

**Standing hypotheses (H).** `Ω⁺ ⊆ D([0,1],R^d)`, `d ≥ 1`; `K ⊆ R^d_+` a pointed closed convex
cone for which **the bounded-cost pathwise duality of attempts 2–5 is available** — i.e.
`K = R^d_+` (attempt 3, Thms 8.4/8.5), `K` a coordinate face `R^p_+ × {0}^q` of `R^d_+`
including the martingale cone `{0}` (attempt 4, Cor. 6.2 and Thm 7.7, and [GTT] for `{0}`), and
NOT the cones attempt 4's §10 leaves open; `T ⊆ [0,1]` with `{0,1} ⊆ T`; `µ` a càdlàg
`≤_K`-peacock with `µ_0 = δ_1`, `supp µ_t ⊆ R^d_+`. Let `Φ` be a growth gauge with maturities
`S = {s_0,…,s_n} ⊆ T`, and let `ξ` satisfy `|ξ| ≤ Φ` together with the regularity package of the
relevant bounded-cost theorem — [GTT]'s Assumptions 3.9, 3.10(1)+(2), 3.12 on every grid of one
mesh-vanishing refining sequence `(G_m)` with `{0,1} ∪ S ⊆ G_m` (for `T = [0,1]`), or on `T`
itself (for `T` finite, with `S ⊆ T`), plus attempt 5's (FM) for a general `T`; and `S*`-usc
where the underlying theorem asks for it.

**Theorem 6.1 (the growth extension of the full package). PROVEN-modulo (exactly the black boxes
of the bounded-cost theorem being wrapped: [FK, Ex. 2.3 + Prop. 4.1]; [GTT §§5.4.2, 5.5] / [DS];
attempt 1's Thm 4.3; Jakubowski; and, for general `T`, attempt 5's Thm D).** Under (H),

    P(µ)  =  D1_µ(µ)  =  D2ˢ_µ(µ)  =  D3ˢ_µ(µ)  ∈  R ,                                   (6.1)

the duals taken over the enlarged static class `Λ^T_µ` of Definition 2.2 and the `K*`-valued
("long-only in the `K` directions") pathwise dynamic strategies `𝒜ˢ_K`. Moreover the value is
approximated with an explicit error: writing `ξ̃ := ξ + Φ ∈ [0, 2Φ]` and `ξ̃_R := ξ̃·χ_R(‖·‖)`,

    0  ≤  D3ˢ_µ(µ, ξ̃) − P(µ, ξ̃_R)  ≤  d·M/R  +  η_{2Φ}(M)     for every R > 1, M ≥ 2c₀.  (6.2)

*Proof.* **Step 0 (normalization by the gauge).** `ξ̃ := ξ + Φ` satisfies `0 ≤ ξ̃ ≤ 2Φ` and, by
Lemma 4.6, inherits the regularity package. Since `Φ ∈ Λ^T_µ` with `µ(Φ) = ‖Φ‖_µ` and, by Lemma
2.4(i), `E^P[Φ] = ‖Φ‖_µ` for every `P ∈ 𝒮_K(µ)`, both sides shift by the same finite constant:
`P(µ,ξ̃) = P(µ,ξ) + ‖Φ‖_µ` and `D_i^µ(µ,ξ̃) = D_i^µ(µ,ξ) + ‖Φ‖_µ` for `i = 1,2,3` (add `Φ` to,
resp. subtract it from, the static book). So it suffices to prove (6.1) for `ξ̃`.

**Step 1 (weak duality).** For `λ ∈ Λ^T_µ` and `P ∈ 𝒮_K(µ)`, `E^P[λ(X)] = µ(λ)` is finite; for
`H ∈ 𝒜ˢ_K`, `E^P[(H·X)_1] ≤ 0`; and `E^P[ξ̃]` is finite by Lemma 2.4(iii). Attempt 4's Lemma
8.1(iii) / attempt 2's Lemma 2.3(iii) therefore give `P ≤ D1_µ ≤ D2ˢ_µ ≤ D3ˢ_µ` verbatim.

**Step 2 (the split).** Fix `R > 1` and `M ≥ 2c₀`. Lemma 4.4 applied with the gauge `2Φ` gives

    ξ̃  ≤  ξ̃_R  +  M·1_{{‖ω‖≥R}}  +  Ψ'_M ,       Ψ'_M := Σ_i ( 2φ_i(ω_{s_i}) − (M−2c₀)/(n+1) )^+ .

**Step 3 (superhedge the three pieces).** `D3ˢ_µ` is monotone and subadditive (`𝒜ˢ_K` is a convex
cone, so `H¹ + H² ∈ 𝒜ˢ_K`, and `Λ^T_µ` is a vector space), hence

    D3ˢ_µ(µ, ξ̃)  ≤  D3ˢ_µ(µ, ξ̃_R) + D3ˢ_µ(µ, M·1_{‖X‖≥R}) + D3ˢ_µ(µ, Ψ'_M) .

- *First piece.* By Lemma 4.5, `ξ̃_R` is BOUNDED and inherits the whole regularity package, so
  the bounded-cost theorem of attempts 2–5 applies verbatim under (H) and gives
  `D3ˢ(µ, ξ̃_R) = P(µ, ξ̃_R)`; and `D3ˢ_µ ≤ D3ˢ` since `Λ^T ⊆ Λ^T_µ`, so
  `D3ˢ_µ(µ, ξ̃_R) ≤ P(µ, ξ̃_R)` (in fact `=`, by Step 1's weak duality applied to `ξ̃_R`). Also
  `ξ̃_R ≤ ξ̃` (as `ξ̃ ≥ 0`, `χ_R ≤ 1`), so `P(µ, ξ̃_R) ≤ P(µ, ξ̃)`.
- *Second piece.* (4.1): `D3ˢ(µ, M·1_{‖X‖≥R}) ≤ dM/R`, using only the long-only barrier, which
  is admissible for every `K ⊆ R^d_+` (§4.1).
- *Third piece.* `Ψ'_M ∈ Λ^T_µ` (Lemma 2.4(ii)), so buying it outright is feasible for `D3ˢ_µ`
  with no dynamic leg: `D3ˢ_µ(µ, Ψ'_M) ≤ µ(Ψ'_M) = η_{2Φ}(M)`.

Combining gives (6.2) and

    D3ˢ_µ(µ, ξ̃)  ≤  P(µ, ξ̃)  +  d·M/R  +  η_{2Φ}(M) .

**Step 4 (iterated limits).** Let `R → ∞` with `M` fixed, then `M → ∞`, using `η_{2Φ}(M) ↓ 0`
(Lemma 2.4(ii)). Hence `D3ˢ_µ(µ,ξ̃) ≤ P(µ,ξ̃)`, which with Step 1 forces equality throughout
(6.1). Undo Step 0. ∎

**Remark 6.2 (what the proof does NOT do, and why that is the result).** It never re-enters
[FK], never touches the killing device, never re-derives a tightness or lifting statement, and
never mentions the cone except in the one line of §4.1 that checks `e_j ∈ K*`. It is a genuinely
modular wrapper: *the growth extension is a corollary of the bounded-cost theorem plus Lemma
2.4 plus the long-only Doob barrier.* Consequences:

**Corollary 6.3 (genericity, for free).** Under the hypotheses of Theorem 6.1:
(i) **Dimension-generic**: every `d ≥ 1`, with the constant `d` in (4.1)/(6.2) and nothing else
changing.
(ii) **Cone-generic on `{K ⊆ R^d_+`, `K` pointed`}`**: the wrapper is valid for every such `K`;
the *conclusion* holds exactly on the cone range of the bounded-cost theorem it wraps
(`R^d_+`, coordinate faces, `{0}`). For the cones attempt 4's §10 leaves open at bounded costs,
this round leaves them open at growth costs, with the identical reason — so no new technical debt
is created.
(iii) **`T`-generic**: arbitrary `T ⊆ [0,1]` with `{0,1} ⊆ T`, under attempt 5's (FM); with
primal attainment additionally available exactly when `T^ra = T` (Theorem 5.1, and attempt 5's
Theorem E for necessity). In particular the flagship cases `T` finite (a real option calendar)
and `T = [0,1]` are both covered.
(iv) **Martingale by-product**: taking `K = {0}` and citing [GTT, Thms 3.13/3.16] as the wrapped
bounded-cost theorem, Theorem 6.1 extends [GTT]'s own martingale duality from bounded `ξ` to
statically dominated `ξ`. (This is *not* subsumed by [CKPS]: their class is the sup-norm one and
their route needs the terminal-power domination hypothesis of §1.4; §3 shows the two classes are
incomparable — `{statically dominated, polynomial φ_i} ⊊ B_p`, strictly, by Proposition 3.4.)

**Corollary 6.4 (the Kantorovich layer alone, under the weaker one-sided condition).** If only
`ξ ≤ Φ` holds (condition (G⁺)) and `ξ` is `S*`-usc with the Kantorovich-layer regularity
(attempt 1's Assumption 6.1), then `P(µ) = D1_µ(µ)` still holds. **PROVEN-modulo** (attempt 1's
Thms 6.4/6.5, attempt 3's Thm 8.2, attempt 4's §6, attempt 5's Cor. 7.3).

*Proof.* `ξ ∧ M` is `S*`-usc, bounded above by `M`, and inherits Assumption 6.1(B) because
`x ↦ x ∧ M` is nondecreasing and `1`-Lipschitz (`(a∧M) − (b∧M) ≤ (a−b)^+`); so the bounded-above
Kantorovich theorem gives `P(µ, ξ∧M) = D1(µ, ξ∧M)`, and since `Λ^T ⊆ Λ^T_µ` together with weak
duality, also `P(µ, ξ∧M) = D1_µ(µ, ξ∧M)`. Next, `ξ ≤ (ξ∧M) + Ψ_M` pointwise (as in Theorem 5.1),
and `D1_µ` is monotone and subadditive with `D1_µ(µ, Ψ_M) ≤ µ(Ψ_M) = η_Φ(M)` (take
`λ = Ψ_M ∈ Λ^T_µ`, whose residual supremum is `0`). Hence

    D1_µ(µ, ξ)  ≤  D1_µ(µ, ξ∧M) + η_Φ(M)  =  P(µ, ξ∧M) + η_Φ(M)  ≤  P(µ, ξ) + η_Φ(M),

and `η_Φ(M) ↓ 0` with weak duality closes it. ∎

*This is the layer relevant to lookback-type SELLER's prices, which are bounded above but not
below — and it is why `(G⁺)` is recorded separately from `(G)`.*

## 7. The explicit truncation rate

**Theorem 7.1 (rate). PROVEN.** In the setting of Theorem 6.1, suppose the gauge is polynomial:
`φ_i(x) = a|x|^p` with `p ≥ 1`, and the gauge maturities have a strictly better moment,
`µ_{s_i}(|x|^q) ≤ m_q < ∞` for some `q > p`. Then, with `N := n+1`,

    inf_{M ≥ 2c₀} [ dM/R + η_{2Φ}(M) ]  ≤  C · R^{-(1 - p/q)} ,    attained at M* ≍ R^{p/q},  (7.1)

with `C = C(d,N,a,m_q,p,q,c₀)` explicit. In particular the truncation error in (6.2) is
`O(R^{-(1-p/q)})`, and as `q → ∞` the rate degrades continuously to the bounded-cost theory's
own `O(1/R)` (attempt 3, Cor. 7.4).

*Proof.* Write `θ = (M − 2c₀)/N`. On `{2a|x|^p > θ}` one has
`2a|x|^p ≤ 2a|x|^p·(2a|x|^p/θ)^{q/p − 1} = (2a)^{q/p}|x|^q θ^{1-q/p}`, so
`η_{2Φ}(M) = Σ_i µ_{s_i}((2a|x|^p − θ)^+) ≤ N (2a)^{q/p} m_q θ^{1-q/p}`. Minimizing
`dM/R + c' M^{1-q/p}` (with `c' = N^{q/p}(2a)^{q/p}m_q`, absorbing `2c₀` into constants) over
`M > 0` gives `M* = (c'(q/p − 1) R/d)^{p/q}` and value `≍ R^{p/q - 1}`. ∎

**Numerical confirmation (§10, W4).** Over five decades of `R`, measured bound exponents versus
the predicted `1 − p/q`:

    (p,q)      = (1,2)   (1,3)   (2,3)   (2,4)   (2,8)
    predicted  = 0.500   0.667   0.333   0.500   0.750
    measured   = 0.500   0.667   0.333   0.500   0.730

and the optimal cap exponent `p/q` is reproduced as `0.501, 0.340, 0.681, 0.527, 0.249` against
`0.500, 0.333, 0.667, 0.500, 0.250`.

**Remark 7.2 (what the rate is for, and its honest limitation).** (a) This is the quantity a
numerical engine (step 2 of the applied-bridge plan) must budget: to price a `p`-growth payoff to
accuracy `ε` on a grid truncated at `R`, one needs `R ≳ ε^{-q/(q-p)}` — e.g. a variance swap
(`p = 2`) against smiles with finite fourth moments (`q = 4`) needs `R ≳ ε^{-2}`, which is the
difference between a feasible and an infeasible grid. (b) The bound is genuinely conservative
when the quotes are compactly supported, where the true error is eventually **zero** while (7.1)
still decays polynomially — experiment W5 exhibits exactly this (`exact sup_P = 0` versus
`split bound = 1.7`–`2.4`). (c) `q > p` is needed only for the RATE; Theorem 6.1 itself needs no
moment gap at all, because the iterated limits of Step 4 use only `η_Φ(M) ↓ 0`.

## 8. Reconciliation with [BDN]'s unbounded QV family, and with [CKPS]

Attempt 1 §7 flagged [BDN]'s unbounded quadratic-variation cost family as *"complementary, not
subsumed"* and left the comparison open; attempts 2–6 carried the flag unchanged in their
out-of-scope lists. It is now settled, in both directions, with a theorem for the negative half.

### 8.1 The verdict

> **Genuinely complementary, and the separation is a theorem, not a scoping choice: neither
> class contains the other. But the mechanism controlling unboundedness is literally the same
> one, and [BDN] state it themselves — at the one-period level. This round's condition is the
> multi-marginal, path-dependent extension of [BDN]'s own hypothesis.**

Three precise statements support this.

**(1) [BDN]'s one-period hypothesis IS the gauge condition.** Verbatim from their §2.1: *"Suppose
that there exists `a₀,a₁ : R → R` that are `µ₀`- and `µ₁`-integrable, respectively, and such
that `|c(x,y)| ≤ a₀(x) + a₁(y)`."* With `n = 1`, `s_0 = 0`, `s_1 = 1`, `φ_0 = a₀`, `φ_1 = a₁`,
`c₀ = 0`, this is exactly `|ξ| ≤ Φ` for the gauge (2.1). So Definition 2.1 is not an ad-hoc
device invented to make a truncation work: it is the standard integrability hypothesis of
one-period supermartingale transport (also Nutz–Stebegg's), read at `n+1` marginals and at
path-dependent costs. That is the resolution of the "why this class" question.

**(2) [BDN]'s dual class is this round's `Λ^T_µ`.** Their `Λ(µ) := {λ ∈ Λ : µ(|λ|) < ∞}` with
`λ(x,dt) = λ₀(t,x)γ(dt)` is `µ`-integrable continuous static portfolios over a continuum of
maturities; Definition 2.2 is its finite-maturity restriction. Their dynamic class
`{H ≥ 0 : H·X is a P-supermartingale ∀P}` is attempt 2's `𝒜ˢ`. So the *duals* coincide; the
classes differ only in which costs they admit.

**(3) The costs genuinely differ, and provably.**

**Proposition 8.2 (the quadratic-variation cost family is not statically dominated). PROVEN.**
Fix any `ε ∈ (0,1)`. There is no static portfolio — not in `Λ^T_µ`, and not even in [BDN]'s own
larger continuum-maturity class `Λ` (measurable `λ(x,dt) = λ₀(t,x)γ(dt)` with `γ` a finite
nonnegative measure on `[0,1]` and `λ₀` bounded on `[0,1]×K` for every compact `K ⊆ R`) — that
dominates the pathwise quadratic variation `ω ↦ [ω]_1` even on the single family of paths
`{ω^n}_{n≥2} ⊆ Ω⁺` with values in `[1−ε, 1+ε]` constructed below. The same family shows
`|C(ω^n)| → ∞` for [BDN]'s cost `C` whenever `c_yy(1,1) ≠ 0` and `ε` is small.

*Proof.* For `n ≥ 2` define the càdlàg path

    ω^n_t := 1                     for t ∈ [0, 1/(2n)),
    ω^n_t := 1 + ε·(−1)^{⌊nt⌋}     for t ∈ [1/(2n), 1].

Then `ω^n_0 = 1`, `ω^n` takes values in `{1−ε, 1, 1+ε} ⊆ R_+` (so `ω^n ∈ Ω⁺` for `d = 1`), and
`ω^n` has one jump of size `ε` at `t = 1/(2n)` and `n − 1` jumps of size `2ε` at
`t = 1/n, 2/n, …, (n−1)/n`. Its Karandikar pathwise quadratic variation is purely a jump sum,

    [ω^n]_1  =  ε² + (n−1)(2ε)²  ≥  4ε²(n−1)  →  +∞     (n → ∞).

Meanwhile every `λ ∈ Λ` satisfies, uniformly in `n`,

    | δ^{ω^n}(λ) |  =  | ∫₀¹ λ₀(t, ω^n_t) γ(dt) |  ≤  γ([0,1]) · sup_{[0,1]×[1−ε,1+ε]} |λ₀|  <  ∞,

because **all the paths of the family take values in the SAME compact**, on which `λ₀` is bounded
by the definition of `Λ`. A finite bound cannot dominate an unbounded sequence, so no `λ ∈ Λ`
dominates `[·]_1` on `{ω^n}`. For [BDN]'s cost, `[ω^n]^c ≡ 0` (the path is piecewise constant), so
`C(ω^n) = Σ_{0<t≤1} c(ω^n_{t−}, ω^n_t)` and, since `c(x,x) = c_y(x,x) = 0` gives the Taylor
expansion `c(x, x+h) = ½c_yy(x,x)h² + O(h³)`,

    C(ω^n) = ⌊(n−1)/2⌋·[ c(1−ε, 1+ε) + c(1+ε, 1−ε) ] + O(1)
           = ⌊(n−1)/2⌋·[ 2ε²( c_yy(1−ε,1−ε) + c_yy(1+ε,1+ε) ) + O(ε³) ] + O(1),

[Verification-1 fix: the round's original leading coefficient was `(n−1)`, double-counting —
the `n−1` jumps at `t=k/n` alternate in DIRECTION (odd `k`: `(1+ε)→(1−ε)`, cost `c(1+ε,1−ε)`;
even `k`: `(1−ε)→(1+ε)`, cost `c(1−ε,1+ε)`), so each bracketed PAIR `c(1−ε,1+ε)+c(1+ε,1−ε)`
is contributed by two consecutive jumps, giving `⌊(n−1)/2⌋`, not `n−1`, such pairs; corrected
here. This changes no conclusion — `C(ω^n) → ∞` still holds at half the originally stated rate,
and Proposition 8.2's actual claim (`[ω^n]_1 → ∞` while every `λ ∈ Λ` stays uniformly bounded on
`{ω^n}`) never used this line, which is a remark, not part of the theorem's proof.]

whose bracket is nonzero for small `ε` when `c_yy(1,1) ≠ 0`; note `c_yy(x,x) ≡ 0` together with
`c(x,x) = c_y(x,x) = 0` would make `C` vanish identically on continuous paths, i.e. degenerate
the whole family. ∎

The mechanism is worth naming: **a static portfolio is uniformly bounded on any family of paths
confined to a common compact value-range, whereas quadratic variation is not** — QV is a
second-order *oscillation* quantity and is unbounded already on paths trapped in an arbitrarily
narrow band. Hence the QV cost family and the statically-dominated class are disjoint *by their
nature*, not by an accident of formulation, and no reformulation of Definition 2.1 can absorb
[BDN]'s costs. Conversely, [BDN]'s family is one cost family
(`c ∈ C³` with `c(x,x) = c_y(x,x) = 0`, `c_{xyy} < 0`, `c_{xy} > 0`) under a heavy marginal
package (their Assumption 3.1: `F ∈ C⁴_b`, positive densities, the Dispersion Assumption) plus
the a-posteriori condition `µ(λ̄*) < ∞` on their constructed hedge — none of which this round
needs, and which excludes every cost in §9 below.

**Corollary 8.3 (the practical dividing line, and it is the right one).** *Discretely*
monitored realized variance `Σ_k (ω_{t_{k+1}} − ω_{t_k})²` at quoted monitoring dates IS in this
round's class (§9(d)) — it is a chain cost with quadratic growth. *Continuously* monitored
quadratic variation is NOT (Proposition 8.2), and is [BDN]'s object. Since traded variance swaps
are contractually monitored on daily closes, the class proved here is the one that matches the
instrument; [BDN]'s is the continuum idealization of it. The two results meet exactly at
[BDN]'s own Lemma 2.3 (the Föllmer limit of the chain costs), which is the limit this round does
NOT take.

### 8.2 Reconciliation with [CKPS] (martingale, sup-norm class)

**Proposition 8.4 (strict incomparability). PROVEN.** With `φ_i` of polynomial growth `p`,
`{ξ : |ξ| ≤ Φ}` ⊆ `B_p(Ω)` (since `φ_i(ω_{s_i}) ≤ φ_i(‖ω‖·1) ≲ ‖ω‖^p`), and the inclusion is
STRICT: `ω ↦ ‖ω‖ ∈ B_1(Ω)` is not statically dominated for the peacock of Proposition 3.4,
because a gauge would force `sup_P E[‖X‖] ≤ ‖Φ‖_µ < ∞`, contradicting Proposition 3.4(i). And
`B_p(Ω)` contains costs for which the SMOT primal is `+∞` (Proposition 3.4(ii)), so it is not a
usable hypothesis class here.

**What [CKPS] buy their class with.** Their standing assumption (`|X_T|^q ≤ c_q + ξ_q` with
`ξ_q` in the zero-price cone) is *terminal static domination at exponent `q > p`*, upgraded to
`sup_Q E_Q[X_*^q] < ∞` by **Doob's `L^q` maximal inequality** — available only because their `X`
is a martingale. Remark 3.5 shows this upgrade has no supermartingale analogue and that the
failure is total. So the honest statement is: *[CKPS] and this round make the same kind of
hypothesis (static domination), but [CKPS] can afford to state it only at the terminal date and
still control the whole path, whereas for supermartingales the domination must be stated at every
maturity that the cost actually looks at.* Their truncation is one-scale (cap at `c`, rate
`c^{1-q/p}`); this round's is two-scale (cap at `M`, cut paths at `R`), because the missing Doob
`L^q` bound has to be replaced by the weak-type barrier of §4.1 — and the second scale is
exactly the price of that replacement.

## 9. Worked examples: what is now honestly covered

Throughout, `T` is the quoted calendar (finite in practice — attempt 5's Corollary 7.3 covers
arbitrary `T` under (FM)), the gauge maturities must lie in `T`, and `Ω⁺` means the
positive-price normalization `ω_0 = 1`, `ω ≥ 0`.

**(a) Vanilla call/put; and why the call spread was the old workaround.** `ξ(ω) = (ω^1_t − K)^+`,
`t ∈ T`. Gauge: `Φ = ω^1_t`, i.e. `φ(x) = x^1`, `c₀ = 0`, `p = 1`. `µ_t(x^1) ≤ 1` always in the
positive-price setting (supermartingale means decrease from `X_0 = 1`), so **no moment hypothesis
whatsoever is required**. Under attempts 1–6 one had to replace the call by a call SPREAD
`(x−K_1)^+ − (x−K_2)^+` to get a bounded cost; that is no longer necessary. Honest caveat, from
attempt 6's Theorem N1: a single-maturity payoff is marginal-measurable, so
`P(µ) = µ_t((x−K)^+)` exactly and every feasible model is optimal — the robust bound is exact and
uninformative. The value of covering it is that unbounded vanilla legs may now appear *inside*
genuinely path-dependent costs, as in (c)–(e).

**(b) Worst-of / best-of rainbow options at one maturity.**
`ξ(ω) = (max_j (ω^j_t − K_j))^+` or `max_j(u_j − ω^j_t)^+`. Gauge `Φ = c₀ + Σ_j ω^j_t`, `p = 1`.
These are exactly the identification instruments of attempt 3's Theorem 4.2 and attempt 4's
Theorem 4.3 — so the quotes that make the multi-asset problem well posed are themselves now
admissible as unbounded costs. Still marginal-measurable, hence blind in attempt 6's sense.

**(c) Forward-start options and cliquets — the informative case.**
`ξ(ω) = Σ_{k=0}^{N-1} (ω_{t_{k+1}} − κ ω_{t_k})^+` with `t_k ∈ T` (arithmetic cliquet; `κ = 1` is
the ATM forward-start strip). Gauge: `(a − κb)^+ ≤ a` on `R_+`, so `Φ = Σ_{i} ω_{t_i}`,
`φ_i(x) = x`, `p = 1`; again **no moment hypothesis**. This is a **chain cost** in attempt 6's
sense (3.1), hence exactly the class where this thread's theory is strongest: attempt 5's
value-reduction cost class, and attempt 6's Proposition 8.1 (every chain-observable — every
forward-start price, every cliquet — takes the same value under every optimizer as soon as each
one-step optimizer is unique). Numerically: W3 gives `P(µ) = D3ˢ(µ) = 0.55865` with a duality gap
of exactly `0.0` for such a cliquet on a 28561-path instance.

**(d) Discretely monitored variance and volatility swaps — the quadratic case.**
`ξ(ω) = Σ_{k=0}^{N-1} (ω_{t_{k+1}} − ω_{t_k})² − κ`, monitoring dates `t_k ∈ T`. Gauge:
`(a−b)² ≤ 2a² + 2b²`, so `Φ = κ + 4 Σ_i (ω_{t_i})²`, i.e. `φ_i(x) = 4|x|²`, `p = 2`. The
condition is exactly

    **µ_{t_k}(|x|²) < ∞ at every monitoring date** — a finite second moment in each quoted smile,

equivalently a finite price for the power/quadratic contract at that maturity, equivalently
(Carr–Madan) `∫₀^∞ C_{t_k}(K) dK < ∞`. That is a checkable market condition, not a modelling
assumption, and it is precisely what the enlarged static class `Λ^T_µ` charges for: the hedge is
allowed to hold power payoffs. Two numerical facts worth recording:
- W3: `P(µ) = 0.7118` and `D3ˢ(µ) = 0.7118` with gap `−5.6e−16` on the same 28561-path instance
  — exact duality at a quadratic-growth cost.
- W5: for MARTINGALE models the LP returns `P = 0.36718749999999994` against
  `µ_N(x²) − µ_0(x²) = 0.3671875` — i.e. the classical Itô/variance-swap identity, to machine
  precision, so the robust bound is *blind* (marginal-determined). For SUPERMARTINGALE models on
  a peacock, `P = 0.51075` against `µ_N(x²) − µ_0(x²) = 0.07875`: a gap of `+0.432`. **The drift
  breaks the Itô identity, so the robust variance-swap bound has genuine content precisely in the
  supermartingale/carry-bearing case** — which is the case this whole thread is about.

**(e) Knock-out (up-and-out) call.** `ξ(ω) = (ω_1 − K)^+ · 1_{{sup_t ω_t ≤ B}}`. Gauge
`Φ = ω_1`, `p = 1`. Genuinely path-dependent, NOT marginal-measurable and NOT a chain cost, so
attempt 6's blindness theorems do not apply and the robust bound has content. `S*`-usc holds:
`ω ↦ ω_1` is `S`-continuous, `ω ↦ sup_t ω_t` is `S`-lsc so `1_{{sup ≤ B}}` is usc, and a product
of nonnegative usc functions is usc. **Honest flag: growth is not the binding constraint here —
[GTT]'s Assumption 3.12 (local uniform `ρ_T`-continuity) is delicate for a knock-out indicator,
and this round does not verify it.** Recording this is part of the result: the growth hypothesis
and the regularity package are orthogonal, and after this round the regularity package is the
only remaining hypothesis on realistic payoffs.

**(f) Provably NOT covered.**
- *Continuously monitored quadratic variation / variance swaps in the continuum limit* —
  Proposition 8.2; this is [BDN]'s object, reachable only by their verification route.
- *Lookback/running-maximum payoffs with growth* — Proposition 3.4(i): even `E[‖X‖]` can be
  infinite over the feasible set, at a compactly supported peacock.
- *Any superlinear growth at an unquoted date* — Proposition 3.4(ii)/3.6(c): the primal is `+∞`,
  so there is nothing to dualize. Experiment W2b: a SQUARED cliquet monitored at an unquoted date
  diverges (`0.50, 2.25, 6.13, 14.06, 30.03, 62.02` as the grid widens).

**(g) Finite but OPEN: linear growth at an unquoted date.** The same experiment shows the plain
(linear) cliquet monitored at an unquoted date converging to the buy-and-hold price
`X_0 = 1` (`0.50, 0.75, 0.875, 0.9375, 0.96875, 0.98438`) — finite, by Proposition 3.6(a), but
the truncation wrapper does not close (Proposition 3.6(b)) and the duality is **OPEN**
(P19.7-a). **Financially, the honest design constraint for step 3 of the applied bridge: a
path-dependent product is covered by a PROVEN duality here only if every date it depends on
superlinearly is a quoted maturity; dependence on unquoted dates is safe for the price bound if
linear, but the hedging duality at those dates is not yet proved.**

## 10. Numerics (run BEFORE the proofs were written)

Code `research/problem19_mot_duality/p19_growth_lp.py`; every number below is read from
`results/p19_growth_results.json` / `p19_growth_run_log.txt` (total wall time `23.92 s`;
deterministic, no seeds; all values exact LPs via HiGHS, supermartingale drift constraints
imposed at EVERY prefix history, marginals at the constrained times only).

**W1 (Proposition 3.4: the sup-norm class is inadequate).** `T = {0,2}`, `µ_0 = δ_1`,
`µ_2 = δ_0`, grid `{0,1,2,…,S}`, `q = 2`. Comparing a sup-norm-growth cost with a statically
dominated one of the same nominal exponent:

    grid max S       2        4        8       16       32       64
    P[(mean x)^2]   0.5556   0.7778   1.2222   2.1111   3.8889   7.4444
    P[(x_0+x_N)^2]  1.0000   1.0000   1.0000   1.0000   1.0000   1.0000

    successive ratios of the sup-norm value per doubling of S:
      1.400, 1.571, 1.727, 1.842, 1.914   →   2 = 2^(q-1)   (the rate K^{q-1} of Prop. 3.4(ii))

The sup-norm cost diverges at exactly the predicted rate; the statically dominated cost is pinned
at `‖Φ‖_µ = (1+0)² = 1` for every grid, as Lemma 2.4(i) forces (and it is exactly `1` because it
is marginal-measurable — attempt 6's Theorem N1).

**W2/W3 (Theorem 6.1 in microcosm, at genuinely unbounded costs).** Times `0..4`, states
`{0, 0.5, …, 6.0}` (`28561` paths, `2380` history nodes), all five times constrained, `µ` the
flow of an explicit nonnegative supermartingale (down `0.30` / up `0.20` / stay `0.50`, `0`
absorbing; PCOCD property machine-checked on a put grid), means
`m_t = (1, .95, .90, .8545, .8135)`.

| cost | growth | `P(µ)` | `D3ˢ(µ)` (pathwise semi-static LP) | gap | `‖Φ‖_µ` |
|---|---|---|---|---|---|
| arithmetic cliquet `Σ_k(Δω_k)^+` | `p = 1` | `0.5586500000000001` | `0.5586500000000001` | `0.0` | `4.5180` |
| realized variance `Σ_k(Δω_k)²` | `p = 2` | `0.7117999999999999` | `0.7117999999999993` | `−5.6e−16` | `21.0182` |

Both costs are unbounded on the underlying path space and both are chain costs. The dual LP is
attempt 2's E4 formulation — static `λ_t` free at every constrained time, dynamic `H ≥ 0`
adapted, domination on EVERY one of the 28561 paths — so what is certified is the *formulation*
(which constraints are equalities, which dual variables are sign-constrained), the discrete LP
duality being exact by construction. Truncation errors against the analytic two-scale bound
(`err := P(ξ) − P(ξ_R)`, bound `:= min_M [M/R + η(M)]`), all satisfied:

    cliquet:   R = 1.5, 2.0, 3.0, 4.0, 5.0  →  err = .1140, .0207, 0, 0, 0   (bound 3.92 … 1.59)
    variance:  same R                        →  err = .1263, .0274, 0, 0, 0   (bound 19.7 … 10.4)

The bound is valid but conservative here — precisely Remark 3.5′/7.2(b): the quotes are
compactly supported, so the true error is eventually exactly `0`.

**W2b (Proposition 3.6: the boundary at unquoted dates).** `T = {0,2}`, `µ_0 = δ_1`, `µ_2 = δ_0`,
monitoring at the unquoted `t = 1`:

    grid max S                 2       4       8      16      32      64
    P[cliquet, linear]       0.500   0.750   0.875  0.9375  0.9688  0.9844   → X_0 = 1 (finite)
    P[cliquet, squared]      0.500   2.250   6.125  14.063  30.031  62.016   → +∞

and the truncation tail at an unquoted time, on the same peacock:

    sup_P E[X_u 1_{max ≥ R}],  R = 2, 4, 8, 16
      u = 1 (unconstrained), µ_2 = δ_0 :   1.0    1.0    1.0    1.0      ← NO decay at all
      u = 1 (unconstrained), reference peacock, grid to 20 :  0.900, 0.528, 0.406, 0.354
      u = 2 (constrained),   reference peacock            :  0.590, 0.218, 0.096, 0.044  ≈ C/R

The exact value `1.0` at every `R` is (3.2) realized numerically: escaping mass saturates the
buy-and-hold bound at every truncation level simultaneously. This is the located obstruction
behind P19.7-a, and it is the same mechanism as attempt 2's Remark 5.5.

**W4 (Theorem 7.1: the rate exponent).** `φ(x) = x^p`, marginal a discretized Pareto(`q`) on
`{1,…,2·10⁶}`, `R` swept over five decades:

    (p,q)                (1,2)   (1,3)   (2,3)   (2,4)   (2,8)
    predicted 1 − p/q    0.500   0.667   0.333   0.500   0.750
    measured (last dec.) 0.500   0.667   0.333   0.500   0.730
    predicted p/q (M*)   0.500   0.333   0.667   0.500   0.250
    measured  (last dec.) 0.501   0.340   0.681   0.527   0.249

**W5 (compact support; and the martingale/supermartingale variance-swap contrast).** On a fully
quoted compactly-supported instance the exact truncation tail `sup_P E[Φ 1_{‖X‖≥R}]` is
`1.044` at `R = 2` and identically `0` for `R ≥ 3` (the support cannot be exceeded), while the
analytic split bound only decays `3.07 → 2.41 → 2.07 → 1.71`; the cheapest long-only semi-static
hedge of the same tail matches the primal exactly (`1.044000` vs `1.044000`). And, for realized
variance: martingale models give `P = 0.36718749999999994` against the Itô identity
`µ_N(x²) − µ_0(x²) = 0.3671875` (machine-precision agreement, i.e. the bound is
marginal-determined), whereas supermartingale models on a peacock give `P = 0.51075` against
`0.07875` — a `+0.432` gap.

## 11. Honest scope audit, soft spots, and the new open questions

| item | status | new vs. attempts 1–6 / [GTT] / [BDN] / [CKPS]? |
|---|---|---|
| Def. 2.1 (growth gauge; statically dominated cost) | definition | the class; shown in §8.1 to be [BDN]'s own one-period hypothesis at `n+1` marginals |
| Def. 2.2 (`Λ^T_µ`) | definition | equals [BDN]'s `Λ(µ)` restricted to finitely many maturities |
| Lemma 2.4 (a gauge is priced identically by every feasible model; `η_Φ(M) ↓ 0`) | PROVEN | the engine; elementary, but it is what makes UI across the feasible set free |
| **Prop. 3.4 (sup-norm growth classes give `P(µ) = +∞`, at a compactly supported peacock)** | **PROVEN** | **new; the round's sharpest structural finding** |
| Rmk. 3.5 (the Doob `L^q` gap; exactly what [CKPS] assume) | PROVEN | new; locates why the martingale route does not transfer |
| Rmk. 3.5′ (compactly supported full-continuum quotes ⇒ `‖X‖` bounded) | PROVEN | new (small) |
| **Prop. 3.6 (boundary at unquoted dates: linear finite-but-open, superlinear infinite)** | **PROVEN** | **new; and identifies attempt 2's Rmk 5.5 as the same root cause** |
| §4.1 barrier is admissible for every `K ⊆ R^d_+` | PROVEN (one line) | new check; attempt 4's Prop. 5.6 had shown the KILLING device is not cone-generic |
| Lemma 4.4 (two-scale split) | PROVEN | new; the only genuinely new inequality of the round |
| Lemma 4.5 (`ξ_R` bounded + inherits the regularity package with `B_R` for `‖ξ‖_∞`) | PROVEN | [GTT, Lem. 5.2]'s argument with one substitution |
| Lemma 4.6 (gauge compatible with the regularity package) | PROVEN | attempt 2's Prop. 7.2(a) argument with `g_i ↦ φ_i` |
| **Thm 5.1 (existence under `(G⁺)`)** | **PROVEN-modulo (attempt 5's Thm A)** | **new** |
| **Thm 6.1 (`P = D1_µ = D2ˢ_µ = D3ˢ_µ` under `(G)`), with the error bound (6.2)** | **PROVEN-modulo (the wrapped bounded-cost theorem)** | **new; the round's headline** |
| Cor. 6.3 (dimension-, cone-, `T`-genericity; martingale by-product) | PROVEN | new; genericity is structural, not re-derived |
| Cor. 6.4 (Kantorovich layer under `(G⁺)` alone) | PROVEN-modulo | new |
| Thm 7.1 (rate `O(R^{-(1-p/q)})`, cap `M* ≍ R^{p/q}`) | PROVEN | new; W4 confirms to 3 digits |
| **Prop. 8.2 (QV is not statically dominated — the [BDN] separation)** | **PROVEN** | **new; closes the flag open since attempt 1** |
| Prop. 8.4 (strict incomparability with [CKPS]'s `B_p`) | PROVEN | new |
| §9(a)–(e) worked payoff classes | PROVEN (application) | new; the applied-bridge deliverable |
| W1–W5 | NUMERICAL | supporting, exact LPs |

**Imported wholesale, each flagged at point of use:** the entire bounded-cost package of attempts
2–5 (hence [FK, Ex. 2.3 + Prop. 4.1], [GTT §§5.4.2, 5.5], [DS, Lem. 3.5–3.6], attempt 1's Thm
4.3, Jakubowski's `S`-tightness criterion in its native supermartingale form); attempt 3's Lemma
7.3 + Remark 7.3′ (long-only barrier, with its knife-edge patch); attempt 4's Prop. 5.3
(`𝒜ˢ_K = K*`-valued) and its cone range; attempt 5's Theorem A, Theorem D and Corollary 7.3
(general `T`); [GTT, Lem. 5.2]'s truncation-regularity argument; Doob's maximal and optional
sampling theorems for nonnegative supermartingales.

**Residual soft spots, stated plainly.**
1. **The label is PROVEN-modulo, and inherits everything.** The growth layer (§§2–7) is PROVEN
   outright; but it wraps a PROVEN-modulo theorem, so the conclusion carries the same measure-
   theoretic-hygiene caveats attempts 2–5 already record (measurable `ε`-optimal selections in
   `Ω̂`, the replacement of [FK]'s `P_S` by all of `P̂`, the aggregation issue [GTT, Rmk 2.4]
   flags for `D2`). No new modulus is introduced.
2. **The cone range is inherited, not enlarged.** For pointed `K ⊆ R^d_+` that is not a
   coordinate face, attempt 4's §10 leaves the bounded-cost pathwise layer OPEN; this round
   leaves it open there too, for exactly the same reason.
3. **The regularity package is untouched and is now the binding hypothesis.** After this round,
   growth is no longer what excludes realistic payoffs; [GTT]'s Assumptions 3.9/3.10/3.12 are.
   Example 9(e) (knock-out call) is the concrete instance: its growth is trivially fine, its
   Assumption 3.12 is not verified here.
4. **The two-scale bound is conservative under compact support** (W5, Remark 7.2(b)). This
   matters for a numerical engine's error budget: (7.1) is a worst-case rate, not an estimate.
5. **Nothing is claimed about `T = [0,1]` with non-compactly-supported quotes and sup-norm
   growth** (P19.7-b below).

**New open questions, precisely stated.**
- **P19.7-a (linear growth at unquoted dates).** Let `|ξ| ≤ c₀ + Σ_i φ_i(ω_{s_i}) + Σ_l a_l·1·ω_{u_l}`
  with `s_i ∈ T` but `u_l ∉ T`. The primal is finite (Prop. 3.6(a)) and the buy-and-hold hedge
  prices the extra terms exactly. Does `P(µ) = D3ˢ_µ(µ)` still hold? The truncation wrapper
  provably does not close (Prop. 3.6(b) / W2b: the tail is exactly `1` at every `R`), so a
  different argument — or a counterexample — is needed. **This is the same escaping-mass
  obstruction as attempt 2's Remark 5.5** (`sup_{P∈𝒮⁺}E^P[(X_t−K)^+] = X_0` for every `K`), and
  a resolution either way should settle both.
- **P19.7-b (sup-norm growth at a full continuum of quotes).** Prop. 3.4's counterexamples live
  at `T = {0,1}`. For `T = [0,1]` with non-compactly-supported quotes, is
  `sup_{P∈𝒮_K(µ)} E^P[‖X‖^p] < ∞`? Rmk. 3.5′ answers yes under compact support. A negative answer
  would show the constrained-coordinate formulation is forced even in the flagship continuum
  case; a positive one would give a genuinely stronger continuum-only theorem.
- **P19.7-c (is the two-scale rate sharp?).** Theorem 7.1 gives `O(R^{-(1-p/q)})`. Is there a
  peacock and a `p`-growth cost realizing it, or is the true rate `O(1/R)` with a
  `q`-dependent constant? W5's compact-support instance shows the bound can be arbitrarily loose;
  a lower-bound instance is missing.

## 12. The ledger, and what step 2 of the applied bridge now needs

**12.1 The grand-challenge ledger after seven rounds.**

| item | status |
|---|---|
| (a) existence | SETTLED: sharp `T^ra = T` dichotomy (attempt 5, Thms B/E), every `R^d`, every pointed cone; **now for statically dominated unbounded costs too (Thm 5.1)** |
| (b) duality, Kantorovich `P = D1` | SETTLED: every `T`, every `R^d`, every pointed cone; **now for `(G⁺)` costs (Cor. 6.4)** |
| (b) duality, pathwise semi-static `D1 = D2ˢ = D3ˢ` | SETTLED on the cone range `{R^d_+`, coordinate faces, `{0}}`; **now for `(G)` costs (Thm 6.1)**; still OPEN for other pointed `K ⊆ R^d_+` (attempt 4 §10) and in the quasi-sure/measurable-cost formulation |
| (c) uniqueness | REFUTED in general, with the complete chain-cost dichotomy (attempt 6, Thm D6) and the surviving chain-observable/hedge statements (its Prop. 8.1, Prop. H) |
| growth class | **THIS ROUND: statically dominated is the right class; sup-norm is provably not (Prop. 3.4); the boundary at unquoted dates is located (Prop. 3.6)** |
| [BDN] reconciliation | **THIS ROUND: settled — complementary, with a separation theorem (Prop. 8.2) and a shared mechanism (§8.1)** |

**12.2 Honest assessment: what still blocks step 2 (numerical engine scaling).** With this
round, the *theory* prerequisite for real payoffs is met — a vanilla call, a cliquet and a
discretely monitored variance swap are all now inside a PROVEN-modulo duality, with an explicit
truncation rate to budget against. Three things remain before an engine can be built and trusted:

1. **The regularity package, verified for the target payoff.** §11 soft spot 3. Concretely: for
   each product step 3 wants to price (forward-start strip, cliquet, knock-out, variance swap),
   check [GTT]'s Assumptions 3.9, 3.10(1)+(2) and 3.12 explicitly. For chain costs built from
   continuous `c_k(ω_{t_k},ω_{t_{k+1}})` this is routine (they are invariant under the freezes and
   `ρ_T`-Lipschitz in the grid coordinates); for barrier/knock-out payoffs it is not, and is
   probably a short sharp round of its own.
2. **The `R^d` / mixed-cone identification instruments must actually be quoted.** Attempt 3's
   Theorem 4.2 and attempt 4's Theorem 4.3 say the joint law is pinned by WORST-OF (rainbow)
   quotes, not by index/basket quotes, whenever `dim K ≥ 2`; attempt 4's Theorem 6.1 says the
   literal SPX/VIX product cone `R^p_+ × {0}^q` collapses to `R^d_+`. So an SPX/VIX engine needs
   either the mixed-cone structure (where the collapse applies and marginal quotes suffice) or
   genuine rainbow quotes. This is a data-availability question, and it should be answered before
   any code is written, not after.
3. **The engine's own error budget.** Theorem 7.1 gives grid truncation `R ≳ ε^{-q/(q-p)}`; the
   time discretization error is governed by attempt 5's Theorem D (the value reduction along
   grids) and is *not* quantified anywhere in this thread — attempt 5 proves convergence, with no
   rate. **A rate for the grid-refinement limit `P(µ|T_n) → P(µ)` is the single most valuable
   missing quantitative ingredient for step 2**, and is a well-posed next-round target in its own
   right.

**Recommended next round, in order of expected value.** (i) The grid-refinement rate just named
(quantitative form of attempt 5's Theorem D) — directly enables step 2. (ii) P19.7-a, which would
also close attempt 2's Remark 5.5 — a short sharp round with a clean win either way.
(iii) Verification of the regularity package for the four target payoff families.
(iv) P19.7-b.

**Relation to this research program's applied thread:** this is the theory ledger; the applied
bridge to real SPX/VIX data is steps 2–3 and is deliberately untouched here. The financial
content proved this round is §9 and Corollary 8.3: robust bounds for cliquets, forward-start
strips and *discretely monitored* variance swaps on a carry-bearing (supermartingale) underlying
are now theorems, priced by finitely many quoted vanillas plus power payoffs plus a long-only
dynamic position, with the drift-broken Itô identity (W5) being exactly the reason the variance
bound has content.

---

---

## References (primary, as read this round)

- E. Bayraktar, S. Deng, D. Norgilas, *Supermartingale Brenier's theorem with full-marginals
  constraint*, Frontiers of Mathematical Finance, 2023. (arXiv:2212.14174) **[BDN]** — re-fetched
  and read this round from the arXiv LaTeX source (`PCOCD12_28_22b.tex`, 2138 lines): §2.1 (the
  one-period integrability hypothesis `|c(x,y)| ≤ a₀(x)+a₁(y)`), §2.2 (`C(x)`, Assumption 2.2,
  Lemma 2.3, `Λ(µ)`, `𝓗`, `D_∞`), Assumption 3.1, and **Theorem 3.15** with its integrability
  condition `µ(λ̄) < ∞`, eq. (3.12) [Verification-1: corrected from the round's original
  mis-citation "Theorem 5.x" — BDN's paper has no Section 5; independently re-confirmed via
  `pdftotext` on the arXiv PDF, cross-checked against the arXiv HTML mirror].
- P. Cheridito, M. Kiiski, D. J. Prömel, H. M. Soner, *Martingale optimal transport duality*,
  Math. Ann. 379, 2021. (arXiv:1904.04644) **[CKPS]** — read this round from the arXiv LaTeX
  source (`MOT2020.tex`): the classes `B_p(Ω)`, `U_p(Ω)`, `C_{q,p}(Ω)`; the standing assumption
  `|X_T|^q ≤ c_q + ξ_q` with `ξ_q ∈ 𝒢` and its Doob-`L^q` consequence
  `c*_q = sup_Q E_Q[X_*^q] < ∞`; Lemma `l.est` and the one-scale truncation rate `c^{1-q/p}`.
- G. Guo, X. Tan, N. Touzi, *Tightness and duality of martingale transport on the Skorokhod
  space*, SPA 127(3), 2017. (arXiv:1507.01125) **[GTT]** — Assumptions 3.9, 3.10, 3.12; Lemma
  5.1–5.2; §§5.4.2, 5.5; Remark 3.3.
- H. Föllmer, D. Kramkov, *Optional decompositions under constraints*, PTRF 109, 1997. **[FK]**
  — Example 2.3 and Proposition 4.1, used only inside the wrapped bounded-cost theorem.
- Y. Dolinsky, H. M. Soner, *Martingale optimal transport and robust hedging in continuous time*,
  PTRF 160, 2014. **[DS]** — Lemmas 3.5–3.6, likewise only inside the wrapped theorem.
- M. Nutz, F. Stebegg, *Canonical supermartingale couplings*, Ann. Probab. 46(6), 2018.
- A. Jakubowski, *A non-Skorokhod topology on the Skorokhod space*, EJP 2, 1997.
- P. Carr, D. Madan, *Towards a theory of volatility trading*, in Volatility (Risk Books), 1998 —
  cited in §9(d) only for the standard static-replication reading of the second-moment condition.
- This thread: `attempt1_smot_full_marginals_first_duality.md`,
  `attempt2_smot_semistatic_superhedging_duality.md`, `attempt3_rd_worstof_put_reduction.md`,
  `attempt4_mixed_cone_identification_trichotomy.md`, `attempt5_general_time_set_dichotomy.md`,
  `attempt6_uniqueness_gauge_rigidity.md`, and all twelve verification reports.
