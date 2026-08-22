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
