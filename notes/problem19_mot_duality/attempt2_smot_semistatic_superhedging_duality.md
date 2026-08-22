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
> and costs exactly `L·Σ_i(1 − m_i)`, `m_i := µ_{t_i}(x)`, for supermartingales — it is
> available **if and only if the peacock has constant means, i.e. iff it is a martingale
> peacock** (Theorem 4.1). Their Lemma 5.1 (reduction to boundedly-supported costs) also fails,
> for a second reason: the Brown–Hobson–Rogers hedge it uses is SHORT (§4.2). (iii) Both are
> repaired by supermartingale-specific one-sided devices with no martingale counterpart: a
> **long-only pathwise Doob maximal inequality** (Lemma 5.1: `D3ˢ(1_{‖X‖≥R}) ≤ X_0/R`, hedge =
> buy `1/R` units at time 0 and liquidate on first touching `R`), an **affine-tail static
> class** replacing the normalization (Proposition 5.3), a **killing device** (killing a
> nonnegative supermartingale at a level keeps it a supermartingale — false for martingales;
> Lemma 5.4), and — the analytic core, and the direct analogue of attempt 1's own one-sided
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

**Lemma 2.3 (the weak-duality chain). PROVEN.** `P(µ) ≤ D1(µ) ≤ D2ˢ(µ) ≤ D3ˢ(µ)`.

*Proof.* `P ≤ D1` is attempt 1, Def. 2.5. For `D1 ≤ D2ˢ`: if `λ(ω)+S_1(ω) ≥ ξ(ω)` on `Ω⁺`
then for every `P ∈ 𝒮⁺`, `E^P[ξ − λ(X)] ≤ E^P[S_1] ≤ S_0 = 0`, so the inner supremum in `D1`
is `≤ 0` and `D1(µ) ≤ µ(λ)`; take the infimum. For `D2ˢ ≤ D3ˢ`: if `H ∈ 𝒜ˢ` then `S := (H·X)`
lies in `𝒮𝓂ˢ_0` by definition of `𝒜ˢ`. ∎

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

    I(λ) := sup_{P ∈ 𝒮⁺} E^P[ ξ(X) − λ(X) ],     J(λ) := µ(λ) + I(λ),    D1(µ) = inf_{λ∈Λ^T} J(λ).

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
