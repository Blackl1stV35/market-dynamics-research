# Problem 19 — SMOT, layer 2: the pathwise semi-static superhedging duality

**Attempt 2.** Branch `attempts/problem19-smot-pathwise-superhedging`, written 2026-08-22.
Continues attempt 1 (`attempt1_smot_full_marginals_first_duality.md`, branch
`attempts/problem19-smot-full-marginals-duality`), which proved the FIRST (Kantorovich)
duality `P(µ) = D1(µ)` for supermartingale optimal transport on `D([0,1],R)` with up to a
continuum of marginals, and closed with a §9 plan for exactly this round's target.

This round's scoped target and result, in one paragraph:

> **Result (headline). PROVEN-modulo (same class of imported black boxes as [GTT §5]).** For
> supermartingale optimal transport on `Ω⁺ = {ω ∈ D([0,1],R) : ω_0 = 1, ω ≥ 0}` with finitely
> many marginals — and, combining with attempt 1's continuum-to-finite reduction, with a full
> continuum `T = [0,1]` — and a bounded path-dependent reward `ξ` satisfying exactly [GTT]'s
> own cost regularity package (their Assumptions 3.9, 3.10, 3.12), the SECOND duality layer
> holds with no gap:
>
>     P(µ) = D1(µ) = D2ˢ(µ) = D3ˢ(µ),
>
> where `D3ˢ` is the genuinely PATHWISE semi-static robust superhedging price: a static
> portfolio of vanillas at finitely many constrained maturities PLUS a dynamic strategy `H` in
> the underlying that is **sign-constrained, `H ≥ 0` ("no short selling")**, dominating `ξ(ω)`
> at EVERY `ω ∈ Ω⁺`. Three things are new relative to a transcription of [GTT §5]. (i) Attempt
> 1's own conjectured obstruction — [GTT]'s backward-freeze `b_ε` "shifting mass against the
> drift" — is **REFUTED**: any nondecreasing deterministic time change preserves
> supermartingality, so `b_ε` is harmless (§3). (ii) The **real** obstruction is elsewhere and
> is sharp: [GTT]'s Proposition 4.4, which normalizes the static hedge by
> `λ ↦ λ − L(1 + 1·x) ≤ 0`, is free for martingales *because* `E^P[X_t] = X_0` for every model,
> and for supermartingales costs up to `L·Σ_i(1 − m_i)`, `m_i := µ_{t_i}(x)` — a bound that is
> attained — so that it is available **if and only if the peacock has constant means, i.e. iff
> it is a martingale peacock** (Theorem 4.1). Their Lemma 5.1 (reduction to boundedly-supported costs) also fails,
> for a second reason: the Brown–Hobson–Rogers hedge it uses is SHORT (§4.2). (iii) Both are
> repaired by supermartingale-specific one-sided devices with no martingale counterpart: a
> **long-only pathwise Doob maximal inequality** (Lemma 5.1: `D3ˢ(1_{‖X‖≥R}) ≤ X_0/R`, hedge =
> buy `1/R` units at time 0 and liquidate on first touching `R`), an **affine-tail static
> class** replacing the normalization (Proposition 5.3), a **killing device** (killing a
> nonnegative supermartingale at a level keeps it a supermartingale — false for martingales;
> Lemma 5.6), and — the analytic core, and the direct analogue of attempt 1's own one-sided
> truncation fix — the observation that Föllmer–Kramkov's constrained optional decomposition
> with the **cone** `H ∈ [0,n]` (rather than [GTT]'s ball `|H| ≤ n`) has upper variation
> process `n∫dB⁺`, a **one-sided penalty on the upward drift only**, whose near-optimal
> measures are near-SUPERmartingale measures via a one-sided Doob–Meyer split (§6). Four LP
> experiments (§8) confirm every structural ingredient before the proofs were written.

**Status labels** (house convention, unchanged): PROVEN (full proof written here),
PROVEN-modulo (relies on a precisely-cited external theorem used as a black box),
NUMERICAL (machine-checked on discretized instances), OPEN (precisely stated, unresolved).

Code: `research/problem19_mot_duality/p19_pathwise_lp.py`; results
`research/problem19_mot_duality/results/p19_pathwise_results.json` and
`.../p19_pathwise_run_log.txt`.

---

## 0. Scope: what this round does and does not do

Attempt 1 settled, for SMOT with S-usc bounded-above path-dependent costs and marginal
time-sets up to the full continuum: existence of an optimal plan (its Cor. 5.2), the
continuum-to-finite reduction (its Thm 5.3), and the first duality `P(µ) = D1(µ)` (its Thms
6.4/6.5). Its §9 named the sharpest next target: `D1 = D2ˢ = D3ˢ`, the pathwise semi-static
superhedging layer, i.e. the SMOT analogue of [GTT §5] (`D1 = D2 = D3` for martingales). That
is exactly this round.

**In scope.** `Ω = D([0,1],R)`, `d = 1`; the positive-price setting [GTT (2.5)]
(`µ_0 = δ_1`, `supp µ_t ⊆ R_+`) that `D2`/`D3` require already in the martingale case;
`T` finite, then `T = [0,1]`; `ξ` bounded and satisfying [GTT]'s Assumptions 3.9, 3.10(1)+(2),
3.12 verbatim.

**Explicitly out of scope this round** (queued, per the brief): general `T` with right-isolated
points (attempt 1's Rmk 5.4, still OPEN for martingales too); `R^d` (attempt 1's Rmk 6.6);
uniqueness; quasi-sure / merely-measurable costs (the Beiglböck–Nutz–Touzi program, open in
continuous time even for martingales); [BDN]'s unbounded quadratic-variation cost family.

**A note on how the round went.** The brief's step 2 asked to try first "the direct analogy to
attempt 1's own successful fix pattern: replace a two-sided estimate by a one-sided one". That
is precisely what worked (§6) — but *not at the place attempt 1 predicted*. Attempt 1 guessed
the break was at the backward-freeze `b_ε`; §3 proves that guess wrong, §4 locates the two
real breaks, and §5–§6 repair them. Recording the refuted guess explicitly is part of the
result: it removes a false obstruction from the ledger.

## 1. Sources read this round

**[GTT] §5 read in full from the arXiv LaTeX source, not from a paraphrase**, as the brief
required (`arXiv:1507.01125`, e-print source `MT21.tex`, 2459 lines). The architecture of their
`D1 = D3` proof, which this round mirrors and repairs, is:

- §2.2, Def. 2.5: `A` = dynamic strategies = `F`-adapted `H : [0,1]×Ω⁺ → R^d` with
  `t ↦ H_t(ω)` **left-continuous of bounded variation**, such that `(H·X)` is a supermartingale
  under every `P ∈ M⁺`; the integral is defined pathwise by parts,
  `(H·X)_t := H_t·X_t − H_0·X_0 − ∫_0^t X_u·dH_u` [GTT (2.7)].
  `D3(µ) := inf{µ(λ) : (λ,H) ∈ Λ^T×A, λ(ω) + (H·X)_1(ω) ≥ ξ(ω) ∀ω ∈ Ω⁺}`.
  `D2(µ)` is the same with `(H·X)` replaced by an arbitrary `M⁺`-supermartingale `S`, `S_0 = 0`
  (their Rmk 2.4 flags that aggregating `S` into `(H,A)` is not known — the quasi-sure issue).
- §4.3, Prop. 4.4: **reduction of the static hedge** to `Λ^T_lip` (Lipschitz, boundedly
  supported), via `λ^L_{t_i}(x) := λ_{t_i}(x) − L(1 + 1·x) ≤ 0` on `R^d_+` followed by
  `λ^{L,R} := λ^L·χ_R ↓ λ^L` and monotone convergence. *This is the step that breaks* (§4.1).
- §5.1, Lemma 5.1: **reduction of `ξ` to boundedly supported**, via the Brown–Hobson–Rogers
  pathwise inequality. *This is the second step that breaks* (§4.2). Lemma 5.2: `ξ_R := ξ·χ_R(‖ω‖)`
  inherits Assumptions 3.9/3.10 and satisfies the one-sided `ρ_T`-condition (5.2). Purely
  pathwise; transfers verbatim.
- §5.2–§5.3: reduce to the **unconstrained** duality `P(ζ) = D(ζ)` (no marginals); introduce the
  `δ`-time-extension `Ω^δ = D([0,1+δ])`, `t_i^δ = (1+δ)t_i`, `ζ^δ(ω^δ) := ζ(ω^δ_{(1+δ)·})`, and
  the auxiliary dual `D^c_δ` which need only dominate on paths continuous at the `t_i^δ`.
  Lemma 5.5: `D^c_δ ≤ P_δ` (the hard half, §5.4). Lemma 5.6: `liminf_{δ↓0} D^c_δ ≥ D(ζ)` and
  `limsup_{δ↓0} P_δ ≤ P(ζ)`. **The `b_ε` backward freeze enters only here** — pathwise through
  Assumption 3.10(2), and at the level of measures through the nondecreasing time change
  `ω^{δ',δ}`. Both are fine for supermartingales (§3).
- §5.4.1, Prop. 5.8: the **analytic core**. On a countable discretized path space `Ω̂^{(n)}`
  with a dominating measure `P̂`, constrain the integrand to `‖ĥ‖ ≤ n` and invoke
  **[FK, Ex. 2.3 + Prop. 4.1]** to get
  `D̂^{(n)}(ζ) = sup_{Q ∈ P̂} E^Q[ζ − n Σ_k |X_{τ̂_{k−1}} − E^Q[X_{τ̂_k}|F_{τ̂_k−}]|]`;
  the penalty being two-sided forces near-optimal `Q` to be near-MARTINGALE measures; a
  Doob–Meyer split `X = M^Q − A^Q` with `E‖A^Q‖ ≤ 1/n` then transfers the value to a martingale
  measure `P_n = Q_n∘(M^{Q_n})^{-1}`.
- §5.4.2, Prop. 5.9: the pathwise **lifting** `π̂` (Dolinsky–Soner Lemmas 3.5–3.6) with
  `ρ_T(ω, π̂(ω)) ≤ C2^{-n}(1+‖ω‖)`, `|(H·ω)_1 − (ĥ(π̂ω)·π̂ω)_1| ≤ Cn2^{-n}` and `‖π̂ω‖ ≤ ‖ω‖`;
  gives `liminf_n D̂^{(n)} ≥ D^c`. Purely pathwise.
- §5.5, Lemmas 5.10–5.12: prove Prop. 5.4(i) (`ζ^δ` inherits the assumptions). **Verified this
  round to contain zero occurrences of the word "martingale"** — it is entirely about paths, the
  S-topology and the time changes, and transfers verbatim.

**[FK] read this round in the original.** Their Example 2.3 is stated for the ASYMMETRIC
constraint set `H = {r : −q' ≤ r ≤ q}` and gives the upper variation process
`Ã_S(t) = ∫_0^t q_s dB_s^+ + ∫_0^t q'_s dB_s^-` where `Z = M + B` is the canonical
decomposition. [GTT] use only the symmetric specialization `q = q' = n`. **Setting `q' = 0`
gives the no-short-selling cone and a one-sided penalty on the upward drift** — this is the
single most important reading of the round, and it means the key input needs no new functional
analysis. Their Prop. 4.1 requires the claim `f ≥ 0` and
`sup_{Q∈P_S} E^Q[(f − Ã_S)^+] < ∞`; both are arranged below by boundedness plus an additive
constant.

**[BDN]** re-consulted for the dual class only: their `D∞` is exactly a static calendar of
vanillas plus `H ≥ 0` predictable ("no short-selling"), with weak duality for general costs.
Their strong duality is for one specific Spence–Mirrlees cost family under heavy marginal
regularity; the theorem below is complementary (bounded S-usc costs, no marginal regularity),
as attempt 1 §7 already recorded.

## 2. Setting, the three duals, and the admissibility class

We keep attempt 1's notation. `Ω := D([0,1],R)`, canonical process `X`, `F = (F_t)`,
`𝒮 ⊆ 𝒫(Ω)` the supermartingale measures (attempt 1, Def. 2.1), `≤_cd` the convex-decreasing
order and `𝒫^T_cd` the PCOCDs (attempt 1, Def. 2.2), `Λ` the continuous linear-growth
functions, `Λ^T` the finite static portfolios, `D1` as in attempt 1 (2.2).

**Definition 2.1 (positive-price setting).**
`Ω⁺ := {ω ∈ Ω : ω_0 = 1, ω_t ≥ 0 ∀t}`, `𝒮⁺ := {P ∈ 𝒮 : P(Ω⁺) = 1}`, and
`𝒮⁺(µ) := 𝒮(µ) ∩ 𝒮⁺`. Standing marginal condition, exactly [GTT (2.5)]:
`µ_0 = δ_1` and `supp(µ_t) ⊆ R_+` for all `t ∈ T`. (Attempt 1's Example 3.1 showed `0 ∈ T` is
not cosmetic for supermartingales; here it is automatic.) `𝒮⁺(µ) ≠ ∅` whenever `µ ∈ 𝒫^T_cd`
satisfies this: the one-period Strassen couplings of Nutz–Stebegg between measures carried by
`R_+` are themselves carried by `R_+ × R_+`, and the piecewise-constant Markov concatenation
stays in `Ω⁺`.

**Definition 2.2 (admissible dynamic strategies; the second and third SMOT duals).**
`𝒜ˢ` is the set of `H : [0,1]×Ω⁺ → R` that are `F`-adapted, with `t ↦ H_t(ω)` left-continuous
of bounded variation for every `ω`, and such that `(H·X)` (defined pathwise by (2.7)) is a
`P`-supermartingale for every `P ∈ 𝒮⁺`. Let `𝒮𝓂ˢ_0` be the set of processes `S` that are
`P`-supermartingales for every `P ∈ 𝒮⁺` (universally-filtration-adapted, as [GTT, Def. 2.3])
with `S_0 = 0`. For `µ` as in Definition 2.1,

    D2ˢ(µ) := inf{ µ(λ) : (λ,S) ∈ Λ^T × 𝒮𝓂ˢ_0,  λ(ω) + S_1(ω) ≥ ξ(ω) ∀ω ∈ Ω⁺ },   (2.1)
    D3ˢ(µ) := inf{ µ(λ) : (λ,H) ∈ Λ^T × 𝒜ˢ,     λ(ω) + (H·X)_1(ω) ≥ ξ(ω) ∀ω ∈ Ω⁺ }. (2.2)

**Lemma 2.3 (nonnegativity, the `𝒮⁺`-reduction of `D1`, and the weak-duality chain). PROVEN.**
Let `µ` be as in Definition 2.1 and let `ξ` be bounded above and satisfy attempt 1's
Assumption 6.1 (= [GTT] Assumptions 3.9 and 3.10(1)), so that attempt 1's first duality
`P(µ) = D1(µ)` is available. Then:
(i) `𝒮(µ) = 𝒮⁺(µ)`;
(ii) writing `I(λ) := sup_{P∈𝒮⁺} E^P[ξ(X) − λ(X)]` and `J(λ) := µ(λ) + I(λ)`,

    D1(µ) = inf_{λ ∈ Λ^T} J(λ);                                                          (2.3)

(iii) `P(µ) ≤ D1(µ) ≤ D2ˢ(µ) ≤ D3ˢ(µ)`.

*Proof.* (i) If `P ∈ 𝒮(µ)` then `X_1` has law `µ_1` carried by `R_+`, so `X_1 ≥ 0` `P`-a.s.;
the supermartingale property gives `X_t ≥ E^P[X_1|F_t] ≥ 0` for every `t`, and right-continuity
makes the exceptional set `t`-independent; `X_0 = 1` since `µ_0 = δ_1`. Hence `P(Ω⁺) = 1`.
(*This is a supermartingale-specific gift: for martingales the same conclusion holds with
`X_t = E[X_1|F_t]`, but the supermartingale inequality points the right way too.*)
(ii) Attempt 1's `D1` has the inner supremum over all of `𝒮`, so (2.3)'s right side, call it
`D1⁺(µ)`, satisfies `D1⁺(µ) ≤ D1(µ)`. Conversely, by the minimax inequality and then by
restricting to `P ∈ 𝒮⁺(µ)` (nonempty by Definition 2.1), for which `E^P[λ(X)] = µ(λ)`,

    D1⁺(µ) = inf_λ sup_{P∈𝒮⁺}{µ(λ) + E^P[ξ−λ]} ≥ sup_{P∈𝒮⁺} inf_λ {µ(λ) + E^P[ξ−λ]}
           ≥ sup_{P∈𝒮⁺(µ)} E^P[ξ] = P(µ) = D1(µ),

the last equality being attempt 1's Theorem 6.4 (finite `T`) or 6.5 (`T = [0,1]`) and the one
before it (i). Hence `D1⁺ = D1`. (This mirrors [GTT, Prop. 4.4]'s first display, which likewise
uses their own first duality to replace `M` by `M⁺`.)
(iii) `P ≤ D1` is attempt 1, Def. 2.5. For `D1 ≤ D2ˢ`: if `λ(ω)+S_1(ω) ≥ ξ(ω)` on `Ω⁺` then
for every `P ∈ 𝒮⁺`, `E^P[ξ − λ(X)] ≤ E^P[S_1] ≤ S_0 = 0`, so `I(λ) ≤ 0` and, by (2.3),
`D1(µ) ≤ µ(λ)`; take the infimum. For `D2ˢ ≤ D3ˢ`: if `H ∈ 𝒜ˢ` then `S := (H·X)` lies in
`𝒮𝓂ˢ_0` by definition of `𝒜ˢ`. ∎

*Consequence used throughout:* to prove `P = D1 = D2ˢ = D3ˢ` it suffices to prove
**`D3ˢ(µ) ≤ D1(µ)`**, since attempt 1 already gives `P = D1`. In particular the second dual
`D2ˢ` comes for free and no measurable-selection/dynamic-programming apparatus
(Neufeld–Nutz, [GTT §4.3]) is needed — a simplification over [GTT]'s route, which proves
`D1 = D2` separately.

**Proposition 2.4 (the admissibility class is exactly "long only"). PROVEN.**
(i) If `H` is `F`-adapted, left-continuous of bounded variation, bounded, `H ≥ 0`, and `(H·X)`
is bounded from below, then `H ∈ 𝒜ˢ`.
(ii) Conversely, if `H ∈ 𝒜ˢ` then `H_s(ω) ≥ 0` for every `s ∈ (0,1]` and every nonincreasing
`ω ∈ Ω⁺`.

*Proof.* (i) Write `X = M − A` under `P ∈ 𝒮⁺` (Doob–Meyer for the càdlàg supermartingale `X`,
`A` predictable nondecreasing, `A_0 = 0`). `H` is predictable (left-continuous adapted) and
locally bounded, so `(H·X) = (H·M) − (H·A)`; `(H·M)` is a local martingale and `(H·A)` is
nondecreasing because `H ≥ 0` and `dA ≥ 0`. Hence `(H·X)` is a local supermartingale; being
bounded below it is a supermartingale (Fatou).
(ii) Fix a nonincreasing `ω ∈ Ω⁺` and `s ∈ (0,1]` with `ω_s < ω_{s−}`, i.e. `c := ω_{s−} − ω_s > 0`.
`δ_ω ∈ 𝒮⁺` (a deterministic nonincreasing nonnegative path starting at 1 is a supermartingale).
Under a Dirac measure the supermartingale property of `(H·X)` says exactly that
`t ↦ (H·ω)_t` is nonincreasing; its jump at `s` is `H_s(ω)(ω_s − ω_{s−}) = −c·H_s(ω)`, so
`H_s(ω) ≥ 0`. Since `ω` may be taken constant `= 1` on `[0,s)` and `H_s` depends only on
`ω|_{[0,s)}`, this pins `H_s ≥ 0` on every path that is nonincreasing up to `s`; iterating over
the jump times of a general nonincreasing path gives the claim. ∎

Part (ii) is the analytic counterpart of attempt 1's E2 numerical observation ("the discrete
`H ≥ 0` no-short-selling dual structure emerging unprompted") and of [BDN]'s definition of
their dual class. §8's experiment E4 shows the same sign structure again and, more sharply,
that dropping the constraint makes `D3` collapse to `−∞`.

## 3. Attempt 1's conjectured obstruction (the backward freeze `b_ε`) is REFUTED

Attempt 1 §9 wrote: "the supermartingale version of [GTT]'s Assumption 3.10(2)
(backward-freeze) must be re-checked, since backward freezing shifts mass AGAINST the drift."
The brief repeats this as "the precise obstruction". It is not an obstruction. Recall
[GTT (3.4)–(3.5)]: for `ε = (ε_1,…,ε_m) ∈ R^m_+` with `|ε| < Δ_T`,

    f_ε(t) := Σ_i 1_{(t_{i−1},t_i]}(t)·( t_{i−1} + (Δt_i/(Δt_i−ε_i))·(t − t_{i−1} − ε_i)^+ ),
    b_ε(t) := Σ_i 1_{(t_{i−1},t_i]}(t)·( t_i − ( Δt_i − (Δt_i/(Δt_i−ε_i))(t − t_{i−1}) )^+ ).

Both are nondecreasing with `f_ε(t_i) = b_ε(t_i) = t_i`; `f_ε(t) ≤ t` freezes `ω` at its value
`ω_{t_{i−1}}` on `[t_{i−1}, t_{i−1}+ε_i)` (looking BACKWARD in time for the value), while
`b_ε(t) ≥ t` freezes `ω` at `ω_{t_i}` on `[t_i − ε_i, t_i]` (looking FORWARD). The worry is that
for a supermartingale the forward look-up systematically substitutes a *smaller* value, so that
`ω ↦ ω∘b_ε` "moves mass against the drift". It does — and it does not matter:

**Lemma 3.1 (deterministic time changes preserve supermartingality, in both directions).
PROVEN.** Let `P ∈ 𝒮` and let `θ : [0,1] → [0,1]` be nondecreasing (no relation to the identity
assumed). Then `P∘(X∘θ)^{-1} ∈ 𝒮`. If moreover `θ(t_i) = t_i` for `t_i ∈ T`, then
`P ∈ 𝒮(µ) ⟹ P∘(X∘θ)^{-1} ∈ 𝒮(µ)`; and if `P ∈ 𝒮⁺` and `θ(0) = 0` then
`P∘(X∘θ)^{-1} ∈ 𝒮⁺`.

*Proof.* Put `Y_s := X_{θ(s)}` and `𝒢_s := σ(Y_u : u ≤ s)`. Since `θ` is nondecreasing,
`θ(u) ≤ θ(s)` for `u ≤ s`, hence `𝒢_s ⊆ F_{θ(s)}`. For `s ≤ t`, the tower property and the
supermartingale property of `X` between `θ(s) ≤ θ(t)` give

    E[Y_t | 𝒢_s] = E[ E[X_{θ(t)} | F_{θ(s)}] | 𝒢_s ] ≤ E[ X_{θ(s)} | 𝒢_s ] = Y_s,

`Y_s` being `𝒢_s`-measurable; integrability is inherited (`E|Y_s| = E|X_{θ(s)}| < ∞`).
Marginals: `Y_{t_i} = X_{θ(t_i)} = X_{t_i}`. Positivity and `Y_0 = X_{θ(0)} = X_0 = 1` are
immediate. ∎

**Nothing in the proof uses `θ ≤ id` or `θ ≥ id`** — only monotonicity, which is what makes the
time-changed filtration sit inside the original one at the right index. This covers, at one
stroke, every measure-level use of a freeze in [GTT §§4–5] and in attempt 1:

**Proposition 3.2 (all four freeze/extension maps are harmless for SMOT). PROVEN.**
(i) `f_ε` (attempt 1's Prop. 6.2(i), used for the `W1^T`-usc of `µ ↦ P(µ)`): Lemma 3.1 with
`θ = f_ε`.
(ii) `b_ε` at the level of measures: Lemma 3.1 with `θ = b_ε`.
(iii) The `δ'/δ` extension map of [GTT, Lemma 5.6(ii)],
`ω^{δ',δ}_t := ω^δ_{(t − t_i^{δ'} + t_i^δ)∧t_{i+1}^δ}` on `[t_i^{δ'}, t_{i+1}^{δ'}]`, is a
nondecreasing time change from `[0,1+δ']` onto `[0,1+δ]` sending `t_i^{δ'} ↦ t_i^δ` (for
`δ < δ'` one has `t_{i+1}^{δ'} − t_i^{δ'} > t_{i+1}^δ − t_i^δ`, so the `∧` binds at the right
endpoint and the map is a backward freeze there): Lemma 3.1 again.
(iv) The map `ω ↦ ω^{δ,0}` of [GTT, Lemma 5.6(i)], used to turn a `δ`-superhedge into a
`0`-superhedge: same.
(v) `b_ε` at the level of the COST — [GTT]'s Assumption 3.10(2) — is a hypothesis on `ξ` alone,
a purely pathwise modulus estimate with no probabilistic content whatsoever. Every example
[GTT] verify it for (functions of `ω_1`, of `∫_0^1 φ(t,ω_t)dt`, usc functions of finitely many
`ω_{t_i}`, minus lookback-type S-lsc functionals) satisfies it verbatim here, since the class
of paths is smaller (`Ω⁺ ⊆ Ω`).

**Verdict on attempt 1's §9 conjecture: REFUTED (PROVEN).** The intuition ("supermartingale
conditional expectations drift one way, so time-reversal-like operations should break") is
misapplied: `b_ε` is not a time reversal, it is a nondecreasing reparametrization, and the
supermartingale inequality is invariant under those. Removing this false obstruction is a
prerequisite for finding the true ones, which are in a completely different place.

## 4. The two REAL obstructions, located precisely

### 4.1 [GTT, Prop. 4.4] — the static-hedge normalization — fails, and sharply

Throughout §4–§7, `T = {0=t_0<…<t_m=1}` is finite, `µ ∈ 𝒫^T_cd` satisfies Definition 2.1,
`m_i := µ_{t_i}(x) ∈ [0,1]` (nonincreasing in `i`, `m_0 = 1`), and for `λ ∈ Λ^T`

    I(λ) := sup_{P ∈ 𝒮⁺} E^P[ ξ(X) − λ(X) ],     J(λ) := µ(λ) + I(λ),    D1(µ) = inf_{λ∈Λ^T} J(λ),

the last identity being Lemma 2.3(ii).

[GTT]'s Proposition 4.4 reduces `Λ^T` to `Λ^T_lip` (Lipschitz and boundedly supported) in three
moves: (a) subtract `L(1 + 1·x)` from each `λ_{t_i}` to make it `≤ 0` on `R^d_+`; (b) multiply by
a cutoff `χ_R`, which now *increases* `λ^L` pointwise, so `I` decreases and monotone convergence
recovers the limit; (c) mollify. Move (a) is free for martingales because
`E^P[1·X_{t_i}] = 1·X_0 = d = µ_{t_i}(1·x)` for **every** `P ∈ M⁺` **and** for `µ` — the linear
payoff is priced identically by every model. That identity is exactly what a supermartingale
destroys.

**Theorem 4.1 (sharp failure of the normalization). PROVEN.** Let `λ ∈ Λ^T`, `L ≥ 0`, and
`λ^L_{t_i}(x) := λ_{t_i}(x) − L(1+x)`. Write `A(P) := E^P[ξ(X) − λ(X)]` and
`c(P) := Σ_{i=0}^m ( E^P[X_{t_i}] − m_i )`. Then

    J(λ^L) = µ(λ) + sup_{P∈𝒮⁺} { A(P) + L·c(P) }.                                       (4.1)

Moreover:
(i) `sup_{P∈𝒮⁺} c(P) = Σ_{i=0}^m (1 − m_i) ≥ 0`, attained at `δ_{ω≡1} ∈ 𝒮⁺`, because
`E^P[X_t] ≤ E^P[X_0] = 1` for every `P ∈ 𝒮⁺` and every `t`;
(ii) hence `J(λ^L) ≤ J(λ) + L·Σ_i(1 − m_i)`, and this bound is ATTAINED: for `ξ ≡ 0` and
`λ ≡ 0` one has `J(0) = 0` while `J(0^L) = L·Σ_i(1−m_i)`. So as soon as some `m_i < 1` the
normalization changes the objective by an amount that grows without bound in `L`, and `L` must
be taken large (it is the linear-growth constant of `λ`);
(iii) `J(λ^L) ≤ J(λ)` for every `λ ∈ Λ^T`, every `L ≥ 0` and every `ξ` **if and only if**
`m_i = 1` for all `i` — equivalently, iff `µ` is a peacock in the CONVEX order, i.e. a
MARTINGALE peacock.

*Proof.* (4.1): `µ(λ^L) = µ(λ) − LΣ_i(1+m_i)` while
`E^P[ξ − λ^L(X)] = A(P) + LΣ_i(1 + E^P[X_{t_i}])` for every `P`; the `LΣ_i 1` terms cancel.
(i) is the supermartingale mean inequality plus the deterministic path `ω ≡ 1`, which lies in
`Ω⁺` and has `E[X_{t_i}] = 1`. (ii): from (4.1),
`J(λ^L) ≤ µ(λ) + sup_P A(P) + L·sup_P c(P) = J(λ) + LΣ_i(1−m_i)`; the case `ξ = λ = 0` gives
`A ≡ 0`, `J(0) = 0` and `J(0^L) = L·sup_P c(P) = LΣ_i(1−m_i)` exactly.
(iii) "⟸": if `m_i = 1` for all `i` then `c(P) ≤ 0` for every `P ∈ 𝒮⁺`, so (4.1) gives
`J(λ^L) ≤ J(λ)` — which is the direction [GTT] need. "⟹": if `m_{i_0} < 1` then (ii) exhibits
`ξ, λ, L` with `J(λ^L) > J(λ)`. Finally `m_i = 1` for all `i`, together with
`µ_0 ≤_cd µ_{t_i}`, is equivalent to `µ_0 ≤_cx µ_{t_i}` (for convex `φ` with bounded slope,
`φ − cx` is convex nonincreasing for `c ≥ sup φ'`, and the linear parts cancel when the means
agree), i.e. to `µ` being a peacock in the convex order; by Kellerer/Strassen those are exactly
the marginal families of martingales. ∎

*What is used downstream is only (ii): the normalization can, and in the worst case does, cost
`L·Σ_i(1−m_i)`, so the reduction cannot be run this way. Note also that no rescaling escapes
this: (iii) says the obstruction is precisely the strict supermartingale drift.*

**Numerical confirmation (§8, E6).** On the test instance, `sup_{P∈𝒮⁺} E^P[X_t] = 1` at every
`t` (LP, exact) while `m_t = (1, .95, .90, .8505, .8027)`; the per-unit-`L` cost of the
normalization is `Σ_t(1 − m_t) = 0.4968 > 0`.

**Honest labelling.** What Theorem 4.1 establishes is that [GTT]'s *argument* for Prop. 4.4 has
no SMOT analogue, sharply. It does NOT establish that the *conclusion* fails. §5.3 recovers a
weaker but sufficient conclusion by a different route, in which each `λ_{t_i}` keeps an AFFINE
TAIL. Whether the affine tail can be removed — i.e. whether `D1(µ)` equals the infimum over
BOUNDED static portfolios — is left **OPEN** (Remark 5.5).

### 4.2 [GTT, Lemma 5.1] — the reduction to boundedly supported costs — also fails

[GTT] reduce a bounded `ξ` to the boundedly supported `ξ_R := ξ·χ_R(‖ω‖)` by bounding
`D3(µ, 1_{‖X‖≥R})`, using the Brown–Hobson–Rogers pathwise inequality
`1_{‖ω‖≥R} ≤ (|ω_1|−K)^+/(R−K) + 1_{‖ω‖≥R}(R−ω_1)/(R−K)`. Reading the second term as a hedge:
`1_{τ_R≤1}(R − ω_1) = −(H·ω)_1` with `H = 1_{(τ_R,1]}`, i.e. the hedger's strategy is
`H = −1_{(τ_R,1]}/(R−K) ≤ 0` — **a short position in the underlying, opened when the barrier is
touched.** By Proposition 2.4(ii) that strategy is not in `𝒜ˢ`, so this route is closed for
supermartingales. (It is also wasteful: its bound involves the tail `µ_1((x−R/2)^+)` of the
terminal marginal.) §5.1 replaces it by something strictly better and specific to
supermartingales.

## 5. Three supermartingale-specific repairs

All three exploit one-sidedness, in the same spirit as attempt 1's Theorem 4.3 (one-sided
truncation `X ∧ R`), and none has a martingale counterpart.

### 5.1 A long-only pathwise Doob maximal inequality

For `R > 1` let `τ_R(ω) := inf{t ∈ [0,1] : ω_t ≥ R}` (`:= +∞` if there is no such `t`), a
stopping time for the right-continuous filtration.

**Lemma 5.1 (long-only barrier hedge). PROVEN.** Let `R > 1` and
`H^R := (1/R)·1_{(0, τ_R∧1]}`. Then `H^R ∈ 𝒜ˢ`, `H^R ≥ 0`, and for every `ω ∈ Ω⁺`

    (1/R) + (H^R·ω)_1  ≥  1_{{‖ω‖ ≥ R}} .                                                (5.1)

Consequently `D3ˢ(µ, 1_{‖X‖≥R}) ≤ 1/R = X_0/R` for every `µ`, and the bound is sharp:
`sup_{P∈𝒮⁺} P(‖X‖ ≥ R) = 1/R` (Doob's maximal inequality for nonnegative supermartingales,
with equality in the limit).

*Proof.* `H^R` is nonnegative, of bounded variation, left-continuous in `t`, and adapted
(`{t ≤ τ_R} ∈ F_{t−}`); `(H^R·ω)_t = (ω_{t∧τ_R} − 1)/R ≥ −1/R` is bounded below, so
`H^R ∈ 𝒜ˢ` by Proposition 2.4(i). For (5.1): if `‖ω‖ < R` then `τ_R > 1` and
`(H^R·ω)_1 = (ω_1 − 1)/R ≥ −1/R` because `ω_1 ≥ 0`, so the left side is `≥ 0`. If `‖ω‖ ≥ R`
then `τ_R ≤ 1` and `ω_{τ_R} ≥ R`, so `(H^R·ω)_1 = (ω_{τ_R} − 1)/R ≥ (R−1)/R` and the left side
is `≥ 1`. Sharpness is the standard Doob bound `P(sup_{t≤1}X_t ≥ R) ≤ X_0/R` for a nonnegative
càdlàg supermartingale, with the extremal model "jump to `R` with probability `1/R` at time
`0+`, otherwise to `0`". ∎

The financial reading: to superhedge a digital on the running maximum you buy `1/R` units of the
underlying at time `0` and liquidate the instant the barrier is touched — **a long-only, purely
dynamic hedge, using no options at all.** Compare [GTT]'s route, which needs a short position
*and* a call on `X_1` *and* the terminal marginal's tail. Experiment E7 (§8) reproduces
`1/R` as the exact LP value for `R ∈ {1.5, 2}`.

**Corollary 5.2 (reduction of `ζ` to boundedly supported, for SMOT). PROVEN.** Let
`0 ≤ ζ ≤ 1` be measurable and `ζ_R := ζ·χ_R(‖·‖)` with `χ_R` as in [GTT §5.1]. Then, writing
`Dˢ(·)` for the unconstrained pathwise dual of §7 (or `D3ˢ(µ,·)`),
`Dˢ(ζ_R) ≤ Dˢ(ζ) ≤ Dˢ(ζ_R) + 1/R`, hence `Dˢ(ζ) = lim_{R→∞} Dˢ(ζ_R)`.

*Proof.* `ζ_R ≤ ζ ≤ ζ_R + 1_{‖ω‖≥R}` pointwise; `Dˢ` is monotone and subadditive; apply
Lemma 5.1. ∎

### 5.2 The affine-tail static class

**Definition.** `Λ^T_aff` is the set of `λ = (λ_{t_i})_{i≤m} ∈ Λ^T` such that each `λ_{t_i}`
is Lipschitz on `R_+` and coincides with an affine function `a_i + b_i x` with slope `b_i ≥ 0`
outside a compact set. (Off `R_+` extend by the value at `0`; only `R_+` matters.)

**Proposition 5.3 (the reduction that replaces [GTT, Prop. 4.4]). PROVEN.** For every
`µ` as in Definition 2.1 and every `ξ` as in Lemma 2.3 (so that `J` and (2.3) are available),

    D1(µ) = inf_{λ ∈ Λ^T_aff} J(λ).

*Proof.* "`≤`" is trivial (`Λ^T_aff ⊆ Λ^T`). For "`≥`", fix `λ ∈ Λ^T` and `ε > 0`.
*Step 1 (Lipschitz).* Let `C` be a linear-growth constant of `λ`, so `|λ_{t_i}(x)| ≤ C(1+x)`
on `R_+`. For `k > C` the sup-convolution `λ^k_{t_i}(x) := sup_{y≥0}{λ_{t_i}(y) − k|x−y|}` is
finite, `k`-Lipschitz, `≥ λ_{t_i}`, of the same linear growth, and decreases pointwise to
`λ_{t_i}` as `k ↑ ∞` (continuity of `λ_{t_i}`). Since `λ^{C+1}_{t_i}` has linear growth and
`µ_{t_i}` has a finite first moment, dominated convergence gives `µ(λ^k) → µ(λ)`; and
`λ^k ≥ λ` gives `I(λ^k) ≤ I(λ)`. Choose `k` with `µ(λ^k) ≤ µ(λ) + ε/2`; then
`J(λ^k) ≤ J(λ) + ε/2`. Rename `λ := λ^k` (now Lipschitz, linear-growth constant still `C'`
say).
*Step 2 (affine tail).* Let `χ_{R} ∈ C(R_+;[0,1])` be `1` on `[0,R]`, `0` on `[R+1,∞)`, and set

    λ^{(R)}_{t_i}(x) := C'(1 + x) + ( λ_{t_i}(x) − C'(1+x) )·χ_R(x),    x ≥ 0.

Since `λ_{t_i}(x) − C'(1+x) ≤ 0` and `χ_R ≤ 1`, we get `λ^{(R)}_{t_i} ≥ λ_{t_i}` pointwise on
`R_+`, hence `I(λ^{(R)}) ≤ I(λ)`. It is Lipschitz, and equals `C'(1+x)` for `x ≥ R+1`: slope
`b_i = C' ≥ 0`. So `λ^{(R)} ∈ Λ^T_aff`. Finally

    µ(λ^{(R)}) − µ(λ) = Σ_i ∫ ( C'(1+x) − λ_{t_i}(x) )(1 − χ_R(x)) dµ_{t_i}
                      ≤ Σ_i ∫_{(R,∞)} 2C'(1+x) dµ_{t_i}  →  0   (R → ∞),

by integrability of `µ_{t_i}`. Pick `R` making it `≤ ε/2`; then `J(λ^{(R)}) ≤ J(λ) + ε/2`. ∎

**Remark 5.4 (why the affine tail survives, and must).** The proof replaces [GTT]'s
model-invariance identity (`E^P[X_{t_i}] ≡ X_0`) by pure DOMINATION plus `µ`-integrability:
`λ^{(R)} ≥ λ` makes the inner supremum decrease *for every* `P ∈ 𝒮⁺`, with no need to price the
linear payoff consistently. The price is that the linear part `C'(1+x)` cannot be cut off — it
is what dominates `λ` at infinity. Financially this is the correct picture: for a
dividend-paying (supermartingale) underlying, a static long position in the asset at maturity
`t_i` costs `m_i < 1 = X_0` and is *strictly cheaper* than the long-only dynamic replication
(buy-and-hold, cost `X_0`); the static book genuinely needs its linear component.

**Remark 5.5 (OPEN).** Is `D1(µ) = inf{J(λ) : λ ∈ Λ^T, each λ_{t_i} BOUNDED}`? For martingales
this follows from [GTT, Prop. 4.4]. For supermartingales, Theorem 4.1 removes the standard
argument, and Proposition 5.3 only gets as far as affine tails. Heuristically the adversary
`P ∈ 𝒮⁺` never gains from putting mass far out (Markov: `P(X_t ≥ v) ≤ 1/v`, and `ξ` is
bounded), which suggests the answer is yes; but the escaping-mass phenomenon of attempt 1's
Example 3.2 means `sup_{P∈𝒮⁺}E^P[(X_t − K)^+] = X_0 = 1` for EVERY `K`, so no uniform-
integrability route is available and the question is genuinely delicate. Nothing below depends
on it.

### 5.3 The killing device

**Lemma 5.6 (killing a nonnegative supermartingale at a level). PROVEN.** Let `P ∈ 𝒮⁺`,
`R > 1`, `τ := τ_R`, and define `Y_t := X_t·1_{{t < τ}}` (so `Y = X` before the barrier and
`Y ≡ 0` from `τ` on). Then:
(i) `Y` is a càdlàg `P`-supermartingale with `Y_0 = 1`, `0 ≤ Y ≤ X`, and `‖Y‖ ≤ R`;
(ii) `P(Y ≠ X` on `[0,1]) = P(τ ≤ 1) ≤ 1/R`;
(iii) hence `P∘Y^{-1} ∈ 𝒮⁺` and it is carried by `{ω ∈ Ω⁺ : ‖ω‖ ≤ R}`.

*Proof.* `Y = X^{τ} − K` with `K_t := X_{τ}·1_{{t ≥ τ}}`. `X^τ` is a supermartingale (optional
stopping); `K` is adapted, nonnegative, nondecreasing in `t`, `K_0 = 0` (as `τ > 0` because
`R > 1 = X_0` and `X` is right-continuous), and integrable since
`E[X_τ 1_{τ≤1}] ≤ E[X_0] = 1` by optional sampling for nonnegative supermartingales. A
supermartingale minus an adapted integrable nondecreasing process null at `0` is a
supermartingale. `Y_t < R` for `t < τ` by definition of `τ`, and `Y_t = 0` afterwards. (ii) is
Doob's maximal inequality. ∎

**This is where supermartingales are strictly better behaved than martingales**: killing (or
stopping-and-sending-to-zero) is an operation that preserves `𝒮⁺` but destroys the martingale
property. It converts an arbitrary model into a uniformly bounded one at a cost of at most
`(2‖ζ_0‖ + c_2)/R` in the objective (Proposition 7.2 below), which is exactly what is needed to
remove the affine tails' unboundedness from the analytic machinery.

## 6. The analytic core: a ONE-SIDED Föllmer–Kramkov penalty

This is the step the brief anticipated ("wherever [GTT]'s proof uses a two-sided estimate that
relies on martingale conditional-expectation identities, try replacing it with a one-sided
one"). It works, and — pleasingly — needs no new functional analysis at all, because
[FK, Example 2.3] is already stated for asymmetric constraint sets.

**Setting (identical to [GTT §5.4.1] except for the constraint set).** Fix `n ∈ N` and let
`Ω̂ = Ω̂^{(n)} ⊆ Ω⁺` be [GTT]'s countable set of piecewise-constant paths with the prescribed
time/space grids (their Definition 5.7), `P̂` a probability on `Ω⁺` carried by `Ω̂` charging
every atom, `F̂` the `P̂`-completion of `F`, and `0 < τ̂_1(ω) < … < τ̂_{K_m+m−1}(ω) < 1` the jump
times, `τ̂_0 := 0`, `τ̂_{K_m+m} := 1`. Put

    Ĥ^{(n),s} := { ĥ : [0,1]×Ω⁺ → R  F̂-predictable with 0 ≤ ĥ ≤ n },     (the CONE, not the ball)
    Â^{(n),s} := { ĥ ∈ Ĥ^{(n),s} : (ĥ·X)_t ≥ K  ∀t, P̂-a.s., some K ∈ R },
    D̂^{(n),s}(ζ) := inf{ z : ∃ ĥ ∈ Â^{(n),s},  z + (ĥ·X)_1 ≥ ζ(X)  P̂-a.s. }.

For `Q ∈ P̂` (probabilities carried by `Ω̂`) write `b_k(Q) := E^Q[X_{τ̂_k}|F_{τ̂_k−}] − X_{τ̂_{k−1}}`
for the drift increments (so `X` is a `Q`-supermartingale iff `b_k(Q) ≤ 0` for all `k`).

**Theorem 6.1 (one-sided penalization). PROVEN-modulo [FK, Ex. 2.3 + Prop. 4.1].** For `ζ ≥ 0`
bounded,

    D̂^{(n),s}(ζ) = sup_{Q ∈ P̂}  E^Q[ ζ(X) − n·Σ_{k=1}^{K_m+m} ( b_k(Q) )^+ ].            (6.1)

*Proof.* [FK, Example 2.3] considers `S = {r·Z : r ∈ H}` with
`H = {r predictable : −q' ≤ r ≤ q}` and computes the upper variation process of `S` under `Q`
to be `Ã_S(t) = ∫_0^t q_s dB_s^+ + ∫_0^t q'_s dB_s^-`, where `Z = M + B` is the canonical
decomposition of `Z` under `Q`. [GTT] use the symmetric case `q = q' = n`, obtaining
`Ã_S(1) = n Σ_k |b_k|`. Taking instead **`q = n`, `q' = 0`** — the no-short-selling cone — gives
`Ã_S(1) = n Σ_k b_k^+`. [FK, Prop. 4.1] then identifies the minimal `H`-constrained hedging
value at time `0` with `sup_{Q ∈ P_S} E^Q[ζ − Ã_S(1)]`, valid because `ζ ≥ 0` and
`sup_Q E^Q[(ζ − Ã_S)^+] ≤ ‖ζ‖_∞ < ∞`. As in [GTT], `P_S` may be replaced by all of `P̂`: `P̂`
charges every atom of the countable `Ω̂`, so every `Q ∈ P̂` is a limit of equivalent measures
along which both sides converge. ∎

**The whole point in one line.** The two-sided penalty `nΣ|b_k|` drives near-optimal `Q` toward
`b ≡ 0` (martingale measures). The one-sided penalty `nΣ b_k^+` drives them toward `b ≤ 0` —
**supermartingale measures** — and leaves downward drift completely unpenalized, which is
exactly the asymmetry the primal class has. Experiment E5 (§8) exhibits both limits on the
same instance: the one-sided value descends to the supermartingale value `0.8824`, the
two-sided one to the martingale value `0.6583`, from the common unconstrained value `1`.

**Lemma 6.2 (one-sided Doob–Meyer split). PROVEN.** Let `Q ∈ P̂` with
`κ := E^Q[Σ_k b_k(Q)^+] < ∞`. Under `Q`, `X` is piecewise constant with finitely many jumps,
hence a special semimartingale; write `X = M^Q − A^Q` with `M^Q` a `Q`-martingale and `A^Q`
predictable of bounded variation, `dA^Q_k = −b_k(Q)`, `A^Q_0 = 0`. Split `A^Q = A^+ − A^-` with
`dA^+_k := b_k^-`, `dA^-_k := b_k^+` (both nondecreasing, null at `0`), and set

    Y := M^Q − A^+ = X − A^- .

Then (i) `Y` is a `Q`-supermartingale with `Y_0 = X_0 = 1`; (ii) `0 ≤ X − Y = A^-` is
nondecreasing with `E^Q[A^-_1] = κ`, so `Y ≤ X` and `E^Q[‖X − Y‖] = E^Q[A^-_1] = κ`;
(iii) `E^Q[Y_t^-] ≤ κ` for every `t`, and `sup_t E^Q|Y_t| ≤ 1 + 2κ`;
(iv) `Q[‖X − Y‖ ≥ √κ] ≤ √κ`.

*Proof.* (i) A martingale minus a nondecreasing predictable process null at `0` is a
supermartingale; `A^+_0 = 0`. (ii) `X − Y = A^-` by construction, `A^-` is nondecreasing and
`E^Q[A^-_1] = E^Q[Σ_k b_k^+] = κ`; `‖A^-‖ = A^-_1` by monotonicity. (iii) `X ≥ 0` gives
`Y_t = X_t − A^-_t ≥ −A^-_1`, so `Y_t^- ≤ A^-_1`; and `E^Q[Y_t] ≤ Y_0 = 1`, so
`E^Q|Y_t| = E^Q[Y_t] + 2E^Q[Y_t^-] ≤ 1 + 2κ`. (iv) Markov. ∎

Both (ii) and (iii) are one-sided facts with no martingale analogue: in [GTT]'s symmetric
setting `X − M^Q = A^Q` has no sign, and one can say only `E‖A^Q‖ ≤ 1/n`. Here `Y ≤ X` is
a genuine pathwise inequality, which is what makes the affine tails of §5.2 harmless in §7.

**Proposition 6.3 (primal side). PROVEN-modulo (attempt 1, Thm 4.3; Jakubowski; [GTT] Ass. 3.9,
3.10(1)).** Let `ζ` be bounded, `L^∞`-uniformly continuous, and satisfy [GTT]'s Assumptions 3.9
and 3.10(1). Then `limsup_{n→∞} D̂^{(n),s}(ζ) ≤ Pˢ(ζ) := sup_{P ∈ 𝒮⁺} E^P[ζ(X)]`.

*Proof.* Normalize `0 ≤ ζ ≤ 1` (affine change; both sides transform equally). Pick any
NONINCREASING `ω̄ ∈ Ω̂` (e.g. the constant path `≡ 1`, whose values lie on every grid `A^{(n)}`);
under `Q = δ_{ω̄}` every `b_k(Q)` is a jump of `ω̄`, hence `≤ 0`, so the penalty vanishes and
(6.1) gives `D̂^{(n),s}(ζ) ≥ E^Q[ζ] ≥ 0`. Hence
for `Q` with `E^Q[Σ_k b_k^+] > 1/n` the bracket in (6.1) is `< 1 − n·(1/n) = 0`, and

    D̂^{(n),s}(ζ) ≤ sup{ E^Q[ζ(X)] : Q ∈ P̂,  E^Q[Σ_k b_k(Q)^+] ≤ 1/n } =: sup_{Q ∈ M̂ˢ_n} E^Q[ζ].

Pick `Q_n ∈ M̂ˢ_n` with `limsup_n sup_{M̂ˢ_n} E^Q[ζ] = limsup_n E^{Q_n}[ζ]`, and let `Y_n` be as
in Lemma 6.2 (`κ = κ_n ≤ 1/n`). By `L^∞`-uniform continuity with modulus `ϖ̃` and
Lemma 6.2(iv), on `{‖X − Y_n‖ < √κ_n}` we have `ζ(X) − ζ(Y_n) ≤ ϖ̃(√κ_n)`, while on the
complement (probability `≤ √κ_n`) it is `≤ 1`; so

    E^{Q_n}[ζ(X)] ≤ E^{Q_n}[ζ(Y_n)] + ϖ̃(√κ_n) + √κ_n  =  E^{P_n}[ζ(X)] + o(1),
    P_n := Q_n ∘ Y_n^{-1}.

By Lemma 6.2, each `P_n` is a supermartingale measure with `P_n(X_0 = 1) = 1`,
`sup_t E^{P_n}|X_t| ≤ 1 + 2/n ≤ 3`, and `E^{P_n}[X_t^-] ≤ 1/n → 0`. Fix `ε ∈ R^{m}_+`,
`0 < |ε| < Δ_T`, and replace `P_n` by `P_n^ε := P_n∘(X∘f_ε)^{-1}`; by Lemma 3.1
`P_n^ε` is again a supermartingale measure with the same `t_i`-marginals, the same bound on
`E|X_t|` and on `E[X_t^-]` (the values of `X∘f_ε` are values of `X`), and by [GTT, Ass. 3.10(1)]

    E^{P_n}[ζ(X)] ≤ E^{P_n^ε}[ζ(X)] + α(|ε|)·(1 + (m+2)·sup_t E^{P_n}|X_t|).

Now `(P_n^ε)_n` has uniformly bounded first moments, so it is S-tight by Jakubowski's criterion
**in its native supermartingale form** (attempt 1, (J1)); extract `P_{n_k}^ε ⇒*_D P` with
finite-dimensional convergence off a countable `𝒯 ⊆ [0,1)`. Attempt 1's Theorem 4.3 applies:
hypothesis (a) is the moment bound, and hypothesis (b) holds trivially because
`E^{P_n^ε}[(X_1^- − R)^+] ≤ E^{P_n^ε}[X_1^-] ≤ 1/n → 0`. Hence `P ∈ 𝒮`. Moreover at each good
`t`, Fatou along the weak convergence and lower semicontinuity of `x ↦ x^-` give
`E^P[X_t^-] ≤ liminf_k E^{P^ε_{n_k}}[X_t^-] = 0`, so `X_t ≥ 0` `P`-a.s.; right-continuity
extends this to all `t`, so `P` is carried by nonnegative paths. Frozenness on `[0,ε_1)`
passes to the limit exactly as in attempt 1's Prop. 6.2(ii), which gives `X_0 = X_u = 1`
`P`-a.s. for a good `u ∈ (0,ε_1)`. Therefore `P ∈ 𝒮⁺`. Finally [GTT, Ass. 3.9] and `ζ`
bounded give, along the a.s.-Skorokhod representation of `⇒*_D`,
`limsup_k E^{P^ε_{n_k}}[ζ] ≤ E^P[ζ] ≤ Pˢ(ζ)`. Letting `|ε| ↓ 0` removes the `α(|ε|)` term. ∎

**Remark 6.4 (a wrinkle in [GTT]'s own proof, repaired here).** [GTT]'s Prop. 5.8(ii) sets
`P_n := Q_n∘(M^{Q_n})^{-1}` and concludes `limsup_n E^{P_n}[ζ(X_{f_ε})] ≤ P(ζ)` where `P(ζ)` is
the supremum over `M⁺`, i.e. over martingale measures carried by `Ω⁺ = {ω ≥ 0, ω_0 = 1}`. But
`M^{Q_n} = X + A^{Q_n}` need not be nonnegative, so `P_n ∉ M⁺` in general and the step is not
justified as written. The fix is the one used above: do not ask the prelimits to be carried by
`Ω⁺`, ask only that `E^{P_n}[X_t^-] → 0`, and recover nonnegativity of the LIMIT. In [GTT]'s
setting `E^{Q_n}[‖A^{Q_n}‖] ≤ 1/n` gives `E^{P_n}[X_t^-] ≤ 1/n` in exactly the same way, so the
repair applies verbatim to the martingale case. Recorded as a proof-level observation, not a
claim that their theorem is false.

**Proposition 6.5 (dual side; pathwise, unchanged). PROVEN-modulo ([GTT §5.4.2] /
[DS, Lemmas 3.5–3.6]).** Let `ζ` be bounded, boundedly supported, and satisfy [GTT]'s condition
(5.2). Then `liminf_{n→∞} D̂^{(n),s}(ζ) ≥ D^{c,s}(ζ)`, where `D^{c,s}` is the auxiliary dual of
[GTT §5.3] with `𝒜` replaced by `𝒜ˢ`.

*Proof.* [GTT §5.4.2] is a purely pathwise construction: from `ĥ ∈ Â^{(n)}` it builds
`H_t(ω) := Σ_k ĥ_{τ̂_{k+1}(ω)}(π̂(ω))·1_{(τ_k(ω), τ_{k+1}(ω)]}(t)`, shows `H` is `F`-predictable,
left-continuous of bounded variation, and satisfies
`ρ_T(ω, π̂ω) ≤ C2^{-n}(1+‖ω‖)`, `|(H·ω)_1 − (ĥ(π̂ω)·π̂ω)_1| ≤ Cn2^{-n}`, `‖π̂ω‖ ≤ ‖ω‖`. Two
observations make it work here. First, `H` is a `1_{(τ_k,τ_{k+1}]}`-weighted combination of
values of `ĥ`, so `ĥ ≥ 0 ⟹ H ≥ 0`; together with `(ĥ·X)` bounded below (definition of
`Â^{(n),s}`) and the transfer estimate, `(H·X)` is bounded below, so `H ∈ 𝒜ˢ` by
Proposition 2.4(i). Second, nothing in [GTT §5.4.2] or in [DS, Lemmas 3.5–3.6] refers to the
martingale property; the conclusion `D^{c,s}(ζ) ≤ D̂^{(n),s}(ζ) + ϖ(C(1+R)2^{-n}) + Cn2^{-n}`
follows verbatim. ∎

**Proposition 6.6 (the `δ`-extension layer; unchanged). PROVEN-modulo ([GTT], Lemmas 5.5–5.6,
Prop. 5.4, §5.5).** With `𝒜` replaced by `𝒜ˢ` and `M⁺` by `𝒮⁺` throughout:
`Dˢ_δ^c ≤ Pˢ_δ` for all `δ ≥ 0` (Propositions 6.3+6.5), and
`liminf_{δ↓0} Dˢ_δ^c ≥ Dˢ(ζ)`, `limsup_{δ↓0} Pˢ_δ ≤ Pˢ(ζ)`.

*Proof sketch, with the two places where the supermartingale case must be checked.* The
liminf half is [GTT, Lemma 5.6(i)]: the strategy `H_t(ω) := H^δ_{t−t_i+t_i^δ}(ω^{δ,0})` is
built from `H^δ`; it inherits `H ≥ 0`, hence `H ∈ 𝒜ˢ` by Proposition 2.4(i), and the pathwise
inequality is converted by [GTT, Ass. 3.10(2)] — the `b_ε` modulus, a hypothesis on `ζ` alone
(§3(v)). The limsup half is [GTT, Lemma 5.6(ii)]: it pushes `P_n` forward through the
extension time change `ω^{δ_0,δ_n}`, which is nondecreasing, so Lemma 3.1 keeps the image in
`𝒮⁺`; the rest is Proposition 6.3's tightness argument again. Prop. 5.4(i) (that `ζ^δ` inherits
Assumptions 3.9, 3.10 and condition (5.2)) is [GTT §5.5], Lemmas 5.10–5.12, verified this round
to be entirely path-space/S-topology arguments (zero occurrences of "martingale" in that
subsection of the source), hence unchanged. ∎

## 7. Main results

Write `Pˢ(ζ) := sup_{P∈𝒮⁺} E^P[ζ(X)]` and
`Dˢ(ζ) := inf{ z ∈ R : ∃H ∈ 𝒜ˢ,  z + (H·ω)_1 ≥ ζ(ω) ∀ω ∈ Ω⁺ }` for the UNCONSTRAINED
(no-marginals) problems. Let `𝒢` denote the set of `g : R_+ → R` that are Lipschitz and
coincide with an affine function `a + bx`, `b ≥ 0`, outside a compact set (so
`inf_{x≥0} g(x) > −∞` and `g` is nondecreasing near `+∞`); `Λ^T_aff` from §5.2 is exactly
`{λ : λ_{t_i} ∈ 𝒢}`.

**Theorem 7.1 (unconstrained pathwise duality, bounded costs). PROVEN-modulo
([FK, Ex. 2.3 + Prop. 4.1]; [GTT §§5.4.2, 5.5] / [DS, Lem. 3.5–3.6]; attempt 1, Thm 4.3;
Jakubowski's S-tightness criterion).** Let `ζ : Ω → R` be bounded and satisfy [GTT]'s
Assumptions 3.9, 3.10(1)+(2) and 3.12. Then `Pˢ(ζ) = Dˢ(ζ)`.

*Proof.* Weak duality `Pˢ ≤ Dˢ`: for `H ∈ 𝒜ˢ` and `P ∈ 𝒮⁺`, `E^P[(H·X)_1] ≤ 0`. For the
converse, normalize `0 ≤ ζ ≤ 1` by an affine change (both sides transform identically). By
Corollary 5.2 it suffices to treat `ζ` boundedly supported; [GTT, Lemma 5.2] (purely pathwise)
says `ζ_R` inherits Assumptions 3.9, 3.10 and satisfies the one-sided condition (5.2). For such
`ζ`, Proposition 6.5 and Proposition 6.3 give
`Dˢ_δ^c(ζ) ≤ liminf_n D̂^{(n),s} ≤ limsup_n D̂^{(n),s} ≤ Pˢ_δ(ζ)` for every `δ ≥ 0` (applied on
`Ω^δ` with `ζ^δ`, legitimate by [GTT, Prop. 5.4(i)]), and Proposition 6.6 gives

    Dˢ(ζ) ≤ liminf_{δ↓0} Dˢ_δ^c(ζ) ≤ limsup_{δ↓0} Pˢ_δ(ζ) ≤ Pˢ(ζ). ∎

**Proposition 7.2 (unconstrained pathwise duality with affine tails). PROVEN-modulo (same).**
Let `ζ(ω) = ζ_0(ω) − Σ_{i=0}^m g_i(ω_{t_i})` with `ζ_0` bounded (`|ζ_0| ≤ c_1`) satisfying
Assumptions 3.9, 3.10(1)+(2), 3.12, and `g_i ∈ 𝒢`. Then `Pˢ(ζ) = Dˢ(ζ)`.

*Proof.* Let `R_0` be a common compact-exit radius for the `g_i`, and for `R > max(R_0, 1)` put
`ζ^{(R)}(ω) := ζ_0(ω) − Σ_i g_i(ω_{t_i} ∧ R)`.

*(a) `ζ ≤ ζ^{(R)}` and `ζ^{(R)}` is admissible for Theorem 7.1.* For `x > R ≥ R_0`, `g_i` is
affine with slope `b_i ≥ 0` on `[R,∞)`, so `g_i(x∧R) = g_i(R) ≤ g_i(x)`; hence
`−g_i(ω_{t_i}∧R) ≥ −g_i(ω_{t_i})`. Each `x ↦ g_i(x∧R)` is bounded and Lipschitz, so `ζ^{(R)}`
is bounded; Assumption 3.9 holds because the `t_i`-coordinates converge by hypothesis there
(and `ω ↦ ω_1` is S-continuous); Assumptions 3.10(1)+(2) hold because `f_ε(t_i) = b_ε(t_i) = t_i`
leaves `Σ_i g_i(ω_{t_i}∧R)` **exactly invariant**, so the modulus is inherited from `ζ_0`; and
3.12 holds because `|ω_{t_i} − ω'_{t_i}| ≤ ρ_T(ω,ω')` [GTT, after (3.6)]. Theorem 7.1 gives
`Dˢ(ζ^{(R)}) = Pˢ(ζ^{(R)})`.

*(b) Killing bound: `Pˢ(ζ^{(R)}) ≤ Pˢ(ζ) + (2c_1 + c_2)/R`*, with
`c_2 := Σ_i sup_{x≥0}(g_i(0) − g_i(x))^+ < ∞`. Let `P ∈ 𝒮⁺` with
`E^P[ζ^{(R)}] ≥ Pˢ(ζ^{(R)}) − ε`, let `Y` be the level-`R` killing of `X` (Lemma 5.6) and
`Q := P∘Y^{-1} ∈ 𝒮⁺`. On `{τ_R > 1}` one has `Y = X` and `X_t < R` for all `t ≤ 1`, so
`ζ(Y) = ζ^{(R)}(X)` there. On `{τ_R ≤ 1}` (probability `≤ 1/R`),

    ζ(Y) − ζ^{(R)}(X) = [ζ_0(Y) − ζ_0(X)] + Σ_i [ g_i(X_{t_i}∧R) − g_i(Y_{t_i}) ]  ≥  −2c_1 − c_2,

because for `t_i < τ_R` the `i`-th bracket vanishes (`Y_{t_i} = X_{t_i} < R`), while for
`t_i ≥ τ_R` it equals `g_i(X_{t_i}∧R) − g_i(0) ≥ −(g_i(0) − inf g_i)^+`. Hence
`Pˢ(ζ) ≥ E^Q[ζ] = E^P[ζ(Y)] ≥ E^P[ζ^{(R)}] − (2c_1+c_2)/R ≥ Pˢ(ζ^{(R)}) − ε − (2c_1+c_2)/R`.

*(c) Conclusion.* `Dˢ(ζ) ≤ Dˢ(ζ^{(R)})` (monotonicity of `Dˢ`, from (a)) `= Pˢ(ζ^{(R)}) ≤
Pˢ(ζ) + (2c_1+c_2)/R`. Let `R → ∞` and combine with weak duality. ∎

**Theorem 7.3 (semi-static superhedging duality, finitely many marginals — the round's main
result). PROVEN-modulo (as Theorem 7.1, plus attempt 1's Thm 6.4 for `P = D1`).** Let
`T = {0=t_0<…<t_m=1}` be finite, `µ ∈ 𝒫^T_cd` with `µ_0 = δ_1` and `supp µ_{t_i} ⊆ R_+`, and
let `ξ` be bounded and satisfy [GTT]'s Assumptions 3.9, 3.10(1)+(2), 3.12. Then

    P(µ) = D1(µ) = D2ˢ(µ) = D3ˢ(µ).                                                       (7.1)

*Proof.* `P = D1` is attempt 1, Theorem 6.4 (its hypotheses — bounded above, Assumptions 3.9
and 3.10(1) — are implied). By Lemma 2.3 it remains to prove `D3ˢ(µ) ≤ D1(µ)`. Fix `ε > 0`.
By Proposition 5.3 choose `λ ∈ Λ^T_aff` with `µ(λ) + I(λ) ≤ D1(µ) + ε`, and set
`ζ := ξ − λ(X) = ζ_0 − Σ_i g_i(ω_{t_i})` with `ζ_0 := ξ` and `g_i := λ_{t_i} ∈ 𝒢`. The
hypotheses of Proposition 7.2 hold (as verified in its step (a)), so `Dˢ(ζ) = Pˢ(ζ) = I(λ)`.
Choose `H ∈ 𝒜ˢ` and `z ≤ I(λ) + ε` with `z + (H·ω)_1 ≥ ξ(ω) − λ(ω)` for **every** `ω ∈ Ω⁺`.
Absorb the cash into the static book at time `t_0 = 0`: `λ̃_{t_0} := λ_{t_0} + z`,
`λ̃_{t_i} := λ_{t_i}` otherwise; since `µ_0 = δ_1`, `µ(λ̃) = µ(λ) + z`. Then `(λ̃, H)` is
feasible for `D3ˢ` and `D3ˢ(µ) ≤ µ(λ) + z ≤ µ(λ) + I(λ) + ε ≤ D1(µ) + 2ε`. ∎

**Theorem 7.4 (a full continuum of marginals). PROVEN-modulo (same, plus attempt 1's
Thm 5.3 / Cor. 5.2).** Let `T = [0,1]`, `µ ∈ 𝒫^{[0,1]}_cd` with `µ_0 = δ_1` and
`supp µ_t ⊆ R_+` for all `t`, and let `ξ` be bounded, `S*`-upper semicontinuous, and such that
[GTT]'s Assumptions 3.9, 3.10(1)+(2) and 3.12 hold for every grid of one mesh-vanishing
refining sequence `(G_m)` with `{0,1} ⊆ G_m`. Then

    P(µ) = D1(µ) = D2ˢ(µ) = D3ˢ(µ),

and an optimal transport plan `P* ∈ 𝒮⁺(µ)` exists.

*Proof.* Attempt 1's Theorem 5.3 gives `P(µ|G_m) ↓ P(µ)`. Theorem 7.3 gives
`P(µ|G_m) = D3ˢ(µ|G_m)`. Every pair `(λ,H)` feasible for the `G_m`-problem is feasible for the
`[0,1]`-problem (its maturities lie in `G_m ⊆ [0,1]` and `µ` agrees there), so
`D3ˢ(µ) ≤ D3ˢ(µ|G_m)`. Hence

    P(µ) = lim_m D3ˢ(µ|G_m) ≥ D3ˢ(µ) ≥ D2ˢ(µ) ≥ D1(µ) ≥ P(µ),

the last three by Lemma 2.3(iii). Attainment: attempt 1's Corollary 5.2 (`T_0 = T` for
`T = [0,1]`) yields `P* ∈ 𝒮(µ)`, and `𝒮(µ) = 𝒮⁺(µ)` by Lemma 2.3(i). ∎

**Financial reading.** Given a continuum of quoted vanilla curves on an underlying that is only
a SUPERmartingale (a dividend/carry/storage-cost-bearing asset, a repo-constrained or
short-sale-constrained market, an American exercise value), the model-independent price of a
bounded path-dependent claim equals the cheapest **pathwise** semi-static superhedge: finitely
many vanillas at finitely many maturities plus a **long-only** dynamic position in the
underlying, dominating the claim on every trajectory. The no-short-selling constraint is not
imposed for realism — Proposition 2.4(ii) shows it is *forced* by the supermartingale model
class, and experiment E4 shows that relaxing it collapses the dual price to `−∞`.

## 8. Numerics (run BEFORE the proofs were written)

Code `research/problem19_mot_duality/p19_pathwise_lp.py`; every number below is read from
`results/p19_pathwise_results.json` (wall time `0.51 s`, deterministic, no seeds). Instance:
times `0..4`, state grid `{0, 0.5, 1, 1.5, 2} ⊆ R_+`, `X_0 = 1` (so `625` paths, `156`
prefix/history nodes), marginal family = the flow of an explicit nonnegative reference
supermartingale (down `0.30` / up `0.20` / stay `0.50`, `0` absorbing; PCOCD property
machine-checked on a put grid), means `m_t = (1, .95, .90, .8505, .8027)`.

**E4 (Theorem 7.3 in microcosm; the admissibility class).** The pathwise semi-static
superhedging LP — minimize `z + Σ_t µ_t(λ_t)` over `z`, `λ_t : STATES → R` free, and
`H_{j,h} ≥ 0` adapted, subject to domination on **every one of the 625 paths** — returns
`D3ˢ = 0.5999311388907218`, against the SMOT primal `P = 0.5999311388907219`: gap `1.1e−16`.
The optimal hedge has `H ∈ [0, 1.704]` with `44` of `156` nodes active. Re-solving with `H`
unconstrained in sign makes the LP **unbounded below** (`D3 = −∞`): its dual is martingale
transport with these marginals, which is infeasible because the means decrease. So the sign
constraint is not a modelling nicety — without it the pathwise dual carries no information at
all. (Discrete LP duality is of course exact; what E4 tests is that the *formulation* — which
constraints are equalities, which are inequalities, and which dual variables are sign-
constrained — is the right one.)

**E5 (Theorem 6.1: the one-sided penalty).** Without marginal constraints (only `X_0 = 1`),
with a bounded cost rewarding both downward drift and an upward spike, so that neither corner
is trivial:

    sup over ALL measures            1.000000
    sup over SUPERmartingales        0.8824059939852105
    sup over MARTINGALES             0.658273123601478

    n      one-sided  n·Σ(b_k)^+     two-sided  n·Σ|b_k|
    0.00   1.000000                  1.000000
    0.02   0.990000                  0.970000
    0.05   0.975000                  0.925000
    0.10   0.950000                  0.850000
    0.25   0.8824059939852105        0.6582731236014779
    0.50   0.8824059939852105        0.6582731236014779
    1.00   0.8824059939852105        0.6582731236014779
    8.00   0.8824059939852105        0.6582731236014779

Both penalized values decrease monotonically; the **one-sided** penalty (the `[0,n]` cone,
`q' = 0` in [FK, Ex. 2.3]) converges to the supermartingale value to machine precision, the
**two-sided** one (the ball, `q = q' = n`) to the martingale value. This is exactly the
mechanism of Theorem 6.1 and Lemma 6.2, isolated: [GTT]'s choice of constraint set is what
selects martingale measures in the discretized dual, and swapping the ball for the cone is what
selects supermartingale measures.

**E6 (Theorem 4.1: the located obstruction).** LP values of `sup_{P∈𝒮⁺} E^P[X_t]` against
`m_t = µ_t(x)`:

    t        0        1        2        3        4
    sup      1.0      1.0      1.0      1.0      1.0
    m_t      1.0      0.95     0.90     0.8505   0.8027
    gap      0.0      0.05     0.10     0.1495   0.1973      Σ = 0.4968

For martingales both rows would read `1.0` and the gap would vanish — which is precisely why
[GTT, Prop. 4.4] is free there. Here the normalization `λ ↦ λ − L(1+x)` costs `0.4968·L`.

**E7 (Lemma 5.1: the long-only Doob hedge).** Cheapest superhedge of `1_{max_t X_t ≥ R}` using
`H ≥ 0` and **no options at all**:

    R      cheapest long-only superhedge      X_0/R      sup_{P∈𝒮⁺} P(max ≥ R)
    1.5    0.6666666666666666                 0.6667     0.6666666666666666
    2.0    0.5                                0.5        0.5

The pathwise long-only hedge attains the Doob bound exactly and the primal attains it too — the
bound of Lemma 5.1 is tight, with no options and no reference to the marginals, whereas
[GTT]'s Brown–Hobson–Rogers route needs a short position, a call, and the terminal marginal's
tail.

## 9. Honest scope audit

| item | status | new vs. [GTT]/[BDN]? |
|---|---|---|
| Lemma 2.3 (`𝒮(µ) = 𝒮⁺(µ)`; `𝒮⁺`-reduction of `D1`; chain `P ≤ D1 ≤ D2ˢ ≤ D3ˢ`) | PROVEN | (i) and (ii) are needed because attempt 1's `D1` sups over all of `𝒮`; the observation that (iii) makes `D2ˢ` free (no Neufeld–Nutz DPP needed) is a genuine simplification over [GTT §4.3] |
| Prop. 2.4 (`𝒜ˢ` is exactly the long-only class) | PROVEN | new as a proof; matches [BDN]'s postulated `H ≥ 0` and attempt 1's E2 numerics |
| Lemma 3.1 + Prop. 3.2 (nondecreasing time changes preserve `𝒮`; all four freeze/extension maps harmless) | PROVEN | **refutes attempt 1's own §9 conjecture** and the brief's stated obstruction |
| Thm 4.1 (sharp failure of [GTT, Prop. 4.4]; free iff martingale peacock) | PROVEN | new; the round's precisely-located obstruction |
| §4.2 (BHR hedge is short ⇒ [GTT, Lem. 5.1] unavailable) | PROVEN (one-line) | new observation |
| Lemma 5.1 + Cor. 5.2 (long-only pathwise Doob; reduction to boundedly supported costs) | PROVEN | new; strictly stronger than the martingale route it replaces |
| Prop. 5.3 (affine-tail static class; `D1` unchanged) | PROVEN | new; replaces [GTT, Prop. 4.4] by domination + `µ`-integrability |
| Lemma 5.6 (killing device) | PROVEN | new as a tool; no martingale analogue |
| Thm 6.1 (one-sided FK penalty) | PROVEN-modulo ([FK, Ex. 2.3 + Prop. 4.1]) | the analytic core; the FK input already covers asymmetric constraints, [GTT] use only the symmetric case |
| Lemma 6.2 (one-sided Doob–Meyer split; `Y ≤ X`, `E[Y_t^-] ≤ κ`) | PROVEN | new; the one-sidedness is what makes §7 work |
| Prop. 6.3 (primal half) | PROVEN-modulo (attempt 1 Thm 4.3; Jakubowski (J1); [GTT] Ass. 3.9/3.10(1)) | assembly, with two new steps (one-sided threshold; nonnegativity of the limit) |
| Rmk 6.4 (repair of a wrinkle in [GTT, Prop. 5.8(ii)]) | PROVEN (located) | new observation about prior literature |
| Prop. 6.5, 6.6 (dual half; `δ`-layer) | PROVEN-modulo ([GTT §§5.4.2, 5.5]; [DS]) | transcription + the `ĥ ≥ 0 ⇒ H ≥ 0` check |
| Thm 7.1, Prop. 7.2 (unconstrained duality, bounded / affine-tail costs) | PROVEN-modulo (above) | new |
| **Thm 7.3, 7.4 (`P = D1 = D2ˢ = D3ˢ`, finite `T` and the continuum)** | **PROVEN-modulo (above)** | **new; the round's headline** |
| Rmk 5.5 (bounded static class?) | OPEN (precisely stated) | new question |
| E4–E7 | NUMERICAL | supporting, exact LPs |

**Imported wholesale, each flagged at point of use:** [FK]'s constrained optional decomposition
and its Example 2.3 support-function computation; [GTT]'s path discretization/lifting §5.4.2 and
its supporting [DS, Lemmas 3.5–3.6]; [GTT §5.5] (Lemmas 5.10–5.12); [GTT, Lemma 5.2];
Jakubowski's S-tightness criterion in its native supermartingale form; attempt 1's Theorems 4.3,
5.3, 6.4 and Corollary 5.2; Doob's maximal and optional-sampling theorems for nonnegative
supermartingales; Kellerer/Strassen.

**Residual soft spots, stated plainly.**
1. Theorem 7.1 and everything above it inherit the standing "measure-theoretic hygiene" of
   [GTT §5] (measurable `ε`-optimal selections in `Ω̂`, the replacement of [FK]'s `P_S` by all of
   `P̂`, the aggregation issue [GTT, Rmk 2.4] flags for `D2`). This round does not re-derive
   those; it re-uses them at the same level of rigour as the source. That is why the label is
   PROVEN-modulo and not PROVEN.
2. `d = 1` throughout, for the same two reasons attempt 1 gave (Remark 6.6 there). In `R^d`
   the cone is `[0,n]^d` and [FK, Ex. 2.3] still gives `Ã_S = n Σ_j ∫ dB^{j,+}`, so §6 is
   dimension-free; what is not is the nonemptiness input and attempt 1's put-sandwich reduction.
3. `ξ` must be BOUNDED (not merely bounded above): boundedness is used in Corollary 5.2 and in
   [FK, Prop. 4.1]. Attempt 1's first duality needed only boundedness above; the second layer
   costs this.
4. Remark 5.5 (whether affine tails can be removed from the static class) is genuinely open and
   is the one place where the repair is weaker than [GTT]'s martingale statement.

## 10. State of the grand challenge after two rounds, and the next target

Against problem 19's three items — (a) existence, (b) strong duality, (c) uniqueness — for
continuum-marginal (S)MOT with general path-dependent costs:

- **(a) existence.** SETTLED for SMOT at attempt 1's generality (its Cor. 5.2: any `T` with
  `T_0 = T`, S-usc bounded-above costs, no marginal regularity), and Theorem 7.4 adds that the
  optimizer lives in `Ω⁺` under the positive-price normalization. Still open: costs that are
  neither S-usc nor bounded above ([BDN]'s quadratic-variation family; lookback seller's
  prices).
- **(b) duality.** BOTH layers are now proven for SMOT with a full continuum of marginals: the
  Kantorovich layer `P = D1` (attempt 1, Thms 6.4/6.5, S-usc bounded-above costs) and the
  pathwise semi-static layer `D1 = D2ˢ = D3ˢ` (Theorems 7.3/7.4, bounded costs with [GTT]'s
  regularity package). This is the SMOT analogue of [GTT]'s complete `P = D1 = D2 = D3`. What
  remains inside (b): the quasi-sure formulation for merely MEASURABLE costs — the
  Beiglböck–Nutz–Touzi program — which is open in continuous time even for martingales, and
  where their Examples 8.1–8.2 already show pointwise duality has a genuine gap; and the
  aggregation problem [GTT, Rmk 2.4] separating `D2ˢ` from a true quasi-sure dual.
- **(c) uniqueness.** Untouched, here and in the literature at comparable generality.

**Recommended next-round targets, in order of expected value.**
1. **`R^d` (two coupled curves).** §6 is already dimension-free (the cone `[0,n]^d` has support
   function `n Σ_j (b^j)^+`); the blockers are attempt 1's put-sandwich reduction (Rmk 6.6 there)
   and the multi-dimensional nonemptiness input. This is the prerequisite for any honest
   SPX/VIX application, which is the applied motivation of the whole problem-19 territory.
2. **Remark 5.5**: is `D1(µ)` attained over BOUNDED static portfolios in the supermartingale
   case? A positive answer would restore [GTT, Prop. 4.4] in conclusion-if-not-in-proof; a
   negative one would be a second precisely-located structural difference between MOT and SMOT.
   Likely a short sharp round, either way.
3. **Attempt 1's Remark 5.4** (general `T` with right-isolated points), still OPEN for
   martingales too — a located gap in [GTT, Prop. 3.15(i)] itself.
4. Unbounded / non-S-usc costs, to make contact with [BDN]'s cost family; and only then
   uniqueness.

**Two meta-lessons this round, worth carrying forward.** (i) The "one-sided repair" heuristic —
attempt 1's own successful pattern, which the brief asked to try first — was right about the
*kind* of fix and wrong about the *location*. Locating an obstruction by intuition
("supermartingales drift, so time-freezing must break") produced a false lead that a two-line
lemma dissolves (§3); the true obstructions surfaced only from reading the source proof line by
line for the places where a *model-invariance identity* (`E^P[X_t] = X_0`) or an *admissible
strategy sign* is silently used. (ii) Where the martingale case has an identity, the
supermartingale case usually has an inequality — and an inequality can often be used directly,
by domination (Prop. 5.3) or by a one-sided cone (Thm 6.1), instead of being repaired into an
identity. Both repairs in §5–§6 have this shape.

**Relation to this research program's applied thread:** none direct (this is the theory ledger).
The financial content is the one recorded after Theorem 7.4: for underlyings quoted under
one-sided frictions, robust pricing of path-dependent claims is exactly long-only semi-static
superhedging.

---

## References (primary, as read this round)

- G. Guo, X. Tan, N. Touzi, *Tightness and duality of martingale transport on the Skorokhod
  space*, SPA 127(3), 2017. (arXiv:1507.01125) **[GTT]** — read this round from the arXiv
  LaTeX source (`MT21.tex`), §§2.2, 3.2, 4.3, 5.1–5.5 line by line.
- H. Föllmer, D. Kramkov, *Optional decompositions under constraints*, Probab. Theory
  Related Fields 109, 1–25, 1997. **[FK]** — read this round (Example 2.3, Lemma 2.1,
  Theorem 3.1, Proposition 4.1).
- E. Bayraktar, S. Deng, D. Norgilas, *Supermartingale Brenier's theorem with full-marginals
  constraint*, Frontiers of Mathematical Finance, 2023. (arXiv:2212.14174) **[BDN]**
- Y. Dolinsky, H. M. Soner, *Robust hedging with proportional transaction costs* / *Martingale
  optimal transport and robust hedging in continuous time*, PTRF 160, 2014. **[DS]** — the
  path-discretization machinery GTT §5.4.2 imports (Lemmas 3.5–3.6 there).
- M. Nutz, F. Stebegg, *Canonical supermartingale couplings*, Ann. Probab. 46(6), 2018.
- A. Jakubowski, *A non-Skorokhod topology on the Skorokhod space*, EJP 2, 1997.
- D. Brown, D. Hobson, L. C. G. Rogers, *Robust hedging of barrier options*, Math. Finance
  11, 2001 (the pathwise inequality GTT's Lemma 5.1 uses, and which §4.2 below shows is
  inadmissible in the supermartingale setting).
